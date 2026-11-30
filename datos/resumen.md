# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-11-30T07:47:47+00:00 UTC · Precio BTC/EUR: 54534 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (18.4 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.69 | -1.31 | -13.13 % | +0.50 | 26 | 0.54 | -0.77 | 2026-11-11 | Con ETH, XBT |
| Cruce 5/20 | 8.36 | -1.64 | -16.36 % | +0.18 | 48 | 1.00 | -0.64 | 2026-11-11 | Con ETH, XBT |
| Momentum | 8.48 | -1.52 | -15.21 % | +0.30 | 36 | 0.75 | -0.77 | 2026-11-11 | Con ETH, XBT |
| Rebote | 8.83 | -1.17 | -11.71 % | +0.65 | 36 | 0.76 | -0.41 | 2026-11-11 | En efectivo |
| Cruce 10/30 + filtro | 10.00 | +0.00 | +0.00 % | +1.82 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Cruce 3/8 rapido | 9.33 | -0.67 | -6.68 % | +1.15 | 22 | 0.48 | -0.19 | 2026-11-11 | En efectivo |
| Rebote rapido | 8.90 | -1.10 | -11.04 % | +0.71 | 50 | 1.08 | -0.03 | 2026-11-11 | En efectivo |
| Rebalanceo semanal | 8.49 | -1.51 | -15.15 % | +0.30 | 5 | 0.04 | -1.47 | 2026-11-11 | Con ADA, ETH, SOL, XBT, XRP |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +1.82 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 8.18 | -1.82 | -18.17 % | 0.00 | 1 | 0.04 | -1.77 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 8.20 | -1.80 | -17.99 % | +0.02 | 2 | 0.04 | -1.75 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 8.49 | -1.51 | -15.15 % | +0.30 | 5 | 0.04 | -1.47 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: +0.00 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-11-29 1513.69 frente a media de 100 dias 2064.80 (debajo: fuera); XBT cierre del 2026-11-29 54839.30 frente a media de 100 dias 68189.24 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -14.73 % | 0 | 12 |
| Cruce 5/20 | -17.50 % | 2 | 21 |
| Momentum | -16.48 % | 1 | 16 |
| Rebote | -14.30 % | 4 | 14 |
| Cruce 10/30 + filtro | 0.00 % | 0 | 0 |
| Cruce 3/8 rapido | -7.20 % | 1 | 10 |
| Rebote rapido | -12.70 % | 10 | 15 |
| Rebalanceo semanal | -21.60 % | 0 | 0 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -23.70 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Cruce 10/30 (12 cerradas, 18 dias); Cruce 5/20 (23 cerradas, 18 dias); Momentum (17 cerradas, 18 dias); Rebote (18 cerradas, 18 dias); Cruce 10/30 + filtro (0 cerradas, 18 dias); Cruce 3/8 rapido (11 cerradas, 18 dias); Rebote rapido (25 cerradas, 18 dias); Rebalanceo semanal (0 cerradas, 18 dias); Tendencia H1 (diaria) (0 cerradas, 18 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Aviso: solo hay 18.4 dias de datos; aun no hay base para concluir que una estrategia sea mejor.

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
