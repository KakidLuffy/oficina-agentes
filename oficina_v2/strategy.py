"""Estrategias transparentes. Son hipótesis, no recomendaciones de inversión."""
from .market import D

def mean(xs):
    return sum(xs) / len(xs)

def analyse(candles):
    closes = [c.close for c in candles]
    if len(closes) < 121:
        raise ValueError("Datos insuficientes")
    fast, slow = mean(closes[-20:]), mean(closes[-120:])
    trend = fast / slow - 1
    momentum = closes[-1] / closes[-25] - 1
    volatility = mean([abs(b/a-1) for a,b in zip(closes[-25:-1], closes[-24:])])
    regime = ("volatilidad alta" if volatility > D(".015") else
              "lateral" if abs(trend) < D(".015") else
              "alcista" if trend > 0 else "bajista")
    votes = {"tendencia": 1 if trend > 0 else -1, "momentum": 1 if momentum > 0 else -1}
    side = "HOLD"
    if regime == "alcista" and all(v > 0 for v in votes.values()):
        side = "BUY"
    elif regime == "bajista" or all(v < 0 for v in votes.values()):
        side = "SELL"
    return {"regime": regime, "votes": votes, "side": side,
            "reason": f"tendencia={trend:.2%}; momentum={momentum:.2%}; volatilidad={volatility:.2%}"}
