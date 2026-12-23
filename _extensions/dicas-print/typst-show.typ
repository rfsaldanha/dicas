
// O sumário deste projeto já ocupa uma posição editorial explícita entre os
// elementos pré-textuais. Suprime apenas o sumário automático do modelo.
#show outline: it => if it.title == auto { none } else { it }

// Verso da folha de rosto, com créditos editoriais e área reservada para
// a ficha catalográfica. Os campos ainda não atribuídos permanecem explícitos.
#let copyright-page = [
  #set text(size: 9pt)
  #set par(first-line-indent: 0pt, leading: 0.35em, spacing: 0.6em)

  #block(width: 100%)[
    #grid(
      columns: (38mm, 1fr),
      column-gutter: 4mm,
      row-gutter: 2mm,
      align: (left + top, left + top),
      [*Direitos autorais*], [© 2026 Raphael de Freitas Saldanha],
      [*Créditos editoriais*], [Raphael de Freitas Saldanha],
      [*Editora*], [Edição do autor],
      [*ISBN*], [Não atribuído],
      [*Impressão*], [UICLAP],
    )

    #v(6mm)

    Esta publicação e seu código-fonte estão disponíveis em
    #link("https://github.com/rfsaldanha/dicas")[github.com/rfsaldanha/dicas].
    O texto e as ilustrações autorais seguem a licença
    #link("https://creativecommons.org/licenses/by-nc-nd/4.0/deed.pt-br")[CC BY-NC-ND 4.0].
    O código do projeto está sob a
    #link("https://github.com/rfsaldanha/dicas/blob/main/LICENSE-CODE")[GPL-3.0].
    Os materiais de terceiros mantêm suas próprias condições de uso.

    #v(6mm)

    #block(
      width: 100%,
      height: 80mm,
      inset: 0mm,
      stroke: 0.6pt + black,
    )[]

    #v(2mm)

    #set text(size: 8pt)
    #align(center)[Espaço reservado para a ficha catalográfica]
  ]
]

// A rubrica textual distingue o tipo de box também na impressão monocromática.
#let callout(
  body: [],
  title: "Destaque",
  background_color: rgb("#f5f5f5"),
  icon: none,
  icon_color: black,
  body_background_color: white,
) = block(
  breakable: true,
  width: 100%,
  inset: (left: 10pt, right: 9pt, y: 9pt),
  fill: luma(247),
  stroke: (left: 0.8pt + luma(80)),
  above: 10pt,
  below: 10pt,
)[
  #set par(first-line-indent: 0pt, spacing: 0.5em)
  #block(below: 5pt, sticky: true)[
    #text(font: "Source Sans 3", size: 10pt, weight: "semibold", title)
  ]
  #body
]

// Folha de rosto e verso são páginas próprias; a capa colorida é separada.
#let dicas-title-page() = page(margin: 0mm, header: none, footer: none)[
  #place(top + left, dx: 25mm, dy: 30mm)[
    #block(width: 117mm)[
      #set text(font: "Libertinus Serif", size: 25pt, weight: "regular", fill: black)
      #set par(justify: false, leading: 5pt)
      Dados e Indicadores \
      de Clima e Ambiente \
      para a Saúde
      #v(12mm)
      #text(font: "Source Sans 3", size: 11pt)[$for(by-author)$$it.name.literal$$sep$, $endfor$]
    ]
  ]
  #place(bottom + left, dx: 25mm, dy: -24mm)[
    #set text(font: "Source Sans 3", size: 9pt)
    #set par(justify: false, leading: 3pt)
    Brasil · Edição do autor
  ]
]

// Aberturas de parte: composição própria, em escala de cinza, com forte
// contraste entre o algarismo romano, a rubrica editorial e o título. A
// identificação parte do título gerado pelo Quarto, preservando o elemento
// heading original para o sumário e para a navegação interna do PDF.
#let dicas-part-counter = counter("dicas-part-counter")

#let dicas-is-part-title(body) = {
  let value = content-to-string(body)
  value.starts-with("Parte ")
}

#let dicas-is-list-title(body) = {
  let value = content-to-string(body)
  value == "Lista de figuras" or value == "Lista de quadros e tabelas"
}

#let dicas-part-opening(it) = {
  pagebreak(to: "odd")
  let full-title = content-to-string(it.body)
  dicas-part-counter.step()
  context {
    let short-title = full-title.replace(regex("^Parte\s+[IVXLCDM]+\s+[-–—]+\s+"), "")
    set par(justify: false, first-line-indent: 0pt, leading: 5pt)
    block(width: 100%, height: 100%, breakable: false)[
      #place(top + left, dy: 30mm)[
        #block(width: 100%)[
          #text(font: "Source Sans 3", size: 10pt, tracking: 0.06em)[
            PARTE #numbering("I", dicas-part-counter.get().first())
          ]
          #v(7mm)
          #line(length: 28mm, stroke: 0.5pt + luma(90))
          #v(8mm)
          #text(font: "Libertinus Serif", size: 25pt, weight: "regular", short-title)
        ]
      ]
      #place(bottom + left, dy: -6mm)[
        #text(font: "Source Sans 3", size: 8pt, fill: luma(70))[
          Dados e Indicadores de Clima e Ambiente para a Saúde
        ]
      ]
    ]
  }
}

// Composição local: uma única camada controla título, entrelinha e aberturas.
#let dicas-book(body) = {
  set document(
    title: "$title$",
    author: "$for(by-author)$$it.name.literal$$sep$, $endfor$",
  )
  set text(font: "Libertinus Serif", size: 10.5pt, fill: black, lang: "pt")
  set par(justify: true, first-line-indent: 1em, leading: 6.125pt, spacing: 0.65em)
  set heading(numbering: "1.1", supplement: "Capítulo")
  set figure(numbering: num => numbering("1.1", counter(heading).get().first(), num))
  set math.equation(numbering: num => numbering("(1.1)", counter(heading).get().first(), num))
  show terms: set par(first-line-indent: 0pt)
  show figure: set align(center)
  show figure: set block(spacing: 10pt)
  show figure.where(caption: none): set figure(outlined: false)
  dicas-title-page()
  page(header: none, footer: none)[#align(bottom, copyright-page)]
  body
}

#show: body => dicas-book(body)

// Nas remissões, o ponto pertence à frase, não ao número do capítulo.
#show ref: it => {
  if it.element != none and it.element.func() == heading and it.element.level == 1 {
    show regex("\\.$$"): none
    it
  } else {
    it
  }
}

// Vinhetas dos capítulos 1 a 16, identificadas pelo título editorial.
#let dicas-chapter-openings = (
  "Exposição e vulnerabilidade socioambiental": (
    source: "assets/openings/cap12-abertura-exposicao-vulnerabilidade-print.png",
    alt: "Moradores circulam por trechos ensolarados e arborizados de um bairro com comércio, ponto de ônibus, córrego e unidade de saúde.",
  ),
  "Efeitos na saúde: mensuração e atribuição": (
    source: "assets/openings/cap13-abertura-efeitos-saude-print.png",
    alt: "Uma rua liga as moradias a uma unidade de saúde com rampa. À direita, uma ambulância está estacionada diante de um hospital.",
  ),
  "Resiliência dos sistemas de saúde": (
    source: "assets/openings/cap14-abertura-resiliencia-saude-print.png",
    alt: "A unidade de saúde tem rampa livre, painéis solares na cobertura, reservatório elevado e abrigo técnico. Pessoas conversam à sombra de uma árvore.",
  ),
  "Comunicação de risco em saúde e clima": (
    source: "assets/openings/cap16-abertura-comunicacao-risco-print.png",
    alt: "Moradores conversam em roda na praça entre o centro comunitário e a unidade de saúde. Há um quadro de avisos e uma antena de rádio.",
  ),
  "Análise de situação de saúde e decisão pública": (
    source: "assets/openings/cap15-abertura-indicador-decisao-print.png",
    alt: "Pedestres atravessam a ponte entre dois bairros. Na margem do rio, uma via acompanha a praça arborizada e os edifícios públicos.",
  ),
  "Clima, ambiente e saúde pública": (
    source: "assets/openings/cap01-abertura-clima-ambiente-saude-print.png",
    alt: "Pedestres e ciclistas passam diante de uma unidade de saúde sob o sol. Uma ponte atravessa o rio e, na outra margem, chove sobre parte do bairro.",
  ),
  "Mudança climática, planejamento e resposta do SUS": (
    source: "assets/openings/cap02-abertura-planejamento-resposta-sus-print.png",
    alt: "Uma rua molhada passa diante de uma unidade de saúde com rampa, entrada coberta, jardim de chuva e reservatório elevado. Pessoas chegam ao prédio enquanto chove ao longe.",
  ),
  "Dados, variáveis, índices e indicadores": (
    source: "assets/openings/cap03-abertura-dados-indicadores-print.png",
    alt: "Em um gramado aberto, um abrigo meteorológico, um pluviômetro e um mastro com sensores de vento ficam afastados das árvores e dos edifícios do outro lado do rio.",
  ),
  "Integração de dados: espaço, tempo e qualidade": (
    source: "assets/openings/cap04-abertura-espaco-tempo-qualidade-print.png",
    alt: "Duas estações de observação ocupam terrenos abertos em diferentes altitudes. O rio percorre o vale entre a encosta arborizada, as lavouras e o bairro.",
  ),
  "Seleção de fontes e qualificação de indicadores": (
    source: "assets/openings/cap05-abertura-fontes-fichas-print.png",
    alt: "Uma estação meteorológica ocupa um gramado aberto. Uma pessoa verifica um sensor junto ao rio. Na outra margem, há uma cabine de monitoramento e uma unidade de saúde.",
  ),
  "Temperatura e condições térmicas": (
    source: "assets/openings/cap06-abertura-temperatura-condicoes-termicas-print.png",
    alt: "Um pedestre atravessa um trecho ensolarado da rua. Na praça vizinha, pessoas caminham ou descansam à sombra das árvores.",
  ),
  "Precipitação, secas, inundações e deslizamentos": (
    source: "assets/openings/cap07-abertura-precipitacao-secas-eventos-hidrologicos-print.png",
    alt: "Um rio com trechos de margem expostos atravessa o vale. Há vegetação seca em primeiro plano e chuva localizada sobre as encostas ao fundo.",
  ),
  "Qualidade do ar, queimadas e fumaça": (
    source: "assets/openings/cap08-abertura-qualidade-ar-queimadas-fumaca-print.png",
    alt: "A fumaça de uma queimada na vegetação baixa se dispersa pelo vale em direção a uma área residencial.",
  ),
  "Água, saneamento e higiene": (
    source: "assets/openings/cap09-abertura-agua-saneamento-qualidade-ambiental-print.png",
    alt: "Um manancial, tanques de tratamento e um reservatório elevado integram a paisagem do bairro. Moradores passam pela unidade de saúde, perto de uma grelha de drenagem.",
  ),
  "Uso e cobertura da terra, vegetação e ambiente urbano": (
    source: "assets/openings/cap10-abertura-uso-cobertura-terra-ambiente-urbano-print.png",
    alt: "Vista elevada de uma área de mata e cultivo, de um rio com vegetação nas margens e de um bairro com casas, edifícios, ruas pavimentadas e um parque.",
  ),
  "Eventos meteorológicos severos e desastres": (
    source: "assets/openings/cap11-abertura-eventos-severos-desastres-print.png",
    alt: "Uma árvore caída bloqueia a rua alagada após a tempestade. Moradores seguem por uma via seca até um edifício público.",
  ),
)

// Mantém os headings originais como destinos de sumário e referências,
// alterando somente sua apresentação. Reinicia os contadores como o modelo.
#show heading: it => {
  let value = content-to-string(it.body)
  if it.level == 1 {
    if value == "Apêndices" { none }
    else if dicas-is-part-title(it.body) { dicas-part-opening(it) }
    else {
      pagebreak(to: "odd")
      counter(figure.where(kind: image)).update(0)
      counter(figure.where(kind: table)).update(0)
      counter(math.equation).update(0)
      let opening = dicas-chapter-openings.at(value, default: none)
      let has-opening = opening != none
      block(width: 100%, above: 8mm, below: if has-opening { 6mm } else { 10mm },
        breakable: not has-opening, sticky: true)[
        #set par(justify: false, first-line-indent: 0pt, leading: 5pt)
        #if it.numbering != none {
          block(below: 5mm)[
            #text(font: "Source Sans 3", size: 9pt, tracking: 0.06em)[
              CAPÍTULO #context counter(heading).display("1")
            ]
          ]
        }
        #text(font: "Libertinus Serif", size: 25pt, weight: "regular", it.body)
        #if has-opening {
          v(3mm)
          image(opening.source, width: 100%, alt: opening.alt)
        }
      ]
    }
  } else {
    block(above: if it.level == 2 { 14pt } else { 10pt }, below: 6pt, sticky: true)[
      #set par(justify: false, first-line-indent: 0pt, leading: 3pt)
      #set text(
        font: if it.level == 2 { "Libertinus Serif" } else { "Source Sans 3" },
        size: if it.level == 2 { 15pt } else { 10.5pt },
        weight: if it.level == 2 { "regular" } else { "semibold" },
      )
      #if it.numbering != none [#context counter(heading).display(it.numbering) #h(0.3em)]
      #it.body
    ]
  }
}

// Marcas invisíveis de fim de seção identificam os versos vazios, mesmo
// depois de uma repaginação. Inseridas pelo filtro indicator-cards.lua.
#let dicas-is-blank-page(page-number) = {
  let ends = query(metadata.where(value: "dicas-section-end"))
  let starts = query(heading.where(level: 1))
  ends.any(it => {
    let end-page = it.location().page()
    let next = starts.filter(h => h.location().page() > end-page)
    next != () and end-page < page-number and page-number < next.first().location().page()
  })
}

#set page(
  header: context {
    set text(font: "Source Sans 3", size: 8.5pt)
    let page-number = counter(page).at(here()).first()
    let chapter-headings = query(heading.where(level: 1))
    let chapter-opening = chapter-headings.any(
      it => it.location().page() == page-number
    )
    let part-opening = chapter-headings.any(
      it => it.location().page() == page-number and dicas-is-part-title(it.body)
    )
    let intentional-blank = dicas-is-blank-page(page-number)
    let after-part-opening = chapter-headings.any(
      it => it.location().page() + 1 == page-number and dicas-is-part-title(it.body)
    )
    let textual-headings = chapter-headings.filter(it => it.body == [Clima, ambiente e saúde pública])
    let textual-start = if textual-headings == () {
      1
    } else {
      textual-headings.first().location().page()
    }

    if page-number >= textual-start and not chapter-opening and not after-part-opening and not intentional-blank {
      let chapters-before = query(
        selector(heading.where(level: 1)).before(here())
      )
      if chapters-before != () {
        let current-chapter = chapters-before.last()
        let sections-before = query(
          selector(heading.where(level: 2))
            .after(current-chapter.location())
            .before(here())
        )
        let running-title = if calc.odd(page-number) and sections-before != () and not dicas-is-list-title(current-chapter.body) {
          sections-before.last().body
        } else {
          current-chapter.body
        }
        // O título integral permanece no texto; abreviação apenas no cabeçalho.
        let running-title = if running-title == [O que os dados permitem concluir: correlação, causalidade e atribuição] {
          [Correlação, causalidade e atribuição]
        } else {
          running-title
        }

        box(
          width: 100%,
          inset: (bottom: 5pt),
          stroke: (bottom: 0.5pt),
        )[
          #set par(justify: false)
          #if calc.odd(page-number) {
            grid(
              columns: (1fr, auto),
              align: (left + horizon, right + horizon),
              column-gutter: 0.4em,
              text(size: 8.5pt, running-title),
              numbering("1", page-number),
            )
          } else {
            grid(
              columns: (auto, 1fr),
              align: (left + horizon, right + horizon),
              column-gutter: 0.4em,
              numbering("1", page-number),
              align(right, text(size: 8.5pt, running-title)),
            )
          }
        ]
      }
    }
  },
  footer: context {
    let page-number = counter(page).at(here()).first()
    let chapter-headings = query(heading.where(level: 1))
    let chapter-opening = chapter-headings.any(
      it => it.location().page() == page-number
    )
    let part-opening = chapter-headings.any(
      it => it.location().page() == page-number and dicas-is-part-title(it.body)
    )
    let intentional-blank = dicas-is-blank-page(page-number)
    let textual-headings = chapter-headings.filter(it => it.body == [Clima, ambiente e saúde pública])
    let textual-start = if textual-headings == () {
      1
    } else {
      textual-headings.first().location().page()
    }
    if page-number >= textual-start and chapter-opening and not part-opening and not intentional-blank {
      align(center, numbering("1", page-number))
    }
  },
)

// Topo de 7,875 pt + distância de 6,125 pt entre caixas = entrelinha de 14 pt.
// Conferida entre as origens de linhas consecutivas no PDF renderizado.
#set text(font: "Libertinus Serif", size: 10.5pt, fill: black, top-edge: 0.75em, bottom-edge: 0.25em)
#set par(leading: 6.125pt, spacing: 0.65em)
#show figure.caption: set text(font: "Libertinus Serif", size: 9pt)
#show figure.caption: set par(justify: false, first-line-indent: 0pt, leading: 3pt)
#show figure.caption: it => block(width: 100%)[#align(left, it)]
#set figure(gap: 6pt)
#show table.cell.where(y: 0): set text(font: "Source Sans 3", weight: "semibold")
// Mermaid's SVG serializer emits a lowercase `viewbox` attribute. SVG attribute
// names are case-sensitive, so Typst otherwise ignores the view box and clips
// diagrams to their nominal canvas. Normalize the attribute while embedding the
// SVG and constrain it to the printable text area.
#show image: it => {
  let source = it.source
  if str(source).ends-with(".svg") {
    let svg = read(source)
    let normalized = svg
      .replace("viewbox=", "viewBox=")
      .replace(" width=\"528\"", "", count: 1)
      .replace(" height=\"336\"", "", count: 1)
    let bounds = normalized.match(
      regex("viewBox=\"0 0 ([0-9.]+) ([0-9.]+)\"")
    )
    let ratio = if bounds == none { 1.0 } else {
      float(bounds.captures.at(0)) / float(bounds.captures.at(1))
    }
    if ratio < 0.8 {
      image(
        bytes(normalized),
        format: "svg",
        height: 125mm,
        fit: "contain",
        alt: it.alt,
      )
    } else {
      image(
        bytes(normalized),
        format: "svg",
        width: 100%,
        fit: "contain",
        alt: it.alt,
      )
    }
  } else {
    it
  }
}
#show table: set text(size: 9pt, hyphenate: false)
#show table: set par(spacing: 0.5em, justify: false)
#show bibliography: set par(spacing: 0.8em)
#set bibliography(title: [Referências])
#show link: set text(hyphenate: false)

// Citações diretas em bloco: composição consistente com o miolo técnico.
#show quote.where(block: true): it => block(inset: (left: 4cm), above: 0.8em, below: 0.8em)[
  #set text(size: 9.5pt)
  #set par(first-line-indent: 0pt, leading: 0.55em, spacing: 0.65em)
  #it.body
]
