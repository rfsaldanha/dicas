#!/usr/bin/env python3
"""Compõe as sete aquarelas do capítulo 2 com textos e relações editáveis."""
from art_catalog import canonical_name
from pathlib import Path
from figure_style import write_svg
from render_figure import export_print
from xml.sax.saxutils import escape
import base64
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'assets/figures'


def label(x, y, lines, size=46, step=54, weight='normal'):
    if isinstance(lines, str):
        lines = [lines]
    spans = ''.join(f'<tspan x="{x}" dy="{0 if i == 0 else step}">{escape(line)}</tspan>' for i, line in enumerate(lines))
    return f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" font-weight="{weight}">{spans}</text>'


def picture(name, crop, x, y, w, h, outline=None):
    cx, cy, cw, ch = crop
    scale = min(w / cw, h / ch)
    left, top = x + (w - cw * scale) / 2, y + (h - ch * scale) / 2
    transform = f'translate({left} {top}) scale({scale}) translate({-cx} {-cy})'
    clip = (f'<path d="{outline}" transform="{transform}"/>' if outline else
            f'<rect x="{left}" y="{top}" width="{cw*scale}" height="{ch*scale}"/>')
    return (f'<defs><clipPath id="clip-{name}" clipPathUnits="userSpaceOnUse">{clip}</clipPath></defs>'
            f'<g id="{name}" clip-path="url(#clip-{name})"><use xlink:href="#aquarela" transform="{transform}"/></g>')


def line(d, dashed=False, arrow=True):
    dash = ' stroke-dasharray="9 11"' if dashed else ''
    marker = ' marker-end="url(#arrow)"' if arrow else ''
    return f'<path d="{d}" fill="none" stroke="#555" stroke-width="3.5" stroke-linejoin="round"{dash}{marker}/>'


def box(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="white" stroke="#888" stroke-width="2"/>'


def layout(number, sw, sh):
    if number == '01':
        slug, title, width, height = 'referencias', 'Duas finalidades para escolher a referência climática', 1800, 1810
        desc = (
            'Duas equipes ilustram a comparação com uma base histórica fixa e o planejamento com uma '
            'normal recente. Ambas exigem documentar período e método e avaliar exposição, '
            'vulnerabilidade e capacidade de resposta. Referência estatística não é limite de '
            'segurança. Cenas conceituais, sem dados observados. As equipes trabalham junto a bairros '
            'com prédios, casas e arborização; as estações ficam em áreas abertas.'
        )
        parts = [
            label(900, 65, 'Séries climáticas documentadas', 52),
            line('M900 95 V120 H450 V150'), line('M900 120 H1350 V150'),
            label(450, 205, 'Comparar com o passado', 48),
            label(1350, 205, 'Caracterizar um período recente', 48),
            picture('duas-equipes', (0, 80, sw, 820), 20, 245, 1760, 940),
            label(450, 1215, 'Base histórica mantida fixa', 46, weight='bold'),
            label(1350, 1215, 'Normal climatológica recente', 46, weight='bold'),
            label(450, 1285, ['Como as condições mudaram', 'em relação à mesma referência?'], 43),
            label(1350, 1285, ['Que condições descrevem o período', 'usado no planejamento?'], 43),
            line('M450 1370 V1420 H900', arrow=False), line('M1350 1370 V1420 H900 V1480'),
            box(120, 1500, 1560, 140),
            label(900, 1555, 'Documentar período e método', 48),
            label(900, 1610, 'Avaliar exposição, vulnerabilidade e capacidade de resposta', 43),
            label(900, 1715, 'Referência estatística não é limite de segurança', 46),
        ]
    elif number == '02':
        slug, title, width, height = 'cascatas', 'Eventos combinados e efeitos em cascata', 1800, 2070
        desc = ('À esquerda, calor e fumaça atingem um bairro urbano hipotético, com edifícios, casas e comércio, ao mesmo tempo. À direita, uma inundação se ramifica em interrupção de acesso e falha de energia, comprometendo chegada de equipes e insumos, equipamentos e comunicação. Os caminhos convergem na redução da capacidade operacional de uma unidade com prédio intacto.')
        parts = [
            label(450, 65, 'Eventos combinados', 54), label(1350, 65, 'Efeitos em cascata', 54),
            picture('dois-paineis', (0, 0, sw, sh), 20, 110, 1760, 1174),
            label(450, 1370, ['Calor e fumaça', 'podem coincidir'], 50),
            label(450, 1535, ['Combinações também podem', 'ocorrer em sequência.'], 44),
            label(450, 1740, ['Não se presume uma soma', 'dos efeitos isolados.'], 42),
            label(1350, 1360, 'Inundação', 48),
            line('M1350 1390 V1420 H1110 V1450'), line('M1350 1420 H1600 V1450'),
            label(1110, 1500, ['Acesso', 'interrompido'], 44),
            label(1600, 1500, ['Falha de', 'energia'], 44),
            line('M1110 1585 V1615'), line('M1600 1585 V1600'),
            label(1110, 1670, ['Equipes e insumos', 'não chegam'], 40),
            label(1600, 1640, ['Equipamentos', 'e comunicação', 'afetados'], 40, step=48),
            line('M1110 1750 V1790 H1350', arrow=False), line('M1600 1750 V1790 H1350 V1830'),
            label(1350, 1885, ['Capacidade operacional', 'reduzida'], 44),
            label(900, 2010, 'Prédio intacto não garante serviço funcionando. Caminhos hipotéticos.', 40),
        ]
    elif number == '07':
        slug, title, width, height = 'grades', 'Dados em grade: organização e limites de interpretação', 1800, 1840
        desc = ('Três cenas distinguem uma estação meteorológica, uma malha sobre um território hipotético com prédios, casas, quadras e áreas verdes e ambientes diversos dentro de uma célula. A malha não pressupõe instrumento em cada célula nem valor idêntico em cada residência. Camadas ilustram momentos distintos, sem temperaturas ou escala quantitativa.')
        parts = [
            label(300, 60, ['Observação', 'em um ponto'], 47),
            label(900, 60, ['Valores organizados', 'em uma malha'], 47),
            label(1500, 60, ['Ambientes dentro', 'de uma célula'], 47),
            picture('territorio', (0, 0, sw, 715), 20, 150, 1760, 805),
            '<rect x="660" y="220" width="480" height="600" fill="white" fill-opacity="0.12" stroke="#333" stroke-width="3"/>',
        ]
        for x in range(780, 1140, 120):
            parts.append(line(f'M{x} 220 V820', arrow=False))
        for y in range(340, 820, 120):
            parts.append(line(f'M660 {y} H1140', arrow=False))
        parts += [
            '<rect x="900" y="460" width="120" height="120" fill="none" stroke="#222" stroke-width="7"/>',
            line('M1020 460 L1240 350', dashed=True, arrow=False),
            label(900, 1025, 'O método de produção varia conforme o produto.', 44),
            box(130, 1075, 1540, 185),
            label(900, 1140, ['O valor pode representar um ponto, uma média', 'ou outra operação: conferir os metadados.'], 46),
            label(900, 1340, 'Momentos distintos de uma mesma variável', 48),
            picture('camadas-temporais', (0, 715, sw, 230), 30, 1380, 1740, 265),
            label(900, 1700, 'Célula não é medição em cada residência. Mais zoom não cria observações.', 41),
        ]
    elif number == '03':
        slug, title, width, height = 'atendimento', 'Necessidade, acesso e oferta condicionam o atendimento observado', 1800, 1900
        desc = (
            'Três cenas hipotéticas mostram procura por cuidado, acesso e oferta interrompidos e '
            'necessidades diversas após deslocamento. Precisar de cuidado, conseguir procurá-lo e ter '
            'atendimento registrado são situações diferentes. Menos consultas não comprovam menor '
            'adoecimento. Unidades de saúde, prédios residenciais, comércio e vias de um bairro urbano '
            'compõem os cenários.'
        )
        parts = [
            label(300, 65, ['Necessidade e procura', 'por cuidado'], 47),
            label(900, 65, ['Oferta e acesso', 'comprometidos'], 47),
            label(1500, 65, ['Mudança do perfil', 'de necessidade'], 47),
            picture('pressoes-sobre-rede', (0, 0, sw, 745), 20, 170, 1760, 855),
            label(300, 1100, ['Precisar de cuidado', 'Conseguir procurá-lo', 'Ter atendimento registrado'], 38, step=67),
            label(900, 1120, ['O serviço funciona?', 'A população consegue chegar?'], 38, step=85),
            label(1500, 1120, ['Retomar tratamentos', 'Acolher pessoas deslocadas'], 38, step=85),
            picture('registro', (0, 755, sw, 269), 30, 1350, 1740, 305),
            label(1170, 1460, ['Os registros dependem do cuidado', 'que conseguiu ocorrer.'], 46),
            box(100, 1700, 1600, 110),
            label(900, 1770, 'Menos consultas não comprovam menor adoecimento.', 48),
        ]
    elif number == '04':
        slug, title, width, height = 'adaptacao', 'Acompanhamento, continuidade do cuidado e adaptação contínua', 1800, 2070
        desc = (
            'Quatro cenas ilustram preparação de uma unidade, continuidade do cuidado em território com '
            'acesso difícil, acompanhamento e recuperação do acesso e avaliação participativa. Setas '
            'pontilhadas retornam da avaliação à preparação e à continuidade. Calor e abastecimento '
            'irregular lembram mudanças graduais e eventos recorrentes. As ações podem coexistir. As '
            'ações ocorrem em bairro urbano com edifícios, casas, vias, unidade de saúde e acesso '
            'residencial.'
        )
        # Limites no original v2 (1536 × 1024), seguindo os espaços entre
        # aquarelas. A vegetação da faixa lateral avança à direita no rodapé;
        # uma janela retangular corta suas folhas ou as repete na avaliação.
        strip_outline = 'M0 0 H170 V860 L179 907 L197 939 L216 957 V1024 H0 Z'
        evaluation_outline = (
            'M170 514 H818 V624 L829 664 L832 784 L838 808 L830 900 V1024 '
            'H216 V957 L197 939 L179 907 L170 860 Z'
        )
        recovery_outline = (
            'M818 518 H1536 V1024 H830 V900 L838 808 L832 784 L829 664 L818 624 Z'
        )
        parts = [
            label(625, 85, 'Preparar', 52),
            label(1400, 65, ['Sustentar a continuidade', 'do cuidado'], 46),
            picture('condicoes-graduais', (0, 0, 216, sh), 10, 170, 210, 1410,
                    outline=strip_outline),
            picture('preparacao', (170, 0, 648, 514), 270, 200, 710, 500),
            picture('continuidade', (818, 0, 718, 518), 1035, 200, 725, 500),
            box(340, 775, 1380, 130),
            label(1030, 830, ['Acompanhamento do território', 'e dos serviços'], 46),
            line('M625 705 V760', arrow=False), line('M1400 705 V760', arrow=False),
            label(625, 1040, 'Avaliar e adaptar', 50),
            label(1400, 1010, ['Acompanhar e recuperar', 'o acesso'], 46),
            picture('avaliacao', (170, 514, 668, 510), 270, 1120, 710, 535,
                    outline=evaluation_outline),
            picture('recuperacao', (818, 518, 718, 506), 1035, 1120, 725, 535,
                    outline=recovery_outline),
            line('M500 985 H245 V155 H625 V185', dashed=True),
            line('M750 985 V950 H1780 V155 H1400 V185', dashed=True),
            label(900, 1750, 'A proteção alcançou quem enfrentava maiores barreiras?', 46),
            label(900, 1840, 'Reabrir uma unidade não garante recuperar o acesso.', 46),
            label(900, 1920, 'Ações podem coexistir; considerar eventos recorrentes e mudanças graduais.', 40),
            label(900, 2020, 'Setas pontilhadas: revisão da preparação e da continuidade a partir da avaliação.', 38),
        ]
    elif number == '05':
        slug, title, width, height = 'horizontes', 'Informação e decisões em diferentes horizontes de planejamento', 1800, 1930
        desc = (
            'Três cenas distinguem comunicação e preparação em horas a dias, organização de equipes e '
            'insumos em semanas a meses e adaptação dos serviços ao longo de anos. Uma faixa comum '
            'conecta avaliação e revisão contínuas aos três horizontes. Cenários representam futuros '
            'possíveis, sem probabilidades atribuídas. Prédios e quadras urbanas aparecem nas janelas e '
            'ao redor da unidade de saúde.'
        )
        parts = [
            label(900, 70, 'Que decisão precisa ser tomada e por quem?', 51),
            label(300, 210, 'Horas a dias', 51),
            label(900, 210, 'Semanas a meses', 51),
            label(1500, 210, 'Anos', 51),
            label(300, 295, ['Previsão e', 'funcionamento atual'], 43),
            label(900, 295, ['Sazonalidade', 'e capacidade'], 43),
            label(1500, 295, ['Séries, infraestrutura', 'e cenários'], 43),
            picture('tres-horizontes', (0, 120, sw, 700), 20, 395, 1760, 805),
            label(300, 1280, ['Comunicar', 'e preparar'], 47),
            label(900, 1280, ['Organizar equipes', 'e insumos'], 47),
            label(1500, 1280, 'Adaptar serviços', 47),
            label(1500, 1360, ['Cenários: futuros possíveis,', 'sem probabilidades atribuídas'], 35, step=45),
            line('M300 1410 V1470', arrow=False),
            line('M900 1410 V1470', arrow=False),
            line('M1500 1430 V1470', arrow=False),
            box(80, 1485, 1640, 205),
            label(900, 1555, 'Contínuo', 48, weight='bold'),
            label(900, 1620, ['Avaliar acesso, cobertura e resultados;', 'rever prioridades em todos os horizontes'], 44),
            label(900, 1790, 'Responsabilidades, comunicação, recursos e protocolo', 46),
        ]
    elif number == '06':
        slug, title = 'indicadores', 'Cinco dimensões de análise e os impactos em desastres como domínio transversal'
        width, height = 1800, 1450
        desc = ('Cinco módulos ilustram perigo, exposição, vulnerabilidade e proteção, efeitos em saúde '
                'e resposta e capacidade. Uma faixa transversal associa os registros de desastres a '
                'danos humanos, materiais e institucionais. A proteção pode modificar o contato, '
                'a vulnerabilidade e a resposta. Cenas conceituais.')
        parts = []
        scenes = [
            ('perigo', (0, 0, 768, 348), 310, 25, 'Perigo', 'Qual fenômeno?'),
            ('exposicao', (768, 0, 768, 348), 900, 25, 'Exposição', 'Quem teve contato?'),
            ('vulnerabilidade', (0, 350, 768, 318), 1490, 25, 'Vulnerabilidade e proteção', 'O que agrava ou protege?'),
            ('saude', (768, 350, 768, 318), 605, 470, 'Efeitos em saúde', 'Que agravos ocorreram?'),
            ('resposta', (768, 670, 768, 354), 1195, 470, 'Resposta e capacidade', 'Quem recebeu cuidado?'),
        ]
        for name, crop, x, y, heading, question in scenes:
            parts.extend([box(x - 280, y, 560, 415), label(x, y + 65, heading, 41, weight='bold'),
                          picture(name, crop, x - 260, y + 90, 520, 235),
                          label(x, y + 375, question, 44)])
        parts.extend([
            label(900, 967, 'A proteção modifica o contato, a vulnerabilidade e a resposta.', 45),
            box(30, 1030, 1740, 370),
            picture('impacto', (0, 670, 768, 354), 65, 1060, 590, 300),
            label(1200, 1130, 'Impactos em desastres', 54, weight='bold'),
            label(1200, 1210, ['Registros de danos humanos, materiais',
                               'e institucionais podem atravessar',
                               'várias dimensões.'], 47),
        ])
    else:
        raise SystemExit('Arte ainda não configurada: ' + number)
    return slug, title, width, height, desc, parts


def compose(number):
    version = 'v2'
    source = ART / canonical_name(f'arte-cap2-{number}-{version}.png')
    data = source.read_bytes()
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    sw, sh = struct.unpack('>II', data[16:24])
    slug, title, width, height, desc, parts = layout(number, sw, sh)
    encoded = base64.b64encode(data).decode('ascii')
    svg = ART / canonical_name(f'arte-cap2-{number}-{slug}.svg')
    out = ART / canonical_name(f'arte-cap2-{number}-{slug}-print.png')
    document = canonical_name(f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>
<metadata>Elaboração para esta obra. Ilustração: ferramenta integrada image_gen. Prompt: arte-cap2-{number}-{version}.prompt.txt. Referência visual: aquarela-grafite-nanquim.png, fornecida pelo autor e apresentada na conversa. Montagem: scripts/production/serie02_art.py {number}. Licença: a mesma dos textos autorais da obra.</metadata>
<defs><image id="aquarela" width="{sw}" height="{sh}" xlink:href="data:image/png;base64,{encoded}"/><marker id="arrow" markerWidth="16" markerHeight="14" refX="14" refY="7" orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0 L16 7 L0 14 Z" fill="#555"/></marker></defs>
<rect width="{width}" height="{height}" fill="white"/>
<g font-family="Libertinus Serif, Georgia, serif" fill="#353535">''')
    write_svg(svg, document + '\n'.join(parts) + '</g></svg>\n')
    export_print(svg, out)
    print(svg.relative_to(ROOT))
    print(out.relative_to(ROOT))


if __name__ == '__main__':
    compose(sys.argv[1])
