"""Web independiente: archivo autónomo, política de seguridad, límites iguales al motor y lógica del navegador (Node)."""
import re
import shutil
import subprocess
import unittest
from pathlib import Path

from oficina_v2.web.construir import AQUI, CABECERAS, construir, huella

RAIZ = Path(__file__).resolve().parent


class Web(unittest.TestCase):
    def setUp(self):
        self.html = (AQUI / "index.html").read_text(encoding="utf-8")

    def test_index_al_dia(self):
        self.assertEqual(self.html, construir(), "ejecuta: python -m oficina_v2.web.construir")
        self.assertNotIn("@@", self.html)
        self.assertEqual((AQUI / "_headers").read_text(encoding="utf-8"), CABECERAS)

    def test_autonoma_y_cerrada(self):
        csp = re.search(r'Content-Security-Policy" content="([^"]+)"', self.html)[1]
        self.assertTrue(csp.startswith("default-src 'none'"))
        self.assertIn("connect-src wss://ws.kraken.com wss://ws.bitvavo.com;", csp)
        self.assertNotIn("unsafe", csp)
        scripts = re.findall(r"<script[^>]*>(.*?)</script>", self.html, re.S)
        self.assertEqual(len(scripts), 1)
        self.assertIn(huella(scripts[0]), csp)
        self.assertIn(huella(re.search(r"<style>(.*?)</style>", self.html, re.S)[1]), csp)
        self.assertNotRegex(self.html, r'\s(src|style|on\w+)="')
        fuera = set(re.findall(r"(?:https?|wss?)://[^\s\"';/]+", self.html)) - {"http://www.w3.org"}
        self.assertEqual(fuera, {"wss://ws.kraken.com", "wss://ws.bitvavo.com"})

    def test_sin_claves_ni_almacenamiento_ni_html_inyectado(self):
        js = (AQUI / "vivo.js").read_text(encoding="utf-8")
        for malo in ("innerHTML", "insertAdjacent", "document.write", "eval(", "localStorage", "cookie", "apiKey",
                     "signature", "privateCreate", "add_order", "ws-auth"):
            self.assertNotIn(malo, js)

    def test_no_promete_precios_ni_ganancias(self):
        for malo in ("llegan en directo", "Si compras, pagas", "Si vendes, recibes", "garantizad", "rentable"):
            self.assertNotIn(malo, self.html)
        for frase in ("orientativos", "Ningún exchange garantiza", "no garantías", "puede superar"):
            self.assertIn(frase, self.html)

    def test_dice_lo_importante_sin_javascript(self):
        for frase in ("Todavía no compra ni vende", "Ninguno", "no superó la prueba", "No los entrena".lower(), "Sin datos",
                      "9 de febrero de 2027", "90 €", "25 %", "50 %", "12 %", "0,8 %"):
            self.assertIn(frase, self.html)

    @unittest.skipUnless(shutil.which("node"), "Node no instalado")
    def test_logica_del_navegador(self):
        r = subprocess.run(["node", "--test", "test_oficina_v2_web.js"], cwd=RAIZ, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout[-4000:] + r.stderr[-2000:])


if __name__ == "__main__":
    unittest.main()
