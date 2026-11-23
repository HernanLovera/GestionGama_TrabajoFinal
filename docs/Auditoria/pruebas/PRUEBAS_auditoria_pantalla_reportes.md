# Pruebas — La pantalla de los reportes de auditoría

| | |
|---|---|
| **Módulo** | Auditoría (la pantalla de reportes) |
| **Alcance de esta versión** | Paso 7 del plan del módulo, hecho antes que el 6 (respuestas 1041 a y 1049 a 1058): la pestaña y quién entra (D-1214), la lista (D-1215), consultar un reporte (D-1216), descargarlo (D-1217), el archivo que no está (D-1218), filtrar por fecha (D-1219), buscar por código (D-1220), sin resultados (D-1221) y cómo se prueba (D-1222). CU-61, CU-62, CU-68 y CU-69; RNF-02. |
| **Código de pruebas** | `apps/auditoria/tests/test_vistas_reportes.py` |
| **Documentos relacionados** | [PRUEBAS_auditoria_pantalla_logs.md](PRUEBAS_auditoria_pantalla_logs.md) (la pantalla y la pestaña de logs, D-1188 a D-1190), [PRUEBAS_auditoria_modelos.md](PRUEBAS_auditoria_modelos.md) (el reporte, D-1133), `docs/Informes/pruebas/PRUEBAS_informes_pantalla.md` (la pantalla de informes, D-1106 a D-1114) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2176 y D-1214 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** La pestaña &quot;Reportes&quot;, solo para el gerente (D-1214); la lista (D-1215); la ventana de un reporte con su PDF y la descarga (D-1216, D-1217); el archivo que no está (D-1218); el filtro por fecha y la búsqueda, solos y juntos (D-1219, D-1220); y los textos sin resultados (D-1221).
- **Cómo.** Como la pantalla de informes (D-1222): con el cliente de pruebas de Django; los reportes, guardados directamente en la base, con un PDF de prueba en una carpeta temporal. El botón &quot;Generar reporte&quot; es del paso 6 (respuesta 1041 a).
- **Datos** (los usan todos los casos, salvo que el caso diga otra cosa). La gerente Gabriela Gómez (gerente@gama.com) y el empleado Martín Sosa (martin@gama.com). Los reportes de la gerente: RPA-00000001, del 01/11/2026 al 15/11/2026, creado el 16/11/2026 a las 08:00; RPA-00000002, del 16/11/2026 al 22/11/2026, creado el 23/11/2026 a las 09:10; RPA-00000003, del 23/11/2026 al 23/11/2026, creado el 23/11/2026 a las 18:30; cada uno con su PDF de prueba.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1214 | **La pestaña y quién entra** (CU-61, CU-62, CU-68, CU-69; respuesta del autor 1049, 23/11/2026; como la pantalla de logs, D-1188). La pestaña &quot;Reportes&quot; de la pantalla de auditoría lleva a `/auditoria/reportes/`; &quot;Logs&quot; sigue en `/auditoria/`; cada una marca la suya como activa, y la entrada &quot;Auditoria&quot; del menú queda activa en las dos. Con esto, &quot;Reportes&quot; deja de mostrarse sin llevar a ningún lado (D-1189). Solo entra el gerente: a cualquier otro usuario, la pantalla le muestra que no tiene acceso, y la ventana de un reporte, su PDF y su descarga, &quot;No tiene acceso a los reportes de auditoría.&quot;. El título es &quot;Auditoría&quot;, con la cantidad de la pestaña abierta (&quot;3 reportes&quot;). |
| D-1215 | **La lista** (RNF-02; respuesta del autor 1050, 23/11/2026; como la de informes, D-1107). Columnas: Código (&quot;RPA-00000001&quot;); Período (&quot;16/11/2026 al 22/11/2026&quot;); Fecha de creación (&quot;23/11/2026&quot;) y Hora de creación (&quot;09:10&quot;), separadas; Generado por (el nombre y el apellido de quien lo pidió: hoy, siempre el gerente, pero queda en el historial si el gerente cambia); y la acción &quot;Ver&quot;, sin &quot;Descargar&quot; (está en la ventana). Del más reciente al más viejo (por la fecha y hora de creación); 15 por página, con la cantidad de resultados. |
| D-1216 | **Consultar un reporte** (CU-61; respuesta del autor 1051, 23/11/2026; como el informe, D-1108). &quot;Ver&quot; abre la ventana &quot;Reporte RPA-00000001&quot;, con el PDF a la vista, en el visor del navegador, y el botón &quot;Descargar&quot;. El PDF lo entrega una dirección propia del reporte, solo al gerente, que se puede mostrar dentro de una página del propio sistema (y solo esa). Si el navegador no puede mostrarlo, en su lugar se ve &quot;Su navegador no puede mostrar el reporte aquí: use el botón Descargar.&quot;. |
| D-1217 | **Descargar** (CU-62; respuesta del autor 1052, 23/11/2026; como el informe, D-1109). El botón &quot;Descargar&quot; de la ventana baja el PDF con el nombre &quot;RPA-00000001.pdf&quot;, desde una dirección propia, solo al gerente; no se puede mostrar dentro de otra página. Al tocarlo, la ventana muestra &quot;Se descargó el reporte RPA-00000001.&quot;. |
| D-1218 | **El archivo que no está** (respuesta del autor 1053, 23/11/2026; como el informe, D-1110). Si el PDF del reporte no está en la carpeta de los archivos: &quot;Ver&quot; abre la ventana con el aviso &quot;No se encontró el archivo del reporte RPA-00000001.&quot;, sin el PDF ni &quot;Descargar&quot;; y si se pide el PDF o la descarga por su dirección, se vuelve a la pantalla de reportes con ese mismo aviso de error. Si se pide la ventana de un reporte que no existe (por ejemplo, escribiendo la dirección a mano): la ventana de aviso &quot;El reporte no existe.&quot;, como en los logs (D-1197; respuesta del autor 1062). |
| D-1219 | **Filtrar por fecha** (CU-68; respuesta del autor 1054, 23/11/2026; como el informe, D-1111). Un campo de fecha, con el calendario del navegador: muestra los reportes creados ese día, en hora de Argentina. Se combina con la búsqueda; si se borra la fecha, deja de filtrar. El botón &quot;Limpiar filtros&quot; borra la fecha y la búsqueda. Los filtros quedan en la dirección, también al pasar de página; un valor escrito a mano que no se puede validar no restringe. En `Cambios_pendientes`: la secuencia alternativa de CU-68 dice &quot;recupera los logs&quot;, por &quot;los reportes&quot;. |
| D-1220 | **Buscar por código** (CU-69; respuesta del autor 1055, 23/11/2026; como el informe, D-1112). Un campo &quot;Buscar reporte&quot;: muestra los reportes cuyo código contiene el texto, sin distinguir mayúsculas, mientras se escribe, con una pausa de 0,4 segundos desde la última tecla. Se combina con la fecha; si se borra el texto, deja de buscar. |
| D-1221 | **Sin resultados** (respuesta del autor 1056, 23/11/2026; como el informe, D-1113). Si no hay ningún reporte: &quot;Todavía no hay reportes.&quot;. Si hay reportes pero ninguno coincide: &quot;No se encontraron reportes.&quot;. |
| D-1222 | **Cómo se prueba** (respuesta del autor 1058, 23/11/2026; como la pantalla de informes, D-1114). `apps/auditoria/tests/test_vistas_reportes.py`, con el cliente de pruebas de Django; los reportes, guardados directamente en la base, con un PDF de prueba en una carpeta temporal. El botón &quot;Generar reporte&quot; es del paso 6. Los recorridos completos se deciden en el paso 9 (respuesta 1057). |
| D-1237 | **Los recorridos completos** (respuestas del autor 1077 a 1079, 23/11/2026; como en los otros módulos, D-947 y D-1127). Un caso por CU que lo recorre de principio a fin por las pantallas reales: CU-60 (CP-2198, en [PRUEBAS_auditoria_generar_reporte.md](PRUEBAS_auditoria_generar_reporte.md)), con logs que dejan operaciones reales hechas por las pantallas, y CU-62 (CP-2199, en este documento). CU-61 no lleva recorrido (respuesta 1077); CU-63 ya lo tiene (CP-2162, D-1202); CU-64 a CU-69, los filtros y las búsquedas, tampoco: ya los cubren sus casos, por la pantalla real. Están también en `Extras/Casos_recorrido_por_CU.md`. |

---

## 3. Casos de prueba

#### CP-2176 — Quién entra a los reportes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2176)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Quién entra a los reportes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que solo el gerente entre a la pestaña de reportes, a la ventana de un reporte, a su PDF y a su descarga.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-61, CU-62, CU-68, CU-69; D-1214</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez, el empleado Martín Sosa y RPA-00000001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, abrir la pestaña de reportes.</td></tr><tr><td>2</td><td>Con el empleado, pedir la pestaña de reportes, la búsqueda, la ventana de RPA-00000001, su PDF y su descarga.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la pantalla, con la entrada &quot;Auditoria&quot; del menú activa. Paso 2: la pestaña y la búsqueda muestran que no tiene acceso; la ventana, el PDF y la descarga, &quot;No tiene acceso a los reportes de auditoría.&quot;; ninguna respuesta tiene el código ni el PDF.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2177 — Las pestañas y la lista de reportes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2177)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las pestañas y la lista de reportes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las dos pestañas y su enlace, la cantidad del título, las columnas de la lista, su orden y la acción Ver sin Descargar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-02; D-1214, D-1215</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los tres reportes de la sección 1.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la pestaña de reportes.</td></tr><tr><td>2</td><td>Abrir la pestaña de logs.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el título &quot;Auditoría&quot; con &quot;3 reportes&quot;; las pestañas &quot;Logs&quot;, que lleva a /auditoria/, y &quot;Reportes&quot;, la activa. Las columnas Código, Período, Fecha de creación, Hora de creación, Generado por y Acciones; las filas, en este orden: RPA-00000003, &quot;23/11/2026 al 23/11/2026&quot;, &quot;23/11/2026&quot;, &quot;18:30&quot;, &quot;Gabriela Gómez&quot;; RPA-00000002, &quot;16/11/2026 al 22/11/2026&quot;, &quot;23/11/2026&quot;, &quot;09:10&quot;, &quot;Gabriela Gómez&quot;; RPA-00000001, &quot;01/11/2026 al 15/11/2026&quot;, &quot;16/11/2026&quot;, &quot;08:00&quot;, &quot;Gabriela Gómez&quot;. Cada fila tiene &quot;Ver&quot; y ninguna &quot;Descargar&quot;. Paso 2: la pestaña &quot;Reportes&quot; lleva a /auditoria/reportes/.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2178 — El paginado y sin resultados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2178)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El paginado y sin resultados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la lista muestre 15 reportes por página, que al pasar de página se conserve el filtro, y los textos sin reportes y sin coincidencias.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1215, D-1219, D-1221</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente. Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Paso 1: sin reportes. Pasos 2 a 4: 16 reportes de la gerente, RPA-00000001 a RPA-00000016, del 22/11/2026 al 22/11/2026, creados el 23/11/2026, uno por minuto, de las 00:01 (el 1) a las 00:16 (el 16).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin reportes, abrir la pestaña.</td></tr><tr><td>2</td><td>Con los 16 reportes, abrir la pestaña y pasar a la página 2.</td></tr><tr><td>3</td><td>Filtrar por el 23/11/2026 y pasar a la página 2 con su enlace.</td></tr><tr><td>4</td><td>Buscar &quot;RPA-9&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Todavía no hay reportes.&quot; y &quot;0 reportes&quot;. Paso 2: la primera página tiene 15 reportes (del 16 al 2) y la segunda, 1 (el 1); la cantidad de resultados es 16. Paso 3: el enlace a la página 2 conserva la fecha, y la página 2 tiene RPA-00000001. Paso 4: &quot;No se encontraron reportes.&quot; y la cantidad de resultados es 0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2179 — Ver un reporte

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2179)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ver un reporte</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana del reporte con el PDF incrustado, el texto para el navegador que no lo muestra, el botón Descargar con su aviso, y el PDF que entrega la dirección del reporte.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-61; D-1216, D-1217</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">RPA-00000002, con su PDF de prueba.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de RPA-00000002 (como la pide &quot;Ver&quot;).</td></tr><tr><td>2</td><td>Pedir el PDF por la dirección que muestra la ventana.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana &quot;Reporte RPA-00000002&quot; muestra el PDF desde la dirección del PDF del reporte; en su lugar, si el navegador no puede mostrarlo, &quot;Su navegador no puede mostrar el reporte aquí: use el botón Descargar.&quot;; tiene el botón &quot;Descargar&quot;, que lleva a la dirección de la descarga, y el aviso &quot;Se descargó el reporte RPA-00000002.&quot;, que se muestra al tocarlo. Paso 2: el PDF del reporte (application/pdf), para mostrarse en la página (no como descarga), que se puede mostrar dentro de una página del propio sistema.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2180 — Descargar un reporte

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2180)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descargar un reporte</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la descarga entregue el PDF del reporte como archivo, con su nombre, y que no se pueda mostrar dentro de otra página.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-62; D-1217</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">RPA-00000002, con su PDF de prueba.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la descarga de RPA-00000002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El PDF del reporte (application/pdf), como descarga, con el nombre &quot;RPA-00000002.pdf&quot;, que no se puede mostrar dentro de otra página.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2181 — El archivo que no está

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2181)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El archivo que no está</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si falta el PDF de un reporte, la ventana lo avise sin el PDF ni Descargar, y que el PDF y la descarga vuelvan a la pantalla con el aviso; y el aviso de un reporte que no existe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1218</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente. Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">RPA-00000001, sin su archivo en la carpeta.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de RPA-00000001.</td></tr><tr><td>2</td><td>Pedir su PDF por su dirección.</td></tr><tr><td>3</td><td>Pedir su descarga.</td></tr><tr><td>4</td><td>Pedir la ventana del reporte 999, que no existe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana muestra &quot;No se encontró el archivo del reporte RPA-00000001.&quot;, sin el PDF ni &quot;Descargar&quot;. Pasos 2 y 3: se vuelve a la pestaña de reportes, que muestra el aviso de error &quot;No se encontró el archivo del reporte RPA-00000001.&quot;. Paso 4: la ventana de aviso &quot;El reporte no existe.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2182 — Filtrar por fecha

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2182)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por fecha</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la fecha traiga los reportes creados ese día en hora de Argentina, también en los bordes del día, y que, borrada, deje de filtrar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formulario y modelos), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-68; D-1219</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente. Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los reportes de la gerente RPA-00000001, creado el 22/11/2026 a las 23:59; RPA-00000002, el 23/11/2026 a las 00:00; RPA-00000003, el 23/11/2026 a las 23:59; y RPA-00000004, el 24/11/2026 a las 00:00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por el 23/11/2026.</td></tr><tr><td>2</td><td>Borrar la fecha.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: RPA-00000003 y RPA-00000002, en ese orden; &quot;2 reportes&quot;; llega solo la tabla con la cantidad, sin el menú. Paso 2: los cuatro.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2183 — Buscar por código, con la fecha

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2183)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar por código, con la fecha</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la búsqueda traiga los reportes cuyo código contiene el texto, sin distinguir mayúsculas, que se combine con la fecha, y los campos de la pantalla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formulario y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-69; D-1219, D-1220</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente. Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los reportes de CP-2182.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;rpa-0000000&quot;.</td></tr><tr><td>2</td><td>Buscar &quot;03&quot;.</td></tr><tr><td>3</td><td>Buscar &quot;0000000&quot; con la fecha 23/11/2026.</td></tr><tr><td>4</td><td>Buscar &quot;04&quot; con la fecha 23/11/2026.</td></tr><tr><td>5</td><td>Abrir la pestaña con &quot;03&quot; y la fecha 23/11/2026 en la dirección.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los cuatro. Paso 2: RPA-00000003. Paso 3: RPA-00000003 y RPA-00000002. Paso 4: &quot;No se encontraron reportes.&quot;. Paso 5: el campo &quot;Buscar reporte&quot; con &quot;03&quot; y el de la fecha con el 23/11/2026; el botón &quot;Limpiar filtros&quot;; la búsqueda se pide mientras se escribe, con una pausa de 0,4 segundos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2199 — Recorrido completo de CU-62 Descargar reporte de auditoría

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2199)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de CU-62 Descargar reporte de auditoría</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica CU-62 de principio a fin por la pantalla real: la gerente abre un reporte y lo descarga.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-62; RNF-02; D-1214, D-1216, D-1217, D-1237</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente. Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez. RPA-00000001, generado por el sistema con su PDF real.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la pestaña de reportes y tocar &quot;Ver&quot; en RPA-00000001.</td></tr><tr><td>2</td><td>Tocar &quot;Descargar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana &quot;Reporte RPA-00000001&quot;, con el botón &quot;Descargar&quot; y el aviso &quot;Se descargó el reporte RPA-00000001.&quot;, que se muestra al tocarlo. Paso 2: la descarga del archivo &quot;RPA-00000001.pdf&quot; (application/pdf), igual al archivo guardado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Elemento → casos

| Elemento | Casos |
|---|---|
| D-1214 | CP-2176, CP-2177 |
| D-1215 | CP-2177, CP-2178 |
| D-1216 | CP-2179 |
| D-1217 | CP-2179, CP-2180 |
| D-1218 | CP-2181 |
| D-1219 | CP-2178, CP-2182, CP-2183 |
| D-1220 | CP-2183 |
| D-1221 | CP-2178, CP-2183 |
| CU-61 | CP-2176, CP-2179 |
| CU-62 | CP-2176, CP-2180, CP-2199 |
| D-1237 | CP-2198, CP-2199 |
| CU-68 | CP-2182 |
| CU-69 | CP-2183 |
