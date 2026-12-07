# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-12-07T11:17:50+00:00 UTC · Precio BTC/EUR: 43844 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (25.5 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.45 | -1.55 | -15.53 % | +1.87 | 36 | 0.74 | -0.81 | 2026-11-11 | Con ETH, XBT |
| Cruce 5/20 | 8.65 | -1.35 | -13.49 % | +2.07 | 60 | 1.23 | -0.11 | 2026-11-11 | Con ETH, XBT |
| Momentum | 8.83 | -1.17 | -11.70 % | +2.25 | 48 | 0.98 | -0.19 | 2026-11-11 | Con ETH, XBT |
| Rebote | 6.91 | -3.09 | -30.94 % | +0.33 | 50 | 1.03 | -2.06 | 2026-11-11 | Apagado por riesgo |
| Cruce 10/30 + filtro | 9.67 | -0.33 | -3.27 % | +3.09 | 6 | 0.13 | -0.19 | 2026-11-11 | En efectivo |
| Cruce 3/8 rapido | 9.41 | -0.59 | -5.92 % | +2.83 | 30 | 0.65 | +0.06 | 2026-11-11 | Con ETH, XBT |
| Rebote rapido | 7.51 | -2.49 | -24.86 % | +0.93 | 76 | 1.60 | -0.89 | 2026-11-11 | En efectivo |
| Rebalanceo semanal | 6.84 | -3.16 | -31.62 % | +0.26 | 10 | 0.08 | -3.09 | 2026-11-11 | Apagado por riesgo |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +3.42 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 6.58 | -3.42 | -34.21 % | 0.00 | 1 | 0.04 | -3.38 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 6.97 | -3.03 | -30.31 % | +0.39 | 2 | 0.04 | -2.99 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 7.36 | -2.64 | -26.45 % | +0.78 | 5 | 0.04 | -2.60 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: -0.52 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-12-06 1323.92 frente a media de 100 dias 2015.98 (debajo: fuera); XBT cierre del 2026-12-06 42905.30 frente a media de 100 dias 66853.83 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -21.89 % | 0 | 17 |
| Cruce 5/20 | -19.40 % | 4 | 25 |
| Momentum | -19.68 % | 1 | 22 |
| Rebote | -30.90 % | 7 | 18 |
| Cruce 10/30 + filtro | -3.59 % | 0 | 3 |
| Cruce 3/8 rapido | -7.20 % | 3 | 11 |
| Rebote rapido | -25.30 % | 13 | 25 |
| Rebalanceo semanal | -31.60 % | 0 | 5 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -42.10 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Cruce 10/30 (17 cerradas, 26 dias); Cruce 5/20 (29 cerradas, 26 dias); Momentum (23 cerradas, 26 dias); Rebote (25 cerradas, 26 dias); Cruce 10/30 + filtro (3 cerradas, 26 dias); Cruce 3/8 rapido (14 cerradas, 26 dias); Rebalanceo semanal (5 cerradas, 26 dias); Tendencia H1 (diaria) (0 cerradas, 26 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Aviso: solo hay 25.5 dias de datos; aun no hay base para concluir que una estrategia sea mejor.

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
