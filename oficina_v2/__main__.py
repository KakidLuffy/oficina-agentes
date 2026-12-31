"""python -m oficina_v2 --help"""
import argparse
import json
import time
from pathlib import Path
from datetime import datetime, timezone
from .market import KrakenPublic, Candle, Quote, Rules, PAIRS, D
from .engine import Engine, Config, EMERGENCIA
from .dashboard import render
from .research import read_csv, research
from .advisor import summarize, context
from .bitvavo import BitvavoPublic

GATE=datetime(2027,2,9,tzinfo=timezone.utc).timestamp()

def demo_data(now, bearish=False):
    end=int(now)//3600*3600
    candles={};quotes={};rules={}
    for i,p in enumerate(PAIRS):
        base=D(100 if i==0 else 50)
        values=[base*(1+(D(-j) if bearish else D(j))/D(1000)) for j in range(121)]
        candles[p]=[Candle(end-(121-j)*3600,v,v) for j,v in enumerate(values)]
        price=values[-1]
        quotes[p]=Quote(p,now,((price*D(".999"),D(1000)),),((price*D("1.001"),D(1000)),))
        rules[p]=Rules(D(".001"),D(5),6)
    return candles,quotes,rules

def main():
    parser=argparse.ArgumentParser(description="Laboratorio 2.0 aislado: exclusivamente dinero ficticio")
    parser.add_argument("--mode",choices=["demo","shadow","paper"],default="demo")
    parser.add_argument("--exchange",choices=["kraken","bitvavo"],default="kraken",help="Fuente pública de precios y libro (solo lectura)")
    parser.add_argument("--db",type=Path)
    parser.add_argument("--dashboard",type=Path)
    parser.add_argument("--stop-file",type=Path,default=Path("oficina_v2/STOP"))
    parser.add_argument("--approval",type=Path)
    parser.add_argument("--research",type=Path,help="CSV horario timestamp,open,close; no usa el motor en vivo")
    parser.add_argument("--ollama",action="store_true",help="Comentario local, sin órdenes")
    parser.add_argument("--context",type=Path)
    parser.add_argument("--ollama-model",default=None,help="Modelo local de Ollama (por defecto, el primero instalado)")
    args=parser.parse_args()
    if args.research:
        print(json.dumps(research(read_csv(args.research)),indent=2,ensure_ascii=False));return
    c=Config()
    if args.mode=="paper":
        if time.time()<GATE:
            parser.error("Se respeta la parada de v5: paper 2.0 no disponible antes de 9-feb-2027")
        if not args.approval:
            parser.error("Paper requiere aprobación explícita para nueva hipótesis")
        approval=json.loads(args.approval.read_text())
        if approval.get("hypothesis")!="regime-consensus-v1" or approval.get("config_sha256")!=c.digest() or approval.get("approved") is not True:
            parser.error("Aprobación incompatible")
    # Una base por modo y exchange: no se mezclan precios de dos mercados en la misma contabilidad.
    path=args.db or Path(f"oficina_v2/{args.mode}.sqlite" if args.exchange=="kraken" else f"oficina_v2/{args.mode}-{args.exchange}.sqlite")
    engine=Engine(path,c,args.mode)
    if args.stop_file.exists():
        engine.stop(EMERGENCIA + " (persistente)")
    now=time.time()
    if args.mode=="demo":
        candles,quotes,rules=demo_data(now)
    else:
        api=KrakenPublic() if args.exchange=="kraken" else BitvavoPublic()
        try:
            candles={p:api.candles(p,now) for p in PAIRS}
            rules={p:api.rules(p) for p in PAIRS}
            quotes={p:api.quote(p) for p in PAIRS}
        except Exception as exc:
            print(f"Ronda sin datos válidos: {exc}")
            engine.step({}, {}, {}, time.time())
            print(json.dumps(engine.report(),indent=2,ensure_ascii=False))
            if args.dashboard:
                render(engine.report(),args.dashboard)
            raise SystemExit(2)
        now=time.time()
    valid=engine.step(candles,quotes,rules,now,emergency=args.stop_file.exists())
    report=engine.report()
    if args.dashboard:
        render(report,args.dashboard)
    print(json.dumps(report,indent=2,ensure_ascii=False))
    if not valid:
        raise SystemExit(2)
    if args.ollama:
        try:
            print(summarize(report,context(args.context),args.ollama_model))
        except Exception as e:
            print(f"Informe IA no disponible: {e}")

if __name__=="__main__":
    main()
