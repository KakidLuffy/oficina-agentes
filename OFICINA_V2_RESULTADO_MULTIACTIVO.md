# Oficina 2.0 · Resultado de la investigación multiactivo (dinero ficticio)

Ejecutado: 2026-12-31 08:00 UTC · datos: Bitvavo, velas de 1 h en EUR, 2023-01-01 → 2026-12-31 · 2000 permutaciones, semilla 20261231, Holm entre 5 activos · prerregistro: OFICINA_V2_INVESTIGACION.md

**Conclusión: regime-consensus-v1 DESCARTADA en los 5 activos.**

Rentabilidades en % sobre 100 del tramo reservado (40 % final), con costes.

| Activo | Velas | Huecos | Estrategia | Mantener igual peso | Mantener 25 % | DCA semanal | Costes duros | Exposición | Órdenes | p | p Holm | Veredicto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| BTC | 35040 | 96 | -22.47 | -3.50 | -12.85 | -50.66 | -36.82 | 6.9 % | 84 | 0.0005 | 0.0025 | **DESCARTADO** |
| ETH | 35040 | 99 | -29.81 | -3.11 | -9.11 | -36.63 | -46.02 | 8.7 % | 108 | 0.0005 | 0.0025 | **DESCARTADO** |
| SOL | 35040 | 97 | -35.11 | -5.70 | -15.95 | -59.26 | -51.26 | 9.1 % | 118 | 0.0005 | 0.0025 | **DESCARTADO** |
| XRP | 35040 | 95 | -26.14 | -4.61 | -16.34 | -65.94 | -43.24 | 7.2 % | 108 | 0.0005 | 0.0025 | **DESCARTADO** |
| ADA | 35040 | 98 | -28.78 | -6.36 | -20.58 | -79.45 | -45.24 | 8.0 % | 108 | 0.0005 | 0.0025 | **DESCARTADO** |

Criterio: gana dinero **y** supera a mantener con el mismo peso medio **y** p Holm < 0,05.
Aunque saliera PROMETEDOR, no autoriza paper ni dinero real (CRITERIOS.md §9).

## Nota de la revisión (añadida después de ver el resultado; no cambia el veredicto)

- **El placebo de `research.py` está sesgado a favor de la estrategia.** Barajar bloques de 24 h de la serie de pesos rompe los tramos y **duplica el número de operaciones** (en una serie parecida a la real: 78 cambios → 155 de media). Así, «el azar» paga el doble de costes y pierde más. Por eso los 5 activos salen con percentil 1,0000 aunque la estrategia pierda entre un 22 % y un 35 %. **La condición 3 no es fiable**, pero el veredicto no cambia: las condiciones 1 (ganar dinero) y 2 (superar a mantener con el mismo peso) fallan en todos los activos con mucho margen.
- Propuesta para `research.py`: placebo por **desplazamiento circular** de la serie de pesos, que conserva exactamente la exposición, la duración de los tramos y el número de operaciones.
- Los costes explican la mayor parte de la pérdida: unas 42 idas y vueltas con un 0,8 % + 0,1 % por lado son unos 19 € de los −22 € de BTC. Con comisiones reales más bajas (0,25–0,40 %) perdería menos, pero seguiría por debajo de mantener con el mismo peso [Probable].
- Velas descargadas: 34.941–34.945 por activo; huecos rellenados: 95–99 (0,3 %), por debajo del límite del 1 %.
