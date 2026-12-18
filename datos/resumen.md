# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-12-18T03:17:59+00:00 UTC · Precio BTC/EUR: 41370 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (36.2 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.00 | -2.00 | -20.01 % | +1.79 | 50 | 1.01 | -1.00 | 2026-11-11 | Con ETH, XBT |
| Cruce 5/20 | 7.57 | -2.43 | -24.33 % | +1.36 | 94 | 1.92 | -0.52 | 2026-11-11 | En efectivo |
| Momentum | 7.90 | -2.10 | -21.04 % | +1.69 | 74 | 1.48 | -0.63 | 2026-11-11 | En efectivo |
| Rebote | 6.91 | -3.09 | -30.94 % | +0.70 | 50 | 1.03 | -2.06 | 2026-11-11 | Apagado por riesgo |
| Cruce 10/30 + filtro | 9.65 | -0.35 | -3.48 % | +3.44 | 10 | 0.22 | -0.13 | 2026-11-11 | En efectivo |
| Cruce 3/8 rapido | 9.39 | -0.61 | -6.10 % | +3.18 | 38 | 0.83 | +0.22 | 2026-11-11 | En efectivo |
| Rebote rapido | 6.96 | -3.04 | -30.41 % | +0.75 | 106 | 2.21 | -0.83 | 2026-11-11 | Apagado por riesgo |
| Rebalanceo semanal | 6.84 | -3.16 | -31.62 % | +0.63 | 10 | 0.08 | -3.09 | 2026-11-11 | Apagado por riesgo |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +3.79 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 6.21 | -3.79 | -37.92 % | 0.00 | 1 | 0.04 | -3.75 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 6.67 | -3.33 | -33.30 % | +0.46 | 2 | 0.04 | -3.29 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 7.01 | -2.99 | -29.88 % | +0.80 | 5 | 0.04 | -2.94 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: -0.17 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-12-17 1337.52 frente a media de 100 dias 1928.77 (debajo: fuera); XBT cierre del 2026-12-17 41749.40 frente a media de 100 dias 64131.68 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -21.89 % | 3 | 21 |
| Cruce 5/20 | -25.30 % | 11 | 36 |
| Momentum | -21.18 % | 6 | 31 |
| Rebote | -30.90 % | 7 | 18 |
| Cruce 10/30 + filtro | -3.99 % | 1 | 4 |
| Cruce 3/8 rapido | -8.10 % | 4 | 15 |
| Rebote rapido | -30.40 % | 19 | 34 |
| Rebalanceo semanal | -31.60 % | 0 | 5 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -42.10 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Cruce 10/30 (24 cerradas, 36 dias); Rebote (25 cerradas, 36 dias); Cruce 10/30 + filtro (5 cerradas, 36 dias); Cruce 3/8 rapido (19 cerradas, 36 dias); Rebalanceo semanal (5 cerradas, 36 dias); Tendencia H1 (diaria) (0 cerradas, 36 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
