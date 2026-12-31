"""Investigación multiactivo (sin red)."""
import unittest
from decimal import Decimal as D

from oficina_v2 import multiactivo as m
from oficina_v2.market import Candle


class TestMultiactivo(unittest.TestCase):
    def test_holm(self):
        adj = m.holm([0.01, 0.04, 0.03, 0.2])
        self.assertAlmostEqual(adj[0], 0.04)
        self.assertAlmostEqual(adj[2], 0.09)          # 3 × 0,03
        self.assertAlmostEqual(adj[1], 0.09)          # max(0,09; 2 × 0,04 = 0,08)
        self.assertAlmostEqual(adj[3], 0.2)

    def test_p_placebo_nunca_es_cero(self):
        self.assertAlmostEqual(m.p_placebo(1.0, 2000), 1 / 2001)
        self.assertAlmostEqual(m.p_placebo(0.0, 2000), 1.0)

    def test_rellenar_huecos_con_cierre_anterior(self):
        velas = [Candle(0, D(1), D(2)), Candle(7200, D(3), D(4))]
        serie, huecos = m.rellenar(velas, 0, 3 * 3600)
        self.assertEqual([c.opened for c in serie], [0, 3600, 7200])
        self.assertEqual((serie[1].open, serie[1].close, huecos), (D(2), D(2), 1))

    def test_criterio_exige_las_tres_condiciones(self):
        base = {"trials": 2000, "holdout": {"return_pct": 3.0}, "hold_matched_weight": {"return_pct": 1.0}}
        r = {"A": dict(base, placebo_percentile=0.9999), "B": dict(base, placebo_percentile=0.94),
             "C": dict(base, placebo_percentile=0.9999, holdout={"return_pct": -1.0})}
        f = m.evaluar(r)
        self.assertEqual(f["A"]["veredicto"], "PROMETEDOR")
        self.assertEqual(f["B"]["veredicto"], "DESCARTADO")   # p ≈ 0,06 > 0,05 aun siendo el último en Holm
        self.assertLess(f["A"]["p_holm"], 0.05)
        self.assertEqual(f["C"]["veredicto"], "DESCARTADO")   # no gana dinero


if __name__ == "__main__":
    unittest.main()
