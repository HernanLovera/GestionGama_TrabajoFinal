# Pruebas — Datos de ejemplo de clientes, ventas y reservas

| | |
|---|---|
| **Alcance** | Los comandos que cargan datos de ejemplo de clientes (`poblar_clientes`) y de ventas y reservas (`poblar_ventas`), para revisar el sistema y los informes con datos de varios meses (pedido del autor del 21/11/2026, antes del paso 5 de informes; respuestas 781 a 792), y la limpieza y el repoblado de la base real (D-1099). |
| **Código de pruebas** | `apps/clientes/tests/test_comandos.py` y `apps/ventas/tests/test_comandos.py` |
| **Documentos relacionados** | [IMPL-144](../implementaciones/IMPL-144_datos_de_ejemplo_y_base_limpia.md) (los otros datos de ejemplo y la limpieza anterior), [PRUEBAS_ventas_modelos.md](../../Ventas/pruebas/PRUEBAS_ventas_modelos.md) (las ventas, las reservas y el historial), [PRUEBAS_informes_calculo.md](../../Informes/pruebas/PRUEBAS_informes_calculo.md) (lo que leen los informes) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2003 y D-1090 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Que los comandos carguen lo decidido (D-1090 a D-1097) y que los datos queden válidos y coherentes: los importes con las cuentas del sistema, los descuentos vigentes, las anulaciones, las reservas con sus ventas.
- **Cómo.** Pruebas de integración: ejecutan los comandos sobre la base de prueba, después de `poblar_inventario` (una parte del catálogo, como D-757), `poblar_descuentos` y `poblar_clientes`, con el gerente creado; se comparan los datos cargados (D-1098). Los datos se eligen al azar con una semilla fija: las pruebas verifican las reglas y las cantidades fijas, no cada valor sorteado.
- **Datos.** Los del catálogo de artículos de ferretería, los descuentos de ejemplo y los dos clientes que dictó el autor.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1090 | **`poblar_clientes`** (respuesta del autor 781 b, 21/11/2026). Comando nuevo de clientes que da de alta, con la misma operación que la pantalla (`Cliente.crear`, que no manda correo), dos clientes activos con los datos que dictó el autor: Ricardo Hernan Lovera (DNI 42365000, pruebasgama64@gmail.com, teléfono 3764333444) y Maria Graciela Fernandez (DNI 41137975, emailplaceholder@gmail.com, teléfono 3764111222) (datos cambiados por el autor en el comando, respuesta 855, 22/11/2026). Se omite el que ya existe con ese DNI, para que pueda ejecutarse varias veces. Los datos de ejemplo solo sirven para desarrollo (como D-757). |
| D-1091 | **`poblar_ventas`: qué necesita y qué carga** (respuestas del autor 781 b, 782 a, 783 y 788 a, 21/11/2026). Comando nuevo de ventas que carga ventas y reservas del 01/05/2026 al 20/11/2026. Todas las hace el usuario gerente (el primero activo con un rol de gerente). Necesita el gerente, productos activos con precio (`poblar_inventario`) y los clientes (`poblar_clientes`); si falta algo, avisa qué falta y no carga nada. Las ventas se guardan con la operación del sistema que las guarda ya controladas (`Venta.guardar_venta`: el código siguiente, los importes, la ganancia o la pérdida con el precio de compra actual y el historial de descuentos) y **el stock no cambia**: son datos de ejemplo para ver el sistema y probar los informes. No genera informes. Se cargan en orden de fecha, así los códigos (VTA-…, RVA-…) siguen el orden de las fechas. Al azar, con una semilla fija: cada ejecución carga lo mismo. Muestra un resumen de lo cargado. |
| D-1092 | **Las ventas** (respuestas del autor 783 y 784, 21/11/2026). **50 ventas por mes** de mayo a octubre y 33 del 01/11 al 20/11 (la parte proporcional), 333 en total, sin contar las de las reservas. Cada una: un día de lunes a sábado del mes, a una hora entre las 8:00 y las 19:59; de 1 a 5 productos distintos, elegidos entre los activos con precio (empaquetados y fraccionados); cantidad de 1 a 10 unidades, o de 0,5 a 5 kg (de a 0,5) si el producto es fraccionado por peso; el precio de venta actual del producto; en efectivo o con Mercado Pago, mitad y mitad (sin órdenes de pago); sin cliente (una venta común no lo tiene) y sin comentario. |
| D-1093 | **Los descuentos de las ventas** (respuesta del autor 784, 21/11/2026). Un renglón lleva descuento solo si su producto está en un descuento por plazo que se aplica ese día (activo, sin baja y con la fecha en su período, como lo calcula el sistema); si hay más de uno, el de mayor porcentaje. Con su porcentaje y su entrada en el historial de descuentos. Los descuentos por expiración no se usan (dependen de los lotes de cada día). |
| D-1094 | **La liquidación de invierno** (respuestas del autor 784, 791 a y 792 a, 21/11/2026). Para que haya ventas bajo costo: `poblar_ventas` crea, con la operación del sistema (`DescPorPlazo.crear`), el descuento por plazo &quot;Liquidación de invierno&quot;, del 60 %, del 01/08 al 15/08, sobre 30 productos empaquetados activos con precio, elegidos al azar. Con la fórmula de precios (precio = compra × (100 + IVA + ganancia) / 100), un 60 % deja el precio por debajo del costo; hasta un 55 %, no. Una de cada dos ventas de esos días (al azar) lleva un solo renglón, de un producto de la liquidación, con ese descuento: esa venta tiene pérdida. Al terminar, el descuento se desactiva (`desactivar`): queda en el sistema, inactivo, con su historial, y no se aplica a ventas futuras ni manda correos de promoción. |
| D-1095 | **Las ventas anuladas** (respuesta del autor 785, 21/11/2026). El 5 % de las ventas comunes (17), elegidas al azar entre las que pueden anularse antes del 20/11. Se anulan entre 0 y 10 días después de la venta, de lunes a sábado entre las 8:00 y las 19:59, después de la venta y no después del 20/11/2026 a las 19:59. Razón: la mitad &quot;Devolución&quot;, un tercio &quot;Mercadería defectuosa&quot; y el resto &quot;Otro&quot;, con la nota &quot;Anulada a pedido del cliente.&quot;. La pérdida por anulación, como la calcula el sistema (D-1053): 0 con &quot;Devolución&quot;; si no, total − ganancia + pérdida. La ganancia, la pérdida, los renglones y el historial no cambian. |
| D-1096 | **Las reservas** (respuesta del autor 786, 21/11/2026). De 10 a 20 por mes de mayo a octubre, y de 7 a 13 del 01/11 al 20/11, de los dos clientes (al azar). Cada una: un día de lunes a sábado, a una hora entre las 8:00 y las 19:59; de 1 a 3 productos que están en un descuento por plazo que se aplica ese día (como D-1093), con ese descuento; de 1 a 5 unidades (o de 0,5 a 2 kg si es fraccionado por peso); los importes como los calcula el sistema. **El 80 % se confirma** dentro de las 48 horas, sin pasar del 20/11/2026 a las 19:59, con la operación del sistema (`registrar_venta`): genera su venta, del gerente, con el cliente, la reserva y los renglones unidos a los de la reserva, en efectivo o con Mercado Pago, y la fecha de finalización de la reserva es la de esa venta (D-1054). **El resto se anula**: la mitad cancelada entre 1 y 47 horas después de hecha, y la otra mitad vencida, a las 48 horas justas. Ninguna queda pendiente. Si un día no hay descuentos por plazo que se apliquen, se elige otro día del mes. |
| D-1097 | **Volver a cargar** (respuesta del autor 787, 21/11/2026). `poblar_ventas --limpiar` borra antes, sin tocar el inventario, los descuentos ni los clientes: los informes con sus archivos, el historial de descuentos, las ventas con sus renglones, las órdenes de pago, las reservas con sus renglones y la &quot;Liquidación de invierno&quot;. Sin `--limpiar`, si ya hay ventas o reservas, avisa que hay que usar `--limpiar` y no carga nada (para no duplicarlas). |
| D-1098 | **Cómo se prueba.** Pruebas de integración de los dos comandos sobre la base de prueba, con una parte del inventario (como D-757), los descuentos de ejemplo, los clientes y el gerente; se comparan las cantidades fijas y las reglas de cada venta, anulación y reserva. |
| D-1099 | **La limpieza y el repoblado de la base real** (respuesta del autor 789, 21/11/2026; como IMPL-144). Después de cerrar los comandos, con el permiso del autor: un respaldo; la limpieza con un script, ensayada antes sobre una copia de la base, que borra todo salvo el superusuario gerente, los roles Gerente y Empleado, los permisos y la fórmula de cálculo (también los pedidos, los proveedores, las consultas, los catálogos de precios y los informes, con sus archivos, y los clientes); y el repoblado con `poblar_inventario` (el catálogo nuevo del autor), `poblar_descuentos`, `poblar_roles`, `poblar_clientes` y `poblar_ventas`. |

---

## 3. Casos de prueba

### 1. Los clientes (D-1090)

#### CP-2003 — Cargar los clientes de ejemplo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2003)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cargar los clientes de ejemplo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el comando dé de alta los dos clientes con sus datos, sin mandar correos, y que ejecutarlo otra vez no los repita.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (comando con el modelo de clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1090</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los correos quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La base sin clientes.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar poblar_clientes.</td></tr><tr><td>2</td><td>Ejecutarlo otra vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: dos clientes activos: Maria Graciela Fernandez (DNI 41137975, emailplaceholder@gmail.com, 3764111222) y Ricardo Hernan Lovera (DNI 42365000, pruebasgama64@gmail.com, 3764333444); no se mandó ningún correo. Paso 2: siguen siendo dos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Las ventas (D-1091 a D-1094)

#### CP-2004 — Lo que necesita poblar_ventas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2004)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que necesita poblar_ventas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que sin gerente, sin productos o sin clientes el comando avise qué falta y no cargue nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (comando con los modelos de ventas, inventario, clientes y usuarios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1091</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Cada paso, con lo que se indica: paso 1, sin usuarios, con el inventario y los clientes; paso 2, con el gerente y los clientes, sin productos; paso 3, con el gerente y el inventario, sin clientes.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar poblar_ventas sin gerente.</td></tr><tr><td>2</td><td>Ejecutarlo sin productos.</td></tr><tr><td>3</td><td>Ejecutarlo sin clientes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada paso termina con un error que dice qué falta: &quot;No hay un usuario gerente activo.&quot;, &quot;No hay productos activos con precio: ejecute poblar_inventario.&quot; y &quot;No hay clientes activos: ejecute poblar_clientes.&quot;. No se cargó ninguna venta, reserva ni descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2005 — Las ventas cargadas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2005)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las ventas cargadas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la cantidad de ventas comunes de cada mes, sus fechas, sus renglones, sus importes con las cuentas del sistema, que todas sean del gerente, sin cliente, y que el stock no cambie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (comando con los modelos de ventas, descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1091, D-1092</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente Gabriela Gómez; poblar_inventario con 150 artículos, poblar_descuentos y poblar_clientes.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar poblar_ventas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las ventas sin reserva son 333: 50 por mes de mayo a octubre de 2026 y 33 del 01/11 al 20/11/2026. Todas de la gerente, sin cliente ni comentario, en efectivo o con Mercado Pago (los dos métodos aparecen), de lunes a sábado entre las 8:00 y las 19:59, con 1 a 5 renglones de productos distintos, cantidades de 1 a 10 (o de 0,5 a 5 kg, de a 0,5, si es fraccionado por peso) y el precio de venta del producto. El subtotal, el descuento y el total son la suma de sus renglones; la ganancia o la pérdida, el total menos el costo con el precio de compra actual. Los códigos siguen el orden de las fechas. El stock de los productos no cambió.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2006 — Los descuentos de las ventas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2006)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los descuentos de las ventas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un renglón lleve descuento solo si su producto está en un descuento por plazo que se aplica ese día, el de mayor porcentaje, y que cada uno tenga su entrada en el historial.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (comando con los modelos de ventas y descuentos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1093</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-2005.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar poblar_ventas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Hay renglones con descuento. En las ventas comunes, cada renglón con descuento tiene un descuento por plazo que contiene su producto y se aplicaba el día de la venta (contando la &quot;Liquidación de invierno&quot; como activa), con su porcentaje, y no había otro que se aplicara con más porcentaje; cada renglón sin descuento no tenía ninguno que se aplicara. Los renglones de las ventas de las reservas copian los de la reserva, con el descuento del día en que se hizo (CP-2009), aunque al confirmarla ya no se aplique (corregido al implementar). Ningún renglón tiene un descuento por expiración. El historial tiene una entrada por renglón con descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2007 — La liquidación de invierno

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2007)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La liquidación de invierno</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el descuento de la liquidación, que quede inactivo, y que las ventas que lo usan tengan un solo renglón y pérdida.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (comando con los modelos de ventas y descuentos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1094</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-2005.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar poblar_ventas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Existe el descuento por plazo &quot;Liquidación de invierno&quot;, del 60 %, del 01/08 al 15/08, inactivo, sin baja, con 30 productos empaquetados. Las ventas que lo usan son del 01/08 al 15/08/2026, tienen un solo renglón, de un producto de la liquidación, al 60 %, y tienen pérdida (sin ganancia). Hay entre 5 y 20 de esas ventas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. Las anulaciones y las reservas (D-1095, D-1096)

#### CP-2008 — Las ventas anuladas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2008)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las ventas anuladas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica cuántas ventas se anulan, cuándo, con qué razón y la pérdida por anulación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (comando con el modelo de ventas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1095, D-1053</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-2005.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar poblar_ventas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">17 ventas sin reserva están anuladas. Cada una: anulada después de la venta y no más de 10 días después, de lunes a sábado entre las 8:00 y las 19:59, no después del 20/11/2026 a las 19:59; con &quot;Devolución&quot;, &quot;Mercadería defectuosa&quot; u &quot;Otro&quot; (las tres aparecen), con la nota &quot;Anulada a pedido del cliente.&quot; solo con &quot;Otro&quot;; la pérdida por anulación es 0 con &quot;Devolución&quot; y, si no, total − ganancia + pérdida. Las ventas de las reservas no se anulan.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2009 — Las reservas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2009)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las reservas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica cuántas reservas hay por mes, de quién, con qué productos, las confirmadas con su venta y las anuladas, sin pendientes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (comando con los modelos de ventas, clientes y descuentos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1096, D-1054</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-2005.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar poblar_ventas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Por mes, de mayo a octubre, entre 10 y 20 reservas, y entre 7 y 13 del 01/11 al 20/11 (por su fecha de hechas). Todas de los dos clientes, de lunes a sábado entre las 8:00 y las 19:59, con 1 a 3 renglones de productos en un descuento por plazo que se aplicaba ese día, con ese descuento, y sus importes coherentes. Ninguna pendiente. Las confirmadas (entre el 70 % y el 90 %) tienen su venta: de la gerente, con el cliente y la reserva, con los renglones unidos a los de la reserva y los mismos importes, del mismo momento que la finalización, dentro de las 48 horas y no después del 20/11/2026 a las 19:59. Las anuladas terminaron como mucho 48 horas después de hechas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. Volver a cargar (D-1091, D-1097)

#### CP-2010 — Volver a cargar y la semilla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2010)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Volver a cargar y la semilla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que sin --limpiar no se dupliquen las ventas, que --limpiar borre lo cargado (también un informe y su archivo) sin tocar el inventario, los descuentos ni los clientes, y que la carga sea la misma cada vez.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (comando con los modelos de ventas, descuentos, clientes e informes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1091, D-1097</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los archivos se guardan en una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-2005, con poblar_ventas ya ejecutado y un informe generado del 01/10/2026 al 31/10/2026.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar poblar_ventas otra vez, sin --limpiar.</td></tr><tr><td>2</td><td>Ejecutar poblar_ventas --limpiar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: termina con el error &quot;Ya hay ventas o reservas cargadas: use --limpiar.&quot;; no cambió nada. Paso 2: no queda el informe ni su archivo; las ventas, las reservas, el historial y la &quot;Liquidación de invierno&quot; son otra vez los mismos que en la primera carga (los mismos códigos, fechas, clientes, estados e importes); los productos, sus stocks, los otros descuentos y los clientes no cambiaron.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| Los clientes de ejemplo (D-1090) | CP-2003 |
| Lo que necesita y carga poblar_ventas (D-1091) | CP-2004, CP-2005, CP-2010 |
| Las ventas (D-1092) | CP-2005 |
| Los descuentos de las ventas (D-1093) | CP-2006 |
| La liquidación de invierno (D-1094) | CP-2006, CP-2007 |
| Las ventas anuladas (D-1095) | CP-2008 |
| Las reservas (D-1096) | CP-2009 |
| Volver a cargar (D-1097) | CP-2010 |
| La limpieza y el repoblado de la base real (D-1099) | Sin caso: se ensaya sobre una copia de la base y se registra en el IMPL |

---

## 5. Cambios a realizar en la documentación del TF

Ninguno: los datos de ejemplo son para el desarrollo, no son del sistema.
