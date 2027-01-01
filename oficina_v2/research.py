"""Prueba histórica separada: hipótesis fija, ejecución en siguiente apertura."""
import csv
import hashlib
import random
from .market import Candle, dec, D
from .strategy import analyse


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows=[Candle(int(r["timestamp"]),dec(r["open"]),dec(r["close"])) for r in csv.DictReader(f)]
    if len(rows)<241 or any(c.open<=0 or c.close<=0 for c in rows) or any(b.opened-a.opened!=3600 for a,b in zip(rows,rows[1:])):
        raise ValueError("Se necesitan al menos 241 velas horarias consecutivas")
    return rows


def score(bars, weights, fee=D(".008"), slip=D(".001")):
    cash, qty, peak, dd, fees, turnover, exposure, trades = D(100),D(0),D(100),D(0),D(0),D(0),D(0),0
    for b,w in zip(bars,weights):
        eq=cash+qty*b.open
        target=eq*w
        # Mantener una posición si la señal no ha cambiado evita reequilibrar cada vela.
        if w and not qty:
            budget=min(cash,target); gross=budget/(1+fee); qty=gross/(b.open*(1+slip))
            cash-=budget; fees+=gross*fee; turnover+=gross; trades+=1
        elif not w and qty:
            gross=qty*b.open*(1-slip); cash+=gross*(1-fee); fees+=gross*fee; turnover+=gross; qty=D(0); trades+=1
        eq=cash+qty*b.close; peak=max(peak,eq); dd=max(dd,1-eq/peak)
        exposure+=qty*b.close/eq
    return {"return_pct":float(eq-100),"drawdown_pct":float(dd*100),"fees":float(fees),"turnover":float(turnover),
            "exposure_pct":float(exposure/len(bars)*100),"orders":trades}


def fixed_signals(bars):
    weights=[]; weight=D(0)
    for i in range(121,len(bars)):
        sig=analyse(bars[i-121:i])  # solo información hasta vela anterior
        if sig["side"]=="BUY":weight=D(".25")
        elif sig["side"]=="SELL":weight=D(0)
        weights.append(weight)
    return weights


def dca(bars, fee=D(".008"), slip=D(".001")):
    """Nueve aportaciones desde el mismo efectivo inicial; no añade capital."""
    cash,qty,peak,dd,fees,orders=D(100),D(0),D(100),D(0),D(0),0
    for i,b in enumerate(bars):
        if i%168==0 and orders<9:
            budget=min(cash,D(100)/9)
            gross=budget/(1+fee);qty+=gross/(b.open*(1+slip))
            cash-=budget;fees+=gross*fee;orders+=1
        eq=cash+qty*b.close;peak=max(peak,eq);dd=max(dd,1-eq/peak)
    return {"return_pct":float(eq-100),"drawdown_pct":float(dd*100),"fees":float(fees),"orders":orders}

def rotation_orders(weights):
    """Número de entradas/salidas del backtest, que empieza sin posición."""
    return sum(bool(a) != bool(b) for a,b in zip([D(0)]+list(weights),weights))


def circular_controls(weights, trials, seed):
    """Misma serie circular, mismo número de órdenes lineales y exposición.
    Los desplazamientos no son pruebas independientes; es un diagnóstico.
    Calcula rotación en O(n) antes de materializar controles, sin duplicar desplazamientos.
    """
    if not weights or trials < 1:
        raise ValueError("Muestra insuficiente")
    w=list(weights); n=len(w)
    transitions=sum(bool(w[i]) != bool(w[i-1]) for i in range(n))
    target=rotation_orders(w)
    candidates=[i for i in range(1,n)
                if transitions-(bool(w[i]) != bool(w[i-1]))+bool(w[i])==target]
    rng=random.Random(seed)
    for i in rng.sample(candidates,min(trials,len(candidates))):
        yield w[i:]+w[:i]


def research(bars, seed=20261231, trials=200):
    if len(bars)<241 or trials<1:
        raise ValueError("Muestra insuficiente")
    fingerprint=hashlib.sha256(repr(list(bars)).encode()).hexdigest()
    weights=fixed_signals(bars)
    bars=bars[121:]
    # Primer 60% diagnóstico; último 40% prueba reservada. No seleccionar parámetros.
    split=int(len(bars)*.6); test_bars=bars[split:]; test_weights=weights[split:]
    train=score(bars[:split],weights[:split]); test=score(test_bars,test_weights)
    # Comparar con buy & hold 25%, cash, y exposición temporal equivalente.
    hold=score(test_bars,[D(".25")]*len(test_bars))
    cash=score(test_bars,[D(0)]*len(test_bars))
    mean_weight=sum(test_weights)/len(test_weights)
    matched=score(test_bars,[mean_weight]*len(test_bars))
    # Control de fase circular: conserva exposición y número de órdenes.
    scores=[score(test_bars,w)["return_pct"] for w in circular_controls(test_weights,trials,seed)]
    # Empates no favorecen la hipótesis; si no hay controles, no hay evidencia.
    percentile=sum(x<test["return_pct"]-1e-12 for x in scores)/len(scores) if scores else 0.0
    stressed=score(test_bars,test_weights,fee=D(".016"),slip=D(".003"))
    # Diagnóstico, nunca promoción automática.
    return {"hypothesis":"regime-consensus-v1","training":train,"holdout":test,"cash":cash,"hold_25pct":hold,
            "hold_matched_weight":matched,"weekly_dca":dca(test_bars),"stress_costs":stressed,"placebo_percentile":percentile,"trials":len(scores),
            # Menor p alcanzable. Si el tramo empieza fuera y acaba con posición, solo valen los cortes tras una salida: pocos controles.
            "placebo_min_p":1/(len(scores)+1),"requested_trials":trials,"placebo_method":"circular_equal_orders_v2",
            "seed":seed,"holdout_from":test_bars[0].opened,"holdout_to":test_bars[-1].opened,
            "data_sha256":fingerprint,
            "status":"RESEARCH_ONLY","limitations":"Una moneda por archivo; aproximación con precios de apertura, no libro histórico ni mínimos históricos. El control circular no garantiza independencia ni estacionariedad. No reevalúa ni rescata la hipótesis descartada; no es validación fuera de muestra si se repite ajustando reglas."}
