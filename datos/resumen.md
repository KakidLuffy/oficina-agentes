# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-12-11T03:47:51+00:00 UTC · Precio BTC/EUR: 43253 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (29.2 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.19 | -1.81 | -18.07 % | +1.70 | 42 | 0.85 | -0.96 | 2026-11-11 | En efectivo |
| Cruce 5/20 | 7.99 | -2.01 | -20.05 % | +1.50 | 76 | 1.55 | -0.45 | 2026-11-11 | En efectivo |
| Momentum | 8.35 | -1.65 | -16.55 % | +1.86 | 59 | 1.19 | -0.46 | 2026-11-11 | Con ETH |
| Rebote | 6.91 | -3.09 | -30.94 % | +0.42 | 50 | 1.03 | -2.06 | 2026-11-11 | Apagado por riesgo |
| Cruce 10/30 + filtro | 9.67 | -0.33 | -3.27 % | +3.18 | 6 | 0.13 | -0.19 | 2026-11-11 | En efectivo |
| Cruce 3/8 rapido | 9.42 | -0.58 | -5.78 % | +2.93 | 36 | 0.78 | +0.21 | 2026-11-11 | En efectivo |
| Rebote rapido | 7.40 | -2.60 | -25.98 % | +0.91 | 88 | 1.80 | -0.79 | 2026-11-11 | En efectivo |
| Rebalanceo semanal | 6.84 | -3.16 | -31.62 % | +0.35 | 10 | 0.08 | -3.09 | 2026-11-11 | Apagado por riesgo |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +3.51 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 6.49 | -3.51 | -35.10 % | 0.00 | 1 | 0.04 | -3.46 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 6.87 | -3.13 | -31.26 % | +0.38 | 2 | 0.04 | -3.08 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 7.14 | -2.86 | -28.63 % | +0.65 | 5 | 0.04 | -2.82 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: -0.30 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-12-10 1345.96 frente a media de 100 dias 1985.54 (debajo: fuera); XBT cierre del 2026-12-10 43581.80 frente a media de 100 dias 65933.93 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -21.89 % | 2 | 19 |
| Cruce 5/20 | -20.90 % | 8 | 30 |
| Momentum | -19.68 % | 4 | 25 |
| Rebote | -30.90 % | 7 | 18 |
| Cruce 10/30 + filtro | -3.59 % | 0 | 3 |
| Cruce 3/8 rapido | -8.10 % | 4 | 14 |
| Rebote rapido | -26.00 % | 16 | 28 |
| Rebalanceo semanal | -31.60 % | 0 | 5 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -42.10 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Cruce 10/30 (21 cerradas, 29 dias); Momentum (29 cerradas, 29 dias); Rebote (25 cerradas, 29 dias); Cruce 10/30 + filtro (3 cerradas, 29 dias); Cruce 3/8 rapido (18 cerradas, 29 dias); Rebalanceo semanal (5 cerradas, 29 dias); Tendencia H1 (diaria) (0 cerradas, 29 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
