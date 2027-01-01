"""Datos públicos de Bitvavo (solo GET, sin claves ni órdenes). Misma interfaz que market.KrakenPublic."""
import json
import time
from decimal import Decimal
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .market import Candle, Quote, Rules, dec

BASE = "https://api.bitvavo.com/v2"
MERCADOS = {"XBTEUR": "BTC-EUR", "ETHEUR": "ETH-EUR"}   # nombres internos (como Kraken) → mercados de Bitvavo
PERMITIDOS = {"markets", "book", "candles", "time"}


def decimales(texto):
    """Número de decimales de una cadena como '0.00001' → 5."""
    e = Decimal(str(texto)).normalize().as_tuple().exponent
    return max(0, -e)


class BitvavoPublic:
    def __init__(self, abrir=None):
        self.abrir = abrir or self._abrir

    @staticmethod
    def _abrir(url):
        req = Request(url, headers={"User-Agent": "oficina-agentes-v2/1.0"})
        with urlopen(req, timeout=12) as r:
            return json.load(r)

    def get(self, ruta, **params):
        if ruta.split("/")[-1] not in PERMITIDOS:
            raise ValueError("Solo endpoints públicos permitidos")
        url = f"{BASE}/{ruta}" + ("?" + urlencode(params) if params else "")
        datos = self.abrir(url)
        if isinstance(datos, dict) and datos.get("errorCode"):
            raise ValueError(f"Bitvavo {datos.get('errorCode')}: {datos.get('error')}")
        return datos

    def mercado(self, pair):
        try:
            return MERCADOS[pair]
        except KeyError:
            raise ValueError(f"Par no soportado en Bitvavo: {pair}")

    def rules(self, pair):
        m = self.get("markets", market=self.mercado(pair))
        if m.get("status") != "trading":
            raise ValueError(f"Mercado no operativo: {m.get('status')}")
        min_qty = dec(m["minOrderInBaseAsset"])
        min_cost = dec(m["minOrderInQuoteAsset"])
        # Bitvavo publica la precisión de cantidad de varias formas según la versión de la API.
        if "quantityDecimals" in m:
            lot = int(m["quantityDecimals"])
        elif "amountPrecision" in m:
            lot = int(m["amountPrecision"])
        else:
            lot = min(12, max(decimales(m["minOrderInBaseAsset"]), 8))
        return Rules(min_qty, min_cost, lot, dec(m["tickSize"]) if m.get("tickSize") else None)

    def candles(self, pair, now, n=121):
        filas = self.get(f"{self.mercado(pair)}/candles", interval="1h", limit=n + 3)
        velas = sorted((Candle(int(f[0]) // 1000, dec(f[1]), dec(f[4])) for f in filas), key=lambda c: c.opened)
        velas = [c for c in velas if c.opened + 3600 <= now][-n:]          # solo velas cerradas
        if (len(velas) < n or any(c.open <= 0 or c.close <= 0 for c in velas)
                or any(b.opened - a.opened != 3600 for a, b in zip(velas, velas[1:]))
                or not 0 <= now - (velas[-1].opened + 3600) < 3600):
            raise ValueError("Historial incompleto, con huecos o desactualizado")
        return velas

    def quote(self, pair):
        inicio = time.time()  # conservador: incluye la latencia de la petición
        libro = self.get(f"{self.mercado(pair)}/book", depth=20)
        nivel = lambda lado: tuple((dec(p), dec(q)) for p, q, *_ in libro[lado])
        return Quote(pair, inicio, tuple(sorted(nivel("bids"), reverse=True)), tuple(sorted(nivel("asks"))))

    def server_time(self):
        return self.get("time")["time"] / 1000

    def historico(self, market, desde, hasta, pausa=0.25):
        """Velas de 1 h cerradas entre desde y hasta (segundos), de más antigua a más reciente.
        Bitvavo devuelve como mucho 1440 por llamada y de la más reciente a la más antigua: se pagina hacia atrás."""
        if market not in MERCADOS.values() and not market.endswith("-EUR"):
            raise ValueError("Solo mercados en EUR")
        out, fin = {}, int(hasta) * 1000
        while fin > desde * 1000:
            filas = self.get(f"{market}/candles", interval="1h", limit=1440, start=int(desde) * 1000, end=fin)
            if not filas:
                break
            for f in filas:
                t = int(f[0]) // 1000
                if desde <= t and t + 3600 <= hasta:
                    out[t] = Candle(t, dec(f[1]), dec(f[4]))
            antiguo = min(int(f[0]) for f in filas)
            if antiguo >= fin:
                break
            fin = antiguo - 1
            time.sleep(pausa)
        return [out[t] for t in sorted(out)]
