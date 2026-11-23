# Pruebas — Los logs de inventario y de descuentos

| | |
|---|---|
| **Módulo** | Auditoría (los logs de inventario y de descuentos) |
| **Alcance de esta versión** | Paso 2b del plan del módulo (respuestas 913 a 919): qué guarda cada operación de inventario y de descuentos (D-1145), el inicio y el fin de los descuentos por plazo (D-1146), la fórmula de cálculo (D-1147), las operaciones disparadas (D-1148), la carga y la modificación de lotes (D-1149), las tareas de medianoche (D-1150) y cómo se prueba (D-1151). RNF-01, RNF-03. |
| **Código de pruebas** | `apps/inventario/tests/test_auditoria.py` y `apps/descuentos/tests/test_auditoria.py` |
| **Documentos relacionados** | [PRUEBAS_auditoria_registro.md](PRUEBAS_auditoria_registro.md) (el mecanismo, D-1136 a D-1144), [PRUEBAS_auditoria_modelos.md](PRUEBAS_auditoria_modelos.md) (la lista de las operaciones) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2058 y D-1145 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Cada operación de inventario y de descuentos deja su log con el tipo, la operación, el módulo, el usuario y las instancias de la sección 5 (D-1145), por su pantalla o por su tarea; el inicio y el fin de los descuentos por plazo no dejan log (D-1146); la fórmula guarda solo la fórmula y la cantidad recalculada (D-1147); la carga y la modificación de lotes se distinguen (D-1149); y si el log falla, la operación no se realiza o, en las tareas, ese objeto queda como estaba (D-1150).
- **Cómo.** Pruebas de las pantallas con el cliente de pruebas de Django y de las tareas llamándolas con una fecha, como en los otros módulos; los datos, guardados directamente en la base; el reloj, fijo; las fallas del log, simuladas (D-1151).
- **Datos.** Los productos de las pruebas de inventario y de descuentos (TOR001, TOR002, CLV001 con CLV001F, LAT004, LAT005) y la gerente Gabriela Gómez.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1145 | **Qué guarda cada operación de inventario y de descuentos** (RNF-01; respuesta del autor 913, 22/11/2026; con D-1137 y D-1138). La tabla de la sección 5. Los objetos afectados figuran en las dos instancias, con su identificación (código y nombre, o nombre) y solo los datos que la operación les cambió. Los nombres de las partes de cada instancia: &quot;producto&quot; (el empaquetado), &quot;fraccionado&quot;, &quot;descuento&quot;, &quot;descuento por expiración&quot; (como afectado), &quot;fórmula&quot;, y el nombre de la clasificación (&quot;categoría&quot;, &quot;marca&quot;, &quot;modelo&quot;, &quot;tamaño&quot;); los lotes del producto y los productos del descuento por plazo, como renglones. |
| D-1146 | **El inicio y el fin de un descuento por plazo no son logs** (respuesta del autor 914, 22/11/2026). Un descuento por plazo entra y sale de vigencia por sus fechas, sin que cambie ningún dato: la tarea de medianoche lo sigue anunciando, pero no deja log. Sí dejan log la activación y la desactivación manual, que cambian su estado. &quot;Inicio de descuento por plazo&quot; y &quot;Fin de descuento por plazo&quot; salen de la lista de las operaciones: quedan 73. |
| D-1147 | **La modificación de la fórmula de cálculo** (respuesta del autor 915, 22/11/2026). Guarda la fórmula antes y después (el IVA y la ganancia) y, en la posterior, la cantidad de productos recalculados (empaquetados y fraccionados), sin sus precios: para volver a un estado anterior hace falta la fórmula anterior; los precios se recalculan. |
| D-1148 | **Las operaciones que se disparan desde otra** (respuesta del autor 916 a, 22/11/2026). La cancelación automática de reservas, la reposición automática, la carga de lotes que pide el sistema y el alta del descuento por expiración que pide el alta de un producto dejan su propio log, con su nombre, en el paso de su módulo; la operación que las dispara no las incluye como objetos afectados. (Corregida por D-1152, respuestas 935 y 938: la notificación de promociones y el vencimiento de las órdenes de pago no dejan log.) |
| D-1149 | **La carga y la modificación de lotes** (respuesta del autor 918 a, 22/11/2026). La misma ventana se registra según cómo se abrió: si la pidió el sistema (después de un alta, un fraccionamiento o un aumento de stock), &quot;Carga de lotes&quot;; si la abrió el usuario con &quot;Modificar lotes&quot;, &quot;Modificación de lotes&quot;. El anuncio lleva el mismo nombre que el log, así que el de la modificación manual pasa a ser &quot;Modificación de lotes&quot;; las pruebas de lotes que esperaban &quot;Carga de lotes&quot; en ese caso se adaptan. |
| D-1150 | **Las tareas de medianoche** (respuesta del autor 919 a, 22/11/2026; con D-1140). El cambio de cada descuento por expiración (00:00) y el de cada producto con lotes vencidos (00:05) se guardan con su log, juntos. Si el log de uno falla, ese queda como estaba (lo revisa la tarea de la noche siguiente), la falla queda en el registro del servidor y la tarea sigue con los demás. |
| D-1151 | **Cómo se prueba** (respuesta del autor 917, 22/11/2026). Un archivo nuevo de pruebas en cada módulo: `apps/inventario/tests/test_auditoria.py` y `apps/descuentos/tests/test_auditoria.py`. Cada operación se prueba por su pantalla (o por su tarea, si es del sistema) y se verifica su log: tipo, operación, módulo, usuario e instancias. Las pruebas existentes no se tocan, salvo las de lotes que esperan el anuncio &quot;Carga de lotes&quot; en una modificación manual (D-1149). |

---

## 3. Casos de prueba

### 1. Inventario (D-1145, D-1147, D-1149, D-1150)

#### CP-2058 — El alta de una clasificación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2058)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta de una clasificación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del alta de cada clasificación, con la clasificación en la instancia posterior.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145; D-1136</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La marca &quot;Bosch&quot;, el modelo &quot;GSB 13&quot;, la categoría &quot;Herramientas eléctricas&quot; y el tamaño &quot;13 mm&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta cada una desde su pantalla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Por cada una, un log de su alta (&quot;Alta de marca&quot;, &quot;Alta de modelo&quot;, &quot;Alta de categoría&quot;, &quot;Alta de tamaño&quot;): Alta, Inventario, de la gerente, sin instancia anterior y con la clasificación en la posterior (su nombre; la categoría, sin categoría padre; sin baja).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2059 — La baja de una clasificación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2059)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La baja de una clasificación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la baja de cada clasificación, con la clasificación antes y después.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145; D-1136</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Las clasificaciones de CP-2058, sin productos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja cada una desde su pantalla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Por cada una, un log de su baja: Baja, Inventario, de la gerente; la clasificación en las dos instancias: activa en la anterior y dada de baja en la posterior.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2060 — El alta de un producto fraccionable

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2060)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta de un producto fraccionable</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del alta de un producto fraccionable, con el empaquetado y su fraccionado en la instancia posterior.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145; D-1137</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Bahco, B640, Fijaciones y 6x40 mm. El alta de CLV001 &quot;Caja de clavos 2 pulgadas&quot;, fraccionable (fraccionado CLV001F), 100 por paquete, stock 40, precio de compra 1000,00, umbral 10, reposición 20.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta el producto desde la pantalla del inventario y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Alta de producto&quot;: Alta, Inventario, de la gerente, sin instancia anterior; en la posterior, el producto CLV001 con todos sus campos (la marca &quot;Bahco&quot;, el precio de venta &quot;2240.00&quot;, el stock &quot;40.00&quot;) y el fraccionado CLV001F (&quot;Caja de clavos 2 pulgadas - a granel&quot;, precio de venta &quot;22.40&quot;, stock &quot;0.00&quot;).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2061 — La modificación de un producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2061)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación de un producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la modificación de un producto, con el fraccionado como afectado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145; D-1137</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La fórmula vigente (IVA 21 %, ganancia 103 %). TOR001 &quot;Caja de tornillos 6x40&quot; (Bahco, B640, Fijaciones, 6x40 mm), stock 40, umbral mínimo 10, precio de compra 1000,00 (venta 2240,00). CLV001 con su fraccionado CLV001F (precio 22,40).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar el precio de compra de CLV001 a 1200,00 desde la pantalla y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Modificación de producto&quot;: Modificación, Inventario, de la gerente; el producto CLV001 en las dos instancias (precio de compra &quot;1000.00&quot; y venta &quot;2240.00&quot; antes; &quot;1200.00&quot; y &quot;2688.00&quot; después); y el fraccionado CLV001F como afectado, con su código, su nombre y solo lo que cambió: el precio de venta &quot;22.40&quot; antes y &quot;26.88&quot; después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2062 — La baja de un producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2062)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La baja de un producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la baja de un producto con su fraccionado, de uno con descuento por expiración, como afectado (sin los descuentos que ya estaban dados de baja), y de uno cuyo fraccionado también tiene descuento.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145; D-1137</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La fórmula vigente (IVA 21 %, ganancia 103 %). TOR001 &quot;Caja de tornillos 6x40&quot; (Bahco, B640, Fijaciones, 6x40 mm), stock 40, umbral mínimo 10, precio de compra 1000,00 (venta 2240,00). CLV001 con su fraccionado CLV001F. LAT004 &quot;Latex interior 4 L&quot;, expirable, con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días) y uno anterior, &quot;Promoción latex anterior&quot; (10 %, 5 días), ya dado de baja. SIL012 &quot;Caja de cartuchos de silicona x 12&quot;, expirable, con su fraccionado SIL012F, cada uno con su descuento por expiración: &quot;Vencimiento silicona&quot; (20 %, 10 días) y &quot;Vencimiento silicona suelta&quot; (15 %, 10 días).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja CLV001 desde la pantalla y confirmar.</td></tr><tr><td>2</td><td>Dar de baja LAT004 y confirmar.</td></tr><tr><td>3</td><td>Dar de baja SIL012 y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: un log de &quot;Baja de producto&quot;: Baja, Inventario, de la gerente; CLV001 y CLV001F en las dos instancias, activos antes y dados de baja después. Paso 2: el log de la baja de LAT004, con el producto antes y después, y su descuento &quot;Vencimiento latex&quot; como afectado: activo antes, dado de baja después; el anterior, ya dado de baja, no figura. Paso 3: el log de la baja de SIL012, con los dos descuentos como afectados (&quot;descuento por expiración&quot; y &quot;descuento por expiración 2&quot;), cada uno con su nombre, activo antes y dado de baja después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2063 — El fraccionamiento de un producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2063)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El fraccionamiento de un producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del fraccionamiento, con el paquete y el fraccionado antes y después.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145; D-1137</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La fórmula vigente (IVA 21 %, ganancia 103 %). TOR001 &quot;Caja de tornillos 6x40&quot; (Bahco, B640, Fijaciones, 6x40 mm), stock 40, umbral mínimo 10, precio de compra 1000,00 (venta 2240,00). CLV001 (stock 40) con su fraccionado CLV001F (stock 0).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Fraccionar 2 paquetes de CLV001 desde la pantalla y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Fraccionamiento de producto&quot;: Modificación, Inventario, de la gerente; CLV001 con stock &quot;40.00&quot; antes y &quot;38.00&quot; después, y CLV001F con stock &quot;0.00&quot; y &quot;Sin stock&quot; antes, &quot;200.00&quot; y &quot;Stock ideal&quot; después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2064 — La modificación del umbral mínimo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2064)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación del umbral mínimo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la modificación del umbral, con el producto antes y después.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145; D-1137</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La fórmula vigente (IVA 21 %, ganancia 103 %). TOR001 &quot;Caja de tornillos 6x40&quot; (Bahco, B640, Fijaciones, 6x40 mm), stock 40, umbral mínimo 10, precio de compra 1000,00 (venta 2240,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar el umbral mínimo de TOR001 a 50 desde la pantalla y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Modificación de umbral mínimo&quot;: Modificación, Inventario, de la gerente; TOR001 con umbral 10 y &quot;Stock ideal&quot; antes, umbral 50 y &quot;Stock bajo&quot; después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2065 — La carga de lotes pedida por el sistema

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2065)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La carga de lotes pedida por el sistema</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la carga de lotes que pide el sistema se registre como &quot;Carga de lotes&quot;, con los lotes antes y después.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145, D-1149</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">LAT004 &quot;Latex interior 4 L&quot;, expirable, stock 30, sin lotes cargados.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la carga de lotes que pide el sistema para LAT004, cargar un lote de 30 que vence el 30/12/2026 y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Carga de lotes&quot;: Alta, Inventario, de la gerente; LAT004 con sus lotes: ninguno antes; uno de &quot;30.00&quot; que vence el &quot;2026-12-30&quot; después. Se anunció &quot;Carga de lotes&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2066 — La modificación de lotes del usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2066)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación de lotes del usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación de lotes que abre el usuario se registre y se anuncie como &quot;Modificación de lotes&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145, D-1149</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">LAT004, stock 30, con un lote de 30 que vence el 30/12/2026.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir &quot;Modificar lotes&quot; de LAT004, dejar un lote de 10 que vence el 30/12/2026 y uno de 20 que vence el 15/01/2027, y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Modificación de lotes&quot;: Modificación, Inventario, de la gerente; LAT004 con sus lotes: uno de &quot;30.00&quot; antes; los dos nuevos después. Se anunció &quot;Modificación de lotes&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2067 — El vencimiento de lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2067)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El vencimiento de lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la tarea que quita los lotes vencidos: uno por producto, del sistema, con el descuento por expiración activo como afectado solo si cambia de estado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145, D-1150; D-1140</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">LAT004, stock 30, con un lote de 10 que vence el 21/11/2026 y uno de 20 que vence el 15/01/2027; su descuento &quot;Vencimiento latex&quot; (25 %, 10 días), activo por el lote del 21/11, y uno anterior, &quot;Promoción latex anterior&quot;, ya dado de baja. SEL500 &quot;Sellador acrílico 500 g&quot;, stock 15, con un lote de 5 que vence el 21/11/2026 y uno de 10 que vence el 25/11/2026; su descuento &quot;Vencimiento sellador&quot; (20 %, 10 días), activo. TOR001, sin lotes.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 22/11/2026 a las 00:05 corre la tarea de los lotes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Dos logs de &quot;Vencimiento de lotes&quot;, uno por producto: Baja, Inventario, del sistema. El de LAT004, con stock &quot;30.00&quot; y sus dos lotes antes, stock &quot;20.00&quot; y el lote del 15/01/2027 después; y su descuento &quot;Vencimiento latex&quot; como afectado, activo antes e inactivo después (el anterior, ya dado de baja, no figura). El de SEL500, sin descuento afectado: sigue activo por el lote del 25/11. TOR001 no tiene log.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2068 — La modificación de la fórmula de cálculo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2068)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación de la fórmula de cálculo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la modificación de la fórmula: la fórmula antes y después y la cantidad de productos recalculados, sin sus precios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145, D-1147</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La fórmula vigente (IVA 21 %, ganancia 103 %). TOR001 &quot;Caja de tornillos 6x40&quot; (Bahco, B640, Fijaciones, 6x40 mm), stock 40, umbral mínimo 10, precio de compra 1000,00 (venta 2240,00). CLV001 con su fraccionado CLV001F. TAR008 &quot;Bolsa de tarugos 8 mm&quot;, sin precio de compra (0,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar la ganancia a 110 % desde la pantalla, con la contraseña de la gerente, y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Modificación de fórmula de cálculo&quot;: Modificación, Inventario, de la gerente; la fórmula con IVA 21 y ganancia 103 antes, ganancia 110 después (números enteros, como los guarda el sistema), y en la posterior la cantidad de productos recalculados: 3 (TOR001, CLV001 y CLV001F; TAR008, sin precio de compra, no se recalcula). Ningún precio de venta figura en el log.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2069 — Si el log falla, la operación no se realiza

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2069)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si el log falla, la operación no se realiza</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica, en una operación de inventario por su pantalla, que si el log no se puede guardar la operación no quede hecha.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1136, D-1143</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones. Guardar el log falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La marca &quot;Bosch&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta la marca desde su pantalla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La marca no queda registrada; la pantalla muestra que no se pudo registrar; no hay ningún log; se anunció la operación como no realizada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Descuentos (D-1145, D-1146, D-1150)

#### CP-2070 — El alta de un descuento por plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2070)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta de un descuento por plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del alta de un descuento por plazo, con sus productos como renglones.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145; D-1138</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. LAT004 &quot;Latex interior 4 L&quot;, expirable, stock 30, con un lote de 30 que vence el 30/12/2026.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta el descuento &quot;Verano&quot; del 20 %, del 01/01 al 31/03, sobre TOR001 y TOR002, y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Alta de descuento por plazo&quot;: Alta, Descuentos, de la gerente, sin instancia anterior; en la posterior, el descuento (nombre, porcentaje, fechas, estado &quot;Activo&quot;, sin baja) con sus productos TOR001 y TOR002 como renglones (código y nombre).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2071 — La modificación de un descuento por plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2071)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación de un descuento por plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la modificación del nombre y el porcentaje.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. LAT004 &quot;Latex interior 4 L&quot;, expirable, stock 30, con un lote de 30 que vence el 30/12/2026. El descuento &quot;Verano&quot; (20 %) sobre TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar el descuento a &quot;Verano 2027&quot; con el 25 % y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Modificación de descuento por plazo&quot;: Modificación, Descuentos, de la gerente; el descuento con sus productos en las dos instancias: &quot;Verano&quot; y 20 antes; &quot;Verano 2027&quot; y 25 después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2072 — La baja de un descuento por plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2072)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La baja de un descuento por plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la baja de un descuento por plazo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. LAT004 &quot;Latex interior 4 L&quot;, expirable, stock 30, con un lote de 30 que vence el 30/12/2026. El descuento &quot;Verano&quot; sobre TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja el descuento y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Baja de descuento por plazo&quot;: Baja, Descuentos, de la gerente; el descuento activo antes y dado de baja después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2073 — La activación y la desactivación de un descuento por plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2073)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La activación y la desactivación de un descuento por plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los logs de desactivar y volver a activar un descuento por plazo a mano.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145, D-1146</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. LAT004 &quot;Latex interior 4 L&quot;, expirable, stock 30, con un lote de 30 que vence el 30/12/2026. El descuento &quot;Verano&quot; sobre TOR001, activo.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desactivar el descuento.</td></tr><tr><td>2</td><td>Activarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: un log de &quot;Desactivación de descuento por plazo&quot;: Modificación, Descuentos, de la gerente; estado &quot;Activo&quot; antes e &quot;Inactivo&quot; después. Paso 2: un log de &quot;Activación de descuento por plazo&quot;, al revés.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2074 — El alta de un descuento por expiración

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2074)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta de un descuento por expiración</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del alta de un descuento por expiración.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. LAT004 &quot;Latex interior 4 L&quot;, expirable, stock 30, con un lote de 30 que vence el 30/12/2026.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta el descuento &quot;Vencimiento latex&quot; del 25 %, con 10 días de anticipación, para LAT004, y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Alta de descuento por expiración&quot;: Alta, Descuentos, de la gerente, sin instancia anterior; en la posterior, el descuento (nombre, porcentaje, días de anticipación, el producto LAT004 por su nombre, estado, sin baja).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2075 — La modificación de un descuento por expiración

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2075)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación de un descuento por expiración</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la modificación de un descuento por expiración.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. LAT004 &quot;Latex interior 4 L&quot;, expirable, stock 30, con un lote de 30 que vence el 30/12/2026. El descuento &quot;Vencimiento latex&quot; (25 %, 10 días) de LAT004.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificarlo al 30 % con 15 días de anticipación y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Modificación de descuento por expiración&quot;: Modificación, Descuentos, de la gerente; 25 % y 10 días antes; 30 % y 15 días después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2076 — La baja de un descuento por expiración

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2076)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La baja de un descuento por expiración</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la baja de un descuento por expiración.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. LAT004 &quot;Latex interior 4 L&quot;, expirable, stock 30, con un lote de 30 que vence el 30/12/2026. El descuento &quot;Vencimiento latex&quot; de LAT004.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja el descuento y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Baja de descuento por expiración&quot;: Baja, Descuentos, de la gerente; el descuento activo antes y dado de baja después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2077 — El inicio y el fin de los descuentos por expiración

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2077)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El inicio y el fin de los descuentos por expiración</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea de medianoche deje un log por cada descuento por expiración que cambia de estado, del sistema, y ninguno por los descuentos por plazo que entran o salen de vigencia.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145, D-1146, D-1150; D-1140</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">LAT004 con un lote que vence el 01/12/2026 y su descuento &quot;Vencimiento latex&quot; (10 días), inactivo. LAT005 &quot;Latex exterior 4 L&quot; con un lote que venció el 21/11/2026 y su descuento &quot;Vencimiento latex exterior&quot;, activo. El descuento por plazo &quot;Verano&quot;, del 22/11 al 31/12, y &quot;Primavera&quot;, del 01/09 al 21/11.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 22/11/2026 a las 00:00 corre la tarea de los descuentos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Inicio de descuento por expiración&quot; para &quot;Vencimiento latex&quot; (inactivo antes, activo después) y uno de &quot;Fin de descuento por expiración&quot; para &quot;Vencimiento latex exterior&quot; (activo antes, inactivo después): Modificación, Descuentos, del sistema. Ningún log por &quot;Verano&quot; ni por &quot;Primavera&quot; (D-1146), aunque se anuncien.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2078 — Si el log de un descuento falla, la tarea sigue

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2078)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si el log de un descuento falla, la tarea sigue</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el log de un descuento no se puede guardar, ese descuento quede como estaba y la tarea siga con los demás.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, modelos y función de auditoría), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1150</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Guardar el log del primero de los descuentos falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los descuentos &quot;Vencimiento latex&quot; y &quot;Vencimiento latex exterior&quot; de CP-2077.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 22/11/2026 a las 00:00 corre la tarea de los descuentos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El descuento cuyo log falló queda con su estado anterior y sin log; el otro cambia de estado y tiene su log; la falla queda en el registro del servidor.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2079 — El alta del descuento por expiración que pide el alta de un producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2079)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta del descuento por expiración que pide el alta de un producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del alta del descuento por expiración desde la ventana que se abre después del alta de un producto expirable.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1145, D-1148</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">LAT004 &quot;Latex interior 4 L&quot;, expirable, stock 30, con un lote de 30 que vence el 30/12/2026, sin descuento.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la ventana del descuento de LAT004, ingresar &quot;Vencimiento latex&quot;, 25 % y 10 días de anticipación, y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Alta de descuento por expiración&quot;: Alta, Descuentos, de la gerente, sin instancia anterior; en la posterior, el descuento (nombre, porcentaje, días de anticipación, el producto LAT004 por su nombre, sin baja).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| RNF-01, RNF-03: las operaciones de las clasificaciones (D-1145) | CP-2058, CP-2059 |
| RNF-01, RNF-03: las operaciones de los productos y sus objetos afectados (D-1145) | CP-2060 a CP-2064 |
| La carga y la modificación de lotes (D-1149) | CP-2065, CP-2066 |
| El vencimiento de lotes, del sistema (D-1145, D-1150) | CP-2067 |
| La fórmula de cálculo (D-1147) | CP-2068 |
| Si el log falla, la operación no se realiza (D-1136, D-1143) | CP-2069 |
| RNF-01, RNF-03: las operaciones de los descuentos (D-1145) | CP-2070 a CP-2076 |
| El inicio y el fin de los descuentos (D-1146, D-1150) | CP-2077, CP-2078 |
| Las operaciones que se disparan desde otra: el alta del descuento por expiración que pide el alta de un producto (D-1148) | CP-2079 |

---

## 5. Qué guarda cada operación (D-1145)

| Operación | Antes | Después |
|---|---|---|
| Alta de categoría, marca, modelo o tamaño | — | la clasificación (la categoría, con su categoría padre) |
| Baja de categoría, marca, modelo o tamaño | la clasificación | la clasificación, dada de baja |
| Alta de producto | — | el empaquetado y, si es fraccionable, su fraccionado |
| Modificación de producto | el empaquetado | el empaquetado; **afectado:** su fraccionado, con lo que toma del paquete (nombre, marca, modelo, categoría, tamaño, precio) |
| Baja de producto | el empaquetado y su fraccionado | los dos, dados de baja; **afectado:** su descuento por expiración, dado de baja |
| Fraccionamiento de producto | el paquete y el fraccionado | los dos: stock y estado del stock, y los lotes del paquete si es expirable |
| Modificación de umbral mínimo | el producto | el producto (umbral y estado del stock) |
| Carga de lotes / Modificación de lotes | el producto, con sus lotes (fecha y cantidad) | el producto, con sus lotes nuevos |
| Vencimiento de lotes (sistema, uno por producto) | el producto: stock, estado y los lotes vencidos | el producto: stock y estado; **afectado:** su descuento por expiración, si cambia de estado |
| Modificación de fórmula de cálculo | la fórmula (IVA y ganancia) | la fórmula y la cantidad de productos recalculados (D-1147) |
| Alta de descuento por plazo | — | el descuento (nombre, porcentaje, fechas, estado), con sus productos como renglones |
| Modificación / Baja / Activación / Desactivación de descuento por plazo | el descuento, con sus productos | el descuento, con lo que cambió (nombre y porcentaje, la baja o el estado) |
| Alta / Modificación / Baja de descuento por expiración | el descuento (nombre, porcentaje, días de anticipación, producto, estado) | el descuento, con lo que cambió |
| Inicio / Fin de descuento por expiración (sistema, uno por descuento) | el descuento (estado) | el descuento, con el estado nuevo |

---

## 6. Cambios a realizar en la documentación del TF

Anotados también en `Extras/Cambios_pendientes_documentacion3.md` (sección 1.13).

| Dónde | Cambio | Decisión |
|---|---|---|
| RNF-01 (condición de verificación) | El inicio y el fin de la vigencia de un descuento por plazo, que dependen solo de sus fechas, no generan una entrada en el log; la activación y la desactivación manual, sí. De la modificación de la fórmula de cálculo se registran la fórmula anterior y la nueva y la cantidad de productos recalculados, no sus precios. | D-1146, D-1147 |
