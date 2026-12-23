# Vinhetas de abertura

Os capítulos 1 a 16 abrem com paisagens brasileiras hipotéticas em nanquim e aquarela. O traço solto e as aguadas de amarelo, ocre, verde e azul seguem a nova capa. Pedestres, moradores e equipes de saúde aparecem quando ajudam a situar a cena.

| Capítulo | Nome-base ativo |
|---|---|
| 1 — Clima, ambiente e saúde pública | `cap01-abertura-clima-ambiente-saude` |
| 2 — Mudança climática, planejamento e resposta do SUS | `cap02-abertura-planejamento-resposta-sus` |
| 3 — Dados, variáveis, índices e indicadores | `cap03-abertura-dados-indicadores` |
| 4 — Integração de dados: espaço, tempo e qualidade | `cap04-abertura-espaco-tempo-qualidade` |
| 5 — Seleção de fontes e qualificação de indicadores | `cap05-abertura-fontes-fichas` |
| 6 — Temperatura e condições térmicas | `cap06-abertura-temperatura-condicoes-termicas` |
| 7 — Precipitação, secas, inundações e deslizamentos | `cap07-abertura-precipitacao-secas-eventos-hidrologicos` |
| 8 — Qualidade do ar, queimadas e fumaça | `cap08-abertura-qualidade-ar-queimadas-fumaca` |
| 9 — Água, saneamento e higiene | `cap09-abertura-agua-saneamento-qualidade-ambiental` |
| 10 — Uso e cobertura da terra, vegetação e ambiente urbano | `cap10-abertura-uso-cobertura-terra-ambiente-urbano` |
| 11 — Eventos meteorológicos severos e desastres | `cap11-abertura-eventos-severos-desastres` |
| 12 — Exposição e vulnerabilidade socioambiental | `cap12-abertura-exposicao-vulnerabilidade` |
| 13 — Efeitos na saúde: mensuração e atribuição | `cap13-abertura-efeitos-saude` |
| 14 — Resiliência dos sistemas de saúde | `cap14-abertura-resiliencia-saude` |
| 15 — Análise de situação de saúde e decisão pública | `cap15-abertura-indicador-decisao` |
| 16 — Comunicação de risco em saúde e clima | `cap16-abertura-comunicacao-risco` |

O comando `sh scripts/build_chapter_opening.sh` prepara toda a série. Argumentos selecionam capítulos, como `12 13 14 16`. Os originais ativos são `v4` no capítulo 1, `v3` nos capítulos 3 a 5 e `v2` nos demais. O recorte central de 600 pixels recebe margens laterais brancas. Os derivados têm 2400 × 600 pixels, em WebP colorido e PNG em cinza. Os créditos indicam a versão, a descrição acessível, as dimensões e o arquivo de instruções de cada aquarela.

As aberturas ficam acima do título na web e abaixo dele no PDF, no mesmo bloco indivisível. Não recebem número ou legenda e não entram na lista de figuras. Experiências anteriores, inclusive as variantes Turner, permanecem arquivadas e não são usadas nas aberturas ativas. A correspondência com os nomes anteriores está em `assets/artwork-renames.json`.
