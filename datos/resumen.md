# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2027-01-01T00:38:48+00:00 UTC · Precio BTC/EUR: 46892 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (50.1 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.11 | -1.89 | -18.91 % | +1.07 | 76 | 1.48 | -0.41 | 2026-11-11 | En efectivo |
| Cruce 5/20 | 7.03 | -2.97 | -29.70 % | -0.01 | 124 | 2.57 | -0.40 | 2026-11-11 | En efectivo |
| Momentum | 8.13 | -1.87 | -18.68 % | +1.10 | 102 | 2.00 | +0.14 | 2026-11-11 | En efectivo |
| Rebote | 6.91 | -3.09 | -30.94 % | -0.13 | 50 | 1.03 | -2.06 | 2026-11-11 | Apagado por riesgo |
| Cruce 10/30 + filtro | 9.48 | -0.52 | -5.18 % | +2.45 | 30 | 0.66 | +0.14 | 2026-11-11 | En efectivo |
| Cruce 3/8 rapido | 9.50 | -0.50 | -5.03 % | +2.46 | 54 | 1.18 | +0.68 | 2026-11-11 | Con ETH, XBT |
| Rebote rapido | 6.96 | -3.04 | -30.41 % | -0.08 | 106 | 2.21 | -0.83 | 2026-11-11 | Apagado por riesgo |
| Rebalanceo semanal | 6.84 | -3.16 | -31.62 % | -0.20 | 10 | 0.08 | -3.09 | 2026-11-11 | Apagado por riesgo |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +2.96 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 7.04 | -2.96 | -29.64 % | 0.00 | 1 | 0.04 | -2.92 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 7.62 | -2.38 | -23.81 % | +0.58 | 2 | 0.04 | -2.34 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 7.52 | -2.48 | -24.85 % | +0.48 | 5 | 0.04 | -2.44 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: -0.68 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-12-31 1517.03 frente a media de 100 dias 1824.13 (debajo: fuera); XBT cierre del 2026-12-31 46865.50 frente a media de 100 dias 60828.79 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -21.89 % | 11 | 27 |
| Cruce 5/20 | -29.70 % | 16 | 46 |
| Momentum | -21.18 % | 13 | 38 |
| Rebote | -30.90 % | 7 | 18 |
| Cruce 10/30 + filtro | -9.70 % | 6 | 9 |
| Cruce 3/8 rapido | -8.10 % | 8 | 18 |
| Rebote rapido | -30.40 % | 19 | 34 |
| Rebalanceo semanal | -31.60 % | 0 | 5 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -42.10 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Rebote (25 cerradas, 50 dias); Cruce 10/30 + filtro (15 cerradas, 50 dias); Cruce 3/8 rapido (26 cerradas, 50 dias); Rebalanceo semanal (5 cerradas, 50 dias); Tendencia H1 (diaria) (0 cerradas, 50 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
