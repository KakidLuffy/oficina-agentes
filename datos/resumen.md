# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-12-04T06:47:42+00:00 UTC · Precio BTC/EUR: 48403 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (22.3 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.05 | -1.95 | -19.50 % | +0.79 | 33 | 0.68 | -1.27 | 2026-11-11 | Con ETH |
| Cruce 5/20 | 8.15 | -1.85 | -18.51 % | +0.89 | 58 | 1.20 | -0.65 | 2026-11-11 | En efectivo |
| Momentum | 8.06 | -1.94 | -19.36 % | +0.80 | 46 | 0.94 | -1.00 | 2026-11-11 | En efectivo |
| Rebote | 8.60 | -1.40 | -14.01 % | +1.34 | 46 | 0.96 | -0.44 | 2026-11-11 | Con ETH, XBT |
| Cruce 10/30 + filtro | 9.67 | -0.33 | -3.27 % | +2.41 | 6 | 0.13 | -0.19 | 2026-11-11 | En efectivo |
| Cruce 3/8 rapido | 9.42 | -0.58 | -5.84 % | +2.15 | 28 | 0.61 | +0.02 | 2026-11-11 | En efectivo |
| Rebote rapido | 8.62 | -1.38 | -13.85 % | +1.35 | 63 | 1.35 | -0.04 | 2026-11-11 | Con XBT |
| Rebalanceo semanal | 7.99 | -2.01 | -20.15 % | +0.72 | 5 | 0.04 | -1.97 | 2026-11-11 | Con ADA, ETH, SOL, XBT, XRP |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +2.74 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 7.26 | -2.74 | -27.37 % | 0.00 | 1 | 0.04 | -2.69 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 7.55 | -2.45 | -24.49 % | +0.29 | 2 | 0.04 | -2.40 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 7.99 | -2.01 | -20.15 % | +0.72 | 5 | 0.04 | -1.97 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: +0.00 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-12-03 1490.44 frente a media de 100 dias 2041.51 (debajo: fuera); XBT cierre del 2026-12-03 48821.40 frente a media de 100 dias 67643.97 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -21.89 % | 0 | 16 |
| Cruce 5/20 | -18.50 % | 4 | 25 |
| Momentum | -19.48 % | 1 | 22 |
| Rebote | -17.90 % | 7 | 15 |
| Cruce 10/30 + filtro | -3.59 % | 0 | 3 |
| Cruce 3/8 rapido | -7.20 % | 3 | 11 |
| Rebote rapido | -14.40 % | 12 | 19 |
| Rebalanceo semanal | -23.10 % | 0 | 0 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -28.90 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Cruce 10/30 (16 cerradas, 22 dias); Cruce 5/20 (29 cerradas, 22 dias); Momentum (23 cerradas, 22 dias); Rebote (22 cerradas, 22 dias); Cruce 10/30 + filtro (3 cerradas, 22 dias); Cruce 3/8 rapido (14 cerradas, 22 dias); Rebalanceo semanal (0 cerradas, 22 dias); Tendencia H1 (diaria) (0 cerradas, 22 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Aviso: solo hay 22.3 dias de datos; aun no hay base para concluir que una estrategia sea mejor.

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
