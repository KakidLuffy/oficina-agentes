"""Registro de investigación futura, sin ejecutar ni promover hipótesis.

La ventana reservada debe estar en el futuro al registrar. Este control local no sustituye
un commit público de prerregistro y no puede probar que el investigador no vio otros datos.
"""
import json
import sqlite3
import hashlib
from datetime import datetime, timezone

def normal(ident):
    """Compara identificadores sin mayúsculas, espacios ni separadores."""
    return "".join(c for c in ident.casefold() if c.isalnum())

def register(path,spec,now=None):
    now=now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError("Hora UTC requerida")
    now=now.astimezone(timezone.utc)
    required=("id","question","rules","metrics","benchmark","data_source","holdout_start","holdout_end","approved_by")
    if any(not isinstance(spec.get(k),str) or not spec[k].strip() for k in required):
        raise ValueError("Prerregistro incompleto")
    if normal(spec["id"])==normal("regime-consensus-v1"):
        raise ValueError("Hipótesis descartada; no se registra otra vez")
    if spec.get("short_term_technical") is not False:
        raise ValueError("§9: el registro no admite compraventa técnica de corto plazo")
    start=datetime.fromisoformat(spec["holdout_start"].replace("Z","+00:00"))
    end=datetime.fromisoformat(spec["holdout_end"].replace("Z","+00:00"))
    if start.tzinfo is None or end.tzinfo is None or not now<start<end:
        raise ValueError("Reserva futura y ordenada obligatoria")
    quarter=f"{now.year}-Q{(now.month-1)//3+1}"
    canonical=json.dumps(spec,sort_keys=True,ensure_ascii=False,separators=(",",":"))
    digest=hashlib.sha256(canonical.encode()).hexdigest()
    with sqlite3.connect(path) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS hypotheses
            (id TEXT PRIMARY KEY, digest TEXT UNIQUE, registered TEXT, quarter TEXT,
             start REAL, end REAL, spec TEXT)""")
        db.execute("BEGIN IMMEDIATE")
        if normal(spec["id"]) in {normal(r[0]) for r in db.execute("SELECT id FROM hypotheses")}:
            raise ValueError("Identificador ya registrado")
        if db.execute("SELECT COUNT(*) FROM hypotheses WHERE quarter=?",(quarter,)).fetchone()[0]>=3:
            raise ValueError("Presupuesto provisional de 3 registros por trimestre agotado")
        if db.execute("SELECT 1 FROM hypotheses WHERE start<? AND end>?",(end.timestamp(),start.timestamp())).fetchone():
            raise ValueError("Ventana reservada solapada")
        db.execute("INSERT INTO hypotheses VALUES (?,?,?,?,?,?,?)",(spec["id"],digest,now.isoformat(),quarter,start.timestamp(),end.timestamp(),canonical))
    return {"id":spec["id"],"sha256":digest,"registered_at":now.isoformat(),"status":"REGISTERED_ONLY"}
