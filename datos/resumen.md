# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-12-04T21:17:44+00:00 UTC · Precio BTC/EUR: 44686 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (22.9 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 7.97 | -2.03 | -20.29 % | +1.27 | 34 | 0.70 | -1.33 | 2026-11-11 | En efectivo |
| Cruce 5/20 | 8.15 | -1.85 | -18.51 % | +1.44 | 58 | 1.20 | -0.65 | 2026-11-11 | En efectivo |
| Momentum | 8.06 | -1.94 | -19.36 % | +1.36 | 46 | 0.94 | -1.00 | 2026-11-11 | En efectivo |
| Rebote | 8.17 | -1.83 | -18.32 % | +1.46 | 48 | 1.00 | -0.83 | 2026-11-11 | Con ETH, XBT |
| Cruce 10/30 + filtro | 9.67 | -0.33 | -3.27 % | +2.97 | 6 | 0.13 | -0.19 | 2026-11-11 | En efectivo |
| Cruce 3/8 rapido | 9.42 | -0.58 | -5.84 % | +2.71 | 28 | 0.61 | +0.02 | 2026-11-11 | En efectivo |
| Rebote rapido | 8.22 | -1.78 | -17.79 % | +1.52 | 66 | 1.41 | -0.37 | 2026-11-11 | En efectivo |
| Rebalanceo semanal | 7.42 | -2.58 | -25.77 % | +0.72 | 5 | 0.04 | -2.53 | 2026-11-11 | Con ADA, ETH, SOL, XBT, XRP |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +3.29 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 6.71 | -3.29 | -32.95 % | 0.00 | 1 | 0.04 | -3.25 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 7.15 | -2.85 | -28.46 % | +0.45 | 2 | 0.04 | -2.80 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 7.42 | -2.58 | -25.77 % | +0.72 | 5 | 0.04 | -2.53 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: +0.00 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-12-03 1490.44 frente a media de 100 dias 2041.51 (debajo: fuera); XBT cierre del 2026-12-03 48821.40 frente a media de 100 dias 67643.97 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -21.89 % | 0 | 17 |
| Cruce 5/20 | -18.50 % | 4 | 25 |
| Momentum | -19.48 % | 1 | 22 |
| Rebote | -18.40 % | 7 | 16 |
| Cruce 10/30 + filtro | -3.59 % | 0 | 3 |
| Cruce 3/8 rapido | -7.20 % | 3 | 11 |
| Rebote rapido | -17.80 % | 12 | 21 |
| Rebalanceo semanal | -26.10 % | 0 | 0 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -33.30 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Cruce 10/30 (17 cerradas, 23 dias); Cruce 5/20 (29 cerradas, 23 dias); Momentum (23 cerradas, 23 dias); Rebote (23 cerradas, 23 dias); Cruce 10/30 + filtro (3 cerradas, 23 dias); Cruce 3/8 rapido (14 cerradas, 23 dias); Rebalanceo semanal (0 cerradas, 23 dias); Tendencia H1 (diaria) (0 cerradas, 23 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Aviso: solo hay 22.9 dias de datos; aun no hay base para concluir que una estrategia sea mejor.

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
