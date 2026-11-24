# Pruebas — Cómo se registran las operaciones

| | |
|---|---|
| **Módulo** | Auditoría (registro de las operaciones) |
| **Alcance de esta versión** | Paso 2a del plan del módulo (respuestas 896 a 904): el mecanismo que registra el log de cada operación (D-1136), qué guarda cada instancia (D-1137 a D-1139), un log por objeto (D-1140), las operaciones sin anuncio (D-1141), cómo se reparte el paso 2 (D-1142), el registro desde `ejecutar_operacion` (D-1144) y cómo se prueba (D-1143). RNF-01, RNF-03. |
| **Código de pruebas** | `apps/auditoria/tests/test_registro.py` |
| **Documentos relacionados** | [PRUEBAS_auditoria_modelos.md](PRUEBAS_auditoria_modelos.md) (el log y la lista de las operaciones, D-1129) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2049 y D-1136 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Registrar el log de una operación de un usuario y de una del sistema, con su tipo y su módulo tomados de la lista (D-1136); que una operación fuera de la lista se rechace (D-1136); cómo se arma la instancia de un objeto, con sus referencias por nombre, sus valores exactos y sus renglones (D-1137, D-1138); que los datos sensibles nunca se guarden (D-1139); y que, desde `ejecutar_operacion`, la operación y su log se guarden juntos, que si el log falla la operación se deshaga, y que un rechazo por datos inválidos no deje log (D-1144).
- **Cómo.** Pruebas sobre la base de prueba, con objetos de los módulos ya existentes (productos, usuarios), guardados directamente; el reloj, fijo (D-1143).
- **Datos.** La gerente Gabriela Gómez; la caja de tornillos TOR001 (Bahco, B640, Fijaciones, 6x40 mm).

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1136 | **Cómo se registra cada log** (RNF-01; respuesta del autor 896 c, 22/11/2026). Explícitamente, dentro de la misma transacción que la operación: una función de auditoría recibe el nombre de la operación, el usuario (o ninguno, si es del sistema) y las instancias anterior y posterior, y guarda el log con la fecha y hora del momento. El tipo y el módulo los toma de la lista de las operaciones (D-1129, sección 6 de [PRUEBAS_auditoria_modelos.md](PRUEBAS_auditoria_modelos.md)): una operación que no está en la lista no se puede registrar (error de programación, &quot;La operación … no está en la lista de auditoría.&quot;). Si el log no se puede guardar, la operación se deshace: quedan las dos o ninguna. No se usan los registros automáticos por tabla (de Django, de PostgreSQL o de librerías): dan varias entradas sueltas por operación, sin su nombre ni el usuario del sistema; ni el anuncio de las operaciones, que sale después y descarta los errores (respuesta 896). |
| D-1137 | **Qué guarda cada instancia** (RNF-01; respuestas del autor 897 y 904, 22/11/2026). Cada instancia es un JSON con el **objeto principal** de la operación (el producto, la venta, el usuario), con todos sus campos, y los **objetos afectados** por la operación, identificados y con solo los datos que la operación les cambió (por ejemplo, en una venta, el stock y el estado del stock de cada producto vendido, antes y después). Las referencias se guardan por su nombre (la categoría &quot;Fijaciones&quot;, el usuario &quot;Gabriela Gómez&quot;), no por su número; los valores, en su formato exacto (los importes &quot;9500.00&quot;, las fechas y horas en formato ISO, con su zona horaria); los archivos, por su ruta. La pantalla (paso 4) y el PDF (paso 5) les dan el formato al mostrarlos. Un alta no tiene instancia anterior; una baja lógica tiene las dos (la posterior, dada de baja); lo que se borra de verdad (los lotes vencidos), solo la anterior. La anulación de una venta cambia solo la venta: no tiene productos afectados (el stock no se devuelve; respuesta 904). Qué objetos afecta cada operación se detalla en su paso (2b a 2f). JSON y no texto (respuesta 904): se muestra campo por campo, no tiene el límite de 4000 caracteres del modelo relacional, la base lo entiende (`jsonb`) y guarda los valores sin formato. |
| D-1138 | **Los renglones** (respuesta del autor 898 a, 22/11/2026). Los renglones del objeto principal van dentro de él, con sus datos: los productos de la venta, del pedido o de la reserva; los productos del descuento por plazo; los permisos del rol. Del catálogo de un proveedor, solo las filas que cambiaron. |
| D-1139 | **Los datos que nunca se guardan** (respuesta del autor 899, 22/11/2026). La contraseña del usuario (`password`) y la del registro (`contrasena_registro`), el identificador de Google (`id_google_usuario`), las claves de cobro de Mercado Pago (`clave_cobro`) y los códigos de los enlaces de reserva y de respuesta (`codigo_enlace`). Si el dato tiene valor, la instancia guarda &quot;(dato protegido)&quot;; si está vacío, nada; y si cambió entre la instancia anterior y la posterior, la posterior guarda &quot;(dato cambiado)&quot;. |
| D-1140 | **Un log por objeto** (respuesta del autor 900 a, 22/11/2026). Cuando una tarea afecta varios objetos (los lotes que vencen, las reservas que se cancelan, los descuentos que empiezan o terminan), cada objeto tiene su log, porque cada uno cambia por separado. Una operación de un usuario sobre un objeto con renglones (un descuento por plazo con 30 productos) es un solo log, con los renglones (D-1138). |
| D-1141 | **Las operaciones sin anuncio** (respuesta del autor 901, 22/11/2026). Modificación de lotes, Vencimiento de orden de pago, Confirmación de correo, Vencimiento de registro y Reporte de auditoría generado llevan su log, pero no se les agrega un anuncio. (Por D-1152, respuestas 929 y 932, el vencimiento de las órdenes de pago ya no es un log.) |
| D-1142 | **Cómo se reparte el paso 2** (respuesta del autor 902, 22/11/2026). 2a, el mecanismo (este documento); 2b, inventario y descuentos; 2c, ventas y clientes; 2d, usuarios y roles (sin los inicios y cierres de sesión, del paso 3); 2e, proveedores y pedidos; 2f, informes y auditoría. Cada parte con su ciclo completo, y con la verificación del log de cada operación en las pruebas de su módulo. |
| D-1143 | **Cómo se prueba** (respuesta del autor 903, 22/11/2026). En 2a, pruebas del mecanismo con objetos de los módulos existentes; en cada parte siguiente, para cada operación, que quede su log con el tipo, el módulo, el usuario y las instancias, y que si el log falla la operación se deshaga. Las pruebas existentes de los módulos no cambian, salvo donde cuentan registros. |
| D-1144 | **El registro desde `ejecutar_operacion`** (cómo se aplica D-1136 a las operaciones que ya pasan por esa función: 42 llamadas, que hacen 47 de las 75 operaciones de la lista; las otras 28 se registran en sus pasos). La función ejecuta la operación y registra su log en una misma transacción; recibe, de cada vista, cómo obtener la instancia anterior (antes de la operación) y la posterior (después, a partir de su resultado). Si la operación se rechaza por datos inválidos, no hay log, y lo que la operación haya dejado guardado a propósito antes de rechazarse queda como estaba (por ejemplo, la orden de pago que vence porque el pago llegó fuera de plazo, y después se rechaza el pago; corrección al implementar, respuesta 909). Solo una falla, o la del log, deshace la operación: si el log falla, la operación se deshace y se anuncia como no realizada, como cualquier otra falla. Desde 2a, toda operación que pasa por `ejecutar_operacion` deja su log; las instancias se agregan módulo por módulo (2b a 2f): hasta entonces, el log de esas operaciones queda sin instancias. |

---

## 3. Casos de prueba

### 1. Registrar el log (D-1136)

#### CP-2049 — Registrar el log de una operación de un usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2049)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Registrar el log de una operación de un usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el log tome el tipo y el módulo de la lista, la fecha y hora del momento, el usuario y su nombre, y las instancias recibidas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función de auditoría y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1136, D-1129; RNF-01</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez. La operación &quot;Modificación de umbral mínimo&quot;, con la instancia anterior {&quot;producto&quot;: {&quot;cod_producto&quot;: &quot;TOR001&quot;, &quot;umbral_minimo&quot;: &quot;10&quot;}} y la posterior {&quot;producto&quot;: {&quot;cod_producto&quot;: &quot;TOR001&quot;, &quot;umbral_minimo&quot;: &quot;20&quot;}}.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar el log.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Queda un log: Modificación, Inventario, &quot;Modificación de umbral mínimo&quot;, el 22/11/2026 a las 10:00, de la gerente (&quot;Gabriela Gómez&quot;), con las dos instancias tal como se recibieron.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2050 — Registrar el log de una operación del sistema

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2050)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Registrar el log de una operación del sistema</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una operación sin usuario quede como del sistema.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función de auditoría y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1136, D-1130</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 22/11/2026 a las 00:05.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La operación &quot;Vencimiento de lotes&quot;, sin usuario, con la instancia anterior {&quot;producto&quot;: {&quot;cod_producto&quot;: &quot;TOR001&quot;}} y sin la posterior.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar el log.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Queda un log: Baja, Inventario, &quot;Vencimiento de lotes&quot;, el 22/11/2026 a las 00:05, sin usuario, con el nombre &quot;Sistema&quot;, la instancia anterior y sin la posterior.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2051 — Una operación fuera de la lista

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2051)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una operación fuera de la lista</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda registrar una operación que no está en la lista, ni un aviso que no es log.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función de auditoría), caja negra (partición de equivalencia)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1136, D-1129</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez. Las operaciones &quot;Consulta de producto&quot; y &quot;Correo no enviado&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar el log de cada una.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada una da el error &quot;La operación … no está en la lista de auditoría.&quot;, con su nombre; no queda ningún log.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. La instancia (D-1137 a D-1139)

#### CP-2052 — La instancia de un objeto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2052)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La instancia de un objeto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la instancia de un objeto tenga todos sus campos, las referencias por su nombre y los valores en su formato exacto (también las fechas y horas, en la hora local, y los archivos, por su ruta), y que se guarde y se lea igual.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función de auditoría y modelos de inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1137</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El empaquetado TOR001 &quot;Caja de tornillos 6x40&quot;: Bahco, B640, Fijaciones, 6x40 mm, por unidades, 100 por paquete, stock 40, precio de compra 1000,00, umbral mínimo 10, reposición 20, no fraccionable, no expirable. El empleado cajero1, con su último inicio de sesión el 22/11/2026 a las 09:30. El reporte RPA-00000001 de la gerente Gabriela Gómez, creado el 22/11/2026 a las 11:00, del 22/11/2026, con el archivo reportes/RPA-00000001.pdf (respuesta 911).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar la instancia del producto.</td></tr><tr><td>2</td><td>Registrar con ella el log de &quot;Alta de producto&quot; y leerlo de nuevo.</td></tr><tr><td>3</td><td>Armar la instancia del empleado y la del reporte, leídos de la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: tiene cada campo del producto: el código &quot;TOR001&quot;, el nombre, la marca &quot;Bahco&quot;, el modelo &quot;B640&quot;, la categoría &quot;Fijaciones&quot; y el tamaño &quot;6x40 mm&quot; (por su nombre), el stock &quot;40&quot;, el precio de compra &quot;1000.00&quot;, el umbral mínimo y la reposición, &quot;no fraccionable&quot; y &quot;no expirable&quot; como falso, y la baja como falsa. Paso 2: el log tiene esa instancia como posterior, sin la anterior, igual a la armada. Paso 3: el último inicio de sesión del empleado, &quot;2026-11-22T09:30:00-03:00&quot; (en la hora local); del reporte, el archivo &quot;reportes/RPA-00000001.pdf&quot;, el comienzo del período &quot;2026-11-22&quot;, la fecha y hora de creación &quot;2026-11-22T11:00:00-03:00&quot; y el usuario &quot;Gabriela Gómez&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2053 — Los datos que nunca se guardan

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2053)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los datos que nunca se guardan</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que ningún dato sensible (la contraseña y el identificador de Google del usuario, la contraseña del registro, la clave de cobro y los códigos de los enlaces) quede en el log: con valor, &quot;(dato protegido)&quot;; vacíos, nada; y cambiados, &quot;(dato cambiado)&quot; en la posterior.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (función de auditoría y modelo de usuarios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1139</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El empleado cajero1, con contraseña y sin cuenta de Google. Antes y después de vincularle la cuenta de Google &quot;1234567890&quot;. Además (respuesta 911; con las formas que guardan las operaciones, respuesta 1187, 24/11/2026), los logs de tres operaciones con los otros datos sensibles: &quot;Vencimiento de registro&quot;, del sistema, con el registro de Lucía Fernández y su contraseña cifrada, de &quot;Sin confirmar&quot; a &quot;Vencido&quot;; &quot;Registro de venta&quot;, de cajero1, con el producto TOR001 antes y la venta VTA-00000001 después, con su clave de cobro y sus items; y &quot;Respuesta de consulta&quot;, del sistema, con la respuesta de Distribuidora Pérez S.R.L. a CON-00000001 y su código de enlace, de &quot;Pendiente&quot; a &quot;Respondida&quot;, con sus productos.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar la instancia del empleado antes y después de vincularle la cuenta, y registrar con ellas el log de &quot;Vinculación con Google&quot;.</td></tr><tr><td>2</td><td>Registrar los logs de las tres operaciones.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En el log, la contraseña figura como &quot;(dato protegido)&quot; en las dos instancias; el identificador de Google, vacío en la anterior y &quot;(dato cambiado)&quot; en la posterior. Ni el código cifrado de la contraseña ni &quot;1234567890&quot; aparecen en el log. Paso 2: la contraseña del registro, &quot;(dato protegido)&quot; en las dos; la clave de cobro de la venta, &quot;(dato protegido)&quot;; el código del enlace de la respuesta, &quot;(dato protegido)&quot; en las dos; ninguno de esos valores aparece en el log; los demás datos (el estado del registro y de la respuesta, los items, los productos), tal cual.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. Desde ejecutar_operacion (D-1144)

#### CP-2054 — La operación y su log, juntos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2054)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La operación y su log, juntos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una operación ejecutada con `ejecutar_operacion` deje su log, con las instancias de antes y de después, y que se siga anunciando.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (anuncio de las operaciones, función de auditoría y modelos de inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1144, D-1136</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez y TOR001 (umbral mínimo 10).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar &quot;Modificación de umbral mínimo&quot; de TOR001 a 20, con la instancia del producto antes y después.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">TOR001 queda con umbral mínimo 20. Queda un log de &quot;Modificación de umbral mínimo&quot; de la gerente, con el umbral 10 en la anterior y 20 en la posterior. Se anunció la operación como realizada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2055 — Si el log falla, la operación se deshace

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2055)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si el log falla, la operación se deshace</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el log no se puede guardar, la operación no quede hecha y se anuncie como no realizada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (anuncio de las operaciones, función de auditoría y modelos de inventario), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1144, D-1136</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Guardar el log falla. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez y TOR001 (umbral mínimo 10).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar &quot;Modificación de umbral mínimo&quot; de TOR001 a 20.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La operación da error; TOR001 sigue con umbral mínimo 10; no hay ningún log; se anunció la operación como no realizada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2056 — Un rechazo por datos inválidos no deja log

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2056)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un rechazo por datos inválidos no deja log</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una operación rechazada por datos inválidos no deje log ni se anuncie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (anuncio de las operaciones, función de auditoría y modelos de inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1144</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez y TOR001 (umbral mínimo 10).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar &quot;Modificación de umbral mínimo&quot; de TOR001 a -5.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La operación se rechaza por el dato inválido; TOR001 sigue con umbral mínimo 10; no hay ningún log ni anuncio.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2057 — Un rechazo no deshace lo que la operación dejó guardado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2057)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un rechazo no deshace lo que la operación dejó guardado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si una operación guarda algo a propósito y después se rechaza, eso quede guardado, sin log ni anuncio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (anuncio de las operaciones, función de auditoría y modelos de inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1144</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez y TOR001 (umbral mínimo 10). Una operación de prueba que le guarda a TOR001 el umbral mínimo 15 y después se rechaza (como la orden de pago que vence porque el pago llegó fuera de plazo y después rechaza el pago, CP-752).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar la operación con `ejecutar_operacion`, como &quot;Modificación de umbral mínimo&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La operación se rechaza; TOR001 queda con umbral mínimo 15 (lo guardado no se deshace); no hay ningún log ni anuncio.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| RNF-01: toda operación queda registrada, con su tipo, su módulo y su usuario (D-1136) | CP-2049, CP-2050, CP-2051 |
| RNF-01, RNF-03: la instancia anterior y la posterior (D-1137, D-1138) | CP-2052 |
| Los datos sensibles no se guardan (D-1139) | CP-2053 |
| La operación y su log, juntos (D-1144) | CP-2054, CP-2055, CP-2056, CP-2057 |
| Un log por objeto, las operaciones sin anuncio (D-1140, D-1141) | En los pasos 2b a 2f |

---

## 5. Cambios a realizar en la documentación del TF

Anotados también en `Extras/Cambios_pendientes_documentacion3.md` (sección 1.13).

| Dónde | Cambio | Decisión |
|---|---|---|
| RNF-01, RNF-03 | Las instancias anterior y posterior guardan el objeto de la operación con todos sus campos y sus renglones, y los objetos que la operación afectó, con los datos que les cambió. Los datos sensibles (contraseñas, identificador de Google, claves de cobro, códigos de los enlaces) nunca se guardan. Si el log no se puede guardar, la operación no se realiza. | D-1136 a D-1139 |
