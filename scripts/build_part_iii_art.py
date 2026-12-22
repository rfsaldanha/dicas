#!/usr/bin/env python3
"""Compõe as novas figuras da Parte III com originais e rótulos editáveis.

Uso: python scripts/build_part_iii_art.py [12 13 14 15 16] [--integrate]
As aquarelas originais são geradas separadamente por image_gen; nenhuma imagem
de outro capítulo é utilizada. --vector-only exporta somente os esquemas.
"""
from art_catalog import canonical_name
import argparse
import base64
import hashlib
import json
import re
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape
from PIL import Image
from render_figure import export_print

ROOT=Path(__file__).resolve().parent.parent
ART=ROOT/'assets/figures'
SPECS=ART/'parte-iii-artes.json'
INK,GREEN,BLUE,TERRA='#303B36','#536B50','#597482','#AE6B50'
SAND,PALE='#F3F0E8','#EEF2F4'

def lines(value,width=29):
    return textwrap.wrap(value,width=width,break_long_words=False,break_on_hyphens=False) or ['']

def text(x,y,value,size=48,width=29,weight=400,anchor='middle',fill=INK):
    ls=lines(value,width) if isinstance(value,str) else value
    body=''.join(f'<tspan x="{x}" dy="{0 if i==0 else size*1.22}">{escape(line)}</tspan>' for i,line in enumerate(ls))
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}">{body}</text>'

def arrow(d,dashed=False):
    dash=' stroke-dasharray="12 10"' if dashed else ''
    return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="3" marker-end="url(#arrow)"{dash}/>'

def panel(x,y,w,h,title,body,fill=SAND):
    title_lines=lines(title,int(w/29))
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="#98A29B" stroke-width="2"/>'
            +text(x+w/2,y+67,title_lines,size=52,weight=700)
            +text(x+w/2,y+95+len(title_lines)*64,body,width=int(w/26)))

def footer(value,y):
    ls=lines(value,73)
    return f'<path d="M70 {y-65} H1730" stroke="#9DA69F" stroke-width="2"/>'+text(900,y,ls,size=45),y+len(ls)*56+40

def compose(r):
    items=r['items'];kind=r['kind'];p=[];defs='';raster=None
    if 'scene' in r:
        raster=ART/canonical_name(f"revisao-cap{r['chapter']}-{r['production_number']}-{r['slug']}-{r.get('raster_version','v1')}.png")
        w,h=Image.open(raster).size
        assert w*25.4/117>=300, f'Original insuficiente: {raster}'
        data=base64.b64encode(raster.read_bytes()).decode()
        p.append(f'<image x="35" y="15" width="1730" height="1000" preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{data}"/>')
        cell=1660/len(items)
        for i,(a,b) in enumerate(items):p.append(panel(70+i*cell,1040,cell-20,400,a,b,PALE if i%2 else SAND))
        tail,height=footer(r['footer'],1555);p.append(tail)
    elif kind=='risk':
        for (x,y),(a,b) in zip([(60,40),(950,40),(60,780),(950,780)],items):
            p.append(panel(x,y,790,260,a,b))
        p.append(f'<ellipse cx="900" cy="540" rx="315" ry="125" fill="{PALE}" stroke="{BLUE}" stroke-width="3"/>')
        p.append(text(900,535,'Risco de efeitos',size=56,weight=700));p.append(text(900,600,'Relações no território',size=45))
        for d in ['M455 300 L710 440','M1345 300 L1090 440','M455 780 L710 640','M1345 780 L1090 640']:p.append(arrow(d))
        tail,height=footer(r['footer'],1150);p.append(tail)
    elif kind in ('flow','timeline','cascade','supply','cycle'):
        # A vertical course keeps type readable at the width of the printed book.
        for i,(a,b) in enumerate(items):
            y=45+i*260
            p.append(f'<circle cx="140" cy="{y+94}" r="22" fill="{GREEN}"/>')
            p.append(text(230,y+60,a,size=54,weight=700,anchor='start',width=48))
            p.append(text(230,y+135,b,size=49,anchor='start',width=47))
            if i<len(items)-1:p.append(arrow(f'M140 {y+122} V{y+225}'))
        last=45+(len(items)-1)*260
        if kind=='cycle':p.append(arrow(f'M1630 {last+110} H1725 V80 H1630',True))
        if kind=='cascade':
            p.append(text(1610,110,'Abrir',size=43));p.append(arrow(f'M1610 150 V{last+140}',True))
        tail,height=footer(r['footer'],last+300);p.append(tail)
    elif kind=='standard':
        p.extend([panel(50,40,800,280,*items[0]),panel(950,40,800,280,*items[2]),panel(480,410,840,280,*items[1],fill=PALE)])
        p.extend([arrow('M450 320 L690 400'),arrow('M1350 320 L1110 400')])
        p.append(panel(50,800,800,220,'Taxa padronizada A','Taxas etárias × pesos comuns'))
        p.append(panel(950,800,800,220,'Taxa padronizada B','Taxas etárias × pesos comuns'))
        p.extend([arrow('M690 690 L450 790'),arrow('M1110 690 L1350 790')])
        tail,height=footer(r['footer'],1130);p.append(tail)
    elif kind in ('converge','network','counterfactual'):
        p.extend([panel(60,40,800,320,*items[0]),panel(940,40,800,320,*items[1])])
        p.extend([arrow('M460 360 L700 485'),arrow('M1340 360 L1100 485')])
        p.append(panel(360,500,1080,300,*items[2],fill=PALE))
        if kind=='network':p.extend([arrow('M360 650 H100 V200 H50',True),arrow('M1440 650 H1700 V390',True)])
        tail,height=footer(r['footer'],910);p.append(tail)
    elif kind=='equation':
        p.append(panel(40,40,780,300,*items[0]));p.append(panel(980,40,780,300,*items[1]))
        p.append(text(900,215,'−',size=95))
        p.append(arrow('M900 375 V470'))
        p.append(panel(360,490,1080,280,*items[2],fill=PALE))
        tail,height=footer(r['footer'],885);p.append(tail)
    elif kind=='map':
        # Unlabelled schematic cells carry no empirical classes or magnitudes.
        for row in range(3):
            for col in range(3):
                x,y=70+col*175,100+row*175
                fill='url(#missing)' if (row,col)==(1,1) else '#F3F0E8'
                p.append(f'<rect x="{x}" y="{y}" width="168" height="168" fill="{fill}" stroke="{INK}" stroke-width="2"/>')
        defs+='<pattern id="missing" width="18" height="18" patternUnits="userSpaceOnUse"><rect width="18" height="18" fill="white"/><path d="M0 18 L18 0" stroke="#9DA69F" stroke-width="2"/></pattern>'
        p.append(text(330,690,'Esquema de unidades',size=45));p.append(text(330,752,'Hachura: sem dado',size=43))
        for i,(a,b) in enumerate(items):
            p.append(text(750,100+i*190,a,size=52,weight=700,anchor='start',width=34))
            p.append(text(750,167+i*190,b,size=48,anchor='start',width=33))
        tail,height=footer(r['footer'],970);p.append(tail)
    elif kind=='columns' or len(items)==3:
        cell=1680/len(items)
        for i,(a,b) in enumerate(items):
            x=60+i*cell
            p.append(f'<path d="M{x+15} 70 H{x+cell-30}" stroke="{GREEN if i%2==0 else BLUE}" stroke-width="9"/>')
            p.append(text(x+cell/2-10,155,a,size=54,width=17,weight=700))
            p.append(text(x+cell/2-10,320,b,size=50,width=18))
        tail,height=footer(r['footer'],670);p.append(tail)
    else:
        cols=2
        for i,(a,b) in enumerate(items):p.append(panel(60+(i%cols)*870,40+(i//cols)*365,810,325,a,b,PALE if i%2 else SAND))
        tail,height=footer(r['footer'],40+((len(items)+1)//2)*365+85);p.append(tail)
    basename=canonical_name(f"revisao-cap{r['chapter']}-{r['production_number']}-{r['slug']}")
    meta={**r,'svg':basename+'.svg','print':basename+'-print.png','width':1800,'height':height,'print_width_mm':117,'watercolor':bool(raster),'conceptual':True,'author':'Raphael de Freitas Saldanha; direção editorial e composição','license':'CC BY-NC-ND 4.0 para arquivos autorais; referências mantêm suas licenças.','composition':'scripts/build_part_iii_art.py','font':'Source Sans 3; fontes incorporadas'}
    if raster:
        meta.update(raster=raster.name,prompt=raster.with_suffix('.prompt.txt').name,tool='image_gen',tool_version='Não informada pela ferramenta',original_dimensions_px=[w,h],sha256_original=hashlib.sha256(raster.read_bytes()).hexdigest(),min_effective_raster_ppi=round(w*25.4/117,1))
    font=''
    for name,weight in [('Regular',400),('Bold',700)]:
        data=base64.b64encode((ROOT/f'assets/fonts/SourceSans3-{name}.woff2').read_bytes()).decode()
        font+=f'@font-face{{font-family:"Source Sans 3";font-weight:{weight};src:url("data:font/woff2;base64,{data}") format("woff2");}}'
    defs+=f'<marker id="arrow" markerWidth="16" markerHeight="14" refX="14" refY="7" orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0 L16 7 L0 14 Z" fill="{INK}"/></marker>'
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="{height}" viewBox="0 0 1800 {height}" role="img" aria-labelledby="title desc">
<title id="title">{escape(r['title'])}</title><desc id="desc">{escape(r['alt'])}</desc>
<metadata>{escape(json.dumps(meta,ensure_ascii=False))}</metadata><style id="parte-iii-fonts">{font}</style><defs>{defs}</defs>
<rect width="1800" height="{height}" fill="white"/><g font-family="'Source Sans 3', sans-serif" fill="{INK}">{''.join(p)}</g></svg>'''
    (ART/meta['svg']).write_text(svg)
    export_print(ART/meta['svg'],ART/meta['print'],width=1800,require_raster=bool(raster))
    return meta

def figure(r):
    marker=f"<!-- ARTE REVISÃO CAP{r['chapter']}-{r['production_number']}: finalidade e montagem em assets/figures/parte-iii-artes.json; composição scripts/build_part_iii_art.py. -->"
    link=r.get('link', '')
    source=f"[Fonte: elaboração conceitual a partir de {r['citations']}. "+('Cena hipotética; aquarela com auxílio de IA e composição autoral.' if r['watercolor'] else 'Esquema didático, sem dados observados.')+"]{.figure-source}"
    return f'''{marker}

{link}

::: {{.figure-with-source}}

![{r['title']}](../../assets/figures/{r['svg']}){{#{r['id']} fig-alt="{r['alt']}" width="100%" print-src="{r['print']}" print-width="117mm"}}

{source}

:::
'''

def integrate(records):
    for chapter in sorted({r['chapter'] for r in records}):
        p=next((ROOT/'chapters/part-3').glob(f'{chapter:02d}-*.qmd'));s=p.read_text()
        for r in [r for r in records if r['chapter']==chapter]:
            if f'<!-- ARTE REVISÃO CAP{chapter}-{r["production_number"]}:' in s:continue
            block=figure(r)
            if r['replace']=='mermaid':
                pattern=r'```\{mermaid\}\n(?:(?!```)[\s\S])*?label: '+re.escape(r['id'])+r'(?:(?!```)[\s\S])*?```'
                s,n=re.subn(pattern,lambda m:block,s,count=1);assert n==1,r['id']
            elif r['replace']:
                pattern=r'!\[[^\n]+\]\([^\n]+\)\{#'+re.escape(r['id'])+r'[^\n]*\}\n\n\[Fonte[^\n]+\n'
                s,n=re.subn(pattern,lambda m:block,s,count=1);assert n==1,r['id']
            else:
                heading=r['section'];start=s.index(heading);level=len(heading.split(' ')[0])
                m=re.search(r'(?m)^#{1,'+str(level)+r'} ',s[start+len(heading):])
                end=start+len(heading)+m.start() if m else len(s)
                s=s[:end].rstrip()+'\n\n'+block+'\n'+s[end:]
        p.write_text(s)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('chapters',nargs='*',type=int)
    parser.add_argument('--vector-only',action='store_true')
    parser.add_argument('--integrate',action='store_true')
    parser.add_argument('--integrate-only',action='store_true')
    parser.add_argument('--figures',help='Identificadores separados por vírgulas para recomposição seletiva')
    args=parser.parse_args()
    specs=json.loads(SPECS.read_text())
    specs=[r for r in specs if not args.chapters or r['chapter'] in args.chapters]
    if args.figures:
        requested=set(args.figures.split(','))
        unknown=requested-{r['id'] for r in specs}
        if unknown: raise SystemExit('Figuras desconhecidas: '+str(sorted(unknown)))
        specs=[r for r in specs if r['id'] in requested]
    for ch in sorted({r['chapter'] for r in specs}):
        manifest=ART/canonical_name(f'revisao-cap{ch}-manifest.json')
        records={r['id']:r for r in json.loads(manifest.read_text())} if manifest.exists() else {}
        if not args.integrate_only:
            for r in specs:
                if r['chapter']!=ch or (args.vector_only and 'scene' in r):continue
                records[r['id']]=compose(r)
                print(records[r['id']]['svg'],flush=True)
            manifest.write_text(json.dumps(list(records.values()),ensure_ascii=False,indent=2)+'\n')
        if args.integrate or args.integrate_only:
            chosen=[records[r['id']] for r in specs if r['chapter']==ch]
            integrate(chosen)

if __name__=='__main__':main()
