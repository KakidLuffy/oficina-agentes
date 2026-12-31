"""Investigación histórica multiactivo con datos reales (OFICINA_V2_INVESTIGACION.md). Se ejecuta UNA vez.

python -m oficina_v2.multiactivo --salida resultado   →   resultado.json y resultado.md
"""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from .bitvavo import BitvavoPublic
from .market import Candle
from .research import research

ACTIVOS = ["BTC", "ETH", "SOL", "XRP", "ADA"]
DESDE = int(datetime(2023, 1, 1, tzinfo=timezone.utc).timestamp())
HASTA = int(datetime(2026, 12, 31, tzinfo=timezone.utc).timestamp())
TRIALS, SEMILLA, ALFA, MAX_HUECOS = 2000, 20261231, 0.05, 0.01


def rellenar(velas, desde, hasta):
    """Serie horaria completa entre desde y hasta (última vela que cierra antes de hasta). Huecos = cierre anterior."""
    por_t = {c.opened: c for c in velas}
    out, huecos, previo = [], 0, None
    for t in range(desde, hasta - 3600 + 1, 3600):
        c = por_t.get(t)
        if c is None:
            if previo is None:
                continue                      # antes de la primera vela: no se inventa nada
            c = Candle(t, previo.close, previo.close)
            huecos += 1
        out.append(c)
        previo = c
    return out, huecos


def holm(pvalores):
    """p corregidos por Holm (mismo orden que la entrada)."""
    m = len(pvalores)
    orden = sorted(range(m), key=lambda i: pvalores[i])
    ajust, maximo = [0.0] * m, 0.0
    for k, i in enumerate(orden):
        maximo = max(maximo, min(1.0, (m - k) * pvalores[i]))
        ajust[i] = maximo
    return ajust


def p_placebo(percentil, n):
    return ((1 - percentil) * n + 1) / (n + 1)


def evaluar(resultados):
    """Aplica el criterio prerregistrado. resultados: {activo: salida de research()}."""
    activos = list(resultados)
    ps = [p_placebo(resultados[a]["placebo_percentile"], resultados[a]["trials"]) for a in activos]
    adj = holm(ps)
    filas = {}
    for a, p, pa in zip(activos, ps, adj):
        r = resultados[a]
        c1 = r["holdout"]["return_pct"] > 0
        c2 = r["holdout"]["return_pct"] > r["hold_matched_weight"]["return_pct"]
        c3 = pa < ALFA
        filas[a] = {"p": p, "p_holm": pa, "gana_dinero": c1, "supera_mismo_peso": c2, "supera_azar_holm": c3,
                    "veredicto": "PROMETEDOR" if (c1 and c2 and c3) else "DESCARTADO"}
    return filas


def informe(meta, resultados, filas):
    alguno = any(f["veredicto"] == "PROMETEDOR" for f in filas.values())
    md = ["# Oficina 2.0 · Resultado de la investigación multiactivo (dinero ficticio)", "",
          f"Ejecutado: {meta['generado']} · datos: Bitvavo, velas de 1 h en EUR, {meta['desde']} → {meta['hasta']} · "
          f"{TRIALS} permutaciones, semilla {SEMILLA}, Holm entre {len(filas)} activos · prerregistro: OFICINA_V2_INVESTIGACION.md", "",
          f"**Conclusión: {'hay indicios en algún activo' if alguno else 'regime-consensus-v1 DESCARTADA en los ' + str(len(filas)) + ' activos'}.**", "",
          "Rentabilidades en % sobre 100 del tramo reservado (40 % final), con costes.", "",
          "| Activo | Velas | Huecos | Estrategia | Mantener igual peso | Mantener 25 % | DCA semanal | Costes duros | Exposición | Órdenes | p | p Holm | Veredicto |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for a, f in filas.items():
        r = resultados[a]
        md.append(f"| {a} | {meta['velas'][a]} | {meta['huecos'][a]} | {r['holdout']['return_pct']:+.2f} | "
                  f"{r['hold_matched_weight']['return_pct']:+.2f} | {r['hold_25pct']['return_pct']:+.2f} | {r['weekly_dca']['return_pct']:+.2f} | "
                  f"{r['stress_costs']['return_pct']:+.2f} | {r['holdout']['exposure_pct']:.1f} % | {r['holdout']['orders']} | "
                  f"{f['p']:.4f} | {f['p_holm']:.4f} | **{f['veredicto']}** |")
    for a in meta.get("excluidos", []):
        md.append(f"| {a} | — | — | excluido: {meta['excluidos'][a]} | | | | | | | | | |")
    md += ["", "Criterio: gana dinero **y** supera a mantener con el mismo peso medio **y** p Holm < 0,05.",
           "Aunque saliera PROMETEDOR, no autoriza paper ni dinero real (CRITERIOS.md §9)."]
    return "\n".join(md) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--salida", type=Path, default=Path("investigacion_multiactivo"))
    ap.add_argument("--cache", type=Path, help="Carpeta para guardar/leer las velas descargadas")
    args = ap.parse_args()
    api = BitvavoPublic()
    resultados, meta = {}, {"generado": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
                            "desde": "2023-01-01", "hasta": "2026-12-31", "velas": {}, "huecos": {}, "excluidos": {}}
    for a in ACTIVOS:
        crudas = api.historico(f"{a}-EUR", DESDE, HASTA)
        serie, huecos = rellenar(crudas, DESDE, HASTA)
        meta["velas"][a], meta["huecos"][a] = len(serie), huecos
        print(f"{a}: {len(crudas)} velas descargadas, {huecos} huecos rellenados, {len(serie)} en la serie", flush=True)
        if args.cache:
            args.cache.mkdir(parents=True, exist_ok=True)
            with open(args.cache / f"{a}-EUR_1h.csv", "w") as f:
                f.write("timestamp,open,close\n" + "".join(f"{c.opened},{c.open},{c.close}\n" for c in serie))
        if not serie or huecos > MAX_HUECOS * len(serie):
            meta["excluidos"][a] = f"{huecos} huecos de {len(serie)} (> 1 %)"
            continue
        resultados[a] = research(serie, seed=SEMILLA, trials=TRIALS)
        print(f"{a}: estrategia {resultados[a]['holdout']['return_pct']:+.2f} % · percentil {resultados[a]['placebo_percentile']:.4f}", flush=True)
    filas = evaluar(resultados)
    salida = {"meta": meta, "criterio": filas, "research": resultados}
    args.salida.with_suffix(".json").write_text(json.dumps(salida, indent=2, ensure_ascii=False), encoding="utf-8")
    texto = informe(meta, resultados, filas)
    args.salida.with_suffix(".md").write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
