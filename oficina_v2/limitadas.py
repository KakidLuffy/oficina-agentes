"""Órdenes limitadas FICTICIAS (solo maker) con ejecución parcial. No envía nada y no está conectado al motor.

Supuestos, elegidos para no favorecer a la estrategia:
- Solo se ejecuta si el precio ATRAVIESA el límite; tocarlo no basta (no se conoce la posición en la cola).
- Se ejecuta al precio límite, nunca mejor.
- Como mucho una fracción (`participacion`) del volumen de la barra, compartida entre todas las órdenes del par.
- Modelo `rango` (por defecto): solo cuenta la parte del rango de la barra que queda más allá del límite, como si el
  volumen se repartiera por igual entre mínimo y máximo. Modelo `total`: cuenta todo el volumen (optimista; para comparar).
- El precio debe ser múltiplo del escalón del exchange; si no se conoce, la orden se rechaza.
- Cancelar o parar no borra lo que ya había ocurrido: las barras cerradas antes se concilian al llamar a `procesar`.
- Cuenta desde la primera hora completa posterior a colocarla y durante `horas` barras cerradas.
- Si falta una barra no se procesa nada: no se inventan ejecuciones. Los lectores rellenan las horas interiores sin vela
  con volumen 0; es una IMPUTACIÓN (no distingue «nadie operó» de «faltan datos») y el informe lista las que afectaron.

Límites conocidos: con velas de 1 h no se sabe el orden de los precios dentro de la hora. Lo que pase en la hora incompleta
en que se coloca o se cancela una orden no se simula. El reparto uniforme del volumen es un supuesto, no un dato, y no se
conoce la cola del libro. La comisión maker es un parámetro sin verificar: las API públicas no la dan.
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
    imputada: bool = False                    # hora sin vela rellenada por `completar`

    def valida(self):
        return (self.opened % HORA == 0 and self.volume >= 0
                and 0 < self.low <= min(self.open, self.close) and max(self.open, self.close) <= self.high)


def completar(barras):
    """Horas interiores sin vela: volumen 0 y marcadas como imputadas. No añade nada después de la última barra recibida."""
    out = []
    for b in sorted(barras, key=lambda b: b.opened):
        while out and b.opened - out[-1].opened > HORA:
            c = out[-1].close
            out.append(Barra(out[-1].opened + HORA, c, c, c, c, D(0), True))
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

    def __init__(self, ruta, capital, fee, participacion="0.05", max_age=30, modelo="rango"):
        self.capital, self.fee, self.part, self.max_age, self.modelo = dec(capital), dec(fee), dec(participacion), max_age, modelo
        if not (dec(capital) > 0 and 0 <= self.fee < 1 and 0 < self.part <= 1 and 0 < max_age <= 120
                and modelo in ("rango", "total")):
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
        CREATE TABLE IF NOT EXISTS cortes (orden TEXT PRIMARY KEY);
        CREATE TABLE IF NOT EXISTS imputadas (pair TEXT, bar INTEGER, PRIMARY KEY (pair, bar));
        """)
        config = f"{dec(capital)}|{self.fee}|{self.part}|{max_age}|{modelo}"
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
            if rules.tick is None or rules.tick <= 0 or price % rules.tick:
                raise Rejected("precio fuera del escalón del exchange, o escalón desconocido")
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
                if b.imputada:
                    self.db.execute("INSERT OR IGNORE INTO imputadas VALUES (?,?)", (pair, t))
                for o in activas:
                    usado += self._ejecutar(o, b, usado, rules)
                    self.db.execute("UPDATE ordenes SET siguiente=? WHERE id=?", (t + HORA, o["id"]))
            self.db.execute("UPDATE ordenes SET status=CASE reason WHEN '' THEN 'EXPIRED' ELSE 'CANCELLED' END, "
                            f"reason=CASE reason WHEN '' THEN 'caducada' ELSE reason END WHERE pair=? AND status IN {VIVAS} AND expires<=?",
                            (pair, cerradas))
            if self.efectivo() < 0:
                raise RuntimeError("saldo negativo: rollback")

    def _ejecutar(self, o, b, usado, rules):
        precio, total, hecho = dec(o["price"]), dec(o["qty"]), dec(o["filled"])
        if not (b.low < precio if o["side"] == "BUY" else b.high > precio):
            return D(0)
        parte = D(1)
        if self.modelo == "rango" and b.high > b.low:                # fracción del rango más allá del límite
            parte = min(D(1), (precio - b.low if o["side"] == "BUY" else b.high - precio) / (b.high - b.low))
        q = rules.floor(max(D(0), min(total - hecho, b.volume * self.part * parte - usado)))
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

    def _cortar(self, o, motivo, now):
        """La orden deja de estar activa en la última hora cerrada. Si quedan barras anteriores sin procesar, sigue viva
        (y con su reserva) hasta que `procesar` las concilie."""
        corte = int(now // HORA) * HORA
        if corte <= o["siguiente"]:
            self.db.execute("UPDATE ordenes SET status='CANCELLED', reason=? WHERE id=?", (o["reason"] or motivo, o["id"]))
            return
        self.db.execute("INSERT OR IGNORE INTO cortes VALUES (?)", (o["id"],))   # quedan barras por conciliar
        if corte < o["expires"]:
            self.db.execute("UPDATE ordenes SET expires=?, reason=? WHERE id=?", (corte, motivo, o["id"]))
        # Si ya había caducado, la cancelación llega tarde: se concilia como caducada.

    def cancelar(self, id, motivo, now):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            for o in self._vivas():
                if o["id"] == id:
                    self._cortar(o, motivo or "cancelada", now)

    def parar(self, motivo, now):
        """STOP persistente: no admite órdenes nuevas y corta todo lo pendiente. No vende posiciones."""
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            self._put("stop", motivo or "STOP")
            for o in self._vivas():
                self._cortar(o, motivo or "STOP", now)

    def conciliar(self):
        """Rehace efectivo, posiciones y cantidades desde las ejecuciones. Devuelve las discrepancias (vacío = cuadra)."""
        tol, efectivo, pos, hechas, mal = D("1e-12"), self.capital, {}, {}, []
        for f in self.db.execute("SELECT * FROM ejecuciones ORDER BY rowid"):
            q, importe, comision = dec(f["qty"]), dec(f["qty"]) * dec(f["price"]), dec(f["fee"])
            tengo, coste = pos.get(f["pair"], (D(0), D(0)))
            if f["side"] == "BUY":
                efectivo -= importe + comision
                pos[f["pair"]] = (tengo + q, coste + importe + comision)
            else:
                efectivo += importe - comision
                pos[f["pair"]] = (tengo - q, coste - (coste * q / tengo if tengo else 0))
            hechas[f["orden"]] = hechas.get(f["orden"], D(0)) + q
        if abs(efectivo - self.efectivo()) > tol:
            mal.append(f"efectivo: libro {self.efectivo()}, ejecuciones {efectivo}")
        reales = self.posiciones()
        for p in sorted(set(pos) | set(reales)):
            a, b = reales.get(p, (D(0), D(0))), pos.get(p, (D(0), D(0)))
            if any(abs(x - y) > tol for x, y in zip(a, b)):
                mal.append(f"posición {p}: libro {a}, ejecuciones {b}")
        for o in self.db.execute("SELECT * FROM ordenes ORDER BY n"):
            if dec(o["filled"]) != hechas.get(o["id"], D(0)) or dec(o["filled"]) > dec(o["qty"]):
                mal.append(f"orden {o['id']}: libro {o['filled']}, ejecuciones {hechas.get(o['id'], D(0))}")
        return mal

    def no_vendibles(self, rules, quotes):
        """Posiciones por debajo del mínimo del exchange (p. ej. tras una ejecución parcial)."""
        return [p for p, (q, _) in self.posiciones().items()
                if rules[p].floor(q) < rules[p].min_qty or rules[p].floor(q) * quotes[p].bids[0][0] < rules[p].min_cost]

    def informe(self):
        fills = [dict(f) for f in self.db.execute("SELECT * FROM ejecuciones ORDER BY bar, rowid")]
        return {"efectivo": str(self.efectivo()), "disponible": str(self.disponible()), "stop": self._get("stop"),
                "supuestos": {"comision": str(self.fee), "comision_verificada": False, "participacion": str(self.part),
                              "modelo": self.modelo},
                "sin_conciliar": [o["id"] for o in self._vivas() if self._get("stop")
                                  or self.db.execute("SELECT 1 FROM cortes WHERE orden=?", (o["id"],)).fetchone()],
                "barras_imputadas": [dict(f) for f in self.db.execute("SELECT * FROM imputadas ORDER BY bar, pair")],
                "posiciones": {p: str(q) for p, (q, _) in self.posiciones().items()},
                "comisiones": str(sum((dec(f["fee"]) for f in fills), D(0))),
                "realizado": str(sum((dec(f["realized"]) for f in fills), D(0))),
                "ordenes": [dict(o) for o in self.db.execute("SELECT * FROM ordenes ORDER BY n")], "ejecuciones": fills}
