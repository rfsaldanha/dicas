# Ilustrações em nanquim e aquarela

Revisão de 23 de dezembro de 2026, no branch `codex/dicas-aquarelas`, a partir de `6788dd2`.

## Alcance

A praça enviada pelo autor orientou o traço de nanquim e as aguadas transparentes. A nova capa mostra moradores e profissionais de saúde em torno de uma praça brasileira, com o córrego e os acessos ao serviço de saúde. A imagem aparece também na página inicial do livro, na apresentação de pré-lançamento e no cartão de compartilhamento.

| Conjunto | Originais novos | Onde consultar |
|---|---:|---|
| Capa | 1 | [Créditos, arquivo e instruções de geração](../assets/cover/credits.json) |
| Aberturas dos capítulos 1 a 16 | 16 | [Índice das vinhetas](../assets/openings/README.md) |
| Figuras dos capítulos | 101 | [Catálogo por capítulo e figura](../assets/artwork-catalog.json) |
| Pranchas do apêndice B | 3 | [Manifesto das estações](../assets/figures/estacoes-manifest.json) |
| **Total** | **121** | |

Nas 103 figuras ilustradas dos capítulos, os rótulos, símbolos, grades e setas continuam editáveis. As figuras 4.1, 4.2 e 4.4 usam a mesma vista do território. A figura 7.12 reúne uma cena de acolhimento e um recorte da paisagem de seca da figura 7.4. Os 77 mapas, gráficos e diagramas exclusivamente técnicos dos capítulos e os quatro do apêndice B permaneceram inalterados.

## Arquivos e reprodução

O [mapa de versões](../assets/figures/aquarelas.json) relaciona cada original anterior à nova aquarela. Os arquivos de instruções têm o mesmo nome do novo PNG, com o sufixo `.prompt.txt`. A geração foi feita com a ferramenta integrada `image_gen`, que não informou a versão do modelo. A aquarela fornecida pelo autor orientou diretamente a capa, a abertura do capítulo 6 e a prancha de observação convencional. A nova capa serviu de referência de estilo para as demais imagens.

Os comentários de produção dos capítulos preservam o histórico das composições. Para identificar os originais em uso, consultar os créditos das aberturas e da capa, o catálogo e os manifestos. O [guia de compilação](guia-de-compilacao.md) descreve a recomposição local. O [guia editorial](guia-editorial.md) registra os critérios para as próximas ilustrações.

As alterações nos fontes Quarto abrangem a capa, as descrições acessíveis das aberturas e o registro de produção do capítulo 16. Os montadores em `scripts/` geram os SVGs coloridos e os PNGs em cinza. As saídas versionadas ficam em `_output/web`, `_output/print` e `_output/cover`. A edição preliminar e os arquivos de divulgação permanecem locais.

## Conferência editorial

Na figura 11.1, a letra D foi posicionada acima da equipe de apoio. Na figura 14.8, as vinhetas do sanitário acessível e do lavatório acompanham a ordem dos rótulos sobre saneamento e higiene das mãos. A figura 6.5 mantém a representação térmica conceitual e a escala relativa em cinza. A revisão visual não identificou inconsistências científicas adicionais. A avaliação estética final cabe ao autor.

O texto extraído do miolo com PyMuPDF permaneceu idêntico nas 840 páginas. A contagem por separação de espaços em branco, incluindo títulos, cabeçalhos e referências, foi de **196.853 palavras antes e depois**, com variação de **0,00%**. As descrições acessíveis da capa e das 16 aberturas passaram de 556 para 419 palavras.

O PDF de 160 × 230 mm tem fontes incorporadas e 202 imagens em cinza com resolução mínima de 347 ppi. A comparação com os fontes conferiu 204 imagens na edição web completa e 132 na preliminar. Em telas de 390 e 1.440 pixels, foram verificadas a leitura das figuras nos temas claro e escuro, a ampliação e a rolagem das figuras 4.10 e 6.5. O pré-lançamento foi conferido localmente, incluindo os 40 redirecionamentos.
