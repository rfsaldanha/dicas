# Vinhetas de abertura

As aberturas dos capítulos 1 a 16 são paisagens brasileiras hipotéticas sem pessoas, em aquarela com grafite e nanquim, cores suaves e bordas dissolvidas. Cada capítulo tem uma composição própria; a técnica e a paleta formam a identidade comum.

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

`sh scripts/build_chapter_opening.sh` prepara toda a série; argumentos selecionam capítulos, como `12 13 14 16`. Os derivados têm 2400 × 600 pixels: WebP colorido e PNG em cinza. O recorte retira papel e acrescenta respiro, sem ampliar a pintura. Os originais, prompts e créditos registram versões e dimensões reais.

As aberturas ficam acima do título na web e abaixo dele no PDF, no mesmo bloco indivisível. Não recebem número ou legenda e não entram na lista de figuras. A abertura do capítulo 15 foi preservada na revisão da Parte III. Experiências anteriores, inclusive as variantes Turner, permanecem arquivadas e não são usadas nas aberturas ativas. A correspondência com os nomes anteriores está em `assets/artwork-renames.json`.
