"""Panel HTML local independiente de GitHub Pages; sin scripts externos."""
import html
import math
from pathlib import Path
from datetime import datetime, timezone

def esc(x):
    return html.escape(str(x),quote=True)

def stamp(t):
    return datetime.fromtimestamp(t,timezone.utc).strftime("%d/%m/%Y %H:%M UTC") if t is not None else "Sin datos válidos"

def hora(t):
    return datetime.fromtimestamp(t,timezone.utc).strftime("%H:%M:%S UTC")

def eur(x):
    """Formato español: 46.559,35 €."""
    return "—" if x is None else f"{float(x):,.2f} €".translate(str.maketrans(",.",".,"))

def pct(x):
    return f"{float(x):.2f} %".replace(".",",")

PARES={"XBTEUR":"BTC/EUR","ETHEUR":"ETH/EUR","*":"Todos"}
SENALES={"BUY":"Compra","SELL":"Venta","HOLD":"Esperar"}
ESTADOS={"SHADOW":"Solo observada","FILLED":"Ejecutada (ficticia)","REJECTED":"Rechazada","SKIPPED":"Sin operación"}

def table(headers,rows):
    return '<div class="table"><table><thead><tr>'+''.join(f"<th>{esc(h)}</th>" for h in headers)+"</tr></thead><tbody>"+''.join("<tr>"+''.join(f"<td>{esc(v)}</td>" for v in row)+"</tr>" for row in rows)+"</tbody></table></div>"

def history_chart(report):
    palette={"Oficina":"#63e6be","Efectivo":"#a9b5c7","Comprar y mantener":"#ffb86b","Compra periódica":"#ad9fff"}
    names={"cash":"Efectivo","buy_hold":"Comprar y mantener","dca":"Compra periódica"}
    series={"Oficina":[(x["ts"],float(x["equity"])) for x in report.get("history",[])]}
    for x in report.get("benchmark_history",[]):
        if x["name"] in names:
            series.setdefault(names[x["name"]],[]).append((x["ts"],float(x["equity"])))
    series={k:sorted((t,v) for t,v in a if math.isfinite(t) and math.isfinite(v)) for k,a in series.items() if a}
    all_points=[p for a in series.values() for p in a]
    if len({t for t,_ in all_points})<2:
        return "<p>Aún no hay historial suficiente: hacen falta al menos dos rondas.</p>"
    low,high=min(v for _,v in all_points),max(v for _,v in all_points)
    first,last=min(t for t,_ in all_points),max(t for t,_ in all_points)
    span=max(high-low,.01); period=max(last-first,1)
    lines=""
    for name,points in series.items():
        coords=" ".join(f"{65+(t-first)/period*700:.1f},{220-(v-low)/span*180:.1f}" for t,v in points)
        lines+=f'<polyline points="{coords}" fill="none" stroke="{palette[name]}" stroke-width="2.5"/>'
    labels="".join(f'<span style="color:{palette[k]}">● {esc(k)}</span>' for k in series)
    return f'<svg viewBox="0 0 800 260" role="img" aria-label="Patrimonio ficticio comparado"><path d="M65 40V220H765" stroke="#64748b" fill="none"/><text x="65" y="28" fill="#b9c9dc">{eur(high)}</text><text x="65" y="250" fill="#b9c9dc">{eur(low)}</text>{lines}</svg><div class="legend">{labels}</div><p>{esc(stamp(first))} — {esc(stamp(last))}</p>'

def render(report,path):
    mode=report.get("mode")
    demo=mode=="demo"
    exchange={"kraken":"Kraken","bitvavo":"Bitvavo","demo":"Pruebas internas"}.get(report.get("exchange"),"Sin identificar")
    title="PRUEBA INTERNA · DATOS INVENTADOS" if demo else "SOLO OBSERVACIÓN · NO COMPRA NI VENDE"
    subtitle="La demo utiliza precios inventados exclusivamente para pruebas." if demo else "Cotizaciones públicas del mercado. El capital es ficticio y no se realizan operaciones."
    if report.get("preview"):
        title="VISTA PREVIA SIN CONEXIÓN · NO OPERA"
        subtitle="Diseño provisional; no se ha consultado el mercado. Se muestra el saldo inicial ficticio."
    snapshot=report.get("last_snapshot")
    stats=[("Capital ficticio",eur(report.get("equity")),"Saldo contable, no dinero real"),("Rentabilidad",pct(report["return_pct"]) if snapshot is not None else "Sin datos","Desde el inicio de esta simulación"),("Efectivo",eur(report.get("cash")),"Capital no invertido"),("Órdenes ejecutadas",report.get("orders","Sin datos"),"Operaciones registradas")]
    tiles="".join(f'<div class="tile"><span>{esc(k)}</span><strong>{esc(v)}</strong><small>{esc(h)}</small></div>' for k,v,h in stats)
    risk=[("Caída máxima",pct(report["max_drawdown_pct"]) if snapshot is not None else "Sin datos"),("Comisiones",eur(report.get("fees"))),("Resultado realizado",eur(report.get("realized"))),("Resultado abierto (neto de costes)",eur(report.get("unrealized")))]
    risk_html="".join(f'<div class="risk-item"><span>{esc(k)}</span><b>{esc(v)}</b></div>' for k,v in risk)
    names={"cash":"Efectivo","buy_hold":"Comprar y mantener","dca":"Compra periódica"}
    bench=table(["Referencia ficticia","Patrimonio","Periodos completados"],[(names.get(b["name"],b["name"]),eur(b["equity"]),b["step"]) for b in report.get("benchmarks",[])]) if report.get("benchmarks") else "<p>Sin datos de comparación todavía.</p>"
    pos=table(["Activo","Unidades","Coste de adquisición","Valor estimado","Mínimo de venta"],[(PARES.get(p,p),d["quantity"],eur(d["basis"]),eur(d["value"]),"Inferior al mínimo" if d["below_minimum"] is True else "Estimación válida" if d["below_minimum"] is False else "Sin datos") for p,d in report.get("position_details",{}).items()]) if report.get("position_details") else "<p>Sin posiciones registradas.</p>"
    decisions=table(["Fecha","Activo","Señal","Estado","Motivo"],[(stamp(d["ts"]),PARES.get(d["pair"],d["pair"]),SENALES.get(d["side"],d["side"]),ESTADOS.get(d["status"],d["status"]),d["reason"]) for d in report.get("decisions",[])]) if report.get("decisions") else "<p>Sin decisiones registradas.</p>"
    alerts="".join(f'<div class="notice">{esc(a["level"])} · {esc(a["message"])}</div>' for a in report.get("alerts",[])) or "<p>Sin alertas nuevas registradas. Esto no garantiza que el sistema esté conectado.</p>"
    market=[]
    for pair,name,symbol in (("XBTEUR","Bitcoin","BTC"),("ETHEUR","Ethereum","ETH")):
        q=report.get("market_quotes",{}).get(pair)
        # Siempre fecha explícita; un archivo estático no es una cotización en directo.
        value=eur(q["price"]) if q else "Sin datos"
        date=f'Leído el {stamp(q["observed"])[:10]} a las {hora(q["observed"])} · válido hasta las {hora(q["observed"]+q["max_age"])}' if q else "No recibido en esta ronda"
        source="Inventado · prueba interna" if demo else "Precio medio del libro · "+exchange
        market.append(f'<div class="coin"><div class="coin-head"><span class="coin-icon">{symbol}</span><div><b>{name}</b><small>{symbol}/EUR</small></div></div><strong>{esc(value)}</strong><small>{esc(source)}<br>{esc(date)}</small></div>')
    context=report.get("context")
    context_html="<p>Sin contexto informativo en esta ronda.</p>"
    if context:
        context_html=table(["Categoría","Fecha de fuente","Dato informativo","Fuente","Estado"],[(x["category"],x["timestamp"],x["text"],x["source"],"Antiguo" if x["stale"] else "Recibido") for x in context["items"]])
        context_html+=table(["Fuente","Estado"],[(x["source"],x["status"]) for x in context["sources"]])
    roles=[("01","Observación de mercado","Solo lectura" if not demo else "Prueba interna","Recoge velas cerradas y cotizaciones; no envía órdenes."),("02","Control de riesgos","Bloqueado" if report.get("halt") else "Controles configurados","Registra límites y avisos. Un STOP impide operar."),("03","Laboratorio","Hipótesis descartada","regime-consensus-v1 no está autorizada; no se repite su examen."),("04","Asesor informativo","Opcional, no confirmado","Ollama puede explicar datos, pero no controla operaciones.")]
    role_html="".join(f'<article class="role"><div class="avatar">{n}</div><div><h3>{esc(name)}</h3><span class="tag">{esc(status)}</span><p>{esc(desc)}</p></div></article>' for n,name,status,desc in roles)
    halt=report.get("halt")
    freno=f'<div class="notice">{esc(halt)}</div>' if halt else "<p>Ningún freno de riesgo activado."+("" if demo else " Aun así, las compras y ventas ficticias siguen bloqueadas.")+"</p>"
    doc=f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="refresh" content="60"><title>Oficina 2.0</title><style>
*{{box-sizing:border-box}}:root{{color-scheme:dark;--bg:#0e151f;--surface:#172331;--border:#2b3b4c;--text:#f0f5f8;--muted:#a8bac9;--mint:#68e0b2;--warning:#ffd08c}}body{{margin:0;background:var(--bg);color:var(--text);font:15px/1.53 system-ui,sans-serif}}a{{color:inherit}}a:focus-visible{{outline:3px solid var(--mint);outline-offset:4px}}.shell{{max-width:1460px;margin:auto;display:grid;grid-template-columns:245px minmax(0,1fr);min-height:100vh}}aside{{padding:30px 20px;border-right:1px solid var(--border);background:#111c28}}.brand{{display:flex;align-items:center;gap:12px;font-weight:800;font-size:19px}}.logo{{display:grid;place-items:center;width:42px;height:42px;border-radius:13px;background:var(--mint);color:#08261d;font-size:23px}}aside small{{display:block;margin:6px 0 32px 54px}}nav{{display:grid;gap:6px}}nav a{{text-decoration:none;padding:11px 13px;border-radius:8px;color:var(--muted)}}nav a:first-child,nav a:hover{{background:#233648;color:var(--text)}}main{{min-width:0;padding:30px clamp(16px,3vw,42px) 48px}}header{{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:20px}}h1{{font-size:clamp(25px,3.8vw,40px);margin:0;letter-spacing:-.04em}}h2{{font-size:20px;margin:0 0 12px}}h3{{font-size:16px;margin:0 0 5px}}p,small{{color:var(--muted);margin:6px 0}}.pill,.tag{{background:#213b36;color:#a3f4d0;border:1px solid #335c4e;border-radius:20px;padding:5px 10px;font-size:12px;font-weight:650;display:inline-block}}.banner{{border:1px solid #655636;background:#332b21;color:#ffe1ad;border-radius:12px;padding:13px 15px;margin-bottom:23px}}.banner b{{display:block}}.banner small{{color:#f3d9b2}}.grid{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-bottom:22px}}.tile,.coin,.panel,.role{{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:17px;min-width:0;overflow-wrap:anywhere}}.tile span,.risk-item span{{color:var(--muted);font-size:13px}}.tile strong,.coin strong{{display:block;font-size:clamp(21px,2.4vw,31px);letter-spacing:-.035em;margin:8px 0;color:var(--text)}}.tile small,.coin small{{display:block;font-size:12px}}.section-head{{display:flex;justify-content:space-between;align-items:center;gap:8px;margin:22px 0 12px}}.section-head h2{{margin:0}}.markets,.roles{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}}.coin-head,.role{{display:flex;gap:12px;align-items:flex-start}}.coin-icon,.avatar{{flex-shrink:0;display:grid;place-items:center;background:#284150;border:1px solid #365669;width:45px;height:45px;border-radius:12px;font-weight:800;color:#b5eee0;font-size:13px}}.coin:first-child .coin-icon{{background:#624526;color:#ffddaa}}.panel{{margin-top:16px}}.cols{{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:14px}}.risk-item{{display:flex;justify-content:space-between;gap:12px;padding:11px 0;border-bottom:1px solid var(--border)}}.notice{{border-left:3px solid var(--warning);background:#30291f;color:#ffdeaa;padding:10px;margin-top:8px;border-radius:5px}}.table{{max-width:100%;overflow:auto}}table{{width:100%;border-collapse:collapse;font-size:13px}}th,td{{text-align:left;padding:11px;border-bottom:1px solid var(--border);vertical-align:top}}th,td{{overflow-wrap:normal}}th{{color:var(--muted)}}svg{{width:100%;height:auto}}svg text{{font-size:15px}}.legend{{display:flex;gap:12px;flex-wrap:wrap}}.empty-chart{{min-height:110px;display:grid;place-items:center}}footer{{border-top:1px solid var(--border);margin-top:28px;padding-top:12px;color:var(--muted);font-size:12px}}
@media(max-width:950px){{.shell{{grid-template-columns:minmax(0,1fr)}}aside{{padding:14px 18px;border-right:none;border-bottom:1px solid var(--border)}}aside small{{display:none}}nav{{display:flex;overflow:auto;margin-top:12px}}nav a{{white-space:nowrap;padding:7px 10px}}main{{padding-top:18px}}}}@media(max-width:650px){{svg text{{font-size:26px}}table{{min-width:520px}}header{{align-items:flex-start;flex-direction:column}}.grid{{grid-template-columns:repeat(2,minmax(0,1fr))}}.cols,.markets,.roles{{grid-template-columns:1fr}}.tile,.panel,.coin,.role{{padding:13px}}}}@media(prefers-reduced-motion:reduce){{*{{scroll-behavior:auto}}}}
</style></head><body><div class="shell"><aside><div class="brand"><span class="logo">O</span> Oficina 2.0</div><small>Laboratorio de inversión</small><nav aria-label="Secciones"><a href="#inicio">Resumen</a><a href="#mercado">Mercado</a><a href="#salas">Salas y equipo</a><a href="#riesgo">Riesgo</a><a href="#contexto">Contexto</a><a href="#auditoria">Auditoría</a></nav></aside><main id="inicio"><header><div><p>Oficina de inversión · {esc(exchange)}</p><h1>Tu oficina, de un vistazo.</h1></div><span class="pill">Dinero ficticio</span></header><div class="banner"><b>{title}</b><small>{subtitle} Última ronda válida: {esc(stamp(snapshot))}.</small></div><div class="grid">{tiles}</div><div id="mercado" class="section-head"><h2>Mercado BTC y ETH</h2><span class="tag">{esc(exchange)}</span></div><div class="markets">{''.join(market)}</div><p>Son los precios de la última ronda, no una cotización en directo. La página se recarga sola cada minuto y enseña la ronda nueva cuando el observador la termina; un dato antiguo no se sustituye por uno inventado.</p>
<div class="cols"><section class="panel"><h2>Evolución del patrimonio</h2>{history_chart(report)}<p>{"El saldo en shadow no cambia porque no opera. Las referencias son hipotéticas." if not demo else "Datos de prueba, sin valor predictivo."}</p></section><section id="riesgo" class="panel"><h2>Control de riesgos</h2>{freno}{risk_html}{alerts}</section></div>
<div class="section-head" id="salas"><h2>Salas y equipo de trabajo</h2></div><p>Estos son módulos del sistema, no cuatro agentes de inversión activos. Observar el mercado no los entrena: siguen reglas fijas.</p><div class="roles">{role_html}</div>
<section class="panel"><h2>Posiciones y referencias</h2>{pos}<p>Las referencias representan carteras hipotéticas, no órdenes enviadas.</p>{bench}</section><section class="panel" id="contexto"><h2>Noticias y contexto</h2><p>Información que no determina compras ni ventas.</p>{context_html}</section><section class="panel" id="auditoria"><h2>Decisiones y auditoría</h2><p>La señal es lo que dicen las reglas fijas. «Solo observada» significa que se apunta y no se compra ni se vende.</p>{decisions}</section><footer>Oficina 2.0 · Laboratorio ficticio · Sin claves de exchange ni órdenes reales</footer></main></div></body></html>"""
    p=Path(path); tmp=p.with_suffix(p.suffix+".tmp");tmp.write_text(doc,encoding="utf-8");tmp.replace(p)
