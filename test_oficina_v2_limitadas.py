"""Órdenes limitadas ficticias con ejecución parcial (sin red)."""
import random
import tempfile
import unittest
from decimal import Decimal as D
from pathlib import Path

from oficina_v2.execution import Rejected
from oficina_v2.limitadas import Barra, LibroLimitadas, barras_bitvavo, barras_kraken, completar
from oficina_v2.market import Quote, Rules

H = 3600
T0 = 1800000000 // H * H                      # hora en punto
P = "XBTEUR"
R = Rules(D("0.001"), D(5), 3, D("0.01"))


def cot(now, bid=99, ask=101, pair=P):
    return Quote(pair, now, ((D(bid), D(100)),), ((D(ask), D(100)),))


def barra(i, low=95, high=105, vol=1000, base=100):
    return Barra(T0 + i * H, D(base), D(high), D(low), D(base), D(vol))


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ruta = Path(self.tmp.name) / "l.sqlite"
        self.l = self.abrir()

    def tearDown(self):
        self.l.cerrar()
        self.tmp.cleanup()

    def abrir(self, **k):
        return LibroLimitadas(self.ruta, **{"capital": "100", "fee": "0.01", "participacion": "0.1", "modelo": "total", **k})

    def poner(self, id="a", side="BUY", qty="0.5", price="98", now=T0, horas=3, **k):
        self.l.poner(id, P, side, D(qty), D(price), k.get("quote") or cot(now), R, now, horas)

    def orden(self, id="a"):
        return self.l.orden(id)


class TestColocar(Base):
    def test_solo_maker_rechaza_la_que_cruzaria_el_libro(self):
        with self.assertRaisesRegex(Rejected, "cruza"):
            self.poner(price="101")
        self.poner(price="100")                              # dentro del spread, sin cruzar

    def test_reserva_efectivo_con_comision_y_no_lo_gasta_dos_veces(self):
        self.poner("a", qty="0.5", price="98")
        self.assertEqual(self.l.disponible(), D(100) - D("49") * D("1.01"))
        self.poner("b", qty="0.5", price="98")
        with self.assertRaisesRegex(Rejected, "efectivo"):
            self.poner("c", qty="0.1", price="98")

    def test_no_vende_lo_que_no_tiene(self):
        with self.assertRaisesRegex(Rejected, "unidades"):
            self.poner(side="SELL", price="105")

    def test_minimos_precision_y_cotizacion_caducada(self):
        for k, motivo in (({"qty": "0.04"}, "mínimo"), ({"qty": "0.1234"}, "precisión"),
                          ({"quote": cot(T0 - 31)}, "cotización"), ({"horas": 0}, "inválida")):
            with self.assertRaisesRegex(Rejected, motivo):
                self.poner(**k)

    def test_repetir_la_misma_orden_no_la_duplica_y_cambiarla_falla(self):
        self.poner(); self.poner()
        self.assertEqual(len(self.l.informe()["ordenes"]), 1)
        with self.assertRaisesRegex(Rejected, "otro contenido"):
            self.poner(price="97")


class TestEjecucion(Base):
    def test_tocar_el_precio_no_basta(self):
        self.poner()
        self.l.procesar(P, [barra(0, low=98)], R, T0 + H)
        self.assertEqual(self.orden()["filled"], "0")

    def test_atravesar_el_precio_ejecuta_al_limite_nunca_mejor(self):
        self.poner()
        self.l.procesar(P, [barra(0, low=90)], R, T0 + H)
        o = self.orden()
        self.assertEqual((o["status"], D(o["filled"])), ("FILLED", D("0.5")))
        self.assertEqual(self.l.efectivo(), D(100) - D(49) * D("1.01"))

    def test_ejecucion_parcial_por_tope_de_volumen(self):
        self.poner()
        self.l.procesar(P, [barra(0, vol=2)], R, T0 + H)      # 10 % de 2 = 0,2
        self.assertEqual((self.orden()["status"], D(self.orden()["filled"])), ("PARTIAL", D("0.2")))
        self.assertEqual(self.l.disponible(), D(100) - D(49) * D("1.01"))   # lo pendiente sigue reservado
        self.l.procesar(P, [barra(1, vol=100)], R, T0 + 2 * H)
        self.assertEqual(self.orden()["status"], "FILLED")

    def test_varias_ordenes_comparten_el_volumen_de_la_barra(self):
        self.poner("a", qty="0.3"); self.poner("b", qty="0.3")
        self.l.procesar(P, [barra(0, vol=4)], R, T0 + H)      # tope conjunto 0,4
        self.assertEqual((D(self.orden("a")["filled"]), D(self.orden("b")["filled"])), (D("0.3"), D("0.1")))

    def test_la_hora_en_que_se_coloca_no_cuenta(self):
        self.poner(now=T0 + 60)
        self.l.procesar(P, [barra(0, low=1)], R, T0 + H)
        self.assertEqual(self.orden()["filled"], "0")

    def test_barra_abierta_no_cuenta(self):
        self.poner()
        self.l.procesar(P, [barra(0, low=1)], R, T0 + H - 1)
        self.assertEqual(self.orden()["filled"], "0")

    def test_reprocesar_y_reiniciar_no_duplica(self):
        self.poner()
        self.l.procesar(P, [barra(0, vol=2)], R, T0 + H)
        self.l.cerrar(); self.l = self.abrir()
        self.l.procesar(P, [barra(0, vol=2)], R, T0 + H)
        self.assertEqual(D(self.orden()["filled"]), D("0.2"))

    def test_si_falta_una_barra_no_cambia_nada(self):
        self.poner()
        with self.assertRaisesRegex(Rejected, "faltan barras"):
            self.l.procesar(P, [barra(1)], R, T0 + 2 * H)
        self.assertEqual(self.orden()["filled"], "0")

    def test_barra_incoherente_se_rechaza(self):
        self.poner()
        with self.assertRaisesRegex(Rejected, "barra inválida"):
            self.l.procesar(P, [barra(0, low=101)], R, T0 + H)

    def test_venta_parcial_reparte_el_coste_y_cuadra(self):
        self.poner()
        self.l.procesar(P, [barra(0)], R, T0 + H)
        self.poner("v", side="SELL", qty="0.5", price="104", now=T0 + H)
        self.l.procesar(P, [barra(1, vol=2)], R, T0 + 2 * H)
        self.assertEqual(self.l.posiciones()[P][0], D("0.3"))
        inf = self.l.informe()
        coste = D(49) * D("1.01")
        self.assertEqual(D(inf["realizado"]), D("0.2") * 104 * D("0.99") - coste * D("0.4"))
        self.l.procesar(P, [barra(1, vol=2), barra(2)], R, T0 + 3 * H)
        self.assertEqual(self.l.posiciones(), {})
        self.assertEqual(self.l.efectivo(), D(100) + D(self.l.informe()["realizado"]))

    def test_venta_tocar_el_precio_no_basta(self):
        self.poner()
        self.l.procesar(P, [barra(0)], R, T0 + H)
        self.poner("v", side="SELL", qty="0.5", price="104", now=T0 + H)
        self.l.procesar(P, [barra(1, high=104)], R, T0 + 2 * H)
        self.assertEqual(self.orden("v")["filled"], "0")

    def test_volumen_ya_usado_no_se_reutiliza_en_otra_llamada(self):
        self.poner("a", qty="0.3")
        self.l.procesar(P, [barra(0, vol=4)], R, T0 + H)
        self.poner("b", qty="0.3", now=T0)
        self.l.procesar(P, [barra(0, vol=4)], R, T0 + H)
        self.assertEqual(D(self.orden("b")["filled"]), D("0.1"))

    def test_una_orden_caducada_no_se_ejecuta_junto_a_otra_mas_larga(self):
        self.poner("corta", qty="0.3", horas=1); self.poner("larga", qty="0.3", horas=3)
        self.l.procesar(P, [barra(0, low=99), barra(1)], R, T0 + 2 * H)
        self.assertEqual((self.orden("corta")["status"], self.orden("corta")["filled"]), ("EXPIRED", "0"))
        self.assertEqual(self.orden("larga")["status"], "FILLED")

    def test_la_parte_ejecutada_respeta_la_precision(self):
        self.poner()
        self.l.procesar(P, [barra(0, vol="1.2345")], R, T0 + H)
        self.assertEqual(D(self.orden()["filled"]), D("0.123"))


class TestFinDeVida(Base):
    def test_caduca_conserva_lo_ejecutado_y_libera_la_reserva(self):
        self.poner(horas=1)
        self.l.procesar(P, [barra(0, vol=2), barra(1, vol=1000)], R, T0 + 2 * H)
        self.assertEqual((self.orden()["status"], D(self.orden()["filled"])), ("EXPIRED", D("0.2")))
        self.assertEqual(self.l.disponible(), self.l.efectivo())

    def test_cancelada_no_se_ejecuta_despues(self):
        self.poner()
        self.l.cancelar("a", "prueba", T0)
        self.l.procesar(P, [barra(0, low=1)], R, T0 + H)
        self.assertEqual((self.orden()["status"], self.orden()["filled"]), ("CANCELLED", "0"))
        self.assertEqual(self.l.disponible(), D(100))

    def test_stop_cancela_todo_y_es_persistente(self):
        self.poner()
        self.l.parar("revisión manual", T0)
        self.l.cerrar(); self.l = self.abrir()
        self.assertEqual(self.orden()["status"], "CANCELLED")
        with self.assertRaisesRegex(Rejected, "revisión manual"):
            self.poner("b")

    def test_configuracion_inmutable(self):
        with self.assertRaises(ValueError):
            self.abrir(fee="0.002")

    def test_avisa_de_una_posicion_parcial_no_vendible(self):
        self.poner()
        self.l.procesar(P, [barra(0, vol="0.4")], R, T0 + H)   # 0,04 × 99 = 3,96 € < 5 €
        self.assertEqual(self.l.no_vendibles({P: R}, {P: cot(T0 + H)}), [P])


class TestAuditoria(Base):
    """Revisión del 1-ene-2027: lo que favorecía a la simulación o no se veía."""

    def test_cancelar_tarde_no_borra_ejecuciones_ya_ocurridas(self):
        self.poner(horas=5)
        self.l.cancelar("a", "me lo pienso", T0 + H + 60)      # la barra 0 ya cerró y no se había procesado
        self.assertEqual(self.l.informe()["sin_conciliar"], ["a"])
        self.assertLess(self.l.disponible(), self.l.efectivo())  # la reserva sigue hasta conciliar
        self.l.procesar(P, [barra(0, vol=2), barra(1)], R, T0 + 2 * H)
        o = self.orden()
        self.assertEqual((o["status"], o["reason"], D(o["filled"])), ("CANCELLED", "me lo pienso", D("0.2")))
        self.assertEqual((self.l.informe()["sin_conciliar"], self.l.disponible()), ([], self.l.efectivo()))

    def test_stop_tardio_concilia_lo_anterior_y_nada_posterior(self):
        self.poner(horas=5)
        self.l.parar("STOP", T0 + H)
        with self.assertRaisesRegex(Rejected, "STOP"):
            self.poner("b", now=T0 + H)
        self.l.cerrar(); self.l = self.abrir()
        self.l.procesar(P, [barra(0, vol=2), barra(1)], R, T0 + 3 * H)
        self.assertEqual((self.orden()["status"], D(self.orden()["filled"])), ("CANCELLED", D("0.2")))

    def test_repetir_la_cancelacion_no_alarga_ni_cambia_el_motivo(self):
        self.poner(horas=5)
        self.l.cancelar("a", "primera", T0 + H)
        self.l.cancelar("a", "segunda", T0 + 3 * H)
        self.l.procesar(P, [barra(0, low=99), barra(1), barra(2)], R, T0 + 3 * H)
        self.assertEqual((self.orden()["reason"], self.orden()["filled"]), ("primera", "0"))

    def test_cancelar_despues_de_caducar_sigue_siendo_caducada(self):
        self.poner(horas=1)
        self.l.cancelar("a", "tarde", T0 + 3 * H)
        self.assertEqual(self.l.informe()["sin_conciliar"], ["a"])   # aún falta procesar su barra
        self.l.procesar(P, [barra(0, low=99)], R, T0 + 3 * H)
        self.assertEqual((self.orden()["status"], self.l.informe()["sin_conciliar"]), ("EXPIRED", []))

    def test_precio_fuera_del_escalon_o_escalon_desconocido_se_rechaza(self):
        with self.assertRaisesRegex(Rejected, "escalón"):
            self.poner(price="98.001")
        with self.assertRaisesRegex(Rejected, "escalón"):
            self.l.poner("z", P, "BUY", D("0.5"), D(98), cot(T0), Rules(D("0.001"), D(5), 3), T0, 3)

    def test_modelo_por_rango_solo_cuenta_el_volumen_mas_alla_del_limite(self):
        self.l.cerrar()
        self.ruta = Path(self.tmp.name) / "rango.sqlite"
        self.l = self.abrir(modelo="rango")
        self.poner(price="95.10")
        self.l.procesar(P, [barra(0, vol=100)], R, T0 + H)     # 95–105: el 1 % del rango; 100 × 0,1 × 0,01
        self.assertEqual(D(self.orden()["filled"]), D("0.1"))

    def test_modelo_por_rango_comparte_el_volumen_entre_ordenes(self):
        self.l.cerrar()
        self.ruta = Path(self.tmp.name) / "rango.sqlite"
        self.l = self.abrir(modelo="rango")
        self.poner("a", qty="0.4", price="96"); self.poner("b", qty="0.4", price="96")
        self.l.procesar(P, [barra(0, vol=50)], R, T0 + H)      # 50 × 0,1 × 0,1 = 0,5 entre las dos
        self.assertEqual((D(self.orden("a")["filled"]), D(self.orden("b")["filled"])), (D("0.4"), D("0.1")))

    def test_los_huecos_imputados_se_ven_en_el_informe(self):
        self.poner(horas=5)
        self.l.procesar(P, completar([barra(0, low=99), barra(2, low=99)]), R, T0 + 3 * H)
        self.assertEqual(self.l.informe()["barras_imputadas"], [{"pair": P, "bar": T0 + H}])

    def test_conciliar_detecta_un_saldo_manipulado(self):
        self.poner()
        self.l.procesar(P, [barra(0)], R, T0 + H)
        self.assertEqual(self.l.conciliar(), [])
        with self.l.db:
            self.l._put("efectivo", "99")
            self.l.db.execute("UPDATE ordenes SET filled='0.1'")
            self.l.db.execute("UPDATE posiciones SET qty='7'")
        self.assertEqual(len(self.l.conciliar()), 3)

    def test_el_informe_declara_los_supuestos(self):
        s = self.l.informe()["supuestos"]
        self.assertEqual((s["comision"], s["comision_verificada"], s["modelo"]), ("0.01", False, "total"))

    def test_una_base_con_el_esquema_anterior_no_se_reutiliza(self):
        import sqlite3
        vieja = Path(self.tmp.name) / "vieja.sqlite"
        db = sqlite3.connect(vieja)
        db.execute("CREATE TABLE estado (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        db.execute("INSERT INTO estado VALUES ('config','100|0.01|0.1|30')")
        db.commit(); db.close()
        with self.assertRaisesRegex(ValueError, "base nueva"):
            LibroLimitadas(vieja, "100", "0.01", "0.1")


class TestEscalonPublico(unittest.TestCase):
    def test_kraken_y_bitvavo_leen_el_escalon_de_precio(self):
        from oficina_v2.bitvavo import BitvavoPublic
        from oficina_v2.market import KrakenPublic
        k = {"ordermin": "0.00005", "costmin": "0.45", "lot_decimals": 8, "tick_size": "0.1"}
        b = {"status": "trading", "minOrderInBaseAsset": "0.0001", "minOrderInQuoteAsset": "5", "quantityDecimals": 8, "tickSize": "1.00"}
        api = KrakenPublic()
        api.get = lambda *a, **kw: {"XXBTZEUR": k}
        self.assertEqual(api.rules(P).tick, D("0.1"))
        del k["tick_size"]
        self.assertIsNone(api.rules(P).tick)
        self.assertEqual(BitvavoPublic(lambda url: b).rules(P).tick, D(1))
        del b["tickSize"]
        self.assertIsNone(BitvavoPublic(lambda url: b).rules(P).tick)


class TestDemo(unittest.TestCase):
    def test_demo_sintetica_cuadra_y_es_reproducible(self):
        from oficina_v2.demo_limitadas import demo
        a, b = demo(), demo()
        self.assertEqual(a, b)
        for m in ("rango", "total"):
            self.assertEqual(a[m]["conciliacion"], [])
            self.assertEqual(a[m]["informe"]["sin_conciliar"], [])
            self.assertTrue(a[m]["informe"]["barras_imputadas"])
            self.assertEqual({o["status"] for o in a[m]["informe"]["ordenes"]}, {"FILLED", "EXPIRED", "CANCELLED"})
        unidades = lambda m: sum(D(e["qty"]) for e in a[m]["informe"]["ejecuciones"])
        self.assertLess(unidades("rango"), unidades("total"))


class TestInvariantes(Base):
    def test_secuencias_aleatorias_cuadran(self):
        for semilla in range(40):
            rng = random.Random(semilla)
            with tempfile.TemporaryDirectory() as td:
                l = LibroLimitadas(Path(td) / "x.sqlite", "100", "0.01", "0.1", modelo=rng.choice(["rango", "total"]))
                barras = []
                for i in range(30):
                    now = T0 + i * H
                    for k in range(2):
                        side = rng.choice(["BUY", "SELL"])
                        px = D(rng.randint(90, 99) if side == "BUY" else rng.randint(101, 110))
                        try:
                            l.poner(f"{i}-{k}", P, side, D(rng.randint(60, 700)) / 1000, px, cot(now, 99, 101), R, now, rng.randint(1, 5))
                        except Rejected:
                            pass
                    barras.append(barra(i, low=rng.randint(88, 100), high=rng.randint(100, 112), vol=rng.randint(0, 8)))
                    l.procesar(P, barras, R, now + H)
                    self.assertGreaterEqual(l.disponible(), 0)
                    self.assertGreaterEqual(l.efectivo(), 0)
                inf = l.informe()
                self.assertEqual(l.conciliar(), [])
                fills = inf["ejecuciones"]
                self.assertTrue(fills)
                flujo = sum((D(f["qty"]) * D(f["price"]) * (1 if f["side"] == "SELL" else -1) - D(f["fee"]) for f in fills), D(0))
                self.assertEqual(D(100) + flujo, l.efectivo())
                unidades = sum((D(f["qty"]) * (1 if f["side"] == "BUY" else -1) for f in fills), D(0))
                qty, coste = l.posiciones().get(P, (D(0), D(0)))
                self.assertEqual(unidades, qty)
                self.assertGreaterEqual(qty, 0)
                self.assertAlmostEqual(l.efectivo() + coste, D(100) + D(inf["realizado"]), places=18)
                for b in barras:
                    usado = sum((D(f["qty"]) for f in fills if f["bar"] == b.opened), D(0))
                    self.assertLessEqual(usado, b.volume * D("0.1"))
                l.cerrar()


class TestLectores(unittest.TestCase):
    def test_completar_rellena_huecos_interiores_sin_volumen_pero_no_el_final(self):
        s = completar([barra(0), barra(2)])
        self.assertEqual([(b.opened - T0) // H for b in s], [0, 1, 2])
        self.assertEqual((s[1].volume, s[1].low), (D(0), D(100)))

    def test_kraken_y_bitvavo_dan_la_misma_barra_y_descartan_la_abierta(self):
        class K:
            def get(self, *a, **k):
                f = lambda t: [t, "100", "105", "95", "101", "99", "7", 12]
                return {"XXBTZEUR": [f(T0), f(T0 + H)], "last": T0}

        class B:
            def mercado(self, p):
                return "BTC-EUR"

            def get(self, *a, **k):
                f = lambda t: [t * 1000, "100", "105", "95", "101", "7"]
                return [f(T0 + H), f(T0)]
        esperado = [Barra(T0, D(100), D(105), D(95), D(101), D(7))]
        self.assertEqual(barras_kraken(K(), P, T0 + H + 5), esperado)
        self.assertEqual(barras_bitvavo(B(), P, T0 + H + 5), esperado)


if __name__ == "__main__":
    unittest.main()
