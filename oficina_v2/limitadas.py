"""Órdenes limitadas FICTICIAS (solo maker) con ejecución parcial. No envía nada y no está conectado al motor.

Supuestos, elegidos para no favorecer a la estrategia:
- Solo se ejecuta si el precio ATRAVIESA el límite; tocarlo no basta (no se conoce la posición en la cola).
- Se ejecuta al precio límite, nunca mejor.
- Como mucho una fracción (`participacion`) del volumen de la barra, compartida entre todas las órdenes del par.
- Cuenta desde la primera hora completa posterior a colocarla y durante `horas` barras cerradas.
- Si falta una barra no se procesa nada: no se inventan ejecuciones.

Límites conocidos: con velas de 1 h no se sabe el orden de los precios dentro de la hora. Lo que pase en la hora incompleta
en que se coloca o se cancela una orden no se simula. No se comprueba el tamaño mínimo de variación del precio.
"""
import sqlite3
from dataclasses import dataclass

from .execution import Rejected
from .market import D, dec

HORA = 3600
VIVAS = "('OPEN','PARTIAL')"


@dataclass(frozen=True)
class Barra:
    opened: int
    open: D
    high: D
    low: D
    close: D
    volume: D

    def valida(self):
        return (self.opened % HORA == 0 and self.volume >= 0
                and 0 < self.low <= min(self.open, self.close) and max(self.open, self.close) <= self.high)


def completar(barras):
    """Horas interiores sin vela = nadie operó: volumen 0. No añade nada después de la última barra recibida."""
    out = []
    for b in sorted(barras, key=lambda b: b.opened):
        while out and b.opened - out[-1].opened > HORA:
            c = out[-1].close
            out.append(Barra(out[-1].opened + HORA, c, c, c, c, D(0)))
        out.append(b)
    return out


def _leer(filas, now, escala, volumen):
    barras = [Barra(int(f[0]) // escala, *(dec(x) for x in f[1:5]), dec(f[volumen])) for f in filas]
    return completar(b for b in barras if b.opened + HORA <= now)


def barras_kraken(api, pair, now):
    datos = api.get("OHLC", pair=pair, interval=60)
    return _leer(next(v for k, v in datos.items() if k != "last"), now, 1, 6)


def barras_bitvavo(api, pair, now, n=200):
    return _leer(api.get(f"{api.mercado(pair)}/candles", interval="1h", limit=n), now, 1000, 5)


class LibroLimitadas:
    """Contabilidad propia en su propia base: no comparte saldo con `engine.Engine`."""

    def __init__(self, ruta, capital, fee, participacion="0.05", max_age=30):
        self.fee, self.part, self.max_age = dec(fee), dec(participacion), max_age
        if not (dec(capital) > 0 and 0 <= self.fee < 1 and 0 < self.part <= 1 and 0 < max_age <= 120):
            raise ValueError("Configuración fuera de límites")
        self.db = sqlite3.connect(ruta, timeout=15)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS estado (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS posiciones (pair TEXT PRIMARY KEY, qty TEXT, basis TEXT);
        CREATE TABLE IF NOT EXISTS ordenes (n INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT UNIQUE, pair TEXT, side TEXT,
          qty TEXT, price TEXT, created REAL, horas INTEGER, siguiente INTEGER, expires INTEGER, filled TEXT,
          status TEXT, reason TEXT);
        CREATE TABLE IF NOT EXISTS ejecuciones (orden TEXT, bar INTEGER, pair TEXT, side TEXT, qty TEXT, price TEXT,
          fee TEXT, realized TEXT, PRIMARY KEY (orden, bar));
        """)
        config = f"{dec(capital)}|{self.fee}|{self.part}|{max_age}"
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if self._get("config") is None:
                for k, v in {"config": config, "efectivo": str(dec(capital)), "stop": ""}.items():
                    self._put(k, v)
        if self._get("config") != config:
            self.db.close()
            raise ValueError("No se puede cambiar la configuración; usa una base nueva")

    def cerrar(self):
        self.db.close()

    def _get(self, k):
        f = self.db.execute("SELECT value FROM estado WHERE key=?", (k,)).fetchone()
        return f[0] if f else None

    def _put(self, k, v):
        self.db.execute("INSERT OR REPLACE INTO estado VALUES (?,?)", (k, str(v)))

    def efectivo(self):
        return dec(self._get("efectivo"))

    def posiciones(self):
        return {f["pair"]: (dec(f["qty"]), dec(f["basis"])) for f in self.db.execute("SELECT * FROM posiciones")}

    def orden(self, id):
        f = self.db.execute("SELECT * FROM ordenes WHERE id=?", (id,)).fetchone()
        return dict(f) if f else None

    def _vivas(self, pair=None):
        return [o for o in self.db.execute(f"SELECT * FROM ordenes WHERE status IN {VIVAS} ORDER BY n")
                if pair in (None, o["pair"])]

    def disponible(self):
        """Efectivo menos lo reservado (con comisión) por las compras pendientes."""
        return self.efectivo() - sum(((dec(o["qty"]) - dec(o["filled"])) * dec(o["price"]) * (1 + self.fee)
                                      for o in self._vivas() if o["side"] == "BUY"), D(0))

    def _unidades_libres(self, pair):
        return self.posiciones().get(pair, (D(0), D(0)))[0] - sum(
            (dec(o["qty"]) - dec(o["filled"]) for o in self._vivas(pair) if o["side"] == "SELL"), D(0))

    def poner(self, id, pair, side, qty, price, quote, rules, now, horas):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            previa = self.orden(id)
            if previa:
                if (previa["pair"], previa["side"], dec(previa["qty"]), dec(previa["price"]), previa["horas"]) != (pair, side, qty, price, horas):
                    raise Rejected("identificador ya usado con otro contenido")
                return
            if self._get("stop"):
                raise Rejected(self._get("stop"))
            if side not in ("BUY", "SELL") or qty <= 0 or price <= 0 or not isinstance(horas, int) or horas < 1:
                raise Rejected("orden inválida")
            if quote.pair != pair or not quote.valid(now, self.max_age):
                raise Rejected("cotización inválida o caducada")
            if rules.floor(qty) != qty:
                raise Rejected("precisión de cantidad no admitida")
            if qty < rules.min_qty or qty * price < rules.min_cost:
                raise Rejected("orden inferior al mínimo")
            if (side == "BUY" and price >= quote.asks[0][0]) or (side == "SELL" and price <= quote.bids[0][0]):
                raise Rejected("cruza el libro: no sería una orden maker")
            if side == "BUY" and qty * price * (1 + self.fee) > self.disponible():
                raise Rejected("efectivo disponible insuficiente")
            if side == "SELL" and qty > self._unidades_libres(pair):
                raise Rejected("unidades disponibles insuficientes")
            activa = -int(-now // HORA) * HORA                       # primera hora completa
            self.db.execute("INSERT INTO ordenes (id,pair,side,qty,price,created,horas,siguiente,expires,filled,status,reason) "
                            "VALUES (?,?,?,?,?,?,?,?,?,'0','OPEN','')",
                            (id, pair, side, str(qty), str(price), now, horas, activa, activa + horas * HORA))

    def procesar(self, pair, barras, rules, now):
        """Aplica las barras cerradas que falten. Repetir la llamada no duplica nada."""
        por_t = {}
        for b in barras:
            if not b.valida() or por_t.get(b.opened, b) != b:
                raise Rejected("barra inválida")
            por_t[b.opened] = b
        cerradas = int(now // HORA) * HORA                           # fin de la última barra cerrada
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            vivas = self._vivas(pair)
            if not vivas:
                return
            hasta = min(cerradas, max(o["expires"] for o in vivas))
            for t in range(min(o["siguiente"] for o in vivas), hasta, HORA):
                activas = [o for o in self._vivas(pair) if o["siguiente"] <= t < o["expires"]]
                if not activas:
                    continue
                if t not in por_t:
                    raise Rejected("faltan barras; no se simula ninguna ejecución")
                b = por_t[t]
                usado = sum((dec(f["qty"]) for f in self.db.execute(
                    "SELECT qty FROM ejecuciones WHERE pair=? AND bar=?", (pair, t))), D(0))
                libre = b.volume * self.part - usado
                for o in activas:
                    libre -= self._ejecutar(o, b, libre, rules)
                    self.db.execute("UPDATE ordenes SET siguiente=? WHERE id=?", (t + HORA, o["id"]))
            self.db.execute(f"UPDATE ordenes SET status='EXPIRED', reason='caducada' WHERE pair=? AND status IN {VIVAS} AND expires<=?",
                            (pair, cerradas))
            if self.efectivo() < 0:
                raise RuntimeError("saldo negativo: rollback")

    def _ejecutar(self, o, b, libre, rules):
        precio, total, hecho = dec(o["price"]), dec(o["qty"]), dec(o["filled"])
        if not (b.low < precio if o["side"] == "BUY" else b.high > precio):
            return D(0)
        q = rules.floor(max(D(0), min(total - hecho, libre)))
        if q <= 0:
            return D(0)
        importe, comision = q * precio, q * precio * self.fee
        tengo, coste = self.posiciones().get(o["pair"], (D(0), D(0)))
        if o["side"] == "BUY":
            realizado, neto = D(0), -importe - comision
            tengo, coste = tengo + q, coste + importe + comision
        else:
            parte = coste if q == tengo else coste * q / tengo
            neto = importe - comision
            realizado = neto - parte
            tengo, coste = tengo - q, coste - parte
        self._put("efectivo", self.efectivo() + neto)
        if tengo:
            self.db.execute("INSERT OR REPLACE INTO posiciones VALUES (?,?,?)", (o["pair"], str(tengo), str(coste)))
        else:
            self.db.execute("DELETE FROM posiciones WHERE pair=?", (o["pair"],))
        self.db.execute("INSERT INTO ejecuciones VALUES (?,?,?,?,?,?,?,?)",
                        (o["id"], b.opened, o["pair"], o["side"], str(q), str(precio), str(comision), str(realizado)))
        self.db.execute("UPDATE ordenes SET filled=?, status=? WHERE id=?",
                        (str(hecho + q), "FILLED" if hecho + q == total else "PARTIAL", o["id"]))
        return q

    def cancelar(self, id, motivo):
        """Llama antes a `procesar`: una ejecución ya ocurrida no se borra cancelando."""
        with self.db:
            self.db.execute(f"UPDATE ordenes SET status='CANCELLED', reason=? WHERE id=? AND status IN {VIVAS}", (motivo, id))

    def parar(self, motivo):
        """STOP persistente: cancela todo lo pendiente y no admite órdenes nuevas. No vende posiciones."""
        with self.db:
            self._put("stop", motivo or "STOP")
            self.db.execute(f"UPDATE ordenes SET status='CANCELLED', reason=? WHERE status IN {VIVAS}", (motivo or "STOP",))

    def no_vendibles(self, rules, quotes):
        """Posiciones por debajo del mínimo del exchange (p. ej. tras una ejecución parcial)."""
        return [p for p, (q, _) in self.posiciones().items()
                if rules[p].floor(q) < rules[p].min_qty or rules[p].floor(q) * quotes[p].bids[0][0] < rules[p].min_cost]

    def informe(self):
        fills = [dict(f) for f in self.db.execute("SELECT * FROM ejecuciones ORDER BY bar, rowid")]
        return {"efectivo": str(self.efectivo()), "disponible": str(self.disponible()), "stop": self._get("stop"),
                "posiciones": {p: str(q) for p, (q, _) in self.posiciones().items()},
                "comisiones": str(sum((dec(f["fee"]) for f in fills), D(0))),
                "realizado": str(sum((dec(f["realized"]) for f in fills), D(0))),
                "ordenes": [dict(o) for o in self.db.execute("SELECT * FROM ordenes ORDER BY n")], "ejecuciones": fills}
