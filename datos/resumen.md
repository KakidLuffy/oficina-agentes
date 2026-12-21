# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-12-21T16:17:46+00:00 UTC · Precio BTC/EUR: 42204 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (39.7 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.18 | -1.82 | -18.16 % | +1.85 | 56 | 1.11 | -0.70 | 2026-11-11 | En efectivo |
| Cruce 5/20 | 7.35 | -2.65 | -26.51 % | +1.02 | 104 | 2.12 | -0.53 | 2026-11-11 | En efectivo |
| Momentum | 8.19 | -1.81 | -18.06 % | +1.86 | 78 | 1.55 | -0.26 | 2026-11-11 | En efectivo |
| Rebote | 6.91 | -3.09 | -30.94 % | +0.57 | 50 | 1.03 | -2.06 | 2026-11-11 | Apagado por riesgo |
| Cruce 10/30 + filtro | 9.80 | -0.20 | -2.01 % | +3.47 | 12 | 0.27 | +0.07 | 2026-11-11 | En efectivo |
| Cruce 3/8 rapido | 9.24 | -0.76 | -7.61 % | +2.91 | 44 | 0.96 | +0.20 | 2026-11-11 | En efectivo |
| Rebote rapido | 6.96 | -3.04 | -30.41 % | +0.63 | 106 | 2.21 | -0.83 | 2026-11-11 | Apagado por riesgo |
| Rebalanceo semanal | 6.84 | -3.16 | -31.62 % | +0.51 | 10 | 0.08 | -3.09 | 2026-11-11 | Apagado por riesgo |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +3.67 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 6.33 | -3.67 | -36.67 % | 0.00 | 1 | 0.04 | -3.62 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 6.89 | -3.11 | -31.07 % | +0.56 | 2 | 0.04 | -3.06 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 7.14 | -2.86 | -28.58 % | +0.81 | 5 | 0.04 | -2.81 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: -0.30 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-12-20 1441.95 frente a media de 100 dias 1908.15 (debajo: fuera); XBT cierre del 2026-12-20 43456.60 frente a media de 100 dias 63437.46 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -21.89 % | 6 | 22 |
| Cruce 5/20 | -26.50 % | 13 | 39 |
| Momentum | -21.18 % | 8 | 31 |
| Rebote | -30.90 % | 7 | 18 |
| Cruce 10/30 + filtro | -3.99 % | 2 | 4 |
| Cruce 3/8 rapido | -8.10 % | 5 | 17 |
| Rebote rapido | -30.40 % | 19 | 34 |
| Rebalanceo semanal | -31.60 % | 0 | 5 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -42.10 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Cruce 10/30 (28 cerradas, 40 dias); Rebote (25 cerradas, 40 dias); Cruce 10/30 + filtro (6 cerradas, 40 dias); Cruce 3/8 rapido (22 cerradas, 40 dias); Rebalanceo semanal (5 cerradas, 40 dias); Tendencia H1 (diaria) (0 cerradas, 40 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
