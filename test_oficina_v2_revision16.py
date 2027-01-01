"""Revisión T6 de la PR #16: panel en móvil, gráfico, formato y frenos del motor sometidos a rondas adversas."""
import random
import re
import tempfile
import unittest
from decimal import Decimal as D
from pathlib import Path

from oficina_v2.__main__ import demo_data
from oficina_v2.dashboard import eur, history_chart, render
from oficina_v2.engine import Config, Engine
from oficina_v2.market import PAIRS, Candle, Quote, Rules

AHORA = 1_800_000_000


class PanelT6(unittest.TestCase):
    def pintar(self, **cambios):
        with tempfile.TemporaryDirectory() as td:
            e = Engine(Path(td) / "a.sqlite", Config(), "shadow", exchange="kraken")
            try:
                e.step(*demo_data(AHORA), AHORA)
                r = e.report()
                r.update(cambios)
                render(r, Path(td) / "p.html")
                return (Path(td) / "p.html").read_text(encoding="utf-8")
            finally:
                e.db.close()

    def test_movil_la_columna_puede_encoger(self):
        """Con «1fr» el menú imponía 594 px de ancho en una pantalla de 360."""
        movil = self.pintar().split("@media(max-width:950px)")[1]
        self.assertIn(".shell{grid-template-columns:minmax(0,1fr)}", movil)

    def test_una_sola_ronda_no_pinta_un_grafico_vacio(self):
        r = {"history": [{"ts": 1, "equity": 90}], "benchmark_history": [{"ts": 1, "name": "cash", "equity": "90"}]}
        self.assertNotIn("<svg", history_chart(r))
        r["history"].append({"ts": 2, "equity": 90})
        self.assertIn("<svg", history_chart(r))

    def test_importes_en_formato_espanol(self):
        self.assertEqual(eur("46559.35"), "46.559,35 €")
        self.assertEqual(eur("-0.5"), "-0,50 €")
        self.assertEqual(eur(None), "—")

    def test_la_hora_del_precio_lleva_segundos(self):
        """El precio vale 30 s: sin segundos, lectura y caducidad salían iguales."""
        s = self.pintar(market_quotes={"XBTEUR": {"price": "46559.35", "observed": AHORA, "max_age": 30}})
        self.assertIn("08:00:00 UTC", s)
        self.assertIn("08:00:30 UTC", s)

    def test_se_recarga_solo_y_sin_scripts(self):
        s = self.pintar()
        self.assertIn('<meta http-equiv="refresh" content="60">', s)
        self.assertNotIn("<script", s)

    def test_decisiones_en_palabras(self):
        filas = self.pintar().split('id="auditoria"')[1]
        self.assertIn("<td>BTC/EUR</td>", filas)
        self.assertIn("<td>Compra</td>", filas)
        self.assertIn("<td>Solo observada</td>", filas)
        self.assertNotIn("<td>XBTEUR</td>", filas)

    def test_sin_freno_no_parece_un_aviso_ni_permiso_para_operar(self):
        riesgo = self.pintar().split('id="riesgo"')[1].split("</section>")[0]
        self.assertNotIn('class="notice"', riesgo)
        self.assertIn("compras y ventas ficticias siguen bloqueadas", riesgo)
        self.assertIn('class="notice">caída', self.pintar(halt="caída máxima"))


class RiesgoAdverso(unittest.TestCase):
    """Rondas inventadas (no mide rentabilidad): se comprueban los límites, no la señal."""

    def simular(self, semilla, rondas=160):
        rnd = random.Random(semilla)
        c = Config()
        reglas = {p: Rules(D(".0001"), D(5), 6) for p in PAIRS}
        vistos = {"ordenes": 0, "frenos": 0, "rechazos": 0}
        with tempfile.TemporaryDirectory() as td:
            e = Engine(Path(td) / "r.sqlite", c, "demo", exchange="demo")
            try:
                t0 = AHORA // 3600 * 3600
                cierres = {p: [D(100)] for p in PAIRS}
                deriva = D(0)
                for n in range(130 + rondas):
                    if n % 25 == 0:
                        deriva = D(rnd.choice([-30, -8, 8, 15])) / 1000
                    for p in PAIRS:
                        cierres[p].append(max(D("1"), cierres[p][-1] * (1 + deriva + D(rnd.randint(-10, 10)) / 1000)).quantize(D(".0001")))
                    if n < 130:
                        continue
                    fin = t0 + n * 3600
                    ahora = fin + 60
                    velas = {p: [Candle(fin - (121 - i) * 3600, v, v) for i, v in enumerate(cierres[p][-121:])] for p in PAIRS}
                    libros = {}
                    for p in PAIRS:
                        m = cierres[p][-1]
                        ancho = D(rnd.choice([1, 1, 1, 30])) / 1000          # a veces, horquilla del 6 %
                        fondo = D(rnd.choice([1000, 1000, 1000, 0])) + D(".01")  # a veces, libro casi vacío
                        visto = ahora - rnd.choice([0, 0, 0, 0, 31])           # a veces, precio caducado
                        libros[p] = Quote(p, visto, ((m * (1 - ancho), fondo),), ((m * (1 + ancho), fondo),))
                    antes = e.report()
                    freno = bool(antes["halt"])
                    if not e.step(velas, libros, reglas, ahora):
                        vistos["rechazos"] += 1
                        despues = e.report()
                        for k in ("cash", "positions", "orders"):
                            self.assertEqual(antes[k], despues[k])
                        continue
                    r = e.report()
                    vistos["ordenes"] = r["orders"]
                    vistos["frenos"] += bool(r["halt"])
                    self.assertGreaterEqual(D(r["cash"]), 0)
                    patrimonio = e.equity(libros)
                    nuevas = [x for x in e.db.execute("SELECT * FROM orders WHERE ts=?", (ahora,))]
                    for o in nuevas:
                        if o["side"] == "BUY":
                            self.assertFalse(freno, "compra con el freno puesto")
                            self.assertLessEqual(D(o["gross"]) + D(o["fee"]), D(c.ticket))
                            q = e.holdings()[o["pair"]][0]
                            self.assertLessEqual(q * libros[o["pair"]].mark, patrimonio * D(c.max_asset))
                            self.assertLessEqual(e.exposure(libros), patrimonio * D(c.max_total))
                    caja = D(c.capital)
                    for o in e.db.execute("SELECT * FROM orders"):
                        caja += (D(o["gross"]) if o["side"] == "SELL" else -D(o["gross"])) - D(o["fee"])
                    self.assertAlmostEqual(caja, D(r["cash"]), places=12)
                    self.assertFalse(freno and not r["halt"], "el freno no se quita solo")
            finally:
                e.db.close()
        return vistos

    def test_limites_en_rondas_adversas(self):
        total = [self.simular(s) for s in range(8)]
        self.assertGreater(sum(t["ordenes"] for t in total), 20)    # la prueba opera de verdad
        self.assertGreater(sum(t["rechazos"] for t in total), 50)


if __name__ == "__main__":
    unittest.main()
