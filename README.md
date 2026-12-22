# Dados e Indicadores de Clima e Ambiente para a Saúde

Livro técnico em Quarto sobre dados e indicadores aplicáveis à vigilância, ao planejamento e à gestão pública. O projeto produz uma versão digital responsiva e um PDF de 160 × 230 mm preparado para revisão editorial.

A identidade visual “Território, evidência e cuidado” integra capa colorida, miolo em cinza e web. A direção de arte e as regras de composição estão no [guia editorial](docs/guia-editorial.md). A capa frontal é gerada com `make cover`; fontes e ilustrações são mantidas no próprio projeto.

Consulte a [versão web](_output/web/index.html), o [PDF do livro](_output/print/dados-indicadores-clima-ambiente-saude.pdf) e o [registro das verificações de identidade visual](docs/relatorio-identidade-visual.md).

O público principal inclui profissionais de secretarias de saúde, vigilância em saúde ambiental, epidemiologia, planejamento, pesquisa e ensino em saúde coletiva.

## Estado do projeto

Esta é a versão editorial 0.9.0, preparada para revisão completa. Os 25 capítulos estão organizados em quatro partes; 64 fichas de indicadores consolidados e 52 fontes com cadastro detalhado estão reunidas na Parte IV; e as referências citadas estão configuradas no estilo ABNT.

Comece pelo [guia de revisão](docs/guia-de-revisao.md) e consulte o [relatório da versão](docs/relatorio-versao-para-revisao.md).

## Estrutura

- Arquivo `_quarto.yml`: metadados centrais e configuração compartilhada.
- Arquivos `_quarto-web.yml` e `_quarto-print.yml`: ordem do livro e configuração de cada saída.
- Diretório `chapters/`: 25 capítulos organizados em quatro partes; a Parte I termina com a seleção de fontes e a qualificação de indicadores. Na Parte III, “Análise de situação de saúde e decisão pública” é o capítulo 15, entre resiliência e comunicação de risco. As pastas correspondem às partes e os prefixos dos arquivos, de `01` a `25`, acompanham a ordem dos perfis Quarto. Os endereços HTML anteriores redirecionam para os atuais.
- Diretórios `frontmatter/` e `backmatter/`: elementos pré e pós-textuais compartilhados.
- Diretório `frontmatter/`: fonte única dos elementos pré-textuais das duas edições.
- Diretório `indicators/data/`: fichas estruturadas em YAML.
- Arquivo `sources/data/sources.yml`: catálogo estruturado de fontes.
- Diretório `scripts/`: geração, compilação e validação.
- Diretórios `styles/` e `_extensions/dicas-print/`: identidade web e composição impressa.
- Diretório `docs/`: decisões arquiteturais e guias.
- Diretório `_output/web/`: site compilado.
- Arquivo `_output/print/dados-indicadores-clima-ambiente-saude.pdf`: PDF compilado.

## Requisitos

- Git LFS para obter os PDFs completos do livro. Após clonar, execute `git lfs install` e `git lfs pull`.
- Quarto 1.9.17 ou superior; a versão foi validada com 1.10.18.
- R; a versão foi validada com R 4.6.1.
- Pacote R `yaml`;
- Poppler (`pdfinfo`, `pdftotext` e `pdffonts`) para o pré-voo do PDF.

Instale a única dependência R, se necessário:

```r
install.packages("yaml")
```

Não foi criado `renv.lock` nesta etapa porque há uma única dependência leve. A adoção de `renv` deve ser reavaliada quando análises executáveis forem incorporadas.

## Compilação

```sh
quarto render
quarto render --profile web
quarto render --profile print
```

`quarto render` usa o perfil web por padrão. Para compilar e validar tudo:

```sh
make
```

## Pré-lançamento no GitHub Pages

A [página de divulgação](https://rfsaldanha.github.io/dicas/) é independente do
Quarto. A cada publicação manual, o gerador lê os títulos dos originais na ordem
do perfil web e conta as fichas e os registros do catálogo de fontes. O repositório
público mantém os originais, o histórico e as duas edições completas acessíveis.

### Teste local

Na raiz do projeto, crie um ambiente virtual com Python (3.12 no GitHub Actions).

```sh
python3 -m venv /tmp/dicas-pre-lancamento
source /tmp/dicas-pre-lancamento/bin/activate
python -m pip install -r pre-lancamento/requirements.txt
python pre-lancamento/pagina.py build
python pre-lancamento/test_pagina.py
python pre-lancamento/pagina.py check
python pre-lancamento/pagina.py serve
```

Abra <http://127.0.0.1:8000/dicas/>. Para mudar a porta, acrescente
`--port 8001` ao comando `serve`. Confira a página em computador e celular,
abra o sumário com o teclado e verifique o destino do aviso sem enviar a mensagem.
Teste também `/dicas/compartilhar.jpg`, o retorno de
`/dicas/chapters/part-1/01-clima-ambiente-saude.html#sec-clima-ambiente-saude`
e um caminho inexistente. Encerre o servidor com Ctrl+C antes de repetir a geração.

### Atualização e publicação

Edite `previsao` em [config.yml](pre-lancamento/config.yml) para ajustar o anúncio.
Para substituir o aviso por e-mail, informe em `formulario` o endereço HTTPS do
formulário oficial entre aspas. Use `null` para voltar ao e-mail. A página não
coleta endereços. Repita a geração e os testes após editar a configuração.

Após enviar as alterações para `main`, selecione **Actions → Publicar página de
pré-lançamento → Run workflow → main**. O fluxo manual valida e envia somente
`_output/pre-lancamento/`, fora do Git. Execuções em outras branches não publicam.
Confira a página inicial e os endereços de [enderecos.txt](pre-lancamento/enderecos.txt)
no site publicado. Uma alteração exclusiva da página dispensa a compilação do livro.

### Restauração da edição preliminar

Quando o autor decidir voltar a publicar a prévia, gere-a e valide-a localmente
com os comandos abaixo. Recupere somente o fluxo anterior com
`git restore --source=c18e1fe -- .github/workflows/publish-pages.yml`.
Atualize as orientações de publicação em `agents.md`, neste README e em
`docs/arquitetura.md`. Registre a mudança em novo commit e envie-o para `main`.
Execute **Actions → Publicar edição preliminar → Run workflow → main** e confira
a navegação pelos capítulos 1 a 11. A visibilidade do repositório permanece a mesma.

## Edição preliminar local

A prévia inclui as boas-vindas, a lista de siglas, as partes I e II (capítulos
1 a 11) e as referências. A compilação requer também Python 3.10 ou superior
com a biblioteca padrão.

```sh
make preliminar
make serve-preliminar
```

A prévia fica em <http://127.0.0.1:8000/> (`PORT=8001` permite escolher outra
porta). `make preliminar` copia os fontes para um diretório temporário, sem
saídas anteriores nem caches, executa `quarto render --profile preliminar` e
valida as páginas, os redirecionamentos, a busca, as âncoras e os recursos locais.
Somente depois copia o resultado para `_output/preliminar/`, que não é
versionado. Uma falha de compilação ou validação preserva a última prévia válida.
Para repetir somente a validação, execute `make validate-preliminar`.
Após a compilação, execute `python3 scripts/test_preliminar.py` para testar
as remissões e a proteção da prévia.

O perfil `preliminar` é independente: não o combine com `web` ou `print`, pois
o Quarto pode reunir as listas de capítulos. Os comandos existentes continuam
compilando as quatro partes.

## Adicionar um capítulo

1. Crie o `.qmd` no diretório da parte correspondente, com o número de dois dígitos e o título completo do sumário. No nome do arquivo, use minúsculas, retire os acentos e separe as palavras com hífens (por exemplo, `09-agua-saneamento-e-higiene.qmd`).
2. Use um título de nível 1 e um identificador estável.
3. Acrescente o caminho à parte correta em `_quarto-web.yml` e `_quarto-print.yml`, conforme as saídas em que o capítulo deve aparecer.
4. Ao alterar a ordem ou o título, atualize os nomes dos arquivos e seus usos nos perfis, fichas e remissões. Declare os endereços HTML anteriores em `aliases` e mantenha os identificadores das seções. Atualize a matriz editorial e execute `make`.

## Adicionar uma ficha

1. Copie `indicators/templates/ficha.yml` para `indicators/data/`.
2. Adote um código único no padrão `AAA-BBB-00`.
3. Preencha todos os campos com informação verificada; quando um recurso não documentar uma característica, registre explicitamente “não informado” e a limitação correspondente.
4. Cadastre todas as fontes referenciadas.
5. Execute `make catalogs`; a página e os índices serão regenerados.
6. Indique `capitulo` (contexto nas partes II/III) e `capitulo_fichas` (destino na Parte IV), incorpore o arquivo gerado ao capítulo de fichas e acrescente a remissão no capítulo de contexto.

## Adicionar uma fonte

Acrescente um item a `sources/data/sources.yml`, usando `sources/data/source-template.yml` como guia. Registre a data de verificação e separe características por produto quando uma instituição mantiver conjuntos distintos.

## Bibliografia

Inclua em `references.bib` apenas referências verificadas e cite-as nos arquivos `.qmd`. O validador interrompe a execução quando encontra citação sem entrada BibTeX.

## Validação

```sh
Rscript scripts/build_catalogs.R
Rscript scripts/validate_project.R
sh scripts/check_pdf.sh
```

Detalhes estão em `docs/guia-de-compilacao.md`. As contribuições seguem `CONTRIBUTING.md`.

## Licenças

O livro e suas ilustrações autorais estão sob a licença [Creative Commons Atribuição-NãoComercial-SemDerivações 4.0 Internacional (CC BY-NC-ND 4.0)](https://creativecommons.org/licenses/by-nc-nd/4.0/deed.pt-br). O código do projeto permanece sob a [GNU General Public License, versão 3 (GPL-3.0)](LICENSE-CODE). Os materiais de terceiros mantêm suas próprias condições de uso. Consulte o [alcance das licenças](LICENSE).
