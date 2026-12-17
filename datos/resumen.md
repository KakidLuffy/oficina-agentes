# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-12-17T07:47:46+00:00 UTC · Precio BTC/EUR: 42336 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (35.4 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.11 | -1.89 | -18.92 % | +1.76 | 50 | 1.01 | -0.89 | 2026-11-11 | Con ETH, XBT |
| Cruce 5/20 | 7.62 | -2.38 | -23.85 % | +1.26 | 93 | 1.89 | -0.49 | 2026-11-11 | Con XBT |
| Momentum | 7.99 | -2.01 | -20.12 % | +1.64 | 72 | 1.44 | -0.57 | 2026-11-11 | Con ETH, XBT |
| Rebote | 6.91 | -3.09 | -30.94 % | +0.55 | 50 | 1.03 | -2.06 | 2026-11-11 | Apagado por riesgo |
| Cruce 10/30 + filtro | 9.65 | -0.35 | -3.48 % | +3.30 | 10 | 0.22 | -0.13 | 2026-11-11 | En efectivo |
| Cruce 3/8 rapido | 9.42 | -0.58 | -5.78 % | +3.07 | 36 | 0.78 | +0.21 | 2026-11-11 | En efectivo |
| Rebote rapido | 6.96 | -3.04 | -30.41 % | +0.61 | 106 | 2.21 | -0.83 | 2026-11-11 | Apagado por riesgo |
| Rebalanceo semanal | 6.84 | -3.16 | -31.62 % | +0.49 | 10 | 0.08 | -3.09 | 2026-11-11 | Apagado por riesgo |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +3.65 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 6.35 | -3.65 | -36.47 % | 0.00 | 1 | 0.04 | -3.60 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 6.74 | -3.26 | -32.63 % | +0.38 | 2 | 0.04 | -3.22 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 7.05 | -2.95 | -29.53 % | +0.69 | 5 | 0.04 | -2.91 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: -0.21 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-12-16 1273.38 frente a media de 100 dias 1936.76 (debajo: fuera); XBT cierre del 2026-12-16 41225.00 frente a media de 100 dias 64389.02 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -21.89 % | 3 | 21 |
| Cruce 5/20 | -25.30 % | 10 | 36 |
| Momentum | -21.18 % | 5 | 30 |
| Rebote | -30.90 % | 7 | 18 |
| Cruce 10/30 + filtro | -3.99 % | 1 | 4 |
| Cruce 3/8 rapido | -8.10 % | 4 | 14 |
| Rebote rapido | -30.40 % | 19 | 34 |
| Rebalanceo semanal | -31.60 % | 0 | 5 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -42.10 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Cruce 10/30 (24 cerradas, 35 dias); Rebote (25 cerradas, 35 dias); Cruce 10/30 + filtro (5 cerradas, 35 dias); Cruce 3/8 rapido (18 cerradas, 35 dias); Rebalanceo semanal (5 cerradas, 35 dias); Tendencia H1 (diaria) (0 cerradas, 35 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
