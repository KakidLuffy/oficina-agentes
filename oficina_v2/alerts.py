"""Alertas deterministas, sin permisos de operación ni envío externo."""
import json
from pathlib import Path

def alerts(report,now,valid=True,max_age=7200):
    out=[]
    def add(code,level,message):
        out.append({"code":code,"level":level,"message":message})
    if report.get("halt_kind"):
        add("risk","critical",report.get("halt") or "Bloqueo de riesgo")
    last=report.get("last_snapshot")
    if not valid or last is None or now-last>max_age or now<last:
        add("stale","critical","Datos de mercado ausentes, caducados o ronda inválida; no interpretar el saldo como actual.")
    for p,d in report.get("position_details",{}).items():
        if d.get("below_minimum"):
            add("minimum:"+p,"warning",f"{p}: posición inferior al mínimo estimado de venta.")
    for d in report.get("decisions",[])[:20]:
        if d.get("side")=="SELL" and d.get("status")=="REJECTED" and d.get("pair") in report.get("positions",{}):
            code="trapped:"+d["pair"]
            if not any(a["code"]==code for a in out):
                add(code,"critical",f"{d['pair']}: venta rechazada; revisar exposición abierta.")
    for s in (report.get("context") or {}).get("sources",[]):
        if s["status"]!="ok":
            add("context:"+s["source"],"info","Contexto no disponible: "+s["source"])
    return out

def write_alerts(items,path):
    path=Path(path); tmp=path.with_suffix(path.suffix+".tmp")
    tmp.write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding="utf-8");tmp.replace(path)
