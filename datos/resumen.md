# Oficina de agentes (dinero ficticio)

Ultima actualizacion: 2026-12-03T06:17:47+00:00 UTC · Precio BTC/EUR: 51914 (Kraken)
En marcha desde: 2026-11-11T23:09:56+00:00 UTC (21.3 dias)
Monedas vigiladas: las 20 de mayor volumen contra EUR (con datos en esta ejecucion: 20) · cada agente puede tener hasta 2 a la vez, 5.00 EUR en cada una · los agentes de senales solo compran XBT, ETH
Sin agente principal: Tendencia H1 no paso la prueba historica (ver CRITERIOS.md y backtest_h1.md). Todos los agentes son exploratorios: que alguno gane puede ser casualidad.
Costes simulados por operacion: comision 0.40 % + deslizamiento 0.05 % (0.3 % en monedas de poco volumen) · limite de perdida diaria: 0.40 EUR

| Agente | Capital (EUR) | Resultado (EUR) | Resultado (%) | Dif. vs Comprar y mantener (EUR, desde su inicio) | Operaciones | Costes pagados (EUR) | Antes de costes (EUR) | Desde | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cruce 10/30 | 8.04 | -1.96 | -19.55 % | +0.25 | 33 | 0.68 | -1.27 | 2026-11-11 | Con ETH |
| Cruce 5/20 | 8.29 | -1.71 | -17.10 % | +0.50 | 56 | 1.15 | -0.56 | 2026-11-11 | En efectivo |
| Momentum | 8.32 | -1.68 | -16.76 % | +0.53 | 42 | 0.87 | -0.81 | 2026-11-11 | En efectivo |
| Rebote | 8.80 | -1.20 | -11.96 % | +1.01 | 44 | 0.92 | -0.27 | 2026-11-11 | Con ETH, XBT |
| Cruce 10/30 + filtro | 9.67 | -0.33 | -3.27 % | +1.88 | 6 | 0.13 | -0.19 | 2026-11-11 | En efectivo |
| Cruce 3/8 rapido | 9.53 | -0.47 | -4.65 % | +1.74 | 26 | 0.56 | +0.10 | 2026-11-11 | En efectivo |
| Rebote rapido | 8.77 | -1.23 | -12.27 % | +0.98 | 56 | 1.21 | -0.02 | 2026-11-11 | Con ETH, XBT |
| Rebalanceo semanal | 8.12 | -1.88 | -18.77 % | +0.33 | 5 | 0.04 | -1.83 | 2026-11-11 | Con ADA, ETH, SOL, XBT, XRP |
| Tendencia H1 (diaria) | 10.00 | +0.00 | +0.00 % | +2.21 | 0 | 0.00 | +0.00 | 2026-11-11 | En efectivo |
| Comprar y mantener (solo BTC) | 7.79 | -2.21 | -22.10 % | 0.00 | 1 | 0.04 | -2.17 | 2026-11-11 | Referencia |
| Comprar y mantener (cesta) | 7.81 | -2.19 | -21.89 % | +0.02 | 2 | 0.04 | -2.14 | 2026-11-11 | Referencia: 2 monedas del inicio a partes iguales |
| Mantener la cesta del Rebalanceo | 8.12 | -1.88 | -18.77 % | +0.33 | 5 | 0.04 | -1.83 | 2026-11-11 | Referencia del Rebalanceo: sus 5 monedas sin rebalancear |

Rebalanceo semanal frente a mantener sus mismas 5 monedas sin rebalancear: +0.00 EUR (la columna «Dif. vs Comprar y mantener» lo compara solo con BTC).

Regla de Tendencia H1 (diaria) (ultimo cierre diario): ETH cierre del 2026-12-02 1517.14 frente a media de 100 dias 2047.53 (debajo: fuera); XBT cierre del 2026-12-02 54287.00 frente a media de 100 dias 67828.05 (debajo: fuera).

Riesgo (calculado con el historial guardado):

| Agente | Caida maxima | Operaciones ganadoras | Operaciones perdedoras |
|---|---:|---:|---:|
| Cruce 10/30 | -20.00 % | 0 | 16 |
| Cruce 5/20 | -17.50 % | 4 | 24 |
| Momentum | -16.88 % | 1 | 20 |
| Rebote | -14.30 % | 6 | 15 |
| Cruce 10/30 + filtro | -3.59 % | 0 | 3 |
| Cruce 3/8 rapido | -7.20 % | 3 | 10 |
| Rebote rapido | -12.70 % | 11 | 16 |
| Rebalanceo semanal | -21.60 % | 0 | 0 |
| Tendencia H1 (diaria) | 0.00 % | 0 | 0 |
| Comprar y mantener | -23.70 % | 0 | 0 |

Caida maxima = lo que llego a perder cada agente desde su mejor momento. Una operacion cuenta cuando se cierra con su venta.

⚠ Aun sin datos suficientes (se exigen 30 operaciones cerradas y 21 dias): Cruce 10/30 (16 cerradas, 21 dias); Cruce 5/20 (28 cerradas, 21 dias); Momentum (21 cerradas, 21 dias); Rebote (21 cerradas, 21 dias); Cruce 10/30 + filtro (3 cerradas, 21 dias); Cruce 3/8 rapido (13 cerradas, 21 dias); Rebote rapido (27 cerradas, 21 dias); Rebalanceo semanal (0 cerradas, 21 dias); Tendencia H1 (diaria) (0 cerradas, 21 dias). Antes de eso, el resultado puede ser pura suerte. El 9-feb-2027 (90 dias) el que no llegue a 30 cerradas se declara «no evaluable con esta muestra» (CRITERIOS.md, seccion 5).

![Evolucion del capital](grafico.svg)

Aviso: solo hay 21.3 dias de datos; aun no hay base para concluir que una estrategia sea mejor.

Una estrategia solo merece dinero real si supera de forma sostenida a 'Comprar y mantener' durante semanas.
Probar muchas monedas y estrategias aumenta la probabilidad de que alguna parezca buena solo por casualidad.
Estos resultados no garantizan beneficios futuros.
