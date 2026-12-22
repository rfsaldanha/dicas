"""Gera somente a página pública de pré-lançamento, sem renderizar o livro."""

import argparse
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import mimetypes
from pathlib import Path
import re
from string import Template
from tempfile import TemporaryDirectory
from urllib.parse import quote, urlencode, urlsplit

import yaml
from PIL import Image, ImageDraw, ImageFont


SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
OUTPUT = ROOT / "_output/pre-lancamento"
FONTS = ROOT / "assets/fonts"
URL = "https://rfsaldanha.github.io/dicas/"
EMAIL = "raphael.saldanha@fiocruz.br"
LINES = ("Dados e Indicadores", "de Clima e Ambiente", "para a Saúde")
REDIRECT = b"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex">
  <meta http-equiv="refresh" content="0; url=/dicas/">
  <title>Redirecionamento</title>
</head>
<body><a href="/dicas/">Voltar &#224; p&#225;gina do livro</a></body>
</html>
"""


def read_yaml(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def chapter_title(path):
    # Ler somente até o título. Os atributos do Quarto não integram o sumário.
    with path.open(encoding="utf-8") as source:
        for line in source:
            if line.startswith("# "):
                match = re.fullmatch(r"# ([^<>{}\[\]]+) \{#sec-[\w-]+\}", line.strip())
                if match:
                    return match[1]
                break
    raise ValueError(f"Título de capítulo ausente ou inesperado em {path}")


def contents(root):
    parts = []
    seen = set()
    count = 0
    for part in read_yaml(root / "_quarto-web.yml")["book"]["chapters"]:
        if not isinstance(part, dict) or "part" not in part:
            continue
        number, name = part["part"].split(" — ", 1)
        count += 1
        start = len(seen) + 1
        items = []
        for path in part["chapters"]:
            if not path.startswith("chapters/"):
                continue  # Os índices e catálogos da parte IV não são capítulos.
            if not re.fullmatch(r"chapters/part-\d+/\d+-[\w-]+\.qmd", path) or path in seen:
                raise ValueError(f"Capítulo inválido ou repetido: {path}")
            seen.add(path)
            items.append(f"            <li>{escape(chapter_title(root / path))}</li>")
        if not items:
            raise ValueError(f"Parte sem capítulos: {name}")
        parts.extend([
            "        <details>",
            f'          <summary><span><span class="numero">{escape(number)}</span>'
            f' — {escape(name)}</span></summary>',
            f'          <ol start="{start}">',
            *items,
            "          </ol>",
            "        </details>",
        ])
    if not seen:
        raise ValueError("Sumário vazio.")
    return "\n".join(parts), count, len(seen)


def count_unique(entries, field):
    codes = set()
    for entry in entries:
        code = entry[field]
        if not isinstance(code, str) or not code.strip() or code in codes:
            raise ValueError(f"{field} vazio ou repetido: {code}")
        codes.add(code)
    if not codes:
        raise ValueError(f"Nenhum registro com {field}.")
    return len(codes)


def indicators(root):
    # Há tanto fichas individuais quanto conjuntos com metadados comuns.
    for path in sorted((root / "indicators/data").iterdir()):
        if path.suffix not in {".yml", ".yaml"}:
            continue
        data = read_yaml(path)
        yield from data.get("indicators", [data])


def contact(form, title):
    if form is not None:
        parsed = urlsplit(form)
        if parsed.scheme != "https" or not parsed.hostname or any(c.isspace() for c in form):
            raise ValueError("Informe a URL HTTPS do formulário oficial ou null.")
        return (
            '        <p>Para receber o aviso de lançamento, preencha o formulário do livro.</p>\n'
            f'        <a class="botao" href="{escape(form)}">Abrir formulário de aviso</a>'
        )
    query = urlencode({
        "subject": f"Aviso de lançamento do livro {title}",
        "body": f"Olá, Raphael!\r\n\r\nGostaria de receber um aviso por e-mail quando o livro "
                f"“{title}” for lançado.\r\n\r\nAgradeço.",
    }, quote_via=quote)
    return f"""        <p>O botão abrirá uma mensagem no seu aplicativo de e-mail.
          Envie a mensagem ao autor para receber um aviso quando o livro for lançado.</p>
        <a class="botao" href="mailto:{EMAIL}?{escape(query)}">
          <svg width="20" height="20" viewBox="0 0 22 20" aria-hidden="true"><rect x="1" y="3" width="20" height="14" rx="1.5"/><path d="m2 4 9 7 9-7"/></svg>
          Solicitar aviso por e-mail
        </a>
        <p class="alternativa">Se preferir, escreva para <strong>{EMAIL}</strong>.</p>"""


def images(author):
    with Image.open(ROOT / "assets/cover/territorio-e-cuidado-v4.png") as cover:
        if cover.size != (1536, 1024):
            raise ValueError("Confira as proporções da aquarela da capa.")
        small = cover.resize((720, 480), Image.Resampling.LANCZOS)
        # Composição independente para compartilhamento, sem cortes na arte.
        card = Image.new("RGB", (1200, 630), "white")
        card.paste(cover.resize((636, 424), Image.Resampling.LANCZOS), (550, 103))
        draw = ImageDraw.Draw(card)
        serif = ImageFont.truetype(FONTS / "LibertinusSerif-Regular.otf", 55)
        sans = ImageFont.truetype(FONTS / "SourceSans3-Regular.otf", 31)
        label = ImageFont.truetype(FONTS / "SourceSans3-Semibold.otf", 23)
        draw.text((52, 113), "LIVRO EM PRÉ-LANÇAMENTO", "#985739", font=label)
        draw.multiline_text((50, 185), "\n".join(LINES), "#536B50", font=serif, spacing=10)
        draw.text((52, 426), author, "#303B36", font=sans)
        for name, bitmap in (("territorio.webp", cover), ("territorio-720.webp", small),
                             ("compartilhar.jpg", card)):
            buffer = BytesIO()
            bitmap.save(buffer, "JPEG" if bitmap is card else "WEBP", quality=86)
            yield name, buffer.getvalue()


def old_urls():
    # O inventário é histórico. Renomear um capítulo não pode apagar uma rota.
    paths = (SITE / "enderecos.txt").read_text(encoding="utf-8").splitlines()
    pattern = r"(chapters/part-[12]/\d\db?-[a-z0-9-]+|frontmatter/siglas|backmatter/referencias)\.html"
    if len(paths) != 40 or len(set(paths)) != 40 or not all(re.fullmatch(pattern, p) for p in paths):
        raise ValueError("Endereço histórico inválido ou repetido.")
    return paths


def render(name, **values):
    template = Template((SITE / name).read_text(encoding="utf-8"))
    return template.substitute(values).encode("utf-8")


def public_files():
    book = read_yaml(ROOT / "_quarto.yml")["book"]
    config = read_yaml(SITE / "config.yml")
    title, author = book["title"], book["author"]
    if title != " ".join(LINES):
        raise ValueError("Atualize a composição do título da capa.")
    toc, parts, chapters = contents(ROOT)
    cards = count_unique(indicators(ROOT), "codigo")
    sources = count_unique(read_yaml(ROOT / "sources/data/sources.yml"), "id")
    print(f"{parts} partes, {chapters} capítulos, {cards} fichas e {sources} registros de fontes.")
    home = render(
        "index.html", url=URL, titulo=escape(title), autor=escape(author),
        titulo_linhas=" ".join(f"<span>{line}</span>" for line in LINES),
        previsao=escape(config["previsao"]), contato=contact(config["formulario"], title),
        descricao=escape(f'{config["previsao"]}. O livro apresentará métodos para construir '
                         'e interpretar indicadores de clima e ambiente em saúde pública.'),
        alternativo="Aquarela de um bairro visto do alto, com moradias, uma praça arborizada, "
                    "uma unidade de saúde e um córrego.",
        sumario=toc, partes=parts, capitulos=chapters, fichas=cards, fontes=sources,
    )
    files = {
        "index.html": home,
        "404.html": render("404.html", titulo=escape(title)),
        "pagina.css": (SITE / "pagina.css").read_bytes(),
        "licencas/livro.txt": (ROOT / "LICENSE").read_bytes(),
        "licencas/LICENSE-CODE.txt": (ROOT / "LICENSE-CODE").read_bytes(),
    }
    for name in ("LibertinusSerif-Regular", "SourceSans3-Regular", "SourceSans3-Semibold"):
        files[f"fontes/{name}.woff2"] = (FONTS / f"{name}.woff2").read_bytes()
    for name in ("Libertinus", "SourceSans3"):
        files[f"licencas/LICENSE-{name}.txt"] = (FONTS / f"LICENSE-{name}.txt").read_bytes()
    files.update(images(author))
    files.update(dict.fromkeys(old_urls(), REDIRECT))
    return files


def check(output, expected):
    """Conferir nomes e conteúdo, inclusive de arquivos com nomes permitidos."""
    if output.is_symlink() or not output.is_dir():
        raise ValueError(f"Diretório de saída ausente ou inválido: {output}")
    directories = {parent.as_posix() for name in expected for parent in Path(name).parents}
    missing = set(expected)
    for path in output.rglob("*"):
        name = path.relative_to(output).as_posix()
        if path.is_symlink():
            raise ValueError(f"Link simbólico: {name}")
        if name in directories and path.is_dir():
            continue
        if name not in expected or not path.is_file() or path.stat().st_nlink != 1:
            raise ValueError(f"Entrada não autorizada: {name}")
        data = path.read_bytes()
        if data != expected[name] or not data or data.startswith(b"version https://git-lfs."):
            raise ValueError(f"Conteúdo inesperado: {name}")
        missing.remove(name)
    if missing:
        raise ValueError(f"Arquivos ausentes: {sorted(missing)}")
    print(f"Validados {len(expected)} arquivos, incluindo {len(old_urls())} redirecionamentos.")


def build(output, files):
    output.parent.mkdir(exist_ok=True)
    if output.parent.is_symlink() or output.is_symlink():
        raise ValueError("A saída não pode ser um link simbólico.")
    with TemporaryDirectory(dir=output.parent, prefix=".pagina-") as tmp:
        stage = Path(tmp) / "nova"
        previous = Path(tmp) / "anterior"
        for name, data in files.items():
            path = stage / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        check(stage, files)
        if output.exists():
            output.rename(previous)
        try:
            stage.rename(output)
        except OSError:
            if previous.exists():
                previous.rename(output)
            raise
    print(f"Página gerada em {output}")


def serve(files, port):
    # Disponibilizar apenas os endereços públicos, sem expor o restante de _output.
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            path = urlsplit(self.path).path
            if path == "/dicas":
                self.send_response(301)
                self.send_header("Location", "/dicas/")
                self.end_headers()
                return
            name = path.removeprefix("/dicas/") or "index.html"
            found = path.startswith("/dicas/") and name in files
            if not found:
                name = "404.html"
            self.send_response(200 if found else 404)
            self.send_header("Content-Type", mimetypes.guess_type(name)[0] or "application/octet-stream")
            self.send_header("Content-Length", str(len(files[name])))
            self.end_headers()
            self.wfile.write(files[name])

    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        print(f"http://127.0.0.1:{port}/dicas/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["build", "check", "serve"])
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    public = public_files()
    if args.action == "build":
        build(OUTPUT, public)
    else:
        check(OUTPUT, public)
        if args.action == "serve":
            serve(public, args.port)
