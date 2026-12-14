"""Pruebas de la sala Bitvavo (CRITERIOS.md §11). Sin internet:  python -m unittest test_sala_bitvavo"""
import csv
import os
import tempfile
import unittest

import sala_bitvavo as s

T0 = 1_800_000_000
P = {"XBTEUR": 60000.0, "ETHEUR": 2000.0}


def nuevo():
    est = s.estado_nuevo(P, "2027-01-15T08:00:00+00:00")
    est["inicio"] = "2027-01-15T08:00:00+00:00"
    return est, os.path.join(tempfile.mkdtemp(), "ops.csv")


def t(est, dias):
    from datetime import datetime
    return datetime.fromisoformat(est["inicio"]).timestamp() + dias * s.DIA


def ag(est, nombre):
    return next(a for a in est["agentes"] if a["nombre"] == nombre)


class TestSalaBitvavo(unittest.TestCase):
    def test_todo_de_golpe_compra_una_vez_con_costes(self):
        est, ops = nuevo()
        mins = {"XBTEUR": 5.0, "ETHEUR": 5.0}
        s.paso(est, P, mins, t(est, 0), ops)
        s.paso(est, P, mins, t(est, 1), ops)
        a = ag(est, s.GOLPE)
        self.assertEqual(a["operaciones"], 2)
        self.assertAlmostEqual(a["efectivo"], 0.0)
        esperado = 45 * (1 - s.FEE) / (1 + s.SLIP) * 2
        self.assertAlmostEqual(s.valor(a, P), esperado, places=9)

    def test_compra_semanal_9_semanas_y_para(self):
        est, ops = nuevo()
        mins = {"XBTEUR": 5.0, "ETHEUR": 5.0}
        for d in range(0, 120):                       # una ejecución al día durante 4 meses
            s.paso(est, P, mins, t(est, d + 0.1), ops)
        a = ag(est, s.DCA)
        self.assertEqual(a["semanas_hechas"], 9)
        self.assertEqual(a["operaciones"], 18)
        self.assertAlmostEqual(a["efectivo"], 0.0)

    def test_varias_ejecuciones_en_la_misma_semana_no_repiten_compra(self):
        est, ops = nuevo()
        mins = {"XBTEUR": 5.0, "ETHEUR": 5.0}
        for h in range(0, 6 * 24, 6):                 # cada 6 h durante 6 días
            s.paso(est, P, mins, t(est, h / 24), ops)
        self.assertEqual(ag(est, s.DCA)["operaciones"], 2)
        self.assertAlmostEqual(ag(est, s.DCA)["efectivo"], 80.0)

    def test_minimo_no_alcanzado_se_acumula(self):
        est, ops = nuevo()
        mins = {"XBTEUR": 8.0, "ETHEUR": 5.0}            # BTC pide 8 €: la semana 1 no llega, la 2 compra 10 €
        s.paso(est, P, mins, t(est, 0.1), ops)
        a = ag(est, s.DCA)
        self.assertAlmostEqual(a["pendiente"]["XBTEUR"], 5.0)
        self.assertNotIn("XBTEUR", a["posiciones"])
        s.paso(est, P, mins, t(est, 7.1), ops)
        filas = [r for r in csv.DictReader(open(ops)) if r["agente"] == s.DCA and r["moneda"] == "XBTEUR"]
        self.assertEqual([float(r["importe_eur"]) for r in filas], [10.0])
        self.assertAlmostEqual(a["pendiente"]["XBTEUR"], 0.0)

    def test_ejecucion_completa_en_demo(self):
        d = tempfile.mkdtemp()
        import subprocess, sys
        for k in range(3):
            r = subprocess.run([sys.executable, "sala_bitvavo.py", "--demo", "4", "--datos", d, "--ahora", str(T0 + k * 8 * s.DIA)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
        for f in ("estado.json", "historial_v2.csv", "operaciones.csv", "resumen.md"):
            self.assertTrue(os.path.exists(os.path.join(d, f)))
        hist = list(csv.DictReader(open(os.path.join(d, "historial_v2.csv"))))
        self.assertEqual(len(hist), 3)
        self.assertIn(s.DCA, hist[0])


if __name__ == "__main__":
    unittest.main()
