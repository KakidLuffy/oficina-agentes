import json
import tempfile
import unittest
from datetime import datetime,timezone
from pathlib import Path
from unittest.mock import patch
from oficina_v2.market import D, Candle
from oficina_v2.research import circular_controls, rotation_orders, score, research
from oficina_v2.public_context import collect,ECB_NEWS,BTC_NEWS,ECB_FX,MEMPOOL,xml,download
from oficina_v2.alerts import alerts
from oficina_v2.engine import Engine,Config
from oficina_v2.__main__ import demo_data,main
from oficina_v2.dashboard import render

class Circular(unittest.TestCase):
    def test_equal_trade_count_and_exposure(self):
        w=[D(0)]*4+[D(".25")]*3+[D(0)]*7+[D(".25")]*6+[D(0)]*3
        controls=list(circular_controls(w,50,12))
        self.assertTrue(controls)
        bars=[Candle(i*3600,D(100+i),D(100+i)) for i in range(len(w))]
        for x in controls:
            self.assertEqual(sum(w),sum(x))
            self.assertEqual(rotation_orders(w),rotation_orders(x))
            self.assertEqual(score(bars,w)["orders"],score(bars,x)["orders"])
    def test_constant_ties_not_positive(self):
        bars=[Candle(i*3600,D(100),D(100)) for i in range(300)]
        r=research(bars,trials=12)
        self.assertEqual(r["placebo_percentile"],0)
        self.assertEqual(r["placebo_method"],"circular_equal_orders_v2")
    def test_repeatable(self):
        w=[D(0),D(1),D(1),D(0),D(0)]
        self.assertEqual(list(circular_controls(w,2,1)),list(circular_controls(w,2,1)))

class Context(unittest.TestCase):
    def test_all_sources(self):
        now=datetime(2027,1,1,12,tzinfo=timezone.utc)
        news=b"<rss><channel><item><title>A &amp; B</title><pubDate>Thu, 31 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>"
        fx=b'<Envelope><Cube><Cube time="2026-12-31"><Cube currency="USD" rate="1.20"/></Cube></Cube></Envelope>'
        fee=json.dumps(dict(fastestFee=4,halfHourFee=3,hourFee=2,economyFee=1,minimumFee=1)).encode()
        release=b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Bitcoin Core 1.0</title><published>2026-12-31T10:00:00Z</published></entry></feed>'
        r=collect(lambda u:{ECB_NEWS:news,BTC_NEWS:release,ECB_FX:fx,MEMPOOL:fee}[u],now)
        self.assertEqual({i["category"] for i in r["items"]},{"news","macro","onchain"})
        self.assertEqual(r["purpose"],"INFORMATION_ONLY")
        self.assertTrue(all(s["status"]=="ok" for s in r["sources"]))
    def test_sources_fail_closed(self):
        def bad(url):return b"garbage"
        r=collect(bad,datetime(2027,1,1,tzinfo=timezone.utc))
        self.assertEqual(r["items"],[])
        self.assertTrue(all(s["status"]=="unavailable" for s in r["sources"]))
    def test_xml_and_url(self):
        with self.assertRaises(ValueError):xml(b'<!DOCTYPE test><test/>')
        with self.assertRaises(ValueError):download("http://127.0.0.1/")
    def test_future_and_old_news(self):
        now=datetime(2027,1,1,12,tzinfo=timezone.utc)
        raw=b"<rss><channel><item><title>Future</title><pubDate>Tue, 05 Jan 2027 10:00:00 GMT</pubDate></item><item><title>Old</title><pubDate>Thu, 01 Jan 2026 10:00:00 GMT</pubDate></item></channel></rss>"
        r=collect(lambda u:raw,now)
        self.assertEqual(len(r["items"]),2)
        self.assertTrue(all(x["stale"] for x in r["items"]))

class Integration(unittest.TestCase):
    def test_exchange_identity_and_details(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"db";now=1800000100
            e=Engine(p,Config(),"demo",exchange="demo")
            e.step(*demo_data(now),now)
            report=e.report()
            self.assertTrue(report["position_details"])
            self.assertTrue(report["benchmark_history"])
            self.assertEqual(report["exchange"],"demo")
            e.db.close()
            with self.assertRaises(ValueError):Engine(p,Config(),"demo",exchange="bitvavo")
    def test_report_alerts_and_escaping(self):
        r={"positions":{"XBTEUR":"1"},"halt_kind":"STOP","halt":"stop","last_snapshot":0,
           "position_details":{"XBTEUR":{"below_minimum":True}},
           "decisions":[{"side":"SELL","status":"REJECTED","pair":"XBTEUR"}]}
        a=alerts(r,10000)
        self.assertEqual({x["code"] for x in a},{"risk","stale","minimum:XBTEUR","trapped:XBTEUR"})
    def test_paper_blocked_even_after_gate(self):
        with patch("sys.argv",["oficina_v2","--mode","paper","--approval","dummy"]),patch("time.time",return_value=1900000000):
            with self.assertRaises(SystemExit) as cm:main()
            self.assertEqual(cm.exception.code,2)

if __name__=="__main__":unittest.main()

class Hypotheses(unittest.TestCase):
    def test_future_and_no_overlap(self):
        from oficina_v2.hypotheses import register
        now=datetime(2027,1,1,tzinfo=timezone.utc)
        d={"id":"long-only","question":"q","rules":"r","metrics":"m","benchmark":"cash","data_source":"public","holdout_start":"2027-02-01T00:00:00Z","holdout_end":"2027-03-01T00:00:00Z","approved_by":"reviewer","short_term_technical":False}
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"test.db"
            self.assertEqual(register(p,d,now)["status"],"REGISTERED_ONLY")
            with self.assertRaises(ValueError):register(p,dict(d,id="second"),now)
            with self.assertRaises(ValueError):register(p,dict(d,id="regime-consensus-v1"),now)
            with self.assertRaises(ValueError):register(p,dict(d,id="technical",short_term_technical=True),now)
    def test_direct_engine_paper_block(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError):Engine(Path(td)/"paper",Config(),"paper")
