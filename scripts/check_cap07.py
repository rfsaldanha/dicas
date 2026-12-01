#!/usr/bin/env python3
"""Valida remissões, cobertura editorial e artefatos do capítulo 7."""
import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from book_refs import section_ids
from urllib.parse import unquote, urlsplit

ROOT=Path(__file__).resolve().parent.parent
CHAPTER=ROOT/'chapters/part-2/07-precipitacao-secas-inundacoes-e-deslizamentos.qmd'
# As artes permanecem arquivadas; o capítulo conserva âncoras para links antigos.
ARCHIVED_FIGURES={'fig-chuvas-persistentes','fig-ausencia-chuva',
                  'fig-continuidade-hidrica','fig-navegacao-hidrologica'}

class Page(HTMLParser):
    def __init__(self,path):
        super().__init__()
        self.ids=[];self.links=[];self.images=[]
        self.feed(path.read_text())
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if tag=='a' and 'href' in a:self.links.append(a['href'])
        if tag=='img':self.images.append(a)

def expanded(path):
    text=path.read_text()
    return re.sub(r'\{\{< include ([^ ]+\.qmd) >\}\}',
                  lambda m:expanded((path.parent/m[1]).resolve()),text)

def check(rendered=False):
    text=CHAPTER.read_text()
    records=json.loads((ROOT/'assets/figures/producao-serie08-manifest.json').read_text())
    assert len(re.findall(r'(?m)^## ',text))==10,'Esperadas dez seções.'
    assert len(re.findall(r'(?m)^### ',text))==10,'Esperadas dez subseções.'
    assert '## Síntese' in text
    assert '<!-- CAP8:' not in text,'Marcador de produção ainda presente.'
    ids={r['id'] for r in records}
    assert len(ids)==20 and {'fig-cadeia-hidrometeorologica','fig-processos-hidrologicos'}<=ids
    displayed=re.findall(r'(?m)^!\[.*?\]\([^\n]+\)\{#(fig-[\w-]+)',text)
    assert len(displayed)==len(set(displayed)), 'Figura incorporada mais de uma vez.'
    assert set(displayed)==ids-ARCHIVED_FIGURES, 'Figuras ativas incompatíveis com o acervo.'
    bib=re.findall(r'(?m)^@\w+\{([^,]+)',(ROOT/'references.bib').read_text())
    assert len(bib)==len(set(bib)),'Chave BibTeX duplicada.'
    cited=set(re.findall(r'@([A-Za-z][\w-]+)',text))
    crossrefs = ids | section_ids() | set(re.findall(r'\{#((?:qua|tbl)-[\w-]+)', text))
    assert not cited - set(bib) - crossrefs, cited - set(bib) - crossrefs
    figure_list=(ROOT/'backmatter/lista-figuras.qmd').read_text()
    for r in records:
        if r['id'] in ARCHIVED_FIGURES:
            assert '<span id="'+r['id']+'"></span>' in text,r['id']
            assert '@'+r['id'] not in text and '@'+r['id'] not in figure_list,r['id']
        else:
            assert '{#'+r['id'] in text and '@'+r['id'] in text,r['id']
            assert '@'+r['id'] in figure_list,r['id']
        for key in ('svg','print'):assert (ROOT/'assets/figures'/r[key]).is_file(),r[key]
        svg=ET.parse(ROOT/'assets/figures'/r['svg']).getroot()
        ns={'s':'http://www.w3.org/2000/svg'}
        assert svg.find('s:title',ns) is not None and svg.find('s:desc',ns) is not None
        png=(ROOT/'assets/figures'/r['print']).read_bytes()
        assert png[:8]==b'\x89PNG\r\n\x1a\n' and png[24:26]==bytes([8,0]),r['print']
        if r['watercolor']:
            raster=ROOT/'assets/figures'/r['raster']
            assert hashlib.sha256(raster.read_bytes()).hexdigest()==r['sha256_original']
            assert r['min_effective_raster_ppi']>=300
            assert (ROOT/'assets/figures'/r['prompt']).is_file()
        if 'additional_raster' in r:
            extra = ROOT/'assets/figures'/r['additional_raster']
            assert hashlib.sha256(extra.read_bytes()).hexdigest() == r['sha256_additional']
            assert (extra.parent / r['additional_prompt']).is_file()
    expected={'sec-cli-prc-'+str(n).zfill(2) for n in range(1,7)}|{'sec-cli-sec-01'}
    anchors=re.findall(r'<span id="(sec-[^"]+)"></span>',text)
    assert len(anchors)==7 and set(anchors)==expected
    for target in re.findall(r'\]\(([^)]+\.qmd(?:#[^)]+)?)\)',text):
        file,_,anchor=target.partition('#')
        dest=(CHAPTER.parent/file).resolve()
        assert dest.is_file(),target
        if anchor:
            body=expanded(dest)
            assert '{#'+anchor in body or 'id="'+anchor+'"' in body,target
    for code in expected:
        assert '#'+code+')' in text.split('## Localização das fichas operacionais')[1]
    if rendered:
        web=ROOT/'_output/web'
        rendered_chapter=(web/CHAPTER.relative_to(ROOT)).with_suffix('.html')
        assert 'quarto-unresolved-ref' not in rendered_chapter.read_text(), 'Remissão não resolvida no HTML.'
        page=Page(rendered_chapter)
        # O Quarto repete IDs de estilos nas alternativas claro/escuro.
        content_ids=[i for i in page.ids if i not in {'quarto-text-highlighting-styles','quarto-bootstrap'}]
        assert len(content_ids)==len(set(content_ids)),'ID de conteúdo duplicado no HTML.'
        assert ids|expected<=set(page.ids)
        cache={}
        for href in page.links:
            parsed=urlsplit(href)
            if parsed.scheme or parsed.netloc or not parsed.path.endswith('.html'):continue
            dest=(web/parsed.path.lstrip('/')).resolve() if parsed.path.startswith('/') else (rendered_chapter.parent/parsed.path).resolve()
            assert dest.is_file(),href
            if parsed.fragment:
                if dest not in cache:cache[dest]=set(Page(dest).ids)
                assert unquote(parsed.fragment) in cache[dest],href
        assert not any('.qmd' in h for h in page.links if not urlsplit(h).scheme)
        assert all(i.get('alt') for i in page.images if 'arte-cap8-' in i.get('src',''))
        card=Page(web/'chapters/part-4/18-fichas-precipitacao-e-seca-meteorologica.html')
        assert expected<=set(card.ids)
        assert any(urlsplit(h).path.endswith('/07-precipitacao-secas-inundacoes-e-deslizamentos.html')
                   and urlsplit(h).fragment in ('', 'sec-precipitacao') for h in card.links)
        assert 'sec-precipitacao' in page.ids
        alias=(web/'chapters/part-2/06-precipitacao-secas-eventos-hidrologicos.html').read_text()
        assert '07-precipitacao-secas-inundacoes-e-deslizamentos.html' in alias
    print('Capítulo 7: 10 seções, 10 subseções, 16 figuras ativas, 4 artes arquivadas e 7 âncoras de fichas; citações e links válidos.'
          + (' HTML e retornos conferidos.' if rendered else ''))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--rendered',action='store_true')
    check(parser.parse_args().rendered)
