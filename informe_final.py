#!/usr/bin/env python3
"""
INFORME FINAL del 9-feb-2027 (CRITERIOS.md, sección 12). Dinero ficticio. Solo lee datos y escribe el informe.

Uso:
  python informe_final.py              el día de verdad: escribe datos/informe_final.md (una sola vez, desde el 9-feb-2027)
  python informe_final.py --borrador   vista previa con los datos de hoy: solo la imprime, no guarda nada
"""
import csv
import json
import os
import sys
from datetime import datetime, timezone

FECHA_FINAL = datetime(2027, 2, 9, tzinfo=timezone.utc)
INICIO_BITVAVO = "2026-12-14T12:55:54+00:00"
MIN_DIAS, MIN_CIERRES = 21, 30
REFS = ("Comprar y mantener", "Comprar y mantener (cesta)")
FLUJOS_APAGAR = ["relojero", "agentes", "director", "sala", "bitvavo", "vigilante"]


def leer_json(ruta, defecto=None):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return defecto


def leer_csv(ruta):
    try:
        with open(ruta, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    except OSError:
        return []


def fecha(t):
    d = datetime.fromisoformat(t.strip().replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def eur(v, signo=True):
    return (f"{v:+.2f}" if signo else f"{v:.2f}").replace(".", ",") + " €"


def pct(v):
    return f"{v * 100:+.1f} %".replace(".", ",")


def fila_en(hist, cuando):
    """Primer registro a partir de 'cuando' (o el último si no hay ninguno después)."""
    for r in hist:
        if fecha(r["fecha_utc"]) >= cuando:
            return r
    return hist[-1] if hist else None


def generar(raiz=".", ahora=None):
    ahora = ahora or datetime.now(timezone.utc)
    d = os.path.join(raiz, "datos")
    estado = leer_json(os.path.join(d, "estado.json"), {})
    hist = leer_csv(os.path.join(d, "historial_v2.csv"))
    ops = leer_csv(os.path.join(d, "operaciones.csv"))
    veredictos = (leer_json(os.path.join(d, "director_estado.json"), {}) or {}).get("veredictos", {})
    diag = {f["nombre"]: f for f in (leer_json(os.path.join(d, "diagnostico.json"), {}) or {}).get("agentes", [])}
    agentes = estado.get("agentes", [])
    nombres = [a["nombre"] for a in agentes]
    capital = float(estado.get("capital_inicial", 10.0))
    base = capital * len(agentes)
    ult = hist[-1] if hist else {}

    md = ["# Informe final de la oficina (dinero ficticio)", "",
          f"Generado: {ahora:%Y-%m-%d %H:%M} UTC · reglas: CRITERIOS.md §12 · datos hasta {ult.get('fecha_utc', '—')}", ""]

    # 1. Regla de parada
    pasan = [n for n, v in veredictos.items() if v.get("veredicto") == "PASA"]
    md += ["## 1. Regla de parada (§9)", ""]
    if pasan:
        md += [f"**Hay {len(pasan)} agente(s) con PASA: {', '.join(pasan)}.** No se aplica la parada para ellos. Recuerda que "
               "un PASA no basta para dinero real: antes hace falta una confirmación de 90 días registrada en CRITERIOS.md.", ""]
    else:
        md += ["**SE APLICA LA PARADA.** Ningún agente de la v5 tiene veredicto PASA (§8.3). Se cierra la compraventa a corto plazo "
               "con señales técnicas: no se añaden agentes ni variantes de ese tipo.", ""]

    # 2. Veredictos
    md += ["## 2. Veredictos", "",
           "| Agente | Veredicto | Cierres (hoy) | Resultado (hoy) | Efecto de la señal* | Frente al azar* |", "|---|---|---:|---:|---:|---:|"]
    for a in agentes:
        n = a["nombre"]
        cierres = sum(1 for o in ops if o.get("agente") == n and o.get("tipo", "").upper().startswith("VENTA"))
        res = float(ult.get(n, capital)) - capital if ult.get(n) not in (None, "") else 0.0
        v = veredictos.get(n)
        f = diag.get(n, {})
        if v:
            txt = f"**{v['veredicto']}** ({v['fecha'][:10]})"
            senal, azar = eur(v["efecto_senal"]), f"{v['percentil'] * 100:.1f} %".replace(".", ",")
        else:
            motivo = "apagado por riesgo" if a.get("apagado") else f"no llegó a {MIN_CIERRES} cierres"
            txt = f"sin veredicto ({motivo}): no aprobado"
            senal = eur(f["efecto_senal"]) if "efecto_senal" in f else "—"
            p = (f.get("azar") or {}).get("percentil")
            azar = f"{p * 100:.1f} %".replace(".", ",") if p is not None else "—"
        md.append(f"| {n} | {txt} | {cierres} | {eur(res)} | {senal} | {azar} |")
    md += ["", "\\* Con veredicto: los valores del día del veredicto, que no se recalcula. Sin veredicto: los del último diagnóstico.", ""]

    # 3. Fondo de la oficina
    fondo = sum(float(ult[n]) for n in nombres if ult.get(n) not in (None, "")) if ult else base
    costes = sum(float(a.get("costes", 0.0)) for a in agentes)
    md += ["## 3. Fondo de la oficina desde su inicio", "",
           f"- Empezó el {estado.get('inicio', '—')[:10]} con {eur(base, False)}. Ahora vale **{eur(fondo, False)}** "
           f"({eur(fondo - base)}, {pct(fondo / base - 1)}). Costes pagados: {eur(costes, False)}."]
    for r in REFS:
        if ult.get(r) not in (None, ""):
            md.append(f"- «{r}» con el mismo dinero: {eur(float(ult[r]) / capital * base, False)} ({pct(float(ult[r]) / capital - 1)}).")
    md.append("")

    # 4. Comparación con la Sala Bitvavo en el mismo periodo
    hb = leer_csv(os.path.join(raiz, "datos_bitvavo", "historial_v2.csv"))
    md += ["## 4. Oficina frente a la Sala Bitvavo, en el mismo periodo", ""]
    r0 = fila_en(hist, fecha(INICIO_BITVAVO))
    if hb and r0 and ult:
        f0 = sum(float(r0[n]) for n in nombres if r0.get(n) not in (None, ""))
        oficina = 90.0 * fondo / f0 if f0 else 90.0
        ub = hb[-1]
        md += [f"Desde el {INICIO_BITVAVO[:16].replace('T', ' ')} UTC hasta {ub['fecha_utc'][:16].replace('T', ' ')} UTC, con 90 € al empezar:", "",
               "| Opción | Valor | Resultado |", "|---|---:|---:|",
               f"| Oficina (fondo llevado a 90 €; registro de {r0['fecha_utc'][:16].replace('T', ' ')}) | {eur(oficina, False)} | {pct(oficina / 90 - 1)} |"]
        for k in ub:
            if k not in ("fecha_utc", "precio_eur"):
                md.append(f"| {k} (Bitvavo) | {eur(float(ub[k]), False)} | {pct(float(ub[k]) / 90 - 1)} |")
        md += ["", "Es una comparación descriptiva: no da veredicto. La compra semanal tiene parte del dinero en efectivo hasta su "
               "última compra, así que en un mercado que cae pierde menos por eso, y en uno que sube gana menos.", ""]
    else:
        md += ["No hay datos suficientes de la Sala Bitvavo.", ""]

    # 5. Sala abierta
    try:
        with open(os.path.join(raiz, "datos_sala", "resumen.md"), encoding="utf-8") as f:
            sala = f.read().strip().splitlines()
    except OSError:
        sala = ["(sin datos)"]
    md += ["## 5. Sala abierta", "",
           "Su juicio de 90 días llega el 11-feb-2027 (§7) y no evita la parada. Resumen tal cual:", ""]
    md += ["> " + l if l else ">" for l in sala[2:]] + [""]

    # 6. Qué se apaga
    md += ["## 6. Qué hacer ahora (decide el usuario, §9)", "",
           "- **Apagar la oficina**: en GitHub, Actions → cada flujo → «Disable workflow»: "
           + ", ".join(f"`{x}`" for x in FLUJOS_APAGAR) + ". Los datos y el panel se quedan como registro.",
           "- **Dejarla como registro**: no se añaden agentes; los flujos siguen como están.", "",
           "**Sin un PASA, nada de esto justifica usar dinero real.**" if not pasan else
           "**Un PASA no basta para dinero real**: falta la confirmación de 90 días (§8.3)."]
    return "\n".join(md) + "\n"


def main():
    borrador = "--borrador" in sys.argv
    texto = generar()
    if borrador:
        print("BORRADOR (no se guarda nada; el de verdad se genera el 9-feb-2027)\n")
        print(texto)
        return
    ruta = os.path.join("datos", "informe_final.md")
    if datetime.now(timezone.utc) < FECHA_FINAL:
        raise SystemExit("Todavía no es 9-feb-2027: usa --borrador para verlo.")
    if os.path.exists(ruta):
        raise SystemExit("El informe final ya existe y no se rehace (CRITERIOS §12).")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(texto)
    print(texto)


if __name__ == "__main__":
    main()
