"""Adaptador público de Bitvavo (sin red: respuestas simuladas)."""
import time
import unittest
from decimal import Decimal as D
from urllib.parse import urlparse, parse_qs

from oficina_v2.bitvavo import BitvavoPublic, decimales


def falso(velas_ms, libro=None, mercado=None):
    llamadas = []

    def abrir(url):
        llamadas.append(url)
        u = urlparse(url)
        if u.path.endswith("/candles"):
            q = parse_qs(u.query)
            fin = int(q.get("end", [10**15])[0]); ini = int(q.get("start", [0])[0]); lim = int(q["limit"][0])
            filas = [f for f in velas_ms if ini <= f[0] <= fin]
            return sorted(filas, key=lambda f: -f[0])[:lim]
        if u.path.endswith("/book"):
            return libro
        if u.path.endswith("/markets"):
            return mercado
        if u.path.endswith("/time"):
            return {"time": int(time.time() * 1000)}
        raise AssertionError(url)
    return abrir, llamadas


def velas(desde, n, precio=100.0):
    return [[(desde + i * 3600) * 1000, str(precio), "0", "0", str(precio + 1), "1"] for i in range(n)]


class TestBitvavo(unittest.TestCase):
    def test_decimales(self):
        self.assertEqual(decimales("0.00001"), 5)
        self.assertEqual(decimales("5"), 0)

    def test_reglas_y_libro(self):
        mercado = {"market": "BTC-EUR", "status": "trading", "minOrderInBaseAsset": "0.00006",
                   "minOrderInQuoteAsset": "5", "quantityDecimals": 8}
        libro = {"bids": [["40000", "0.5"], ["40010", "0.1"]], "asks": [["40030", "0.2"], ["40020", "1"]]}
        api = BitvavoPublic(falso([], libro, mercado)[0])
        r = api.rules("XBTEUR")
        self.assertEqual((r.min_qty, r.min_cost, r.decimals), (D("0.00006"), D(5), 8))
        q = api.quote("XBTEUR")
        self.assertEqual(q.bids[0][0], D("40010"))            # ordena: mejor bid primero
        self.assertEqual(q.asks[0][0], D("40020"))
        self.assertTrue(q.valid(time.time(), 30))

    def test_mercado_no_operativo(self):
        api = BitvavoPublic(falso([], mercado={"status": "halted", "minOrderInBaseAsset": "1", "minOrderInQuoteAsset": "5"})[0])
        with self.assertRaises(ValueError):
            api.rules("XBTEUR")

    def test_velas_cerradas_consecutivas_y_descarta_la_abierta(self):
        ahora = time.time()
        hora = int(ahora) // 3600 * 3600
        filas = velas(hora - 130 * 3600, 131)                    # la última es la vela en curso
        api = BitvavoPublic(falso(filas)[0])
        cs = api.candles("XBTEUR", ahora)
        self.assertEqual(len(cs), 121)
        self.assertEqual(cs[-1].opened, hora - 3600)
        self.assertEqual(cs[-1].close, D("101.0"))

    def test_hueco_en_velas_se_rechaza(self):
        ahora = time.time()
        hora = int(ahora) // 3600 * 3600
        filas = [f for f in velas(hora - 130 * 3600, 130) if f[0] != (hora - 50 * 3600) * 1000]
        with self.assertRaises(ValueError):
            BitvavoPublic(falso(filas)[0]).candles("XBTEUR", ahora)

    def test_historico_pagina_hacia_atras(self):
        desde = 1_700_000_000 // 3600 * 3600
        filas = velas(desde, 3000)
        abrir, llamadas = falso(filas)
        api = BitvavoPublic(abrir)
        h = api.historico("BTC-EUR", desde, desde + 3000 * 3600, pausa=0)
        self.assertEqual(len(h), 3000)
        self.assertTrue(all(b.opened - a.opened == 3600 for a, b in zip(h, h[1:])))
        self.assertGreaterEqual(len(llamadas), 3)               # 1440 por llamada

    def test_solo_endpoints_publicos(self):
        with self.assertRaises(ValueError):
            BitvavoPublic(falso([])[0]).get("order")


if __name__ == "__main__":
    unittest.main()
