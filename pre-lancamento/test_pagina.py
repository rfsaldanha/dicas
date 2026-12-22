"""Testes do artefato e regressões de isolamento, depois de pagina.py build."""

from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import parse_qs, urlsplit

from PIL import Image

import pagina


class HTML(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags = []
        self.text = []
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_data(self, data):
        if data.strip():
            self.text.append(data.strip())

    def values(self, key):
        return [attrs[key] for _, attrs in self.tags if key in attrs]


class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = pagina.public_files()
        pagina.check(pagina.OUTPUT, cls.files)
        cls.home = (pagina.OUTPUT / "index.html").read_text(encoding="utf-8")
        cls.html = HTML(cls.home)
        cls.config = pagina.read_yaml(pagina.SITE / "config.yml")

    def test_public_inventory(self):
        self.assertEqual(set(self.files) - set(pagina.old_urls()), {
            "index.html", "404.html", "pagina.css", "compartilhar.jpg",
            "territorio.webp", "territorio-720.webp",
            "fontes/LibertinusSerif-Regular.woff2", "fontes/SourceSans3-Regular.woff2",
            "fontes/SourceSans3-Semibold.woff2", "licencas/LICENSE-Libertinus.txt",
            "licencas/LICENSE-SourceSans3.txt", "licencas/livro.txt", "licencas/LICENSE-CODE.txt",
        })
        for name in self.files:
            if name.endswith(".woff2"):
                self.assertTrue(self.files[name].startswith(b"wOF2"))

    def test_redirects_are_minimal(self):
        self.assertEqual(len(pagina.old_urls()), 40)
        for name in pagina.old_urls():
            with self.subTest(name=name):
                page = HTML(self.files[name].decode())
                self.assertEqual([tag for tag, _ in page.tags],
                                 ["html", "head", "meta", "meta", "meta", "meta", "title", "body", "a"])
                self.assertEqual(page.text, ["Redirecionamento", "Voltar à página do livro"])
                self.assertEqual(page.values("href"), ["/dicas/"])
                self.assertIn(("meta", {"http-equiv": "refresh", "content": "0; url=/dicas/"}), page.tags)
        error = HTML(self.files["404.html"].decode())
        self.assertIn("/dicas/", error.values("href"))

    def test_public_content_and_links(self):
        visible = " ".join(self.html.text)
        self.assertIn(self.config["previsao"], visible)
        self.assertNotRegex(visible, r"(?i)\bDICAS\b|preliminar|começar a leitura|como citar")
        self.assertNotRegex(self.home, r"(?i)<(?:script|iframe|form|input)\b|github\.com/|\.qmd\b")
        self.assertIn('lang="pt-BR"', self.home)
        self.assertIn("https://rfsaldanha.github.io/", self.html.values("href"))
        self.assertIn("#sumario", self.html.values("href"))
        self.assertIn("#aviso", self.html.values("href"))
        for href in self.html.values("href") + self.html.values("src"):
            if href.startswith("#"):
                self.assertIn(href[1:], self.html.values("id"))
            elif not href.startswith(("https://", "mailto:")):
                self.assertTrue(href.startswith("/dicas/"))
                self.assertIn(href.removeprefix("/dicas/"), self.files)
        for srcset in self.html.values("srcset"):
            for entry in srcset.split(","):
                self.assertIn(entry.split()[0].removeprefix("/dicas/"), self.files)
        for url in re.findall(r'url\("([^"]+)"\)', self.files["pagina.css"].decode()):
            self.assertIn(url, self.files)

    def test_contents_and_numbering(self):
        parts = pagina.read_yaml(pagina.ROOT / "_quarto-web.yml")["book"]["chapters"]
        parts = [part for part in parts if isinstance(part, dict) and "part" in part]
        blocks = re.findall("<details>(.*?)</details>", self.home, re.S)
        self.assertEqual(len(blocks), len(parts))
        number = 1
        for part, block in zip(parts, blocks):
            files = [p for p in part["chapters"] if p.startswith("chapters/")]
            titles = [pagina.chapter_title(pagina.ROOT / p) for p in files]
            label, name = part["part"].split(" — ", 1)
            self.assertEqual(HTML(block).text, [label, "— " + name, *titles])
            self.assertIn(f'<ol start="{number}">', block)
            self.assertNotIn("href=", block)
            number += len(titles)
        self.assertIn(f"{number - 1} capítulos", self.html.text)
        self.assertIn(f"{len(parts)} partes", self.html.text)
        cards = {card["codigo"] for card in pagina.indicators(pagina.ROOT)}
        sources = pagina.read_yaml(pagina.ROOT / "sources/data/sources.yml")
        self.assertIn(f"{len(cards)} fichas de indicadores", self.html.text)
        self.assertIn(f"{len(sources)} registros no catálogo de fontes", self.html.text)

    def test_metadata_and_images(self):
        self.assertIn(("link", {"rel": "canonical", "href": pagina.URL}), self.html.tags)
        og = {a["property"]: a["content"] for t, a in self.html.tags if t == "meta" and "property" in a}
        self.assertEqual(og["og:url"], pagina.URL)
        self.assertEqual(og["og:image"], pagina.URL + "compartilhar.jpg")
        self.assertTrue(og["og:image:alt"] and self.html.values("alt")[0])
        for name, size in [("compartilhar.jpg", (1200, 630)), ("territorio.webp", (1536, 1024)),
                           ("territorio-720.webp", (720, 480))]:
            with Image.open(BytesIO(self.files[name])) as image:
                self.assertEqual(image.size, size)
                self.assertEqual(image.format, "JPEG" if name.endswith(".jpg") else "WEBP")
                image.verify()

    def test_contact(self):
        form = self.config["formulario"]
        if form:
            self.assertIn(form, self.html.values("href"))
            self.assertNotIn("mailto:", self.home)
        else:
            links = [urlsplit(url) for url in self.html.values("href") if url.startswith("mailto:")]
            self.assertEqual(len(links), 1)
            self.assertEqual(links[0].path, pagina.EMAIL)
            self.assertIn(pagina.EMAIL, self.html.text)
            query = parse_qs(links[0].query)
            self.assertIn("lançamento", query["subject"][0])
            self.assertIn("Gostaria de receber", query["body"][0])
        sample = "https://example.org/aviso?a=1&b=2"
        alt = pagina.contact(sample, "Título")
        self.assertIn(sample, HTML(alt).values("href"))
        self.assertNotIn("mailto:", alt)
        with self.assertRaises(ValueError):
            pagina.contact("http://example.org", "Título")

    def test_unexpected_or_modified_files(self):
        with TemporaryDirectory() as tmp:
            site = Path(tmp) / "site"
            shutil.copytree(pagina.OUTPUT, site)
            for name in ("livro.pdf", "dados.csv", "search.json", "index.qmd", "capa.png",
                         ".oculto", "chapters/part-2/12-outro.html", "exemplo.js"):
                with self.subTest(name=name):
                    path = site / name
                    path.write_bytes(b"extra")
                    with self.assertRaises(ValueError):
                        pagina.check(site, self.files)
                    path.unlink()
            for name in ("index.html", "territorio.webp", *pagina.old_urls()[:2]):
                path = site / name
                path.write_bytes(self.files[name] + b"<p>Extra</p>")
                with self.assertRaises(ValueError):
                    pagina.check(site, self.files)
                path.write_bytes(self.files[name])
            path = site / "pagina.css"
            path.unlink()
            with self.assertRaises(ValueError):
                pagina.check(site, self.files)
            path.symlink_to(pagina.OUTPUT / "pagina.css")
            with self.assertRaises(ValueError):
                pagina.check(site, self.files)

    def test_counts_and_titles_from_updated_sources(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "indicators/data"
            folder.mkdir(parents=True)
            (folder / "a.yml").write_text("codigo: A")
            (folder / "b.yml").write_text("indicators: [{codigo: B}, {codigo: C}]")
            self.assertEqual(pagina.count_unique(pagina.indicators(root), "codigo"), 3)
            (folder / "c.yml").write_text("codigo: B")
            with self.assertRaises(ValueError):
                pagina.count_unique(pagina.indicators(root), "codigo")
            chapter = root / "chapters/part-1/01-novo.qmd"
            chapter.parent.mkdir(parents=True)
            chapter.write_text("# Novo & atualizado {#sec-novo}\n\nTexto reservado.")
            (root / "_quarto-web.yml").write_text(
                "book:\n  chapters:\n    - part: Parte I — Teste\n"
                "      chapters: [chapters/part-1/01-novo.qmd, backmatter/indice.qmd]\n")
            block, parts, chapters = pagina.contents(root)
            self.assertEqual((parts, chapters), (1, 1))
            self.assertIn("Novo &amp; atualizado", block)
            self.assertNotIn("Texto reservado", block)


if __name__ == "__main__":
    unittest.main()
