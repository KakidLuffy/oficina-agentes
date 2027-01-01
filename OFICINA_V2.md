# Oficina 2.0 — propuesta independiente (dinero ficticio)

Esta rama no modifica ni sustituye la v5, las salas actuales, GitHub Pages o sus flujos programados. Se respeta `CRITERIOS.md` y la evaluación del 9-feb-2027. No se envían órdenes reales, no se usan claves y no se habilita ninguna tarea automática. El código es una primera implementación auditable, no una estrategia validada.

## Ejecutar en el PC sin pagar APIs

Requiere Python 3.10+; no hay dependencias externas. En la raíz del repositorio:

```bash
python -m unittest discover -p "test_*.py" -q
python -m oficina_v2 --mode demo --dashboard oficina_v2/panel.html
```

El modo predeterminado es **shadow** (solo lectura de datos públicos). Es necesario pedir `--mode demo` expresamente para usar precios inventados. La demo usa precios **inventados**, crea su propia base SQLite local, muestra el libro contable y genera el panel HTML. Abre `oficina_v2/panel.html` en el navegador. Es una página local, no la web publicada. Cada modo tiene una base diferente; la demo no se convierte en paper.

En el ordenador, para observar el mercado actual **sin comprar ni vender**:

```bash
python -m oficina_v2 --mode shadow --dashboard oficina_v2/panel.html
```

Shadow consulta solo endpoints públicos GET de Kraken (velas cerradas, profundidad y mínimos). Se ejecuta una ronda por llamada; no necesita credenciales. Si falla una API o hay cotizaciones/velas inválidas, registra el rechazo y no opera. No reconstruye operaciones atrasadas. El supervisor local opcional puede observar por hora y avisar de fallos: `python -m oficina_v2.watch`. Se detiene con Ctrl+C o con STOP. No instala tareas ni servicios y no usa GitHub Actions para ejecutar agentes 2.0. Por defecto, cada supervisor escribe en su propio `oficina_v2/panel-kraken.html` o `panel-bitvavo.html` y `alerts-kraken.json` o `alerts-bitvavo.json`. Las rutas explícitas `--dashboard` y `--alerts` siguen teniendo prioridad; no compartirlas entre procesos. El STOP por defecto sigue siendo común a ambos, salvo `--stop-file` explícito. No cambia la ubicación de los paneles generados mediante el comando directo.

Para ver el hash de configuración:
```bash
python -c "from oficina_v2.engine import Config; print(Config().digest())"
```

El modo paper está **bloqueado en CLI y motor**, incluso después del 9-feb, porque la hipótesis `regime-consensus-v1` fue descartada. No se puede aprobar mediante un JSON ni por fecha; la infraestructura queda en demo/shadow. Cualquier futuro diseño debe cumplir §9 y tener una revisión y aprobación independientes.

## Componentes

- `market.py`: validez de datos, velas horarias consecutivas, mínimos y precisión de órdenes, cotizaciones con profundidad. BTC/EUR y ETH/EUR solamente.
- `execution.py`: orden ficticia de mercado, consumo de niveles, spread e impacto, comisión, rechazo de órdenes por cantidades insuficientes o liquidez. No existe cliente privado. La comisión de 0,8 % es un **supuesto configurable conservador**, no una verificación de tarifa vigente. Este módulo no simula órdenes maker ni ejecuciones parciales; para eso está `limitadas.py`.
- `strategy.py`: ejemplo de hipótesis transparente (régimen, volatilidad, tendencia y momentum). No es un modelo entrenado, no se autoajusta y no se propone como rentable.
- `engine.py`: SQLite transaccional, identificador único por vela y par, conciliación, costes, saldo, decisiones, referencias sincronizadas (efectivo, mantener y DCA), exposición conjunta, caída máxima y pérdida diaria. Parámetros iniciales de prueba: capital 90 €, ticket 10 €, exposición por activo 25 %, conjunta 50 %, pérdida diaria 4 %, caída máxima 12 %. Son decisiones de diseño provisionales, no límites recomendados para dinero real.
- `research.py`: prueba fija cronológica con ejecución en apertura siguiente, segmento diagnóstico y segmento reservado, comparación con efectivo, mantener, exposición aproximada, DCA, placebo circular con igual número de órdenes y costes adversos. Registra huella de datos y semilla. No optimiza parámetros ni promueve estrategias automáticamente.
- `advisor.py`: comentarios opcionales con Ollama local y contexto importado (noticias, macro y on-chain). No tiene acceso a órdenes.
- `dashboard.py`: resumen de resultados, exposición por posiciones, comisiones, PnL realizado/no realizado y auditoría de decisiones.

### Interruptor de emergencia

Frenos: la caída máxima y la pérdida diaria **bloquean compras pero permiten las ventas** que mande la señal (reducir riesgo). Solo el STOP lo bloquea todo, sea cual sea su motivo. La caída máxima se comprueba antes de cada compra, no solo al empezar la ronda. Ningún freno garantiza una pérdida máxima: un salto de precio puede superarlo. Son dos estados distintos y persistentes (`halt_kind`: `ENTRADAS` o `STOP`); en una base anterior sin ese campo, cualquier motivo desconocido cuenta como STOP.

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
- Tope de participación en el volumen de la barra, compartido entre las órdenes del par; lo que falta queda pendiente y reservado. Por defecto (`modelo="rango"`) solo cuenta la parte del rango de la barra más allá del límite; `modelo="total"` cuenta todo el volumen y es optimista.
- El precio debe respetar el escalón del exchange (`tick_size` en Kraken, `tickSize` en Bitvavo). Si no se conoce, se rechaza.
- Cuenta desde la primera hora completa y caduca al cabo de N barras. Si falta una barra, no se ejecuta nada.
- STOP persistente: corta lo pendiente y no admite órdenes nuevas. Cancelar o parar tarde **no borra** ejecuciones de horas ya cerradas: la orden sale en `sin_conciliar` hasta que `procesar` las revise.
- Las horas interiores sin vela se rellenan con volumen 0 y se listan en `barras_imputadas`: es una imputación, no una prueba de que nadie operara.
- `conciliar()` rehace saldo, posiciones y órdenes desde las ejecuciones y devuelve las discrepancias.
- `python -m oficina_v2.demo_limitadas`: demo con precios inventados que compara los dos modelos de volumen. No mide rentabilidad.
- `no_vendibles` avisa de las posiciones que una ejecución parcial deja por debajo del mínimo del exchange.

Límites: con velas de 1 h no se conoce el orden de los precios dentro de la hora ni la cola del libro; la hora incompleta en que se coloca o cancela no se simula; el reparto uniforme del volumen es un supuesto, así que `rango` es más prudente que `total` pero **no** es una cota inferior de lo que se ejecutaría de verdad; las barras imputadas no son datos reales y no sirven para inferencia; la comisión maker es un parámetro sin verificar (las API públicas no la dan).

### Investigación offline

Proporcionar CSV horario consecutivo con columnas `timestamp,open,close` (timestamp Unix de apertura en segundos; precios en EUR). Ejemplo:

```bash
python -m oficina_v2 --research camino/a/btc_horario.csv
```

El resultado es exploratorio. No hay prueba definitiva de significación: el placebo circular controla la exposición y el número de órdenes, pero no todos los sesgos. Mirar `placebo_min_p`: es el p más bajo alcanzable con los controles disponibles. Si el tramo reservado empieza sin posición y acaba con una abierta, quedan muy pocos (uno menos que el número de entradas) y, tras corregir por Holm, puede ser imposible superar el azar. El laboratorio no tiene libros de órdenes históricos ni mínimos del pasado, usa supuestos de costes, prueba una moneda por archivo, no usa órdenes reales y no puede autorizar capital. No reutilizar el holdout para enseñar al algoritmo. Para un nuevo experimento: registrar hipótesis antes de mirar resultados, usar datos reservados nuevos y un identificador distinto.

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

Son datos ilustrativos; reemplazarlos por observaciones reales verificadas. Para fuentes públicas automáticas, ver `--public-context`. El texto y el contexto jamás cambian las decisiones del motor.

## Próximos pasos sujetos a aprobación

- Validar API pública de Kraken en el PC y comprobar resultados reales de shadow (no se ha hecho una ronda real en este entorno).
- Validar los benchmarks sincronizados en shadow, añadir adaptador público Bitvavo y pruebas con datos históricos reales; no mezclar fechas ni exchanges.
- Archivar snapshots de profundidad para contrastar el modelo de órdenes limitadas (`limitadas.py`) con ejecuciones observables.
- Validar supervisor local prolongado; añadir alertas remotas, monitor persistente y recuperación con revisión humana.
- Añadir feeds públicos auditables de noticias, macro y on-chain, interfaz de registro/aprobación de hipótesis, y validación estadística temporal multiactivo con corrección de múltiples pruebas.
- Revisar dashboard con serie de patrimonio, desglose por activo y comparativas sincronizadas.
- Revisar hipótesis y límites antes de activar cualquier paper. No reescribir criterios de v5, no tocar sus bases, no publicar automáticamente.

Estas limitaciones se declaran explícitamente; ninguna prueba sintética demuestra rentabilidad futura.

## Cierre de auditoría de ChatGPT (1-ene-2027)

- El resultado multiactivo ya registrado en `OFICINA_V2_RESULTADO_MULTIACTIVO.md` permanece intacto. Su placebo por bloques era sesgado por mayor rotación; no se repite el holdout. La revisión futura **diagnóstica** conserva la exposición y el número de órdenes lineales, muestrea desplazamientos circulares sin reemplazo, y cuenta empates en contra de la hipótesis. No garantiza independencia ni estacionariedad. El comando multiactivo antiguo queda bloqueado para evitar reevaluar los datos reservados.
- `--public-context` consulta fuentes públicas GET fijas (BCE: noticias y EUR/USD; sitio oficial bitcoincore.org: publicaciones y avisos; mempool.space: estimaciones de comisiones de red). No requiere claves; límites de tamaño/tiempo, sin redirecciones, fuente y fecha, datos antiguos marcados y errores por fuente. Son contexto **informativo**, no indicadores de compra. No se consultan automáticamente salvo opción explícita.
- Panel: curvas con tiempo real del eje x para referencias virtuales sincronizadas, posiciones y mínimos estimados, aviso de datos caducados y ventas rechazadas. Las referencias shadow también son ficticias. Valor de posición al precio medio; mínimo estimado al bid, no garantía de ejecución.
- `--alerts RUTA` escribe un JSON local de alertas; `watch.py --exchange bitvavo --public-context` supervisa shadow con rutas absolutas y mercado separado. No envía notificaciones externas.
- Identidad del exchange guardada en SQLite; para una base antigua sin identidad verificada, iniciar una base nueva (no se modifica la vieja).
- `hypotheses.register(path, spec)` es un registro local provisional **sin ejecución**, no un permiso: exige ventana futura no solapada, reglas, métricas, referencia, fuente y aprobación declarada. Máximo provisional de 3 registros por trimestre, nada de estrategias técnicas de corto plazo; necesita revisión de Ismael/Claude y evidencia Git antes de cualquier nuevo estudio. No implementa optimización ni promoción automática.
- El módulo de limitadas sigue aislado: atravesar el límite es conservador respecto a tocarlo, pero no demuestra cola, volumen a ese precio ni tarifa maker. No se activa sin una revisión específica.
- Validación: 157 pruebas locales con fixtures. Las fuentes públicas nuevas se prueban en CI de solo lectura y guardan sus errores por fuente. Ollama en el PC del usuario no se ha probado aquí.

Fuentes públicas documentadas:
- https://www.ecb.europa.eu/home/html/rss.en.html
- https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html
- https://bitcoincore.org/en/rss/
- https://mempool.space/docs/api/rest

### Panel para principiantes (T5)

El panel de solo lectura distingue shadow y demo, indica el exchange, las cotizaciones BTC/ETH (precio medio entre mejor compra y venta) recibidas y su fecha y caducidad; si no recibe datos válidos muestra «Sin datos». No hace peticiones desde el navegador ni lleva scripts: se recarga sola cada 60 s y enseña la última ronda. Para que haya rondas nuevas, dejar en marcha `python -m oficina_v2.watch --interval 300` (una cada 5 min). Para precios en directo está la web (`oficina_v2/web/index.html`). Las fichas corresponden a módulos existentes, no a agentes activos. Observar no entrena el sistema. Las rutas por exchange y el bloqueo de paper no cambian.

### Web con precios en directo (T7)

`oficina_v2/web/index.html` es un único archivo autónomo, separado de la web de la oficina original. Muestra BTC y ETH de Kraken y Bitvavo desde sus WebSocket públicos, se actualiza sola y se adapta al móvil.

- Solo lectura: no pide claves, no guarda nada y no envía órdenes. La política CSP solo permite su propio código y conectar con `ws.kraken.com` y `ws.bitvavo.com`.
- Solo cuenta como actual una cotización de ese par recibida por la conexión abierta hace 30 s o menos (la vigencia del motor). Al cortarse, al reconectar, con el mercado de Kraken parado o si cambia el reloj, se retira. El último precio queda como historia, con su hora.
- Los latidos de Kraken no renuevan nada. Si un par lleva 12 s sin cambios, la web vuelve a pedir su cotización.
- La caducidad se mide desde que llega el mensaje: un retraso dentro del propio exchange no se detecta.
- Cinco salas dibujadas: las de Kraken y Bitvavo se encienden solo si reciben precios; las demás muestran su estado fijo (bloqueo, descartada, sin instalar).
- Para alojarla: subir `index.html` y `_headers` (cabeceras de seguridad que entienden Cloudflare Pages y Netlify).
- No muestra el estado del observador local (rondas, señales): eso está en el panel del PC.
- Los límites de riesgo salen de `Config`. Tras cambiar `plantilla.html`, `estilo.css`, `vivo.js` o `Config`: `python -m oficina_v2.web.construir` (una prueba falla si se olvida).
- `v2_validacion.yml` la abre en Chrome a 360 px y exige precios reales de los dos exchanges, comparados con la API REST; después corta la red y exige que los precios desaparezcan y vuelvan. Las capturas quedan en el artefacto.
- Publicarla es decisión de Ismael: GitHub Pages de este repositorio ya lo usa la oficina original.
