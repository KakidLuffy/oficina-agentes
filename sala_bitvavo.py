#!/usr/bin/env python3
"""
SALA BITVAVO: compra periódica (CRITERIOS.md, sección 11). Dinero ficticio. No opera en ningún exchange.

Dos carteras de 90 € con precios y mínimos reales de Bitvavo:
  «Compra semanal»            10 € cada 7 días (5 € BTC + 5 € ETH) durante 9 semanas; después solo mantiene.
  «Todo de golpe al inicio»   45 € BTC + 45 € ETH en la primera ejecución.
Si una compra no llega al mínimo de Bitvavo (minOrderInQuoteAsset), ese dinero se acumula para la semana siguiente.
No vende nunca. Escribe datos_bitvavo/ con el mismo formato que las otras salas para que el panel lo muestre.
Uso:  python sala_bitvavo.py [--datos datos_bitvavo] [--demo SEMILLA]
"""
import csv
import json
import os
import random
import sys
import time
import urllib.request
from datetime import datetime, timezone

VERSION = 1
API = "https://api.bitvavo.com/v2"
MERCADOS = {"XBTEUR": "BTC-EUR", "ETHEUR": "ETH-EUR"}      # nombre interno (como en la oficina) → mercado de Bitvavo
FEE, SLIP = 0.0025, 0.0005
CAPITAL = 90.0
SEMANAL = {"XBTEUR": 5.0, "ETHEUR": 5.0}
SEMANAS = 9
DIA = 86400
SEMANA_SEG = 7 * DIA
DCA = "Compra semanal"
GOLPE = "Todo de golpe al inicio"
CAB_OPS = ["fecha_utc", "agente", "moneda", "tipo", "precio_eur", "importe_eur", "motivo", "coste_eur"]


# ---------------- datos de Bitvavo ----------------
def get_json(url):
    for intento in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "oficina-agentes/1.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode())
        except Exception:
            if intento == 3:
                raise
            time.sleep(3 * (intento + 1))


def datos_bitvavo():
    """(precios {par: €}, mínimos {par: € por orden}) de la API pública de Bitvavo."""
    precios, minimos = {}, {}
    for par, mercado in MERCADOS.items():
        t = get_json(f"{API}/ticker/price?market={mercado}")
        if not t.get("price"):
            raise RuntimeError(f"Bitvavo no dio precio de {mercado}")
        precios[par] = float(t["price"])
        m = get_json(f"{API}/markets?market={mercado}")
        if m.get("status") not in (None, "trading"):
            raise RuntimeError(f"{mercado} no está en estado 'trading' ({m.get('status')})")
        minimos[par] = float(m.get("minOrderInQuoteAsset") or 5.0)
    return precios, minimos


def datos_demo(semilla, ahora):
    random.seed(semilla + int(ahora // DIA))
    return ({"XBTEUR": 60000 * random.uniform(0.9, 1.1), "ETHEUR": 2000 * random.uniform(0.9, 1.1)},
            {"XBTEUR": 5.0, "ETHEUR": 5.0})


# ---------------- simulación ----------------
def anotar(ruta, cab, fila):
    nuevo = not os.path.exists(ruta)
    with open(ruta, "a", newline="") as f:
        w = csv.writer(f)
        if nuevo:
            w.writerow(cab)
        if fila is not None:
            w.writerow(fila)


def comprar(a, par, importe, precio, fecha, motivo, ops_csv):
    """Compra a precio × (1 + deslizamiento) pagando la comisión de taker. Devuelve el coste en euros."""
    importe = min(importe, a["efectivo"])
    unidades = importe * (1 - FEE) / (precio * (1 + SLIP))
    a["posiciones"][par] = a["posiciones"].get(par, 0.0) + unidades
    a["efectivo"] -= importe
    coste = importe - unidades * precio
    a["costes"] = a.get("costes", 0.0) + coste
    a["operaciones"] = a.get("operaciones", 0) + 1
    anotar(ops_csv, CAB_OPS, [fecha, a["nombre"], par, "COMPRA", round(precio * (1 + SLIP), 2), round(importe, 4), motivo, round(coste, 4)])
    return coste


def agente(nombre, ahora_iso, btc):
    return {"nombre": nombre, "efectivo": CAPITAL, "posiciones": {}, "apagado": False, "operaciones": 0, "costes": 0.0,
            "inicio": ahora_iso, "precio_inicio": btc, "pendiente": {p: 0.0 for p in MERCADOS}, "semanas_hechas": 0}


def estado_nuevo(precios, ahora_iso):
    return {"version": VERSION, "exchange": "Bitvavo", "capital_inicial": CAPITAL, "fee": FEE, "slip": SLIP,
            "min_dias": 57, "min_cerradas": 0, "inicio": ahora_iso, "precios": dict(precios), "minimos": {},
            "agentes": [agente(DCA, ahora_iso, precios["XBTEUR"]), agente(GOLPE, ahora_iso, precios["XBTEUR"])]}


def paso(estado, precios, minimos, ahora, ops_csv):
    """Una ejecución: compras de las semanas que tocan y del «todo de golpe» si aún no se hizo."""
    fecha = datetime.fromtimestamp(ahora, timezone.utc).isoformat(timespec="minutes")
    estado["precios"], estado["minimos"] = dict(precios), dict(minimos)
    inicio = datetime.fromisoformat(estado["inicio"]).timestamp()
    for a in estado["agentes"]:
        if a["nombre"] == GOLPE:
            if not a["operaciones"]:
                for par in MERCADOS:
                    comprar(a, par, CAPITAL / len(MERCADOS), precios[par], fecha, "todo de golpe al inicio", ops_csv)
            continue
        # Compra semanal: semana 0 en la primera ejecución, semana k a partir de inicio + k·7 días
        debidas = min(SEMANAS, int((ahora - inicio) // SEMANA_SEG) + 1)
        while a["semanas_hechas"] < debidas:
            a["semanas_hechas"] += 1
            for par in MERCADOS:
                a["pendiente"][par] += SEMANAL[par]
        for par in MERCADOS:
            imp = a["pendiente"][par]
            if imp <= 1e-9:
                continue
            if imp + 1e-9 >= minimos[par] and a["efectivo"] + 1e-9 >= minimos[par]:
                comprar(a, par, imp, precios[par], fecha, f"compra semanal {a['semanas_hechas']} de {SEMANAS}", ops_csv)
                a["pendiente"][par] = 0.0


def valor(a, precios):
    return a["efectivo"] + sum(u * precios[p] for p, u in a["posiciones"].items())


def guardar(estado, carpeta, ahora):
    precios = estado["precios"]
    ahora_iso = datetime.fromtimestamp(ahora, timezone.utc).isoformat(timespec="seconds")
    vals = [valor(a, precios) for a in estado["agentes"]]
    anotar(os.path.join(carpeta, "historial_v2.csv"), ["fecha_utc", "precio_eur"] + [a["nombre"] for a in estado["agentes"]],
           [ahora_iso, round(precios["XBTEUR"], 2)] + [round(v, 4) for v in vals])
    anotar(os.path.join(carpeta, "operaciones.csv"), CAB_OPS, None)
    with open(os.path.join(carpeta, "estado.json"), "w") as f:
        json.dump(estado, f, indent=2)
    dias = (ahora - datetime.fromisoformat(estado["inicio"]).timestamp()) / DIA
    l = ["# Sala Bitvavo: compra periódica (dinero ficticio)", "",
         f"Actualizado: {ahora_iso} · en marcha desde {estado['inicio']} ({dias:.1f} días) · reglas: CRITERIOS.md §11",
         f"Precios y mínimos reales de Bitvavo (BTC-EUR, ETH-EUR). Costes: comisión {FEE * 100:.2f} % + deslizamiento {SLIP * 100:.2f} %. "
         "Mínimo por orden ahora: " + ", ".join(MERCADOS[p].split("-")[0] + f" {m:.2f} €" for p, m in estado["minimos"].items()) + ". "
         "No es trading activo: es la alternativa sencilla con la que comparar la oficina el 9-feb-2027.", "",
         "| Cartera | Valor | Resultado | Invertido | En efectivo | Compras | Costes |", "|---|---:|---:|---:|---:|---:|---:|"]
    for a, v in zip(estado["agentes"], vals):
        invertido = CAPITAL - a["efectivo"]
        extra = f" (semana {a['semanas_hechas']} de {SEMANAS})" if a["nombre"] == DCA else ""
        l.append(f"| {a['nombre']}{extra} | {v:.2f} € | {v - CAPITAL:+.2f} € ({(v / CAPITAL - 1) * 100:+.2f} %) | "
                 f"{invertido:.2f} € | {a['efectivo']:.2f} € | {a['operaciones']} | {a.get('costes', 0):.2f} € |")
    l += ["", "Las dos carteras empiezan con 90 €, el mismo capital que el fondo de la oficina. La compra semanal guarda en efectivo lo que aún no ha invertido."]
    with open(os.path.join(carpeta, "resumen.md"), "w") as f:
        f.write("\n".join(l) + "\n")
    print("\n".join(l))


def main():
    demo = int(sys.argv[sys.argv.index("--demo") + 1]) if "--demo" in sys.argv else 0
    carpeta = sys.argv[sys.argv.index("--datos") + 1] if "--datos" in sys.argv else "datos_bitvavo"
    ahora = float(sys.argv[sys.argv.index("--ahora") + 1]) if "--ahora" in sys.argv else time.time()
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, "estado.json")
    estado = None
    if os.path.exists(ruta):
        with open(ruta) as f:
            estado = json.load(f)
        if estado.get("version") != VERSION:
            raise SystemExit("datos_bitvavo es de otra versión: bórralo a mano antes de seguir.")
    precios, minimos = datos_demo(demo, ahora) if demo else datos_bitvavo()
    if estado is None:
        estado = estado_nuevo(precios, datetime.fromtimestamp(ahora, timezone.utc).isoformat(timespec="seconds"))
        print("Primera ejecución: dos carteras de 90 € ficticios.")
    paso(estado, precios, minimos, ahora, os.path.join(carpeta, "operaciones.csv"))
    guardar(estado, carpeta, ahora)


if __name__ == "__main__":
    main()
