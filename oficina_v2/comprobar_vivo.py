"""Comprobación en vivo, SOLO LECTURA, de las fuentes públicas (Kraken y Bitvavo).

python -m oficina_v2.comprobar_vivo [--salida resultado.json]

Para cada exchange mide: desfase del reloj del servidor, frescura de la última vela cerrada, edad y spread de la
cotización, mínimos por orden, y hace UNA ronda shadow en una base temporal (no compra ni vende).
Sale con código 0 si las dos fuentes son válidas.
"""
import argparse
import json
import tempfile
import time
from pathlib import Path

from .bitvavo import BitvavoPublic
from .engine import Config, Engine
from .limitadas import barras_bitvavo, barras_kraken
from .market import PAIRS, KrakenPublic


def api_get_time_kraken():
    from urllib.request import urlopen
    with urlopen("https://api.kraken.com/0/public/Time", timeout=12) as r:
        return json.load(r)["result"]["unixtime"]


def comprobar(nombre, api, hora_servidor, leer_barras):
    res = {"exchange": nombre, "ok": False}
    try:
        t_local = time.time()
        res["desfase_reloj_s"] = round(hora_servidor() - t_local, 2)
        candles = {p: api.candles(p, time.time()) for p in PAIRS}
        rules = {p: api.rules(p) for p in PAIRS}
        quotes = {p: api.quote(p) for p in PAIRS}
        ahora = time.time()
        res["pares"] = {}
        for p in PAIRS:
            q = quotes[p]
            res["pares"][p] = {
                "ultima_vela_cerrada_hace_min": round((ahora - (candles[p][-1].opened + 3600)) / 60, 1),
                "velas": len(candles[p]),
                "cotizacion_edad_s": round(ahora - q.observed, 2),
                "mejor_bid": str(q.bids[0][0]), "mejor_ask": str(q.asks[0][0]),
                "spread_pct": round(float((q.asks[0][0] / q.bids[0][0] - 1) * 100), 4),
                "min_cantidad": str(rules[p].min_qty), "min_importe_eur": str(rules[p].min_cost),
                "decimales": rules[p].decimals, "escalon_precio": str(rules[p].tick) if rules[p].tick else None,
            }
        for p in PAIRS:                                       # máximo, mínimo y volumen: base de las órdenes limitadas
            bs = leer_barras(api, p, ahora)
            res["pares"][p]["barras"] = len(bs)
            res["pares"][p]["barras_imputadas"] = sum(b.imputada for b in bs)
            res["pares"][p]["barras_sin_volumen"] = sum(b.volume == 0 for b in bs)
            res["pares"][p]["barras_validas"] = bool(bs) and all(b.valida() for b in bs) and ahora - bs[-1].opened < 7200
        db = Path(tempfile.mkdtemp()) / f"vivo-{nombre}.sqlite"
        eng = Engine(db, Config(), "shadow")
        res["ronda_shadow_valida"] = eng.step(candles, quotes, rules, ahora)
        res["decisiones"] = [{k: d[k] for k in ("pair", "side", "status", "reason")} for d in eng.report()["decisions"]]
        res["ok"] = bool(res["ronda_shadow_valida"]) and abs(res["desfase_reloj_s"]) < 30 and all(x["barras_validas"] for x in res["pares"].values())
    except Exception as e:
        res["error"] = f"{type(e).__name__}: {e}"
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--salida", type=Path)
    args = ap.parse_args()
    b = BitvavoPublic()
    out = [comprobar("kraken", KrakenPublic(), api_get_time_kraken, barras_kraken),
           comprobar("bitvavo", b, b.server_time, barras_bitvavo)]
    texto = json.dumps(out, indent=2, ensure_ascii=False)
    print(texto)
    if args.salida:
        args.salida.write_text(texto, encoding="utf-8")
    raise SystemExit(0 if all(r["ok"] for r in out) else 1)


if __name__ == "__main__":
    main()
