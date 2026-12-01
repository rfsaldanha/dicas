# Guia de revisão editorial

## Finalidade

A versão 0.9.0 está preparada para revisão integral. Ela reúne 25 capítulos em quatro partes, 64 fichas de indicadores consolidados, 52 registros de fontes, referências em estilo ABNT, quadros, tabelas, diagramas numerados, ilustrações vetoriais e composições em aquarela com rótulos e conexões.

Os artefatos são:

- Site em `_output/web/index.html`;
- PDF em `_output/print/dados-indicadores-clima-ambiente-saude.pdf`;
- Originais em `chapters/`, `frontmatter/` e `backmatter/`;
- Fichas em `indicators/data/`;
- Fontes em `sources/data/sources.yml`.

## Ordem sugerida

1. Avaliar propósito, público, vocabulário e seleção de fontes nos capítulos 1 a 5, que compõem a Parte I.
2. Revisar cada fenômeno nos capítulos 6 a 11, verificando a síntese dos principais indicadores e as remissões às fichas da Parte IV.
3. Examinar exposição, vulnerabilidade, efeitos, capacidade de resposta, análise de situação de saúde e comunicação de risco nos capítulos 12 a 16. No capítulo 16, conferir a definição de comunicação de risco, a sustentação dos exemplos históricos, o diálogo entre os autores e os limites do caso documentado de 2024. Verificar os modelos por canal, o fluxo para falhas de apoio, as responsabilidades públicas e as definições e limitações das medidas de avaliação local.
4. Retomar os quatro casos do capítulo 15 para testar a aplicação dos indicadores após a revisão dos capítulos temáticos e integrados.
5. Conferir os capítulos 17–25, seus índices, as remissões de ida e retorno e o catálogo de fontes da Parte IV; revisar também glossário, listas e referências.
6. Revisar site e PDF como produtos editoriais distintos.

## Conteúdo e método

Verificar:

- Precisão conceitual e terminológica;
- Correspondência entre definição, fórmula, numerador, denominador e unidade;
- Uso de indicadores consolidados, sem propostas genéricas;
- Separação entre observação, estimativa, previsão, projeção e reanálise;
- Distinção entre associação, excesso e atribuição;
- Cobertura, resolução, período, atualização e limitações das fontes;
- Compatibilidade das afirmações com as referências citadas;
- Clareza da ligação com ações de saúde pública.

## Site

Conferir navegação, busca, links, tabelas em telas estreitas, contraste, foco, fórmulas, diagramas e fichas. O validador verifica automaticamente links locais, âncoras e referências cruzadas.

## PDF

Conferir formato, margens, aberturas, cabeçalhos, fólios, tabelas, fórmulas, quebras de fichas, listas e bibliografia. O pré-voo automatizado verifica tamanho, paginação, incorporação das fontes e elementos editoriais essenciais.

## Arte

As ilustrações vetoriais e as composições em aquarela devem ser revistas quanto à função, coerência entre desenho, legenda e referência no texto, legibilidade em escala de impressão, contraste, texto alternativo, fonte, autoria e licença. Nas aquarelas dos capítulos 1 e 2, conferir também os originais coloridos, os prompts arquivados, os rótulos editáveis e as versões de impressão em escala de cinza. As cenas são conceituais, sem dados observados. Qualquer gráfico ou mapa futuro deve usar dados reais, identificar período e unidade, citar a fonte e manter um processo de geração reproduzível.

## Registro de comentários

Indicar arquivo ou página, seção e categoria:

- Bloqueio: impede compreender, validar ou compilar;
- Decisão: exige escolha técnica ou editorial;
- Ajuste: correção localizada.

Para fichas e fontes, citar o código ou ID.


## Conferência após a revisão da Parte III

Os capítulos 12 a 16 têm, respectivamente, 10, 12, 13, 15 e 10 figuras. Conferir cobertura por seção, distinção entre exemplos hipotéticos e casos documentados, preservação dos protocolos e ausência de vasos em circulação e atendimento. `python3 scripts/check_art_catalog.py --rendered` verifica numeração, propriedade por capítulo, originais, prompts, arquivos publicados e cobertura visual.
