# Pruebas — Generar un informe a pedido

| | |
|---|---|
| **Módulo** | Informes estadísticos (informe a pedido) |
| **Alcance de esta versión** | Paso 6 del plan del módulo (respuesta 693): generar un informe a pedido (CU-55). El botón y la ventana (D-1115), los meses (D-1116), la confirmación (D-1117), la generación en segundo plano (D-1118), un informe a la vez (D-1119), el correo y las notificaciones (D-1120), los períodos sin operaciones (D-1121) y cómo se prueba (D-1122). RF-16. |
| **Código de pruebas** | `apps/informes/tests/test_a_pedido.py` |
| **Documentos relacionados** | [PRUEBAS_informes_pantalla.md](PRUEBAS_informes_pantalla.md) (la pantalla y quién entra, D-1106), [PRUEBAS_informes_pdf.md](PRUEBAS_informes_pdf.md) (generar el informe, D-1086), [PRUEBAS_informes_automatico.md](PRUEBAS_informes_automatico.md) (el informe automático), [PRUEBAS_informes_graficos.md](PRUEBAS_informes_graficos.md) (de 2 a 12 meses, D-1079) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2026 y D-1115 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** El botón y la ventana, solo para el gerente (D-1115); los meses mal escritos y los períodos que no se pueden pedir (D-1116); la confirmación y volver (D-1117); la generación, con el mensaje en la pantalla, el correo y las notificaciones (D-1118, D-1120); un período sin operaciones (D-1121); las fallas del correo y de la generación (D-1120); y un informe a la vez (D-1119).
- **Cómo.** Pruebas de las pantallas con el cliente de pruebas de Django, como en los otros módulos; la tarea de Celery corre en el momento, como en las demás pruebas; la generación es la real (con WeasyPrint), con los archivos en una carpeta temporal; los correos, en el buzón de pruebas de Django; las fallas se simulan (D-1122).
- **Datos.** La gerente Gabriela Gómez y el empleado cajero1; las ventas y las reservas de octubre de 2026 del informe (las de [PRUEBAS_informes_modelos.md](PRUEBAS_informes_modelos.md)); el reloj, el 21/11/2026 a las 10:00.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1115 | **El botón y la ventana** (CU-55 pasos 1 a 3, RF-16; respuestas del autor 827 a 829, 21/11/2026; con D-1106). En la pantalla de informes, a la derecha de la búsqueda y la fecha, el botón &quot;Generar informe&quot;; como la pantalla, solo para el gerente: a otro usuario, cada dirección del informe a pedido le muestra que no tiene acceso. Abre la ventana &quot;Seleccione un período en meses para generar el informe&quot;, con el texto &quot;Mínimo 2 meses, máximo 12.&quot;, dos campos de texto, &quot;Mes de inicio&quot; y &quot;Mes de finalización&quot;, con la guía &quot;MM/AAAA&quot;, los botones &quot;Aceptar&quot; y &quot;Cancelar&quot; y la X. &quot;Cancelar&quot; y la X cierran la ventana sin generar nada (CU-55, secuencia alternativa 3). Cada mes se escribe con dos dígitos de mes y cuatro de año (&quot;05/2026&quot;): &quot;5/2026&quot; no es válido. Los campos tienen el estilo de los de las otras ventanas, y mientras se controlan los meses (&quot;Aceptar&quot;) se ve la pantalla de carga, como en el resto del sistema (correcciones del autor, 22/11/2026). |
| D-1116 | **Los meses que se pueden pedir** (CU-55 paso 4 y excepción 4; respuestas del autor 830 a 832, 21/11/2026; con D-1079). Al tocar &quot;Aceptar&quot; se controlan los meses; si hay errores, la ventana sigue abierta con lo que se escribió y los errores (vuelve al paso 2). Los de cada mes, debajo de su campo: vacío, &quot;Ingrese el mes de inicio.&quot; o &quot;Ingrese el mes de finalización.&quot;; sin el formato, &quot;El mes de inicio debe tener el formato MM/AAAA.&quot; (o &quot;El mes de finalización…&quot;); con el mes fuera de 01 a 12, &quot;El mes de inicio debe estar entre 01 y 12.&quot; (o &quot;El mes de finalización…&quot;). Los del período, si los dos meses son válidos: el inicio posterior a la finalización, &quot;El mes de inicio no puede ser posterior al de finalización.&quot;; menos de 2 o más de 12 meses, &quot;El período debe abarcar de 2 a 12 meses.&quot;; un mes que todavía no terminó (el actual o uno posterior; el último que se puede pedir es el anterior al actual, en hora de Argentina), &quot;El período solo puede incluir meses terminados.&quot;. No hay un año mínimo: un período antiguo da un informe sin operaciones (D-1121). |
| D-1117 | **La confirmación** (respuestas del autor 833 y 841, 21/11/2026). Con los meses válidos, la ventana pasa a la confirmación: &quot;¿Está seguro que desea generar un informe de venta desde mayo del 2026 hasta octubre del 2026? Una vez creado, el informe no podrá ser borrado.&quot; (los meses, en minúscula), con los botones &quot;Confirmar&quot; y &quot;Cancelar&quot;, sin la X. &quot;Cancelar&quot; vuelve a la ventana anterior con los meses que se habían escrito. Al confirmar se vuelven a controlar los meses. |
| D-1118 | **La generación, en segundo plano** (CU-55 pasos 5 a 9; respuestas del autor 833 b, 842 a y 843 a, 21/11/2026). Al confirmar, el informe se genera en segundo plano (una tarea de Celery, como el informe automático), porque tarda de 10 a 40 segundos (medido el 21/11/2026: unos 17 s el de 12 meses en la computadora del autor). La ventana se cierra y la pantalla de informes se recarga con el mensaje &quot;Se está generando el informe de mayo del 2026 a octubre del 2026. Cuando esté listo, le llegará por correo y aparecerá en esta lista.&quot;. Cuando está listo no se muestra en pantalla: se manda por correo y se notifica (D-1120). La lista no se actualiza sola: el informe aparece la próxima vez que se abre o se filtra la pantalla. El informe se genera con `InformeVenta.generar` (D-1086): a pedido, con el gerente como usuario. |
| D-1119 | **Un informe a la vez** (respuestas del autor 845 b, 847 a y 848 a, 21/11/2026). Mientras se está generando un informe a pedido, al confirmar otro la ventana muestra &quot;Ya se está generando un informe. Espere a que termine para pedir otro.&quot; y no se pide otro. Se lleva con una marca en la caché del sistema: se pone al confirmar y la tarea la quita apenas termina de generar, salga bien o mal, antes de mandar los correos y las notificaciones. Si la tarea no llega a terminar (por ejemplo, se corta el worker), la marca vence sola a los 5 minutos. |
| D-1120 | **El correo y las notificaciones** (CU-55 pasos 8 y 9 y excepción 8; respuestas del autor 835 a 838 y 844, 21/11/2026). **Si se genera:** el correo al gerente, con el asunto &quot;Informe de ventas — Mayo 2026 a Octubre 2026&quot;, el cuerpo &quot;Se generó el informe de ventas INF-00000005, del 01/05/2026 al 31/10/2026, a pedido de Gabriela Gómez. Lo encontrás adjunto y en la pantalla de informes.&quot; y el PDF adjunto (&quot;INF-00000005.pdf&quot;); y la notificación &quot;Informe de ventas generado&quot;, con el detalle &quot;INF-00000005 (mayo 2026 a octubre 2026)&quot;. **Si falla el correo:** el informe queda guardado, no se reintenta y se notifica &quot;Informe de ventas sin enviar&quot;, con el detalle &quot;El informe INF-00000005 (mayo 2026 a octubre 2026) se guardó, pero no se pudo enviar por correo: consúltelo desde la pantalla de informes.&quot;. **Si falla la generación:** no se guarda nada (D-1086), se notifica &quot;Informe de ventas no generado&quot;, con el detalle &quot;No se pudo generar el informe de mayo 2026 a octubre 2026: vuelva a pedirlo desde la pantalla de informes.&quot;, y se le manda al gerente el correo con el asunto &quot;Informe de ventas no generado — Mayo 2026 a Octubre 2026&quot; y el cuerpo &quot;No se pudo generar el informe de ventas de mayo del 2026 a octubre del 2026. Vuelva a pedirlo desde la pantalla de informes.&quot;; si ese correo también falla, queda solo la notificación. Las notificaciones son operaciones del gerente que pidió el informe, solo para el gerente; hasta que exista el módulo de notificaciones, no se ven en ninguna pantalla. |
| D-1121 | **Un período sin operaciones** (CU-55 secuencia alternativa 6; respuestas del autor 832 a y 839, 21/11/2026). Se genera igual, como lo hace el informe del paso 4: el PDF indica que no hubo operaciones. |
| D-1122 | **Cómo se prueba** (respuesta del autor 840, 21/11/2026). Pruebas de las pantallas con el cliente de pruebas de Django; los errores de los meses, sin generar el PDF; la generación, real, con la tarea de Celery en el momento y los archivos en una carpeta temporal; los correos, en el buzón de pruebas; la falla del correo y la de la generación, simuladas; el reloj, fijo. |

---

## 3. Casos de prueba

### 1. El botón y los meses (D-1115 a D-1117)

#### CP-2026 — El botón y la ventana para generar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2026)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón y la ventana para generar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el botón &quot;Generar informe&quot; y la ventana del período, y que otro usuario no pueda pedir un informe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla con los modelos de informes y usuarios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1115, D-1106; CU-55, RF-16</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 21/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez y el empleado cajero1, con todos los permisos de los otros módulos. Los meses 09/2026 y 10/2026.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, abrir la pantalla de informes.</td></tr><tr><td>2</td><td>Tocar &quot;Generar informe&quot;.</td></tr><tr><td>3</td><td>Con el empleado, pedir la ventana, aceptar los meses y confirmarlos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la pantalla tiene el botón &quot;Generar informe&quot;. Paso 2: la ventana &quot;Seleccione un período en meses para generar el informe&quot;, con &quot;Mínimo 2 meses, máximo 12.&quot;, los campos &quot;Mes de inicio&quot; y &quot;Mes de finalización&quot; con la guía &quot;MM/AAAA&quot;, y los botones &quot;Aceptar&quot; y &quot;Cancelar&quot;; &quot;Aceptar&quot; no desactiva la pantalla de carga. Paso 3: cada pedido muestra &quot;No tiene acceso a los informes.&quot;; no se genera ningún informe ni se manda ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2027 — Los meses mal escritos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2027)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los meses mal escritos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los errores de cada mes: vacío, sin el formato MM/AAAA y con el mes fuera de 01 a 12, y que la ventana conserve lo escrito.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra (partición de equivalencia y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1115, D-1116; CU-55 (paso 4 y excepción 4)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 21/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez. Mes de inicio / mes de finalización: vacío / vacío; &quot;5/2026&quot; / &quot;10/26&quot;; &quot;mayo/2026&quot; / &quot;10-2026&quot;; &quot;00/2026&quot; / &quot;13/2026&quot;; &quot;05/0000&quot; / &quot;10/0000&quot; (el año 0000 no existe).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, escribir cada par de meses en la ventana y tocar &quot;Aceptar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Vacío / vacío: &quot;Ingrese el mes de inicio.&quot; y &quot;Ingrese el mes de finalización.&quot;. &quot;5/2026&quot; / &quot;10/26&quot; y &quot;mayo/2026&quot; / &quot;10-2026&quot;: &quot;El mes de inicio debe tener el formato MM/AAAA.&quot; y &quot;El mes de finalización debe tener el formato MM/AAAA.&quot;. &quot;00/2026&quot; / &quot;13/2026&quot;: &quot;El mes de inicio debe estar entre 01 y 12.&quot; y &quot;El mes de finalización debe estar entre 01 y 12.&quot;. &quot;05/0000&quot; / &quot;10/0000&quot;: &quot;El mes de inicio debe tener el formato MM/AAAA.&quot; y &quot;El mes de finalización debe tener el formato MM/AAAA.&quot;. En todos, la ventana sigue abierta con lo escrito, no pasa a la confirmación y no se genera ningún informe.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2028 — Los períodos que se pueden pedir

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2028)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los períodos que se pueden pedir</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los errores del período (orden, de 2 a 12 meses, solo meses terminados) en sus bordes, y que los períodos válidos, también uno antiguo, pasen a la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1116, D-1079; CU-55 (paso 4 y excepción 4)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 21/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez. Con error: 10/2026 a 09/2026; 10/2026 a 10/2026 (1 mes); 10/2025 a 10/2026 (13 meses); 10/2026 a 11/2026 (el mes actual); 11/2026 a 12/2026. Válidos: 09/2026 a 10/2026 (2 meses); 11/2025 a 10/2026 (12 meses); 01/1990 a 02/1990.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, escribir cada período en la ventana y tocar &quot;Aceptar&quot;.</td></tr><tr><td>2</td><td>Confirmar directamente 10/2026 a 11/2026 (sin pasar por &quot;Aceptar&quot;, como si los meses se hubieran alterado) y después pedir 09/2026 a 10/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: 10/2026 a 09/2026: &quot;El mes de inicio no puede ser posterior al de finalización.&quot;. 10/2026 a 10/2026 y 10/2025 a 10/2026: &quot;El período debe abarcar de 2 a 12 meses.&quot;. 10/2026 a 11/2026 y 11/2026 a 12/2026: &quot;El período solo puede incluir meses terminados.&quot;. Con error, la ventana sigue abierta con lo escrito. Los válidos pasan a la confirmación. No se genera ningún informe. Paso 2: la ventana del período con &quot;El período solo puede incluir meses terminados.&quot;; no se pide la generación ni queda la marca: 09/2026 a 10/2026 se pide enseguida.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2029 — La confirmación y volver

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2029)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación y volver</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el texto y los botones de la confirmación, y que &quot;Cancelar&quot; vuelva a la ventana con los meses escritos sin generar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1117; CU-55 (paso 3 y secuencia alternativa 3)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 21/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez. Los meses 05/2026 y 10/2026.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, escribir los meses y tocar &quot;Aceptar&quot;.</td></tr><tr><td>2</td><td>Tocar &quot;Cancelar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;¿Está seguro que desea generar un informe de venta desde mayo del 2026 hasta octubre del 2026? Una vez creado, el informe no podrá ser borrado.&quot;, con &quot;Confirmar&quot; y &quot;Cancelar&quot;, sin la X; la confirmación lleva ocultos los meses (05/2026 y 10/2026), &quot;Confirmar&quot; pide la generación y &quot;Cancelar&quot;, la vuelta a la ventana. Paso 2: la ventana del período, con 05/2026 y 10/2026. No se genera ningún informe ni se manda ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. La generación (D-1118 a D-1121)

#### CP-2030 — Generar un informe a pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2030)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Generar un informe a pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que al confirmar se genere el informe a pedido de la gerente, con el mensaje en la pantalla, el correo con el PDF y la notificación, y que después se pueda pedir otro.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, tarea y modelos de informes, ventas, usuarios y notificaciones), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1118, D-1119, D-1120, D-1086; CU-55 (pasos 5 a 9), RF-16</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 21/11/2026 a las 10:00. Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez (gerente@gama.com). Las ventas y las reservas de octubre de 2026. Los meses 09/2026 y 10/2026.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, escribir los meses, tocar &quot;Aceptar&quot; y &quot;Confirmar&quot;.</td></tr><tr><td>2</td><td>Abrir la pantalla de informes.</td></tr><tr><td>3</td><td>Volver a pedir el mismo período y confirmarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la pantalla de informes se recarga con &quot;Se está generando el informe de septiembre del 2026 a octubre del 2026. Cuando esté listo, le llegará por correo y aparecerá en esta lista.&quot;. Queda INF-00000001, a pedido, de la gerente, del 01/09/2026 al 31/10/2026, con su PDF y sus ventas y reservas. La gerente recibe un correo con el asunto &quot;Informe de ventas — Septiembre 2026 a Octubre 2026&quot;, el cuerpo &quot;Se generó el informe de ventas INF-00000001, del 01/09/2026 al 31/10/2026, a pedido de Gabriela Gómez. Lo encontrás adjunto y en la pantalla de informes.&quot; y el adjunto &quot;INF-00000001.pdf&quot; (application/pdf). Se notifica &quot;Informe de ventas generado&quot;, con el detalle &quot;INF-00000001 (septiembre 2026 a octubre 2026)&quot;, como operación de la gerente y solo para el gerente. Paso 2: INF-00000001 está en la lista, &quot;A pedido&quot;, generado por Gabriela Gómez. Paso 3: se genera INF-00000002, del mismo período (no aparece &quot;Ya se está generando un informe&quot;).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2031 — Un período sin operaciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2031)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un período sin operaciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un período antiguo, sin ventas ni reservas, genere igual el informe y lo mande por correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, tarea y modelo de informes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1121, D-1116; CU-55 (secuencia alternativa 6)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 21/11/2026 a las 10:00. Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez. Las ventas y las reservas de octubre de 2026. Los meses 01/1990 y 02/1990.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, escribir los meses, tocar &quot;Aceptar&quot; y &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Queda INF-00000001, a pedido, del 01/01/1990 al 28/02/1990, con su PDF y sin ventas ni reservas. La gerente recibe el correo &quot;Informe de ventas — Enero 1990 a Febrero 1990&quot; con el PDF, y se notifica &quot;Informe de ventas generado&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2032 — Falla el correo del informe

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2032)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla el correo del informe</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el correo falla, el informe quede guardado, se notifique que no se envió y se pueda pedir otro.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, tarea y modelos de informes y notificaciones), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1120, D-1119; CU-55 (excepción 8)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 21/11/2026 a las 10:00. Los archivos se guardan en una carpeta temporal. El envío de correos falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez. Las ventas y las reservas de octubre de 2026. Los meses 09/2026 y 10/2026.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, escribir los meses, tocar &quot;Aceptar&quot; y &quot;Confirmar&quot;.</td></tr><tr><td>2</td><td>Volver a pedir el período y tocar &quot;Aceptar&quot; y &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: queda INF-00000001 con su PDF; no sale ningún correo; se notifica &quot;Informe de ventas sin enviar&quot;, con el detalle &quot;El informe INF-00000001 (septiembre 2026 a octubre 2026) se guardó, pero no se pudo enviar por correo: consúltelo desde la pantalla de informes.&quot;, y no &quot;Informe de ventas generado&quot;. Paso 2: se genera INF-00000002.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2033 — Falla la generación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2033)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla la generación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la generación falla, no quede nada, se notifique, se le mande al gerente el correo para que lo vuelva a pedir y pueda pedirlo enseguida.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, tarea y modelos de informes y notificaciones), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1120, D-1119, D-1086</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 21/11/2026 a las 10:00. Los archivos se guardan en una carpeta temporal. El armado del PDF falla la primera vez.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez (gerente@gama.com). Las ventas y las reservas de octubre de 2026. Los meses 09/2026 y 10/2026.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, escribir los meses, tocar &quot;Aceptar&quot; y &quot;Confirmar&quot;.</td></tr><tr><td>2</td><td>Volver a pedir el período y tocar &quot;Aceptar&quot; y &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no queda ningún informe ni archivo; se notifica &quot;Informe de ventas no generado&quot;, con el detalle &quot;No se pudo generar el informe de septiembre 2026 a octubre 2026: vuelva a pedirlo desde la pantalla de informes.&quot;; la gerente recibe un correo con el asunto &quot;Informe de ventas no generado — Septiembre 2026 a Octubre 2026&quot; y el cuerpo &quot;No se pudo generar el informe de ventas de septiembre del 2026 a octubre del 2026. Vuelva a pedirlo desde la pantalla de informes.&quot;, sin adjunto. Paso 2: se genera INF-00000001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2034 — Un informe a la vez

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2034)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un informe a la vez</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, mientras se genera un informe, no se pueda pedir otro, y que si la tarea no termina se pueda volver a pedir a los 5 minutos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla y tarea), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1119</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 21/11/2026 a las 10:00. La tarea queda pedida pero no corre (el worker está ocupado o se cortó).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez. Los meses 09/2026 y 10/2026.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, escribir los meses, tocar &quot;Aceptar&quot; y &quot;Confirmar&quot;.</td></tr><tr><td>2</td><td>A las 10:04:59, volver a pedir el período y confirmarlo.</td></tr><tr><td>3</td><td>A las 10:05:01, volver a pedir el período y confirmarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide la generación una vez. Paso 2: la ventana muestra &quot;Ya se está generando un informe. Espere a que termine para pedir otro.&quot; y no se pide otra generación. Paso 3: se pide la generación otra vez y la pantalla se recarga con &quot;Se está generando el informe de septiembre del 2026 a octubre del 2026…&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. El recorrido completo (D-1127)

#### CP-2039 — Recorrido completo de CU-55 Generar informe de ventas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2039)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de CU-55 Generar informe de ventas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica CU-55 de principio a fin por las ventanas reales: la gerente pide un informe de dos meses, lo recibe por correo y queda en la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, tarea, modelos y correo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-55; RF-16; D-1115 a D-1118, D-1120, D-1127</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente; el reloj marca el 21/11/2026 a las 10:00. Los archivos se guardan en una carpeta temporal. Los correos quedan en memoria, las tareas se ejecutan en el momento y hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez (gerente@gama.com). Las ventas de octubre de 2026 de cajero1: VTA-00000001, exitosa, y VTA-00000002, anulada; las reservas de Juan Pérez: RVA-00000001, confirmada, y RVA-00000002, anulada. No hay informes.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la pantalla de informes, tocar &quot;Generar informe&quot;.</td></tr><tr><td>2</td><td>Escribir 09/2026 y 10/2026 y tocar &quot;Aceptar&quot;.</td></tr><tr><td>3</td><td>Tocar &quot;Confirmar&quot;.</td></tr><tr><td>4</td><td>Abrir la pantalla de informes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana del período. Paso 2: la confirmación &quot;¿Está seguro que desea generar un informe de venta desde septiembre del 2026 hasta octubre del 2026? …&quot;. Paso 3: la pantalla se recarga con &quot;Se está generando el informe de septiembre del 2026 a octubre del 2026. …&quot;; queda INF-00000001, a pedido, de la gerente, del 01/09/2026 al 31/10/2026, con su PDF; la gerente recibe el correo &quot;Informe de ventas — Septiembre 2026 a Octubre 2026&quot; con el PDF adjunto; se notifica &quot;Informe de ventas generado&quot;. Paso 4: la lista tiene INF-00000001, &quot;A pedido&quot;, &quot;Septiembre 2026 a Octubre 2026&quot;, generado por Gabriela Gómez.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| CU-55 pasos 1 a 3, RF-16: el botón y la ventana, solo el gerente (D-1115, D-1106) | CP-2026 |
| CU-55 paso 4 y excepción 4: los meses y el período (D-1116, D-1079) | CP-2027, CP-2028 |
| CU-55 paso 3 y secuencia alternativa 3: la confirmación y cancelar (D-1115, D-1117) | CP-2029 |
| CU-55 pasos 5 a 9: generar, correo y notificación (D-1118, D-1120) | CP-2030 |
| CU-55 secuencia alternativa 6: sin operaciones (D-1121) | CP-2031 |
| CU-55 excepción 8: falla el correo (D-1120) | CP-2032 |
| Falla la generación (D-1120) | CP-2033 |
| Un informe a la vez (D-1119) | CP-2030, CP-2032, CP-2033, CP-2034 |
| CU-55: el recorrido completo (D-1127) | CP-2039 |

---

## 5. Cambios a realizar en la documentación del TF

Anotados también en `Extras/Cambios_pendientes_documentacion3.md` (sección 1.12).

| Dónde | Cambio | Decisión |
|---|---|---|
| CU-55 (pasos 3 y 4) | Antes de generar, el sistema pide confirmar el período e informa que el informe no podrá ser borrado; el período solo puede incluir meses terminados (no el mes en curso). | D-1116, D-1117 |
| CU-55 (pasos 7 a 9 y excepción 8) | El informe se genera en segundo plano: no se presenta en pantalla; cuando está listo se envía por correo al gerente y se notifica. Si falla el correo, el informe queda guardado y se notifica. Si falla la generación, no queda nada, se notifica y se le avisa al gerente por correo que vuelva a pedirlo. Mientras se genera un informe no se puede pedir otro. | D-1118, D-1119, D-1120 |
