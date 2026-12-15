# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-12-15T22:17:43+00:00 UTC · Precio BTC/EUR: 41936 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (34.0 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.18 | -1.82 | -18.17 % | +1.89 | 46 | 0.92 | -0.89 | 2026-11-11 | En efectivo |
| Cruce 5/20 | 7.77 | -2.23 | -22.30 % | +1.48 | 88 | 1.79 | -0.44 | 2026-11-11 | Con ETH, XBT |
| Momentum | 8.27 | -1.73 | -17.30 % | +1.98 | 66 | 1.32 | -0.41 | 2026-11-11 | Con ETH, XBT |
| Rebote | 6.91 | -3.09 | -30.94 % | +0.61 | 50 | 1.03 | -2.06 | 2026-11-11 | Apagado por riesgo |
| Cruce 10/30 + filtro | 9.65 | -0.35 | -3.48 % | +3.36 | 10 | 0.22 | -0.13 | 2026-11-11 | En efectivo |
| Cruce 3/8 rapido | 9.42 | -0.58 | -5.78 % | +3.13 | 36 | 0.78 | +0.21 | 2026-11-11 | En efectivo |
| Rebote rapido | 7.11 | -2.89 | -28.86 % | +0.82 | 100 | 2.07 | -0.81 | 2026-11-11 | En efectivo |
| Rebalanceo semanal | 6.84 | -3.16 | -31.62 % | +0.55 | 10 | 0.08 | -3.09 | 2026-11-11 | Apagado por riesgo |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +3.71 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 6.29 | -3.71 | -37.07 % | 0.00 | 1 | 0.04 | -3.66 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 6.66 | -3.34 | -33.42 % | +0.36 | 2 | 0.04 | -3.30 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 6.91 | -3.09 | -30.87 % | +0.62 | 5 | 0.04 | -3.04 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: -0.07 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-12-14 1288.43 frente a media de 100 dias 1954.28 (debajo: fuera); XBT cierre del 2026-12-14 42557.00 frente a media de 100 dias 64938.05 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -21.89 % | 3 | 20 |
| Cruce 5/20 | -22.70 % | 10 | 33 |
| Momentum | -19.68 % | 5 | 27 |
| Rebote | -30.90 % | 7 | 18 |
| Cruce 10/30 + filtro | -3.99 % | 1 | 4 |
| Cruce 3/8 rapido | -8.10 % | 4 | 14 |
| Rebote rapido | -29.00 % | 18 | 32 |
| Rebalanceo semanal | -31.60 % | 0 | 5 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -42.10 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Cruce 10/30 (23 cerradas, 34 dias); Rebote (25 cerradas, 34 dias); Cruce 10/30 + filtro (5 cerradas, 34 dias); Cruce 3/8 rapido (18 cerradas, 34 dias); Rebalanceo semanal (5 cerradas, 34 dias); Tendencia H1 (diaria) (0 cerradas, 34 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
