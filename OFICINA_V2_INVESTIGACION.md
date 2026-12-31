# Oficina 2.0 · Investigación histórica multiactivo (prerregistro)

Registrado el 31-dic-2026, **antes de descargar los datos y de ejecutar nada**. Dinero ficticio. No toca la v5, CRITERIOS.md ni `main`.
Se ejecuta **una sola vez**. Cualquier cambio de hipótesis, parámetros, activos o periodo sería otra investigación con su propio registro.

## Hipótesis
`regime-consensus-v1` exactamente como está en `oficina_v2/strategy.py` (media de 20 h frente a 120 h, momentum de 24 h y volatilidad),
con `research.research()` sin cambios: decisión con la vela anterior y ejecución en la apertura siguiente, peso del 25 % al comprar, comisión del 0,8 %
y deslizamiento del 0,1 %, 60 % diagnóstico + 40 % reservado, y placebo por bloques de 24 h.

## Datos
- Velas de 1 h de **Bitvavo** en EUR (API pública), del **1-ene-2023 00:00 UTC al 31-dic-2026 00:00 UTC**.
- Activos (5, fijados ahora): **BTC, ETH, SOL, XRP, ADA**.
- Horas sin vela (sin operaciones): se rellenan con el cierre anterior (apertura = cierre = cierre previo) y se cuentan. Si a un activo le falta más del 1 % de las horas, se excluye y se dice.

## Criterio (por activo, en el tramo reservado)
Un activo es **PROMETEDOR** solo si cumple las tres:
1. Rentabilidad del tramo reservado **> 0** (con costes).
2. Rentabilidad **> «mantener con el mismo peso medio»** (`hold_matched_weight`).
3. Placebo con **2.000** permutaciones (semilla 20261231): p = ((1 − percentil) · N + 1) / (N + 1), corregido por **Holm** entre los 5 activos, **< 0,05**.

La hipótesis solo tiene indicios si al menos un activo es PROMETEDOR. Aun así **no autoriza paper ni dinero real**: según CRITERIOS.md §9 este tipo
de estrategia (técnica, a corto plazo, en velas de horas) queda cerrada si el 9-feb-2027 no hay ningún PASA en la v5.
Se informa también del escenario de costes duros (`stress_costs`) y de la DCA, sin que cuenten para el criterio.
