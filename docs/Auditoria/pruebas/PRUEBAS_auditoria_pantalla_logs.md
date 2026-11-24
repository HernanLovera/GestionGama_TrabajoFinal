# Pruebas — La pantalla de los logs de auditoría

| | |
|---|---|
| **Módulo** | Auditoría (la pantalla de logs) |
| **Alcance de esta versión** | Paso 4 del plan del módulo (respuestas 1000 a 1024; los datos sueltos de una instancia, D-1282, respuestas 1183 y 1184, 24/11/2026): quién entra (D-1188), la pantalla y sus pestañas (D-1189), la lista (D-1190), los filtros por tipo (D-1191), por módulo (D-1192), por fecha (D-1193) y por usuario (D-1194), la búsqueda por ID (D-1195), cómo se combinan (D-1196), los textos sin resultados (D-1197), la ventana de cada log (D-1198), los nombres de los datos (D-1199), sus valores (D-1200), las filas resaltadas (D-1201), los recorridos (D-1202), cómo se prueba (D-1203) y cómo se guardan las instancias para conservar su orden (D-1204). CU-63 a CU-67; RNF-01, RNF-03. |
| **Código de pruebas** | `apps/auditoria/tests/test_vistas_logs.py` |
| **Documentos relacionados** | [PRUEBAS_auditoria_registro.md](PRUEBAS_auditoria_registro.md) (qué guarda un log, D-1136 a D-1144), [PRUEBAS_auditoria_sesiones.md](PRUEBAS_auditoria_sesiones.md) (los logs del sistema, D-1183), `docs/Informes/pruebas/PRUEBAS_informes_pantalla.md` (la pantalla de informes, D-1106 a D-1114, D-1127) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2146 y D-1188 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** La pantalla de logs, solo para el gerente (D-1188), con sus dos pestañas (D-1189); la lista (D-1190); cada filtro y la búsqueda, solos y combinados (D-1191 a D-1196); los textos sin resultados (D-1197); y la ventana de cada log, con sus datos, los nombres, los valores y las filas resaltadas (D-1198 a D-1201); y que un log vuelva de la base con sus datos en el orden en que se guardaron (D-1204). Un caso recorre CU-63 de principio a fin (D-1202).
- **Cómo.** Con el cliente de pruebas de Django, como en la pantalla de informes (D-1203). Los logs se guardan directamente en la base, con su número, su fecha y hora y sus instancias.
- **Datos** (los usan todos los casos, salvo que el caso diga otra cosa).
  - Usuarios: la gerente Gabriela Gómez (gerente@gama.com); los empleados Martín Sosa (martin@gama.com) y Ana Ruiz (ana@gama.com); y la empleada Lucía López (lucia@gama.com), dada de baja.
  - Los logs 121 a 128 (las horas, en hora de Argentina):

| ID | Fecha y hora | Tipo de operación | Operación | Módulo | Usuario | Instancias |
|---|---|---|---|---|---|---|
| 121 | 22/11/2026 15:48:09 | Inicio de sesión | Inicio de sesión bloqueado | Usuarios | Sistema | después: el bloqueo |
| 122 | 22/11/2026 16:15:20 | Modificación | Cierre de consulta | Proveedores | Sistema | antes y después: la consulta |
| 123 | 22/11/2026 17:30:58 | Alta | Alta de cliente | Clientes | Ana Ruiz | después: el cliente |
| 124 | 22/11/2026 18:02:33 | Cierre de sesión | Cierre de sesión | Usuarios | Martín Sosa | ninguna |
| 125 | 22/11/2026 18:40:15 | Alta | Registro de venta | Ventas | Ana Ruiz | después: la venta; antes y después: el producto 2 (sección 4) |
| 126 | 22/11/2026 23:30:00 | Baja | Baja de producto | Inventario | Lucía López | antes y después: el producto |
| 127 | 23/11/2026 09:12:07 | Inicio de sesión | Inicio de sesión | Usuarios | Martín Sosa | después: la sesión |
| 128 | 23/11/2026 10:00:41 | Modificación | Modificación de producto | Inventario | Gabriela Gómez | antes y después: el producto y el fraccionado (sección 4) |

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1188 | **Quién entra** (CU-63 a CU-67; respuesta del autor 1000, 23/11/2026; como en informes, D-1106). La pantalla de logs, en `/auditoria/`, se abre desde la entrada &quot;Auditoría&quot; del menú lateral, que solo le aparece al gerente (hoy existe, sin llevar a ninguna pantalla). Solo entra el gerente: a cualquier otro usuario, la pantalla le muestra que no tiene acceso y la ventana de un log, el aviso &quot;No tiene acceso a los logs de auditoría.&quot;. |
| D-1189 | **La pantalla y sus pestañas** (respuestas del autor 1001 y 1008, 23/11/2026). Con la disposición de la pantalla de informes: el título &quot;Auditoría&quot; con la cantidad de resultados (&quot;128 logs&quot;), los filtros arriba, la tabla y las páginas abajo, y la consulta en una ventana. Tiene dos pestañas: &quot;Logs&quot;, la que se abre al entrar, y &quot;Reportes&quot;, con la pantalla de los reportes, como la de informes; esa pantalla es del paso 7, y hasta entonces la pestaña se muestra sin llevar a ninguna pantalla. |
| D-1190 | **La lista** (respuestas del autor 1001 y 1009, 23/11/2026). Columnas: ID del log; Fecha (&quot;23/11/2026&quot;); Hora, con los segundos (&quot;10:00:41&quot;); Tipo de operación; Operación; Módulo; Usuario (el nombre y el apellido guardados en el log, o &quot;Sistema&quot;); y la acción &quot;Ver&quot;. Del más reciente al más viejo (por la fecha y hora y, a la misma hora, por el ID); 15 por página. La cantidad del título es la de los resultados: cambia con los filtros (respuesta 1018). |
| D-1191 | **Filtrar por tipo de operación** (CU-64; respuesta del autor 1002, 23/11/2026; con D-1129). Las opciones: &quot;Todos&quot; y los cinco tipos (&quot;Alta&quot;, &quot;Baja&quot;, &quot;Modificación&quot;, &quot;Inicio de sesión&quot; y &quot;Cierre de sesión&quot;). &quot;Consulta&quot;, que nombra el CU, no se ofrece: las consultas no son logs. Con &quot;Todos&quot;, no restringe por tipo. En `Cambios_pendientes`: sacar &quot;Consulta&quot; del CU-64 y que su secuencia alternativa diga &quot;todos los tipos&quot; (hoy dice &quot;todos los meses&quot;). |
| D-1192 | **Filtrar por módulo** (pedido del autor y respuesta 1010, 23/11/2026). Las opciones: &quot;Todos&quot; y los diez módulos de los logs (&quot;Inventario&quot;, &quot;Descuentos&quot;, &quot;Ventas&quot;, &quot;Clientes&quot;, &quot;Usuarios&quot;, &quot;Roles&quot;, &quot;Proveedores&quot;, &quot;Pedidos&quot;, &quot;Informes&quot; y &quot;Auditoría&quot;), estén o no en algún log. Va entre el tipo de operación y la fecha. Con &quot;Todos&quot;, no restringe por módulo. No hay un CU para este filtro: en `Cambios_pendientes`, uno nuevo. |
| D-1193 | **Filtrar por fecha** (CU-65; respuestas del autor 1003 y 1018, 23/11/2026; como en informes, D-1111). Un campo de fecha, con el calendario del navegador: muestra los logs de ese día, en hora de Argentina (un log de las 23:30 del 22/11 es del 22/11). Si se borra la fecha, deja de filtrar. |
| D-1194 | **Filtrar por usuario** (CU-66; respuestas del autor 1004 y 992 a, 23/11/2026; con D-1183). Las opciones: &quot;Todos&quot;; &quot;Sistema&quot;, que trae los logs sin usuario (las operaciones automáticas); y todos los usuarios, también los dados de baja, por apellido y nombre (&quot;Gómez, Gabriela&quot;; el dado de baja, con &quot;(dado de baja)&quot;). Un usuario trae los logs que hizo él. Con &quot;Todos&quot;, no restringe por usuario. |
| D-1195 | **Buscar por ID** (CU-67; respuestas del autor 1005 y 1018, 23/11/2026; como en informes, D-1112). Un campo &quot;Buscar por ID del log&quot;: muestra los logs cuyo ID contiene el texto (&quot;12&quot; trae el 12, el 112, el 120…), mientras se escribe, con una pausa de 0,4 segundos desde la última tecla, como las otras búsquedas. El texto se toma sin los espacios de los extremos; si no es un número, no trae ningún log; si se borra, deja de buscar. |
| D-1196 | **Los filtros juntos** (CU-64 a CU-67; respuestas del autor 1010 y 1018, 23/11/2026; como en informes, D-1111). Un log aparece si cumple todos los filtros elegidos y la búsqueda. Quedan en la dirección, también al pasar de página; un valor escrito a mano que no se puede validar no restringe y no da error. El botón &quot;Limpiar filtros&quot; vuelve todo a &quot;Todos&quot; y borra la fecha y la búsqueda. |
| D-1197 | **Sin resultados y el log que no existe** (respuesta del autor 1016, 23/11/2026; como en informes, D-1113). Si no hay ningún log: &quot;Todavía no hay logs.&quot;. Si hay logs, pero ninguno coincide: &quot;No se encontraron logs.&quot;. Si se pide &quot;Ver&quot; de un log que no existe: la ventana de aviso &quot;El log no existe.&quot;, que solo ofrece cerrarla. |
| D-1198 | **Consultar un log** (CU-63; respuestas del autor 1006 a, 1013, 1015 y 1022, 23/11/2026). &quot;Ver&quot; abre la ventana &quot;Log 128&quot;. Arriba, los datos del log: ID del log, fecha y hora (&quot;23/11/2026 10:00:41&quot;), tipo de operación, operación, módulo y usuario. Debajo, una tabla por cada instancia guardada (el objeto de la operación y los afectados): primero las de Después, en su orden, y después las que solo están en Antes (respuesta 1022; así el objeto de la operación, que cada operación guarda primero, queda arriba), titulada con su nombre guardado y la primera letra en mayúscula (&quot;Producto&quot;, &quot;Producto 2&quot;, &quot;Descuento por expiración&quot;), sin distinguir el objeto de los afectados. Cada tabla tiene las columnas Dato, Antes y Después; sus filas son los datos guardados, en su orden (primero los de &quot;Antes&quot;, después los que solo están en &quot;Después&quot;). Si la instancia no está en un lado (un alta, una baja), esa columna muestra &quot;—&quot;. Un log sin instancias (el cierre de sesión) muestra solo sus datos. Las listas de objetos (los items, los lotes, las filas de un catálogo) se muestran como una tabla dentro de la celda, con una columna por dato; las listas de valores sueltos (los permisos de un rol, los roles de un usuario), un valor por renglón (respuesta 1019); una lista vacía, &quot;—&quot;. |
| D-1199 | **Los nombres de los datos** (respuestas del autor 1007, 1011 b y 1021, 23/11/2026). Cada dato se muestra con el nombre que tiene su campo en el modelo, con la primera letra en mayúscula (`precio_compra`: &quot;Precio de compra&quot;; `clave_cobro`: &quot;Clave de cobro&quot;). Seis campos se llaman distinto según el modelo, y en los logs se muestran siempre igual: `cod_producto`, &quot;Código del producto&quot;; `usuario`, &quot;Usuario&quot;; `nombre_usuario`, &quot;Nombre del usuario&quot;; `porcentaje_desc`, &quot;Porcentaje de descuento&quot;; `ganancia`, &quot;Ganancia (%)&quot;; `fecha_hora_registro`, &quot;Fecha y hora de registro&quot;. Y `lotes`, los lotes de un producto, se muestra &quot;Lotes&quot; (respuesta 1021): el campo de la orden de pago con ese nombre (&quot;lotes apartados&quot;) no está en ningún log. Un dato que no es un campo de un modelo (`dispositivo`, `última actividad`) se muestra con los guiones bajos como espacios y la primera letra en mayúscula (&quot;Dispositivo&quot;, &quot;Última actividad&quot;). Solo cambia cómo se muestra: los modelos y los logs guardados quedan igual. |
| D-1200 | **Cómo se muestran los valores** (respuestas del autor 1009 y 1012, 23/11/2026; con D-1138). Una fecha (&quot;2026-11-25&quot;), &quot;25/11/2026&quot;; una fecha con hora, en hora de Argentina, &quot;23/11/2026 10:00:41&quot;; un número con decimales (&quot;1200.00&quot;), con coma y punto de miles, &quot;1.200,00&quot;, sin el signo &quot;$&quot; (el log no distingue un importe de una cantidad); verdadero y falso, &quot;Sí&quot; y &quot;No&quot;; un valor vacío, &quot;—&quot;; lo demás, tal cual (los números enteros, los textos, &quot;(dato protegido)&quot; y &quot;(dato cambiado)&quot;). El valor guardado no cambia. |
| D-1201 | **Las filas resaltadas** (respuesta del autor 1014, 23/11/2026). En una instancia que está antes y después, se resalta la fila cuyo valor cambió: también si pasa de vacío a tener valor o al revés, si una lista cambió (la fila entera, sin resaltar dentro de la tabla de la celda) y si un dato protegido pasa a &quot;(dato cambiado)&quot;. Si la instancia está en un solo lado (un alta, una baja), no se resalta ninguna fila. |
| D-1202 | **Los recorridos completos** (respuesta del autor 1017, 23/11/2026; como en los otros módulos, D-947 y D-1127). Un caso que recorre CU-63 de principio a fin por la pantalla real. CU-64 a CU-67 (filtrar y buscar) no llevan recorrido: ya los cubren sus casos, por la pantalla real. Está también en `Extras/Casos_recorrido_por_CU.md`. |
| D-1203 | **Cómo se prueba** (respuestas del autor 1000 a 1019, 23/11/2026; como en informes, D-1114). `apps/auditoria/tests/test_vistas_logs.py`, con el cliente de pruebas de Django; los logs, guardados directamente en la base con su número. La pausa de 0,4 segundos de la búsqueda es del navegador: se prueba que la pantalla la pida, no que el navegador la respete. |
| D-1204 | **Las instancias guardadas en su orden** (respuesta del autor 1024 d, 23/11/2026; con D-1129). La instancia anterior y la posterior de cada log se guardan en la base como `json`, que conserva el texto tal como se guardó, y no como `jsonb` (el tipo que Django usa para un campo JSON en PostgreSQL), que reordena las claves de cada objeto por su largo: con `jsonb`, la ventana no podría mostrar los datos en el orden de D-1198. Para eso, un campo propio guarda y lee las instancias como `json`; una migración cambia el tipo de las dos columnas (con el respaldo previo de la base). Lo que se guarda no cambia: solo se conserva su orden. Los logs ya guardados quedan con el orden de `jsonb`. Con `json` la base no puede buscar ni comparar dentro de las instancias: ninguna parte del sistema lo hace (los filtros usan las columnas propias del log). |
| D-1282 | **Los datos sueltos de una instancia** (respuestas del autor 1183 y 1184, 24/11/2026). Casi todo lo que guarda un log es un objeto con sus datos (&quot;producto&quot;, &quot;fórmula&quot;); la modificación de la fórmula guarda además un dato suelto, &quot;productos recalculados&quot; (D-1147). La ventana del log y el reporte (D-1206) muestran los datos sueltos juntos, en un bloque &quot;Datos de la operación&quot;, con una fila por dato, como las demás: &quot;Productos recalculados | — | 1492&quot;. Antes, la ventana de esos logs no se abría y el reporte de un período que los incluía no se generaba. Se revisaron los logs reales de las 72 operaciones: es la única forma distinta de un objeto. |

---

## 3. Casos de prueba

#### CP-2146 — Quién entra a la pantalla de logs

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2146)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Quién entra a la pantalla de logs</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que solo el gerente vea la entrada del menú y entre a la pantalla y a la ventana de un log.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-63 a CU-67; D-1188</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez y el empleado Martín Sosa. El log 128.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de la gerente, abrir el inicio del sistema.</td></tr><tr><td>2</td><td>Con la sesión de Martín, abrir el inicio del sistema.</td></tr><tr><td>3</td><td>Con la sesión de Martín, abrir la pantalla de logs por su dirección.</td></tr><tr><td>4</td><td>Con la sesión de Martín, pedir la ventana del log 128 por su dirección.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el menú lateral tiene la entrada &quot;Auditoría&quot;, que lleva a la pantalla de logs. Paso 2: el menú no tiene la entrada. Paso 3: la pantalla de &quot;sin acceso&quot;, sin los logs. Paso 4: la ventana de aviso &quot;No tiene acceso a los logs de auditoría.&quot;, sin los datos del log.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2147 — La pantalla y sus pestañas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2147)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pantalla y sus pestañas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el título, la cantidad, las dos pestañas y los filtros de la pantalla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1189, D-1192</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs 121 a 128.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la pantalla de logs.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El título &quot;Auditoría&quot; con &quot;8 logs&quot;; las pestañas &quot;Logs&quot;, la activa, y &quot;Reportes&quot;; los filtros en este orden: &quot;Buscar por ID del log&quot;, Tipo de operación, Módulo, Fecha, Usuario y &quot;Limpiar filtros&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2148 — La lista de logs

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2148)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La lista de logs</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las columnas, el orden y la forma de cada dato de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-63; D-1190</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs 121 a 128.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la pantalla de logs.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las columnas ID del log, Fecha, Hora, Tipo de operación, Operación, Módulo, Usuario y Acciones. Los logs en el orden 128, 127, 126, 125, 124, 123, 122 y 121. La fila del 128: 128, &quot;23/11/2026&quot;, &quot;10:00:41&quot;, &quot;Modificación&quot;, &quot;Modificación de producto&quot;, &quot;Inventario&quot;, &quot;Gabriela Gómez&quot; y el botón &quot;Ver&quot;. La del 121 dice &quot;Sistema&quot;; la del 126, &quot;Lucía López&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2149 — Las páginas de la lista

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2149)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las páginas de la lista</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la lista muestre 15 logs por página, con la cantidad total, y que los filtros se conserven al pasar de página.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1190, D-1196</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs 1 a 20, de &quot;Alta de producto&quot;, de Gabriela Gómez, del 23/11/2026, uno por minuto desde las 08:00:00; y el log 21, de &quot;Inicio de sesión&quot;, de Martín Sosa, del 23/11/2026 a las 09:00:00.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la pantalla de logs.</td></tr><tr><td>2</td><td>Pasar a la página 2.</td></tr><tr><td>3</td><td>Filtrar por el tipo &quot;Alta&quot; y pasar a la página 2.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;21 logs&quot;; los logs 21 a 7. Paso 2: los logs 6 a 1. Paso 3: &quot;20 logs&quot;; los logs 5 a 1; el enlace de cada página conserva el tipo &quot;Alta&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2150 — Filtrar por tipo de operación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2150)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por tipo de operación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las opciones del filtro por tipo y los logs que trae cada una.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formulario y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-64; D-1191</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs 121 a 128.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la pantalla de logs.</td></tr><tr><td>2</td><td>Filtrar por &quot;Modificación&quot;.</td></tr><tr><td>3</td><td>Filtrar por &quot;Inicio de sesión&quot;.</td></tr><tr><td>4</td><td>Elegir &quot;Todos&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: las opciones &quot;Todos&quot;, &quot;Alta&quot;, &quot;Baja&quot;, &quot;Modificación&quot;, &quot;Inicio de sesión&quot; y &quot;Cierre de sesión&quot;, sin &quot;Consulta&quot;. Paso 2: &quot;2 logs&quot;: el 128 y el 122. Paso 3: &quot;2 logs&quot;: el 127 y el 121. Paso 4: &quot;8 logs&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2151 — Filtrar por módulo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2151)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por módulo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las opciones del filtro por módulo, también las de un módulo sin logs, y los logs que trae cada una.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formulario y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1192, D-1197</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs 121 a 128.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la pantalla de logs.</td></tr><tr><td>2</td><td>Filtrar por &quot;Inventario&quot;.</td></tr><tr><td>3</td><td>Filtrar por &quot;Auditoría&quot;.</td></tr><tr><td>4</td><td>Elegir &quot;Todos&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: las opciones &quot;Todos&quot;, &quot;Inventario&quot;, &quot;Descuentos&quot;, &quot;Ventas&quot;, &quot;Clientes&quot;, &quot;Usuarios&quot;, &quot;Roles&quot;, &quot;Proveedores&quot;, &quot;Pedidos&quot;, &quot;Informes&quot; y &quot;Auditoría&quot;. Paso 2: &quot;2 logs&quot;: el 128 y el 126. Paso 3: &quot;0 logs&quot; y &quot;No se encontraron logs.&quot;. Paso 4: &quot;8 logs&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2152 — Filtrar por fecha

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2152)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por fecha</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la fecha traiga los logs de ese día en hora de Argentina y que, borrada, deje de filtrar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formulario y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-65; D-1193</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs 121 a 128; el 126 es de las 23:30 del 22/11/2026, que en la hora universal ya es el 23/11.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por el 22/11/2026.</td></tr><tr><td>2</td><td>Filtrar por el 23/11/2026.</td></tr><tr><td>3</td><td>Borrar la fecha.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;6 logs&quot;: del 126 al 121. Paso 2: &quot;2 logs&quot;: el 128 y el 127. Paso 3: &quot;8 logs&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2153 — Filtrar por usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2153)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las opciones del filtro por usuario, con &quot;Sistema&quot; y los dados de baja, y los logs que trae cada una.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formulario y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-66; D-1194</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs 121 a 128 y los cuatro usuarios.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la pantalla de logs.</td></tr><tr><td>2</td><td>Filtrar por Martín Sosa.</td></tr><tr><td>3</td><td>Filtrar por &quot;Sistema&quot;.</td></tr><tr><td>4</td><td>Filtrar por Lucía López.</td></tr><tr><td>5</td><td>Elegir &quot;Todos&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: las opciones &quot;Todos&quot;, &quot;Sistema&quot;, &quot;Gómez, Gabriela&quot;, &quot;López, Lucía (dado de baja)&quot;, &quot;Ruiz, Ana&quot; y &quot;Sosa, Martín&quot;, en ese orden. Paso 2: &quot;2 logs&quot;: el 127 y el 124. Paso 3: &quot;2 logs&quot;: el 122 y el 121. Paso 4: &quot;1 log&quot;: el 126. Paso 5: &quot;8 logs&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2154 — Buscar por ID

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2154)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar por ID</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la búsqueda traiga los logs cuyo ID contiene el texto, mientras se escribe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formulario y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-67; D-1195, D-1197</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs 121 a 128 y, además, el log 12, de &quot;Alta de marca&quot;, de Gabriela Gómez, del 20/11/2026 a las 11:00:00.</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la pantalla de logs.</td></tr><tr><td>2</td><td>Buscar &quot;12&quot;.</td></tr><tr><td>3</td><td>Buscar &quot; 125 &quot; (con espacios).</td></tr><tr><td>4</td><td>Buscar &quot;8&quot;.</td></tr><tr><td>5</td><td>Buscar &quot;abc&quot;.</td></tr><tr><td>6</td><td>Borrar el texto.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el campo &quot;Buscar por ID del log&quot; pide los resultados mientras se escribe, con una pausa de 0,4 segundos. Paso 2: &quot;9 logs&quot;: del 128 al 121 y el 12. Paso 3: &quot;1 log&quot;: el 125. Paso 4: &quot;1 log&quot;: el 128. Paso 5: &quot;0 logs&quot; y &quot;No se encontraron logs.&quot;. Paso 6: &quot;9 logs&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2155 — Los filtros juntos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2155)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los filtros juntos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los filtros y la búsqueda se combinen, que un valor escrito a mano que no se puede validar no restrinja y que &quot;Limpiar filtros&quot; los borre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formulario y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-64 a CU-67; D-1196</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs 121 a 128.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por el tipo &quot;Alta&quot;, el módulo &quot;Ventas&quot;, la fecha 22/11/2026 y la usuaria Ana Ruiz, y buscar &quot;12&quot;.</td></tr><tr><td>2</td><td>Cambiar el módulo a &quot;Clientes&quot;.</td></tr><tr><td>3</td><td>Abrir la pantalla con la dirección escrita a mano: el tipo &quot;Consulta&quot;, el módulo &quot;Contabilidad&quot;, la fecha &quot;31/02/2026&quot; y el usuario &quot;abc&quot;.</td></tr><tr><td>4</td><td>Desde el paso 1, tocar &quot;Limpiar filtros&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;1 log&quot;: el 125. Paso 2: &quot;1 log&quot;: el 123. Paso 3: &quot;8 logs&quot;, sin error. Paso 4: &quot;8 logs&quot;; los filtros en &quot;Todos&quot; y la fecha y la búsqueda vacías.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2156 — Sin logs y el log que no existe

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2156)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin logs y el log que no existe</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el texto de la pantalla sin ningún log y el aviso de la ventana de un log que no existe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1197</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay ningún log. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la pantalla de logs.</td></tr><tr><td>2</td><td>Pedir la ventana del log 999 por su dirección.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;0 logs&quot; y &quot;Todavía no hay logs.&quot;. Paso 2: la ventana de aviso &quot;El log no existe.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2157 — Consultar el log de una modificación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2157)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Consultar el log de una modificación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de un log con dos instancias en los dos lados: los datos del log, una tabla por instancia, los nombres de los datos, sus valores y las filas resaltadas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-63; D-1198 a D-1201</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El log 128 (sección 4).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar &quot;Ver&quot; en el log 128.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La ventana &quot;Log 128&quot;, con: ID del log &quot;128&quot;, Fecha y hora &quot;23/11/2026 10:00:41&quot;, Tipo de operación &quot;Modificación&quot;, Operación &quot;Modificación de producto&quot;, Módulo &quot;Inventario&quot; y Usuario &quot;Gabriela Gómez&quot;. Dos tablas, &quot;Producto&quot; y &quot;Fraccionado&quot;, en ese orden, con las columnas Dato, Antes y Después y las filas de la sección 4, con sus nombres y valores. Resaltadas solo las filas que cambian: &quot;Precio de compra&quot; y &quot;Precio de venta&quot; en Producto, y &quot;Precio de venta&quot; en Fraccionado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2158 — Consultar el log de un alta, con listas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2158)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Consultar el log de un alta, con listas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de un alta: la instancia sin &quot;Antes&quot;, sin filas resaltadas; el dato protegido; las listas de objetos como tablas dentro de la celda; y el afectado, con la lista que cambió resaltada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-63; D-1198, D-1200, D-1201</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El log 125 (sección 4).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar &quot;Ver&quot; en el log 125.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La ventana &quot;Log 125&quot;, con dos tablas. &quot;Venta&quot;: cada fila con &quot;—&quot; en Antes y su valor en Después (&quot;Clave de cobro&quot;: &quot;(dato protegido)&quot;; &quot;Precio total&quot;: &quot;30.990,00&quot;), sin filas resaltadas; en &quot;Items&quot;, una tabla con una columna por dato y los tres items, en su orden. &quot;Producto 2&quot;: &quot;Cantidad en stock&quot; (&quot;40,00&quot; y &quot;22,00&quot;) y &quot;Lotes&quot; (dos lotes antes y uno después, cada lado con su tabla) resaltadas; &quot;Código del producto&quot; y &quot;Nombre&quot;, no.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2159 — Consultar logs sin instancias, de baja y de datos que no son campos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2159)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Consultar logs sin instancias, de baja y de datos que no son campos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de un log sin instancias, la de una instancia que está solo antes, y los nombres y valores de los datos que no son campos de un modelo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-63; D-1198 a D-1201</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs 124, 121 y 127 y, además, el log 129, de &quot;Rechazo de registro&quot;, con el registro solo en Antes (sección 4).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar &quot;Ver&quot; en el log 124.</td></tr><tr><td>2</td><td>Tocar &quot;Ver&quot; en el log 121 y en el 127.</td></tr><tr><td>3</td><td>Tocar &quot;Ver&quot; en el log 129.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los datos del log (&quot;Cierre de sesión&quot;, &quot;Martín Sosa&quot;), sin ninguna tabla. Paso 2: en el 121, la tabla &quot;Bloqueo&quot; con &quot;Dispositivo&quot;, &quot;Correo&quot;, &quot;Intentos&quot; (&quot;5&quot;) y &quot;Hasta&quot; (&quot;22/11/2026 15:48:29&quot;); en el 127, la tabla &quot;Sesión&quot; con &quot;Método&quot; y &quot;Dispositivo&quot;; Antes con &quot;—&quot; y sin filas resaltadas. Paso 3: la tabla &quot;Registro&quot; con sus valores en Antes (&quot;Contraseña&quot;: &quot;(dato protegido)&quot;; &quot;Fecha y hora de registro&quot;: &quot;21/11/2026 09:00:00&quot;) y &quot;—&quot; en Después, sin filas resaltadas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2160 — Los nombres de los datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2160)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los nombres de los datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los seis campos que se llaman distinto según el modelo se muestren siempre con el mismo nombre, y el nombre de un campo cualquiera.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1199</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El log 130 (sección 4), con los seis datos que se llaman distinto según el modelo y `umbral_minimo`.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar &quot;Ver&quot; en el log 130.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las filas &quot;Código del producto&quot;, &quot;Usuario&quot;, &quot;Nombre del usuario&quot;, &quot;Porcentaje de descuento&quot;, &quot;Ganancia (%)&quot;, &quot;Fecha y hora de registro&quot; y &quot;Umbral mínimo&quot;, en ese orden.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2161 — Los valores y las filas resaltadas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2161)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los valores y las filas resaltadas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la forma de cada clase de valor y las filas que se resaltan en cada clase de cambio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas y plantillas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1198, D-1200, D-1201</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El log 131 (sección 4), con una instancia &quot;usuario&quot; en los dos lados.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar &quot;Ver&quot; en el log 131.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las filas y los valores de la sección 4, en su orden. Resaltadas: &quot;Contraseña&quot;, &quot;Teléfono&quot;, &quot;Dirección&quot; y &quot;Roles&quot;. Sin resaltar: &quot;Correo electrónico&quot;, &quot;Estado&quot;, &quot;Dado de baja&quot;, &quot;Es expirable&quot;, &quot;Permisos&quot;, &quot;Ultima revision&quot; y &quot;Comentario&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2162 — Recorrido completo de CU-63 Consultar log de auditoría

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2162)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de CU-63 Consultar log de auditoría</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica CU-63 de principio a fin por la pantalla real: la gerente entra desde el menú, busca un log, lo consulta y cierra la ventana.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-63; RNF-01, RNF-03; D-1188 a D-1190, D-1195, D-1198, D-1202</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Hay una sesión de la gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez y los logs 121 a 128.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde el inicio del sistema, tocar &quot;Auditoría&quot; en el menú lateral.</td></tr><tr><td>2</td><td>Buscar &quot;128&quot;.</td></tr><tr><td>3</td><td>Tocar &quot;Ver&quot; en el log 128.</td></tr><tr><td>4</td><td>Tocar &quot;Cerrar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la pantalla de logs, con la pestaña &quot;Logs&quot; activa y &quot;8 logs&quot;. Paso 2: &quot;1 log&quot;: el 128. Paso 3: la ventana &quot;Log 128&quot;, con el tipo, la fecha y hora, el usuario y las tablas &quot;Producto&quot; y &quot;Fraccionado&quot; con Antes y Después. Paso 4: la ventana tiene el botón &quot;Cerrar&quot;, que la cierra en la página, sin pedir nada al servidor.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2163 — Un log vuelve de la base en el orden en que se guardó

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2163)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un log vuelve de la base en el orden en que se guardó</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las instancias de un log, sus datos y los datos de sus listas se lean de la base en el mismo orden en que se guardaron.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1198, D-1204</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El log 125 (sección 4), guardado con la venta antes que el producto 2; en la venta, sus datos en el orden de la sección 4 (`cod_venta` primero, `items` último); en cada item, `cod_producto` primero y `precio_total` último; en el producto 2, `cod_producto`, `nombre`, `cant_stock` y `lotes`, y en cada lote, `cant_unidades` y `fecha_expiracion`.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer el log 125 de la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La instancia posterior, con &quot;venta&quot; y &quot;producto 2&quot;, en ese orden; la anterior, con &quot;producto 2&quot;. Los datos de cada instancia, de cada item y de cada lote, en el orden en que se guardaron.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2246 — La ventana de un log de la fórmula

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2246)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana de un log de la fórmula</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana de un log de la modificación de la fórmula se abra, con la fórmula y el dato suelto de los productos recalculados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1282; D-1147, D-1198, D-1201; CU-63</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente. El log 129, &quot;Modificación de fórmula de cálculo&quot; (Modificación, Inventario), de la gerente, el 24/11/2026 a las 00:05, como lo guarda la modificación de la fórmula: antes {&quot;fórmula&quot;: {&quot;iva&quot;: 21, &quot;ganancia&quot;: 103}}; después {&quot;fórmula&quot;: {&quot;iva&quot;: 21, &quot;ganancia&quot;: 110}, &quot;productos recalculados&quot;: 1492}.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de la gerente, abrir la ventana del log 129.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La ventana se abre. El bloque &quot;Fórmula&quot;, con las filas &quot;IVA (%)&quot; (21 y 21) y &quot;Ganancia (%)&quot; (103 y 110, resaltada); y el bloque &quot;Datos de la operación&quot;, con la fila &quot;Productos recalculados&quot; (sin valor antes y 1492 después).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Las instancias de los logs de prueba

Los datos se guardan con su nombre interno y su valor sin formato. En cada fila: el dato guardado, lo que muestra la ventana (el nombre y los valores) y si la fila se resalta. Los logs 130 y 131 se arman para la prueba: cada uno junta en una instancia los datos que esa prueba necesita.

**Log 128 — Modificación de producto.** Instancia &quot;producto&quot;, antes y después:

| Dato guardado | Se muestra | Antes (guardado → se muestra) | Después (guardado → se muestra) | Fila |
|---|---|---|---|---|
| `cod_producto` | Código del producto | &quot;CLV001&quot; → CLV001 | &quot;CLV001&quot; → CLV001 | |
| `nombre` | Nombre | &quot;Caja de clavos 2 pulgadas&quot; | &quot;Caja de clavos 2 pulgadas&quot; | |
| `marca` | Marca | &quot;Bahco&quot; | &quot;Bahco&quot; | |
| `precio_compra` | Precio de compra | &quot;1000.00&quot; → 1.000,00 | &quot;1200.00&quot; → 1.200,00 | resaltada |
| `precio_venta` | Precio de venta | &quot;2240.00&quot; → 2.240,00 | &quot;2688.00&quot; → 2.688,00 | resaltada |
| `cant_stock` | Cantidad en stock | &quot;40.00&quot; → 40,00 | &quot;40.00&quot; → 40,00 | |
| `baja` | Dado de baja | false → No | false → No | |

Instancia &quot;fraccionado&quot;, antes y después: `cod_producto` (&quot;CLV001F&quot;) y `nombre` (&quot;Caja de clavos 2 pulgadas - a granel&quot;), sin cambios; `precio_venta`, &quot;22.40&quot; → 22,40 antes y &quot;26.88&quot; → 26,88 después, resaltada.

**Log 125 — Registro de venta.** Instancia &quot;venta&quot;, solo después:

| Dato guardado | Se muestra | Después (guardado → se muestra) |
|---|---|---|
| `cod_venta` | Código | &quot;VTA-00000045&quot; |
| `usuario` | Usuario | &quot;Ana Ruiz&quot; |
| `metodo_de_pago` | Método de pago | &quot;Efectivo&quot; |
| `estado` | Estado | &quot;Exitosa&quot; |
| `precio_total` | Precio total | &quot;30990.00&quot; → 30.990,00 |
| `clave_cobro` | Clave de cobro | &quot;(dato protegido)&quot; |
| `items` | Items | una lista de tres objetos → una tabla con las columnas Código del producto, Nombre del producto, Cantidad, Precio unitario, Porcentaje de descuento y Precio total, y las filas: TOR001, Tornillo 6 mm, 5,00, 150,00, 0, 750,00; LAT001, Latex interior 4 L, 15,00, 2.240,00, 30, 23.520,00; LAT001, Latex interior 4 L, 3,00, 2.240,00, 0, 6.720,00 |

En cada item se guardan `cod_producto`, `nombre_producto`, `cantidad` (&quot;5.00&quot;), `precio_unit` (&quot;150.00&quot;), `porcentaje_desc` (el número entero 0, o 30) y `precio_total` (&quot;750.00&quot;).

Instancia &quot;producto 2&quot;, antes y después:

| Dato guardado | Se muestra | Antes | Después | Fila |
|---|---|---|---|---|
| `cod_producto` | Código del producto | LAT001 | LAT001 | |
| `nombre` | Nombre | Latex interior 4 L | Latex interior 4 L | |
| `cant_stock` | Cantidad en stock | &quot;40.00&quot; → 40,00 | &quot;22.00&quot; → 22,00 | resaltada |
| `lotes` | Lotes | dos objetos con `cant_unidades` y `fecha_expiracion` → una tabla con las columnas Cantidad de unidades y Fecha de vencimiento: 15,00, 25/11/2026; 25,00, 15/01/2027 | un objeto → 22,00, 15/01/2027 | resaltada |

**Log 121 — Inicio de sesión bloqueado.** Instancia &quot;bloqueo&quot;, solo después: `dispositivo` (Dispositivo) &quot;192.168.100.20&quot;; `correo` (Correo) &quot;martin@gama.com&quot;; `intentos` (Intentos) el número entero 5 → 5; `hasta` (Hasta) &quot;2026-11-22T15:48:29-03:00&quot; → 22/11/2026 15:48:29.

**Log 127 — Inicio de sesión.** Instancia &quot;sesión&quot;, solo después: `método` (Método) &quot;Correo y contraseña&quot;; `dispositivo` (Dispositivo) &quot;192.168.100.20&quot;.

**Log 129 — Rechazo de registro**, de Gabriela Gómez, del 23/11/2026 a las 11:00:00. Instancia &quot;registro&quot;, solo antes: `nombre_registro` (Nombre) &quot;Pablo&quot;; `apellido_registro` (Apellido) &quot;Díaz&quot;; `correo_registro` (Correo electrónico) &quot;pablo@gama.com&quot;; `contrasena_registro` (Contraseña) &quot;(dato protegido)&quot;; `fecha_hora_registro` (Fecha y hora de registro) &quot;2026-11-21T09:00:00-03:00&quot; → 21/11/2026 09:00:00; `estado` (Estado) &quot;Pendiente&quot;.

**Log 130 — Modificación de producto**, de Gabriela Gómez, del 23/11/2026 a las 12:00:00, armado para la prueba de los nombres. Instancia &quot;producto&quot;, antes y después, con los mismos valores: `cod_producto` &quot;CLV001&quot;; `usuario` &quot;Gabriela Gómez&quot;; `nombre_usuario` &quot;Gabriela&quot;; `porcentaje_desc` 10; `ganancia` &quot;40.00&quot;; `fecha_hora_registro` &quot;2026-11-23T12:00:00-03:00&quot;; `umbral_minimo` &quot;5.00&quot;.

**Log 131 — Modificación de usuario**, de Gabriela Gómez, del 23/11/2026 a las 12:30:00, armado para la prueba de los valores y las filas resaltadas. Instancia &quot;usuario&quot;, antes y después:

| Dato guardado | Se muestra | Antes | Después | Fila |
|---|---|---|---|---|
| `correo_usuario` | Correo electrónico | &quot;lucia@gama.com&quot; | &quot;lucia@gama.com&quot; | |
| `password` | Contraseña | &quot;(dato protegido)&quot; | &quot;(dato cambiado)&quot; | resaltada |
| `telefono_usuario` | Teléfono | null → — | &quot;1145678901&quot; | resaltada |
| `direccion_usuario` | Dirección | &quot;Av. Mitre 1200&quot; | null → — | resaltada |
| `estado` | Estado | &quot;Activo&quot; | &quot;Activo&quot; | |
| `baja` | Dado de baja | false → No | false → No | |
| `es_expirable` | Es expirable | true → Sí | true → Sí | |
| `roles` | Roles | [&quot;Cajero&quot;, &quot;Repositor&quot;] → un rol por renglón | [&quot;Cajero&quot;] → Cajero | resaltada |
| `permisos` | Permisos | [] → — | [] → — | |
| `ultima_revision` | Ultima revision | &quot;2026-11-01&quot; → 01/11/2026 | &quot;2026-11-01&quot; → 01/11/2026 | |
| `comentario` | Comentario | &quot;2026-02-31&quot; → 2026-02-31 | &quot;2026-02-31&quot; → 2026-02-31 | |

(`es_expirable`, `permisos`, `ultima_revision` y `comentario` no son datos de un usuario: están para probar el verdadero, la lista vacía, la fecha sola y un texto con forma de fecha que no existe, que se muestra tal cual (respuesta 1027). `ultima_revision` no es un campo de ningún modelo: se muestra con el guion bajo como espacio y la primera letra en mayúscula.)

---

## 5. Elemento → casos

| Elemento | Casos |
|---|---|
| D-1188 | CP-2146, CP-2162 |
| D-1189 | CP-2147, CP-2162 |
| D-1190 | CP-2148, CP-2149, CP-2162 |
| D-1191 | CP-2150 |
| D-1192 | CP-2147, CP-2151 |
| D-1193 | CP-2152 |
| D-1194 | CP-2153 |
| D-1195 | CP-2154, CP-2162 |
| D-1196 | CP-2149, CP-2155 |
| D-1197 | CP-2151, CP-2154, CP-2156 |
| D-1198 | CP-2157, CP-2158, CP-2159, CP-2161, CP-2162, CP-2163 |
| D-1199 | CP-2157, CP-2159, CP-2160 |
| D-1200 | CP-2157, CP-2158, CP-2159, CP-2161 |
| D-1201 | CP-2157, CP-2158, CP-2159, CP-2161 |
| D-1202 | CP-2162 |
| D-1204 | CP-2163 |
| D-1282 | CP-2246, CP-2247 (`PRUEBAS_auditoria_reporte_pdf.md`) |
| CU-63 | CP-2146, CP-2148, CP-2157, CP-2158, CP-2159, CP-2162 |
| CU-64 | CP-2146, CP-2150, CP-2155 |
| CU-65 | CP-2146, CP-2152, CP-2155 |
| CU-66 | CP-2146, CP-2153, CP-2155 |
| CU-67 | CP-2146, CP-2154, CP-2155 |
