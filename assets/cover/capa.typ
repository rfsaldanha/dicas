// Capa frontal de apresentação: sem lombada ou sangria de produção.
// Compilar na raiz: quarto typst compile --root . --font-path assets/fonts \
//   assets/cover/capa.typ _output/cover/capa.pdf
#let book = yaml("../../_quarto.yml").book
#set document(title: book.title, author: book.author)
#set page(width: 160mm, height: 230mm, margin: 0mm, fill: white)
#set text(font: "Libertinus Serif", fill: rgb("#536b50"), size: 28pt,
  top-edge: 0.75em, bottom-edge: 0.25em, weight: "regular", lang: "pt")
#set par(justify: false, leading: 4pt)
#place(top + left, dx: 18mm, dy: 28mm)[
  #block(width: 124mm)[
    Dados e Indicadores \
    de Clima e Ambiente \
    para a Saúde
  ]
]
// 1536 px a 128 mm: resolução efetiva de 304,8 ppi, sem reamostragem.
#place(top + left, dx: 16mm, dy: 100mm)[
  #image("territorio-e-cuidado-v5.png", width: 128mm,
    alt: "Vista elevada de uma praça arborizada em um bairro brasileiro. Crianças jogam bola, moradores conversam em bancos curvos e pedestres circulam entre o córrego e a unidade de saúde. Ao fundo, uma rua reúne casas, comércio e edifícios.")
]
#place(bottom + left, dx: 18mm, dy: -21mm)[
  #text(font: "Source Sans 3", size: 11pt, fill: rgb("#303b36"), book.author)
]
