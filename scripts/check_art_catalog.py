#!/usr/bin/env python3
"""Confere propriedade editorial, arquivos, proveniência e cobertura visual."""
import argparse
import base64
import hashlib
import html
import json
from pathlib import Path
import re
import struct
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent.parent
ART=ROOT/'assets/figures'
NS={'s':'http://www.w3.org/2000/svg'}

def embedded_hashes(svg):
    """Confere a imagem de fato utilizada, inclusive quando há vários recortes."""
    hashes = set()
    for image in svg.findall('.//s:image', NS):
        href = image.get('href') or image.get('{http://www.w3.org/1999/xlink}href', '')
        if href.startswith('data:image/png;base64,'):
            hashes.add(hashlib.sha256(base64.b64decode(href.split(',', 1)[1])).hexdigest())
    return hashes


def check_watercolors(records, rendered):
    editions = json.loads((ART/'aquarelas.json').read_text())
    web = ROOT/'_output/web'
    expected = set(editions.values())
    active = {r['provenance']['raster'] for r in records if r['provenance'].get('raster')}
    assert len(active) == 101
    appendix = json.loads((ART/'estacoes-manifest.json').read_text())
    for r in appendix:
        if not r.get('sources'):
            continue
        originals = {item['file']: item['sha256'] for item in r['originals']}
        assert set(originals) == set(r['sources'])
        assert set(originals.values()) == embedded_hashes(ET.parse(ART/r['svg'])), r['svg']
        for name, digest in originals.items():
            assert hashlib.sha256((ART/name).read_bytes()).hexdigest() == digest, name
            assert Path(name).with_suffix('.prompt.txt').name in r['prompts']
        active.update(originals)
        if rendered:
            assert (web/'assets/figures'/r['svg']).read_bytes() == (ART/r['svg']).read_bytes()
    assert len(active) == len(editions) == 104 and active == expected, active ^ expected
    for before, after in editions.items():
        assert (ART/before).is_file() and (ART/after).with_suffix('.prompt.txt').is_file(), after
        assert (ART/before).read_bytes() != (ART/after).read_bytes(), after

    cover = ROOT/'assets/cover'
    credit = json.loads((cover/'credits.json').read_text())
    image = cover/credit['file']
    assert hashlib.sha256(image.read_bytes()).hexdigest() == credit['sha256_original']
    assert (cover/credit['prompt']).is_file()
    for source in [ROOT/'index.qmd', cover/'capa.typ']:
        assert image.name in source.read_text() and credit['alt'] in source.read_text()
    if rendered:
        assert (web/'assets/cover'/image.name).read_bytes() == image.read_bytes()

    openings = ROOT/'assets/openings'
    typst = (ROOT/'_extensions/dicas-print/typst-show.typ').read_text()
    chapters = {r['chapter']: ROOT/r['chapter_file'] for r in records}
    for ch, source in chapters.items():
        text = source.read_text()
        base = re.search(r'  image: ../../assets/openings/(.*?)-web.webp', text)[1]
        path = openings/('credits.json' if ch == 1 else base + '.credits.json')
        credit = json.loads(path.read_text())
        assert credit['chapter'] == ch and credit['web'] == base + '-web.webp', path
        original = (openings/credit['original']).read_bytes()
        assert hashlib.sha256(original).hexdigest() == credit['sha256_original'], path
        assert (openings/credit['prompt']).is_file() and (openings/credit['print']).is_file(), path
        assert credit['print'] in typst and credit['alt'] in typst and credit['alt'] in text, path
        if rendered:
            assert (web/'assets/openings'/credit['web']).read_bytes() == (openings/credit['web']).read_bytes()
    print('121 aquarelas verificadas na capa, nas 16 aberturas, nas figuras dos capítulos e no apêndice B.')


def check(rendered=False):
    records=json.loads((ROOT/'assets/artwork-catalog.json').read_text())['figures']
    migration=json.loads((ROOT/'assets/artwork-renames.json').read_text())
    original_hashes={r['new']:r['sha256_before'] for r in migration['files']}
    assert len(records)==180 and len({r['id'] for r in records})==180
    listing=(ROOT/'backmatter/lista-figuras.qmd').read_text()
    owners={};by_chapter={}
    for r in records:by_chapter.setdefault(r['chapter'],[]).append(r)
    for ch,group in by_chapter.items():
        chapter=ROOT/group[0]['chapter_file'];source=re.sub(r'<!--.*?-->','',chapter.read_text(),flags=re.S)
        ids=re.findall(r'\{#(fig-[\w-]+)',source)
        assert ids==[r['id'] for r in group],f'Ordem do capítulo {ch}'
        assert len(group)==len(set(r['svg'] for r in group))
        for order,r in enumerate(group,1):
            assert r['figure_number']==order
            assert r['svg'].startswith(f'arte-cap{ch:02d}-{order:02d}-'),r['svg']
            assert '@'+r['id'] in listing
            assert str(ART/r['svg']) not in owners
            owners[str(ART/r['svg'])]=ch
            assert 'assets/figures/'+r['svg'] in source
            svg=ET.parse(ART/r['svg']).getroot()
            assert svg.find('s:title',NS) is not None and svg.find('s:desc',NS) is not None
            if r['print']:
                raw=(ART/r['print']).read_bytes()
                assert raw[:8]==b'\x89PNG\r\n\x1a\n' and raw[24:26]==bytes([8,0]),r['print']
                if ch>=12:assert struct.unpack('>I',raw[16:20])[0]*25.4/120>=300
            provenance=r['provenance']
            raster=provenance.get('raster')
            if raster:
                raw=(ART/raster).read_bytes()
                expected=provenance.get('sha256_original') or original_hashes.get('assets/figures/'+raster)
                assert expected and hashlib.sha256(raw).hexdigest()==expected,raster
                assert (ART/provenance['prompt']).is_file()
                digests = {expected}
                if provenance.get('additional_raster'):
                    extra = ART/provenance['additional_raster']
                    digests.add(hashlib.sha256(extra.read_bytes()).hexdigest())
                assert embedded_hashes(svg) == digests, r['svg']
            if rendered:
                page=(ROOT/'_output/web'/chapter.relative_to(ROOT)).with_suffix('.html')
                text=page.read_text()
                assert text.count(f'id="{r["id"]}"')==1,r['id']
                assert r['svg'] in text
                assert (ROOT/'_output/web/assets/figures'/r['svg']).read_bytes()==(ART/r['svg']).read_bytes()
                captions=re.findall(r'<figcaption\b[^>]*>(.*?)</figcaption>',text,re.S)
                assert any(f'Figura {ch}.{order}:' in ' '.join(html.unescape(re.sub('<[^>]+>','',c)).split()) for c in captions),r['id']
        if 12<=ch<=16:
            for section in re.split(r'(?m)^## ',source)[1:]:
                title=section.splitlines()[0]
                if not title.startswith(('Síntese','Localização')):
                    assert re.search(r'\{#fig-',section),f'Seção sem figura: {ch} {title}'
            assert '```{mermaid}' not in source
            opening=re.search(r'  image: ../../assets/openings/(.*?)-web.webp',source)
            assert opening and opening[1].startswith(f'cap{ch:02d}-abertura-')
            for extension in ['-web.webp','-print.png']:
                assert (ROOT/'assets/openings'/(opening[1]+extension)).is_file()
    check_watercolors(records, rendered)
    # Raster reuse across chapters would violate the chapter-specific direction.
    raster_owners={}
    for r in records:
        digest=r['provenance'].get('sha256_original')
        if digest:
            previous=raster_owners.setdefault(digest,r['chapter'])
            assert previous==r['chapter'],f'Original compartilhado entre capítulos: {r["id"]}'
    for entry in migration['files']:
        p=ROOT/entry['new'];assert p.is_file(),p
        if p.name.endswith('.prompt.txt') or re.search(r'-v\d+\.png$',p.name):
            assert hashlib.sha256(p.read_bytes()).hexdigest()==entry['sha256_before'],p
    print('180 figuras com numeração editorial, autoria exclusiva por capítulo e proveniência; Parte III: 60 figuras e cinco aberturas.'+(' HTML conferido.' if rendered else ''))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--rendered',action='store_true')
    check(parser.parse_args().rendered)
