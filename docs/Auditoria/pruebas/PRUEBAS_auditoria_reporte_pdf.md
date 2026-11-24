# Pruebas — El contenido y el PDF del reporte de auditoría

| | |
|---|---|
| **Módulo** | Auditoría (el contenido y el PDF del reporte) |
| **Alcance de esta versión** | Paso 5 del plan del módulo (respuestas 1028 a 1035, sobre el modelo del autor `docs/Reporte_Auditoria_Modelo.pdf`): el encabezado y el pie (D-1205), el orden de los logs (D-1206), la tabla y los textos fijos (D-1207), el detalle debajo de cada log (D-1208), la identificación de cada instancia (D-1209), los datos protegidos (D-1210), la nota final (D-1211), el proveedor en los logs del catálogo (D-1212) y qué entra en este paso y cómo se prueba (D-1213). CU-60, RNF-01, RNF-02. |
| **Código de pruebas** | `apps/auditoria/tests/test_reporte_pdf.py`; `apps/proveedores/tests/test_auditoria.py` (CP-2115, CP-2117 y CP-2119, por D-1212) |
| **Documentos relacionados** | [PRUEBAS_auditoria_pantalla_logs.md](PRUEBAS_auditoria_pantalla_logs.md) (los nombres y los valores de los datos, D-1199 y D-1200), [PRUEBAS_auditoria_proveedores_pedidos.md](PRUEBAS_auditoria_proveedores_pedidos.md) (D-1168), `docs/Informes/pruebas/PRUEBAS_informes_pdf.md` (el PDF del informe de ventas, D-1081 a D-1089) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2164 y D-1205 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** El HTML del reporte de un período, a partir del cual se arma el PDF: el encabezado y el pie (D-1205), los logs del período en su orden (D-1206), la tabla y los textos fijos (D-1207), el detalle de cada log según dónde estén sus instancias (D-1208 a D-1210), la nota final (D-1211) y el PDF (D-1213); y que los logs del catálogo guarden su proveedor (D-1212).
- **Cómo.** Como el PDF del informe de ventas (D-1213): las funciones que arman el HTML y el PDF se llaman directamente; los logs se guardan en la base con su número, su fecha y hora y sus instancias. Las páginas del PDF se cuentan leyendo el archivo, sin librerías nuevas.
- **Datos** (los usan todos los casos, salvo que el caso diga otra cosa).
  - Usuarios: la gerente Gabriela Gómez (gerente@gama.com), que pide el reporte; los empleados Martín Sosa (martin@gama.com) y Ana Ruiz (ana@gama.com).
  - El período: del 16/11/2026 al 22/11/2026; el reporte, pedido el 23/11/2026 a las 09:10, con el código RPA-00000001.
  - Los logs de la sección 4: 121 a 129 dentro del período, y 120 (15/11/2026 23:59:59) y 130 (23/11/2026 00:00:00) fuera de él.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1205 | **El encabezado y el pie** (RNF-02; respuesta del autor 1028, 23/11/2026; como el informe de ventas, D-1081). En cada página, el encabezado del informe de ventas: el logo, &quot;GAMA FERRETERÍA&quot;, la misma línea de los datos del negocio (&quot;Dirección del local · CUIT 00-00000000-0 · Tel. (0000) 000-0000&quot;; los del modelo son solo ilustrativos), el título &quot;REPORTE DE AUDITORÍA&quot; y &quot;Período: 16/11/2026 al 22/11/2026&quot;. En el pie: &quot;Generado por GestionGama+ · Solicitud manual · 23/11/2026 09:10 · Usuario: Gabriela Gómez&quot; (todo reporte lo pide el gerente, CU-60) y &quot;Página 1 de 2&quot;. El código (RPA-00000001) no se muestra en la página: va en el título del PDF y en el nombre del archivo, como en el informe. |
| D-1206 | **El orden de los logs** (CU-60; respuesta del autor 1029, 23/11/2026). Por fecha y hora, del más antiguo al más reciente, y a la misma hora por el ID, como en el modelo: una auditoría se lee como una línea de tiempo. CU-60 dice, en el paso 6, que el sistema &quot;organiza los registros por tipo de operación&quot;: en `Cambios_pendientes`, la corrección. |
| D-1207 | **La tabla y los textos fijos** (CU-60; respuesta del autor 1030, 23/11/2026). El título &quot;Detalle de registros&quot; y &quot;Registros incluidos: todos los comprendidos entre el 16/11/2026 00:00:00 y el 22/11/2026 23:59:59.&quot;: los logs de esos días en hora de Argentina, incluidos los extremos. La tabla, con las columnas de la pantalla (D-1190): ID del log, Fecha, Hora (con los segundos), Tipo de operación, Operación, Módulo y Usuario (el nombre guardado en el log, o &quot;Sistema&quot;); los encabezados se repiten en cada página. Debajo de cada fila, su detalle (D-1208). Si el período no tiene logs (CU-60, secuencia alternativa del paso 5): en lugar de la tabla, &quot;Dentro de las fechas indicadas no ocurrieron interacciones en el sistema.&quot;. Al final, la nota de D-1211 y &quot;Fin del reporte: 31 registros.&quot; (&quot;1 registro.&quot;, &quot;0 registros.&quot;). |
| D-1208 | **El detalle debajo de cada log** (CU-60, RNF-01; respuestas del autor 1031 a, b y c1 y la del PDF de muestra, 23/11/2026). Según dónde esté cada instancia, no según el tipo de operación. **Sin instancias** (un cierre de sesión): &quot;Sin cambios de datos.&quot;. **Instancia en los dos lados** (una modificación, una baja lógica, un afectado): una línea con su nombre y su identificación (D-1209) y otra con solo los datos que cambiaron, como &quot;**Precio de compra:** 1.000,00 → 1.200,00&quot;, separados por &quot; · &quot;; si ningún dato cambió, solo la primera línea. **Instancia de un solo lado** (un alta, un inicio de sesión, un bloqueo, un registro rechazado): su identificación y todos sus datos, como &quot;**Dato:** valor&quot;. Las instancias, en el orden de la ventana del log (D-1198): primero las de Después y luego las que solo están en Antes; cada afectado, con su propio par de líneas (&quot;**Producto 2:** …&quot;). Los nombres y los valores, como en la pantalla (D-1199 y D-1200): sin el signo &quot;$&quot;. Las listas de objetos (los items, los lotes, las filas de un catálogo), como una tabla chica debajo de las líneas, con una columna por dato; si cambiaron, la de antes y la de después lado a lado, con &quot;→&quot; entre ellas. Las listas de valores sueltos (los roles, los permisos), en la misma línea, separados por comas (&quot;**Roles:** Cajero, Repositor → Cajero&quot;). Nada se recorta: se muestran todos los afectados y todas las filas. |
| D-1209 | **La identificación de cada instancia** (respuesta del autor 1034, 23/11/2026). Un cuadro fijo, del nombre de la instancia a los datos que la identifican: categoría, marca, modelo y tamaño, por su nombre; producto y fraccionado, por su código y su nombre (&quot;CLV001 – Caja de clavos 2 pulgadas&quot;); descuento y descuento por expiración, por su nombre; venta, reserva, consulta, pedido e informe, por su código; cliente, usuario y registro, por su nombre, apellido y correo (&quot;Lucía López (lucia@gama.com)&quot;); enlace, por su cliente y su descuento; rol, por su nombre; proveedor, por su nombre; respuesta, por su proveedor y su consulta; catálogo, por su proveedor (D-1212). Las partes van separadas por &quot; – &quot;, salvo las personas. Las instancias numeradas (&quot;producto 2&quot;, &quot;usuario 3&quot;) usan la fila de su nombre. Si a la instancia le falta un dato de su identificación, se omite. La fórmula, la sesión y el bloqueo no tienen identificación (hay uno solo por log): la primera línea es solo su nombre. Los datos de la identificación no se repiten en la segunda línea, salvo que en una instancia de los dos lados hayan cambiado: entonces la identificación muestra el valor nuevo y la segunda línea, el cambio (&quot;**Nombre:** Clavos 2&quot; → Caja de clavos 2 pulgadas&quot;), para que el reporte diga que se renombró (respuesta del autor 1038). |
| D-1210 | **Los datos protegidos** (respuesta del autor 1032, 23/11/2026; con D-1138). En una instancia de los dos lados, el cambio se muestra (&quot;**Contraseña:** (dato protegido) → (dato cambiado)&quot;): dice que la contraseña cambió. En una de un solo lado se omiten: &quot;(dato protegido)&quot; no informa nada. |
| D-1211 | **La nota final** (respuesta del autor sobre el PDF de muestra, 23/11/2026). &quot;Ordenado por fecha y hora, del más antiguo al más reciente. En cada registro se muestran los datos que cambiaron (antes → después); en las altas y en los datos registrados una sola vez, todos sus datos. Fin del reporte: 31 registros.&quot;. Sin logs, solo &quot;Fin del reporte: 0 registros.&quot;. |
| D-1212 | **El proveedor en los logs del catálogo** (respuesta del autor 1035, 23/11/2026; corrige D-1168). Los logs de &quot;Actualización de catálogo&quot; y &quot;Modificación manual de catálogo&quot; guardan, además de las filas que cambian y el archivo, el nombre del proveedor, en las dos instancias que haya: sin él, el log no dice de quién es el catálogo. Los logs ya guardados quedan como están. Se ajustan los casos de esos logs (CP-2115, CP-2117 y CP-2119), porque el funcionamiento correcto incluye el proveedor. |
| D-1213 | **Qué entra en este paso y cómo se prueba** (respuesta del autor 1033, 23/11/2026; como el paso 4 de informes, D-1089). En este paso: la función que arma el HTML del reporte a partir de los logs del período, la plantilla (la base fija del reporte) y el PDF con WeasyPrint. En el paso 6: pedirlo, asignarle el código, guardarlo con sus logs, enviarlo por correo y su propio log. Las pruebas, en `apps/auditoria/tests/test_reporte_pdf.py`, como `apps/informes/tests/test_pdf.py`: el contenido del HTML y las páginas del PDF. |

---

## 3. Casos de prueba

#### CP-2164 — El encabezado y el pie

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2164)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El encabezado y el pie</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el encabezado y el pie del reporte, y que el código vaya en el título del PDF y no en la página.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función del reporte y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-02; D-1205</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El período del 16/11/2026 al 22/11/2026, pedido por Gabriela Gómez el 23/11/2026 a las 09:10, con el código RPA-00000001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del reporte.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El logo; &quot;GAMA FERRETERÍA&quot;; &quot;Dirección del local · CUIT 00-00000000-0 · Tel. (0000) 000-0000&quot;; &quot;REPORTE DE AUDITORÍA&quot;; &quot;Período: 16/11/2026 al 22/11/2026&quot;; el pie &quot;Generado por GestionGama+ · Solicitud manual · 23/11/2026 09:10 · Usuario: Gabriela Gómez&quot; y el número de página &quot;Página X de Y&quot;. El título del documento empieza con &quot;RPA-00000001&quot;; en la página no aparece el código.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2165 — Los logs del período y su orden

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2165)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los logs del período y su orden</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el reporte tenga todos los logs del período, también los de sus extremos, y ninguno de afuera; su orden; las columnas y los textos fijos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función del reporte y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-60; D-1206, D-1207, D-1211</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs 120 a 130 (sección 4); además, el log 131, guardado después que el 121 pero con su misma fecha y hora (16/11/2026 00:00:00): una &quot;Carga de lotes&quot; del sistema.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del reporte del 16/11/2026 al 22/11/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Detalle de registros&quot; y &quot;Registros incluidos: todos los comprendidos entre el 16/11/2026 00:00:00 y el 22/11/2026 23:59:59.&quot;. Las columnas ID del log, Fecha, Hora, Tipo de operación, Operación, Módulo y Usuario. Los logs, en el orden 121, 131, 122, 123, 124, 125, 126, 127, 128 y 129; no están el 120 ni el 130. La fila del 121: 121, &quot;16/11/2026&quot;, &quot;00:00:00&quot;, &quot;Inicio de sesión&quot;, &quot;Inicio de sesión&quot;, &quot;Usuarios&quot;, &quot;Martín Sosa&quot;; la del 131 dice &quot;Sistema&quot;. Al final, la nota de D-1211 con &quot;Fin del reporte: 10 registros.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2166 — Un período sin logs

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2166)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un período sin logs</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el reporte de un período sin logs y el de uno con un solo log.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función del reporte y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-60 (secuencia alternativa del paso 5); D-1207, D-1211</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs de la sección 4.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del reporte del 01/11/2026 al 10/11/2026.</td></tr><tr><td>2</td><td>Armar el HTML del reporte del 15/11/2026 al 15/11/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Período: 01/11/2026 al 10/11/2026&quot;; &quot;Dentro de las fechas indicadas no ocurrieron interacciones en el sistema.&quot; y &quot;Fin del reporte: 0 registros.&quot;, sin la tabla ni la primera parte de la nota. Paso 2: la tabla con el log 120 y &quot;Fin del reporte: 1 registro.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2167 — Un log sin instancias

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2167)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un log sin instancias</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el detalle de un log que no guarda instancias.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función del reporte y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1208</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El log 126, un cierre de sesión de Martín Sosa.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del reporte.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Debajo de la fila del 126: &quot;Sin cambios de datos.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2168 — Una modificación: solo lo que cambió

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2168)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una modificación: solo lo que cambió</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, de una instancia en los dos lados, el detalle muestre su identificación y solo los datos que cambiaron, que cada instancia tenga su propio par de líneas, y que si cambió la identificación se muestre con el valor nuevo y también como cambio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función del reporte y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-60; D-1208, D-1209</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El log 124, la modificación de CLV001 y su fraccionado, y el log 133, que renombra CLV002 (sección 4).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del reporte.</td></tr><tr><td>2</td><td>Guardar el log 133 y armarlo de nuevo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Debajo de la fila del 124, en este orden: &quot;Producto: CLV001 – Caja de clavos 2 pulgadas&quot;; &quot;Precio de compra: 1.000,00 → 1.200,00 · Precio de venta: 2.240,00 → 2.688,00&quot;; &quot;Fraccionado: CLV001F – Caja de clavos 2 pulgadas - a granel&quot;; &quot;Precio de venta: 22,40 → 26,88&quot;. No aparecen la marca, la cantidad en stock ni &quot;Dado de baja&quot;, que no cambiaron, ni el signo &quot;$&quot;. Paso 2: debajo del 133, &quot;Producto: CLV002 – Caja de clavos 2 pulgadas&quot; y &quot;Nombre: Clavos 2&quot; → Caja de clavos 2 pulgadas&quot; (respuesta 1040).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2169 — Un alta: todos sus datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2169)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un alta: todos sus datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, de una instancia solo en Después, el detalle muestre su identificación y todos sus datos, sin los protegidos, con sus listas como una tabla; y el afectado de esa alta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función del reporte y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-60; D-1208, D-1209, D-1210</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El log 123, el registro de la venta VTA-00000045 (sección 4).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del reporte.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Venta: VTA-00000045&quot; y debajo &quot;Cliente: — · Usuario: Ana Ruiz · Subtotal: 40.990,00 · Descuento total: 10.080,00 · Precio total: 30.990,00 · Método de pago: Efectivo · Estado: Exitosa&quot;, sin &quot;Clave de cobro&quot; ni &quot;Código&quot;. &quot;Items&quot;, con la tabla de columnas Código del producto, Nombre del producto, Cantidad, Precio unitario, Porcentaje de descuento y Precio total, y sus tres filas en su orden. Después, &quot;Producto 2: LAT001 – Latex interior 4 L&quot; y &quot;Cantidad en stock: 40,00 → 22,00&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2170 — Una instancia solo en Antes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2170)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una instancia solo en Antes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, de una instancia solo en Antes, el detalle muestre su identificación y todos sus datos, sin los protegidos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función del reporte y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1208, D-1209, D-1210</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El log 128, el rechazo del registro de Pablo Díaz (sección 4).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del reporte.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Registro: Pablo Díaz (pablo@gama.com)&quot; y debajo &quot;DNI: 40111222 · Teléfono: 3875000000 · Dirección: Belgrano 350, Salta · Fecha y hora de registro: 18/11/2026 19:40:00 · Estado: Pendiente&quot;, sin la contraseña.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2171 — Las listas y los datos protegidos que cambian

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2171)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las listas y los datos protegidos que cambian</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica, en instancias de los dos lados, una lista de objetos que cambió (las dos tablas), una lista de valores sueltos (en la línea) y un dato protegido que cambió.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función del reporte y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1208, D-1210</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El log 123 (los lotes de LAT001) y el 127, la modificación de Lucía López (sección 4).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del reporte.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En el 123, &quot;Lotes&quot;: la tabla de antes (Cantidad de unidades, Fecha de vencimiento: 15,00, 25/11/2026; 25,00, 15/01/2027), &quot;→&quot; y la de después (22,00, 15/01/2027). En el 127: &quot;Usuario: Lucía López (lucia@gama.com)&quot; y &quot;Teléfono: 3874000000 → 3874111111 · Contraseña: (dato protegido) → (dato cambiado) · Roles: Cajero, Repositor → Cajero&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2172 — Las instancias sin identificación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2172)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las instancias sin identificación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el detalle de la sesión, el bloqueo y la fórmula, que no tienen identificación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función del reporte y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1208, D-1209, D-1282</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs 121, 125 y 129 (sección 4) y, además, el log 132, de &quot;Modificación de fórmula de cálculo&quot;, de Gabriela Gómez, del 20/11/2026 a las 10:00:00, con la fórmula de IVA 21 y ganancia 40 antes, y ganancia 45 después, y 1492 productos recalculados después, como lo guarda la modificación de la fórmula (respuesta 1190, 24/11/2026).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del reporte.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">121: &quot;Sesión&quot; y &quot;Método: Correo y contraseña · Dispositivo: 192.168.100.20&quot;. 125: &quot;Sesión&quot; y &quot;Usuario: Ana Ruiz · Última actividad: 16/11/2026 11:05:44 · Vencimiento: 16/11/2026 13:05:44&quot;. 129: &quot;Bloqueo&quot; y &quot;Dispositivo: 192.168.100.31 · Correo: martin@gama.com · Intentos: 5 · Hasta: 23/11/2026 00:00:19&quot;. 132: &quot;Fórmula&quot; y &quot;Ganancia (%): 40 → 45&quot;; y &quot;Datos de la operación&quot; y &quot;Productos recalculados: 1492&quot; (D-1282).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2173 — La identificación de cada instancia

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2173)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La identificación de cada instancia</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la identificación de las instancias del cuadro que no aparecen en los otros casos, la de una numerada y las de instancias a las que les falta un dato o lo tienen vacío; y una lista vacía en la línea.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función del reporte y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1209</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente. No hay otros logs.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs 140 a 153 de la sección 4, del 18/11/2026, cada uno con sus instancias solo en Después.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del reporte.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las primeras líneas de las instancias, en este orden: &quot;Marca: Bahco&quot;, &quot;Categoría: Plomería&quot;, &quot;Descuento: Liquidación de invierno&quot;, &quot;Descuento por expiración 2: Leche de vencimiento cercano&quot;, &quot;Reserva: RVA-00000012&quot;, &quot;Enlace: Jorge Paz – Liquidación de invierno&quot;, &quot;Cliente: Jorge Paz (jorge@correo.com)&quot;, &quot;Rol: Cajero&quot;, &quot;Usuario 3: Martín Sosa (martin@gama.com)&quot;, &quot;Proveedor: Distribuidora Pérez&quot;, &quot;Consulta: CON-00000003&quot;, &quot;Respuesta: Distribuidora Pérez – CON-00000003&quot;, &quot;Pedido: PED-00000007&quot;, &quot;Informe: INF-00000004&quot;, &quot;Catálogo: Distribuidora Pérez&quot;, &quot;Modelo&quot; (sin nombre: le falta), &quot;Cliente: Ana Gil&quot; (sin correo: vacío) y &quot;Enlace: Jorge Paz&quot; (sin descuento: vacío). Debajo del rol del 146, &quot;Permisos: —&quot; (respuesta 1040).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2174 — Nada se recorta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2174)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Nada se recorta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un log con muchos afectados y una lista larga los muestre todos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función del reporte y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1208</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay otros logs.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El log 160, de &quot;Llegada de pedido&quot;, del sistema, del 19/11/2026 a las 10:00:00: el pedido PED-00000008 con una lista de 12 productos, y 12 productos afectados (&quot;producto&quot; a &quot;producto 12&quot;, de TOR001 a TOR012), cada uno con su stock antes y después.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el HTML del reporte.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los 12 productos afectados, de &quot;Producto: TOR001 – …&quot; a &quot;Producto 12: TOR012 – …&quot;, cada uno con su &quot;Cantidad en stock&quot;; la tabla de los productos del pedido, con sus 12 filas. No aparece &quot;más&quot; ni ningún resumen.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2175 — El PDF

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2175)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El PDF</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el reporte se arme como PDF, con una página o con varias según la cantidad de logs.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función del reporte, plantilla y WeasyPrint), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-02; D-1213</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los logs de la sección 4; después, 80 logs más de &quot;Inicio de sesión&quot; de Martín Sosa, uno por hora desde el 17/11/2026 a las 00:00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el PDF del reporte del período.</td></tr><tr><td>2</td><td>Agregar los 80 logs y armarlo de nuevo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: un PDF (empieza con &quot;%PDF&quot;) de una página. Paso 2: un PDF de más de una página.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2247 — Un log de la fórmula en el reporte

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2247)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un log de la fórmula en el reporte</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el detalle de un log de la modificación de la fórmula se arme en el reporte, con lo que cambió de la fórmula y el dato suelto de los productos recalculados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (armado del reporte), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1282 (`PRUEBAS_auditoria_pantalla_logs.md`); D-1147, D-1206, D-1208</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente. Un log de &quot;Modificación de fórmula de cálculo&quot; (Modificación, Inventario), de la gerente, del 20/11/2026 a las 18:00, como lo guarda la modificación de la fórmula: antes {&quot;fórmula&quot;: {&quot;iva&quot;: 21, &quot;ganancia&quot;: 103}}; después {&quot;fórmula&quot;: {&quot;iva&quot;: 21, &quot;ganancia&quot;: 110}, &quot;productos recalculados&quot;: 1492}.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el reporte del 20/11/2026 con ese log.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El reporte se arma. Del log: el bloque &quot;Fórmula&quot;, solo con lo que cambió (&quot;Ganancia (%): 103 → 110&quot;, sin el IVA, que no cambió); y el bloque &quot;Datos de la operación&quot;, con &quot;Productos recalculados: 1492&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

Los casos de los logs del catálogo, CP-2115, CP-2117 y CP-2119, se ajustan en [PRUEBAS_auditoria_proveedores_pedidos.md](PRUEBAS_auditoria_proveedores_pedidos.md) (D-1212).

---

## 4. Los logs de prueba

Los datos se guardan con su nombre interno y su valor sin formato, como los guarda el sistema (D-1137, D-1138, D-1204). Todos, en hora de Argentina.

| ID | Fecha y hora | Operación | Usuario | Instancias |
|---|---|---|---|---|
| 120 | 15/11/2026 23:59:59 | Inicio de sesión | Ana Ruiz | Después: &quot;sesión&quot;, método &quot;Correo y contraseña&quot;, dispositivo &quot;192.168.100.25&quot; |
| 121 | 16/11/2026 00:00:00 | Inicio de sesión | Martín Sosa | Después: &quot;sesión&quot;, método &quot;Correo y contraseña&quot;, dispositivo &quot;192.168.100.20&quot; |
| 122 | 16/11/2026 08:15:40 | Alta de producto | Gabriela Gómez | Después: &quot;producto&quot; PLO042, Llave esférica 3/4 pulgada, marca FV, categoría Plomería, precio de compra &quot;12500.00&quot;, precio de venta &quot;18500.00&quot;, cantidad en stock &quot;0.00&quot;, no dado de baja |
| 123 | 16/11/2026 09:47:55 | Registro de venta | Ana Ruiz | Después: &quot;venta&quot; VTA-00000045 (cliente vacío, usuario Ana Ruiz, subtotal &quot;40990.00&quot;, descuento total &quot;10080.00&quot;, precio total &quot;30990.00&quot;, método de pago Efectivo, estado Exitosa, clave de cobro &quot;(dato protegido)&quot; e items: TOR001, Tornillo 6 mm, &quot;5.00&quot;, &quot;150.00&quot;, 0, &quot;750.00&quot;; LAT001, Latex interior 4 L, &quot;15.00&quot;, &quot;2240.00&quot;, 30, &quot;23520.00&quot;; LAT001, Latex interior 4 L, &quot;3.00&quot;, &quot;2240.00&quot;, 0, &quot;6720.00&quot;). Antes y después: &quot;producto 2&quot; LAT001, Latex interior 4 L, cantidad en stock &quot;40.00&quot; → &quot;22.00&quot;, lotes [&quot;15.00&quot; 2026-11-25, &quot;25.00&quot; 2027-01-15] → [&quot;22.00&quot; 2027-01-15] |
| 124 | 16/11/2026 11:20:18 | Modificación de producto | Gabriela Gómez | Antes y después: &quot;producto&quot; CLV001, Caja de clavos 2 pulgadas, marca Bahco, precio de compra &quot;1000.00&quot; → &quot;1200.00&quot;, precio de venta &quot;2240.00&quot; → &quot;2688.00&quot;, cantidad en stock &quot;40.00&quot;, no dado de baja; &quot;fraccionado&quot; CLV001F, Caja de clavos 2 pulgadas - a granel, precio de venta &quot;22.40&quot; → &quot;26.88&quot; |
| 125 | 16/11/2026 13:05:44 | Sesión vencida | Sistema | Después: &quot;sesión&quot;, usuario Ana Ruiz, última actividad &quot;2026-11-16T11:05:44-03:00&quot;, vencimiento &quot;2026-11-16T13:05:44-03:00&quot; |
| 126 | 17/11/2026 13:02:11 | Cierre de sesión | Martín Sosa | Ninguna |
| 127 | 18/11/2026 08:30:21 | Modificación de usuario | Gabriela Gómez | Antes y después: &quot;usuario&quot; Lucía López, lucia@gama.com, teléfono &quot;3874000000&quot; → &quot;3874111111&quot;, contraseña &quot;(dato protegido)&quot; → &quot;(dato cambiado)&quot;, estado Activo, no dada de baja, roles [Cajero, Repositor] → [Cajero] |
| 128 | 19/11/2026 10:05:48 | Rechazo de registro | Gabriela Gómez | Antes: &quot;registro&quot; Pablo Díaz, DNI 40111222, pablo@gama.com, teléfono 3875000000, dirección Belgrano 350, Salta, contraseña &quot;(dato protegido)&quot;, fecha y hora de registro &quot;2026-11-18T19:40:00-03:00&quot;, estado Pendiente |
| 129 | 22/11/2026 23:59:59 | Inicio de sesión bloqueado | Sistema | Después: &quot;bloqueo&quot;, dispositivo &quot;192.168.100.31&quot;, correo martin@gama.com, intentos 5, hasta &quot;2026-11-23T00:00:19-03:00&quot; |
| 130 | 23/11/2026 00:00:00 | Cierre de sesión | Ana Ruiz | Ninguna |

**Los logs de CP-2173** (del 18/11/2026, de las 10:00:00 en adelante, uno por minuto; cada uno con su instancia solo en Después):

| ID | Operación | Instancia y sus datos |
|---|---|---|
| 140 | Alta de marca | &quot;marca&quot;: nombre Bahco, no dada de baja |
| 141 | Alta de categoría | &quot;categoría&quot;: nombre Plomería, padre vacío, no dada de baja |
| 142 | Alta de descuento por plazo | &quot;descuento&quot;: nombre Liquidación de invierno, porcentaje 15 |
| 143 | Alta de descuento por expiración | &quot;descuento por expiración 2&quot;: nombre Leche de vencimiento cercano, porcentaje 30 |
| 144 | Nueva reserva | &quot;reserva&quot;: código RVA-00000012, cliente Jorge Paz; &quot;enlace&quot;: cliente Jorge Paz, descuento Liquidación de invierno, código &quot;(dato protegido)&quot; |
| 145 | Alta de cliente | &quot;cliente&quot;: nombre Jorge, apellido Paz, DNI 30111222, jorge@correo.com |
| 146 | Baja de rol | &quot;rol&quot;: nombre Cajero, permisos [] (vacío); &quot;usuario 3&quot;: Martín Sosa, martin@gama.com |
| 147 | Alta de proveedor | &quot;proveedor&quot;: nombre Distribuidora Pérez, correo ventas@perez.com |
| 148 | Respuesta de consulta | &quot;consulta&quot;: código CON-00000003, estado Respondida; &quot;respuesta&quot;: proveedor Distribuidora Pérez, consulta CON-00000003, estado Respondida |
| 149 | Pedido de mercancía | &quot;pedido&quot;: código PED-00000007, proveedor Distribuidora Pérez |
| 150 | Informe de ventas generado | &quot;informe&quot;: código INF-00000004, período &quot;2026-05-01&quot; a &quot;2026-10-31&quot; |
| 151 | Actualización de catálogo | &quot;catálogo&quot;: proveedor Distribuidora Pérez, filas [LT-01/b, CLV001, Caja de clavos 2 pulgadas, &quot;990.00&quot;]; y &quot;modelo&quot;: baja No (sin nombre) |
| 152 | Alta de cliente | &quot;cliente&quot;: nombre Ana, apellido Gil, correo vacío (null) |
| 153 | Nueva reserva | &quot;enlace&quot;: cliente Jorge Paz, descuento vacío (null) |

(El 151 junta el catálogo con un &quot;modelo&quot; al que le falta el nombre, para probar que un dato faltante de la identificación se omite: ninguna operación guarda un modelo sin nombre. El 152 y el 153 prueban lo mismo con un dato guardado vacío, que es como el sistema guarda un dato que no tiene.)

**El log de CP-2168, paso 2:** 133, &quot;Modificación de producto&quot;, de Gabriela Gómez, del 20/11/2026 a las 11:00:00. Antes y después: &quot;producto&quot; CLV002, nombre &quot;Clavos 2&quot;&quot; → &quot;Caja de clavos 2 pulgadas&quot;.

---

## 5. Elemento → casos

| Elemento | Casos |
|---|---|
| D-1205 | CP-2164 |
| D-1206 | CP-2165 |
| D-1207 | CP-2165, CP-2166 |
| D-1208 | CP-2167, CP-2168, CP-2169, CP-2170, CP-2171, CP-2172, CP-2174 |
| D-1209 | CP-2168, CP-2169, CP-2170, CP-2172, CP-2173 |
| D-1210 | CP-2169, CP-2170, CP-2171 |
| D-1211 | CP-2165, CP-2166 |
| D-1212 | CP-2115, CP-2117, CP-2119, CP-2173 |
| D-1213 | CP-2175 |
| D-1282 (`PRUEBAS_auditoria_pantalla_logs.md`) | CP-2247 |
| CU-60 | CP-2165, CP-2166, CP-2168, CP-2169 |
| RNF-02 | CP-2164, CP-2175 |
