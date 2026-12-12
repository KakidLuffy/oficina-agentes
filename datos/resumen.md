# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-12-12T18:47:45+00:00 UTC · Precio BTC/EUR: 44313 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (30.8 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.20 | -1.80 | -17.96 % | +1.55 | 44 | 0.89 | -0.91 | 2026-11-11 | Con ETH, XBT |
| Cruce 5/20 | 8.11 | -1.89 | -18.87 % | +1.46 | 78 | 1.59 | -0.30 | 2026-11-11 | Con ETH, XBT |
| Momentum | 8.35 | -1.65 | -16.52 % | +1.70 | 62 | 1.25 | -0.40 | 2026-11-11 | Con ETH, XBT |
| Rebote | 6.91 | -3.09 | -30.94 % | +0.26 | 50 | 1.03 | -2.06 | 2026-11-11 | Apagado por riesgo |
| Cruce 10/30 + filtro | 9.68 | -0.32 | -3.17 % | +3.03 | 8 | 0.18 | -0.14 | 2026-11-11 | Con ETH, XBT |
| Cruce 3/8 rapido | 9.42 | -0.58 | -5.78 % | +2.77 | 36 | 0.78 | +0.21 | 2026-11-11 | En efectivo |
| Rebote rapido | 7.47 | -2.53 | -25.28 % | +0.82 | 92 | 1.89 | -0.63 | 2026-11-11 | En efectivo |
| Rebalanceo semanal | 6.84 | -3.16 | -31.62 % | +0.19 | 10 | 0.08 | -3.09 | 2026-11-11 | Apagado por riesgo |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +3.35 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 6.65 | -3.35 | -33.51 % | 0.00 | 1 | 0.04 | -3.31 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 6.98 | -3.02 | -30.16 % | +0.33 | 2 | 0.04 | -2.97 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 7.18 | -2.82 | -28.24 % | +0.53 | 5 | 0.04 | -2.78 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: -0.34 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-12-11 1344.04 frente a media de 100 dias 1978.34 (debajo: fuera); XBT cierre del 2026-12-11 43550.30 frente a media de 100 dias 65701.94 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -21.89 % | 2 | 19 |
| Cruce 5/20 | -20.90 % | 8 | 30 |
| Momentum | -19.68 % | 4 | 26 |
| Rebote | -30.90 % | 7 | 18 |
| Cruce 10/30 + filtro | -3.99 % | 0 | 3 |
| Cruce 3/8 rapido | -8.10 % | 4 | 14 |
| Rebote rapido | -26.20 % | 17 | 29 |
| Rebalanceo semanal | -31.60 % | 0 | 5 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -42.10 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Cruce 10/30 (21 cerradas, 31 dias); Rebote (25 cerradas, 31 dias); Cruce 10/30 + filtro (3 cerradas, 31 dias); Cruce 3/8 rapido (18 cerradas, 31 dias); Rebalanceo semanal (5 cerradas, 31 dias); Tendencia H1 (diaria) (0 cerradas, 31 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
