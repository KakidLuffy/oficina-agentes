"""Pruebas de comprobar_minimos.py. Sin internet:  python -m unittest test_comprobar_minimos"""
import unittest

import comprobar_minimos as cm


def op(tipo, importe, precio, par="XBTEUR"):
    return {"agente": "A", "moneda": par, "tipo": tipo, "importe_eur": str(importe), "precio_eur": str(precio)}


class Minimos(unittest.TestCase):
    MIN = {"XBTEUR": {"ordermin": 0.0001, "costmin": 0.5}}

    def test_volumen_como_la_simulacion(self):
        self.assertAlmostEqual(cm.volumen(op("COMPRA", 5, 50000)), 0.0000996)
        self.assertAlmostEqual(cm.volumen(op("VENTA", 4.98, 50000)), 0.0001)
        self.assertIsNone(cm.volumen(op("COMPRA", 5, 0)))

    def test_cuenta_las_que_no_llegan(self):
        r = cm.revisar([op("COMPRA", 5, 60000), op("COMPRA", 5, 40000), op("COMPRA", 5, 1, "RAROEUR")], self.MIN)
        self.assertEqual((r["total"], r["no_llegan"], r["sin_dato"]), (2, 1, 1))

    def test_importe_minimo_en_euros(self):
        self.assertFalse(cm.cumple(1, 0.4, {"ordermin": 0.5, "costmin": 0.5}))

    def test_lee_solo_pares_en_euros(self):
        res = {"XXBTZEUR": {"altname": "XBTEUR", "ordermin": "0.0001", "costmin": "0.5"},
               "XXBTZUSD": {"altname": "XBTUSD", "ordermin": "0.0001"}}
        self.assertEqual(cm.leer_minimos(res), self.MIN)

    def test_informe(self):
        r = cm.revisar([op("COMPRA", 5, 60000)], self.MIN)
        t = cm.informe(self.MIN, {"XBTEUR": 60000.0}, [{"nombre": "Oficina", "compra": 5.0, "revision": r}],
                       cm.datetime(2026, 12, 25, tzinfo=cm.timezone.utc))
        self.assertIn("1 de 1 operaciones no llegarían", t)
        self.assertIn("| XBT | 0.0001 | 6,00 € | **no** | 1 de 1 |", t)


if __name__ == "__main__":
    unittest.main()
