"""Panel HTML local independiente de GitHub Pages; sin scripts externos."""
import html
from pathlib import Path
from datetime import datetime, timezone

def render(report,path):
    esc=lambda x:html.escape(str(x),quote=True)
    time=report["last_snapshot"]
    stamp=datetime.fromtimestamp(time,timezone.utc).isoformat() if time else "Sin cotización válida"
    cards=[("Capital ficticio",report["equity"]+" €"),("Rentabilidad",f'{report["return_pct"]:.2f} %'),
           ("En efectivo",report["cash"]+" €"),("Caída máxima",f'{report["max_drawdown_pct"]:.2f} %'),
           ("Comisiones",report["fees"]+" €"),("Operaciones",report["orders"]),
           ("Resultado realizado",report["realized"]+" €"),("Resultado no realizado",report["unrealized"]+" €")]
    tiles="".join(f"<section><small>{esc(k)}</small><b>{esc(v)}</b></section>" for k,v in cards)
    rows="".join("<tr>"+"".join(f"<td>{esc(v)}</td>" for v in
                 (datetime.fromtimestamp(d["ts"],timezone.utc).isoformat(),d["pair"],d["side"],d["status"],d["reason"]))+"</tr>" for d in report["decisions"])
    positions=" · ".join(f"{esc(k)}: {esc(v)}" for k,v in report["positions"].items()) or "Sin posiciones"
    bench="".join(f"<tr><td>{esc(b['name'])}</td><td>{esc(b['equity'])} €</td><td>{esc(b['step'])}</td></tr>" for b in report.get("benchmarks",[]))
    history=report.get("history",[])
    chart=""
    if len(history)>1:
        vals=[x["equity"] for x in history]; low=min(vals); high=max(vals); span=max(high-low,.001)
        points=" ".join(f"{20+i*760/(len(vals)-1):.1f},{170-(v-low)/span*150:.1f}" for i,v in enumerate(vals))
        chart=f'<svg viewBox="0 0 800 190" role="img" aria-label="Evolución del patrimonio"><polyline points="{points}" fill="none" stroke="#62ccaa" stroke-width="2"/></svg><p>Mín. {low:.2f} € · Máx. {high:.2f} €</p>'
    doc=f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Oficina 2.0</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#0d1522;color:#edf5ff;font:16px system-ui;padding:24px}}
main{{max-width:1100px;margin:auto}}header{{border-bottom:1px solid #344356;margin-bottom:24px;padding-bottom:16px}}
h1{{font-size:clamp(24px,5vw,36px);margin:0}}p,small{{color:#a7bacb}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}}
section{{background:#162436;border:1px solid #344356;padding:18px;border-radius:12px;overflow-wrap:anywhere}}b{{display:block;font-size:23px;margin-top:8px}}
table{{width:100%;border-collapse:collapse;font-size:14px}}td,th{{text-align:left;padding:12px;border-bottom:1px solid #344356}}.table{{overflow:auto}}.warn{{color:#ffcb86}}
</style><main><header><h1>Oficina de agentes 2.0</h1><p>Modo {esc(report["mode"])} · Dinero ficticio · {esc(stamp)} UTC</p>
<p class="warn">{esc(report["halt"] or "Sin bloqueo registrado")}</p></header><div class="grid">{tiles}</div>
<h2>Evolución del patrimonio</h2>{chart}<h2>Referencias sincronizadas</h2><table><thead><tr><th>Referencia</th><th>Patrimonio</th><th>Periodos programados completados</th></tr></thead><tbody>{bench}</tbody></table><h2>Posiciones</h2><p>{positions}</p><h2>Decisiones y auditoría</h2><div class="table"><table><thead><tr>
<th>Fecha</th><th>Activo</th><th>Señal</th><th>Estado</th><th>Motivo</th></tr></thead><tbody>{rows}</tbody></table></div></main></html>"""
    p=Path(path); tmp=p.with_suffix(p.suffix+".tmp");tmp.write_text(doc,encoding="utf-8");tmp.replace(p)
