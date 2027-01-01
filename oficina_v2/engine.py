"""Libro contable transaccional, controles centrales y trazabilidad."""
from dataclasses import dataclass, asdict
from hashlib import sha256
import json
import sqlite3
from .market import D, dec
from .execution import simulate, Rejected
from .strategy import analyse

EMERGENCIA = "interruptor de emergencia"
CAIDA = "caída máxima de cartera; revisión manual"
STOP, ENTRADAS = "STOP", "ENTRADAS"  # STOP lo bloquea todo; ENTRADAS veta compras y deja vender


@dataclass(frozen=True)
class Config:
    capital: str = "90"
    fee: str = "0.008"  # supuesto conservador de prueba, no tarifa verificada
    max_asset: str = "0.25"
    max_total: str = "0.50"
    max_drawdown: str = "0.12"
    max_daily_loss: str = "0.04"
    max_impact: str = "0.005"
    max_age: int = 30
    ticket: str = "10"

    def validate(self):
        if not (dec(self.capital) > 0 and dec(self.ticket) > 0 and 0 <= dec(self.fee) < 1
                and 0 < dec(self.max_asset) <= dec(self.max_total) <= 1
                and 0 < dec(self.max_drawdown) < 1 and 0 < dec(self.max_daily_loss) < 1
                and 0 < dec(self.max_impact) < 1 and 0 < self.max_age <= 120):
            raise ValueError("Configuración fuera de límites")
        return self

    def digest(self):
        return sha256(json.dumps(asdict(self), sort_keys=True).encode()).hexdigest()


class Engine:
    def __init__(self, path, config, mode, exchange=None):
        self.c = config.validate()
        if mode=="paper":
            raise ValueError("Paper bloqueado: la hipótesis técnica está descartada")
        if mode not in ("demo", "shadow"):
            raise ValueError("Modo inválido")
        self.mode = mode
        self.exchange = exchange
        self.db = sqlite3.connect(path, timeout=15)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS positions (pair TEXT PRIMARY KEY, qty TEXT, basis TEXT);
        CREATE TABLE IF NOT EXISTS decisions (id TEXT PRIMARY KEY, ts REAL, pair TEXT, candle INTEGER,
          side TEXT, status TEXT, reason TEXT, signal TEXT);
        CREATE TABLE IF NOT EXISTS orders (id TEXT PRIMARY KEY, ts REAL, pair TEXT, side TEXT,
          qty TEXT, gross TEXT, fee TEXT, mark TEXT, realized TEXT);
        CREATE TABLE IF NOT EXISTS equity (ts REAL PRIMARY KEY, cash TEXT, equity TEXT, exposure TEXT);
        CREATE TABLE IF NOT EXISTS benchmarks (name TEXT PRIMARY KEY, cash TEXT, units TEXT, start REAL, step INTEGER);
        CREATE TABLE IF NOT EXISTS marks (pair TEXT PRIMARY KEY, ts REAL, mark TEXT, bid TEXT, min_qty TEXT, min_cost TEXT);
        CREATE TABLE IF NOT EXISTS benchmark_history (ts REAL, name TEXT, equity TEXT, PRIMARY KEY(ts,name));
        """)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if self.get("mode") is None:
                for k,v in {"mode":mode, "config":config.digest(), "cash":config.capital,
                            "exchange":exchange or "", "peak":config.capital, "halt":"", "daily":"", "daily_equity":config.capital}.items():
                    self.put(k,v)
            elif self.get("mode") != mode or self.get("config") != config.digest():
                raise ValueError("No se puede mezclar modo o configuración; usa una base nueva")
            elif exchange is not None and self.get("exchange") != exchange:
                raise ValueError("Mercado distinto o base antigua sin identidad; usa una base nueva")

    def get(self, k):
        row = self.db.execute("SELECT value FROM state WHERE key=?", (k,)).fetchone()
        return row[0] if row else None

    def put(self, k,v):
        self.db.execute("INSERT OR REPLACE INTO state VALUES (?,?)", (k,str(v)))

    def holdings(self):
        return {r["pair"]:(dec(r["qty"]), dec(r["basis"])) for r in self.db.execute("SELECT * FROM positions")}

    def exposure(self, quotes):
        return sum((qty * quotes[p].mark for p,(qty,_) in self.holdings().items()), D(0))

    def equity(self, quotes):
        return dec(self.get("cash")) + self.exposure(quotes)

    def stop(self, reason):
        """STOP persistente: bloquea compras y ventas, sea cual sea el motivo."""
        with self.db:
            self.block(STOP, reason)

    def block(self, kind, reason):
        self.put("halt", reason)
        self.put("halt_kind", kind)

    def check_drawdown(self, eq):
        """Pone el freno si se alcanza la caída máxima. No sobrescribe un bloqueo anterior (p. ej. el STOP)."""
        hit = eq <= dec(self.get("peak")) * (1-dec(self.c.max_drawdown))
        if hit and not self.get("halt"):
            self.block(ENTRADAS,CAIDA)
        return hit

    def halt_kind(self):
        """Bases anteriores sin tipo: solo el freno por caída conocido deja vender; lo demás cuenta como STOP."""
        halt = self.get("halt")
        if not halt:
            return ""
        return self.get("halt_kind") or (ENTRADAS if halt == CAIDA else STOP)

    def log(self, key, now, pair, candle, side, status, reason, signal):
        self.db.execute("INSERT INTO decisions VALUES (?,?,?,?,?,?,?,?)",
                        (key,now,pair,candle,side,status,reason,json.dumps(signal,ensure_ascii=False)))

    def step(self, candles, quotes, rules, now, emergency=False):
        """Solo evalúa el último cierre conocido. No ejecuta velas atrasadas."""
        c = self.c
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if emergency:
                self.block(STOP,EMERGENCIA)
            required = set(candles) | set(self.holdings())
            if not required or not required <= set(quotes) or any(
                    not quotes[p].valid(now,c.max_age) or quotes[p].pair != p for p in required):
                key = "data:" + str(now)
                self.db.execute("INSERT OR IGNORE INTO decisions VALUES (?,?,?,?,?,?,?,?)",
                                (key,now,"*",0,"HOLD","REJECTED","datos incompletos/caducados","{}"))
                return False
            # Rechazar vela abierta, atrasada o huecos sin reconstruir operaciones.
            if any(len(cs) < 121 or not 0 <= now-(cs[-1].opened+3600)<3600
                   or any(x.close <= 0 or x.open <= 0 for x in cs)
                   or any(b.opened-a.opened != 3600 for a,b in zip(cs,cs[1:]))
                   for cs in candles.values()):
                self.db.execute("INSERT OR IGNORE INTO decisions VALUES (?,?,?,?,?,?,?,?)",
                                ("candle:"+str(now),now,"*",0,"HOLD","REJECTED","velas inválidas","{}"))
                return False
            for p in required:
                r=rules.get(p)
                self.db.execute("INSERT OR REPLACE INTO marks VALUES (?,?,?,?,?,?)",
                                (p,now,str(quotes[p].mark),str(quotes[p].bids[0][0]),
                                 str(r.min_qty) if r else None,str(r.min_cost) if r else None))
            eq = self.equity(quotes)
            peak = max(eq,dec(self.get("peak")))
            self.put("peak",peak)
            day = str(int(now)//86400)
            if self.get("daily") != day:
                last = self.db.execute("SELECT equity FROM equity ORDER BY ts DESC LIMIT 1").fetchone()
                self.put("daily",day)
                self.put("daily_equity",last[0] if last else eq)
            self.check_drawdown(eq)
            day_block = eq <= dec(self.get("daily_equity"))*(1-dec(c.max_daily_loss))
            signals = {p:analyse(cs) for p,cs in candles.items()}
            for p in sorted(signals, key=lambda p: (signals[p]["side"]!="SELL", p)):
                sig = signals[p]
                candle = candles[p][-1].opened
                key = f"{p}:{candle}"
                if self.db.execute("SELECT 1 FROM decisions WHERE id=?",(key,)).fetchone():
                    continue
                side = sig["side"]
                status, reason = "SKIPPED", sig["reason"]
                holdings = self.holdings()
                qty,basis = holdings.get(p,(D(0),D(0)))
                try:
                    halt = self.get("halt")
                    if self.mode == "shadow":
                        status = "SHADOW"
                    elif halt and (side != "SELL" or self.halt_kind() == STOP):
                        # El freno por caída o pérdida diaria bloquea compras, pero deja reducir riesgo.
                        # Solo el STOP lo bloquea todo (revisión humana).
                        raise Rejected(halt)
                    elif side == "BUY" and not qty:
                        # Los costes de una orden anterior de esta misma ronda pueden haber cruzado el límite.
                        if self.check_drawdown(self.equity(quotes)):
                            raise Rejected(CAIDA)
                        if day_block or self.equity(quotes)<=dec(self.get("daily_equity"))*(1-dec(c.max_daily_loss)):
                            raise Rejected("límite diario")
                        cash, eq = dec(self.get("cash")),self.equity(quotes)
                        room = min(cash,eq*dec(c.max_asset),eq*dec(c.max_total)-self.exposure(quotes))
                        budget = min(dec(c.ticket),room)
                        if budget <= 0:
                            raise Rejected("exposición máxima")
                        fill = simulate(quotes[p],rules[p],side,budget,dec(c.fee),dec(c.max_impact),now,c.max_age)
                        # Comprobar exposición sobre el patrimonio posterior a costes.
                        post_eq = eq-fill.cost+fill.quantity*fill.mark
                        if fill.quantity*fill.mark > post_eq*dec(c.max_asset) or self.exposure(quotes)+fill.quantity*fill.mark > post_eq*dec(c.max_total):
                            raise Rejected("exposición máxima tras costes")
                        self.put("cash",cash-fill.cost)
                        self.db.execute("INSERT INTO positions VALUES (?,?,?)",(p,str(fill.quantity),str(fill.cost)))
                        self.order(key,now,p,side,fill,D(0))
                        status = "FILLED"
                    elif side == "SELL" and qty:
                        fill = simulate(quotes[p],rules[p],side,qty,dec(c.fee),dec(c.max_impact),now,c.max_age)
                        if fill.quantity != qty:
                            raise Rejected("residuo no vendible; revisar")
                        self.put("cash",dec(self.get("cash"))+fill.proceeds)
                        self.db.execute("DELETE FROM positions WHERE pair=?",(p,))
                        self.order(key,now,p,side,fill,fill.proceeds-basis)
                        status = "FILLED"
                except (Rejected, KeyError) as exc:
                    status,reason = "REJECTED",str(exc)
                self.log(key,now,p,candle,side,status,reason,sig)
            eq = self.equity(quotes)
            if set(candles) == set(quotes) == set(rules) and len(quotes)==2:
                self.benchmarks(quotes,rules,now)
            self.put("peak",max(eq,dec(self.get("peak"))))
            self.check_drawdown(eq)
            self.db.execute("INSERT OR REPLACE INTO equity VALUES (?,?,?,?)",
                            (now,self.get("cash"),str(eq),str(self.exposure(quotes))))
            if dec(self.get("cash")) < 0:
                raise RuntimeError("saldo negativo: rollback")
            return True

    def benchmarks(self,quotes,rules,now):
        """Tres referencias sincronizadas, misma caja inicial y mínimos. Independientes de las señales."""
        for name in ("cash","buy_hold","dca"):
            r=self.db.execute("SELECT * FROM benchmarks WHERE name=?",(name,)).fetchone()
            cash=dec(r["cash"]) if r else dec(self.c.capital)
            units={p:dec(q) for p,q in json.loads(r["units"]).items()} if r else {}
            start=r["start"] if r else now
            step=r["step"] if r else 0
            due=(1 if name=="buy_hold" else min(9,1+int((now-start)//(7*86400))) if name=="dca" else 0)
            if due>step:
                # Si se pierde una semana, no se retrocelebra; se acumula al precio disponible ahora.
                budget=dec(self.c.capital)*(due-step)/(2*(9 if name=="dca" else 1))
                all_ok=True; fills={}
                for p in sorted(quotes):
                    try:
                        fills[p]=simulate(quotes[p],rules[p],"BUY",budget,dec(self.c.fee),dec(self.c.max_impact),now,self.c.max_age)
                    except Rejected:
                        all_ok=False
                if all_ok and sum((f.cost for f in fills.values()),D(0))<=cash:
                    for p,f in fills.items():
                        units[p]=units.get(p,D(0))+f.quantity;cash-=f.cost
                    step=due
            val=cash+sum((q*quotes[p].mark for p,q in units.items()),D(0))
            self.db.execute("INSERT OR REPLACE INTO benchmarks VALUES (?,?,?,?,?)",
                            (name,str(cash),json.dumps({p:str(q) for p,q in units.items()}),start,step))
            self.db.execute("INSERT OR REPLACE INTO benchmark_history VALUES (?,?,?)",(now,name,str(val)))

    def order(self,key,now,p,side,f,realized):
        self.db.execute("INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?)",
                        (key,now,p,side,str(f.quantity),str(f.gross),str(f.fee),str(f.mark),str(realized)))

    def report(self):
        rows = list(self.db.execute("SELECT * FROM equity ORDER BY ts"))
        orders = list(self.db.execute("SELECT * FROM orders ORDER BY ts"))
        eq = dec(rows[-1]["equity"]) if rows else dec(self.c.capital)
        peak, dd = dec(self.c.capital),D(0)
        for row in rows:
            v=dec(row["equity"]); peak=max(peak,v); dd=max(dd,1-v/peak)
        details={}
        for p,(qty,basis) in self.holdings().items():
            m=self.db.execute("SELECT * FROM marks WHERE pair=?",(p,)).fetchone()
            d={"quantity":str(qty),"basis":str(basis),"value":None,"below_minimum":None}
            if m:
                d["value"]=str(qty*dec(m["mark"]))
                d["ts"]=m["ts"]
                if m["min_cost"] is not None and m["min_qty"] is not None:
                    d["below_minimum"]=qty<dec(m["min_qty"]) or qty*dec(m["bid"])<dec(m["min_cost"])
            details[p]=d
        bench_rows=list(self.db.execute("SELECT * FROM benchmark_history ORDER BY ts DESC LIMIT 1500"))
        return {"mode":self.mode,"exchange":self.get("exchange") or "sin identificar",
                "position_details":details,"benchmark_history":[dict(r) for r in reversed(bench_rows)],"capital":self.c.capital,"equity":str(eq),"cash":self.get("cash"),
                "return_pct":float((eq/dec(self.c.capital)-1)*100),"max_drawdown_pct":float(dd*100),
                "fees":str(sum((dec(o["fee"]) for o in orders),D(0))),
                "spread_impact_cost":str(sum((abs(dec(o["gross"])-dec(o["qty"])*dec(o["mark"])) for o in orders),D(0))),
                "realized":str(sum((dec(o["realized"]) for o in orders),D(0))),
                "unrealized":str(eq-dec(self.c.capital)-sum((dec(o["realized"]) for o in orders),D(0))),
                "orders":len(orders),"halt":self.get("halt"),"halt_kind":self.halt_kind(),"positions":{p:str(q) for p,(q,_) in self.holdings().items()},
                "last_snapshot":rows[-1]["ts"] if rows else None,
                "history":[{"ts":r["ts"],"equity":float(dec(r["equity"]))} for r in rows[-500:]],
                "benchmarks":[dict(r) for r in self.db.execute("SELECT h.name,h.equity,b.step,b.start FROM benchmark_history h JOIN benchmarks b ON b.name=h.name WHERE h.ts=(SELECT max(ts) FROM benchmark_history)")],
                "decisions":[dict(r) for r in self.db.execute("SELECT * FROM decisions ORDER BY ts DESC,id LIMIT 50")]}
