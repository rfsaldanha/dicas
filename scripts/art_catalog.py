"""Nomes editoriais e despachante das composições preservadas da obra.

O catálogo usa a ordem de leitura; os compositores preservam seus seletores de
produção. A tabela de migração torna explícita a correspondência entre ambos.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
from functools import lru_cache

ROOT=Path(__file__).resolve().parent.parent

@lru_cache(maxsize=1)
def watercolor_editions():
    """Pares de originais, independentes da migração de nomes editoriais."""
    return json.loads((ROOT/'assets/figures/aquarelas.json').read_text())

def current_raster(filename):
    """Resolve uma única edição. Artes arquivadas conservam a versão anterior."""
    return watercolor_editions().get(filename, filename)

def watercolor_credits(path, *, composition=None):
    """Metadados do original efetivamente incorporado ao SVG."""
    data = path.read_bytes()
    before = next((old for old, new in watercolor_editions().items() if new == path.name), None)
    if before is None:
        raise ValueError(f'Original sem registro em aquarelas.json: {path.name}')
    credits = {
        'watercolor': True,
        'raster': path.name,
        'prompt': path.with_suffix('.prompt.txt').name,
        'previous_raster': before,
        'original_dimensions_px': list(struct.unpack('>II', data[16:24])),
        'sha256_original': hashlib.sha256(data).hexdigest(),
        'tool': 'image_gen',
        'tool_version': 'Não informada pela ferramenta',
        'reference': 'assets/cover/territorio-e-cuidado-v5.png',
        'reference_delivery': 'Prévia do original anterior como guia de composição e nova capa como referência de nanquim e aquarela.',
    }
    if composition:
        credits['composition'] = str(Path(composition).resolve().relative_to(ROOT))
        credits['license'] = 'CC BY-NC-ND 4.0 para os arquivos autorais. Referências mantêm suas licenças.'
    return credits

@lru_cache(maxsize=1)
def names():
    return json.loads((ROOT/'assets/artwork-renames.json').read_text())['aliases']

@lru_cache(maxsize=1)
def names_pattern():
    return re.compile('|'.join(re.escape(k) for k in sorted(names(),key=len,reverse=True)))

def canonical_name(value):
    """Translate a historical filename or a metadata string once, not in stages."""
    direct=names().get(value)
    if direct is not None:return direct
    # Embedded bitmap/font data has no paths and must not enter the replacement.
    chunks=re.split(r'(data:[^;"\s]+;base64,[A-Za-z0-9+/=]+)',value)
    return ''.join(chunk if chunk.startswith('data:') else names_pattern().sub(lambda m:names()[m[0]],chunk) for chunk in chunks)

def refresh_catalog():
    path=ROOT/'assets/artwork-catalog.json';data=json.loads(path.read_text())
    import xml.etree.ElementTree as ET
    ns={'s':'http://www.w3.org/2000/svg'}
    for record in data['figures']:
        svg=ET.parse(ROOT/'assets/figures'/record['svg']).getroot()
        meta=svg.find('s:metadata',ns)
        if meta is not None and meta.text:
            try:provenance=json.loads(meta.text)
            except ValueError:continue
            if isinstance(provenance,dict):
                record['provenance']=provenance
                if provenance.get('raster') in watercolor_editions().values():
                    for key in ['refinement_prompt', 'source_prompt']:
                        if not provenance.get(key):
                            record.pop(key, None)
                for key in ['raster','prompt','source','source_prompt','refinement_prompt']:
                    value=provenance.get(key)
                    if isinstance(value,str) and (ROOT/'assets/figures'/value).is_file():record[key]=value
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    for chapter in sorted({r['chapter'] for r in data['figures']}):
        subset=[r for r in data['figures'] if r['chapter']==chapter]
        (ROOT/f'assets/figures/arte-cap{chapter:02d}-manifest.json').write_text(json.dumps(subset,ensure_ascii=False,indent=2)+'\n')

def build_chapter(chapter):
    """CLI receives editorial figure numbers, not historical production numbers."""
    records=json.loads((ROOT/f'assets/figures/arte-cap{chapter:02d}-manifest.json').read_text())
    requested={int(x) for x in sys.argv[1:]}
    known={r['figure_number'] for r in records}
    if requested-known:raise SystemExit('Figuras inexistentes: '+str(sorted(requested-known)))
    selected=[r for r in records if not requested or r['figure_number'] in requested]
    groups={}
    for record in selected:
        key=(record['production_script'],record['production_mode'])
        groups.setdefault(key,[]).append(record)
    env={**os.environ,'PYTHONPATH':str(ROOT/'scripts')+os.pathsep+os.environ.get('PYTHONPATH','')}
    for (script,mode),items in groups.items():
        if mode=='r':
            commands=[['Rscript',script]]
        elif mode=='revision':
            commands=[[sys.executable,script,str(chapter),'--figures',','.join(r['id'] for r in items)]]
        elif mode=='single':
            commands=[[sys.executable,script]]
        elif mode=='one':
            commands=[[sys.executable,script,r['production_number']] for r in items]
        else:
            commands=[[sys.executable,script,*[r['production_number'] for r in items]]]
        for command in commands:subprocess.run(command,cwd=ROOT,env=env,check=True)
    refresh_catalog()
