# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-12-10T01:17:46+00:00 UTC · Precio BTC/EUR: 45536 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (28.1 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.46 | -1.54 | -15.38 % | +1.63 | 40 | 0.81 | -0.72 | 2026-11-11 | Con ETH, XBT |
| Cruce 5/20 | 8.23 | -1.77 | -17.66 % | +1.40 | 72 | 1.47 | -0.30 | 2026-11-11 | Con ETH, XBT |
| Momentum | 8.55 | -1.45 | -14.49 % | +1.72 | 56 | 1.13 | -0.32 | 2026-11-11 | Con ETH, XBT |
| Rebote | 6.91 | -3.09 | -30.94 % | +0.07 | 50 | 1.03 | -2.06 | 2026-11-11 | Apagado por riesgo |
| Cruce 10/30 + filtro | 9.67 | -0.33 | -3.27 % | +2.84 | 6 | 0.13 | -0.19 | 2026-11-11 | En efectivo |
| Cruce 3/8 rapido | 9.42 | -0.58 | -5.78 % | +2.59 | 36 | 0.78 | +0.21 | 2026-11-11 | En efectivo |
| Rebote rapido | 7.57 | -2.43 | -24.30 % | +0.74 | 84 | 1.74 | -0.69 | 2026-11-11 | En efectivo |
| Rebalanceo semanal | 6.84 | -3.16 | -31.62 % | +0.01 | 10 | 0.08 | -3.09 | 2026-11-11 | Apagado por riesgo |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +3.17 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 6.83 | -3.17 | -31.67 % | 0.00 | 1 | 0.04 | -3.12 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 7.11 | -2.89 | -28.86 % | +0.28 | 2 | 0.04 | -2.84 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 7.38 | -2.62 | -26.19 % | +0.55 | 5 | 0.04 | -2.57 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: -0.54 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-12-09 1386.45 frente a media de 100 dias 1992.94 (debajo: fuera); XBT cierre del 2026-12-09 46307.60 frente a media de 100 dias 66165.93 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -21.89 % | 2 | 17 |
| Cruce 5/20 | -20.90 % | 6 | 29 |
| Momentum | -19.68 % | 3 | 24 |
| Rebote | -30.90 % | 7 | 18 |
| Cruce 10/30 + filtro | -3.59 % | 0 | 3 |
| Cruce 3/8 rapido | -8.10 % | 4 | 14 |
| Rebote rapido | -25.80 % | 16 | 26 |
| Rebalanceo semanal | -31.60 % | 0 | 5 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -42.10 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Cruce 10/30 (19 cerradas, 28 dias); Momentum (27 cerradas, 28 dias); Rebote (25 cerradas, 28 dias); Cruce 10/30 + filtro (3 cerradas, 28 dias); Cruce 3/8 rapido (18 cerradas, 28 dias); Rebalanceo semanal (5 cerradas, 28 dias); Tendencia H1 (diaria) (0 cerradas, 28 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
