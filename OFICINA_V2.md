# Oficina 2.0 — propuesta independiente (dinero ficticio)

Esta rama no modifica ni sustituye la v5, las salas actuales, GitHub Pages o sus flujos programados. Se respeta `CRITERIOS.md` y la evaluación del 9-feb-2027. No se envían órdenes reales, no se usan claves y no se habilita ninguna tarea automática. El código es una primera implementación auditable, no una estrategia validada.

## Ejecutar en el PC sin pagar APIs

Requiere Python 3.10+; no hay dependencias externas. En la raíz del repositorio:

```bash
python -m unittest discover -p "test_*.py" -q
python -m oficina_v2 --mode demo --dashboard oficina_v2/panel.html
```

La demo usa precios **inventados**, crea su propia base SQLite local, muestra el libro contable y genera el panel HTML. Abre `oficina_v2/panel.html` en el navegador. Es una página local, no la web publicada. Cada modo tiene una base diferente; la demo no se convierte en paper.

En el ordenador, para observar el mercado actual **sin comprar ni vender**:

```bash
python -m oficina_v2 --mode shadow --dashboard oficina_v2/panel.html
```

Shadow consulta solo endpoints públicos GET de Kraken (velas cerradas, profundidad y mínimos). Se ejecuta una ronda por llamada; no necesita credenciales. Si falla una API o hay cotizaciones/velas inválidas, registra el rechazo y no opera. No reconstruye operaciones atrasadas. El supervisor local opcional puede observar por hora y avisar de fallos: `python -m oficina_v2.watch`. Se detiene con Ctrl+C o con STOP. No instala tareas ni servicios y no usa GitHub Actions para ejecutar agentes 2.0.

Para ver el hash de configuración:
```bash
python -c "from oficina_v2.engine import Config; print(Config().digest())"
```

El modo paper (solo virtual) está bloqueado hasta el 9-feb-2027 UTC y requiere una aprobación explícita por escrito en un JSON local con `hypothesis: "regime-consensus-v1"`, `config_sha256` exacto y `approved: true`. La barrera de fecha es un mínimo, **no una autorización para ignorar la regla de parada**: antes de crear ese JSON debe terminar el análisis v5, aprobarse una nueva hipótesis y quedar registrados sus criterios. No aprobar simplemente porque la demo funcione. El archivo de aprobación no se sube a GitHub.

## Componentes

- `market.py`: validez de datos, velas horarias consecutivas, mínimos y precisión de órdenes, cotizaciones con profundidad. BTC/EUR y ETH/EUR solamente.
- `execution.py`: orden ficticia de mercado, consumo de niveles, spread e impacto, comisión, rechazo de órdenes por cantidades insuficientes o liquidez. No existe cliente privado. La comisión de 0,8 % es un **supuesto configurable conservador**, no una verificación de tarifa vigente. Este módulo no simula órdenes maker ni ejecuciones parciales; para eso está `limitadas.py`.
- `strategy.py`: ejemplo de hipótesis transparente (régimen, volatilidad, tendencia y momentum). No es un modelo entrenado, no se autoajusta y no se propone como rentable.
- `engine.py`: SQLite transaccional, identificador único por vela y par, conciliación, costes, saldo, decisiones, referencias sincronizadas (efectivo, mantener y DCA), exposición conjunta, caída máxima y pérdida diaria. Parámetros iniciales de prueba: capital 90 €, ticket 10 €, exposición por activo 25 %, conjunta 50 %, pérdida diaria 4 %, caída máxima 12 %. Son decisiones de diseño provisionales, no límites recomendados para dinero real.
- `research.py`: prueba fija cronológica con ejecución en apertura siguiente, segmento diagnóstico y segmento reservado, comparación con efectivo, mantener, exposición aproximada, DCA, placebo por bloques temporales y costes adversos. Registra huella de datos y semilla. No optimiza parámetros ni promueve estrategias automáticamente.
- `advisor.py`: comentarios opcionales con Ollama local y contexto importado (noticias, macro y on-chain). No tiene acceso a órdenes.
- `dashboard.py`: resumen de resultados, exposición por posiciones, comisiones, PnL realizado/no realizado y auditoría de decisiones.

### Interruptor de emergencia

Frenos: la caída máxima y la pérdida diaria **bloquean compras pero permiten las ventas** que mande la señal (reducir riesgo). Solo el STOP lo bloquea todo, sea cual sea su motivo. Son dos estados distintos y persistentes (`halt_kind`: `ENTRADAS` o `STOP`); en una base anterior sin ese campo, cualquier motivo desconocido cuenta como STOP.

**Qué queda expuesto con el freno puesto.** El freno no liquida por su cuenta. La posición sigue abierta, y puede seguir perdiendo, si:
- la señal no manda vender (sigue en HOLD o BUY);
- la cotización está caducada, el libro no tiene liquidez o el impacto supera el máximo: no se fuerza la venta a un precio no fiable;
- el valor de la posición cae por debajo del mínimo del exchange, o queda un residuo no vendible.

Si la ronda se rechaza por datos no válidos, se puede reintentar en la misma hora. Si se rechaza la orden de un activo, no se reintenta hasta la vela siguiente.

Crear un archivo vacío `oficina_v2/STOP` antes de la próxima ronda (o cualquier ruta mediante `--stop-file`). Una vez detectado, el bloqueo es persistente en la base. No se fuerza una venta con precio no fiable. No hay reinicio automático ni bot con permiso para reactivar. Conservar la base como registro y revisar manualmente cualquier incidencia. El interruptor actúa en la siguiente llamada, no es un proceso en segundo plano.

### Bitvavo y comprobación en vivo

`--exchange bitvavo` usa las API públicas de Bitvavo (velas, libro y mínimos; sin claves). Cada exchange tiene su propia base (`shadow.sqlite` para Kraken, `shadow-bitvavo.sqlite` para Bitvavo), para no mezclar precios en la misma contabilidad.

```bash
python -m oficina_v2 --mode shadow --exchange bitvavo --dashboard oficina_v2/panel.html
python -m oficina_v2.comprobar_vivo      # reloj del servidor, frescura de velas, spread, mínimos y una ronda shadow en Kraken y Bitvavo
```

El flujo `v2_validacion.yml` hace esa misma comprobación en GitHub en cada PR que toque `oficina_v2/` (solo lectura; el resultado queda como artefacto).

### Órdenes limitadas y ejecuciones parciales

`limitadas.py` simula órdenes solo maker con contabilidad y base propias. **No está conectado al motor**: ninguna señal las usa y no hay comando que las active. Conectarlas sería cambiar la ejecución de la hipótesis y necesita acuerdo y registro previos.

- Se ejecuta solo si la barra **atraviesa** el precio (tocarlo no basta), al precio límite y nunca mejor.
- Tope de participación en el volumen de la barra, compartido entre las órdenes del par; lo que falta queda pendiente y reservado.
- Cuenta desde la primera hora completa y caduca al cabo de N barras. Si falta una barra, no se ejecuta nada.
- STOP persistente: cancela lo pendiente y no admite órdenes nuevas.
- `no_vendibles` avisa de las posiciones que una ejecución parcial deja por debajo del mínimo del exchange.

Límites: con velas de 1 h no se conoce el orden de los precios dentro de la hora ni la cola del libro; la hora incompleta en que se coloca o cancela no se simula; no se comprueba el escalón mínimo de precio; la comisión maker es un parámetro sin verificar.

### Investigación offline

Proporcionar CSV horario consecutivo con columnas `timestamp,open,close` (timestamp Unix de apertura en segundos; precios en EUR). Ejemplo:

```bash
python -m oficina_v2 --research camino/a/btc_horario.csv
```

El resultado es exploratorio. No hay prueba definitiva de significación: los bloques permutados controlan parte de la dependencia, pero no todos los sesgos. El laboratorio no tiene libros de órdenes históricos ni mínimos del pasado, usa supuestos de costes, prueba una moneda por archivo, no usa órdenes reales y no puede autorizar capital. No reutilizar el holdout para enseñar al algoritmo. Para un nuevo experimento: registrar hipótesis antes de mirar resultados, usar datos reservados nuevos y un identificador distinto.

### Ollama (opcional)

Si Ollama ya está instalado y en marcha en el PC (usa el primer modelo instalado, o el que indiques con `--ollama-model NOMBRE`):
```bash
python -m oficina_v2 --mode demo --ollama
```
El modelo se llama únicamente en localhost y genera texto, no acciones. Si no está instalado, no bloquea la simulación. Para añadir contexto, `--context oficina_v2/context.json` acepta una lista de objetos como:

```json
[
  {"category":"news","source":"fuente verificable","timestamp":"2026-12-30T12:00:00Z","text":"hecho documentado"},
  {"category":"onchain","source":"fuente verificable","timestamp":"2026-12-30T12:00:00Z","text":"métrica y unidad"}
]
```

Son datos ilustrativos; reemplazarlos por observaciones reales verificadas. No se han conectado todavía feeds automáticos ni verificado fuentes. El texto y el contexto jamás cambian las decisiones del motor.

## Próximos pasos sujetos a aprobación

- Validar API pública de Kraken en el PC y comprobar resultados reales de shadow (no se ha hecho una ronda real en este entorno).
- Validar los benchmarks sincronizados en shadow, añadir adaptador público Bitvavo y pruebas con datos históricos reales; no mezclar fechas ni exchanges.
- Archivar snapshots de profundidad para contrastar el modelo de órdenes limitadas (`limitadas.py`) con ejecuciones observables.
- Validar supervisor local prolongado; añadir alertas remotas, monitor persistente y recuperación con revisión humana.
- Añadir feeds públicos auditables de noticias, macro y on-chain, interfaz de registro/aprobación de hipótesis, y validación estadística temporal multiactivo con corrección de múltiples pruebas.
- Revisar dashboard con serie de patrimonio, desglose por activo y comparativas sincronizadas.
- Revisar hipótesis y límites antes de activar cualquier paper. No reescribir criterios de v5, no tocar sus bases, no publicar automáticamente.

Estas limitaciones se declaran explícitamente; ninguna prueba sintética demuestra rentabilidad futura.
