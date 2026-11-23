# Pruebas — Generar el reporte de auditoría

| | |
|---|---|
| **Módulo** | Auditoría (generar el reporte) |
| **Alcance de esta versión** | Paso 6 del plan del módulo, hecho después del 7 (respuestas 1041 a 1048): el botón y la ventana del rango (D-1223), las validaciones (D-1224), el rango que llega hasta hoy (D-1225), la confirmación (D-1226), la generación en segundo plano, de a una (D-1227), el correo y las notificaciones (D-1228), las fallas (D-1229), el guardado y su log (D-1230) y cómo se prueba (D-1231). CU-60, CO-70; RNF-01, RNF-02. |
| **Código de pruebas** | `apps/auditoria/tests/test_generar_reporte.py`; la tabla de `apps/auditoria/tests/test_cobertura.py` (CP-2138) |
| **Documentos relacionados** | [PRUEBAS_auditoria_reporte_pdf.md](PRUEBAS_auditoria_reporte_pdf.md) (el contenido y el PDF, D-1205 a D-1213), [PRUEBAS_auditoria_pantalla_reportes.md](PRUEBAS_auditoria_pantalla_reportes.md) (la pestaña de reportes, D-1214 a D-1222), [PRUEBAS_auditoria_modelos.md](PRUEBAS_auditoria_modelos.md) (el reporte, D-1133), [PRUEBAS_auditoria_informes.md](PRUEBAS_auditoria_informes.md) (la prueba de cierre, D-1180), `docs/Informes/pruebas/PRUEBAS_informes_a_pedido.md` (el informe a pedido, D-1115 a D-1122) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2184 y D-1223 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Pedir el reporte desde la pestaña de reportes: la ventana del rango, sus validaciones y la confirmación (D-1223 a D-1226); el pedido de la generación en segundo plano, de a una (D-1227); la generación: el código, el PDF, el guardado con sus logs y su propio log (D-1225, D-1230); el correo, las notificaciones y las fallas (D-1228, D-1229). Con su log, CP-2138 deja de fallar (D-1180).
- **Cómo.** Como el informe a pedido (D-1231): las ventanas, por la pantalla, con el cliente de pruebas de Django; la tarea, llamándola directamente; el correo, con la bandeja de prueba de Django; las notificaciones, con un oyente de prueba en el anuncio de operaciones; las fallas, simuladas; el reloj, fijo.
- **Datos** (los usan todos los casos, salvo que el caso diga otra cosa). El reloj marca el 23/11/2026 a las 09:10:15. La gerente Gabriela Gómez (gerente@gama.com) y el empleado Martín Sosa. Los logs: 121, un inicio de sesión de Martín del 16/11/2026 a las 08:00:00; 122, el cierre de su sesión del 22/11/2026 a las 18:00:00; 123, un inicio de sesión de la gerente del 23/11/2026 a las 09:00:00; y 120, un inicio de sesión de Martín del 15/11/2026 a las 23:59:59. Los archivos se guardan en una carpeta temporal.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1223 | **El botón y la ventana del rango** (CU-60, pasos 1 a 3; respuestas del autor 1041 a y 1042, 23/11/2026; como el informe a pedido, D-1115). La pestaña de reportes tiene el botón &quot;Generar reporte&quot;, a la derecha de la búsqueda y la fecha. Abre la ventana &quot;Generar reporte&quot;, con dos fechas, &quot;Fecha de inicio&quot; y &quot;Fecha de finalización&quot;, que se eligen con el calendario del navegador (un reporte se pide por días); y los botones &quot;Aceptar&quot;, &quot;Cancelar&quot; y la X, que cierran sin generar nada. Solo el gerente: a otro usuario, cada paso le muestra &quot;No tiene acceso a los reportes de auditoría.&quot;. |
| D-1224 | **Las validaciones** (CU-60, paso 4 y su excepción; respuesta del autor 1043, 23/11/2026). &quot;Aceptar&quot; controla las fechas; si hay errores, vuelve la ventana con lo elegido y los errores (los de cada fecha, debajo de ella; los del rango, arriba de los botones). Sin fecha: &quot;Ingrese la fecha de inicio.&quot; / &quot;Ingrese la fecha de finalización.&quot;. Una fecha que no existe o que no se puede leer (el calendario no la deja elegir, pero se puede escribir a mano en la dirección): &quot;La fecha de inicio no es una fecha válida.&quot; / &quot;La fecha de finalización no es una fecha válida.&quot;. El inicio después del fin: &quot;La fecha de inicio no puede ser posterior a la de finalización.&quot;. Una fecha posterior a hoy: &quot;El rango no puede incluir fechas posteriores a hoy.&quot;. Hoy se puede elegir. No hay un largo mínimo ni máximo: un día o varios años. |
| D-1225 | **El rango que llega hasta hoy** (respuesta del autor 1043, 23/11/2026; corrige D-1207 para ese caso). El reporte incluye los logs de hoy hasta el momento de generarlo, y &quot;Registros incluidos&quot; lo dice: &quot;… entre el 16/11/2026 00:00:00 y el 23/11/2026 09:10:15.&quot;. Si el rango termina antes de hoy, como en D-1207: &quot;… y el 22/11/2026 23:59:59.&quot;. |
| D-1226 | **La confirmación** (CU-60, paso 3; respuesta del autor 1044, 23/11/2026; como el informe, D-1116). Con las fechas válidas, la ventana &quot;Generar reporte&quot; pregunta: &quot;¿Está seguro que desea generar un reporte de auditoría desde el 16/11/2026 hasta el 22/11/2026? Una vez creado, el reporte no podrá ser borrado.&quot;, con &quot;Confirmar&quot; y &quot;Cancelar&quot;, sin X. &quot;Cancelar&quot; vuelve a la ventana del rango, con las fechas elegidas (CU-60, secuencia alternativa del paso 3: no se genera nada). |
| D-1227 | **En segundo plano, de a uno** (respuesta del autor 1045, 23/11/2026; como el informe, D-1117 y D-1118). &quot;Confirmar&quot; vuelve a controlar las fechas y pide la generación a una tarea en segundo plano: un rango largo puede tener miles de logs y el PDF tardaría más que el límite del servidor. La pantalla se recarga con: &quot;Se está generando el reporte del 16/11/2026 al 22/11/2026. Cuando esté listo, le llegará por correo y aparecerá en esta lista.&quot;; al terminar, el reporte no se abre solo. Un reporte por vez: al confirmar se pone una marca en la caché, que la tarea quita al terminar (salga bien o mal, antes de los correos) y que vence sola a los 5 minutos; con la marca puesta, &quot;Confirmar&quot; muestra el aviso &quot;Ya se está generando un reporte. Espere a que termine para pedir otro.&quot;. |
| D-1228 | **El correo y las notificaciones** (CU-60, pasos 8 y 9; respuesta del autor 1046, 23/11/2026; como el informe, D-1119). Al gerente, el correo &quot;Reporte de auditoría — 16/11/2026 al 22/11/2026&quot;: &quot;Se generó el reporte de auditoría RPA-00000001, del 16/11/2026 al 22/11/2026, a pedido de Gabriela Gómez. Lo encontrás adjunto y en la pantalla de reportes.&quot;, con el PDF adjunto (&quot;RPA-00000001.pdf&quot;). Y la notificación &quot;Reporte de auditoría generado&quot;, &quot;RPA-00000001 (16/11/2026 al 22/11/2026)&quot;, del gerente y solo para él. |
| D-1229 | **Las fallas** (CU-60, excepción del paso 8; respuesta del autor 1046, 23/11/2026; como el informe, D-1120). Si falla el correo: el reporte queda guardado y la notificación &quot;Reporte de auditoría sin enviar&quot; dice &quot;El reporte RPA-00000001 se guardó, pero no se pudo enviar por correo: consúltelo desde la pantalla de reportes.&quot;. Si falla la generación: no queda nada guardado (ni el archivo ni el log), y la notificación &quot;Reporte de auditoría no generado&quot; y el correo &quot;Reporte de auditoría no generado — 16/11/2026 al 22/11/2026&quot; dicen &quot;No se pudo generar el reporte de auditoría del 16/11/2026 al 22/11/2026. Vuelva a pedirlo desde la pantalla de reportes.&quot;. Las fallas quedan en el registro del servidor. |
| D-1230 | **El guardado y su log** (CU-60, paso 7; CO-70; respuesta del autor 1047, 23/11/2026; con D-1133, D-1177 y D-1180). Como el informe (D-1086), en una sola transacción: el código siguiente (&quot;RPA-00000001&quot;), el PDF del paso 5 con los logs del rango, el reporte (con la fecha y hora del momento, el gerente, el rango y el archivo `reportes/RPA-00000001.pdf`), un vínculo por cada log incluido y el log &quot;Reporte de auditoría generado&quot; (Alta, Auditoría, del gerente), con el reporte en Después y sin la lista de sus logs. Si algo falla, no queda nada, tampoco el archivo. El log del reporte se registra después de juntar los logs: no entra en su propio reporte, sí en el siguiente que lo abarque. Con él, CP-2138 deja de fallar: su caso se agrega a la tabla, y se hace la mutación de CP-2138 pendiente desde D-1180. |
| D-1231 | **Cómo se prueba** (respuesta del autor 1048, 23/11/2026; como el informe a pedido, D-1122). `apps/auditoria/tests/test_generar_reporte.py`: las ventanas, por la pantalla; la tarea, llamándola; el correo, con la bandeja de prueba; las fallas, simuladas. El recorrido completo de CU-60 se decide en el paso 9. |

---

## 3. Casos de prueba

#### CP-2184 — El botón y la ventana del rango

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2184)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón y la ventana del rango</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el botón de la pestaña, la ventana del rango y que solo el gerente pueda pedir un reporte.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formulario y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-60; D-1223</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez y el empleado Martín Sosa.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, abrir la pestaña de reportes.</td></tr><tr><td>2</td><td>Tocar &quot;Generar reporte&quot;.</td></tr><tr><td>3</td><td>Con el empleado, pedir la ventana del rango, su &quot;Aceptar&quot;, el &quot;Cancelar&quot; de la confirmación y el &quot;Confirmar&quot; con el rango del 16/11/2026 al 22/11/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el botón &quot;Generar reporte&quot;, que pide la ventana del rango. Paso 2: la ventana &quot;Generar reporte&quot;, con &quot;Fecha de inicio&quot; y &quot;Fecha de finalización&quot; como campos de fecha (calendario) vacíos, &quot;Aceptar&quot;, &quot;Cancelar&quot; y la X. Paso 3: cada paso, &quot;No tiene acceso a los reportes de auditoría.&quot;; no se pide ninguna generación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2185 — Las validaciones del rango

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2185)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las validaciones del rango</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica cada error del rango, que la ventana vuelva con lo elegido, y que se acepten hoy, un solo día y un rango de años.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formulario y plantillas), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-60 (paso 4 y su excepción); D-1224</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los rangos de los pasos (las fechas, como las envía el calendario, aaaa-mm-dd).</td></tr>
<tr><th rowspan="9" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>&quot;Aceptar&quot; sin fechas.</td></tr><tr><td>2</td><td>&quot;Aceptar&quot; con el inicio &quot;2026-02-31&quot; y el fin &quot;16/11/2026&quot; (escritos a mano).</td></tr><tr><td>3</td><td>&quot;Aceptar&quot; del 22/11/2026 al 16/11/2026.</td></tr><tr><td>4</td><td>&quot;Aceptar&quot; del 16/11/2026 al 24/11/2026.</td></tr><tr><td>5</td><td>&quot;Aceptar&quot; del 24/11/2026 al 24/11/2026.</td></tr><tr><td>6</td><td>&quot;Aceptar&quot; del 23/11/2026 al 23/11/2026.</td></tr><tr><td>7</td><td>&quot;Aceptar&quot; del 16/11/2026 al 16/11/2026.</td></tr><tr><td>8</td><td>&quot;Aceptar&quot; del 01/01/2023 al 23/11/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana, con &quot;Ingrese la fecha de inicio.&quot; y &quot;Ingrese la fecha de finalización.&quot;. Paso 2: &quot;La fecha de inicio no es una fecha válida.&quot; y &quot;La fecha de finalización no es una fecha válida.&quot;. Paso 3: &quot;La fecha de inicio no puede ser posterior a la de finalización.&quot;, con las fechas elegidas en sus campos. Pasos 4 y 5: &quot;El rango no puede incluir fechas posteriores a hoy.&quot;. Pasos 6 a 8: la confirmación, sin errores.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2186 — La confirmación y volver

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2186)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación y volver</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la pregunta de la confirmación y que &quot;Cancelar&quot; vuelva a la ventana del rango con las fechas, sin generar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formulario y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-60 (paso 3 y su secuencia alternativa); D-1226</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El rango del 16/11/2026 al 22/11/2026.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>&quot;Aceptar&quot; con el rango.</td></tr><tr><td>2</td><td>&quot;Cancelar&quot; de la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana &quot;Generar reporte&quot; con &quot;¿Está seguro que desea generar un reporte de auditoría desde el 16/11/2026 hasta el 22/11/2026? Una vez creado, el reporte no podrá ser borrado.&quot;, &quot;Confirmar&quot; y &quot;Cancelar&quot;, sin X. Paso 2: la ventana del rango con el 16/11/2026 y el 22/11/2026 elegidos. No hay ningún reporte ni ninguna generación pedida.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2187 — Pedir la generación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2187)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Pedir la generación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Confirmar&quot; pida la generación en segundo plano, ponga la marca y recargue la pestaña con el mensaje.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formulario y tarea simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-60; D-1227</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente. La caché está vacía. El pedido a la tarea se registra sin correrla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El rango del 16/11/2026 al 22/11/2026.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>&quot;Confirmar&quot; con el rango.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se pide una generación, con &quot;2026-11-16&quot;, &quot;2026-11-22&quot; y la gerente; la marca queda puesta; la respuesta lleva a la pestaña de reportes, que muestra &quot;Se está generando el reporte del 16/11/2026 al 22/11/2026. Cuando esté listo, le llegará por correo y aparecerá en esta lista.&quot;. Todavía no hay ningún reporte.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2188 — Un reporte a la vez

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2188)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un reporte a la vez</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, mientras se genera un reporte, no se pueda pedir otro, y que la marca venza a los 5 minutos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas y tarea simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1227</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente. El pedido a la tarea se registra sin correrla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El rango del 16/11/2026 al 22/11/2026.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>&quot;Confirmar&quot; con el rango.</td></tr><tr><td>2</td><td>Enseguida, &quot;Confirmar&quot; de nuevo.</td></tr><tr><td>3</td><td>A las 09:15:16 (5 minutos y 1 segundo después), &quot;Confirmar&quot; de nuevo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide la generación. Paso 2: la ventana de aviso &quot;Ya se está generando un reporte. Espere a que termine para pedir otro.&quot;; no se pide otra. Paso 3: la marca venció: se pide la segunda generación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2189 — Generar y guardar el reporte

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2189)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Generar y guardar el reporte</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el reporte se guarde con su código, su fecha y hora, el gerente, el rango, su PDF y sus logs, y que el siguiente tome el código siguiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo, reporte y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-60 (pasos 5 a 7); CO-70; D-1230</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs 120 a 123 y el rango del 16/11/2026 al 22/11/2026.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Generar el reporte del rango para la gerente.</td></tr><tr><td>2</td><td>Generar otro, del 23/11/2026 al 23/11/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: RPA-00000001, del 23/11/2026 a las 09:10:15, de la gerente, del 16/11/2026 al 22/11/2026, con el archivo `reportes/RPA-00000001.pdf`, que es un PDF; vinculado a los logs 121 y 122 (no al 120 ni al 123). Paso 2: RPA-00000002, vinculado al log 123 y al log del primer reporte.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2190 — El log del reporte

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2190)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El log del reporte</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de &quot;Reporte de auditoría generado&quot;, con el reporte y sin sus logs, y que no entre en su propio reporte.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo, reporte y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-01; D-1230</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs 120 a 123 y el rango del 16/11/2026 al 23/11/2026.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Generar el reporte del rango para la gerente.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Reporte de auditoría generado&quot;: Alta, Auditoría, de la gerente, sin instancia anterior; en la posterior, el reporte: el código RPA-00000001, la gerente, la fecha y hora de creación, el rango y el archivo, sin la lista de sus logs. El reporte está vinculado a los logs 121, 122 y 123, no al suyo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2191 — Si falla la generación, no queda nada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2191)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla la generación, no queda nada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si falla el PDF, el guardado o el log, no quede el reporte, ni sus vínculos, ni el archivo, ni el log.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y base de datos), caja negra (fallas simuladas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1230</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El rango del 16/11/2026 al 22/11/2026.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Generar el reporte con el armado del PDF fallando.</td></tr><tr><td>2</td><td>Generarlo con el guardado de los vínculos fallando.</td></tr><tr><td>3</td><td>Generarlo con el log fallando.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada paso, la generación falla y no queda ningún reporte, ningún vínculo, ningún archivo en la carpeta ni ningún log nuevo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2192 — El rango que llega hasta hoy

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2192)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El rango que llega hasta hoy</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el rango termina hoy, el reporte diga que incluye los logs hasta el momento de generarlo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función del reporte y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1225, D-1207</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los rangos del 16/11/2026 al 23/11/2026 y del 16/11/2026 al 22/11/2026.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del reporte del 16/11/2026 al 23/11/2026, generado el 23/11/2026 a las 09:10:15.</td></tr><tr><td>2</td><td>Armar el del 16/11/2026 al 22/11/2026, generado en el mismo momento.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Registros incluidos: todos los comprendidos entre el 16/11/2026 00:00:00 y el 23/11/2026 09:10:15.&quot;. Paso 2: &quot;… y el 22/11/2026 23:59:59.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2193 — La tarea: el correo y la notificación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2193)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La tarea: el correo y la notificación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea genere el reporte, quite la marca y mande el correo con el PDF y la notificación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, modelo, correo y anuncio), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-60 (pasos 8 y 9); D-1227, D-1228</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. La marca está puesta. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El rango del 16/11/2026 al 22/11/2026, pedido por la gerente.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr la tarea con &quot;2026-11-16&quot;, &quot;2026-11-22&quot; y la gerente.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">RPA-00000001 guardado; la marca, quitada; un correo a gerente@gama.com, &quot;Reporte de auditoría — 16/11/2026 al 22/11/2026&quot;, con &quot;Se generó el reporte de auditoría RPA-00000001, del 16/11/2026 al 22/11/2026, a pedido de Gabriela Gómez. Lo encontrás adjunto y en la pantalla de reportes.&quot; y el adjunto &quot;RPA-00000001.pdf&quot;, igual al archivo guardado; y la notificación &quot;Reporte de auditoría generado&quot;, &quot;RPA-00000001 (16/11/2026 al 22/11/2026)&quot;, de la gerente, solo para el gerente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2194 — Si falla el correo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2194)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el correo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el correo no se puede enviar, el reporte quede guardado y la notificación lo avise.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, modelo, correo y anuncio), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-60 (excepción del paso 8); D-1229</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. La marca está puesta. Hay un oyente de prueba en el anuncio de operaciones. Enviar el correo falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El rango de CP-2193.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr la tarea.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">RPA-00000001 guardado, con su archivo; la marca, quitada; ningún correo; la notificación &quot;Reporte de auditoría sin enviar&quot;, &quot;El reporte RPA-00000001 se guardó, pero no se pudo enviar por correo: consúltelo desde la pantalla de reportes.&quot;, solo para el gerente; ninguna de &quot;Reporte de auditoría generado&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2195 — Si falla la generación en la tarea

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2195)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla la generación en la tarea</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la generación falla, no quede nada, se quite la marca, y la notificación y el correo pidan volver a pedirlo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, modelo, correo y anuncio), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1227, D-1229</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. La marca está puesta. Hay un oyente de prueba en el anuncio de operaciones. El armado del PDF falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El rango de CP-2193.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr la tarea.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Ningún reporte ni archivo; la marca, quitada; la notificación &quot;Reporte de auditoría no generado&quot;, &quot;No se pudo generar el reporte de auditoría del 16/11/2026 al 22/11/2026. Vuelva a pedirlo desde la pantalla de reportes.&quot;, solo para el gerente; y un correo a gerente@gama.com, &quot;Reporte de auditoría no generado — 16/11/2026 al 22/11/2026&quot;, con ese mismo texto y sin adjunto.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2198 — Recorrido completo de CU-60 Generar reporte de auditoría

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2198)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de CU-60 Generar reporte de auditoría</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica CU-60 de principio a fin por las pantallas reales: con logs que dejan operaciones reales, la gerente pide un reporte, lo recibe por correo y queda en la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, plantillas, modelos y tarea), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-60; CO-70; RNF-01, RNF-02; D-1223 a D-1230, D-1237</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 23/11/2026 a las 09:10:15. La tarea corre en el momento. Los archivos se guardan en una carpeta temporal. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez (gerente@gama.com) y el empleado Martín Sosa (martin@gama.com). Antes del recorrido, por las pantallas: Martín inicia sesión con su correo y su contraseña, y la gerente da de alta al cliente Carlos Benítez (DNI 28456789).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la pestaña de reportes.</td></tr><tr><td>2</td><td>Tocar &quot;Generar reporte&quot;.</td></tr><tr><td>3</td><td>Elegir el 23/11/2026 como inicio y como fin, y tocar &quot;Aceptar&quot;.</td></tr><tr><td>4</td><td>Tocar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el botón &quot;Generar reporte&quot;. Paso 2: la ventana del rango, con el calendario. Paso 3: la confirmación. Paso 4: la pestaña, con &quot;Se está generando el reporte del 23/11/2026 al 23/11/2026. Cuando esté listo, le llegará por correo y aparecerá en esta lista.&quot; y RPA-00000001 en la lista. El reporte queda registrado con su PDF (empieza con &quot;%PDF&quot;) y vinculado a los logs del inicio de sesión de Martín y del alta del cliente; un correo a gerente@gama.com, &quot;Reporte de auditoría — 23/11/2026 al 23/11/2026&quot;, con el adjunto &quot;RPA-00000001.pdf&quot;, igual al archivo guardado; la notificación &quot;Reporte de auditoría generado&quot;; y el log de &quot;Reporte de auditoría generado&quot;, de la gerente, que no está en su propio reporte.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

CP-2138 (D-1180) deja de ser una falla esperada: en su tabla, &quot;Reporte de auditoría generado&quot; tiene su caso, CP-2190.

---

## 4. Elemento → casos

| Elemento | Casos |
|---|---|
| D-1223 | CP-2184 |
| D-1224 | CP-2185 |
| D-1225 | CP-2192 |
| D-1226 | CP-2186 |
| D-1227 | CP-2187, CP-2188, CP-2193, CP-2195 |
| D-1228 | CP-2193 |
| D-1229 | CP-2194, CP-2195 |
| D-1230 | CP-2189, CP-2190, CP-2191, CP-2138 |
| CU-60 | CP-2184 a CP-2190, CP-2193, CP-2194, CP-2198 |
| CO-70 | CP-2189 |
| RNF-01 | CP-2190 |
