# Pruebas — Los logs de proveedores y de pedidos

| | |
|---|---|
| **Módulo** | Auditoría (los logs de proveedores y de pedidos) |
| **Alcance de esta versión** | Paso 2e del plan del módulo (respuestas 968 a 977): qué guarda cada operación de proveedores y de pedidos (D-1167), el catálogo que se carga con el proveedor (D-1168), la aplicación del precio de compra (D-1169), el cierre de una consulta (D-1170), las fallas de las operaciones sin usuario (D-1171), los pedidos y su correo (D-1172), la llegada de un pedido (D-1173), el anuncio de las fallas de las operaciones automáticas (D-1174), cómo se prueba (D-1175) y el cierre que falla (D-1176). RNF-01, RNF-03. |
| **Código de pruebas** | `apps/proveedores/tests/test_auditoria.py` y `apps/pedidos/tests/test_auditoria.py` |
| **Documentos relacionados** | [PRUEBAS_auditoria_registro.md](PRUEBAS_auditoria_registro.md) (el mecanismo, D-1136 a D-1144), [PRUEBAS_auditoria_inventario_descuentos.md](PRUEBAS_auditoria_inventario_descuentos.md), [PRUEBAS_auditoria_ventas_clientes.md](PRUEBAS_auditoria_ventas_clientes.md) y [PRUEBAS_auditoria_usuarios_roles.md](PRUEBAS_auditoria_usuarios_roles.md) (D-1145 a D-1166), [PRUEBAS_auditoria_modelos.md](PRUEBAS_auditoria_modelos.md) (la lista de las operaciones) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2115 y D-1167 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Cada operación de proveedores y de pedidos deja su log con el tipo, la operación, el módulo, el usuario y las instancias de la sección 5 (D-1167), por su pantalla, por el enlace del proveedor, por el correo o por su tarea; el catálogo que se carga con el proveedor deja su propio log (D-1168); el cierre automático de una consulta deja el suyo (D-1170); si el log falla, la operación no se realiza, con el aviso que corresponde (D-1171, D-1172); y las operaciones automáticas que fallan lo anuncian (D-1174).
- **Cómo.** Como en los pasos 2b a 2d (D-1175): las pantallas con el cliente de pruebas de Django, las tareas llamándolas, el reloj fijo, el correo de prueba de Django y las fallas del log simuladas.
- **Datos.** La gerente Gabriela Gómez; los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;; los productos TOR001 &quot;Caja de tornillos 6x40&quot;, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;, con su fraccionado CLV001F.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1167 | **Qué guarda cada operación de proveedores y de pedidos** (RNF-01; respuesta del autor 968, 22/11/2026; con D-1137 y D-1138). La tabla de la sección 5. Los nombres de las partes de cada instancia: &quot;proveedor&quot;, &quot;catálogo&quot; (con sus filas como renglones: solo las que cambian, y el nombre del archivo en la posterior), &quot;producto&quot; y &quot;fraccionado&quot;, &quot;consulta&quot; (con los proveedores consultados y los productos con su cantidad como renglones), &quot;respuesta&quot; (con cada producto: disponible o no, y su precio), &quot;pedido&quot; (con sus productos como renglones) y los productos de una llegada como afectados (&quot;producto&quot;, &quot;producto 2&quot;…). Los códigos de los enlaces de las respuestas, protegidos (D-1139). |
| D-1168 | **El catálogo que se carga con el proveedor** (respuesta del autor 969 a, 22/11/2026). El alta o la modificación de un proveedor que trae un catálogo deja dos logs, en la misma transacción: el del proveedor y el de &quot;Actualización de catálogo&quot;, como el catálogo que llega por correo (del sistema). Si el catálogo no trae cambios, no hay log de catálogo. Corregido en el paso 5 (D-1212, respuesta 1035): los logs del catálogo guardan también el nombre del proveedor, en las dos instancias que haya. |
| D-1169 | **La aplicación del precio de compra** (respuesta del autor 970, 22/11/2026). Guarda el producto (precio de compra y de venta, y el nombre si cambia) y, si es fraccionable, su fraccionado como afectado, como la modificación de un producto (D-1145). |
| D-1170 | **El cierre de una consulta** (respuesta del autor 971 a, 22/11/2026). El sistema cierra toda consulta, manual o automática, cuando responde el último proveedor o cuando pasan las 48 horas: queda &quot;Respondida&quot; si hay ofertas o &quot;Finalizada&quot; si no hay ninguna. Cada cierre deja un log de &quot;Cierre de consulta&quot; (Modificación, Proveedores, del sistema), una operación nueva de la lista, que pasa a 72. &quot;Consulta finalizada&quot; queda solo para la que finaliza el usuario, desde &quot;Respondida&quot;. Se corrige la lista de la sección 6 de [PRUEBAS_auditoria_modelos.md](PRUEBAS_auditoria_modelos.md). |
| D-1171 | **Si falla el log de una operación sin usuario** (respuestas del autor 972 y 973, 22/11/2026). La reposición automática corre aparte, después de guardarse la operación que bajó el stock: si su log falla, la consulta no se registra, la operación que la disparó queda hecha y la falla queda en el registro del servidor. La respuesta del proveedor desde el enlace no se guarda, y la página muestra &quot;No se pudo registrar la respuesta. Intentá nuevamente.&quot;. El catálogo que llega por correo no se carga, y se le avisa al gerente como en cualquier falla inesperada. |
| D-1172 | **Los pedidos y su correo** (respuesta del autor 974, 22/11/2026). El log del pedido se registra antes de mandar el correo al proveedor, en la misma transacción: si falla el log, no se manda el correo ni queda el pedido, y se muestra el mensaje de siempre de la falla del correo. |
| D-1173 | **La llegada de un pedido** (respuesta del autor 975, 22/11/2026). Los productos del pedido figuran como afectados, con su stock y su estado del stock. Los lotes se cargan después, con su propia operación (&quot;Carga de lotes&quot;, D-1149). |
| D-1174 | **El anuncio de las fallas de las operaciones automáticas** (respuesta del autor 977, 22/11/2026). Las operaciones del sistema que fallan, además de quedar en el registro del servidor, envían el anuncio de operación fallida, como ya lo hace el vencimiento de los lotes: la cancelación automática de una reserva, el inicio o el fin de un descuento por expiración, el vencimiento de un registro, la reposición automática y el catálogo que llega por correo. El anuncio le llegará a alguien cuando esté el módulo de notificaciones. |
| D-1175 | **Cómo se prueba** (respuesta del autor 976, 22/11/2026). Como en los pasos 2b a 2d: `apps/proveedores/tests/test_auditoria.py` y `apps/pedidos/tests/test_auditoria.py`; cada operación por su pantalla, su enlace, su correo o su tarea, verificando su log. Las instancias las arman `apps/proveedores/auditoria.py` y `apps/pedidos/auditoria.py`. Las pruebas del anuncio de las fallas de los módulos anteriores, en el archivo de cada uno. |
| D-1176 | **Si falla el cierre de una consulta** (respuesta del autor 980, 22/11/2026; con D-1170 y D-1174). El cierre corre después de guardar la respuesta del último proveedor, aparte: si falla (por ejemplo, su log), la consulta queda pendiente (la cierra la revisión de cada hora cuando pase el plazo), la falla queda en el registro del servidor y se anuncia &quot;Cierre de consulta&quot; como fallido; la respuesta del proveedor ya quedó registrada y su página no muestra un error. |

---

## 3. Casos de prueba

### 1. Los proveedores y su catálogo (D-1167 a D-1169, D-1171)

#### CP-2115 — El alta de un proveedor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2115)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta de un proveedor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del alta de un proveedor sin catálogo y el de uno con catálogo, que deja además el log del catálogo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1167, D-1168</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El proveedor &quot;López Herramientas&quot; (contacto@lopez.com), sin catálogo. El proveedor &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar), con un catálogo de dos filas: LT-01/b &quot;Caja de tornillos 6x40&quot; a 950,00 y MR-22 &quot;Martillo carpintero&quot; a 4200,00, que se vinculan por su nombre a TOR001 y a MAR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta a López Herramientas y confirmar.</td></tr><tr><td>2</td><td>Dar de alta a Distribuidora Pérez con su catálogo y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: un log de &quot;Alta de proveedor&quot;: Alta, Proveedores, de la gerente, sin instancia anterior; en la posterior, el proveedor con su nombre y su correo, sin baja. No hay log de catálogo. Paso 2: el log de &quot;Alta de proveedor&quot; de Distribuidora Pérez y uno de &quot;Actualización de catálogo&quot;: Modificación, Proveedores, de la gerente, sin instancia anterior (no había filas) y, en la posterior, el proveedor Distribuidora Pérez, las dos filas nuevas y el nombre del archivo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2116 — La modificación y la baja de un proveedor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2116)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación y la baja de un proveedor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los logs de la modificación y de la baja de un proveedor.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1167</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El proveedor activo López Herramientas, sin teléfono, sin pedidos ni consultas pendientes.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar su teléfono a 3874777888, sin catálogo, y confirmar.</td></tr><tr><td>2</td><td>Darlo de baja y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: un log de &quot;Modificación de proveedor&quot;: Modificación, Proveedores, de la gerente; el teléfono vacío antes y 3874777888 después; ningún log de catálogo. Paso 2: un log de &quot;Baja de proveedor&quot;: Baja, Proveedores, de la gerente; sin baja antes y dado de baja después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2117 — La actualización del catálogo por correo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2117)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La actualización del catálogo por correo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del catálogo que llega por correo: del sistema, con solo las filas que cambian.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (correo, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1167, D-1168; D-1138</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Distribuidora Pérez con el catálogo de CP-2115. Un correo suyo con un catálogo de tres filas: LT-01/b a 990,00 (cambia el precio), MR-22 a 4200,00 (igual) y CL-05 &quot;Caja de clavos 2 pulgadas&quot; a 1500,00, que se vincula por su nombre a CLV001 (nueva).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Se procesa el correo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Actualización de catálogo&quot;: Modificación, Proveedores, del sistema; en la anterior, el proveedor Distribuidora Pérez y la fila LT-01/b con 950,00; en la posterior, el proveedor, LT-01/b con 990,00, la fila nueva CL-05 y el nombre del archivo. MR-22, que no cambió, no figura.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2118 — Si falla el log del catálogo por correo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2118)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el log del catálogo por correo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el log del catálogo que llega por correo no se puede guardar, el catálogo no se cargue, se le avise al gerente y se anuncie la falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (correo, modelos y función de auditoría), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1171, D-1174</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones. Guardar el log falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Distribuidora Pérez y el correo de CP-2117.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Se procesa el correo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El catálogo no cambia (LT-01/b sigue a 950,00 y no hay CL-05); no hay log; se le envía al gerente el aviso de la falla inesperada del catálogo; se anuncia &quot;Actualización de catálogo&quot; como fallida.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2119 — La modificación manual del catálogo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2119)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación manual del catálogo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la modificación a mano de una fila del catálogo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1167</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Distribuidora Pérez con el catálogo de CP-2115.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En el catálogo, cambiar el precio de MR-22 a 4350,00 y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Modificación manual de catálogo&quot;: Modificación, Proveedores, de la gerente; en las dos instancias, el proveedor Distribuidora Pérez; MR-22 con 4200,00 antes y 4350,00 después; LT-01/b no figura.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2120 — La aplicación del precio de compra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2120)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La aplicación del precio de compra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la aplicación del precio de un proveedor a un producto con fraccionado, que figura como afectado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1169; D-1145</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">CLV001 &quot;Caja de clavos 2 pulgadas&quot;, con precio de compra 1000,00 y su fraccionado CLV001F. Distribuidora Pérez con la fila CL-05 a 1500,00, vinculada a CLV001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En el gráfico de precios, aplicar a CLV001 el precio de Distribuidora Pérez, sin cambiar el nombre, y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Aplicación de precio de compra&quot;: Modificación, Proveedores, de la gerente; CLV001 con precio de compra 1000,00 antes y 1500,00 después, con su precio de venta recalculado; y CLV001F como afectado, con su precio de venta antes y después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Las consultas de disponibilidad (D-1167, D-1170, D-1171)

#### CP-2121 — La consulta de disponibilidad

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2121)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La consulta de disponibilidad</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de una consulta de disponibilidad manual, con sus proveedores y sus productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1167; D-1139</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los proveedores activos Distribuidora Pérez y López Herramientas. TOR001 y MAR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar a los dos proveedores 20 unidades de TOR001 y 5 de MAR001, con el mensaje &quot;Necesitamos reponer antes del viernes&quot;, y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Consulta de disponibilidad&quot;: Alta, Proveedores, de la gerente, sin instancia anterior; en la posterior, la consulta CON-00000001 &quot;Pendiente&quot;, manual, con el mensaje, los dos proveedores y los dos productos con su cantidad. Ningún código de enlace figura sin proteger.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2122 — La reposición automática

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2122)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La reposición automática</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la consulta automática que inicia la reposición de un producto, y que si su log falla la operación que la disparó queda hecha y la falla se anuncia.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos, tareas y función de auditoría), caja negra (con una falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1167, D-1171, D-1174</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001, stock 12, umbral mínimo 10, cantidad de reposición 20, vinculado en el catálogo de Distribuidora Pérez.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Una venta de 5 unidades deja a TOR001 con stock 7.</td></tr><tr><td>2</td><td>Con TOR001 otra vez con stock 12 y sin la consulta del paso 1, se repite la venta, con el log de la reposición fallando.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: un log de &quot;Reposición automática&quot;: Alta, Proveedores, del sistema, sin instancia anterior; en la posterior, la consulta automática &quot;Pendiente&quot;, sin mensaje, a Distribuidora Pérez, con 20 unidades de TOR001. Paso 2: la venta queda registrada y TOR001 con stock 7; no hay consulta ni log de la reposición; se anuncia &quot;Reposición automática&quot; como fallida.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2123 — La respuesta de un proveedor y el cierre de la consulta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2123)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La respuesta de un proveedor y el cierre de la consulta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la respuesta desde el enlace y, cuando responde el último, el del cierre de la consulta con ofertas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla pública, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1167, D-1170</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Sin sesión (la página del enlace es pública); el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La consulta pendiente CON-00000001 de CP-2121, enviada a los dos proveedores.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde su enlace, Distribuidora Pérez responde: TOR001 disponible a 950,00 la unidad; MAR001 no disponible.</td></tr><tr><td>2</td><td>Desde su enlace, López Herramientas responde que no tiene ninguno.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: un log de &quot;Respuesta de consulta&quot;: Modificación, Proveedores, del sistema; la respuesta de Distribuidora Pérez &quot;Pendiente&quot; antes y &quot;Respondida&quot; después, con TOR001 disponible a 950,00 (total 19000,00) y MAR001 no disponible; la consulta sigue &quot;Pendiente&quot;, sin log de cierre. Paso 2: el log de la respuesta de López y, después, uno de &quot;Cierre de consulta&quot;: Modificación, Proveedores, del sistema; la consulta &quot;Pendiente&quot; antes y &quot;Respondida&quot; después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2124 — Si falla el log de la respuesta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2124)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el log de la respuesta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el log de la respuesta no se puede guardar, la respuesta no se guarde y el proveedor vea el aviso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla pública, modelos y función de auditoría), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1171</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Sin sesión; el reloj marca el 22/11/2026 a las 10:00. Guardar el log falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La consulta pendiente CON-00000001 de CP-2121.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde su enlace, Distribuidora Pérez envía la respuesta de CP-2123.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La respuesta sigue &quot;Pendiente&quot;, sin precios; no hay log; la página muestra &quot;No se pudo registrar la respuesta. Intentá nuevamente.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2134 — Si falla el log del cierre de una consulta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2134)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el log del cierre de una consulta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el log del cierre no se puede guardar, la respuesta del último proveedor quede registrada, la consulta siga pendiente, su página no muestre un error y el cierre se anuncie como fallido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla pública, modelos y función de auditoría), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1176; D-1170, D-1174</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Sin sesión; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones. Guardar el log del cierre falla; los demás logs se guardan.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La consulta pendiente CON-00000001 de CP-2121, en la que Distribuidora Pérez ya respondió con su oferta de CP-2123.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde su enlace, López Herramientas responde que no tiene ninguno.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La respuesta de López queda &quot;Respondida&quot;, con su log; la consulta sigue &quot;Pendiente&quot;, sin log de cierre; la página de López no muestra &quot;No se pudo registrar la respuesta. Intentá nuevamente.&quot;; se anuncia &quot;Cierre de consulta&quot; como fallido.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2125 — El cierre de una consulta por el plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2125)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El cierre de una consulta por el plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del cierre de una consulta que pasa las 48 horas sin ofertas, desde la tarea.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1170</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 24/11/2026 a las 10:30.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La consulta pendiente CON-00000001 de CP-2121, hecha el 22/11/2026 a las 10:00; López Herramientas respondió que no tiene nada y Distribuidora Pérez no respondió.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Corre la tarea que cierra las consultas vencidas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Cierre de consulta&quot;: Modificación, Proveedores, del sistema; la consulta &quot;Pendiente&quot; antes y &quot;Finalizada&quot; después. No hay log de &quot;Consulta finalizada&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2126 — La consulta finalizada por el usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2126)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La consulta finalizada por el usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la finalización de una consulta respondida, sin pedido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1167, D-1170</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La consulta CON-00000001, &quot;Respondida&quot; (CP-2123).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Finalizar la consulta sin hacer un pedido.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Consulta finalizada&quot;: Modificación, Proveedores, de la gerente; la consulta &quot;Respondida&quot; antes y &quot;Finalizada&quot; después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. Los pedidos (D-1167, D-1172, D-1173)

#### CP-2127 — El pedido de mercancía

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2127)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pedido de mercancía</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de un pedido de mercancía manual, con sus productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1167, D-1172</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. El correo es el de prueba de Django.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Distribuidora Pérez con el catálogo de CP-2115.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedirle 20 unidades de TOR001 (fila LT-01/b) y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Pedido de mercancía&quot;: Alta, Pedidos, de la gerente, sin instancia anterior; en la posterior, el pedido PED-00000001 &quot;Pendiente&quot;, manual, a Distribuidora Pérez, con TOR001 por 20 unidades y su precio total 19000,00. Sale el correo al proveedor.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2128 — Si falla el log del pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2128)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el log del pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el log del pedido no se puede guardar, no se mande el correo, no quede el pedido y se muestre el mensaje.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1172</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Guardar el log falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Distribuidora Pérez con el catálogo de CP-2115.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedirle 20 unidades de TOR001 y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No hay pedido, ni log, ni correo; se muestra &quot;No se pudo enviar el correo al proveedor. Intente nuevamente.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2129 — El pedido desde una consulta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2129)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pedido desde una consulta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del pedido que se hace desde una consulta respondida, con la consulta como afectada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1167</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. El correo es el de prueba de Django.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La consulta CON-00000001, &quot;Respondida&quot;, con la oferta de Distribuidora Pérez de CP-2123.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde la consulta, hacerle el pedido a Distribuidora Pérez con lo que ofreció y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Pedido de mercancía&quot;, de la gerente, con el pedido de TOR001 por 20 unidades a 19000,00, vinculado a CON-00000001; y la consulta como afectada, &quot;Respondida&quot; antes y &quot;Finalizada&quot; después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2130 — El pedido de reposición automática

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2130)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pedido de reposición automática</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del pedido que hace el sistema a la mejor oferta de una consulta automática.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1167</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 22/11/2026 a las 10:00. El correo es el de prueba de Django.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Una consulta automática &quot;Respondida&quot; de TOR001 (20 unidades), con la oferta de Distribuidora Pérez a 950,00 la unidad.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Corre la tarea que hace el pedido automático.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Pedido de reposición automática&quot;: Alta, Pedidos, del sistema, con el pedido automático a Distribuidora Pérez de 20 unidades de TOR001, y la consulta como afectada, &quot;Respondida&quot; antes y &quot;Finalizada&quot; después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2131 — La llegada de un pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2131)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La llegada de un pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la llegada de un pedido, con los productos que suman stock como afectados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1167, D-1173</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El pedido pendiente PED-00000001 a Distribuidora Pérez, con 20 unidades de TOR001 y 5 de MAR001. TOR001 con stock 7 (&quot;Stock bajo&quot;, umbral 10) y MAR001 con stock 3.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la llegada del pedido.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Llegada de pedido&quot;: Modificación, Pedidos, de la gerente; el pedido &quot;Pendiente&quot; antes y &quot;Recibido&quot;, con su fecha de finalización, después; y los dos productos como afectados (&quot;producto&quot; y &quot;producto 2&quot;): TOR001 con stock 7 y &quot;Stock bajo&quot; antes, 27 y &quot;Stock ideal&quot; después, y MAR001 con stock 3 antes y 8 después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2132 — El rechazo de un pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2132)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El rechazo de un pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del rechazo de un pedido, sin productos afectados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1167</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El pedido pendiente PED-00000001 de CP-2131.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Rechazar el pedido con la razón &quot;Otro&quot; y la aclaración &quot;Llegaron tornillos de otra medida&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Rechazo de pedido&quot;: Modificación, Pedidos, de la gerente; el pedido &quot;Pendiente&quot;, sin razón, antes, y &quot;Rechazado&quot;, con la razón, la aclaración y su fecha de finalización, después. Ningún producto como afectado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. El anuncio de las fallas de las operaciones automáticas (D-1174)

#### CP-2133 — Las fallas de los pasos anteriores se anuncian

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2133)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las fallas de los pasos anteriores se anuncian</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el log de una operación automática de los pasos anteriores falla, además de quedar en el registro del servidor, se anuncie como fallida.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tareas, modelos y función de auditoría), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1174; D-1150, D-1157, D-1162</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones. Guardar el log falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-2078 (un descuento por expiración que empieza), CP-2089 (una reserva que pasó las 48 horas) y CP-2104 (un registro que pasó su hora).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Corre la tarea de medianoche de los descuentos.</td></tr><tr><td>2</td><td>Corre la tarea que cancela las reservas vencidas.</td></tr><tr><td>3</td><td>Corre la tarea que vence los registros.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada paso, el objeto queda como estaba y se anuncia la operación (&quot;Inicio de descuento por expiración&quot;, &quot;Cancelación automática de reserva&quot;, &quot;Vencimiento de registro&quot;) como fallida, con lo que falló.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| RNF-01, RNF-03: las operaciones de los proveedores (D-1167) | CP-2115, CP-2116 |
| El catálogo (D-1167, D-1168) | CP-2115, CP-2117, CP-2119 |
| La aplicación del precio de compra (D-1169) | CP-2120 |
| Las consultas y su cierre (D-1167, D-1170, D-1176) | CP-2121 a CP-2123, CP-2125, CP-2126, CP-2134 |
| Si falla el log de una operación sin usuario (D-1171) | CP-2118, CP-2122, CP-2124 |
| Los pedidos (D-1167, D-1172, D-1173) | CP-2127 a CP-2132 |
| El anuncio de las fallas de las operaciones automáticas (D-1174) | CP-2118, CP-2122, CP-2133 |

---

## 5. Qué guarda cada operación (D-1167)

| Operación | Antes | Después |
|---|---|---|
| Alta de proveedor | — | el proveedor |
| Modificación de proveedor / Baja de proveedor | el proveedor | el proveedor, con lo que cambió |
| Actualización de catálogo (usuario, o sistema si llega por correo) | las filas que cambian, como estaban | las filas que cambiaron y las nuevas, y el nombre del archivo |
| Modificación manual de catálogo | las filas que cambian | las filas cambiadas |
| Aplicación de precio de compra | el producto | el producto (precio de compra y de venta, y el nombre si cambia); **afectado:** su fraccionado |
| Consulta de disponibilidad / Reposición automática (sistema) | — | la consulta, con los proveedores consultados y los productos con su cantidad; los códigos de los enlaces, protegidos |
| Respuesta de consulta (sistema) | la respuesta del proveedor | la respuesta, con cada producto: disponible o no, y su precio |
| Cierre de consulta (sistema) | la consulta &quot;Pendiente&quot; | la consulta, &quot;Respondida&quot; o &quot;Finalizada&quot; |
| Consulta finalizada (usuario, desde &quot;Respondida&quot;) | la consulta | la consulta, &quot;Finalizada&quot; |
| Pedido de mercancía / Pedido de reposición automática (sistema) | — | el pedido con sus productos; **afectado:** la consulta de la que sale, si sale de una |
| Llegada de pedido | el pedido | el pedido &quot;Recibido&quot;; **afectados:** los productos, con su stock y su estado |
| Rechazo de pedido | el pedido | el pedido &quot;Rechazado&quot;, con la razón y la aclaración |

---

## 6. Cambios a realizar en la documentación del TF

| Dónde | Cambio | Decisión |
|---|---|---|
| RNF-01 (condición de verificación) | El cierre automático de una consulta de disponibilidad (cuando responden todos o pasa el plazo) genera una entrada en el log, distinta de la finalización que hace el usuario. El catálogo que se carga con el alta o la modificación de un proveedor genera su propia entrada. Del catálogo se registran solo las filas que cambian. | D-1167, D-1168, D-1170 |
