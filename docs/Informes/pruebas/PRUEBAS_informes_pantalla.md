# Pruebas — La pantalla de informes

| | |
|---|---|
| **Módulo** | Informes estadísticos (pantalla) |
| **Alcance de esta versión** | Pasos 7 y 8 del plan del módulo, juntos (respuesta del autor del 21/11/2026): la pantalla de informes con la lista (D-1106, D-1107), consultar un informe (D-1108), descargarlo (D-1109), el archivo que no está (D-1110), filtrar por fecha (D-1111), buscar por código (D-1112), sin resultados (D-1113) y cómo se prueba (D-1114). CU-56 a CU-59, RF-17. |
| **Código de pruebas** | `apps/informes/tests/test_vistas_informes.py` |
| **Documentos relacionados** | [PRUEBAS_informes_modelos.md](PRUEBAS_informes_modelos.md) (el modelo y quién accede, D-1050), [PRUEBAS_informes_pdf.md](PRUEBAS_informes_pdf.md) (el PDF) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2018 y D-1106 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Quién entra (D-1106), la lista (D-1107), la ventana del informe con el PDF y la descarga (D-1108, D-1109), el archivo que no está (D-1110), el filtro por fecha y la búsqueda por código, solos y juntos (D-1111, D-1112), y los textos sin resultados (D-1113).
- **Cómo.** Pruebas de las pantallas con el cliente de pruebas de Django, como en los otros módulos: cada caso pide la pantalla como el navegador (con o sin HTMX) y verifica la respuesta. Los informes se guardan directamente en la base, con un PDF de prueba en una carpeta temporal (como D-1051) (D-1114).
- **Datos.** Informes automáticos y a pedido de 2026; la gerente Gabriela Gómez y el empleado cajero1.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1106 | **La pantalla y quién entra** (RF-17; respuesta del autor 810, 21/11/2026; con D-1050). La pantalla de informes, en `/informes/`, se abre desde la entrada &quot;Informes&quot; del menú lateral, que solo le aparece al gerente. Solo entra el gerente: a cualquier otro usuario, cualquier dirección del módulo (la pantalla, la ventana del informe, el PDF y la descarga) le muestra que no tiene acceso, como en roles. |
| D-1107 | **La lista** (RF-17; respuesta del autor 811, 21/11/2026). Similar a las otras pantallas. Columnas: Código (&quot;INF-00000001&quot;); Tipo (&quot;Automático&quot; o &quot;A pedido&quot;); Período (&quot;Octubre 2026&quot; si es de un mes; &quot;Mayo 2026 a Octubre 2026&quot; si es de varios); Fecha de creación (&quot;01/11/2026&quot;) y Hora de creación (&quot;00:10&quot;), separadas; Generado por (el nombre y el apellido del gerente, o &quot;Sistema&quot; si es automático); y la acción &quot;Ver&quot;. La lista no tiene &quot;Descargar&quot;: está en la ventana del informe. Del más reciente al más viejo (por la fecha y hora de creación); 15 por página, con la cantidad total de resultados, como las otras pantallas. |
| D-1108 | **Consultar un informe** (CU-56; respuestas del autor 812 a y 820 a, 21/11/2026). &quot;Ver&quot; abre una ventana, &quot;Informe INF-00000001&quot;, con el PDF a la vista, en el visor del navegador (sin librerías: el navegador lo muestra), y el botón &quot;Descargar&quot;. El PDF lo entrega una dirección propia del informe, solo al gerente, para mostrarse dentro de la página: esa dirección, y solo ella, se puede mostrar dentro de una página del propio sistema (el resto sigue sin poder mostrarse dentro de otra). Si el navegador no puede mostrar el PDF en la ventana (pasa en muchos celulares), en su lugar se ve &quot;Su navegador no puede mostrar el informe aquí: use el botón Descargar.&quot;. |
| D-1109 | **Descargar** (CU-57; respuestas del autor 811 y 813, 21/11/2026). El botón &quot;Descargar&quot; de la ventana baja el PDF con el nombre &quot;INF-00000001.pdf&quot;, desde una dirección propia, solo al gerente. Al tocarlo, la ventana muestra &quot;Se descargó el informe INF-00000001.&quot; (el sistema no puede saber cuándo termina la descarga en la computadora: el aviso se muestra al pedirla, en la página, sin pedirle nada más al servidor). |
| D-1110 | **El archivo que no está** (respuesta del autor 814, 21/11/2026). Si el PDF del informe no está en la carpeta de los archivos (por ejemplo, lo borraron a mano): &quot;Ver&quot; abre la ventana con el aviso &quot;No se encontró el archivo del informe INF-00000001.&quot;, sin el PDF ni &quot;Descargar&quot;; y si se pide el PDF o la descarga por su dirección, se vuelve a la pantalla de informes con ese mismo aviso de error, en lugar de un error del servidor. |
| D-1111 | **Filtrar por fecha** (CU-58, RF-17; respuesta del autor 815, 21/11/2026). Un campo de fecha, con el calendario del navegador: muestra los informes creados ese día (en hora de Argentina). Se combina con la búsqueda; si se borra la fecha, deja de filtrar. El botón &quot;Limpiar filtros&quot; borra la fecha y la búsqueda. Los filtros quedan en la dirección, como en las otras pantallas. |
| D-1112 | **Buscar por código** (CU-59; respuesta del autor 816, 21/11/2026). Un campo &quot;Buscar informe&quot;: muestra los informes cuyo código contiene el texto, sin distinguir mayúsculas, mientras se escribe (con la misma pausa que pedidos). Se combina con la fecha; si se borra el texto, deja de buscar. |
| D-1113 | **Sin resultados** (respuesta del autor 817, 21/11/2026). Si no hay ningún informe: &quot;Todavía no hay informes.&quot;. Si hay informes pero ninguno coincide con los filtros: &quot;No se encontraron informes.&quot;. |
| D-1114 | **Cómo se prueba** (respuesta del autor 819, 21/11/2026). Pruebas de las pantallas con el cliente de pruebas de Django; los informes guardados directamente en la base, con un PDF de prueba en una carpeta temporal. No se filtra por tipo ni por período, y el botón para generar un informe es del paso 6 (respuesta 818). |
| D-1127 | **Los recorridos completos** (respuestas del autor 861 b y 862, 22/11/2026; como en los otros módulos, D-947). Un caso por CU que lo recorre de principio a fin por las pantallas reales: CU-54 (en [PRUEBAS_informes_automatico.md](PRUEBAS_informes_automatico.md)), CU-55 (en [PRUEBAS_informes_a_pedido.md](PRUEBAS_informes_a_pedido.md)), CU-56 y CU-57 (en este documento). CU-58 y CU-59 (filtrar y buscar) no llevan recorrido: ya los cubren CP-2024 y CP-2025. Están también en `Extras/Casos_recorrido_por_CU.md`. |

---

## 3. Casos de prueba

### 1. La pantalla (D-1106, D-1107, D-1113)

#### CP-2018 — Solo el gerente entra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2018)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo el gerente entra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la entrada del menú solo le aparezca al gerente y que otro usuario no pueda entrar a ninguna dirección del módulo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla con los modelos de informes y usuarios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1106, D-1050; RF-17</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez y el empleado cajero1, con todos los permisos de los otros módulos. El informe automático INF-00000001, de octubre de 2026, con su PDF.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, abrir la pantalla del inventario.</td></tr><tr><td>2</td><td>Con el empleado, abrir la pantalla del inventario, y pedir la pantalla de informes, la ventana de INF-00000001, su PDF y su descarga.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el menú lateral tiene la entrada &quot;Informes&quot;, que lleva a /informes/. Paso 2: el menú no tiene la entrada &quot;Informes&quot;; cada dirección muestra que no tiene acceso, sin el PDF ni los datos del informe.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2019 — La lista de informes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2019)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La lista de informes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las columnas de la lista, el orden, la acción Ver sin Descargar y la cantidad de resultados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla con los modelos de informes y usuarios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1107; RF-17</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez. Los informes: INF-00000001, automático, de septiembre de 2026, creado el 01/10/2026 a las 00:10; INF-00000002, automático, de octubre de 2026, creado el 01/11/2026 a las 00:10; INF-00000003, a pedido de la gerente, de mayo a octubre de 2026, creado el 20/11/2026 a las 22:05.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, abrir la pantalla de informes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La tabla tiene las columnas Código, Tipo, Período, Fecha de creación, Hora de creación y Generado por, y las filas, en este orden: INF-00000003, &quot;A pedido&quot;, &quot;Mayo 2026 a Octubre 2026&quot;, &quot;20/11/2026&quot;, &quot;22:05&quot;, &quot;Gabriela Gómez&quot;; INF-00000002, &quot;Automático&quot;, &quot;Octubre 2026&quot;, &quot;01/11/2026&quot;, &quot;00:10&quot;, &quot;Sistema&quot;; INF-00000001, &quot;Automático&quot;, &quot;Septiembre 2026&quot;, &quot;01/10/2026&quot;, &quot;00:10&quot;, &quot;Sistema&quot;. Cada fila tiene &quot;Ver&quot; y ninguna &quot;Descargar&quot;. La cantidad de resultados es 3.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2020 — El paginado y sin resultados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2020)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El paginado y sin resultados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la lista muestre 15 informes por página, que al pasar de página se conserve el filtro, y los textos sin informes y sin coincidencias.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla con el modelo de informes), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1107, D-1113</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez. Paso 1: sin informes. Pasos 2 a 4: 16 informes automáticos, de enero de 2025 a abril de 2026, creados el 01/11/2026, uno por minuto, de las 00:01 (el de enero de 2025) a las 00:16 (el de abril de 2026).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin informes, abrir la pantalla.</td></tr><tr><td>2</td><td>Con los 16 informes, abrir la pantalla y pasar a la página 2.</td></tr><tr><td>3</td><td>Filtrar por el 01/11/2026 y pasar a la página 2 con su enlace.</td></tr><tr><td>4</td><td>Buscar &quot;INF-9&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Todavía no hay informes.&quot;. Paso 2: la primera página tiene 15 informes (del de abril de 2026 al de febrero de 2025) y la segunda, 1 (el de enero de 2025); la cantidad de resultados es 16. Paso 3: el enlace a la página 2 conserva la fecha, y la página 2 tiene el informe de enero de 2025. Paso 4: &quot;No se encontraron informes.&quot; y la cantidad de resultados es 0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Consultar y descargar (D-1108 a D-1110)

#### CP-2021 — Ver un informe

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2021)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ver un informe</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana del informe con el PDF incrustado, el texto para el navegador que no lo muestra, el botón Descargar con su aviso, y el PDF que entrega la dirección del informe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla con el modelo de informes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1108, D-1109; CU-56</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez. El informe automático INF-00000001, de octubre de 2026, con un PDF de prueba.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, pedir la ventana de INF-00000001 (como la pide &quot;Ver&quot;).</td></tr><tr><td>2</td><td>Pedir el PDF por la dirección que muestra la ventana.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana &quot;Informe INF-00000001&quot; muestra el PDF desde la dirección del PDF del informe; en su lugar, si el navegador no puede mostrarlo, &quot;Su navegador no puede mostrar el informe aquí: use el botón Descargar.&quot;; tiene el botón &quot;Descargar&quot;, que lleva a la dirección de la descarga del informe, y el aviso &quot;Se descargó el informe INF-00000001.&quot;, que se muestra al tocarlo. Paso 2: la respuesta es el PDF del informe (application/pdf), para mostrarse en la página (no como descarga), y se puede mostrar dentro de una página del propio sistema.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2022 — Descargar un informe

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2022)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descargar un informe</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la descarga entregue el PDF del informe como archivo, con su nombre, y que no se pueda mostrar dentro de otra página.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla con el modelo de informes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1109; CU-57</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-2021.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, pedir la descarga de INF-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La respuesta es el PDF del informe (application/pdf), como descarga, con el nombre &quot;INF-00000001.pdf&quot;, y no se puede mostrar dentro de otra página.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2023 — El archivo que no está

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2023)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El archivo que no está</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si falta el PDF de un informe, la ventana lo avise sin el PDF ni Descargar, y que el PDF y la descarga vuelvan a la pantalla con el aviso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla con el modelo de informes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1110</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez. El informe automático INF-00000001, de octubre de 2026, sin su archivo en la carpeta.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, pedir la ventana de INF-00000001.</td></tr><tr><td>2</td><td>Pedir su PDF por su dirección.</td></tr><tr><td>3</td><td>Pedir su descarga.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana muestra &quot;No se encontró el archivo del informe INF-00000001.&quot;, sin el PDF ni &quot;Descargar&quot;. Pasos 2 y 3: se vuelve a la pantalla de informes, que muestra el aviso de error &quot;No se encontró el archivo del informe INF-00000001.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. Filtrar y buscar (D-1111, D-1112)

#### CP-2024 — Filtrar por fecha

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2024)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por fecha</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el filtro muestre los informes creados ese día, con los bordes del día en hora de Argentina, que con HTMX llegue solo la tabla con el contador, y que sin fecha muestre todos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla con el modelo de informes), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1111; CU-58</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez. Los informes: INF-00000001, automático, creado el 31/10/2026 a las 23:59; INF-00000002, automático, creado el 01/11/2026 a las 00:00; INF-00000003, a pedido, creado el 01/11/2026 a las 23:59; INF-00000004, a pedido, creado el 02/11/2026 a las 00:00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, filtrar por el 01/11/2026 (como lo pide la pantalla, con HTMX).</td></tr><tr><td>2</td><td>Borrar la fecha.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: INF-00000003 e INF-00000002; la cantidad de resultados es 2; la respuesta trae la tabla y el contador &quot;2 informes&quot;, sin el menú lateral. Paso 2: los cuatro; la cantidad de resultados es 4.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2025 — Buscar por código, con la fecha

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2025)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar por código, con la fecha</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la búsqueda muestre los informes cuyo código contiene el texto, sin distinguir mayúsculas, combinada con la fecha, y que sin texto no busque.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla con el modelo de informes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1111, D-1112; CU-58, CU-59</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-2024.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la gerente, buscar &quot;inf-0000000&quot;.</td></tr><tr><td>2</td><td>Buscar &quot;03&quot;.</td></tr><tr><td>3</td><td>Buscar &quot;0000000&quot; con la fecha 01/11/2026.</td></tr><tr><td>4</td><td>Buscar &quot;04&quot; con la fecha 01/11/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los cuatro informes (sin distinguir mayúsculas). Paso 2: INF-00000003. Paso 3: INF-00000003 e INF-00000002 (la búsqueda y la fecha, juntas). Paso 4: &quot;No se encontraron informes.&quot;. La pantalla tiene el campo &quot;Buscar informe&quot;, el de la fecha y el botón &quot;Limpiar filtros&quot;, con los filtros aplicados en sus campos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. Los recorridos completos (D-1127)

#### CP-2040 — Recorrido completo de CU-56 Consultar informe de ventas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2040)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de CU-56 Consultar informe de ventas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica CU-56 de principio a fin por la pantalla real: la gerente elige un informe de la lista y lo ve completo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-56; RF-17; D-1106 a D-1108, D-1127</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente. Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez (gerente@gama.com). Las ventas y las reservas de octubre de 2026 (VTA-00000001 y VTA-00000002; RVA-00000001 y RVA-00000002). INF-00000001, automático, de octubre de 2026, generado por el sistema (con su PDF real).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la pantalla de informes.</td></tr><tr><td>2</td><td>Tocar &quot;Ver&quot; en INF-00000001.</td></tr><tr><td>3</td><td>Pedir el PDF por la dirección del visor de la ventana.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la lista con INF-00000001, &quot;Automático&quot;, &quot;Octubre 2026&quot;, &quot;Sistema&quot;. Paso 2: la ventana &quot;Informe INF-00000001&quot;, con el visor del PDF y el botón &quot;Descargar&quot;. Paso 3: el PDF del informe (application/pdf, para mostrarse en la página), igual al archivo guardado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2041 — Recorrido completo de CU-57 Descarga de informe de ventas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2041)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de CU-57 Descarga de informe de ventas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica CU-57 de principio a fin por la pantalla real: la gerente abre un informe y lo descarga.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-57; RF-17; D-1106, D-1108, D-1109, D-1127</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente. Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez (gerente@gama.com). Las ventas y las reservas de octubre de 2026 (VTA-00000001 y VTA-00000002; RVA-00000001 y RVA-00000002). INF-00000001, automático, de octubre de 2026, generado por el sistema (con su PDF real).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la pantalla de informes y tocar &quot;Ver&quot; en INF-00000001.</td></tr><tr><td>2</td><td>Tocar &quot;Descargar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana tiene el botón &quot;Descargar&quot; y el aviso &quot;Se descargó el informe INF-00000001.&quot;, que se muestra al tocarlo. Paso 2: la descarga del archivo &quot;INF-00000001.pdf&quot; (application/pdf), igual al archivo guardado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| RF-17: solo el gerente (D-1106, D-1050) | CP-2018 |
| RF-17: la lista con el código, la fecha y la hora (D-1107) | CP-2019, CP-2020 |
| CU-56: consultar un informe (D-1108) | CP-2021 |
| CU-57: descargar un informe (D-1109) | CP-2021, CP-2022 |
| El archivo que no está (D-1110) | CP-2023 |
| CU-58: filtrar por fecha (D-1111) | CP-2024, CP-2025 |
| CU-59: buscar por código (D-1112) | CP-2020, CP-2025 |
| Sin resultados (D-1113) | CP-2020, CP-2025 |
| CU-56 y CU-57: los recorridos completos (D-1127) | CP-2040, CP-2041 |

---

## 5. Cambios a realizar en la documentación del TF

Anotados también en `Extras/Cambios_pendientes_documentacion3.md` (sección 1.12).

| Dónde | Cambio | Decisión |
|---|---|---|
| CU-57 (paso 3) | El aviso de la descarga se muestra al pedirla: el sistema no puede saber cuándo termina la descarga en la computadora del usuario. | D-1109 |
| CU-56 | El informe se muestra en una ventana, con el visor de PDF del navegador; si el navegador no puede mostrarlo dentro de la página, se indica usar &quot;Descargar&quot;. | D-1108 |
