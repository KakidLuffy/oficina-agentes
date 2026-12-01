# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-12-01T19:17:46+00:00 UTC · Precio BTC/EUR: 55932 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (19.8 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.55 | -1.45 | -14.52 % | +0.16 | 30 | 0.62 | -0.83 | 2026-11-11 | Con ETH, XBT |
| Cruce 5/20 | 8.46 | -1.54 | -15.35 % | +0.07 | 52 | 1.07 | -0.47 | 2026-11-11 | Con ETH, XBT |
| Momentum | 8.50 | -1.50 | -15.04 % | +0.10 | 40 | 0.83 | -0.68 | 2026-11-11 | Con ETH, XBT |
| Rebote | 8.93 | -1.07 | -10.73 % | +0.53 | 40 | 0.84 | -0.24 | 2026-11-11 | En efectivo |
| Cruce 10/30 + filtro | 9.97 | -0.03 | -0.26 % | +1.58 | 2 | 0.04 | +0.02 | 2026-11-11 | Con ETH, XBT |
| Cruce 3/8 rapido | 9.53 | -0.47 | -4.65 % | +1.14 | 26 | 0.56 | +0.10 | 2026-11-11 | En efectivo |
| Rebote rapido | 8.91 | -1.09 | -10.89 % | +0.52 | 52 | 1.12 | +0.03 | 2026-11-11 | En efectivo |
| Rebalanceo semanal | 8.76 | -1.24 | -12.42 % | +0.37 | 5 | 0.04 | -1.20 | 2026-11-11 | Con ADA, ETH, SOL, XBT, XRP |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +1.61 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 8.39 | -1.61 | -16.07 % | 0.00 | 1 | 0.04 | -1.56 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 8.40 | -1.60 | -16.00 % | +0.01 | 2 | 0.04 | -1.55 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 8.76 | -1.24 | -12.42 % | +0.37 | 5 | 0.04 | -1.20 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: +0.00 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-11-30 1528.10 frente a media de 100 dias 2059.39 (debajo: fuera); XBT cierre del 2026-11-30 54701.80 frente a media de 100 dias 68078.00 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -15.42 % | 0 | 14 |
| Cruce 5/20 | -17.50 % | 2 | 23 |
| Momentum | -16.48 % | 1 | 18 |
| Rebote | -14.30 % | 6 | 14 |
| Cruce 10/30 + filtro | -1.10 % | 0 | 0 |
| Cruce 3/8 rapido | -7.20 % | 3 | 10 |
| Rebote rapido | -12.70 % | 11 | 15 |
| Rebalanceo semanal | -21.60 % | 0 | 0 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -23.70 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Cruce 10/30 (14 cerradas, 20 dias); Cruce 5/20 (25 cerradas, 20 dias); Momentum (19 cerradas, 20 dias); Rebote (20 cerradas, 20 dias); Cruce 10/30 + filtro (0 cerradas, 20 dias); Cruce 3/8 rapido (13 cerradas, 20 dias); Rebote rapido (26 cerradas, 20 dias); Rebalanceo semanal (0 cerradas, 20 dias); Tendencia H1 (diaria) (0 cerradas, 20 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Aviso: solo hay 19.8 dias de datos; aun no hay base para concluir que una estrategia sea mejor.

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
