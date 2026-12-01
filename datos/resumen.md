# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-12-01T10:17:44+00:00 UTC · Precio BTC/EUR: 55926 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (19.5 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.57 | -1.43 | -14.29 % | +0.18 | 30 | 0.62 | -0.81 | 2026-11-11 | Con ETH, XBT |
| Cruce 5/20 | 8.49 | -1.51 | -15.12 % | +0.10 | 52 | 1.07 | -0.44 | 2026-11-11 | Con ETH, XBT |
| Momentum | 8.52 | -1.48 | -14.81 % | +0.13 | 40 | 0.83 | -0.65 | 2026-11-11 | Con ETH, XBT |
| Rebote | 8.93 | -1.07 | -10.73 % | +0.53 | 40 | 0.84 | -0.24 | 2026-11-11 | En efectivo |
| Cruce 10/30 + filtro | 10.00 | -0.00 | -0.04 % | +1.60 | 2 | 0.04 | +0.04 | 2026-11-11 | Con ETH, XBT |
| Cruce 3/8 rapido | 9.54 | -0.46 | -4.61 % | +1.15 | 24 | 0.52 | +0.06 | 2026-11-11 | Con ETH, XBT |
| Rebote rapido | 8.91 | -1.09 | -10.89 % | +0.52 | 52 | 1.12 | +0.03 | 2026-11-11 | En efectivo |
| Rebalanceo semanal | 8.74 | -1.26 | -12.62 % | +0.35 | 5 | 0.04 | -1.22 | 2026-11-11 | Con ADA, ETH, SOL, XBT, XRP |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +1.61 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 8.39 | -1.61 | -16.08 % | 0.00 | 1 | 0.04 | -1.56 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 8.42 | -1.58 | -15.81 % | +0.03 | 2 | 0.04 | -1.54 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 8.74 | -1.26 | -12.62 % | +0.35 | 5 | 0.04 | -1.22 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: +0.00 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-11-30 1528.10 frente a media de 100 dias 2059.39 (debajo: fuera); XBT cierre del 2026-11-30 54701.80 frente a media de 100 dias 68078.00 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -15.32 % | 0 | 14 |
| Cruce 5/20 | -17.50 % | 2 | 23 |
| Momentum | -16.48 % | 1 | 18 |
| Rebote | -14.30 % | 6 | 14 |
| Cruce 10/30 + filtro | -0.80 % | 0 | 0 |
| Cruce 3/8 rapido | -7.20 % | 1 | 10 |
| Rebote rapido | -12.70 % | 11 | 15 |
| Rebalanceo semanal | -21.60 % | 0 | 0 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -23.70 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Cruce 10/30 (14 cerradas, 19 dias); Cruce 5/20 (25 cerradas, 19 dias); Momentum (19 cerradas, 19 dias); Rebote (20 cerradas, 19 dias); Cruce 10/30 + filtro (0 cerradas, 19 dias); Cruce 3/8 rapido (11 cerradas, 19 dias); Rebote rapido (26 cerradas, 19 dias); Rebalanceo semanal (0 cerradas, 19 dias); Tendencia H1 (diaria) (0 cerradas, 19 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Aviso: solo hay 19.5 dias de datos; aun no hay base para concluir que una estrategia sea mejor.

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
