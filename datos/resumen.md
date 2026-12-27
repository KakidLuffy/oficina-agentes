# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-12-27T08:47:47+00:00 UTC · Precio BTC/EUR: 46548 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (45.4 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.41 | -1.59 | -15.93 % | +1.42 | 66 | 1.30 | -0.29 | 2026-11-11 | Con ETH, XBT |
| Cruce 5/20 | 7.31 | -2.69 | -26.88 % | +0.33 | 115 | 2.37 | -0.32 | 2026-11-11 | Con ETH |
| Momentum | 8.26 | -1.74 | -17.44 % | +1.27 | 92 | 1.82 | +0.08 | 2026-11-11 | Con ETH, XBT |
| Rebote | 6.91 | -3.09 | -30.94 % | -0.08 | 50 | 1.03 | -2.06 | 2026-11-11 | Apagado por riesgo |
| Cruce 10/30 + filtro | 9.84 | -0.16 | -1.58 % | +2.86 | 20 | 0.44 | +0.29 | 2026-11-11 | Con ETH, XBT |
| Cruce 3/8 rapido | 9.47 | -0.53 | -5.28 % | +2.49 | 50 | 1.10 | +0.57 | 2026-11-11 | En efectivo |
| Rebote rapido | 6.96 | -3.04 | -30.41 % | -0.03 | 106 | 2.21 | -0.83 | 2026-11-11 | Apagado por riesgo |
| Rebalanceo semanal | 6.84 | -3.16 | -31.62 % | -0.15 | 10 | 0.08 | -3.09 | 2026-11-11 | Apagado por riesgo |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +3.02 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 6.98 | -3.02 | -30.15 % | 0.00 | 1 | 0.04 | -2.97 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 7.52 | -2.48 | -24.75 % | +0.54 | 2 | 0.04 | -2.43 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 7.60 | -2.40 | -24.04 % | +0.61 | 5 | 0.04 | -2.36 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: -0.76 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-12-26 1474.93 frente a media de 100 dias 1866.84 (debajo: fuera); XBT cierre del 2026-12-26 46083.00 frente a media de 100 dias 62142.06 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -21.89 % | 9 | 23 |
| Cruce 5/20 | -28.10 % | 15 | 42 |
| Momentum | -21.18 % | 11 | 34 |
| Rebote | -30.90 % | 7 | 18 |
| Cruce 10/30 + filtro | -4.41 % | 4 | 5 |
| Cruce 3/8 rapido | -8.10 % | 7 | 18 |
| Rebote rapido | -30.40 % | 19 | 34 |
| Rebalanceo semanal | -31.60 % | 0 | 5 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -42.10 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Rebote (25 cerradas, 45 dias); Cruce 10/30 + filtro (9 cerradas, 45 dias); Cruce 3/8 rapido (25 cerradas, 45 dias); Rebalanceo semanal (5 cerradas, 45 dias); Tendencia H1 (diaria) (0 cerradas, 45 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
