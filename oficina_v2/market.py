"""Datos públicos; no existe cliente privado ni método para enviar órdenes."""
from dataclasses import dataclass
from decimal import Decimal, ROUND_DOWN
import json
import time
from urllib.request import urlopen
from urllib.parse import urlencode

D = Decimal
PAIRS = ("XBTEUR", "ETHEUR")
BASE = "https://api.kraken.com/0/public/"


def dec(value):
    v = D(str(value))
    if not v.is_finite():
        raise ValueError("Número no finito")
    return v


@dataclass(frozen=True)
class Rules:
    min_qty: D
    min_cost: D
    decimals: int
    tick: D | None = None  # escalón mínimo de precio; None = desconocido (las limitadas lo exigen)

    def floor(self, quantity):
        if not 0 <= self.decimals <= 12:
            raise ValueError("Precisión inválida")
        return quantity.quantize(D(1).scaleb(-self.decimals), rounding=ROUND_DOWN)


@dataclass(frozen=True)
class Quote:
    pair: str
    observed: float
    bids: tuple
    asks: tuple

    def valid(self, now, max_age):
        if not (0 <= now - self.observed <= max_age and self.bids and self.asks):
            return False
        return (all(p > 0 and q > 0 for p, q in self.bids + self.asks)
                and self.bids == tuple(sorted(self.bids, reverse=True))
                and self.asks == tuple(sorted(self.asks))
                and self.bids[0][0] <= self.asks[0][0])

    @property
    def mark(self):
        return (self.bids[0][0] + self.asks[0][0]) / 2


@dataclass(frozen=True)
class Candle:
    opened: int
    open: D
    close: D


class KrakenPublic:
    def get(self, endpoint, **params):
        if endpoint not in {"AssetPairs", "Depth", "OHLC"}:
            raise ValueError("Solo endpoints públicos permitidos")
        url = BASE + endpoint + "?" + urlencode(params)
        with urlopen(url, timeout=12) as response:
            result = json.load(response)
        if result.get("error"):
            raise ValueError(str(result["error"]))
        return result["result"]

    def rules(self, pair):
        p = next(iter(self.get("AssetPairs", pair=pair).values()))
        if p.get("status", "online") != "online":
            raise ValueError("Par no operativo")
        return Rules(dec(p["ordermin"]), dec(p["costmin"]), int(p["lot_decimals"]),
                     dec(p["tick_size"]) if p.get("tick_size") else None)

    def candles(self, pair, now):
        result = self.get("OHLC", pair=pair, interval=60)
        rows = next(v for k, v in result.items() if k != "last")
        candles = [Candle(int(r[0]), dec(r[1]), dec(r[4])) for r in rows if int(r[0]) + 3600 <= now]
        if (len(candles) < 121 or any(c.open <= 0 or c.close <= 0 for c in candles)
                or any(b.opened-a.opened != 3600 for a,b in zip(candles,candles[1:]))
                or not 0 <= now - (candles[-1].opened + 3600) < 3600):
            raise ValueError("Historial incompleto, inválido o desactualizado")
        return candles

    def quote(self, pair):
        start = time.time()  # conservador: incluye la latencia de petición
        result = next(iter(self.get("Depth", pair=pair, count=20).values()))
        levels = lambda side: tuple((dec(r[0]), dec(r[1])) for r in result[side])
        return Quote(pair, start, tuple(sorted(levels("bids"), reverse=True)), tuple(sorted(levels("asks"))))
