import json
import tempfile
import unittest
from pathlib import Path
from dataclasses import replace
from oficina_v2.market import D, Quote, Rules, Candle
from oficina_v2.execution import simulate, Rejected
from oficina_v2.engine import Engine, Config
from oficina_v2.__main__ import demo_data
from oficina_v2.research import research, score
from oficina_v2.dashboard import render
from oficina_v2.advisor import context

NOW=1800000100
PAIR="XBTEUR"

class Exec(unittest.TestCase):
    def setUp(self):
        self.q=Quote(PAIR,NOW,((D(99),D(10)),),((D(101),D(10)),))
        self.r=Rules(D(".01"),D(5),3)
    def fill(self,amount=D(10),q=None,side="BUY",max_impact=D(".02")):
        return simulate(q or self.q,self.r,side,amount,D(".008"),max_impact,NOW)
    def test_budget_and_precision(self):
        f=self.fill();self.assertLessEqual(f.cost,D(10));self.assertEqual(f.quantity,self.r.floor(f.quantity))
        self.assertEqual(f.fee,f.gross*D(".008"))
    def test_minimum(self):
        with self.assertRaises(Rejected):self.fill(D(1))
    def test_sell_minimum(self):
        with self.assertRaises(Rejected):self.fill(D(".01"),side="SELL")
    def test_stale(self):
        with self.assertRaises(Rejected):self.fill(q=replace(self.q,observed=NOW-31))
    def test_crossed(self):
        with self.assertRaises(Rejected):self.fill(q=replace(self.q,bids=((D(102),D(10)),)))
    def test_depth(self):
        with self.assertRaises(Rejected):self.fill(q=replace(self.q,asks=((D(101),D(".01")),)))
    def test_multi_level(self):
        q=replace(self.q,asks=((D(101),D(".02")),(D(102),D(10))))
        f=self.fill(q=q);self.assertGreater(f.price,D(101));self.assertLess(f.price,D(102))
    def test_impact(self):
        with self.assertRaises(Rejected):self.fill(max_impact=D(".001"))
    def test_sell(self):
        f=self.fill(D(".1"),side="SELL");self.assertEqual(f.proceeds,D("9.8208"))

class Ledger(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"test.sqlite"
        self.e=Engine(self.path,Config(),"demo")
    def tearDown(self):
        self.e.db.close();self.tmp.cleanup()
    def step(self,now=NOW,bearish=False):
        self.e.step(*demo_data(now,bearish),now)
    def test_round_and_idempotency(self):
        self.step();self.assertEqual(self.e.report()["orders"],2)
        self.step(NOW+1);self.assertEqual(self.e.report()["orders"],2)
    def test_late_no_replay(self):
        self.step();self.step(NOW+3600*10,True)
        self.assertEqual(self.e.report()["orders"],4)
        candles=[r[0] for r in self.e.db.execute("SELECT DISTINCT candle FROM decisions ORDER BY candle")]
        self.assertEqual(len(candles),2);self.assertEqual(candles[1]-candles[0],36000)
    def test_shadow(self):
        with tempfile.TemporaryDirectory() as td:
            e=Engine(Path(td)/"s.sqlite",Config(),"shadow")
            e.step(*demo_data(NOW),NOW)
            self.assertEqual(e.report()["orders"],0)
            self.assertEqual({d["status"] for d in e.report()["decisions"]},{"SHADOW"})
            e.db.close()
    def test_bad_data(self):
        candles,quotes,rules=demo_data(NOW);quotes.pop(PAIR)
        self.e.step(candles,quotes,rules,NOW)
        self.assertEqual(self.e.report()["orders"],0)
        self.assertEqual(self.e.report()["decisions"][0]["status"],"REJECTED")
    def test_open_candle(self):
        candles,quotes,rules=demo_data(NOW)
        candles[PAIR][-1]=replace(candles[PAIR][-1],opened=int(NOW)//3600*3600)
        self.e.step(candles,quotes,rules,NOW);self.assertEqual(self.e.report()["orders"],0)
    def test_stop_persistent(self):
        self.e.stop("test")
        self.step();self.assertEqual(self.e.report()["orders"],0)
        e2=Engine(self.path,Config(),"demo")
        self.assertEqual(e2.get("halt"),"test");e2.db.close()
    def test_config_immutable(self):
        with self.assertRaises(ValueError):Engine(self.path,replace(Config(),fee=".01"),"demo")
        with self.assertRaises(ValueError):Engine(self.path,Config(),"shadow")
    def test_drawdown(self):
        self.step()
        now=NOW+3600;c,q,r=demo_data(now)
        q={p:replace(v,bids=((v.mark*D(".1"),D(1000)),),asks=((v.mark*D(".101"),D(1000)),)) for p,v in q.items()}
        self.e.step(c,q,r,now)
        self.assertTrue(self.e.report()["halt"]);self.assertEqual(self.e.report()["orders"],2)
    def test_daily_veto(self):
        self.e.put("daily",str(NOW//86400));self.e.put("daily_equity","100");self.e.db.commit()
        self.step();self.assertEqual(self.e.report()["orders"],0)
    def test_portfolio_limit(self):
        with tempfile.TemporaryDirectory() as td:
            cfg=replace(Config(),max_asset=".15",max_total=".15")
            e=Engine(Path(td)/"r.sqlite",cfg,"demo");e.step(*demo_data(NOW),NOW)
            self.assertEqual(e.report()["orders"],1);e.db.close()
    def test_reconcile(self):
        self.step();r=self.e.report()
        self.assertEqual(D(r["cash"])+sum((D(q)*demo_data(NOW)[1][p].mark for p,q in r["positions"].items()),D(0)),D(r["equity"]))
        self.assertEqual(D(r["realized"])+D(r["unrealized"]),D(r["equity"])-D(r["capital"]))
    def test_benchmarks_synced_and_idempotent(self):
        self.step();a=self.e.report()["benchmarks"]
        self.assertEqual(len(a),3)
        self.assertEqual({b["name"]:b["step"] for b in a},{"cash":0,"buy_hold":1,"dca":0})
        self.step(NOW+1);b=self.e.report()["benchmarks"]
        self.assertEqual(a,b)
        self.step(NOW+7*86400)
        self.assertEqual({b["name"]:b["step"] for b in self.e.report()["benchmarks"]},{"cash":0,"buy_hold":1,"dca":2})
    def test_dashboard_escaping(self):
        self.e.stop("<script>alert(1)</script>")
        render(self.e.report(),Path(self.tmp.name)/"out.html")
        content=(Path(self.tmp.name)/"out.html").read_text()
        self.assertNotIn("<script>",content);self.assertIn("&lt;script&gt;",content)

class Research(unittest.TestCase):
    def test_next_open_and_costs(self):
        bars=[Candle(0,D(100),D(100)),Candle(3600,D(110),D(110))]
        self.assertLess(score(bars,[D(0),D(".25")])["return_pct"],0)
    def test_research_reproducibility(self):
        bars=[Candle(i*3600,D(100+i)/2,D(100+i)/2) for i in range(300)]
        a=research(bars,trials=12);b=research(bars,trials=12)
        self.assertEqual(a,b);self.assertEqual(a["status"],"RESEARCH_ONLY")
    def test_context_schema(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"context.json";p.write_text(json.dumps([{"text":"no source"}]))
            with self.assertRaises(ValueError):context(p)

if __name__=="__main__":unittest.main()
