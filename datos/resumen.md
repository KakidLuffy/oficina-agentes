# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-12-23T17:47:52+00:00 UTC · Precio BTC/EUR: 44027 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (41.8 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.28 | -1.72 | -17.17 % | +1.68 | 58 | 1.15 | -0.57 | 2026-11-11 | Con ETH, XBT |
| Cruce 5/20 | 7.39 | -2.61 | -26.09 % | +0.78 | 108 | 2.21 | -0.40 | 2026-11-11 | En efectivo |
| Momentum | 8.20 | -1.80 | -18.02 % | +1.59 | 84 | 1.67 | -0.13 | 2026-11-11 | En efectivo |
| Rebote | 6.91 | -3.09 | -30.94 % | +0.30 | 50 | 1.03 | -2.06 | 2026-11-11 | Apagado por riesgo |
| Cruce 10/30 + filtro | 9.67 | -0.33 | -3.29 % | +3.06 | 13 | 0.29 | -0.04 | 2026-11-11 | Con ETH |
| Cruce 3/8 rapido | 9.37 | -0.63 | -6.26 % | +2.77 | 46 | 1.00 | +0.38 | 2026-11-11 | En efectivo |
| Rebote rapido | 6.96 | -3.04 | -30.41 % | +0.35 | 106 | 2.21 | -0.83 | 2026-11-11 | Apagado por riesgo |
| Rebalanceo semanal | 6.84 | -3.16 | -31.62 % | +0.23 | 10 | 0.08 | -3.09 | 2026-11-11 | Apagado por riesgo |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +3.39 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 6.61 | -3.39 | -33.93 % | 0.00 | 1 | 0.04 | -3.35 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 7.13 | -2.87 | -28.70 % | +0.52 | 2 | 0.04 | -2.82 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 7.31 | -2.69 | -26.91 % | +0.70 | 5 | 0.04 | -2.65 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: -0.47 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-12-22 1443.06 frente a media de 100 dias 1893.30 (debajo: fuera); XBT cierre del 2026-12-22 44833.10 frente a media de 100 dias 62976.67 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -21.89 % | 6 | 22 |
| Cruce 5/20 | -28.10 % | 14 | 40 |
| Momentum | -21.18 % | 10 | 32 |
| Rebote | -30.90 % | 7 | 18 |
| Cruce 10/30 + filtro | -4.19 % | 2 | 4 |
| Cruce 3/8 rapido | -8.10 % | 6 | 17 |
| Rebote rapido | -30.40 % | 19 | 34 |
| Rebalanceo semanal | -31.60 % | 0 | 5 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -42.10 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Cruce 10/30 (28 cerradas, 42 dias); Rebote (25 cerradas, 42 dias); Cruce 10/30 + filtro (6 cerradas, 42 dias); Cruce 3/8 rapido (23 cerradas, 42 dias); Rebalanceo semanal (5 cerradas, 42 dias); Tendencia H1 (diaria) (0 cerradas, 42 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
