"""Contexto público informativo: URLs fijas, GET, sin órdenes ni claves."""
import json
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from decimal import Decimal
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError
from concurrent.futures import ThreadPoolExecutor
from xml.etree import ElementTree as ET

ECB_NEWS="https://www.ecb.europa.eu/rss/press.html"
BTC_NEWS="https://api.github.com/repos/bitcoin/bitcoin/releases?per_page=5"
ECB_FX="https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml"
MEMPOOL="https://mempool.space/api/v1/fees/recommended"
ALLOWED={ECB_NEWS,BTC_NEWS,ECB_FX,MEMPOOL}
MAX_BYTES=1_000_000

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def download(url):
    if url not in ALLOWED:
        raise ValueError("Fuente no autorizada")
    req=Request(url,headers={"User-Agent":"OficinaAgentes/2.0 (contexto informativo)","Accept":"application/vnd.github+json" if url==BTC_NEWS else "application/xml, application/rss+xml, application/json, text/xml"})
    with build_opener(NoRedirect()).open(req,timeout=10) as r:
        raw=r.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:
        raise ValueError("Respuesta demasiado grande")
    return raw

def xml(raw):
    if b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
        raise ValueError("DTD/entidades no permitidas")
    return ET.fromstring(raw)

def iso(dt):
    return dt.astimezone(timezone.utc).isoformat()

def row(category,source,observed,timestamp,text,stale=False):
    return {"category":category,"source":source,"observed_at":iso(observed),
            "timestamp":iso(timestamp),"text":str(text)[:500],"stale":stale}

def news(raw,source,now):
    out=[]
    for item in xml(raw).findall(".//item"):
        title=(item.findtext("title") or "").strip()
        try:
            d=parsedate_to_datetime(item.findtext("pubDate") or "")
            if not d.tzinfo or d>now or not title:
                continue
        except (ValueError,TypeError):
            continue
        out.append(row("news",source,now,d,title,now-d>timedelta(days=14)))
    if not out:
        raise ValueError("Sin noticias fechadas")
    return sorted(out,key=lambda r:r["timestamp"],reverse=True)[:5]

def releases(raw,source,now):
    items=json.loads(raw)
    if not isinstance(items,list):
        raise ValueError("Formato de releases inválido")
    out=[]
    for item in items[:10]:
        if item.get("draft") or item.get("prerelease"):
            continue
        name=item.get("name")
        try:
            stamp=datetime.fromisoformat(item["published_at"].replace("Z","+00:00"))
            if not stamp.tzinfo or stamp>now or not isinstance(name,str) or not name.strip():
                continue
        except (ValueError,TypeError,KeyError,AttributeError):
            continue
        out.append(row("news",source,now,stamp,name,now-stamp>timedelta(days=14)))
    if not out:
        raise ValueError("Sin releases fechadas")
    return sorted(out,key=lambda r:r["timestamp"],reverse=True)[:5]


def fx(raw,source,now):
    # ECB XML publica el día de referencia, no la hora exacta.
    for node in xml(raw).iter():
        if "time" not in node.attrib:
            continue
        stamp=datetime.fromisoformat(node.attrib["time"]).replace(tzinfo=timezone.utc)
        if stamp>now:
            raise ValueError("Fecha futura")
        for child in node:
            if child.get("currency")=="USD":
                value=Decimal(child.attrib["rate"])
                if not value.is_finite() or value<=0:
                    raise ValueError("Tipo inválido")
                return [row("macro",source,now,stamp,f"BCE: 1 EUR = {value} USD; fecha de referencia {stamp.date()} (hora no publicada)",now-stamp>timedelta(days=5))]
    raise ValueError("Sin EUR/USD")

def fees(raw,source,now):
    data=json.loads(raw)
    val=[]
    for k in ("fastestFee","halfHourFee","hourFee","economyFee","minimumFee"):
        n=data[k]
        if isinstance(n,bool) or not isinstance(n,(float,int)) or not 0<=n<=100000:
            raise ValueError("Comisión on-chain inválida")
        val.append(f"{k}: {n} sat/vB")
    return [row("onchain",source,now,now,"Bitcoin: estimación de comisiones de red; "+", ".join(val))]

def collect(fetch=download,now=None):
    """Una fuente caída no impide otras. No reutiliza respuestas caducadas."""
    now=now or datetime.now(timezone.utc)
    sources=[(ECB_NEWS,news),(BTC_NEWS,releases),(ECB_FX,fx),(MEMPOOL,fees)]
    def one(spec):
        url,parse=spec
        try:
            return parse(fetch(url),url,now),{"source":url,"status":"ok"}
        except Exception as exc:
            return [],{"source":url,"status":"unavailable","error":type(exc).__name__,
                       **({"http_status":exc.code} if isinstance(exc,HTTPError) else {})}
    with ThreadPoolExecutor(max_workers=4) as exe:
        result=list(exe.map(one,sources))
    return {"observed_at":iso(now),"items":[r for rows,_ in result for r in rows],
            "sources":[s for _,s in result],"purpose":"INFORMATION_ONLY"}

if __name__=="__main__":
    result=collect()
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if any(s["status"]!="ok" for s in result["sources"]):
        raise SystemExit(2)
