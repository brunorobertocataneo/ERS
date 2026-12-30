"""Verifica caminhos locais do site com python3 -m unittest discover -s tests."""
from html.parser import HTMLParser
from pathlib import Path
import unittest
from urllib.parse import unquote, urlsplit


class Referencias(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        for atributo, valor in attrs:
            if atributo in {"href", "src"} and valor:
                self.links.append((self.getpos()[0], valor))


class TestLinksDoSite(unittest.TestCase):
    def test_paginas_apontam_para_arquivos_locais_existentes(self):
        raiz = Path(__file__).resolve().parents[1]
        paginas = sorted((raiz / "seguros").glob("*.html"))
        self.assertTrue(paginas, "Nenhuma página de seguro encontrada")
        for pagina in [raiz / "index.html", *paginas]:
            parser = Referencias()
            parser.feed(pagina.read_text(encoding="utf-8"))
            for linha, link in parser.links:
                url = urlsplit(link)
                if url.scheme or url.netloc or not url.path:
                    continue
                caminho = unquote(url.path)
                destino = raiz / caminho.lstrip("/") if caminho.startswith("/") else pagina.parent / caminho
                with self.subTest(pagina=str(pagina.relative_to(raiz)), linha=linha, link=link):
                    relativo = destino.resolve().relative_to(raiz)
                    atual = raiz
                    for parte in relativo.parts:
                        self.assertIn(parte, {item.name for item in atual.iterdir()})
                        atual /= parte
                    self.assertTrue(atual.exists(), f"Destino ausente: {link}")
