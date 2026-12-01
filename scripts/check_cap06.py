#!/usr/bin/env python3
"""Verifica a integração editorial do capítulo 6 e seus artefatos gráficos."""
import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from book_refs import chapter_remission, section_ids, illustrated_sections

ROOT = Path(__file__).resolve().parent.parent
CHAPTER = ROOT/'chapters/part-2/06-temperatura-e-condicoes-termicas.qmd'


def check(rendered=False):
    text=CHAPTER.read_text()
    manifest=json.loads((ROOT/'assets/figures/producao-serie07-manifest.json').read_text())
    sections = illustrated_sections(text, r'(?m)^## ')
    assert '## Síntese' in text and '## Localização das fichas operacionais' in text
    assert not re.search(r'(?im)^\s*(?:TODO|FIXME)\b', text), 'Pendência editorial no capítulo.'
    assert len(manifest) == len({r['id'] for r in manifest}) == 18
    displayed = [r for r in manifest if r.get('display_chapter', 6) == 6]
    figure_ids = re.findall(r'\{#(fig-[\w-]+)', text)
    assert len(figure_ids) == 16 and set(figure_ids) == {r['id'] for r in displayed}
    transferred = {'fig-ilhas-calor-contexto': 10, 'fig-limiar-percentil-anomalia': 4}
    for identifier, number in transferred.items():
        chapter = next((ROOT / 'chapters').glob(f'part-*/{number:02d}-*.qmd'))
        assert '{#' + identifier in chapter.read_text()
        assert next(r for r in manifest if r['id'] == identifier)['display_chapter'] == number
    sections_by_figure={}
    for section in sections:
        ids=re.findall(r'\{#(fig-[\w-]+)',section)
        assert ids, 'Seção sem figura.'
        assert chapter_remission(section), 'Seção sem remissão a capítulo.'
        for identifier in ids:
            sections_by_figure[identifier]=section
    assert sections_by_figure['fig-abrigo-stevenson'].startswith('Temperatura do ar\n')
    assert sections_by_figure['fig-termometro-infravermelho'].startswith('Temperatura de superfície\n')
    assert sections_by_figure['fig-lst-observacao'].startswith('Temperatura de superfície\n')
    assert sections_by_figure['fig-ilhas-calor-medicao'].startswith('Ilhas de calor\n')
    bib=set(re.findall(r'(?m)^@\w+\{([^,]+)',(ROOT/'references.bib').read_text()))
    cited=set(re.findall(r'@([A-Za-z][\w-]+)',text))
    crossrefs=set(re.findall(r'\{#((?:fig|qua)-[\w-]+)',text)) | section_ids() | set(transferred)
    assert not (cited-bib-crossrefs), 'Referência não resolvida.'
    assert '@qua-conversao-temperaturas' in (ROOT/'backmatter/lista-tabelas.qmd').read_text()
    assert '@qua-indices-biometeorologicos' in (ROOT/'backmatter/lista-tabelas.qmd').read_text()
    figure_list=(ROOT/'backmatter/lista-figuras.qmd').read_text()
    for r in displayed:
        section=sections_by_figure[r['id']]
        assert '{#'+r['id'] in section and '@'+r['id'] in section
        assert '@'+r['id'] in figure_list
        for key in ('svg','print'):
            assert (ROOT/'assets/figures'/r[key]).is_file(),r[key]
        svg=ET.parse(ROOT/'assets/figures'/r['svg']).getroot()
        ns={'s':'http://www.w3.org/2000/svg'}
        assert svg.find('s:title',ns) is not None and svg.find('s:desc',ns) is not None
        data=(ROOT/'assets/figures'/r['print']).read_bytes()
        assert data[:8]==b'\x89PNG\r\n\x1a\n' and data[24:26]==bytes([8,0]), 'PNG deve ser cinza de 8 bits.'
        if r['watercolor']:
            src=ROOT/'assets/figures'/r['raster']
            assert hashlib.sha256(src.read_bytes()).hexdigest()==r['sha256_original']
            assert r['min_effective_raster_ppi']>=300
            assert (ROOT/'assets/figures'/r['prompt']).is_file()
    anchors=re.findall(r'<span id="(sec-[^"]+)"></span>',text)
    cardchapter=ROOT/'chapters/part-4/17-fichas-extremos-de-temperatura-e-estresse-termico.qmd'
    expected=re.findall(r'indicators/includes/([a-z0-9-]+)\.qmd',cardchapter.read_text())
    assert len(anchors)==23 and set(anchors)=={'sec-'+c for c in expected}
    directory=text.split('## Localização das fichas operacionais')[1]
    assert '@sec-fichas-temperatura-condicoes-termicas' in directory
    selection = text.split('## Da pergunta à escolha dos indicadores')[1].split('## Protocolo de cálculo')[0]
    rows = '\n'.join(line for line in selection.splitlines() if line.startswith('|'))
    for code in expected:
        assert '#sec-'+code+')' in rows,code
    for target in re.findall(r'\]\(([^)]+\.qmd(?:#[^)]+)?)\)',text):
        file,_,anchor=target.partition('#')
        dest=(CHAPTER.parent/file).resolve()
        assert dest.is_file(),target
        if anchor:
            body=dest.read_text()
            for include in re.findall(r'include ([^ ]+\.qmd)',body):
                body+='\n'+(dest.parent/include).resolve().read_text()
            assert '{#'+anchor in body or 'id="'+anchor+'"' in body,target
    if rendered:
        html=(ROOT/'_output/web/chapters/part-2/06-temperatura-e-condicoes-termicas.html').read_text()
        assert 'id="qua-indices-biometeorologicos"' in html
        for r in displayed:
            assert 'id="'+r['id']+'"' in html
        for a in anchors:
            assert 'id="'+a+'"' in html
        for target in re.findall(r'\]\(([^)]+\.qmd#[^)]+)\)',text):
            file,anchor=target.split('#')
            relative=(CHAPTER.parent/file).resolve().relative_to(ROOT)
            dest=(ROOT/'_output/web'/relative).with_suffix('.html')
            assert 'id="'+anchor+'"' in dest.read_text(),str(dest)+'#'+anchor
    print('Capítulo 6: 16 figuras, incluindo a introdução a ilhas de calor, 23 âncoras; citações, links e artefatos válidos; sem TODOs.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--rendered',action='store_true')
    check(parser.parse_args().rendered)
