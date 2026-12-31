"""Correcciones de la revisión de Claude sobre Oficina 2.0 (rama claude/v2-correcciones)."""
import tempfile
import time
import unittest
from decimal import Decimal as D
from pathlib import Path
from unittest import mock

from oficina_v2 import advisor
from oficina_v2.engine import Engine, Config, EMERGENCIA
from oficina_v2.market import Candle, Quote, Rules, PAIRS


def datos(now, pendiente, precio_final=None, minimo=5):
    end = int(now) // 3600 * 3600
    c, q, r = {}, {}, {}
    for p in PAIRS:
        vals = [D(100) * (1 + D(pendiente) * j / D(1000)) for j in range(121)]
        if precio_final is not None:
            vals = [v * D(precio_final) / vals[-1] for v in vals]
        c[p] = [Candle(end - (121 - j) * 3600, v, v) for j, v in enumerate(vals)]
        px = vals[-1]
        q[p] = Quote(p, now, ((px * D(".999"), D(1000)),), ((px * D("1.001"), D(1000)),))
        r[p] = Rules(D(".001"), D(minimo), 6)
    return c, q, r


class TestFrenos(unittest.TestCase):
    def preparar(self):
        e = Engine(Path(tempfile.mkdtemp()) / "t.sqlite", Config(), "demo")
        t0 = time.time()
        e.step(*datos(t0, 1), t0)
        self.assertEqual(len(e.holdings()), 2)
        return e, t0

    def test_caida_maxima_bloquea_compras_pero_deja_vender(self):
        e, t0 = self.preparar()
        t1 = t0 + 3600
        e.step(*datos(t1, -3, precio_final=30, minimo=1), t1)  # caída fuerte + señal de venta
        self.assertIn("caída máxima", e.get("halt"))
        self.assertEqual(e.holdings(), {})                    # ha podido vender
        t2 = t1 + 3600
        e.step(*datos(t2, 1, precio_final=35), t2)            # señal de compra con el freno puesto
        self.assertEqual(e.holdings(), {})
        ult = e.report()["decisions"][0]
        self.assertEqual((ult["side"], ult["status"]), ("BUY", "REJECTED"))

    def test_stop_de_emergencia_lo_bloquea_todo(self):
        e, t0 = self.preparar()
        t1 = t0 + 3600
        e.step(*datos(t1, -3, precio_final=30, minimo=1), t1, emergency=True)
        self.assertTrue(e.get("halt").startswith(EMERGENCIA))  # la caída no sobrescribe el STOP
        self.assertEqual(len(e.holdings()), 2)                # no vende: revisión humana

    def test_posicion_por_debajo_del_minimo_queda_atrapada_y_se_avisa(self):
        e, t0 = self.preparar()
        t1 = t0 + 3600
        e.step(*datos(t1, -3, precio_final=30, minimo=5), t1)  # 0,088 × 30 = 2,65 € < 5 € mínimo
        self.assertEqual(len(e.holdings()), 2)
        self.assertIn("inferior al mínimo", e.report()["decisions"][0]["reason"])


class TestOllama(unittest.TestCase):
    def test_sin_ollama_da_un_error_claro_y_rapido(self):
        with mock.patch.object(advisor, "models", return_value=[]):
            with self.assertRaisesRegex(RuntimeError, "Ollama no responde"):
                advisor.summarize({}, [])

    def test_modelo_no_instalado(self):
        with mock.patch.object(advisor, "models", return_value=["llama3.2:3b"]):
            with self.assertRaisesRegex(RuntimeError, "no está instalado"):
                advisor.summarize({}, [], "otro:1b")


if __name__ == "__main__":
    unittest.main()
