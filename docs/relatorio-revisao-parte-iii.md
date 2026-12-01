# Revisão dos capítulos 12 a 16

Revisão editorial, bibliográfica e visual concluída em 1º de dezembro de 2026. O trabalho preserva as definições e os protocolos das fichas operacionais da Parte IV, os identificadores semânticos e os endereços de compatibilidade.

## Texto e organização

| Capítulo | Principais intervenções | Figuras internas |
|---|---|---:|
| 12 — Exposição e vulnerabilidade socioambiental | Introdução orientada à decisão; distinção entre residência e presença; unidade e limites de pessoas-dia; vulnerabilidade explicada por mecanismos, barreiras e possibilidades de proteção; navegação para as fichas ao final. | 10 |
| 13 — Efeitos na saúde: mensuração e atribuição | Percurso entre registros, comparação e atribuição; famílias de desfechos organizadas em subseções; recortes de SIM e SIH explicitados; distinções entre contagem, excesso e carga atribuível; sazonalidade, defasagens e incerteza. | 12 |
| 14 — Resiliência dos sistemas de saúde | Distinção entre recurso disponível e funcionamento demonstrado; dependências dos serviços; escopo nacional do SPAR; relação entre avaliação de serviços básicos e WASH FIT; resposta, recuperação e aprendizagem. | 13 |
| 15 — Análise de situação de saúde e decisão pública | Introdução articulada aos três capítulos anteriores; redução de repetições; casos organizados por decisão, evidências, ação e avaliação; ligação entre diagnóstico, orçamento e responsabilidades. | 15 |
| 16 — Comunicação de risco em saúde e clima | Ajustes de fluidez, transições e campos dos exemplos; padronização dos destaques; novos esquemas sobre interpretação pública e avaliação; preservação do caso documentado e dos exemplos identificados como hipotéticos. | 10 |

As figuras têm chamada no texto, legenda numerada, fonte e texto alternativo. Conceitos, cautelas, sínteses e remissões seguem os recursos editoriais usados nos demais capítulos.

## Bibliografia

Foi acrescentado Bhaskaran et al. (2013), *Time series regression studies in environmental epidemiology*, para sustentar a discussão de séries temporais, sazonalidade, especificação e diagnóstico no capítulo 13. DOI: [10.1093/ije/dyt092](https://doi.org/10.1093/ije/dyt092); [texto integral](https://pmc.ncbi.nlm.nih.gov/articles/PMC3780998/).

O capítulo 14 passou a mobilizar a referência já cadastrada de [WASH FIT, segunda edição, OMS/UNICEF (2022)](https://www.who.int/publications/i/item/9789240043237). Foram consultadas também as publicações oficiais da OMS sobre [avaliação de vulnerabilidade e adaptação](https://www.who.int/publications/i/item/9789240036383), [indicadores de resiliência](https://www.who.int/publications/i/item/9789240088986), [marco operacional para sistemas resilientes](https://www.who.int/publications/i/item/9789240081888) e [comunicação de risco](https://www.who.int/publications/i/item/9789241550208).

O cadastro bibliográfico e as chamadas foram validados. A consulta dirigida às fontes não constitui auditoria integral de todos os endereços externos da bibliografia do livro.

## Arte e representação dos serviços

Foram criadas quatro aberturas exclusivas, para os capítulos 12, 13, 14 e 16. A abertura própria do capítulo 15 foi preservada. As 49 novas composições internas incluem 13 aquarelas originais e 36 diagramas vetoriais; seis substituem esquemas anteriores e 43 ampliam a cobertura visual. Com as 11 figuras próprias preservadas, a Parte III reúne 60 figuras internas. Nenhuma arte foi tomada de outro capítulo para ilustrar esses cinco capítulos.

As cenas novas são hipotéticas e não representam dados observados. Os originais, prompts efetivamente utilizados, versões anteriores e metadados permanecem arquivados. SVGs conservam rótulos editáveis e fontes incorporadas; PNGs de impressão usam escala de cinza. A especificação está em `assets/figures/parte-iii-artes.json`.

Foram retirados vasos das cenas de acesso ao serviço (12.4), registro de atendimentos (13.4), serviços básicos (14.8) e acolhimento em episódio de fumaça (16.8). Plantas domésticas e jardins externos foram preservados. A diretriz editorial permite vasos em salas de reunião ou descanso e os exclui de recepções, corredores, atendimento e tratamento; ela não pretende enunciar uma norma sanitária universal.

A inspeção ampliada identificou substituição tipográfica nas novas composições. A declaração de Source Sans 3 foi corrigida e todas as 49 figuras foram recompostas. O exportador passou a verificar se cada rótulo utiliza uma fonte incorporada, além de verificar seu carregamento. Um ensaio com a declaração incorreta confirmou que a substituição por Times New Roman agora interrompe a exportação.

## Nomes e numeração

A organização dos arquivos foi revista em toda a obra: 180 figuras dos capítulos 1 a 16 têm nomes `arte-capNN-MM-assunto`, correspondentes ao capítulo atual e à ordem de leitura. Aberturas usam `capNN-abertura-assunto`. A migração registra 828 renomes, sem alterar os identificadores `fig-` e `sec-`.

`assets/artwork-catalog.json` e os manifestos `arte-capNN-manifest.json` relacionam as figuras aos arquivos e compositores. `assets/artwork-renames.json` registra correspondências e hashes anteriores. Os 368 originais versionados e prompts abrangidos pela migração foram conferidos por hash. Experimentos e composições retiradas permanecem no histórico.

Os comandos `scripts/build_capNN_art.py` aceitam números editoriais. As implementações em `scripts/production/` conservam seus seletores históricos; o catálogo faz a correspondência. Foram verificadas recomposições representativas dos capítulos 3, 12 e 16, além da recomposição completa das 49 novas figuras.

## Conferências e provas

- Validação integral, `make validate`: catálogos, 25 capítulos, 64 fichas, 52 fontes, links e âncoras do HTML, bibliografia, numeração, arte e pré-voo do PDF.
- Testes de aceite, `scripts/test_part_iii.py`: seis testes de aceite, incluindo dados oficiais preservados, regras operacionais e pesos de padronização.
- Catálogo de arte, `scripts/check_art_catalog.py --rendered`: 180 figuras, sequência editorial, proveniência, fontes locais, arquivos publicados e cobertura das seções da Parte III.
- Inspeção das 60 composições no navegador: fontes efetivamente usadas, caixas de texto e limites do SVG; sem substituições, sobreposições de texto ou rótulos fora da área.
- Provas web em 1280 e 390 pixels, nos temas claro e escuro: imagens carregadas, aberturas presentes, quantidades esperadas de figuras e ausência de transbordamento horizontal da página.
- Inspeção da paginação dos cinco capítulos no PDF, com ampliação de páginas de abertura, figuras e quadros. Miolo de 824 páginas e 147.638.396 bytes, em 160 × 230 mm, com fontes incorporadas e imagens em cinza a pelo menos 300 ppi. O extrato dos capítulos 12 a 16 reúne as páginas 331 a 446 da obra.

As provas locais estão em `_output/proofs/revisao-parte-iii/`. O extrato `capitulos-12-a-16.pdf` facilita a leitura da Parte III; a versão integral está em `_output/print/dados-indicadores-clima-ambiente-saude.pdf`. Os artefatos web e PDF foram recompilados após a correção tipográfica. O PDF usa a recompressão sem perda do projeto, que confere pixels, texto, páginas, sumário e quantidade de links antes de substituir o arquivo.

## Commits editoriais

- Commit `c285a1c`: preparação das aberturas e da composição da Parte III.
- Commit `fef70a0`: capítulo 12.
- Commit `990a549`: capítulo 13 e referência bibliográfica adicional.
- Commit `44aac89`: capítulo 14.
- Commit `93fafef`: capítulo 15.
- Commit `a1ed38a`: capítulo 16.
- Commit `4375e80`: nomes e numeração, catálogo, correções visuais e tipografia.

Cada revisão principal de capítulo foi registrada em um commit próprio. As saídas geradas permanecem disponíveis no ambiente de trabalho; as alterações anteriores do usuário em `_output/web` não foram incluídas nos commits de fontes.
