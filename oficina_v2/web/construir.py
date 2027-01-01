"""Une plantilla, estilo y código en un único index.html autónomo: python -m oficina_v2.web.construir

La política de seguridad (CSP) solo permite ESE código y conexiones a los dos WebSocket públicos.
"""
import base64
import hashlib
from decimal import Decimal
from pathlib import Path

from ..engine import Config

AQUI = Path(__file__).resolve().parent
CONEXIONES = "wss://ws.kraken.com wss://ws.bitvavo.com"


def huella(texto):
    return "'sha256-" + base64.b64encode(hashlib.sha256(texto.encode("utf-8")).digest()).decode() + "'"


def pct(x):
    return f"{(Decimal(x) * 100).normalize():f}".replace(".", ",")


def construir():
    leer = lambda n: (AQUI / n).read_text(encoding="utf-8")
    css, js, c = leer("estilo.css"), leer("vivo.js"), Config()
    csp = (f"default-src 'none'; script-src {huella(js)}; style-src {huella(css)}; "
           f"connect-src {CONEXIONES}; base-uri 'none'; form-action 'none'")
    html = leer("plantilla.html")
    for k, v in {"CAPITAL": c.capital, "TICKET": c.ticket, "ACTIVO": pct(c.max_asset), "TOTAL": pct(c.max_total),
                 "DIA": pct(c.max_daily_loss), "CAIDA": pct(c.max_drawdown), "COMISION": pct(c.fee),
                 "CSP": csp, "CSS": css, "JS": js}.items():
        html = html.replace(f"@@{k}@@", v)
    return html


if __name__ == "__main__":
    (AQUI / "index.html").write_text(construir(), encoding="utf-8")
    print("index.html generado")
