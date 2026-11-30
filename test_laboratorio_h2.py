"""Pruebas del laboratorio H2 (CRITERIOS.md §10). Sin internet:  python -m unittest test_laboratorio_h2"""
import unittest

import laboratorio_h2 as h


def serie(n=400):
    import math
    return [100 * (1 + 0.3 * math.sin(i / 25)) + i * 0.05 for i in range(n)]


class TestH2(unittest.TestCase):
    def test_no_mira_el_futuro(self):
        c = serie()
        for v in h.VARIANTES:
            base = h.decisiones(c, v)
            corte = 200
            alterada = c[:corte + 1] + [x * 3 for x in c[corte + 1:]]
            antes = [d for d in base if d[0] <= corte]
            self.assertEqual(antes, [d for d in h.decisiones(alterada, v) if d[0] <= corte])

    def test_siempre_dentro_es_igual_que_mantener(self):
        c = serie()
        decs = [(i, 1.0) for i in range(h.WARM, len(c), h.PASO)]
        f, expo, ops, _ = h.simular(c, decs, h.WARM, len(c), curva=True)
        m, _ = h.mantener(c, h.WARM, len(c))
        self.assertAlmostEqual(f, m, places=9)
        self.assertEqual(ops, 1)
        self.assertGreater(expo, 0.99)

    def test_costes_al_entrar_y_salir(self):
        c = [100.0] * 100
        decs = [(30, 1.0), (37, 0.0)]
        f, _, ops, _ = h.simular(c, decs, 30, 100)
        self.assertEqual(ops, 2)
        self.assertAlmostEqual(f, 10 * (1 - h.FEE) ** 2 * (1 - h.SLIP) / (1 + h.SLIP), places=9)

    def test_h2b_solo_reajusta_con_cambios_de_10_puntos(self):
        c = serie(600)
        pesos = [w for _, w in h.decisiones(c, h.VARIANTES[1])]
        for a, b in zip(pesos, pesos[1:]):
            self.assertTrue(a == b or abs(a - b) >= h.UMBRAL_PESO)
        self.assertTrue(all(0 <= w <= 1 for w in pesos))

    def test_examen_con_datos_de_demo(self):
        import laboratorio as lab
        series = {s: lab.demo(s, 1440) for s, _ in h.MONEDAS}
        r = h.examinar(series, h.VARIANTES[0], n_azar=50)
        self.assertIn(r["veredicto"], ("PROMETEDORA", "DESCARTADA"))
        self.assertEqual(set(r["por_moneda"]), {"BTC", "ETH"})
        self.assertEqual(r["veredicto"] == "PROMETEDORA", not r["motivos"])


if __name__ == "__main__":
    unittest.main()
