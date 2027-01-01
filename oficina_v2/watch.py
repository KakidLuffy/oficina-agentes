"""Supervisor local optativo. Solo shadow, sin ejecución ni instalación de servicios."""
import argparse
import subprocess
import sys
import time
from pathlib import Path

def main():
    parser=argparse.ArgumentParser(description="Observador local 2.0, sin compras ni ventas")
    parser.add_argument("--interval",type=int,default=3600)
    parser.add_argument("--once",action="store_true")
    parser.add_argument("--db",default="oficina_v2/shadow.sqlite")
    parser.add_argument("--dashboard",default="oficina_v2/panel.html")
    args=parser.parse_args()
    if args.interval<300:
        parser.error("Intervalo mínimo 300 segundos")
    while True:
        started=time.monotonic()
        try:
            subprocess.run([sys.executable,"-m","oficina_v2","--mode","shadow","--db",args.db,
                            "--dashboard",args.dashboard],timeout=150,check=True)
        except (subprocess.TimeoutExpired,subprocess.CalledProcessError) as e:
            print(f"ALERTA: la última ronda de observación no terminó correctamente: {e}",file=sys.stderr,flush=True)
        if args.once or Path("oficina_v2/STOP").exists():
            break
        time.sleep(max(1,args.interval-(time.monotonic()-started)))

if __name__=="__main__":
    try:main()
    except KeyboardInterrupt:print("Observador detenido")
