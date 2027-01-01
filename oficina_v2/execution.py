"""Modelo de ejecución simulado: libro, comisión, mínimo y precisión."""
from dataclasses import dataclass
from decimal import Decimal
from .market import D


class Rejected(ValueError):
    pass


@dataclass(frozen=True)
class Fill:
    quantity: D
    gross: D
    fee: D
    mark: D

    @property
    def cost(self):
        return self.gross + self.fee

    @property
    def proceeds(self):
        return self.gross - self.fee

    @property
    def price(self):
        return self.gross / self.quantity


def simulate(quote, rules, side, amount, fee, max_impact, now, max_age=30):
    """Compra por presupuesto total o venta por unidades. No envia nada."""
    if not quote.valid(now, max_age):
        raise Rejected("cotización inválida o caducada")
    if side not in ("BUY", "SELL") or amount <= 0 or not 0 <= fee < 1:
        raise Rejected("orden inválida")
    if rules.min_qty <= 0 or rules.min_cost <= 0:
        raise Rejected("mínimos inválidos")
    levels = quote.asks if side == "BUY" else quote.bids
    if side == "BUY":
        # Convertir presupuesto en unidades, recorriendo profundidad real.
        remaining, qty = amount / (1 + fee), D(0)
        for price, available in levels:
            take = min(available, remaining / price)
            qty += take
            remaining -= take * price
            if remaining <= D("0.000000000001"):
                break
        if remaining > D("0.000000000001"):
            raise Rejected("liquidez insuficiente")
        qty = rules.floor(qty)
    else:
        qty = rules.floor(amount)
    if qty < rules.min_qty:
        raise Rejected("cantidad inferior al mínimo")
    pending, gross = qty, D(0)
    for price, available in levels:
        take = min(available, pending)
        gross += take * price
        pending -= take
        if pending == 0:
            break
    if pending > 0:
        raise Rejected("liquidez insuficiente")
    if gross < rules.min_cost:
        raise Rejected("importe inferior al mínimo")
    fill = Fill(qty, gross, gross * fee, quote.mark)
    impact = abs(fill.price / quote.mark - 1)
    if impact > max_impact:
        raise Rejected("spread/impacto excesivo")
    if side == "BUY" and fill.cost > amount:
        raise Rejected("presupuesto insuficiente")
    return fill
