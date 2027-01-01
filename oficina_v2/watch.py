"""Supervisor local optativo. Solo shadow, sin ejecución ni instalación de servicios."""
import argparse
import subprocess
import sys
import time
from pathlib import Path
HOME=Path(__file__).resolve().parent

def main():
    parser=argparse.ArgumentParser(description="Observador local 2.0, sin compras ni ventas")
    parser.add_argument("--interval",type=int,default=3600)
    parser.add_argument("--once",action="store_true")
    parser.add_argument("--db")
    parser.add_argument("--exchange",choices=["kraken","bitvavo"],default="kraken")
    parser.add_argument("--public-context",action="store_true")
    parser.add_argument("--alerts",help="Ruta JSON (por defecto alerts-<exchange>.json)")
    parser.add_argument("--stop-file",default=str(HOME/"STOP"))
    parser.add_argument("--dashboard",help="Ruta HTML (por defecto panel-<exchange>.html)")
    args=parser.parse_args()
    if args.alerts is None: args.alerts=str(HOME/f"alerts-{args.exchange}.json")
    if args.dashboard is None: args.dashboard=str(HOME/f"panel-{args.exchange}.html")
    for k in ("dashboard","alerts","stop_file","db"):
        if getattr(args,k): setattr(args,k,str(Path(getattr(args,k)).resolve()))
    if args.interval<300:
        parser.error("Intervalo mínimo 300 segundos")
    while True:
        started=time.monotonic()
        try:
            cmd=[sys.executable,"-m","oficina_v2","--mode","shadow","--exchange",args.exchange,
                 "--dashboard",args.dashboard,"--alerts",args.alerts,"--stop-file",args.stop_file]
            if args.db: cmd.extend(["--db",args.db])
            if args.public_context: cmd.append("--public-context")
            subprocess.run(cmd,cwd=HOME.parent,timeout=150,check=True)
        except (subprocess.TimeoutExpired,subprocess.CalledProcessError) as e:
            print(f"ALERTA: la última ronda de observación no terminó correctamente: {e}",file=sys.stderr,flush=True)
        if args.once or Path(args.stop_file).exists():
            break
        time.sleep(max(1,args.interval-(time.monotonic()-started)))

if __name__=="__main__":
    try:main()
    except KeyboardInterrupt:print("Observador detenido")
