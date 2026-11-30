# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-11-30T20:17:44+00:00 UTC · Precio BTC/EUR: 53256 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (18.9 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.58 | -1.42 | -14.20 % | +0.59 | 28 | 0.58 | -0.84 | 2026-11-11 | En efectivo |
| Cruce 5/20 | 8.31 | -1.69 | -16.86 % | +0.32 | 50 | 1.03 | -0.65 | 2026-11-11 | En efectivo |
| Momentum | 8.38 | -1.62 | -16.21 % | +0.39 | 38 | 0.79 | -0.83 | 2026-11-11 | En efectivo |
| Rebote | 8.77 | -1.23 | -12.33 % | +0.78 | 38 | 0.80 | -0.44 | 2026-11-11 | Con ETH, XBT |
| Cruce 10/30 + filtro | 10.00 | +0.00 | +0.00 % | +2.01 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Cruce 3/8 rapido | 9.33 | -0.67 | -6.68 % | +1.34 | 22 | 0.48 | -0.19 | 2026-11-11 | En efectivo |
| Rebote rapido | 8.85 | -1.15 | -11.49 % | +0.86 | 51 | 1.10 | -0.05 | 2026-11-11 | Con XBT |
| Rebalanceo semanal | 8.34 | -1.66 | -16.57 % | +0.35 | 5 | 0.04 | -1.61 | 2026-11-11 | Con ADA, ETH, SOL, XBT, XRP |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +2.01 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 7.99 | -2.01 | -20.09 % | 0.00 | 1 | 0.04 | -1.96 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 8.02 | -1.98 | -19.83 % | +0.03 | 2 | 0.04 | -1.94 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 8.34 | -1.66 | -16.57 % | +0.35 | 5 | 0.04 | -1.61 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: +0.00 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-11-29 1513.69 frente a media de 100 dias 2064.80 (debajo: fuera); XBT cierre del 2026-11-29 54839.30 frente a media de 100 dias 68189.24 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -14.73 % | 0 | 14 |
| Cruce 5/20 | -17.50 % | 2 | 23 |
| Momentum | -16.48 % | 1 | 18 |
| Rebote | -14.30 % | 4 | 14 |
| Cruce 10/30 + filtro | 0.00 % | 0 | 0 |
| Cruce 3/8 rapido | -7.20 % | 1 | 10 |
| Rebote rapido | -12.70 % | 10 | 15 |
| Rebalanceo semanal | -21.60 % | 0 | 0 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -23.70 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Cruce 10/30 (14 cerradas, 19 dias); Cruce 5/20 (25 cerradas, 19 dias); Momentum (19 cerradas, 19 dias); Rebote (18 cerradas, 19 dias); Cruce 10/30 + filtro (0 cerradas, 19 dias); Cruce 3/8 rapido (11 cerradas, 19 dias); Rebote rapido (25 cerradas, 19 dias); Rebalanceo semanal (0 cerradas, 19 dias); Tendencia H1 (diaria) (0 cerradas, 19 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Aviso: solo hay 18.9 dias de datos; aun no hay base para concluir que una estrategia sea mejor.

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
