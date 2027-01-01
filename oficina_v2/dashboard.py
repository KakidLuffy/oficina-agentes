"""Panel HTML local independiente de GitHub Pages; sin scripts externos."""
import html
import math
from pathlib import Path
from datetime import datetime, timezone

def esc(x):
    return html.escape(str(x),quote=True)

def stamp(t):
    return datetime.fromtimestamp(t,timezone.utc).strftime("%d/%m/%Y %H:%M UTC") if t is not None else "Sin datos válidos"

def eur(x):
    return "—" if x is None else f"{float(x):.2f} €"

def table(headers,rows):
    return '<div class="table"><table><thead><tr>'+''.join(f"<th>{esc(h)}</th>" for h in headers)+"</tr></thead><tbody>"+''.join("<tr>"+''.join(f"<td>{esc(v)}</td>" for v in row)+"</tr>" for row in rows)+"</tbody></table></div>"

def history_chart(report):
    palette={"Oficina":"#63e6be","Efectivo":"#a9b5c7","Mantener":"#ffb86b","DCA":"#ad9fff"}
    names={"cash":"Efectivo","buy_hold":"Mantener","dca":"DCA"}
    series={"Oficina":[(x["ts"],float(x["equity"])) for x in report.get("history",[])]}
    for x in report.get("benchmark_history",[]):
        if x["name"] in names:
            series.setdefault(names[x["name"]],[]).append((x["ts"],float(x["equity"])))
    series={k:sorted((t,v) for t,v in a if math.isfinite(t) and math.isfinite(v)) for k,a in series.items() if a}
    all_points=[p for a in series.values() for p in a]
    if len(all_points)<2:
        return "<p>Aún no hay historial suficiente.</p>"
    low,high=min(v for _,v in all_points),max(v for _,v in all_points)
    first,last=min(t for t,_ in all_points),max(t for t,_ in all_points)
    span=max(high-low,.01); period=max(last-first,1)
    lines=""
    for name,points in series.items():
        coords=" ".join(f"{65+(t-first)/period*700:.1f},{220-(v-low)/span*180:.1f}" for t,v in points)
        lines+=f'<polyline points="{coords}" fill="none" stroke="{palette[name]}" stroke-width="2.5"/>'
    labels="".join(f'<span style="color:{palette[k]}">● {esc(k)}</span>' for k in series)
    return f'<svg viewBox="0 0 800 260" role="img" aria-label="Patrimonio ficticio comparado"><path d="M65 40V220H765" stroke="#64748b" fill="none"/><text x="5" y="45" fill="#b9c9dc" font-size="12">{high:.2f} €</text><text x="5" y="220" fill="#b9c9dc" font-size="12">{low:.2f} €</text>{lines}</svg><div class="legend">{labels}</div><p>{esc(stamp(first))} — {esc(stamp(last))}</p>'

def render(report,path):
    cards=[("Capital ficticio",eur(report["equity"])),("Rentabilidad",f'{report["return_pct"]:.2f} %'),
           ("Efectivo",eur(report["cash"])),("Caída máxima",f'{report["max_drawdown_pct"]:.2f} %'),
           ("Comisiones",eur(report["fees"])),("Órdenes ejecutadas",report["orders"]),
           ("Resultado realizado",eur(report["realized"])),("Resultado abierto (neto de costes)",eur(report["unrealized"]))]
    tiles="".join(f"<section><small>{esc(k)}</small><b>{esc(v)}</b></section>" for k,v in cards)
    names={"cash":"Efectivo","buy_hold":"Comprar y mantener","dca":"Compra periódica"}
    bench=table(["Referencia ficticia","Patrimonio","Periodos completados"],[(names.get(b["name"],b["name"]),eur(b["equity"]),b["step"]) for b in report.get("benchmarks",[])])
    pos=table(["Activo","Unidades","Coste de adquisición","Valor estimado","Mínimo de venta"],[(p,d["quantity"],eur(d["basis"]),eur(d["value"]),"Inferior al mínimo" if d["below_minimum"] is True else "Estimación válida" if d["below_minimum"] is False else "Sin datos") for p,d in report.get("position_details",{}).items()]) if report.get("position_details") else "<p>Sin posiciones.</p>"
    decisions=table(["Fecha","Activo","Señal","Estado","Motivo"],[(stamp(d["ts"]),d["pair"],d["side"],d["status"],d["reason"]) for d in report["decisions"]])
    alerts="".join(f'<p class="warn">{esc(a["level"])} · {esc(a["message"])}</p>' for a in report.get("alerts",[])) or "<p>Sin alertas nuevas registradas.</p>"
    context=report.get("context")
    context_html="<p>Contexto no solicitado.</p>"
    if context:
        context_html=table(["Categoría","Fecha de fuente","Dato informativo","Fuente","Estado"],[(x["category"],x["timestamp"],x["text"],x["source"],"Antiguo" if x["stale"] else "Recibido") for x in context["items"]])
        context_html+=table(["Fuente","Estado"],[(x["source"],x["status"]) for x in context["sources"]])
    doc=f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Oficina 2.0</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#0d1522;color:#edf5ff;font:16px system-ui;padding:24px}}
main{{max-width:1180px;margin:auto}}header{{border-bottom:1px solid #344356;margin-bottom:24px;padding-bottom:16px}}
h1{{font-size:clamp(24px,5vw,36px);margin:0}}p,small{{color:#a7bacb}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}}
section{{background:#162436;border:1px solid #344356;padding:18px;border-radius:12px;overflow-wrap:anywhere}}b{{display:block;font-size:23px;margin-top:8px}}
table{{width:100%;border-collapse:collapse;font-size:14px}}td,th{{text-align:left;padding:12px;border-bottom:1px solid #344356;overflow-wrap:anywhere}}.table{{overflow:auto}}.warn{{color:#ffcb86}}.legend{{display:flex;gap:14px;flex-wrap:wrap}}
</style><main><header><h1>Oficina de agentes 2.0</h1><p>Modo {esc(report["mode"])} · {esc(report.get("exchange",""))} · Dinero ficticio · {esc(stamp(report["last_snapshot"]))}</p>
<p class="warn">{esc(report["halt"] or "Sin bloqueo registrado")}</p></header><div class="grid">{tiles}</div>
<h2>Alertas</h2>{alerts}<h2>Evolución del patrimonio</h2>{history_chart(report)}
<h2>Referencias sincronizadas</h2><p>Son carteras hipotéticas, incluso en modo shadow. No representan órdenes enviadas.</p>{bench}
<h2>Posiciones</h2>{pos}<h2>Contexto informativo</h2><p>No altera señales ni autoriza compras o ventas.</p>{context_html}
<h2>Decisiones y auditoría</h2>{decisions}</main></html>"""
    p=Path(path); tmp=p.with_suffix(p.suffix+".tmp");tmp.write_text(doc,encoding="utf-8");tmp.replace(p)
