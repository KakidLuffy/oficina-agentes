# Criterios fijados de antemano (registrados el 11-nov-2026, ANTES de la prueba histórica de H1)

Este archivo se escribe y se sube a GitHub **antes** de ejecutar `backtest_h1.py`. La fecha del commit lo demuestra. Si
después se cambia un criterio, se anota aquí con su fecha y el motivo, y ese cambio cuenta como una hipótesis nueva.

Todo es con dinero **ficticio**. Que una estrategia pase estos criterios no la convierte en apta para dinero real.

## 1. Prueba histórica de «Tendencia H1 (diaria)» (`backtest_h1.py`)

- **Reglas**: exactamente las del agente en vivo, sin retocar nada.
  - Solo BTC y ETH, con velas diarias.
  - Compra cuando el cierre supera la media de 100 días y vende cuando cierra por debajo.
  - Cada compra es del 25 % del capital inicial.
  - Stop al −8 % del precio de entrada (equivale a perder el 2 % del capital).
  - Si en el mes la cuenta va un 6 % abajo, no hay compras nuevas.
  - Si cae un 15 % desde su máximo, se apaga.
- **Costes**: los mismos que en vivo, comisión del 0,40 % y deslizamiento del 0,05 % por operación.
- **Datos**: velas diarias BTC-EUR y ETH-EUR de Coinbase, desde que existen las dos monedas.
- **Referencia principal**: «Cesta al 50 %», que es comprar al principio un 25 % en BTC y un 25 % en ETH y mantenerlos, con el resto en efectivo. Tiene la misma exposición máxima que H1, así que la comparación es justa.

**H1 pasa la prueba histórica solo si cumple LAS TRES condiciones:**

1. Rentabilidad total tras costes **mayor** que la de la cesta al 50 % en el periodo completo.
2. Gana a la cesta al 50 % en **al menos la mitad** de los años naturales completos.
3. Su caída máxima es **menor** que la de la cesta al 50 %.

Además:

- Si se apaga por la regla del −15 %, la prueba se da por terminada en ese momento y la comparación se hace hasta ese día. Una regla de riesgo no se ignora a posteriori.
- Las medias de 50, 150 y 200 días se calculan **solo para ver si el resultado es robusto**. No sirven para elegir otra media. Si H1 solo funciona con la media de 100 días y no con sus vecinas, se considera frágil y no pasa. Precisado el 11-nov, antes de ejecutar la prueba: «funciona con sus vecinas» quiere decir que **al menos 2 de las 3** (50, 150 y 200) superan también a la cesta al 50 % en rentabilidad total.

## 2. Simulación en vivo v5 (desde el 11-nov-2026)

- **Si H1 NO pasa la prueba histórica**, se descarta como hipótesis principal. La v5 sigue en marcha, pero su resultado a los 21 días no puede rescatar a H1.
- **Si H1 pasa la prueba histórica**, los 21 días de la v5 son solo una comprobación de que el código funciona en vivo. Con una señal diaria, 21 días dan muy pocas operaciones. Para un veredicto en vivo hacen falta **al menos 90 días** o 30 operaciones cerradas, lo que llegue más tarde.
- Los demás agentes son exploratorios. Ninguno puede convertirse en principal por haber ganado en vivo. Si alguno destaca, se registra aquí como hipótesis nueva y se prueba primero con datos históricos.

## 3. Reglas de la oficina

- **No se retocan parámetros después de ver resultados.** Cualquier variante es una hipótesis nueva y cuenta como una comparación más.
- **Máximo 9 agentes.** Para añadir uno hay que retirar otro antes. Hay una prueba en `test_agentes.py` que lo vigila.
- **Cambiar reglas en vivo reinicia el reloj** (`VERSION`). Solo se cambia algo cuando se ha cumplido un plazo de evaluación o si hay un fallo de código.

## 4. Laboratorio v2 (registrado el 12-nov-2026, ANTES de ejecutarlo con datos reales)

El laboratorio v1 usaba las 720 velas que da Kraken: unos 2 años en velas diarias, pero solo unos 120 días en velas de
4 h, y un único examen con el último 40 %. Con eso no se puede concluir nada. La v2 cambia el examen así, y nada de esto
se retoca después de ver resultados (cualquier ajuste posterior es una hipótesis nueva):

- **Datos**: velas de Coinbase (pares en EUR) desde que existe cada moneda, con 2 duraciones: **1 día y 6 h** (Coinbase
  no ofrece 4 h). Las mismas 12 monedas que antes; las que Coinbase no tenga en EUR se omiten y se dice cuáles.
- **Mismas variantes** que el v1 (101), con los mismos costes que en vivo (comisión 0,40 % + deslizamiento 0,05 %).
- **Examen por años naturales, en ventanas que avanzan**: se elige con el año Y−1 (entrenamiento) y se examina con el año Y.
  Así para cada año desde que hay datos. El año en curso cuenta si tiene al menos la mitad de sus velas.
  Una serie entra en un año si tiene al menos el 75 % de las velas del año de entrenamiento y el 50 % de las del examen.
  Un año necesita al menos 3 series para contar.
- **Una variante aprueba una serie en un año de examen** si cumple las tres cosas:
  1. hace **al menos 2 operaciones en ese año**;
  2. su resultado supera al de **mantener con la misma exposición media** (si estuvo dentro el 30 % del tiempo, se compara
     con el 30 % del resultado de comprar y mantener). Es la versión, para estrategias de una sola moneda, de la
     «cesta al 50 %» con la que se midió a H1;
  3. su **caída máxima** en ese año no es mayor que la de comprar y mantener.
- **Aprueba el año** si aprueba al menos el 60 % de las series de ese año.
- **Velas de 1 día y de 6 h se evalúan por separado**, cada una con su veredicto.
- **Es candidata** una variante que, en una duración de vela: aprueba **al menos el 60 % de los años de examen**, su
  resultado medio en el examen es **positivo** (gana dinero, no solo pierde menos) y estuvo **al menos una vez** entre las
  12 mejores del entrenamiento.
- **Control del azar**: con la tasa de aprobado de todas las variantes en todos los años se calcula cuántas variantes
  serían candidatas por pura casualidad (binomial). El veredicto es **POSIBLE** solo si hay al menos 2 candidatas y son
  más del doble de las esperadas por azar más una; si hay candidatas pero no tantas, **RUIDO**; si no hay, **NINGUNA**.
- Una candidata, como antes, **no opera sola**: se propone, y antes de entrar en simulación hay que registrarla aquí como
  hipótesis nueva.

### 4.1 Corrección del 12-nov-2026: candidatas casi iguales cuentan como una sola idea

Registrada **después** de ver el primer resultado del laboratorio v2 (ver el registro de abajo), así que es un cambio de
criterio y se declara como tal. Va en el sentido de exigir más, no menos: el cálculo del azar supone que las 101 variantes
son independientes, y muchas son la misma estrategia con otro parámetro.

- Dos candidatas son **la misma idea** si sus resultados de examen (frente a mantener con la misma exposición, serie a serie
  y año a año) tienen una correlación mayor que **0,7** con la primera candidata de su grupo.
- El veredicto POSIBLE exige ahora **al menos 2 ideas distintas** y que sean más del doble de las candidatas esperadas por
  azar más una. El resto de la sección 4 no cambia.

## 5. Cuándo se juzga a cada agente de la v5 (registrado el 12-nov-2026, sin mirar resultados)

Con solo BTC y ETH y señales lentas, algunos agentes harán muy pocas operaciones. Para que esperar no sea indefinido:

- Un agente es **evaluable** cuando lleva 30 operaciones cerradas y 21 días (como hasta ahora).
- **Revisión de calendario a los 90 días (9-feb-2027)**: el agente que entonces tenga menos de 30 operaciones cerradas se
  declara **«no evaluable con esta muestra»**, gane o pierda. Ese resultado no cuenta ni a favor ni en contra, y su puesto
  queda libre para una hipótesis nueva registrada antes aquí.
- Esa revisión cuenta solo operaciones cerradas, nunca el resultado en euros, para no elegir por lo que ha salido.

## 6. Referencias de comparación (registrado el 12-nov-2026)

- «Rebalanceo semanal» invierte en 5 monedas, así que además de compararse con mantener BTC se compara con **mantener sus
  mismas 5 monedas a partes iguales sin rebalancear** (desde sus primeras compras del 11-nov a las 23:00 UTC). Es la
  referencia que dice si rebalancear aporta algo. Es solo una medida: no cambia ninguna regla de trading ni reinicia la v5.

## 7. Sala abierta (registrado el 13-nov-2026, ANTES de escribir su código)

A petición del usuario: agentes nuevos que puedan comprar cualquier moneda de la lista, **sin tocar la v5**. Se hace en
una simulación aparte para no romper el máximo de 9 agentes de la sección 3, que sigue valiendo para la simulación principal.

- **Hipótesis**: las 2 ideas «POSIBLE» del laboratorio v2 en velas de 6 h, **con sus reglas exactas** (las funciones de
  `laboratorio.py`, sin retocar parámetros): «Cruce 10/80 + filtro» y «Ruptura 40/20 + filtro» (filtro = media de 200 velas).
- **Monedas**: las 12 del laboratorio en EUR (BTC, ETH, SOL, XRP, ADA, DOGE, LINK, DOT, LTC, AVAX, ATOM, TRX), velas de
  6 h de Coinbase, solo velas cerradas. Cada agente puede comprar cualquiera de ellas.
- **Dinero y tamaño**: 10 € ficticios por agente; cada compra es de 2,50 € (hasta 4 monedas a la vez). Si hay más señales
  que huecos, se compran por el orden de la lista.
- **Costes**: comisión 0,40 %; deslizamiento 0,05 % en BTC y ETH y 0,3 % en las demás (más prudente que el laboratorio).
- **Riesgo**: el mismo apagado que en la oficina principal (capital por debajo de 7 €).
- **Referencia**: mantener las 12 monedas a partes iguales desde el primer momento, con los mismos costes.
  Nota del 13-nov (primera ejecución, no cambia ninguna regla): Coinbase no tiene TRX-EUR, así que en la práctica son 11
  monedas, como en el laboratorio, que también la omite.
- **Cuándo se juzga**: al menos 90 días y 30 operaciones cerradas por agente, lo que llegue más tarde. Antes de eso, nada.
  Pasa si supera a la referencia tras costes y su caída máxima no es mayor que la de la referencia.
- **Límites**: como mucho 2 agentes en la sala. Es **exploratoria**: aunque gane, no se convierte en agente principal ni
  justifica dinero real; solo podría proponerse como hipótesis nueva. Cuenta como 2 comparaciones más.
- **Pegas conocidas de antemano**: las 2 ideas son casi la misma (tendencia con filtro de 200), fallan los mismos años y
  no ganaron a comprar y mantener a secas en el laboratorio. La v3, que operaba cualquier moneda, perdió el 25 % sobre todo
  por costes.

### 7.1 Sala abierta con todas las monedas de la oficina (13-nov-2026, ANTES de cambiar el código)

A petición del usuario, los agentes de la sala pueden comprar **todas las monedas de la oficina**: las 20 de mayor
volumen contra el euro en Kraken (la misma lista que usa la oficina principal, más BTC y ETH siempre). La sala había
empezado a las 09:14 UTC del mismo día sin ninguna operación, así que **se reinicia de cero** sin perder nada.

- **Datos**: velas de **4 h de Kraken**. Kraken no da velas de 6 h y solo entrega las últimas 720 velas, así que 4 h es la
  duración más cercana que deja las 200 velas que necesita el filtro. Esto es una **desviación declarada** respecto al
  laboratorio, que validó las ideas con velas de 6 h y solo en 11 monedas: las 9 monedas nuevas y la vela de 4 h no
  están probadas con datos históricos. El veredicto de la sala no puede usarse para decir que el laboratorio acertó.
- **Monedas**: la lista se recalcula en cada ejecución por volumen, como en la oficina principal. Las monedas que un
  agente ya tiene se siguen vigilando aunque salgan de la lista, para poder venderlas.
- **Costes**: los de la oficina principal: comisión 0,40 %; deslizamiento 0,05 % si la moneda mueve al menos 100.000 € al
  día y 0,3 % si mueve menos.
- **Referencias**: mantener BTC y mantener las monedas de la lista inicial a partes iguales.
- Todo lo demás de la sección 7 sigue igual (2 agentes, mismas reglas de señal, 2,50 € por compra, hasta 4 a la vez,
  apagado bajo 7 €, juicio a los 90 días y 30 operaciones cerradas, exploratoria).

## 8. Diagnóstico: ¿aporta algo la señal? (registrado el 26-nov-2026, ANTES de escribir su código)

Es **solo una medida**: no cambia ninguna regla de trading, no reinicia la v5 (`VERSION` sigue igual) y no añade agentes.
Motivo: el parte decía «9 de 9 agentes van por encima de Comprar y mantener» mientras todos perdían dinero. En un
mercado que cae, estar en efectivo basta para eso; no dice nada de si la señal sirve.

**8.1 Separar «estar fuera» de «la señal»** (agentes de señales; el Rebalanceo queda fuera porque tiene su propia
referencia, sección 6):

- **Exposición media (E)**: euros invertidos (al precio de compra) por horas, dividido entre capital inicial × horas
  desde el inicio de la v5. Sale de `operaciones.csv`.
- **Mercado (M)**: resultado en euros de «Comprar y mantener (cesta)», BTC y ETH a partes iguales, que son las dos
  monedas que pueden comprar los agentes de señales.
- **Efecto de estar fuera** = E × M − M. **Efecto de la señal** = resultado del agente − E × M.
  Los dos suman la diferencia con la cesta. Es la misma idea que «mantener con la misma exposición» del laboratorio (§4).

**8.2 Comparación con entradas al azar** (`diagnostico.py`):

- Para cada agente se toman sus operaciones reales (compra → venta en la misma moneda; las abiertas, hasta ahora).
- Se simulan **2.000 agentes al azar** con la semilla fija 20261126. Cada uno hace **las mismas operaciones**: misma
  moneda, mismo importe y misma duración en horas, pero con la hora de entrada elegida al azar dentro del periodo de la
  v5. Pagan los mismos costes (comisión y deslizamiento a la entrada y a la salida). Pueden solaparse entre sí.
- Precios: cierres de velas de 1 h de Kraken, guardados en `datos/precios_1h.json` para no depender de las 720 velas que da
  Kraken. El resultado del agente real se recalcula con esos mismos precios, para comparar igual con igual.
- Se publica el **percentil**: qué parte de los agentes al azar lo hacen peor que el agente real.
- **No es un criterio de aprobado.** Con menos de 30 operaciones cerradas es solo informativo. El umbral para decir que
  una señal aporta algo, y qué resultado justificaría dinero real, lo decide el usuario y se registrará aquí **antes**
  de que algún agente sea evaluable. Nota para ese momento: se comparan 8 agentes, así que un percentil del 95 % saldría
  en alguno por pura suerte con bastante probabilidad.

### 8.3 Umbral de aprobado (registrado el 30-nov-2026, ANTES de que ningún agente sea evaluable)

El usuario delegó la elección («lo que sea mejor»). Se fija lo más estricto razonable, porque el error caro es aprobar
por suerte, no rechazar una señal buena.

- **Cuándo**: una sola vez por agente, en la primera ronda del director en que es evaluable según §5 (21 días y
  30 operaciones cerradas), con el diagnóstico de ese momento. El veredicto se guarda y **no se vuelve a calcular**,
  para no esperar a un momento favorable.
- **«La señal aporta algo» (PASA)** solo si se cumplen **las tres**:
  1. Supera a las entradas al azar con un **percentil ≥ 99,5 %**. Es el 95 % habitual dividido entre las
     10 comparaciones: 8 agentes de señales y los 2 de la sala abierta.
  2. **Efecto de la señal > 0**: no basta con haber estado en efectivo.
  3. **Gana dinero**: resultado > 0 € después de costes, no solo perder menos que el mercado.
- Si falla cualquiera: **NO PASA**, y no se repesca más adelante.
- Si el diagnóstico no está disponible ese día, se espera a la siguiente ronda en que lo esté. El veredicto
  sigue siendo uno solo.
- La sala abierta usa el mismo umbral en su propio juicio (90 días y 30 cierres, §7).
- **Dinero real**: un PASA **no basta**. Haría falta además una segunda simulación de confirmación de 90 días con
  la misma señal sin retocar, registrada antes aquí, que vuelva a pasar estas tres condiciones. Solo entonces
  se podría plantear dinero real, y solo con una cantidad que se pueda perder entera.

## 9. Regla de parada (registrada el 30-nov-2026, ANTES de cualquier veredicto)

Para que el proyecto no se alargue sin fin añadiendo agentes:

- **9 de febrero de 2027**: si **ningún** agente de la v5 tiene veredicto PASA según §8.3, se da por **cerrada la búsqueda
  de compraventa a corto plazo con señales técnicas** (cruces, momentum, rebotes, rupturas, en velas de horas o días).
  No se añaden agentes ni variantes de ese tipo, ni en la oficina ni en la sala abierta.
- Lo único que puede seguir es la hipótesis H2 (sección 10), y solo si el laboratorio la declara PROMETEDORA.
- Si H2 tampoco lo es, se cierra el trading activo. El usuario elige entre apagar la oficina o dejarla como simulación
  de registro, sin agentes nuevos.
- La sala abierta (§7) es exploratoria: aunque gane en su juicio, no evita esta parada.
- Cambiar esta regla después de ver veredictos no vale: sería una hipótesis nueva y empezaría de cero.

## 10. Hipótesis H2: tendencia semanal de baja rotación (registrada el 30-nov-2026, ANTES de escribir su código)

Motivo: en la v5 los costes son más de la mitad de las pérdidas. Una señal que decide una vez por semana paga muchos
menos costes. La literatura sobre cripto da algo de respaldo a la tendencia de varias semanas. Son **solo 2 variantes con
parámetros fijos**, sin búsqueda de parámetros. Declarado: quien las eligió conoce a grandes rasgos la historia de
2018–2025, así que puede haber algo de sesgo; por eso el control del azar es estricto.

- **Datos**: velas diarias de Coinbase en EUR desde el inicio de **BTC y ETH**, las dos monedas de los agentes de señales.
  Cada moneda por separado, con 10 € al empezar.
- **Decisión cada 7 días** (cada séptima vela diaria). Calentamiento de 30 días.
- **H2a «Tendencia semanal 28 d»**: estar invertido al 100 % si el precio está por encima del de hace 28 días, y fuera si
  no.
- **H2b «Tendencia semanal 28 d + volatilidad»**: la misma señal, pero invirtiendo
  min(1; 40 % / volatilidad anualizada de los últimos 30 días). Solo se reajusta si el peso cambia 10 puntos o más.
- **Costes** de la oficina en cada cambio: comisión 0,40 % y deslizamiento 0,05 %, sobre el importe que cambia.
- **Examen por años naturales** (los que tengan al menos la mitad de sus días). Una moneda aprueba un año si su resultado
  supera al de mantener con la misma exposición media (como en §4) **y** su caída máxima no supera la de mantener.
  El año aprueba si aprueban todas las monedas con datos ese año.
- **Control del azar**: 2.000 estrategias que usan los mismos pesos semanales, pero en un orden barajado al azar
  (semilla 20261130). Así tienen la misma exposición y casi la misma rotación, pero el momento es aleatorio. Se compara el
  resultado total de las dos monedas.
- **PROMETEDORA** si cumple las tres: aprueba **al menos el 60 % de los años**, el **resultado total es positivo**
  (gana dinero, BTC + ETH, todo el periodo, con costes) y **percentil frente al azar ≥ 97,5 %** (95 % entre 2 variantes).
  Si no, **DESCARTADA**.
- Que sea PROMETEDORA **no la pone a operar**: haría falta que el usuario lo apruebe y registrarla aquí como agente
  nuevo. Ocuparía un puesto que quede libre (§5), y después tendría que pasar §8.3 en vivo y la confirmación de 90 días.
- Se ejecuta **una sola vez** (`laboratorio_h2.py`, lanzado a mano). No se repite con otros parámetros. Cualquier cambio
  sería una hipótesis H3 con su propio registro.

## 11. Sala Bitvavo: compra periódica (registrada el 14-dic-2026, ANTES de escribir su código)

Dinero ficticio. Pedido del usuario: una sala nueva desde cero, con otro exchange y con los arreglos de realismo.
**No es trading activo ni un agente de señales**: es la alternativa sencilla con la que comparar la oficina el 9-feb-2027.
No toca la v5, ni la sala abierta, ni la regla de parada (§9).

- **Exchange**: Bitvavo (MiCA, mercados en EUR). Precio = último precio de `GET /v2/ticker/price` de BTC-EUR y ETH-EUR.
  Binance se descartó porque cierra las cuentas de España el 31-dic-2026.
- **Costes**: comisión de taker de Bitvavo para quien opera menos de 100.000 € al mes, **0,25 %**, más un deslizamiento del
  **0,05 %** (los mismos que la oficina usa con monedas de mucho volumen).
- **Importe mínimo real**: antes de cada compra se lee `minOrderInQuoteAsset` de `GET /v2/markets`. Si la compra de esa
  semana no llega al mínimo, ese dinero se guarda y se suma a la compra de la semana siguiente.
- **Dos carteras de 90 €**, el mismo capital que el fondo de la oficina:
  1. **«Compra semanal»**: 10 € cada 7 días (5 € de BTC y 5 € de ETH) durante 9 semanas, empezando en la primera
     ejecución. Después solo mantiene. Así termina de invertir alrededor del 9-feb.
  2. **«Todo de golpe al inicio»**: 45 € de BTC y 45 € de ETH en la primera ejecución, y mantener.
- No vende nunca, no tiene stops ni se apaga.
- **Qué se mira el 9-feb**: el valor de las dos carteras frente al fondo de la oficina (90 €) en el mismo periodo.
  Es una comparación descriptiva, no un examen: no hay veredicto ni puede justificar dinero real por sí sola.
- Código: `sala_bitvavo.py`. Datos: `datos_bitvavo/`. Se ejecuta cada 6 horas. En el panel: «Sala Bitvavo».

## 12. Informe final del 9-feb-2027 (registrado el 18-dic-2026, ANTES de conocer el resultado)

El informe se genera solo (`informe_final.py`, flujo `informe_final.yml`) el **9-feb-2027** con los datos de ese momento.
Se ejecuta una sola vez y no se rehace. Su formato está fijado aquí para no elegir después qué se muestra:

1. **Regla de parada (§9)**: si algún agente de la v5 tiene PASA (§8.3), lo dice y lo nombra. Si no, dice
   **«SE APLICA LA PARADA»**. Los apagados sin veredicto y los que no llegaron a 30 cierres cuentan como no aprobados.
2. **Veredictos**: tabla de cada agente con su veredicto (o «sin veredicto» y el motivo), cierres, resultado, efecto de la
   señal y percentil frente al azar.
3. **Fondo de la oficina** desde su inicio (11-nov-2026): valor, resultado, costes pagados, y comparación con «Comprar y
   mantener» y «Comprar y mantener (cesta)» de la oficina.
4. **Comparación con la Sala Bitvavo en el mismo periodo** (desde el 14-dic-2026 12:55 UTC, cuando empezó). El fondo de la
   oficina se pasa a la escala de 90 € a esa hora, con el registro más cercano de `historial_v2.csv`, y se compara con
   «Compra semanal» y «Todo de golpe al inicio». Es una comparación descriptiva y no da veredicto.
5. **Sala abierta**: su resumen tal cual, con la nota de que su juicio de 90 días llega el 11-feb y que no evita la parada.
6. **Qué se apaga en cada opción** (la elección es del usuario, §9):
   - **Apagar la oficina**: desactivar los flujos `relojero`, `agentes`, `director`, `sala`, `bitvavo` y `vigilante`.
     Los datos y el panel se quedan como registro.
   - **Dejarla como registro**: no se añaden agentes; los flujos siguen como están.
   Se dice también que, sin un PASA, **nada de esto justifica dinero real**.

## Registro de resultados

- **11-nov-2026, prueba histórica de H1: NO PASA** (`datos/backtest_h1.md`). Con datos de Coinbase desde el 2-sep-2017, H1 se apagó por su propia regla del −15 % el 30-dic-2017, a los 4 meses. Hasta ese día ganó un +65,4 %, frente al +72,4 % de la cesta al 50 %, y su caída máxima fue mayor (−19,3 % frente a −17,6 %). Las medias de 50, 150 y 200 días tampoco superan a la cesta. Sin la regla del −15 % (dato solo informativo) habría ganado un +328 %, frente al +525 % de la cesta al 50 %, aunque con menos caída (−43 % frente a −69 %). **Conforme a la sección 2, H1 queda descartada como hipótesis principal.** La v5 sigue en marcha como exploración. Una variante de H1 sin la regla del −15 % sería una hipótesis NUEVA y contaría como una comparación más.
- **12-nov-2026, primera ejecución del laboratorio v2** (rama `laboratorio-v2`, commit 64ffaef, `datos/laboratorio.md`):
  velas de 1 día **RUIDO** (1 candidata, el azar daría ~1,1); velas de 6 h **POSIBLE** (2 candidatas, «Cruce 10/80 + filtro»
  y «Ruptura 40/20 + filtro», que aprueban 5 de 8 años; el azar daría ~0,2). Las dos son tendencia con filtro de 200 y
  fallan los mismos años (2022, 2023 y 2025); ninguna gana a comprar y mantener a secas. Por eso se añadió la sección 4.1.
  Ninguna entra en simulación sin registrarse antes como hipótesis.
- **30-nov-2026 · Laboratorio H2 (§10), examen único**: H2a y H2b **DESCARTADAS** (aprueban 3 de 12 años, < 60 %).
  Superan al azar (100 % y 99,7 %) y ganan dinero en total, pero eso no rescata el veredicto: las tres condiciones
  eran obligatorias. Detalle en `datos/laboratorio_h2.md`. Según §9, si el 9-feb-2027 ningún agente de la v5 pasa
  §8.3, se cierra el trading activo.
- **14-dic-2026 · Mantenimiento, sin cambiar reglas de trading**: (a) el parte del director cuenta a los agentes apagados
  sin veredicto (Rebote y Rebalanceo semanal, que ya no pueden llegar a 30 cierres) como no aprobados a efectos de §9;
  solo es la forma de contarlo, porque §9 ya exigía un PASA. (b) El laboratorio semanal se para: según §9 sus ideas
  ya no pueden entrar en la simulación. (c) Si dos rondas chocan al guardar, se queda la que guardó primero y la otra
  se descarta con un aviso (antes fallaba la ejecución). (d) Las pruebas se pasan cada vez que se sube código.
