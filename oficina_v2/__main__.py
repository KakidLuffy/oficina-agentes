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
from .public_context import collect
from .alerts import alerts, write_alerts
HOME=Path(__file__).resolve().parent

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
    parser.add_argument("--mode",choices=["demo","shadow","paper"],default="shadow")
    parser.add_argument("--exchange",choices=["kraken","bitvavo"],default="kraken",help="Fuente pública de precios y libro (solo lectura)")
    parser.add_argument("--db",type=Path)
    parser.add_argument("--dashboard",type=Path)
    parser.add_argument("--stop-file",type=Path,default=HOME/"STOP")
    parser.add_argument("--approval",type=Path)
    parser.add_argument("--research",type=Path,help="CSV horario timestamp,open,close; no usa el motor en vivo")
    parser.add_argument("--ollama",action="store_true",help="Comentario local, sin órdenes")
    parser.add_argument("--context",type=Path)
    parser.add_argument("--ollama-model",default=None,help="Modelo local de Ollama (por defecto, el primero instalado)")
    parser.add_argument("--public-context",action="store_true",help="Fuentes públicas informativas, no influyen en órdenes")
    parser.add_argument("--alerts",type=Path,help="Archivo local JSON de alertas")
    args=parser.parse_args()
    if args.research:
        print(json.dumps(research(read_csv(args.research)),indent=2,ensure_ascii=False));return
    c=Config()
    if args.mode=="paper":
        parser.error("Paper 2.0 bloqueado: regime-consensus-v1 descartada; se requiere una futura hipótesis aprobada e independiente de §9")
    # Una base por modo y exchange: no se mezclan precios de dos mercados en la misma contabilidad.
    path=args.db or (HOME / (f"{args.mode}.sqlite" if args.exchange=="kraken" else f"{args.mode}-{args.exchange}.sqlite"))
    engine=Engine(path,c,args.mode,exchange="demo" if args.mode=="demo" else args.exchange)
    if args.stop_file.exists():
        engine.stop(EMERGENCIA + " (persistente)")
    def publish(valid, quotes=None):
        report=engine.report()
        observed=time.time()
        report["market_quotes"]={}
        for pair,q in (quotes or {}).items():
            if pair==q.pair and q.valid(observed,c.max_age):
                report["market_quotes"][pair]={"price":str(q.mark),"observed":q.observed,"max_age":c.max_age}
        report["context"]=collect() if args.public_context else None
        report["alerts"]=alerts(report,time.time(),valid=valid)
        if args.alerts:
            write_alerts(report["alerts"],args.alerts)
        if args.dashboard:
            render(report,args.dashboard)
        print(json.dumps(report,indent=2,ensure_ascii=False))
        return report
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
            publish(False)
            raise SystemExit(2)
        now=time.time()
    valid=engine.step(candles,quotes,rules,now,emergency=args.stop_file.exists())
    report=publish(valid,quotes)
    if not valid:
        raise SystemExit(2)
    if args.ollama:
        try:
            print(summarize(report,context(args.context)+((report.get("context") or {}).get("items",[])),args.ollama_model))
        except Exception as e:
            print(f"Informe IA no disponible: {e}")

if __name__=="__main__":
    main()
