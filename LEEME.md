# Oficina de agentes en la nube (gratis, sin tu PC)

Diez agentes de trading con **dinero ficticio** (10 € cada uno, 100 € en total) que se ejecutan **cada hora en los servidores de GitHub**, con precios reales de Kraken. Desde el 11-nov-2026 solo **compran BTC y ETH** (antes operaban las 20 monedas de mayor volumen contra el euro; las que aún tienen se venden con su regla normal), porque el deslizamiento y el número de operaciones en monedas pequeñas se comían el capital. Los resultados se guardan solos en este repositorio y se ven en un panel web. El ordenador puede estar apagado.

**Es una simulación:** no opera en ningún exchange ni toca dinero real, y nada de esto garantiza beneficios.

## Qué hay en el repositorio

| Archivo | Para qué sirve |
|---|---|
| `agentes_nube.py` | El programa: un paso por ejecución (descarga precios, decide, anota). |
| `informe.py` | Calcula la caída máxima, las operaciones ganadoras/perdedoras y el gráfico del resumen. |
| `.github/workflows/agentes.yml` | La orden que ejecuta el programa cada hora (minutos 17 y 47, como respaldo). |
| `comparar_estrategias.py` y `.github/workflows/comparar.yml` | Comparador manual de estrategias sobre el historial de BTC/EUR (se lanza a mano desde Actions). |
| `laboratorio.py` y `.github/workflows/laboratorio.yml` | El laboratorio: prueba 101 variantes de estrategias con años de historia y las examina (ver más abajo). **Parado desde el 14-dic-2026** por la regla de parada (CRITERIOS.md §9); solo se lanza a mano. |
| `.github/workflows/pruebas.yml` | Pasa todas las pruebas (`test_*.py`) cada vez que se sube código. |
| `sala_bitvavo.py` y `.github/workflows/bitvavo.yml` | Sala Bitvavo (CRITERIOS.md §11): compra semanal frente a todo de golpe, 90 € cada una, con precios, comisión y mínimos reales de Bitvavo. Cada 30 minutos (lo lanza el relojero; cada 6 horas como respaldo). Datos en `datos_bitvavo/`; en el panel, botón «Sala Bitvavo». No es trading activo. |
| `informe_final.py` y `.github/workflows/informe_final.yml` | Informe final (CRITERIOS.md §12): se genera solo y una vez el 9-feb-2027 en `datos/informe_final.md`. Vista previa: `python informe_final.py --borrador`. |
| `index.html` | El panel «Sala de trading», publicado con GitHub Pages. |
| `manifest.webmanifest`, `icon-192.png`, `icon-512.png` | Permiten instalar el panel en la pantalla de inicio del móvil. |
| `director.py` y `.github/workflows/director.yml` | El director: tras cada ejecución de los agentes o del laboratorio revisa los datos y escribe el parte, la memoria y las propuestas. |
| `diagnostico.py` (lo lanza el workflow del director) | Diagnóstico de la señal (CRITERIOS.md §8): separa «estar en efectivo» de «la señal acierta» y compara cada agente con 2.000 agentes que hacen las mismas operaciones entrando al azar. Escribe `datos/diagnostico.md`. Solo mide, no opera. |
| `laboratorio_h2.py` y `.github/workflows/laboratorio_h2.yml` | Hipótesis H2 (CRITERIOS.md §10): tendencia semanal de baja rotación en BTC y ETH, examinada una sola vez con años de datos de Coinbase. Escribe `datos/laboratorio_h2.md`. No opera. |
| `EQUIPO.md` | Carta del equipo: quién hace qué, qué necesita tu aprobación y qué está prohibido. |
| `datos/` | Resultados: `resumen.md`, `estado.json`, `historial_v2.csv`, `operaciones.csv`, `grafico.svg`, `laboratorio.json`, `laboratorio.md`, `parte_director.json` y `.md`, `memoria.jsonl` y `.md`, `propuestas.md` y `director_estado.json`. El `historial.csv` antiguo (4 agentes) se conserva sin tocar. |
| `comparacion/` | Resultado del comparador (`comparacion.md` y `.csv`). |

## Los agentes

| Agente | Qué hace |
|---|---|
| Cruce 10/30 y Cruce 5/20 | Compran cuando la media corta cruza por encima de la larga y venden al revés. |
| Momentum | Compra si el precio sube más de un 1,2 % en 12 horas y vende si baja otro tanto. |
| Rebote | Compra cuando el precio cae un 1,5 % bajo su media de 20 horas y vende al recuperarla. |
| Cruce 10/30 + filtro | Como el Cruce 10/30, pero solo compra si el precio está por encima de su media de 200 horas (tendencia alcista). |
| Consenso 2 de 3 | Compra cuando al menos 2 de las 3 reglas de tendencia (Cruce 10/30, Cruce 5/20, Momentum) coinciden. |
| Cruce 3/8 rapido | Como el cruce de medias, pero con medias de 3 y 8 horas: reacciona en pocas horas y opera mucho más. |
| Momentum rapido | Compra si el precio sube un 0,6 % en 4 horas; vende si baja un 0,6 %. |
| Rebote rapido | Compra si el precio cae un 0,8 % bajo su media de 8 horas; vende al volver a la media. |
| Tendencia H1 (diaria) | Solo BTC y ETH, con velas diarias: está dentro si el cierre del día supera la media de 100 días y sale cuando cae por debajo. Reglas de riesgo de JANUS Crypto: 2,50 € por moneda como máximo (25 %, 50 % en total), stop que limita cada operación a perder 0,20 € (2 % del capital), no compra si el mes va un 6 % abajo y se apaga si cae un 15 % desde su máximo. Opera pocas veces al mes. |

Los agentes deciden solo cuando se cierra una vela de 1 hora, así que pueden pasar horas sin ninguna operación.

## La Sala abierta (simulación aparte, desde el 13-nov-2026)

Dos agentes más, separados de la oficina principal (que no cambia): «Sala: Cruce 10/80 + filtro» y «Sala: Ruptura 40/20 + filtro», las dos ideas «POSIBLE» del laboratorio v2. Pueden comprar **todas las monedas de la oficina** (las 20 de mayor volumen contra el euro en Kraken), con velas de 4 h de Kraken (2,50 € por compra, hasta 4 a la vez). Se comparan con mantener BTC y con mantener la cesta inicial a partes iguales. Se ven en el panel con el botón **«Sala abierta»** de arriba. Programa: `sala_abierta.py`; resultados en `datos_sala/resumen.md`; reglas en `CRITERIOS.md`, secciones 7 y 7.1. No se juzgan antes de 90 días y 30 operaciones cerradas, y aunque ganen no pasan a ser agente principal.

## El laboratorio (analistas de estrategias)

Un grupo de seis analistas (tendencia, filtros, rebote, volatilidad, salidas con stop/objetivo y fuerza relativa frente a BTC) probaba cada lunes (hasta el 14-dic-2026) 101 variantes de estrategias sobre **todo el historial de Coinbase** en euros (12 monedas, desde que existe cada una, velas de 6 horas y de 1 día), con los mismos costes que la simulación (comisión 0,40 % + deslizamiento). Las reglas exactas están en `CRITERIOS.md`, sección 4 (laboratorio v2, desde el 12-nov-2026).

1. **Examen año a año:** se eligen las 12 mejores variantes con un año (entrenamiento) y se las examina con el año siguiente, avanzando año por año.
2. **Aprobar un año:** en cada serie hace falta al menos 2 operaciones, superar a «mantener con la misma exposición media» y no caer más que comprar y mantener. El año se aprueba con el 60 % de las series.
3. **Candidata:** aprueba al menos el 60 % de los años y gana dinero de media. Las velas de 1 día y de 6 h se juzgan por separado.
4. **Control del azar:** se calcula cuántas candidatas saldrían por pura casualidad. Si no hay claramente más, el veredicto es «ruido».
5. **Director:** el veredicto (POSIBLE, RUIDO o NINGUNA) aparece en el panel, en la vista **Laboratorio**, y en el informe diario.

Modo «propone, no ejecuta»: las candidatas **no operan solas**. Si alguna se repite varias semanas, se puede añadir como agente nuevo en simulación y aplicarle el mismo criterio de 3 semanas y 30 operaciones. Se lanza a mano desde **Actions → Laboratorio de estrategias (parado) → Run workflow**.

## El director

Después de cada ejecución de los agentes (y del laboratorio), el director, que **solo lee y resume**, hace cuatro cosas:

1. **Revisa los datos:** comprueba que están al día, que las cuentas cuadran, que no hay precios raros y que se respetan los límites. Si algo falla, el parte lo dice antes de que te fíes de las cifras.
2. **Escribe el parte del día** (`datos/parte_director.md`): capital, mejor y peor agente, avisos de riesgo y cuánto le falta a cada agente para ser evaluable (21 días y 30 cierres). Se ve en el panel, debajo de «De un vistazo».
3. **Anota en la memoria compartida** (`datos/memoria.md`) las reglas y el registro de decisiones: agentes que se apagan, agentes que ya son evaluables, veredictos del laboratorio.
4. **Prepara las propuestas** (`datos/propuestas.md`): las candidatas del laboratorio con cuántas semanas seguidas aparecen. Para aprobar o rechazar una, díselo a Claude o crea `datos/aprobaciones.txt` con líneas como `aprobar: Cruce 15/20`.

Para activarlo hay que subir `director.py` y crear `.github/workflows/director.yml`. Se puede lanzar a mano desde **Actions → Director de la oficina → Run workflow**.

## Ver los resultados

- **Panel web:** `https://kakidluffy.github.io/oficina-agentes/`. Aldea pixel-art con los agentes (con aviso «LISTO» cuando cierran una operación ganadora y su última operación), laboratorio, parte del director, ranking, mercado en vivo con gráficas de velas, operaciones, informe y control. Se puede guardar en marcadores o instalar en el móvil («Añadir a pantalla de inicio»).
- **Resumen en texto:** abre `datos/resumen.md` en el repositorio.
- **Informe diario:** una tarea programada lee estos datos cada mañana y te manda un resumen corto.

## Montarlo desde cero (paso a paso)

No hace falta instalar nada ni usar la terminal.

1. **Crea una cuenta en github.com** (gratis) y un repositorio llamado `oficina-agentes`.
2. **Sube los archivos:** **Add file → Upload files** con `agentes_nube.py`, `informe.py`, `comparar_estrategias.py`, `laboratorio.py` e `index.html`.
3. **Crea las órdenes de ejecución:** **Add file → Create new file**, con el nombre `.github/workflows/agentes.yml`, y pega el contenido de `agentes.yml`. Repite con `.github/workflows/comparar.yml` y `.github/workflows/laboratorio.yml`.
4. **Pruébalo a mano:** pestaña **Actions → Agentes de trading (simulación) → Run workflow**. Tras un minuto debe salir un círculo verde y aparecer la carpeta `datos`.
5. **Activa el panel (opcional):** **Settings → Pages → Source: Deploy from a branch → main / (root) → Save**. En uno o dos minutos estará en `https://TU-USUARIO.github.io/oficina-agentes/`.

A partir de ahí corre solo. Si cambias `agentes_nube.py`, se ejecuta de nuevo automáticamente.

## Costes y límites simulados

- Cada operación paga una **comisión del 0,40 %** (la tarifa «maker» de Kraken Pro en su nivel más bajo; con órdenes a mercado sería la «taker», 0,80 %) y un **deslizamiento** del 0,05 % (0,3 % en monedas de poco volumen). Ida y vuelta, una operación cuesta alrededor de un 1 %: por eso una estrategia que opera mucho necesita ganar mucho para compensar. Cada operación guarda en `operaciones.csv` su **motivo** (señal, stop u objetivo) y su **coste** en euros.
- **Reparto:** cada agente invierte 2 € por moneda y puede tener hasta 5 a la vez.
- **Límite de pérdida diaria:** si un agente pierde 0,40 € (un 4 %) en un día, no vuelve a comprar ese día. Si baja de 7 € (un 30 % de pérdida), se apaga.
- **Más monedas:** el número de monedas vigiladas se cambia con `TOP_MONEDAS`. Subirlo alarga la ejecución y aumenta la probabilidad de que alguna estrategia parezca buena solo por azar.

## Qué esperar (y cuándo fiarse)

- **Un agente solo es evaluable con al menos 30 operaciones cerradas y 3 semanas de simulación.** Hasta entonces el resumen y el panel muestran un aviso ⚠: el resultado puede ser pura suerte.
- **El criterio para seguir:** que un agente supere a «Comprar y mantener» de forma sostenida, después de costes. Cada agente se compara con comprar BTC el día en que él empezó. Si ninguno lo consigue, la conclusión válida es que esas estrategias no sirven, y no habrás perdido dinero real.
- **Cuantas más estrategias y monedas pruebas, más fácil es que alguna salga bien por casualidad.** Tómalo como candidato, no como prueba.
- Las ejecuciones de GitHub pueden retrasarse o saltarse alguna vez; el programa procesa las velas pendientes en orden.

## Cosas que conviene saber

- **Repositorio público:** el informe diario y el panel lo leen sin claves. Por eso **nunca subas claves ni contraseñas de ningún exchange**; este programa no las usa ni las necesita.
- **Gratis con condiciones.** En repositorios públicos GitHub no cobra las ejecuciones. Comprueba las condiciones actuales en la documentación de GitHub.
- **Tareas programadas desactivadas.** GitHub puede desactivarlas tras un periodo largo sin actividad en el repositorio. Si las ejecuciones dejan de aparecer, entra en **Actions** y reactiva el flujo con un clic.
- **GitHub se retrasa con los horarios.** El programa está puesto cada 30 minutos, pero GitHub lo lanza a menudo cada 2 a 6 horas. El código recupera las velas atrasadas en orden, así que no se rompe nada, pero los agentes deciden tarde. Para que las rondas sean puntuales está el relojero (ver «Rondas puntuales: el relojero» más abajo).
- **Para pararlo:** **Actions → Agentes de trading (simulación) → ⋯ → Disable workflow**.
- **Reiniciar desde cero:** borra la carpeta `datos` y deja que se ejecute de nuevo. Los agentes empiezan otra vez con 10 € (si cambias el capital en el código, la simulación anterior se archiva sola en `datos/archivo_…`).

## Rondas puntuales: el relojero

GitHub retrasa las tareas programadas, así que `.github/workflows/relojero.yml` se queda despierto casi 6 horas y lanza la ronda de los agentes en los minutos 17 y 47 de cada hora. Al terminar se vuelve a lanzar a sí mismo, y su horario cada 6 horas lo vuelve a arrancar si la cadena se corta. **No necesita ningún token ni servicio externo**: usa el permiso que GitHub da a cada ejecución, limitado a lanzar flujos de este repositorio. La ronda programada normal sigue de respaldo.

- **Para arrancarlo la primera vez:** **Actions → Relojero (rondas puntuales) → Run workflow** (o esperar a su horario).
- **Para pararlo:** **Actions → Relojero (rondas puntuales) → ⋯ → Disable workflow**, y cancelar la ejecución que esté en marcha.
- En repositorios públicos los minutos de GitHub Actions no se cobran, pero el relojero ocupa un ejecutor casi todo el día. Las condiciones de uso de GitHub piden que Actions se use para el proyecto: si GitHub pusiera pegas, se para y se usa la alternativa de abajo.

**Alternativa con un servicio externo** (por ejemplo cron-job.org): crea un token *fine-grained* limitado a este repositorio con solo **Actions: Read and write**, y programa cada 30 minutos un **POST** a `https://api.github.com/repos/KakidLuffy/oficina-agentes/actions/workflows/agentes.yml/dispatches` con las cabeceras `Authorization: Bearer <token>`, `Accept: application/vnd.github+json` y `X-GitHub-Api-Version: 2022-11-28`, y el cuerpo `{"ref":"main"}`. El token se guarda solo en ese servicio, **nunca en el repositorio**.

## Probarlo en tu PC (opcional)

Con Python instalado, en una carpeta con `agentes_nube.py` e `informe.py`:

```
python agentes_nube.py
```

Hace un paso con precios reales y crea la carpeta `datos`. Para una prueba sin internet: `python agentes_nube.py --demo 120`.


## Reglas de los agentes rápidos (versión 3)

Los tres agentes «rápidos» llevan reglas extra para no perder todo en costes; los seis originales no las llevan, para poder compararlos con lo que ya se midió:

- **Señal más fuerte:** Cruce 3/8 solo compra si la media rápida supera a la lenta un 0,2 % y el precio está por encima de su media de 48 horas; Momentum mira 6 horas y exige un 1 %; Rebote exige caer un 1,2 % bajo su media.
- **Tiempo mínimo:** tras vender una moneda, no vuelven a comprarla durante 6 horas.
- **Stop y objetivo:** venden solos si pierden un 1,5 % (stop) o ganan un 3 % (objetivo).
- **Solo monedas con volumen:** no compran monedas de poco volumen, donde el coste real es mayor.

Si cambian las reglas o los costes, sube `VERSION` en `agentes_nube.py`: la simulación anterior se archiva sola en `datos/archivo_…` y empieza de cero.
