#!/usr/bin/env python3
"""Confere propriedade editorial, arquivos, proveniência e cobertura visual."""
import argparse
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
