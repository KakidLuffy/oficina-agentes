#!/usr/bin/env python3
"""
LABORATORIO H2: tendencia semanal de baja rotación (CRITERIOS.md, sección 10). Dinero ficticio. No opera.

Dos variantes con parámetros fijos, sobre velas diarias de Coinbase en EUR de BTC y ETH desde su inicio:
  H2a «Tendencia semanal 28 d»                 dentro al 100 % si el precio > el de hace 28 días; si no, fuera.
  H2b «Tendencia semanal 28 d + volatilidad»   misma señal × min(1; 40 % / volatilidad anualizada de 30 días);
                                               solo se reajusta si el peso cambia 10 puntos o más.
Decide cada 7 días. Se ejecuta UNA vez (a mano). Escribe datos/laboratorio_h2.json y .md.
Uso:  python laboratorio_h2.py [--out datos] [--demo]
"""
import json
import math
import os
import random
import sys
from datetime import datetime, timezone

import laboratorio as lab

FEE, SLIP = 0.004, 0.0005
CAPITAL = 10.0
WARM = 30
PASO = 7
LOOKBACK = 28
VOL_OBJ, VOL_N, UMBRAL_PESO = 0.40, 30, 0.10
FRACCION_ANIOS = 0.6
N_AZAR, SEMILLA, UMBRAL_AZAR = 2000, 20261130, 0.975
MONEDAS = [("BTC", "BTC-EUR"), ("ETH", "ETH-EUR")]
VARIANTES = ["H2a Tendencia semanal 28 d", "H2b Tendencia semanal 28 d + volatilidad"]


# ---------------- señal ----------------
def volatilidad(c, i, n=VOL_N):
    r = [math.log(c[k] / c[k - 1]) for k in range(i - n + 1, i + 1)]
    m = sum(r) / len(r)
    return math.sqrt(sum((x - m) ** 2 for x in r) / (len(r) - 1)) * math.sqrt(365)


def decisiones(c, variante):
    """[(índice, peso)] cada 7 velas desde el calentamiento. Solo usa precios hasta la vela i (sin mirar el futuro)."""
    out, w_prev = [], 0.0
    for i in range(WARM, len(c), PASO):
        senal = c[i] > c[i - LOOKBACK]
        if variante == VARIANTES[0]:
            w = 1.0 if senal else 0.0
        else:
            v = volatilidad(c, i)
            w = (min(1.0, VOL_OBJ / v) if v > 0 else 1.0) if senal else 0.0
            if abs(w - w_prev) < UMBRAL_PESO:
                w = w_prev                    # cambio pequeño: no se reajusta (§10)
        out.append((i, w))
        w_prev = w
    return out


# ---------------- simulación ----------------
def simular(c, decs, ini, fin, curva=False):
    """Empieza en la vela ini con 10 € y el peso vigente (última decisión ≤ ini), reajusta en cada decisión hasta fin
    (excluida). Devuelve (capital final, exposición media, operaciones, curva diaria). Sin curva (para el azar)
    solo calcula el final, y la exposición sale 0."""
    efectivo, unidades, ops = CAPITAL, 0.0, 0
    previas = [w for i, w in decs if i <= ini]
    pendientes = {i: w for i, w in decs if ini < i < fin}
    expo, n, cur = 0.0, 0, ([] if curva else None)

    def ajustar(p, w):
        nonlocal efectivo, unidades, ops
        valor = efectivo + unidades * p
        dif = w * valor - unidades * p
        if abs(dif) < 1e-9:
            return
        if dif > 0:
            q = min(dif, efectivo)
            unidades += q * (1 - FEE) / (p * (1 + SLIP))
            efectivo -= q
        else:
            u = min(-dif / p, unidades)
            efectivo += u * p * (1 - SLIP) * (1 - FEE)
            unidades -= u
        ops += 1

    if previas:
        ajustar(c[ini], previas[-1])
    pasos = range(ini, fin) if curva else sorted([ini] + list(pendientes) + [fin - 1])
    for i in pasos:
        if i in pendientes:
            ajustar(c[i], pendientes[i])
        if curva:
            v = efectivo + unidades * c[i]
            cur.append(v)
            expo += unidades * c[i] / v if v > 0 else 0
            n += 1
    final = efectivo + unidades * c[fin - 1]
    return final, (expo / n if n else 0.0), ops, cur


def mantener(c, ini, fin):
    u = CAPITAL * (1 - FEE) / (c[ini] * (1 + SLIP))
    cur = [u * c[i] for i in range(ini, fin)]
    return cur[-1], cur


def caida_maxima(cur):
    pico, peor = cur[0], 0.0
    for v in cur:
        pico = max(pico, v)
        peor = max(peor, (pico - v) / pico if pico > 0 else 0)
    return peor


def anios(t, desde):
    """{año: (ini, fin)} con al menos la mitad de los días del año, a partir del calentamiento."""
    por = {}
    for i in range(desde, len(t)):
        y = datetime.fromtimestamp(t[i], timezone.utc).year
        a = por.setdefault(y, [i, i + 1])
        a[1] = i + 1
    return {y: (a, b) for y, (a, b) in por.items() if b - a >= 365 / 2}


# ---------------- examen ----------------
def examinar(series, variante, n_azar=N_AZAR):
    por_moneda, años = {}, {}
    total_real = 0.0
    for sym, (t, c) in series.items():
        decs = decisiones(c, variante)
        fin_res, expo, ops, _ = simular(c, decs, WARM, len(c), curva=True)
        total_real += fin_res - CAPITAL
        hold, _ = mantener(c, WARM, len(c))
        por_moneda[sym] = {"desde": datetime.fromtimestamp(t[WARM], timezone.utc).strftime("%Y-%m-%d"),
                           "resultado": round(fin_res - CAPITAL, 4), "exposicion": round(expo, 4), "operaciones": ops,
                           "mantener": round(hold - CAPITAL, 4)}
        for y, (a, b) in anios(t, WARM).items():
            f, e, o, cur = simular(c, decs, a, b, curva=True)
            h, hcur = mantener(c, a, b)
            res, res_h = f - CAPITAL, h - CAPITAL
            ok = res > e * res_h and caida_maxima(cur) <= caida_maxima(hcur)
            años.setdefault(y, {})[sym] = {"resultado": round(res, 4), "mantener_misma_exposicion": round(e * res_h, 4),
                                          "caida": round(caida_maxima(cur), 4), "caida_mantener": round(caida_maxima(hcur), 4),
                                          "operaciones": o, "aprueba": ok}
    aprobados = {y: all(v["aprueba"] for v in m.values()) for y, m in años.items()}
    # control del azar: mismos pesos semanales en orden barajado
    rng = random.Random(SEMILLA + VARIANTES.index(variante))
    base = {sym: decisiones(c, variante) for sym, (t, c) in series.items()}
    azar = []
    for _ in range(n_azar):
        tot = 0.0
        for sym, (t, c) in series.items():
            idx = [i for i, _ in base[sym]]
            pesos = [w for _, w in base[sym]]
            rng.shuffle(pesos)
            f, _, _, _ = simular(c, list(zip(idx, pesos)), WARM, len(c))
            tot += f - CAPITAL
        azar.append(tot)
    pct = (sum(1 for x in azar if x < total_real) + 0.5 * sum(1 for x in azar if x == total_real)) / len(azar)
    frac = sum(aprobados.values()) / len(aprobados) if aprobados else 0.0
    prometedora = frac >= FRACCION_ANIOS and total_real > 0 and pct >= UMBRAL_AZAR
    motivos = []
    if frac < FRACCION_ANIOS:
        motivos.append(f"aprueba {sum(aprobados.values())} de {len(aprobados)} años (< 60 %)")
    if total_real <= 0:
        motivos.append(f"resultado total {total_real:+.2f} €")
    if pct < UMBRAL_AZAR:
        motivos.append(f"azar {pct * 100:.1f} % < 97,5 %")
    return {"variante": variante, "veredicto": "PROMETEDORA" if prometedora else "DESCARTADA", "motivos": motivos,
            "resultado_total": round(total_real, 4), "percentil_azar": round(pct, 4),
            "azar_mediana": round(sorted(azar)[len(azar) // 2], 4), "anios_aprobados": sum(aprobados.values()),
            "anios": len(aprobados), "por_moneda": por_moneda,
            "por_anio": {str(y): {"aprueba": aprobados[y], **años[y]} for y in sorted(años)}}


def informe(r):
    md = ["# Laboratorio H2: tendencia semanal (dinero ficticio)", "",
          f"Ejecutado: {r['generado']} · datos: {r['datos']} · reglas: CRITERIOS.md §10 · se ejecuta una sola vez", ""]
    for v in r["variantes"]:
        md += [f"## {v['variante']}: **{v['veredicto']}**", ""]
        if v["motivos"]:
            md += ["No cumple: " + "; ".join(v["motivos"]) + ".", ""]
        md += [f"- Resultado total (BTC + ETH, 10 € cada una, con costes): {v['resultado_total']:+.2f} €",
               f"- Frente a {N_AZAR} versiones con los mismos pesos en orden al azar: supera al {v['percentil_azar'] * 100:.1f} % "
               f"(típico del azar {v['azar_mediana']:+.2f} €)",
               f"- Años aprobados: {v['anios_aprobados']} de {v['anios']}", "",
               "| Moneda | Desde | Resultado | Mantener | Tiempo invertido | Operaciones |", "|---|---|---:|---:|---:|---:|"]
        for sym, m in v["por_moneda"].items():
            md.append(f"| {sym} | {m['desde']} | {m['resultado']:+.2f} € | {m['mantener']:+.2f} € | {m['exposicion'] * 100:.0f} % | {m['operaciones']} |")
        md += ["", "| Año | Aprueba | " + " | ".join(f"{s}: resultado / mantener igual exp. / caída vs mantener" for s in v["por_moneda"]) + " |",
               "|---|---|" + "---|" * len(v["por_moneda"])]
        for y, a in v["por_anio"].items():
            celdas = []
            for s in v["por_moneda"]:
                x = a.get(s)
                celdas.append("—" if not x else f"{x['resultado']:+.2f} / {x['mantener_misma_exposicion']:+.2f} / "
                              f"{x['caida'] * 100:.0f} % vs {x['caida_mantener'] * 100:.0f} %{' ✔' if x['aprueba'] else ''}")
            md.append(f"| {y} | {'sí' if a['aprueba'] else 'no'} | " + " | ".join(celdas) + " |")
        md.append("")
    md += ["Que una variante sea PROMETEDORA no la pone a operar: el usuario tendría que aprobarla, registrarla como agente "
           "nuevo (§10) y después pasar §8.3 en vivo y la confirmación de 90 días."]
    return "\n".join(md) + "\n"


def main():
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "datos"
    es_demo = "--demo" in sys.argv
    series = {}
    for sym, prod in MONEDAS:
        t, c = lab.demo(sym, 1440) if es_demo else lab.descargar(prod, 1440)
        series[sym] = (t, c)
        print(f"{sym}: {len(c)} velas diarias desde {datetime.fromtimestamp(t[0], timezone.utc):%Y-%m-%d}")
    r = {"generado": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
         "datos": "DEMO (precios inventados)" if es_demo else "Coinbase, velas diarias en EUR",
         "criterios": "CRITERIOS.md §10", "variantes": [examinar(series, v) for v in VARIANTES]}
    sufijo = "_demo" if es_demo else ""
    with open(os.path.join(out, f"laboratorio_h2{sufijo}.json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out, f"laboratorio_h2{sufijo}.md"), "w", encoding="utf-8") as f:
        f.write(informe(r))
    print(informe(r))


if __name__ == "__main__":
    main()
