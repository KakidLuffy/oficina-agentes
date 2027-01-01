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
    # Permutar bloques de señales de 24h: preserva parte de la dependencia, no prueba estadística definitiva.
    chunks=[test_weights[i:i+24] for i in range(0,len(test_weights),24)]
    rng=random.Random(seed); scores=[]
    for _ in range(trials):
        shuffled=chunks[:]; rng.shuffle(shuffled)
        scores.append(score(test_bars,[w for chunk in shuffled for w in chunk])["return_pct"])
    percentile=(sum(x<test["return_pct"] for x in scores)+.5*sum(x==test["return_pct"] for x in scores))/trials
    stressed=score(test_bars,test_weights,fee=D(".016"),slip=D(".003"))
    # Diagnóstico, nunca promoción automática.
    return {"hypothesis":"regime-consensus-v1","training":train,"holdout":test,"cash":cash,"hold_25pct":hold,
            "hold_matched_weight":matched,"weekly_dca":dca(test_bars),"stress_costs":stressed,"placebo_percentile":percentile,"trials":trials,
            "seed":seed,"holdout_from":test_bars[0].opened,"holdout_to":test_bars[-1].opened,
            "data_sha256":fingerprint,
            "status":"RESEARCH_ONLY","limitations":"Una moneda por archivo; aproximación con precios de apertura, no libro histórico ni mínimos históricos. No es validación fuera de muestra si se repite ajustando reglas."}
