"""Correcciones de la revisión de Claude sobre Oficina 2.0 (rama claude/v2-correcciones)."""
import tempfile
import time
import unittest
from dataclasses import replace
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


class TestEstadosDeBloqueo(unittest.TestCase):
    """STOP (lo bloquea todo) y freno de entradas (deja vender) son estados distintos y persistentes."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ruta = Path(self.tmp.name) / "t.sqlite"
        self.e = Engine(self.ruta, Config(), "demo")
        self.t = 1800000100
        self.e.step(*datos(self.t, 1), self.t)
        self.assertEqual(len(self.e.holdings()), 2)

    def tearDown(self):
        self.e.db.close()
        self.tmp.cleanup()

    def reiniciar(self):
        self.e.db.close()
        self.e = Engine(self.ruta, Config(), "demo")

    def ronda(self, horas, *a, **k):
        t = self.t + 3600 * horas
        return self.e.step(*datos(t, *a, **k), t)

    def ultimas(self):
        return {(d["side"], d["status"]) for d in self.e.report()["decisions"][:2]}

    def test_stop_manual_con_cualquier_motivo_bloquea_las_ventas(self):
        self.e.stop("revisión manual")
        self.ronda(1, -3, precio_final=100, minimo=1)
        self.assertEqual(self.ultimas(), {("SELL", "REJECTED")})
        self.assertEqual(len(self.e.holdings()), 2)

    def test_stop_sobrevive_al_reinicio_y_sigue_bloqueando_ventas(self):
        self.e.stop("revisión manual")
        self.reiniciar()
        self.ronda(1, -3, precio_final=100, minimo=1)
        self.assertEqual(self.ultimas(), {("SELL", "REJECTED")})
        self.assertEqual(self.e.report()["halt_kind"], "STOP")

    def test_stop_despues_de_la_caida_pasa_a_bloquearlo_todo(self):
        self.ronda(1, 1, precio_final=30, minimo=1)          # caída sin señal de venta
        self.assertEqual(self.e.report()["halt_kind"], "ENTRADAS")
        self.e.stop("revisión manual")
        self.ronda(2, -3, precio_final=30, minimo=1)
        self.assertEqual(len(self.e.holdings()), 2)
        self.assertEqual(self.e.report()["halt_kind"], "STOP")

    def test_base_antigua_sin_tipo_un_motivo_desconocido_cuenta_como_stop(self):
        with self.e.db:
            self.e.put("halt", "parada escrita por una versión anterior")
            self.e.db.execute("DELETE FROM state WHERE key='halt_kind'")
        self.reiniciar()
        self.ronda(1, -3, precio_final=100, minimo=1)
        self.assertEqual(len(self.e.holdings()), 2)

    def test_base_antigua_con_freno_por_caida_sigue_dejando_vender(self):
        with self.e.db:
            self.e.put("halt", "caída máxima de cartera; revisión manual")
            self.e.db.execute("DELETE FROM state WHERE key='halt_kind'")
        self.reiniciar()
        self.ronda(1, -3, precio_final=100, minimo=1)
        self.assertEqual(self.e.holdings(), {})

    def test_freno_por_caida_sobrevive_al_reinicio_deja_vender_y_veta_compras(self):
        self.ronda(1, 1, precio_final=30, minimo=1)
        self.reiniciar()
        self.ronda(2, -3, precio_final=30, minimo=1)
        self.assertEqual(self.e.holdings(), {})
        self.ronda(3, 1, precio_final=35)
        self.assertEqual(self.ultimas(), {("BUY", "REJECTED")})

    def test_limite_diario_deja_vender(self):
        with self.e.db:
            self.e.put("daily", str((self.t + 3600) // 86400))
            self.e.put("daily_equity", "100")                # 90 € frente a 100 €: límite diario superado
        self.ronda(1, -3, precio_final=100, minimo=1)
        self.assertEqual(self.ultimas(), {("SELL", "FILLED")})

    def test_con_freno_no_se_vende_a_un_precio_caducado(self):
        self.ronda(1, 1, precio_final=30, minimo=1)
        t = self.t + 7200
        c, q, r = datos(t, -3, precio_final=30, minimo=1)
        q = {p: replace(v, observed=t - 31) for p, v in q.items()}
        self.assertFalse(self.e.step(c, q, r, t))
        self.assertEqual(len(self.e.holdings()), 2)
        self.assertTrue(self.ronda(2, -3, precio_final=30, minimo=1))   # con precio válido sí vende
        self.assertEqual(self.e.holdings(), {})

    def test_con_freno_no_se_fuerza_una_venta_sin_liquidez(self):
        self.ronda(1, 1, precio_final=30, minimo=1)
        t = self.t + 7200
        c, q, r = datos(t, -3, precio_final=30, minimo=1)
        q = {p: replace(v, bids=((v.bids[0][0], D("0.0001")),)) for p, v in q.items()}
        self.e.step(c, q, r, t)
        self.assertEqual(self.ultimas(), {("SELL", "REJECTED")})
        self.assertEqual(len(self.e.holdings()), 2)

    def test_sin_senal_de_salida_la_posicion_sigue_expuesta(self):
        """Limitación conocida y documentada: el freno no liquida por su cuenta."""
        self.ronda(1, 1, precio_final=30, minimo=1)
        self.assertEqual(len(self.e.holdings()), 2)

    def test_la_contabilidad_cuadra_despues_del_freno_la_venta_y_el_reinicio(self):
        self.ronda(1, 1, precio_final=30, minimo=1)
        self.ronda(2, -3, precio_final=30, minimo=1)
        self.reiniciar()
        r = self.e.report()
        self.assertEqual(D(r["cash"]), D(r["equity"]))
        self.assertEqual(D(r["realized"]), D(r["equity"]) - D(r["capital"]))
        flujos = sum((D(o["gross"]) - D(o["fee"]) if o["side"] == "SELL" else -D(o["gross"]) - D(o["fee"])
                      for o in self.e.db.execute("SELECT * FROM orders")), D(0))
        self.assertEqual(D(r["capital"]) + flujos, D(r["cash"]))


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
