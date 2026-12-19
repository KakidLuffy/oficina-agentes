# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-12-19T05:18:09+00:00 UTC · Precio BTC/EUR: 43962 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (37.3 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.27 | -1.73 | -17.33 % | +1.67 | 54 | 1.08 | -0.66 | 2026-11-11 | Con ETH, XBT |
| Cruce 5/20 | 7.82 | -2.18 | -21.77 % | +1.23 | 96 | 1.95 | -0.23 | 2026-11-11 | Con ETH, XBT |
| Momentum | 8.28 | -1.72 | -17.17 % | +1.69 | 76 | 1.51 | -0.20 | 2026-11-11 | Con ETH, XBT |
| Rebote | 6.91 | -3.09 | -30.94 % | +0.31 | 50 | 1.03 | -2.06 | 2026-11-11 | Apagado por riesgo |
| Cruce 10/30 + filtro | 9.83 | -0.17 | -1.66 % | +3.24 | 11 | 0.24 | +0.08 | 2026-11-11 | Con ETH |
| Cruce 3/8 rapido | 9.53 | -0.47 | -4.69 % | +2.93 | 40 | 0.87 | +0.40 | 2026-11-11 | En efectivo |
| Rebote rapido | 6.96 | -3.04 | -30.41 % | +0.36 | 106 | 2.21 | -0.83 | 2026-11-11 | Apagado por riesgo |
| Rebalanceo semanal | 6.84 | -3.16 | -31.62 % | +0.24 | 10 | 0.08 | -3.09 | 2026-11-11 | Apagado por riesgo |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +3.40 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 6.60 | -3.40 | -34.03 % | 0.00 | 1 | 0.04 | -3.36 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 7.23 | -2.77 | -27.68 % | +0.64 | 2 | 0.04 | -2.72 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 7.52 | -2.48 | -24.82 % | +0.92 | 5 | 0.04 | -2.44 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: -0.68 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-12-18 1420.48 frente a media de 100 dias 1921.76 (debajo: fuera); XBT cierre del 2026-12-18 42845.70 frente a media de 100 dias 63886.93 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -21.89 % | 4 | 22 |
| Cruce 5/20 | -25.30 % | 11 | 36 |
| Momentum | -21.18 % | 6 | 31 |
| Rebote | -30.90 % | 7 | 18 |
| Cruce 10/30 + filtro | -3.99 % | 1 | 4 |
| Cruce 3/8 rapido | -8.10 % | 5 | 15 |
| Rebote rapido | -30.40 % | 19 | 34 |
| Rebalanceo semanal | -31.60 % | 0 | 5 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -42.10 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Cruce 10/30 (26 cerradas, 37 dias); Rebote (25 cerradas, 37 dias); Cruce 10/30 + filtro (5 cerradas, 37 dias); Cruce 3/8 rapido (20 cerradas, 37 dias); Rebalanceo semanal (5 cerradas, 37 dias); Tendencia H1 (diaria) (0 cerradas, 37 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
