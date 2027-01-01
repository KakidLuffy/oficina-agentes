import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from oficina_v2.dashboard import render
from oficina_v2.engine import Engine, Config
from oficina_v2.__main__ import main

class Panel(unittest.TestCase):
    def test_preview_without_quotes(self):
        with tempfile.TemporaryDirectory() as td:
            e=Engine(Path(td)/"test.sqlite",Config(),"shadow",exchange="kraken")
            p=Path(td)/"panel.html"
            try:
                render(e.report(),p)
                s=p.read_text()
                for phrase in ("SOLO OBSERVACIÓN", "Sin datos", "regime-consensus-v1", "no los entrena", "Última ronda válida"):
                    self.assertIn(phrase,s)
                self.assertNotIn("<script",s)
            finally: e.db.close()
    def test_quotes_and_escaped_alert(self):
        with tempfile.TemporaryDirectory() as td:
            e=Engine(Path(td)/"test.sqlite",Config(),"shadow",exchange="bitvavo")
            p=Path(td)/"panel.html"
            try:
                r=e.report()
                r["market_quotes"]={"XBTEUR":{"price":"123.45","observed":1800000000,"max_age":30}}
                r["alerts"]=[{"level":"test","message":"<script>alert(1)</script>"}]
                render(r,p)
                s=p.read_text()
                self.assertIn("123.45 €",s)
                self.assertIn("válido hasta",s)
                self.assertIn("Bitvavo",s)
                self.assertIn("&lt;script&gt;",s)
                self.assertNotIn("<script>",s)
            finally: e.db.close()
    def test_default_is_shadow_not_demo(self):
        with tempfile.TemporaryDirectory() as td, patch("sys.argv",["oficina_v2","--db",td+"/shadow.sqlite"]), patch("oficina_v2.__main__.KrakenPublic") as source, patch("oficina_v2.__main__.demo_data") as demo, patch("builtins.print"):
            source.return_value.candles.side_effect=ValueError("test")
            with self.assertRaises(SystemExit) as exc: main()
            self.assertEqual(exc.exception.code,2)
            source.assert_called_once()
            demo.assert_not_called()
