# Pruebas — Los logs de ventas y de clientes

| | |
|---|---|
| **Módulo** | Auditoría (los logs de ventas y de clientes) |
| **Alcance de esta versión** | Paso 2c del plan del módulo (respuestas 929 a 943): las operaciones que salen de la lista (D-1152), qué guarda cada operación de ventas y de clientes (D-1153), el stock y los lotes de los productos vendidos (D-1154), la confirmación de una reserva (D-1155), la venta con Mercado Pago (D-1156), las cancelaciones automáticas y la nueva reserva (D-1157) y cómo se prueba (D-1158). RNF-01, RNF-03. |
| **Código de pruebas** | `apps/ventas/tests/test_auditoria.py` y `apps/clientes/tests/test_auditoria.py` |
| **Documentos relacionados** | [PRUEBAS_auditoria_registro.md](PRUEBAS_auditoria_registro.md) (el mecanismo, D-1136 a D-1144), [PRUEBAS_auditoria_inventario_descuentos.md](PRUEBAS_auditoria_inventario_descuentos.md) (D-1145 a D-1151), [PRUEBAS_auditoria_modelos.md](PRUEBAS_auditoria_modelos.md) (la lista de las operaciones) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2080 y D-1152 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Cada operación de ventas y de clientes deja su log con el tipo, la operación, el módulo, el usuario y las instancias de la sección 5 (D-1153), por su pantalla o por su tarea; los productos vendidos figuran como afectados, con su stock y sus lotes (D-1154), también en la venta con Mercado Pago (D-1156); la confirmación de una reserva deja dos logs, juntos (D-1155); las cancelaciones automáticas dejan un log por reserva y la nueva reserva, el suyo (D-1157); y las órdenes de pago y la notificación de promociones no dejan log (D-1152).
- **Cómo.** Como en el paso 2b (D-1158): las pantallas con el cliente de pruebas de Django, las tareas llamándolas con una fecha, el reloj fijo, las fallas del log simuladas y Mercado Pago con la pasarela simulada de las pruebas de ventas.
- **Datos.** Los productos y el cliente de las pruebas de ventas (TOR001 &quot;Tornillo 6 mm&quot;, LAT001 &quot;Latex interior 4 L&quot;, el cliente Juan Pérez), la gerente Gabriela Gómez y la cliente nueva María López.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1152 | **Las operaciones que salen de la lista** (respuestas del autor 929, 932, 935, 936, 938 y 943, 22/11/2026). &quot;Vencimiento de orden de pago&quot; y &quot;Notificación de promoción&quot; salen de la lista de las operaciones: quedan 71. Una orden de Mercado Pago no deja log en ningún momento (al crearse, al rechazarse, al cancelarse ni al vencer): mientras espera el pago, el stock que apartó es provisorio, y si el pago no llega vuelve a quedar como estaba; el descuento del stock queda en el log de la venta, cuando se concreta (D-1156). La notificación de una promoción no cambia datos del negocio: solo envía los correos (el enlace de cada cliente figura, cuando se usa, en el log de la nueva reserva). Con esto se corrigen D-1148 (que nombraba la notificación de promociones y el vencimiento de las órdenes de pago entre las operaciones que dejan log) y D-1141 (que nombraba el vencimiento de las órdenes entre las operaciones sin anuncio), la lista de la sección 6 de [PRUEBAS_auditoria_modelos.md](PRUEBAS_auditoria_modelos.md) y CP-2053, que registra un log de &quot;Vencimiento de orden de pago&quot; con las instancias armadas a mano y pasa a usar &quot;Cancelación automática de reserva&quot;. |
| D-1153 | **Qué guarda cada operación de ventas y de clientes** (RNF-01; respuesta del autor 929, 22/11/2026; con D-1137 y D-1138). La tabla de la sección 5. Los nombres de las partes de cada instancia: &quot;venta&quot;, &quot;reserva&quot;, &quot;cliente&quot;, &quot;producto&quot; (cada producto vendido, como afectado; si son varios, &quot;producto 2&quot;, &quot;producto 3&quot;, en el orden de los items) y &quot;enlace&quot; (como afectado); los items de la venta y de la reserva, como renglones. |
| D-1154 | **El stock y los lotes de los productos vendidos** (respuestas del autor 897 y 930 a, 22/11/2026). Cada producto que se lleva una venta figura como afectado, con su código y su nombre y lo que la venta le cambió: el stock, el estado del stock y, si es expirable, sus lotes (fecha y cantidad), para poder reconstruir cómo estaba. |
| D-1155 | **La confirmación de una reserva** (respuestas del autor 931 y 942, 22/11/2026). Deja dos logs: &quot;Confirmación de reserva&quot;, con la reserva antes y después, y &quot;Registro de venta&quot;, con la venta que se crea y los productos que se lleva, como cualquier venta. Los dos se registran en la misma transacción que la confirmación, en efectivo o con Mercado Pago: si cualquiera falla, no queda ninguno, la reserva sigue pendiente y no hay venta. |
| D-1156 | **La venta con Mercado Pago** (respuestas del autor 938 y 941, 22/11/2026). Cuando el pago se aprueba, el stock ya se descontó al crear la orden. En el log de la venta (o de la confirmación de la reserva), cada producto figura antes con el stock actual más lo que apartó la orden, como un solo número, y sus lotes con lo apartado sumado a cada uno; después, con el stock y los lotes actuales. Así la diferencia es lo que se llevó la venta, aunque otra operación haya cambiado el stock mientras se esperaba el pago. |
| D-1157 | **Las cancelaciones automáticas y la nueva reserva** (respuestas del autor 933, 934 y 937, 22/11/2026; con D-1140 y D-1148). Cada reserva que se cancela sola (por las 48 horas o porque su descuento dejó de estar vigente) deja su log, del sistema, junto con la cancelación, también cuando la dispara otra operación (por ejemplo, una modificación de lotes que quita el lote de la reserva), que no la incluye como afectada; si el log de una falla, esa reserva sigue pendiente, la falla queda en el registro del servidor y se sigue con las demás. La nueva reserva que hace el cliente desde el enlace deja su log, del sistema, junto con la reserva: si el log falla, la reserva no se registra, el enlace no se gasta y el cliente ve el aviso de que no se pudo. |
| D-1158 | **Cómo se prueba** (respuestas del autor 939 y 940, 22/11/2026). Como en el paso 2b (D-1151): un archivo nuevo de pruebas en cada módulo, `apps/ventas/tests/test_auditoria.py` y `apps/clientes/tests/test_auditoria.py`; cada operación por su pantalla (o por su tarea, si es del sistema), verificando su log; Mercado Pago, con la pasarela simulada de las pruebas de ventas. Las instancias las arman `apps/ventas/auditoria.py` y `apps/clientes/auditoria.py`. |
| D-1315 | **La venta con Mercado Pago, con la orden pasiva** (D-1301 en el documento del modelo de ventas; cambia D-1156). El stock se descuenta al aprobarse el pago, así que el log de la venta (o de la confirmación de la reserva) muestra cada producto antes con el stock y los lotes que tenía en ese momento, y después con los de después de la venta, como una venta en efectivo: ya no se suma lo apartado por la orden. Los logs viejos no cambian. |

---

## 3. Casos de prueba

### 1. Ventas (D-1153 a D-1157)

#### CP-2080 — El registro de una venta en efectivo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2080)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El registro de una venta en efectivo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del registro de una venta en efectivo: la venta con sus items y los productos vendidos como afectados, con su stock y, el expirable, sus lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1153, D-1154; D-1137, D-1138, D-1139</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 &quot;Tornillo 6 mm&quot;, stock 40, umbral mínimo 10, precio de venta 2240,00. LAT001 &quot;Latex interior 4 L&quot;, expirable, stock 40, precio de venta 2240,00, con un lote de 15 que vence el 25/11/2026 y uno de 25 que vence el 15/01/2027, y su descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días), que se aplica al lote del 25/11.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar 5 unidades de TOR001 y 18 de LAT001 (la venta las separa en dos items: 15 del lote del 25/11, con &quot;Liquidación látex&quot;, y 3 sin descuento), elegir efectivo, confirmar el cobro y registrar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Registro de venta&quot;: Alta, Ventas, de la gerente. En la anterior, solo los productos, como estaban (la venta todavía no existía); en la posterior, la venta (código, usuario, método de pago &quot;Efectivo&quot;, estado &quot;Exitosa&quot;, totales, total 41440,00, la clave de cobro como dato protegido) con sus tres items como renglones, sin repetir en cada uno el código de la venta; y cada producto una sola vez como afectado: TOR001 con stock &quot;40.00&quot; antes y &quot;35.00&quot; después, y LAT001 con stock &quot;40.00&quot; y sus dos lotes antes, &quot;22.00&quot; y solo el lote del 15/01/2027, con 22, después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2081 — El registro de una venta con Mercado Pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2081)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El registro de una venta con Mercado Pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la orden de pago no deje log y que el log de la venta muestre el stock que había al aprobarse el pago y el que quedó después.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, pasarela simulada, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1152, D-1153, D-1154, D-1156, D-1315</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. La pasarela de Mercado Pago es la simulada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 y LAT001 de CP-2080.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar 5 unidades de TOR001 y 18 de LAT001 y elegir Mercado Pago (se crea la orden, que aparta las 15 del lote del 25/11, con el descuento; el stock no cambia).</td></tr><tr><td>2</td><td>Antes de que llegue el pago, el stock de TOR001 pasa a 50, guardado directamente en la base (como si lo hubiera cambiado otra operación).</td></tr><tr><td>3</td><td>Llega el aviso del pago aprobado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: ningún log (la orden no lo deja). Paso 3: un solo log de &quot;Registro de venta&quot;, con el método de pago &quot;Mercado Pago&quot;; TOR001 con stock &quot;50.00&quot; antes y &quot;45.00&quot; después; LAT001 con stock &quot;40.00&quot; y sus dos lotes antes, en orden (el del 25/11 con 15 y el del 15/01/2027 con 25), y &quot;22.00&quot; y solo el lote del 15/01/2027, con 22, después. Ningún log de la orden.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2082 — La orden que no se concreta no deja log

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2082)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La orden que no se concreta no deja log</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una orden de Mercado Pago rechazada, cancelada o vencida no deje ningún log.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, pasarela simulada, tarea, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1152</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. La pasarela de Mercado Pago es la simulada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 de CP-2080.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar 5 unidades de TOR001, elegir Mercado Pago y recibir el aviso del pago rechazado.</td></tr><tr><td>2</td><td>Repetirlo y cancelar el cobro.</td></tr><tr><td>3</td><td>Repetirlo y, pasado el plazo del cobro, correr la tarea que vence las órdenes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Después de cada paso, el stock de TOR001 sigue en 40 y no hay ningún log.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2083 — La anulación de una venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2083)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La anulación de una venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la anulación de una venta, sin productos afectados (la anulación no devuelve el stock).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1153</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La venta de CP-2080, registrada ese mismo día.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Anular la venta con la razón &quot;Mercadería defectuosa&quot; y la nota &quot;Tornillos con la rosca dañada&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Anulación de venta&quot;: Modificación, Ventas, de la gerente; la venta &quot;Exitosa&quot;, sin razón ni notas, antes; &quot;Anulada&quot;, con la razón, la nota, la fecha y hora de la anulación y su pérdida por anulación (el costo de la mercadería, 23000,00), después. Ningún producto como afectado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2084 — La confirmación de una reserva en efectivo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2084)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación de una reserva en efectivo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los dos logs de la confirmación de una reserva: la confirmación y el registro de la venta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1153, D-1154, D-1155</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 y LAT001 de CP-2080. La reserva pendiente RVA-00000001 de Juan Pérez, hecha el 21/11/2026 a las 18:00, con un item de 10 unidades de TOR001 y uno de 2 de LAT001, sin descuento.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la reserva en efectivo, con la casilla del cobro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Dos logs, de la gerente. &quot;Confirmación de reserva&quot;: Modificación, Ventas; la reserva, con su item, &quot;Pendiente&quot; antes y &quot;Confirmada&quot;, con su fecha de finalización, después. &quot;Registro de venta&quot;: Alta, Ventas; la venta con el cliente Juan Pérez, la reserva RVA-00000001 y sus items, y los productos como afectados, en el orden de los items: TOR001 (&quot;producto&quot;) con stock &quot;40.00&quot; antes y &quot;30.00&quot; después, y LAT001 (&quot;producto 2&quot;) con stock &quot;40.00&quot; antes y &quot;38.00&quot; después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2085 — La confirmación de una reserva con Mercado Pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2085)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación de una reserva con Mercado Pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los dos logs de la confirmación de una reserva con Mercado Pago, con el stock de antes y de después de aprobarse el pago.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, pasarela simulada, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1152, D-1155, D-1156, D-1315</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. La pasarela de Mercado Pago es la simulada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 y la reserva RVA-00000001 de CP-2084.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la reserva con Mercado Pago (se crea la orden).</td></tr><tr><td>2</td><td>Llega el aviso del pago aprobado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: ningún log. Paso 2: los dos logs de CP-2084, de la gerente; en el de la venta, el método de pago &quot;Mercado Pago&quot; y TOR001 con stock &quot;40.00&quot; antes y &quot;30.00&quot; después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2086 — Si falla un log de la confirmación, no queda nada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2086)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla un log de la confirmación, no queda nada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si uno de los dos logs de la confirmación de una reserva no se puede guardar, no quede ninguno, la reserva siga pendiente y no haya venta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1155</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Guardar el log de &quot;Registro de venta&quot; falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 y la reserva RVA-00000001 de CP-2084.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la reserva en efectivo, con la casilla del cobro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Ningún log; la reserva sigue &quot;Pendiente&quot;, no hay ninguna venta y TOR001 sigue con stock 40. La pantalla avisa que no se pudo confirmar la reserva.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2087 — La cancelación de una reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2087)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La cancelación de una reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la cancelación de una reserva desde la pantalla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1153</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 y la reserva RVA-00000001 de CP-2084.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cancelar la reserva y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Cancelación de reserva&quot;: Modificación, Ventas, de la gerente; la reserva, con su item (sin repetir en él el código de la reserva), &quot;Pendiente&quot; antes y &quot;Anulada&quot;, con su fecha de finalización, después. Ningún producto como afectado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2088 — La cancelación automática de las reservas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2088)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La cancelación automática de las reservas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de cada reserva que se cancela sola: por las 48 horas, desde la tarea, y porque su lote dejó de existir, dentro de una modificación de lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1157; D-1140, D-1148</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 de CP-2080. LAT001 &quot;Latex interior 4 L&quot;, expirable, stock 40, con un lote de 15 que vence el 25/11/2026 y uno de 25 que vence el 15/01/2027, y su descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días). Juan Pérez, con las reservas RVA-00000001 (10 de TOR001, hecha el 20/11/2026 a las 9:00), RVA-00000002 (10 de TOR001, hecha el 20/11/2026 a las 11:00) y RVA-00000003 (5 de LAT001 del lote del 25/11, con &quot;Liquidación látex&quot;, hecha el 22/11/2026 a las 9:00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 22/11/2026 a las 10:00 corre la tarea que cancela las reservas vencidas.</td></tr><tr><td>2</td><td>Modificar los lotes de LAT001 desde la pantalla: quitar el lote del 25/11, agregar uno de 15 que vence el 20/01/2027 y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: un log de &quot;Cancelación automática de reserva&quot; para RVA-00000001 (Modificación, Ventas, del sistema), &quot;Pendiente&quot; antes y &quot;Anulada&quot; después; RVA-00000002, que todavía no cumplió las 48 horas, no tiene log. Paso 2: el log de &quot;Modificación de lotes&quot;, de la gerente, sin la reserva entre sus afectados, y uno de &quot;Cancelación automática de reserva&quot;, del sistema, para RVA-00000003, &quot;Anulada&quot; después. RVA-00000002 sigue pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2089 — Si el log de una cancelación automática falla, la tarea sigue

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2089)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si el log de una cancelación automática falla, la tarea sigue</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el log de una reserva no se puede guardar, esa reserva siga pendiente y la tarea siga con las demás.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, modelos y función de auditoría), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1157</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Guardar el log de la primera de las reservas falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 de CP-2080. Juan Pérez, con dos reservas de 10 unidades de TOR001 hechas el 20/11/2026 a las 9:00.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 22/11/2026 a las 10:00 corre la tarea que cancela las reservas vencidas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La reserva cuyo log falló sigue &quot;Pendiente&quot;, sin log; la otra queda &quot;Anulada&quot;, con su log; la falla queda en el registro del servidor.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2096 — La confirmación rechazada no deshace la cancelación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2096)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación rechazada no deshace la cancelación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si al confirmar una reserva se la cancela sola porque su descuento dejó de estar vigente, la cancelación quede con su log y la confirmación no deje ninguno.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1155, D-1157</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 de CP-2080, con el descuento por plazo &quot;Octubre ferretero&quot; (20 %, del 1/10 al 31/10), ya terminado. La reserva pendiente RVA-00000001 de Juan Pérez, hecha el 21/11/2026 a las 18:00, con un item de 10 unidades de TOR001 con &quot;Octubre ferretero&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la reserva en efectivo, con la casilla del cobro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La reserva queda &quot;Anulada&quot;, con un log de &quot;Cancelación automática de reserva&quot;, del sistema; no hay logs de &quot;Confirmación de reserva&quot; ni de &quot;Registro de venta&quot;, ni venta; TOR001 sigue con stock 40.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2097 — El pago de una reserva fuera de plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2097)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pago de una reserva fuera de plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el pago de una reserva llega después del plazo del cobro, la orden quede vencida, con el stock devuelto, y la confirmación no deje ningún log.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, pasarela simulada, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1152, D-1155</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. La pasarela de Mercado Pago es la simulada, con el plazo del cobro de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001, LAT001 y la reserva RVA-00000001 de CP-2084.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la reserva con Mercado Pago (se crea la orden).</td></tr><tr><td>2</td><td>A las 10:06, pasado el plazo, llega el aviso del pago aprobado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La orden queda &quot;Vencida&quot;; el stock de TOR001 y de LAT001 sigue en 40; la reserva sigue &quot;Pendiente&quot;; no hay ninguna venta ni ningún log.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2320 — El log del pago sin registrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2320)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El log del pago sin registrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el pago confirmado por Mercado Pago que no se pudo registrar deje su log de &quot;Pago sin registrar&quot;, como modificación del módulo Ventas, a nombre del cajero que creó la orden.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos, conexión con Mercado Pago simulada y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-01; D-1325 (en PRUEBAS_ventas_modelos.md)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión del empleado Ana López; el reloj marca el 27/10/2026 a las 23:58. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-2293 (LAT001 con el lote C de 4 que vence el 27/10/2026).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ana carga 4 unidades de LAT001 y elige Mercado Pago (la orden se crea en Mercado Pago con ORD01JV3AW3NFSTSTB669F41NACDX).</td></tr><tr><td>2</td><td>El 28/10/2026 a las 00:00 se quitan los lotes vencidos; a las 00:01 llega el aviso de Mercado Pago y, al preguntarle, responde que la orden está pagada.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: ningún log. Paso 2: un solo log, &quot;Pago sin registrar&quot;, de tipo modificación, del módulo Ventas, a nombre de Ana López; antes, la orden &quot;Pendiente&quot;; después, la orden &quot;Sin registrar&quot;, con su identificador de Mercado Pago (ORD01JV3AW3NFSTSTB669F41NACDX), el monto (627,20) y el motivo. Ningún log de &quot;Registro de venta&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Clientes (D-1153, D-1157)

#### CP-2090 — El alta de un cliente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2090)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta de un cliente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del alta de un cliente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1153</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La cliente María López, DNI 28555666, correo maria.lopez@correo.com, teléfono 3794555666.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta a la cliente desde la pantalla y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Alta de cliente&quot;: Alta, Clientes, de la gerente, sin instancia anterior; en la posterior, la cliente con su nombre, apellido, DNI, correo y teléfono, sin baja.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2091 — La modificación de un cliente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2091)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación de un cliente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la modificación de un cliente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1153</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El cliente Juan Pérez, DNI 30111222, teléfono 3794111222.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar su teléfono a 3794999888 y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Modificación de cliente&quot;: Modificación, Clientes, de la gerente; el cliente con el teléfono 3794111222 antes y 3794999888 después, y el resto de sus datos iguales.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2092 — La baja y la reactivación de un cliente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2092)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La baja y la reactivación de un cliente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los logs de la baja y de la reactivación de un cliente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1153</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El cliente Juan Pérez, sin reservas pendientes.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja a Juan Pérez y confirmar.</td></tr><tr><td>2</td><td>Reactivarlo y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: un log de &quot;Baja de cliente&quot;: Baja, Clientes, de la gerente; el cliente activo antes y dado de baja después. Paso 2: un log de &quot;Reactivación de cliente&quot;: Modificación, Clientes, de la gerente; dado de baja antes y activo después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2093 — La nueva reserva desde el enlace

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2093)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La nueva reserva desde el enlace</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la reserva que hace un cliente desde el enlace del correo, con el enlace como afectado y su código protegido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla pública, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1153, D-1157; D-1139</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Sin sesión (la página del enlace es pública); el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 de CP-2080, con el descuento por plazo &quot;Noviembre ferretero&quot; (20 %, del 1/11 al 30/11), vigente. Un enlace de reserva de &quot;Noviembre ferretero&quot; para Juan Pérez, enviado el 22/11/2026 a las 9:00, sin usar.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde el enlace, reservar 4 unidades de TOR001 y enviar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Nueva reserva&quot;: Alta, Clientes, del sistema. En la anterior, solo el enlace (la reserva todavía no existía); en la posterior, la reserva &quot;Pendiente&quot; de Juan Pérez con su item (4 de TOR001 con &quot;Noviembre ferretero&quot;, 20 %), y el enlace como afectado: sin fecha de uso antes y con la fecha y hora de uso después, y su código como dato protegido.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2094 — Si el log de la nueva reserva falla, no se registra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2094)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si el log de la nueva reserva falla, no se registra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el log de la nueva reserva no se puede guardar, no se registre la reserva, el enlace no se gaste y el cliente vea el aviso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla pública, modelos y función de auditoría), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1157</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Sin sesión; el reloj marca el 22/11/2026 a las 10:00. Guardar el log falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001, &quot;Noviembre ferretero&quot; y el enlace de Juan Pérez de CP-2093.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde el enlace, reservar 4 unidades de TOR001 y enviar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No hay reserva ni log; el enlace sigue sin usar; la página muestra &quot;No se pudo registrar la reserva. Intentá nuevamente.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2095 — La notificación de una promoción no deja log

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2095)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La notificación de una promoción no deja log</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que enviar la promoción de un descuento a los clientes no deje ningún log.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1152</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El correo es el de prueba de Django.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 con &quot;Noviembre ferretero&quot; (20 %), vigente. Los clientes activos Juan Pérez y María López.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 22/11/2026 corre la tarea que envía la promoción de &quot;Noviembre ferretero&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se envían los dos correos, cada uno con su enlace, y no hay ningún log.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| RNF-01, RNF-03: el registro de una venta y sus productos (D-1153, D-1154) | CP-2080 |
| La venta con Mercado Pago (D-1156) | CP-2081, CP-2085 |
| La venta con Mercado Pago, con la orden pasiva (D-1315) | CP-2081, CP-2082, CP-2085, CP-2097 |
| Las órdenes de pago y la notificación de promociones no dejan log (D-1152) | CP-2081, CP-2082, CP-2085, CP-2095 |
| RNF-01, RNF-03: la anulación de una venta y la cancelación de una reserva (D-1153) | CP-2083, CP-2087 |
| La confirmación de una reserva (D-1155) | CP-2084 a CP-2086, CP-2096, CP-2097 |
| RNF-01: el pago sin registrar (D-1325, en PRUEBAS_ventas_modelos.md) | CP-2320 |
| Las cancelaciones automáticas (D-1157) | CP-2088, CP-2089 |
| RNF-01, RNF-03: las operaciones de los clientes (D-1153) | CP-2090 a CP-2092 |
| La nueva reserva (D-1157) | CP-2093, CP-2094 |

---

## 5. Qué guarda cada operación (D-1153)

| Operación | Antes | Después |
|---|---|---|
| Registro de venta (efectivo o Mercado Pago) | — | la venta, con sus items como renglones; **afectados:** cada producto vendido (stock, estado del stock y lotes si es expirable; con Mercado Pago, el antes de D-1156) |
| Anulación de venta | la venta | la venta (estado, razón, notas, fecha y hora de anulación, pérdida por anulación) |
| Confirmación de reserva | la reserva, con sus items | la reserva (estado y fecha de finalización); la venta, en su propio log de &quot;Registro de venta&quot; (D-1155) |
| Cancelación de reserva / Cancelación automática de reserva (sistema, una por reserva) | la reserva, con sus items | la reserva (estado y fecha de finalización) |
| Pago sin registrar | la orden de pago (estado "Pendiente", "Vencida" o "Cancelada") | la orden de pago ("Sin registrar", con su identificador de Mercado Pago, el monto y el motivo) |
| Alta de cliente | — | el cliente |
| Modificación / Baja / Reactivación de cliente | el cliente | el cliente, con lo que cambió |
| Nueva reserva (sistema) | — | la reserva, con sus items; **afectado:** el enlace (fecha de uso; su código, protegido) |

---

## 6. Cambios a realizar en la documentación del TF

| Dónde | Cambio | Decisión |
|---|---|---|
| RNF-01 (condición de verificación) | Las órdenes de pago de Mercado Pago (su creación, rechazo, cancelación y vencimiento) y el envío de las promociones a los clientes no generan una entrada en el log: el stock que descuenta la venta figura en el log de la venta, cuando se concreta. La confirmación de una reserva genera dos entradas, la de la confirmación y la de la venta. | D-1152, D-1155, D-1156 |
