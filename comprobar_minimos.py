"""Comprueba si las operaciones simuladas llegan al mínimo real por orden de Kraken. Solo lee: no cambia la simulación.

Lee `ordermin` (cantidad mínima de la moneda) y `costmin` (importe mínimo en EUR) de la API pública AssetPairs y revisa
las operaciones de la oficina y de la sala abierta. Límite: usa los mínimos de HOY para operaciones pasadas (Kraken no
publica el histórico). Guarda datos/minimos_kraken.md y .json. Se lanza a mano: flujo minimos.yml.
"""
import csv
import json
import os
from datetime import datetime, timezone

import agentes_nube as of
import sala_abierta as sala

SALAS = (("Oficina principal", "datos", of.SLOT), ("Sala abierta", "datos_sala", sala.COMPRA))
TOLERANCIA = 0.002      # los importes del archivo están redondeados: un 0,2 % por debajo no cuenta como fallo


def volumen(op):
    """Unidades de la orden, deducidas del archivo (la simulación descuenta la comisión al comprar y al vender)."""
    imp, precio = float(op["importe_eur"]), float(op["precio_eur"])
    if precio <= 0:                      # precio redondeado a cero en monedas minúsculas: no se puede deducir
        return None
    return imp * (1 - of.FEE) / precio if op["tipo"] == "COMPRA" else imp / (1 - of.FEE) / precio


def cumple(vol, precio, minimo):
    return vol >= minimo["ordermin"] * (1 - TOLERANCIA) and vol * precio >= minimo["costmin"] * (1 - TOLERANCIA)


def leer_minimos(res):
    return {v["altname"]: {"ordermin": float(v["ordermin"]), "costmin": float(v.get("costmin") or 0)}
            for v in res.values() if v.get("altname", "").endswith("EUR") and v.get("ordermin")}


def revisar(ops, minimos):
    """Cuenta por agente y por moneda cuántas órdenes no llegarían al mínimo."""
    r = {"total": 0, "no_llegan": 0, "sin_dato": 0, "agentes": {}, "monedas": {}}
    for op in ops:
        m, vol = minimos.get(op["moneda"]), volumen(op)
        if m is None or vol is None:
            r["sin_dato"] += 1
            continue
        mal = not cumple(vol, float(op["precio_eur"]), m)
        r["total"] += 1
        r["no_llegan"] += mal
        for grupo, clave in (("agentes", op["agente"]), ("monedas", op["moneda"])):
            c = r[grupo].setdefault(clave, {"total": 0, "no_llegan": 0})
            c["total"] += 1
            c["no_llegan"] += mal
    return r


def leer_ops(carpeta):
    with open(os.path.join(carpeta, "operaciones.csv"), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v, d=2):
    return f"{v:.{d}f}".replace(".", ",")


def informe(minimos, precios, salas, ahora):
    t = ["# ¿Llegan las órdenes al mínimo de Kraken? (dinero ficticio)", "",
         f"Generado: {ahora:%Y-%m-%d %H:%M} UTC · solo lectura: no cambia ninguna regla ni ningún resultado.", "",
         "Usa los mínimos de hoy (`ordermin` y `costmin`, API pública de Kraken) también para las operaciones pasadas, "
         "porque Kraken no publica el histórico."]
    for s in salas:
        r = s["revision"]
        t += ["", f"## {s['nombre']}: compras de {num(s['compra'])} €", "",
              f"**{r['no_llegan']} de {r['total']} operaciones no llegarían al mínimo.**"
              + (f" Sin dato: {r['sin_dato']}." if r["sin_dato"] else ""), "",
              "| Moneda | Mínimo de Kraken | Mínimo en EUR hoy | ¿Vale hoy una compra? | Operaciones que no llegan |",
              "|---|---:|---:|---|---:|"]
        for par, c in sorted(r["monedas"].items(), key=lambda x: -x[1]["total"]):
            m, p = minimos[par], precios.get(par)
            eur = max(m["ordermin"] * p, m["costmin"]) if p else None
            vale = "sin precio" if not p else ("sí" if cumple(s["compra"] * (1 - of.FEE) / p, p, m) else "**no**")
            t.append(f"| {par[:-3]} | {m['ordermin']:g} | {num(eur) + ' €' if p else '—'} | {vale} | {c['no_llegan']} de {c['total']} |")
        t += ["", "| Agente | Operaciones que no llegan |", "|---|---:|"]
        t += [f"| {a} | {c['no_llegan']} de {c['total']} |" for a, c in r["agentes"].items()]
    return "\n".join(t) + "\n"


def main():
    minimos = leer_minimos(of.kraken("https://api.kraken.com/0/public/AssetPairs"))
    precios, salas = {}, []
    for nombre, carpeta, compra in SALAS:
        with open(os.path.join(carpeta, "estado.json"), encoding="utf-8") as f:
            precios.update({k: float(v) for k, v in json.load(f).get("precios", {}).items() if v})
        salas.append({"nombre": nombre, "compra": compra, "revision": revisar(leer_ops(carpeta), minimos)})
    ahora = datetime.now(timezone.utc)
    texto = informe(minimos, precios, salas, ahora)
    usadas = {p for s in salas for p in s["revision"]["monedas"]}
    with open("datos/minimos_kraken.md", "w", encoding="utf-8") as f:
        f.write(texto)
    with open("datos/minimos_kraken.json", "w", encoding="utf-8") as f:
        json.dump({"generado": ahora.isoformat(timespec="seconds"), "minimos": {p: minimos[p] for p in sorted(usadas)},
                   "salas": salas}, f, ensure_ascii=False, indent=1)
    print(texto)


if __name__ == "__main__":
    main()
