# Pruebas — Modelo del módulo de Ventas

| | |
|---|---|
| **Módulo** | Gestión de ventas (modelo) |
| **Alcance de esta versión** | Paso 0 del plan del módulo: las decisiones del autor sobre las contradicciones y los huecos de la documentación, y los cambios a realizar en el TF. Paso 1: el modelo (las cinco tablas, los códigos y la relación con el cliente), con las reglas que relacionan los importes entre sí, el formato de los códigos y las opciones controladas en la base (D-322 a D-327, revisión del 27/10/2026). Paso 2: armar y registrar la venta (D-330 a D-339; el reparto entre los descuentos, D-333, en el documento de descuentos). Paso 3: el historial de descuentos al registrar la venta (D-343 a D-345). Paso 4: anular la venta (D-346 a D-348). Paso 5: el punto de contacto con inventario (D-349, D-350). Paso 7: la clave de cobro (D-359). Paso 8: la orden de pago de Mercado Pago (D-366 a D-373). Paso 9: si el plazo de anulación sigue vigente (D-398). Paso 9b: el subtotal y el descuento total de la reserva (D-399). Paso 10a: cancelar la reserva (D-405). Paso 10b: la cancelación automática de las reservas y el correo al cliente (CU-126, CU-81 paso 5; D-494 a D-501). Paso 10c: confirmar una reserva con efectivo (CU-80; D-504 a D-508, D-512, D-513). Paso 2a del plan de informes: la fecha de anulación, la ganancia que se conserva al anular, la pérdida de la anulación y las fechas de la reserva (D-1052 a D-1054, D-1056 a D-1058). |
| **Código de pruebas** | `apps/ventas/tests/test_models.py` (paso 1), `apps/ventas/tests/test_registro.py` (pasos 2 a 4), `apps/ventas/tests/test_servicios.py` (pasos 5 y 8), `apps/ventas/tests/test_orden_pago.py` y `apps/ventas/tests/test_tareas.py` (paso 8), `apps/ventas/tests/test_reservas.py` (paso 10a), `apps/ventas/tests/conftest.py`; el reparto entre los descuentos, en `apps/descuentos/tests/test_servicios.py`; el paso 10b, `apps/ventas/tests/test_cancelacion_automatica.py`; el paso 10c, `apps/ventas/tests/test_confirmar_reserva.py` |
| **Documentos relacionados** | [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md), [Dependencias_externas_inventario.md](../../Inventario/pruebas/Dependencias_externas_inventario.md), [PRUEBAS_descuentos_modelos.md](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-558 y D-293 en adelante). El estado se completa después de ejecutar la prueba.

---

## 1. Estrategia

- **Qué se prueba (paso 1).** Lo propio del modelo (D-321): que cada tabla guarde sus datos; los datos obligatorios y los largos máximos; las opciones de los estados, las razones, los métodos de pago y los tipos; los valores válidos (D-317), los decimales de la cantidad (D-318) y la razón y las notas según el estado (D-319); que los importes de cada item y de la venta cuadren entre sí, y la ganancia y la pérdida (D-322 a D-325); las opciones también en la base (D-327); el formato (D-326) y la unicidad de los códigos y de la relación con la reserva; los borrados (D-320), y el código siguiente (D-315).
- **Cómo.** Pruebas unitarias del modelo sobre la base de prueba. "Validar" es la validación completa del modelo, que informa el error en el dato que corresponde. "Guardar sin validar" escribe directamente en la base, para verificar que las restricciones de la base rechacen el dato aunque la validación no se ejecute.
- **Cada regla, en la validación y en la base.** Cada valor inválido que rechaza la validación también se guarda sin validar, y la base debe rechazarlo; en lo posible, con los demás datos válidos, para que lo rechace la regla que se prueba y no otra. Los valores válidos límite también se guardan sin validar, y la base debe aceptarlos. Cuando una regla relaciona varios datos, se verifica que la validación informe el error solo en el dato que corresponde.
- **Los dos items.** El item de la venta y el de la reserva son clases separadas con las mismas reglas: las pruebas de esas reglas (sección 5) se ejecutan dos veces, una con cada item.
- **Lo que abarca varias filas** (que el subtotal de la venta sea la suma de sus items, que el historial copie los datos del item) no se puede controlar con una restricción de una fila: se prueba en el paso 2, con el registro de la venta.
- **Datos.** Los clientes de prueba se crean directamente en la base: el módulo de clientes no tiene operaciones todavía (D-314). Los productos y los descuentos se crean con las operaciones de inventario y de descuentos.
- **Qué se prueba (paso 2).** Armar la venta (D-331): los items con la copia de los datos, el reparto entre los descuentos y los importes, y cada control de lo cargado; registrarla (D-332): la venta, sus items, el stock, los lotes, la ganancia o la pérdida y la reposición; que al confirmar se compare todo con lo mostrado (D-334); los lotes vencidos (D-336), y dos registros simultáneos (D-338). Las fechas y las horas se pasan como dato, como en descuentos. La reposición automática es la frontera con pedidos y se simula (D-43); los descuentos y los lotes se ejecutan con los módulos reales. El reparto entre los descuentos (D-333) se prueba en el documento de descuentos (CP-593 a CP-604).
- **Registros simultáneos.** Se ejecutan con dos conexiones a la base: la segunda corre en otro hilo y se verifica que espere mientras la primera no terminó su transacción.
- **Qué se prueba (paso 3).** El registro del historial de descuentos al registrar la venta (D-343): una entrada por cada item con descuento, con la copia de sus datos y la fecha y hora de la venta, y que una falla deshaga la venta. Se prueba a través de `Venta.registrar`, que es quien lo usa; la falla del registro del historial se simula.
- **Qué se prueba (paso 4).** Anular la venta (D-346): la ganancia y la pérdida según la razón, el plazo de 30 días hábiles con sus límites, la razón y las notas, que no se anule dos veces y que no cambie nada más; y dos anulaciones simultáneas (D-347), con dos conexiones a la base, como los registros simultáneos.
- **Qué se prueba (paso 5).** El punto de contacto que ventas le ofrece a inventario: si un producto está en una reserva pendiente (D-349). Las reservas se crean directamente en la base. La integración con la baja del producto es CP-108, en el documento de inventario.
- **Qué se prueba (paso 7).** La clave de cobro (D-359): que se guarde, que una clave repetida no registre otra venta y que dos registros simultáneos con la misma clave dejen una sola venta. La pantalla del registro está en el documento de pantallas.
- **Qué se prueba (paso 8).** La orden de pago (D-366 a D-373): crearla apartando el stock y los lotes, aprobarla registrando la venta con lo cobrado, rechazarla, cancelarla y vencerla devolviendo el stock y los lotes, el límite del plazo, que las operaciones venzan primero las órdenes pasadas de plazo, la tarea programada, el punto de contacto y las operaciones simultáneas. La hora se pasa como dato (congelada en las pruebas). La reposición automática se simula (D-43); los descuentos, los lotes e inventario se ejecutan con los módulos reales. La pantalla, el webhook y la simulación están en el documento de pantallas.
- **Qué se prueba (paso 9).** Si el plazo de anulación de una venta sigue vigente (D-398), con los límites del plazo de CP-648. La ventana de la anulación está en el documento de pantallas.
- **Qué se prueba (paso 9b).** El subtotal y el descuento total de la reserva (D-399): que sean obligatorios y no negativos y que el total sea el subtotal menos el descuento, en la validación y en la base. La pestaña de reservas está en el documento de pantallas.
- **Qué se prueba (paso 10a).** Cancelar la reserva (D-405): que quede &quot;Anulada&quot;, que no cambie nada más (los items, los importes, el stock, los lotes) y que sus productos dejen de contar como reservados; que una reserva anulada o confirmada no se cancele; que la reserva en memoria quede como la de la base; y dos cancelaciones simultáneas, con dos conexiones a la base, como las anulaciones simultáneas. Las reservas se crean directamente en la base (D-314). La ventana de la cancelación está en el documento de pantallas.
- **Qué se prueba (paso 2a del plan de informes).** Las reglas de la fecha y la pérdida de la anulación (D-1052, D-1053) y de la fecha de finalización de la reserva (D-1054), en la validación y en la base; que anular conserve la ganancia y la pérdida y guarde la fecha y la pérdida de la anulación (los casos de anular, adaptados); que confirmar y cancelar una reserva, a mano o sola, guarden su fecha de finalización (los casos de confirmar y cancelar, ampliados); la migración de los datos que ya existen (D-1057), con el ejecutor de migraciones, como CP-1332 en roles. La hora se fija con el reloj (D-1058).
- **Qué no entra.** Las pantallas.

---

## 2. Decisiones del autor

Respuestas del autor del 26/10/2026, en el paso 0 del plan del módulo.

| D | Decisión |
|---|---|
| D-293 | **Nombres del modelo relacional.** Clases `Venta`, `ItemVenta`, `Reserva`, `ItemReserva` y `HistorialDescuento`, con los atributos del modelo relacional salvo lo que cambian las decisiones siguientes. Las cinco tablas se crean en el paso 1, aunque la funcionalidad de las reservas se implemente después. La migración anterior de la app (`0001`, nunca aplicada) se reemplaza. |
| D-294 | **Cliente opcional.** `Venta.id_cliente` admite nulo: asociar un cliente a la venta es opcional (RF-12), y el modelo relacional lo tiene como obligatorio por error. La selección del cliente en la venta se agrega con el módulo de clientes. |
| D-295 | **Razón de la anulación:** "Devolución", "Mercadería defectuosa" u "Otro", como en CU-77 y RF-13. El modelo relacional y el DSD de CO-88 dicen "Reembolso" por error. |
| D-296 | **Nombre del producto copiado:** hasta 100 caracteres, como el nombre del producto (el modelo relacional admite 50 en `ItemVenta` e `ItemReserva`). |
| D-297 | **Fecha y hora en un solo atributo.** `Venta` y `Reserva` guardan `fecha_hora` (fecha y hora juntas), en lugar de `fecha` y `hora` por separado. **Cambiado por D-1054 (21/11/2026):** en `Reserva`, `fecha_hora` pasa a llamarse `fecha_hora_reservado`. |
| D-298 | **Historial de descuentos** (CU-100). Se registra una entrada por cada item de la venta (`ItemVenta`) al que se le aplicó un descuento, con `id_descuento`, `id_venta`, `nombre_descuento`, `fecha_hora_registro` y `tipo_descuento`, más cuatro atributos nuevos: `nombre_producto`, `cod_producto`, `porcentaje_desc` y `cant_vendida`. Copia los datos del producto (no tiene relación con él), como `ItemVenta`. Se registra en la misma transacción que la venta y no se anuncia aparte: alcanza con el anuncio de la venta. |
| D-299 | **La reserva no tiene ganancia ni pérdida**: no cobra nada hasta confirmarse, y la ganancia se calcula en la venta que genera. Se quitan `ganancia` y `perdida` de `Reserva`. |
| D-300 | **Códigos.** Correlativos con prefijo y ocho dígitos: `VTA-00000001` para las ventas y `RVA-00000001` para las reservas. |
| D-301 | **Importes.** En cada item: `sub_total` = precio unitario × cantidad; `descuento_monto` = `sub_total` × porcentaje / 100; `precio_total` = `sub_total` − `descuento_monto`. En la venta: `subtotal` = suma de los `sub_total` de los items; `descuento_total` = suma de los `descuento_monto`; `precio_total` = `subtotal` − `descuento_total`. `subtotal` y `descuento_total` son atributos nuevos de `Venta`. Los importes se redondean a dos decimales, hacia arriba en el medio, como en inventario. |
| D-302 | **Ganancia de la venta** (CU-76 paso 13): total cobrado − precio de compra de la mercadería vendida. El precio de compra de un item es precio de compra × cantidad en un empaquetado, y precio de compra del paquete ÷ contenido del paquete (`cant_paquete`) × cantidad en un fraccionado. Si el precio de compra es 0, el costo es 0. Si la ganancia da negativa, queda en 0 y la diferencia se registra como pérdida. |
| D-303 | **Reparto de las unidades entre los descuentos.** Siempre se aplica el descuento de mayor porcentaje. Un descuento por expiración alcanza solo a las unidades de los lotes que vencen en tantos días como la anticipación o menos; las de lotes ya vencidos o fuera de esa ventana no lo reciben. Si un producto tiene unidades con descuentos distintos, la venta lo carga en items separados, cada uno con su descuento (o sin descuento), empezando por el de mayor porcentaje; como un producto tiene un solo descuento por expiración, quedan como mucho dos items. Cada vez que se agrega, se quita o se cambia la cantidad de un producto, el sistema vuelve a repartir el total de ese producto: al quitar el item con el descuento por expiración, las unidades que quedan reciben el mayor descuento que les corresponda. Al registrar la venta, los lotes se descuentan desde el que vence primero. Ejemplo (anticipación de 5 días, 30 %): lote A de 6 unidades que vence en 3 días y lote B de 10 que vence en 40; se venden 10: 6 con el 30 % y 4 sin descuento (o con el mejor plazo vigente). Si el lote B venciera en 4 días, las 10 tendrían el 30 %. En los dos casos se elimina el lote A y se descuentan 4 unidades del lote B. La función de descuentos que calcula el reparto se define en el paso 2. |
| D-304 | **Plazo para anular** (CU-77): hasta el día hábil número 30 inclusive, contando desde el día siguiente a la venta. Son hábiles los días de lunes a sábado; en esta versión no se consideran los feriados. Solo se anula una venta "Exitosa". |
| D-305 | **Ganancia y pérdida al anular.** Con "Devolución", la ganancia y la pérdida quedan en 0: la mercadería vuelve y se devuelve el dinero. Con "Mercadería defectuosa" u "Otro", la ganancia queda en 0 y la pérdida pasa a ser el costo de la mercadería, que se calcula como total − ganancia + pérdida anterior; ese valor reemplaza a la pérdida anterior, no se le suma. Ejemplo: total 900, costo 700, ganancia 200 → pérdida 700; total 600, costo 700, ganancia 0, pérdida 100 → pérdida 700. **Cambiado por D-1053 (21/11/2026):** al anular, la ganancia y la pérdida de la venta quedan como estaban; lo que acá se describe pasa a la pérdida de la anulación (`perdida_anulacion`). |
| D-306 | **Las unidades de una venta anulada no vuelven al stock**, con ninguna razón. |
| D-307 | **Las notas de la anulación son opcionales** (CU-77 y RF-13), aunque el DSD de CO-88 da un error si están vacías. |
| D-308 | **Control del stock y de los precios.** El stock se controla al cargar cada producto (DSD de CO-84) y otra vez al confirmar (CU-76, 8a). Al confirmar, la venta se registra en una sola transacción que bloquea los productos (`select_for_update`) y vuelve a leer en esa misma lectura los precios, los descuentos y los lotes. Si el stock no alcanza o el total de la venta cambió, no se registra nada y se le muestra al usuario la venta recalculada para que la confirme de nuevo. |
| D-309 | **Cuándo se guarda la venta.** La venta se arma al elegir el método de pago y confirmar la carga, pero solo se guarda en la base cuando se confirma el pago. Si se cancela el pago y se vuelve a la carga, la venta armada se descarta. Por eso una venta solo tiene dos estados: "Exitosa" y "Anulada". Cómo se espera la confirmación de Mercado Pago se decide en el paso 8. |
| D-310 | **Productos que se pueden vender:** activos (no dados de baja) y con stock. La cantidad admite hasta dos decimales solo si el producto es fraccionado y se mide por peso; en cualquier otro caso es entera (D-318). |
| D-311 | **Estados de la reserva:** "Pendiente", "Confirmada" y "Anulada". Una reserva confirmada queda "Confirmada" (no "Exitosa", como dicen CU-80, CO-92 y RNF-09) y una cancelada queda "Anulada" (no "cancelada", como dice CU-81). El enum `estado_venta_reserva` del modelo relacional se separa en dos: el de la venta y el de la reserva. |
| D-312 | **(Deja de valer: D-928, 17/11/2026.)** **Una reserva pendiente no aparta unidades.** "Sus unidades reservadas" (CU-80, secuencia alternativa 4) es una forma de hablar: el stock se controla al confirmar la reserva. |
| D-313 | **Reservas en este módulo.** Las reservas (lista, confirmar y cancelar) se implementan en ventas; sus items se reparten entre los descuentos como los de la venta (D-303). Quedan para el módulo de clientes el alta de una reserva a partir del correo del cliente (CU-79, CU-113, RNF-09), la selección del cliente en la venta y el aviso al cliente al cancelar una reserva (CU-81 paso 5). |
| D-314 | **App de clientes** (respuestas del autor, 26/10/2026, paso 1). Se crea la app `clientes`, activada, sin URL, pantallas ni admin, con la clase `Cliente` y todas las columnas del modelo relacional (`nombre_cliente` y `apellido_cliente` de 50 caracteres, `dni_cliente` de 15 y único, `correo_cliente` de 100, `telefono_cliente` de 20 y único, y `baja`), para que la venta y la reserva apunten a ella desde el principio. El cliente es opcional en la venta (D-294) y obligatorio en la reserva. Las pruebas propias de `Cliente` quedan para el módulo de clientes. |
| D-315 | **Código siguiente.** Una sola función, en `apps/ventas/models.py`, recibe la tabla (venta o reserva) y su prefijo, toma el código más alto que existe (no el de la venta más reciente por fecha) y le suma 1; si no hay ninguno, devuelve el primero (`VTA-00000001`, `RVA-00000001`). Se llama dentro de la transacción del registro y, antes de leer el código más alto, toma un bloqueo de PostgreSQL identificado por un número que se obtiene del prefijo (`pg_advisory_xact_lock`): un registro simultáneo que pide el mismo bloqueo espera a que termine la transacción del primero, y el bloqueo se libera solo al terminar la transacción. A diferencia de bloquear la fila del código más alto, funciona también cuando todavía no hay ventas o reservas; ventas y reservas usan bloqueos distintos y no se esperan entre sí (respuesta del autor, 26/10/2026). La unicidad del código es el respaldo: si igual se repitiera, la base rechaza el segundo y no se registra nada. La espera entre dos registros simultáneos se prueba en el paso 2. |
| D-316 | **Item sin descuento:** sin descuento asociado, con `porcentaje_desc` 0 y `descuento_monto` 0,00. Esos dos atributos no admiten nulo, aunque el modelo relacional los deja opcionales. |
| D-317 | **Valores válidos**, controlados en la validación del modelo y en la base: los importes (`precio_unit`, `sub_total`, `descuento_monto`, `precio_total`, `subtotal`, `descuento_total`, `ganancia`, `perdida`), 0 o más; `cantidad` y `cant_vendida`, mayores a 0; `porcentaje_desc`, de 0 a 99 en los items (0, sin descuento) y de 1 a 99 en el historial (solo se registran los items con descuento). |
| D-318 | **Decimales de la cantidad.** La columna admite dos decimales, pero el item (de la venta o de la reserva) controla con su producto que la cantidad tenga decimales solo si el producto es fraccionado y se mide por peso; en cualquier otro caso es entera (un empaquetado por peso se vende en paquetes enteros, D-20). `cant_vendida` del historial copia la cantidad del item. Modifica D-310. |
| D-319 | **Razón, notas y comentario.** La razón de anulación existe solo si la venta está "Anulada", y en ese caso es obligatoria. Las notas de anulación son opcionales y solo pueden estar en una venta "Anulada". El comentario de la venta es opcional en cualquier estado. La razón y las notas se controlan en la validación del modelo y en la base. |
| D-320 | **Borrados.** Los productos, los usuarios, los clientes y los descuentos no se borran (tienen baja lógica): la venta, la reserva, sus items y el historial impiden borrarlos (`PROTECT`). Tampoco se puede borrar una reserva que generó una venta, el item de reserva de un item de venta, ni la venta de una entrada del historial. Los items se borran con su venta o su reserva. |
| D-321 | **Alcance del paso 1:** lo propio del modelo (sección 1). Registrar y anular se prueban en los pasos 2 y 4. |
| D-322 | **Los importes del item cuadran** (respuestas del autor, 27/10/2026, revisión del paso 1). En el item de la venta y en el de la reserva: `sub_total` = precio unitario × cantidad y `descuento_monto` = `sub_total` × porcentaje / 100, los dos redondeados a dos decimales hacia arriba en el medio (12,625 → 12,63), y `precio_total` = `sub_total` − `descuento_monto` (D-301). Se controla en la validación, que informa el error en el subtotal, en el monto o en el precio total, y en la base. Impide guardar un item con cuentas imposibles si el registro de la venta tuviera un error. |
| D-323 | **Descuento y porcentaje del item** (27/10/2026). Un item sin descuento tiene porcentaje 0 (y, por D-322, monto 0,00); uno con descuento tiene porcentaje de 1 a 99. Se controla en la validación, que informa el error en el porcentaje, y en la base. Completa D-316 y D-317. |
| D-324 | **Total de la venta** (27/10/2026): `precio_total` = `subtotal` − `descuento_total` (D-301), en la validación (error en el precio total) y en la base. Que el subtotal y el descuento total sean la suma de los items abarca varias filas y se prueba en el paso 2. |
| D-325 | **Ganancia y pérdida** (27/10/2026). Una venta no tiene ganancia y pérdida mayores a 0 a la vez (D-302: una de las dos es 0); una venta anulada tiene ganancia 0, y una anulada por "Devolución" tiene también pérdida 0 (D-305). En la validación (error en la pérdida o en la ganancia) y en la base. **Cambiado por D-1053 (21/11/2026):** una venta anulada conserva su ganancia y su pérdida; la regla de la devolución pasa a la pérdida de la anulación. |
| D-326 | **Formato de los códigos** (27/10/2026): `cod_venta` es "VTA-" y ocho dígitos, y `cod_reserva` "RVA-" y ocho dígitos, sin nada antes ni después (ni espacios ni saltos de línea) (D-300). En la validación y en la base; las columnas siguen admitiendo 30 caracteres, como en el modelo relacional. Además de ordenar los datos, protege el código siguiente (D-315), que lee el número del código más alto: un código mal formado impediría registrar más ventas. |
| D-327 | **Opciones en la base** (27/10/2026). Django guarda los atributos con opciones como texto común, no como el enum del modelo relacional, y las opciones solo se controlaban en la validación: guardando sin validar, la base aceptaba cualquier texto. Cada atributo con opciones tiene además una restricción en la base que admite solo sus opciones: `metodo_de_pago`, `estado` y `razon_anulacion` (o vacía, que se controla según el estado por D-319) de la venta, `estado` de la reserva, `tipo_producto` de los dos items y `tipo_descuento` del historial. Lo mismo se aplica después a inventario y descuentos, como corrección aparte; usuarios, cuando se implemente ese módulo. |

Respuestas del autor del 27/10/2026, en el paso 2 del plan del módulo. D-333 está en [PRUEBAS_descuentos_modelos.md](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md).

| D | Decisión |
|---|---|
| D-330 | **Código anterior** (respuestas del autor, 27/10/2026, paso 2). Se borran las funciones `mejor_descuento`, `descontar_de_lotes` y `limpiar_descuentos_de` de `apps/descuentos/servicios.py`, que no funcionan con el modelo actual, y el código anterior de ventas que las usa (`views.py`, `urls.py` y sus plantillas), que no está conectado. Se conserva `apps/ventas/servicios.py`, que usa inventario. Lo que se implementa sale solo de la documentación y de las decisiones del autor, nunca del código anterior. |
| D-331 | **Armar la venta** (CU-76 pasos 2 a 5, CO-84). `Venta.armar(cargas, fecha)` recibe lo cargado como pares (código del producto, cantidad), en el orden de carga, y la fecha (por defecto, hoy). Un código cargado más de una vez suma sus cantidades en el lugar de la primera carga. No guarda nada. Primero elimina los lotes vencidos de los productos cargados (D-336). Después controla cada producto: que el código corresponda a un producto activo, que tenga precio de venta (D-335), que la cantidad sea mayor a 0 y válida para el producto (D-318) y que no supere el stock; si la lista está vacía, informa el error en los productos. Informa todos los errores juntos, cada uno en el código de su producto; el de stock informa las unidades existentes. Si no hay errores, reparte las unidades de cada producto entre los descuentos (D-303, D-333) y calcula los importes (D-301). Devuelve la venta, sin guardar, con su subtotal, su descuento total y su total, y la lista de sus items, sin guardar, con la copia de los datos del producto: en el orden de carga y, dentro de un producto, primero el de mayor porcentaje. El precio unitario es el precio de venta del producto. La pantalla (paso 7) la llama cada vez que cambia lo cargado. |
| D-332 | **Registrar la venta** (CU-76 pasos 8 a 13, CO-85, CO-86). `Venta.registrar(usuario, items, metodo_de_pago, comentario, fecha_hora)` recibe el cajero, los items que se le mostraron (los que devolvió `armar`), el método de pago, el comentario y la fecha y hora (por defecto, el momento actual). Controla que el método de pago sea una de sus opciones y que el comentario tenga hasta 200 caracteres; un comentario vacío se guarda nulo. En una sola transacción: bloquea los productos (`select_for_update`), vuelve a armar la venta con las cantidades de cada producto de los items mostrados y con lo que está en la base en ese momento, y la compara con la mostrada (D-334). Si coinciden, guarda la venta "Exitosa", sin cliente (D-313), con el código siguiente (D-315), y sus items; descuenta el stock de cada producto (inventario descuenta los lotes desde el que vence primero e inicia la reposición si el stock queda bajo el umbral, D-41), y calcula la ganancia o la pérdida (D-302, D-337). Si algo falla, no queda nada registrado ni modificado. Devuelve la venta registrada. El historial de descuentos se agrega en el paso 3. |
| D-334 | **Qué se compara al confirmar** (completa D-308). La venta se vuelve a armar y se compara entera con la mostrada: los mismos items, en el mismo orden, cada uno con el mismo producto, la misma copia de sus datos (nombre, código y tipo), descuento, cantidad, precio unitario, porcentaje, subtotal, monto y total: así la venta refleja el producto tal como se le mostró al cliente. Al volver a armarla se repiten todos los controles: que cada producto siga activo y con precio, que la cantidad sea válida y que haya stock. Si un control falla, se informa ese error; si la venta cambió, se rechaza con un error de validación con el código `venta_cambiada` (sin una clase de error nueva), y la pantalla vuelve a armarla para mostrarla. En los dos casos no se registra nada. La ganancia no se compara: el usuario no la ve. |
| D-335 | **Producto sin precio de venta.** Un producto con precio de venta 0 (sin precio de compra) se rechaza al cargarlo en la venta, con el error "El producto no tiene precio de venta.". |
| D-336 | **Lotes vencidos.** Si la tarea diaria no corrió (el sistema estaba apagado a las 00:00 o la tarea falló), puede haber lotes vencidos sin eliminar. Armar y registrar la venta eliminan primero los lotes vencidos de los productos cargados, con la misma operación que la tarea diaria: sus unidades salen del stock y no se venden. Al registrar, si la venta se rechaza, esa eliminación se deshace con todo lo demás; la hace de nuevo el siguiente armado. |
| D-337 | **Redondeo del costo.** El precio de compra de la mercadería vendida (D-302) se suma sin redondear cada item y se redondea una sola vez, al final, a dos decimales, hacia arriba en el medio. Se usa el precio de compra del momento del registro. |
| D-338 | **Registros simultáneos** (completa D-315). Se prueban dos casos con dos conexiones a la base: dos ventas al mismo tiempo, donde la segunda espera y toma el código siguiente, y dos ventas de la última unidad de un producto, donde la segunda espera y se rechaza por falta de stock. |
| D-339 | **Sin controles repetidos al registrar** (respuesta del autor, 28/10/2026, después de la verificación por mutación 3). `registrar` no repite los controles del método de pago y del largo del comentario: los hace la validación del modelo de la venta antes de guardarla, que informa el error en el mismo dato, y la transacción deshace todo. Se agrega CP-628 para el redondeo hacia arriba en el medio de los importes del item, que ningún caso ejercitaba (sus cuentas daban justas en centavos). |
| D-343 | **Registrar el historial de descuentos** (CU-100; respuestas del autor, 28/10/2026; completa D-298). La operación es del historial: `HistorialDescuento.registrar_entrada_desc(venta, items)`, un método de clase que recibe la venta registrada y sus items y registra una entrada por cada item con descuento, con la copia de sus datos (D-298). La fecha y hora de registro es la de la venta. `Venta.registrar` la llama después de guardar los items, en la misma transacción: si falla, la venta no se registra. La entrada no tiene relación con su item (como en el modelo relacional): que coincida con él lo garantiza `registrar`, que es el único que la llama. |
| D-344 | **El historial no depende de la anulación** (respuesta del autor, 28/10/2026). El historial registra cuándo se aplicó un descuento y con qué datos: si después se anula la venta, sus entradas quedan como están. |
| D-345 | **Un descuento renombrado antes de confirmar** (respuesta del autor, 28/10/2026, después de la verificación por mutación 5). El nombre del descuento no forma parte de lo que se compara al confirmar (D-334): si cambia entre que se arma y se registra la venta, la venta se registra igual y la entrada del historial guarda el último nombre que tenía el descuento. |
| D-346 | **Anular la venta** (CU-77, CO-87, CO-88; respuestas del autor, 28/10/2026). `venta.anular(razon_anulacion, notas_anulacion, fecha)` recibe la razón, las notas (vacías se guardan nulas) y el día de la anulación (por defecto, hoy), y devuelve la venta anulada. El plazo (D-304) se cuenta desde la fecha local de la venta. Si el plazo venció, informa el error general El plazo de anulación se encuentra vencido.; si la venta ya está anulada, La venta ya está anulada. La razón y las notas informan el error en su dato. Deja la venta &quot;Anulada&quot; con la ganancia y la pérdida de D-305; no cambia el stock (D-306), los lotes, los items ni el historial (D-344). Si algo falla, la venta no cambia. **Completado por D-1052 y D-1053 (21/11/2026):** al anular se guarda la fecha y hora de la anulación y la pérdida de la anulación; la ganancia y la pérdida no cambian. |
| D-347 | **La anulación bloquea la venta** (respuesta del autor, 28/10/2026). En una sola transacción, `anular` bloquea la venta (`select_for_update`), la vuelve a leer de la base y recién entonces controla que siga &quot;Exitosa&quot; y calcula la pérdida con sus importes guardados. Si dos usuarios anulan la misma venta a la vez, la segunda espera y se rechaza; sin el bloqueo, la segunda pisaría la razón de la primera. |
| D-348 | **Sin el usuario que anula** (respuesta del autor, 28/10/2026). La venta no guarda quién la anuló: lo registra la auditoría, como en el historial de productos (D-282). |
| D-349 | **Producto en una reserva pendiente** (DEP-03; respuestas del autor, 28/10/2026). `producto_en_reserva_pendiente(producto)`, en `apps/ventas/servicios.py`, devuelve verdadero si una reserva &quot;Pendiente&quot; tiene un item de ese producto; las reservas &quot;Confirmada&quot; y &quot;Anulada&quot; no cuentan. El paquete y su fraccionado se consultan por separado: inventario ya pregunta por los dos. Importa el modelo dentro de la función, como los servicios de descuentos, porque inventario importa este archivo y el modelo de ventas importa el de inventario. Cuando exista la operación que crea reservas (módulo de clientes), hay que evitar que una reserva se cree mientras se da de baja su producto (la baja controla y después da de baja, sin bloquear). |
| D-350 | **Sin el punto de contacto &quot;el descuento participó en ventas&quot;** (CO-100, CU-93; respuesta del autor, 28/10/2026). Servía para impedir dar de baja un descuento que participó en ventas, y la baja se permite siempre (D-163): ningún módulo lo necesita y no se implementa. Si una pantalla necesitara saberlo, lo dice el historial de descuentos. |
| D-359 | **Clave de cobro** (decisión del autor, 28/10/2026; cambia el modelo relacional). La venta tiene el atributo `clave_cobro`: un identificador aleatorio (UUID), obligatorio y único en la base. Es la clave de idempotencia del cobro: la pantalla la genera al mostrar la confirmación del cobro y la envía al registrar. `Venta.registrar(…, clave_cobro=None)` la guarda; si no la recibe (ventas que no vienen de esa pantalla), genera una nueva. Si ya hay una venta con esa clave, no registra otra: devuelve esa venta, sin descontar de nuevo el stock, los lotes ni el historial. Dos registros simultáneos con la misma clave traen los mismos productos: el segundo espera el bloqueo de los productos y después encuentra la venta; la unicidad en la base es la última barrera. Evita registrar dos veces el mismo cobro por un doble clic. |

Respuestas del autor del 28/10/2026, en el paso 8 del plan del módulo (Mercado Pago con la pasarela simulada). D-374 está en [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md) y D-375 en [PRUEBAS_descuentos_modelos.md](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md).

| D | Decisión |
|---|---|
| D-366 | **Orden de pago** (decisiones del autor, 28/10/2026, paso 8). Mientras se espera la confirmación de Mercado Pago, lo que se cobra se guarda en la tabla `OrdenPago`, **temporal y fuera del modelo relacional**: sirve para la pasarela simulada, y en el paso 12 (Mercado Pago real) se revisa si queda (lo más probable, porque guarda los lotes apartados y el estado) y entonces se agrega al modelo relacional. Datos: `clave_cobro` (UUID único; es la clave de cobro de la venta que genera, D-359), el cajero (`PROTECT`), `estado` (&quot;Pendiente&quot;, &quot;Aprobada&quot;, &quot;Rechazada&quot;, &quot;Vencida&quot; o &quot;Cancelada&quot;), el comentario (hasta 200, vacío nulo), lo cargado (JSON: pares código, cantidad), los items (JSON: los datos de cada item de `armar`, los mismos que compara `registrar`), los lotes apartados (JSON: por producto, pares fecha de vencimiento, cantidad), `precio_total`, `fecha_hora_creacion`, `fecha_hora_vencimiento` y la venta generada (uno a uno, `PROTECT`, nula salvo en una orden &quot;Aprobada&quot;, que la tiene siempre). Los estados, la unicidad de la clave, la venta según el estado y el total de 0 o más se controlan en la validación y en la base. |
| D-367 | **Crear la orden** (CU-76 secuencia alternativa 6; DSS `confirmarPago(precio_total)`). `OrdenPago.crear(usuario, cargas, comentario)` primero vence las órdenes pasadas de plazo (D-371) y después, en una sola transacción: bloquea los productos (`select_for_update`, en el orden de su clave, como `registrar`), arma la venta con `Venta.armar` (con todos sus controles; si falla, informa esos errores), **aparta el stock**: lo descuenta de cada producto y, si tiene descuento por expiración, de sus lotes desde el que vence primero, guardando qué descontó de cada lote; y guarda la orden &quot;Pendiente&quot; con los items y el total armados, que vence a los 5 minutos de crearse. Si el stock queda bajo el umbral, se inicia la reposición automática, como en una venta, aunque después la orden no se apruebe (respuesta del autor). No registra la venta, ni el historial, ni se anuncia. Si algo falla, no queda nada guardado ni apartado. Devuelve la orden. |
| D-368 | **Aprobar la orden** (CU-76 secuencia alternativa 6; RF-12; RNF-17). `orden.aprobar()` bloquea la orden y la vuelve a leer. Si no está &quot;Pendiente&quot;, la rechaza con el error La orden de pago ya no está pendiente. (código `orden_no_pendiente`) y no cambia nada. Si su plazo terminó (la hora actual es igual o posterior al vencimiento), la vence como `terminar` (devuelve el stock) y la rechaza con El pago no se confirmó dentro del plazo. (código `orden_vencida`). Si no, registra la venta con `Venta.guardar_venta` (D-369) con **los items de la orden, tal como se cobraron**: sin volver a armarla ni compararla, aunque hayan cambiado los precios o los descuentos (respuesta del autor), y **sin descontar el stock, que ya se apartó**. La venta queda en Mercado Pago, con el comentario y la clave de cobro de la orden, la fecha y hora de la aprobación y el cajero que creó la orden. La orden queda &quot;Aprobada&quot; con su venta. Si algo falla, la orden sigue &quot;Pendiente&quot; y no se registra nada. Devuelve la venta. |
| D-369 | **Guardar la venta** (respuesta del autor, 28/10/2026). La parte de `Venta.registrar` que guarda la venta pasa a `Venta.guardar_venta(usuario, items, metodo_de_pago, comentario, fecha_hora, clave_cobro)`: calcula la ganancia o la pérdida con el precio de compra del momento (D-302, D-337), guarda la venta &quot;Exitosa&quot; con el código siguiente y sus items, y registra el historial de descuentos (D-343). No bloquea, no compara y no descuenta el stock. La usan `registrar` (después de comparar, y antes de descontar el stock) y `OrdenPago.aprobar`. `registrar` no cambia su comportamiento (D-332, D-334, D-359). |
| D-370 | **Rechazar, cancelar o vencer** (CU-76 excepción 10; RNF-17). `orden.terminar(estado)` recibe &quot;Rechazada&quot;, &quot;Cancelada&quot; o &quot;Vencida&quot; (otro estado es un error). En una sola transacción bloquea la orden y la vuelve a leer: si no está &quot;Pendiente&quot;, la rechaza con `orden_no_pendiente` y no cambia nada. Si no, bloquea sus productos (en el orden de su clave), **les devuelve el stock apartado** y devuelve a los lotes lo que se descontó de cada uno con la función de descuentos (D-375), y deja la orden en el estado recibido. No se anuncia. |
| D-371 | **Vencimiento** (RNF-17; respuestas del autor, 28/10/2026). El plazo es de 5 minutos y se configura (`MERCADOPAGO_PLAZO_MINUTOS`), porque RNF-17 habla del tiempo de espera configurado. `OrdenPago.vencer_pendientes()` vence con `terminar` cada orden &quot;Pendiente&quot; cuyo vencimiento llegó. **Nunca espera:** si una orden o alguno de sus productos está bloqueado por otra operación en curso, la saltea y la vence la llamada siguiente; así no puede trabar a la operación que la llama. **El sistema no depende de Celery para estar correcto** (como los lotes vencidos, D-336): antes de usar el stock, vencen primero las órdenes pasadas de plazo `Venta.armar` (y con él la ventana del registro y `registrar`), `OrdenPago.crear`, `fraccionar`, la baja del producto, la carga de lotes, la pantalla de inventario y la consulta del estado del cobro. Además, la tarea `vencer_ordenes_de_pago` (Celery Beat, cada minuto) las vence aunque nadie use el sistema; no muestra nada ni se anuncia, y si una orden falla, lo registra en el log y sigue con las demás. |
| D-372 | **Puntos de contacto con inventario y descuentos** (respuestas del autor, 28/10/2026). En `apps/ventas/servicios.py`: `producto_en_cobro_pendiente(producto)` devuelve verdadero si una orden &quot;Pendiente&quot; tiene un item de ese producto (el paquete y su fraccionado se consultan por separado, como D-349), y `vencer_cobros_pendientes()` vence las órdenes pasadas de plazo (D-371). Importan el modelo dentro de la función, como `producto_en_reserva_pendiente`. |
| D-373 | **Operaciones simultáneas del cobro.** Se prueban con dos conexiones a la base: dos órdenes de la última unidad (la segunda espera y se rechaza por falta de stock), una orden y una venta en efectivo del mismo producto, dos aprobaciones de la misma orden (Mercado Pago reenvía el aviso: la segunda espera y se rechaza, y hay una sola venta) y una aprobación y una cancelación de la misma orden (gana la primera: si se aprobó, no se cancela; si se canceló, no se registra la venta y el stock vuelve una sola vez). |

Respuesta del autor del 04/11/2026, en el paso 9 del plan del módulo (anular una venta desde la pantalla).

| D | Decisión |
|---|---|
| D-398 | **Si el plazo de anulación sigue vigente** (CU-77, CO-87; pedido del autor, 04/11/2026). `venta.plazo_anulacion_vigente(fecha=None)` devuelve verdadero si en ese día (por defecto, hoy) la venta todavía está dentro del plazo de D-304, contado desde su fecha local, y falso si no. Solo mira el plazo: no mira el estado ni cambia nada. `anular` lo usa para su control del plazo (con el mismo mensaje, D-346), y la pantalla, para avisar antes de abrir la ventana de la anulación (D-396). |
| D-399 | **Subtotal y descuento total de la reserva** (CU-124 paso 5; respuestas del autor, 06/11/2026, paso 9b). La reserva guarda `subtotal` y `descuento_total`, como la venta (D-301): son obligatorios, 0 o más (D-317), y `precio_total` = `subtotal` − `descuento_total` (D-324), en la validación (error en el precio total) y en la base. Que sean la suma de los items abarca varias filas: se prueba cuando se cree la reserva (módulo de clientes, D-313). Cambia el modelo relacional. |

Respuestas del autor del 06/11/2026, en el paso 10a del plan del módulo (cancelar una reserva).

| D | Decisión |
|---|---|
| D-405 | **Cancelar la reserva** (CU-81 pasos 3 y 4; CO-94; DSD de CO-94; respuestas del autor, 06/11/2026). `reserva.cancelar()` deja la reserva &quot;Anulada&quot; (D-311) y la devuelve. En una sola transacción la bloquea (`select_for_update`), la vuelve a leer de la base y recién entonces controla su estado, como la anulación de la venta (D-347): si ya está anulada, informa el error general La reserva ya está anulada.; si ya fue confirmada, La reserva ya fue confirmada. Si dos usuarios la cancelan a la vez, la segunda espera y se rechaza; el mismo bloqueo ordenará una cancelación y una confirmación simultáneas (paso 10b). No cambia nada más: se conservan el código, la fecha y hora, el cliente, los items y los importes (CU-81 paso 4), y no cambian el stock ni los lotes, porque la reserva no aparta unidades (D-312); sus productos dejan de contar como en una reserva pendiente (D-349). Si se rechaza, la reserva con la que se intentó queda con los datos de la base. El aviso al cliente (CU-81 paso 5) queda para el módulo de clientes (D-313). |
| D-494 | **Paso 10b: la cancelación automática de las reservas** (plan del módulo de ventas, paso 10b; CU-126; respuestas del autor del 07/11/2026, guardadas, y del 08/11/2026). Se cancelan solas las reservas pendientes con un item cuyo descuento dejó de estar vigente, se anuncia y se avisa al cliente por correo. Con el módulo de clientes ya terminado, también se envía el correo de la cancelación a mano (CU-81 paso 5), que había quedado pendiente en el paso 10a. Confirmar las reservas es de los pasos 10c y 10d. |
| D-495 | **Cuándo una reserva queda obsoleta** (CU-126; respuestas del autor). Basta un item: **con descuento por plazo,** si el plazo ya no se aplica en la fecha (terminó su período; un plazo no se modifica en fechas ni en productos, y no se puede desactivar ni dar de baja con reservas pendientes, D-502); **con descuento por expiración,** si ya no existe el lote del item (la fecha guardada en el item, D-480) o si el lote existe pero quedó fuera de la anticipación (por ejemplo, se redujeron los días). Las unidades que una orden de Mercado Pago pendiente apartó de un lote siguen contando como ese lote (respuesta del autor: una orden que después se cancela no puede haber cancelado la reserva). Bajar las unidades de un lote no cancela la reserva (se controla al confirmarla, paso 10c), y modificar el porcentaje tampoco (la reserva conserva el suyo). |
| D-496 | **La cancelación** (CU-126 pasos 2 y 4; nombre elegido por el autor). `ventas.servicios.cancelar_reservas_obsoletas(fecha=None)` revisa las reservas pendientes y cancela las obsoletas: quedan &quot;Anulada&quot; con sus items y sus importes. Por cada una se anuncia, como una operación del sistema (sin usuario), &quot;Cancelación automática de reserva&quot;, con el detalle &quot;RVA-00000001 (el descuento &quot;Verano&quot; dejó de estar vigente)&quot;. Una reserva tiene items de un solo descuento, el de la promoción de su enlace (D-479). Devuelve las reservas canceladas. Una reserva ya anulada o confirmada no se toca. |
| D-497 | **Dónde se revisa** (respuestas del autor). En la misma transacción de la operación que puede dejar obsoleta una reserva, al final: la tarea diaria (el fin de los plazos y los lotes vencidos); quitar los lotes vencidos; cargar lotes; modificar un descuento por expiración; cada operación que descuenta unidades de los lotes (hoy, una venta y el fraccionamiento: el stock no se modifica a mano); y aprobar una orden de Mercado Pago. Crear, cancelar, rechazar o vencer una orden no cancela reservas (D-495). Si la operación se deshace, la cancelación también. |
| D-498 | **El orden de los bloqueos** (propuesta aprobada por el autor, 08/11/2026). En todo el sistema, primero los productos y después la reserva: las operaciones que revisan ya tienen sus productos bloqueados, y la revisión bloquea cada reserva que cancela y la vuelve a leer (si otro la está cancelando o confirmando, espera y ve lo que dejó). La confirmación de las reservas (paso 10c) seguirá el mismo orden. |
| D-499 | **El correo al cliente** (CU-126 paso 3 y excepción 3; CU-81 paso 5; textos del autor, 08/11/2026). Se envía en segundo plano, recién cuando se confirma la operación que canceló la reserva (como la promoción, D-460). Asunto: &quot;Cancelación de reserva RVA-00000001&quot;. **Cancelación automática:** &quot;Hola Carlos:<br><br>Tu reserva RVA-00000001 fue cancelada porque el descuento &quot;Verano&quot; dejó de estar vigente.<br><br>-Gama&quot;. **Cancelación a mano:** &quot;Hola Carlos:<br><br>Te informamos que tu reserva RVA-00000001 fue cancelada.<br><br>-Gama&quot;. Si el correo falla, la cancelación se mantiene y se anuncia, como una operación del sistema y solo para el gerente (D-463), &quot;Correo no enviado&quot;, con el detalle &quot;RVA-00000001: contactar a Carlos Benítez (3758421100) de forma manual&quot;. |
| D-500 | **La razón no se guarda** (respuesta del autor). La reserva no suma un dato para la razón de la cancelación: queda en el anuncio y en el correo. |
| D-501 | **Cómo se prueba.** Con los modelos y la revisión, como las otras pruebas de ventas; la fecha se pasa como dato (o se fija). Los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación (configuración de pruebas); la falla del correo se simula con un envío que falla para esa dirección. Las operaciones simultáneas, con dos conexiones a la base. |
| D-504 | **Paso 10c: confirmar una reserva con efectivo** (plan del módulo de ventas; CU-80; CO-90 a CO-92; respuestas del autor del 07/11/2026, guardadas, y del 08/11/2026). Confirmar una reserva pendiente registra una venta a partir de ella, con el cobro en efectivo. Mercado Pago para las reservas es del paso 10d. |
| D-505 | **La venta de la reserva** (CU-80 pasos 2 y 7; respuestas del autor). La venta copia los items de la reserva tal cual (producto, descuento, cantidad, precio, porcentaje e importes, y los datos copiados del producto), aunque después hayan cambiado los precios o los descuentos: no se recalcula. Guarda el usuario que la confirmó, la fecha y hora de la confirmación, el método de pago, el cliente de la reserva y la relación con la reserva, y cada item, su item de reserva; sin comentario. La ganancia (o la pérdida) se calcula con el precio de compra del día de la confirmación. Se registra el historial de descuentos, como en cualquier venta. La reserva queda &quot;Confirmada&quot;. |
| D-506 | **El stock y los lotes** (CU-80 paso 2 y excepción 2; respuestas del autor). Se controla que haya stock para cada producto y que cada item con descuento por expiración tenga su cantidad en su lote (aunque haya stock en otros lotes). Si no, se rechaza con &quot;No hay stock suficiente para confirmar la reserva.&quot; y, por cada producto, &quot;TOR001: hay 1.&quot; o &quot;LAT004: el lote del 15/11/2026 tiene 1.&quot;. Al confirmar se descuenta el stock: los items con descuento por expiración, de su lote; los demás, como cualquier venta, desde el lote que vence primero. Como en cualquier venta, se inicia la reposición si corresponde y se revisan las otras reservas (D-497): un lote que se termina puede cancelar otras. |
| D-507 | **El resguardo al confirmar** (paso 10b, punto E aprobado por el autor; mensaje del autor). Antes de confirmar se revisan las reservas (D-496): si la reserva quedó obsoleta, se cancela (con su anuncio y su correo) y se rechaza la confirmación con &quot;La reserva RVA-00000001 se canceló: el descuento &quot;Verano&quot; dejó de estar vigente.&quot; |
| D-508 | **La confirmación en el modelo** (respuestas del autor). `Reserva.confirmar(usuario, metodo_de_pago, fecha_hora=None)` devuelve la venta. En una transacción, primero bloquea los productos de la reserva (en el orden de su id) y después la reserva, y la vuelve a leer (D-498). Una reserva que ya no está pendiente se rechaza con &quot;La reserva ya está anulada.&quot; o &quot;La reserva ya fue confirmada.&quot;: dos confirmaciones simultáneas, o una confirmación y una cancelación, se hacen de a una, y queda una sola venta. Si algo falla, no queda nada modificado. |
| D-512 | **Anular la venta de una reserva** (CU-77; respuesta del autor). Se anula como cualquier venta; la reserva sigue &quot;Confirmada&quot;. |
| D-513 | **Cómo se prueba.** Con los datos del paso 10b. La fecha y la hora se fijan. Los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. Las operaciones simultáneas, con dos conexiones a la base. En las pantallas, la falla inesperada se simula haciendo fallar el guardado. |
| D-514 | **Lo que cambia en el medio** (aprobado por el autor, 08/11/2026; amplía D-513). Lo que otro usuario hace entre el control previo y el bloqueo (en el modelo), o entre el control de la pantalla y la confirmación (en las pantallas), se simula ejecutando el control real y, apenas termina, el cambio del otro usuario; después la confirmación sigue normalmente. Los bloqueos se prueban con otras conexiones a la base: una espera a la otra y una tercera comprueba, sin esperar, qué está bloqueado. |
| D-515 | **El alcance del paso 10d** (CU-80 secuencia alternativa 6 y excepción 6; respuestas del autor, 08/11/2026). Confirmar una reserva con Mercado Pago: la orden de pago de la reserva, lo que la reserva no admite mientras la orden espera, la aprobación que registra la venta y confirma la reserva, y el rechazo, el vencimiento y la cancelación del cobro. La venta común no cambia. |
| D-516 | **La orden de pago de una reserva** (respuestas del autor). La venta se registra recién cuando el pago se aprueba (una venta solo es &quot;Exitosa&quot; o &quot;Anulada&quot;, D-309); mientras tanto, lo que se cobra es la orden de pago (D-366). `OrdenPago` guarda la reserva de la que sale (`reserva`, opcional: vacía en las ventas comunes; cambio en la base, con su migración), para que al aprobarse se registre la venta unida a ella y la reserva quede confirmada. `OrdenPago.crear_de_reserva(usuario, reserva)` crea la orden pendiente del usuario: sus items son los de la reserva, copiados; lo cargado queda vacío; el total es el de la reserva; vence a los minutos del plazo del cobro (D-371). Crear la orden no se anuncia. |
| D-517 | **Los controles y lo apartado al crear la orden** (respuestas del autor). Antes, lo mismo que al confirmar con efectivo (D-507: una reserva obsoleta se cancela). Después, en una transacción, bloquea los productos (en el orden de su id) y después la reserva (D-498), y vuelve a controlar el estado, que no tenga otra orden pendiente (D-518) y el stock (D-506). Aparta el stock: lo descuenta de cada producto; los items con descuento por expiración, de su lote; los demás, desde el lote que vence primero; y guarda lo descontado de cada lote para devolverlo (D-367). Si algo falla, no queda nada guardado ni apartado. La reserva sigue &quot;Pendiente&quot;. |
| D-518 | **Mientras la orden espera** (respuestas del autor). Mientras la reserva tiene una orden pendiente, no se puede confirmar con efectivo, cancelar a mano ni crear otra orden: se rechaza con &quot;La reserva tiene un cobro con Mercado Pago en curso.&quot; Antes de controlarlo se vencen las órdenes pasadas de plazo (D-371). La revisión de las reservas (D-496) la saltea: el precio y el stock ya están en la orden; cuando la orden termina sin aprobarse, la revisión siguiente la cancela si quedó obsoleta. |
| D-519 | **La aprobación** (respuestas del autor). Al aprobarse la orden de una reserva (`aprobar`, D-368) se registra la venta como al confirmar con efectivo (D-505): los items de la reserva copiados, cada uno unido a su item de reserva, el cliente, la relación con la reserva, la ganancia con el precio de compra del día y el historial de descuentos; con Mercado Pago, a nombre del usuario que creó la orden, con la fecha y hora de la aprobación y la clave de cobro de la orden. No descuenta el stock: ya se apartó. La reserva queda &quot;Confirmada&quot; y se revisan las otras reservas (D-497). Un aviso repetido o de una orden que ya no está pendiente se rechaza sin cambiar nada; una orden pasada de plazo se vence (D-368). |
| D-520 | **Rechazo, vencimiento y cancelación** (CU-80 excepción 6; respuestas del autor). Como en la venta común (`terminar`, D-370): se devuelven el stock y lo descontado de cada lote, no se registra ninguna venta y la reserva sigue &quot;Pendiente&quot;. La excepción 6 dice &quot;la orden permanece pendiente&quot;: es la reserva. |
| D-521 | **Cómo se prueba el paso 10d.** Con los datos del paso 10b (D-513). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. La aprobación y el rechazo, con los métodos de la orden; las operaciones simultáneas, con dos conexiones a la base. |
| D-526 | **El alcance del paso 11** (respuestas del autor, 09/11/2026). Las herramientas del módulo se reducen a los admin de ventas y de clientes, con sus pruebas, como el de descuentos (D-279). Los permisos de ventas ya están en la respuesta provisoria (D-351, D-360, D-383 y D-509) y las tareas programadas ya existen (D-371 y la revisión diaria de las reservas, D-497). No hay comandos de datos de ejemplo de ventas, reservas ni clientes: son datos delicados (dinero y stock) y los de clientes mandarían correos reales. |
| D-527 | **El admin de ventas** (respuesta del autor). Herramienta de respaldo durante el desarrollo, todo de solo lectura: las ventas (con sus items dentro de cada una), las reservas (con sus items), el historial de descuentos y las órdenes de pago. No se agrega, modifica ni borra nada y no hay acciones: anular una venta y confirmar o cancelar una reserva tienen sus pantallas, con sus controles. Las ventas se buscan por código y se filtran por estado y por método de pago; las reservas, por código y por estado; las órdenes de pago, por estado. **Completado por D-1056 (21/11/2026):** muestra también la fecha y la pérdida de la anulación y la fecha de finalización de la reserva. |
| D-529 | **Cómo se prueba el paso 11.** Como el admin de descuentos: con una sesión del admin de un gerente, se piden las páginas del admin (la lista con su búsqueda y sus filtros, el detalle y la modificación) y se ejecuta la acción de la baja; se verifica lo que se muestra, lo que queda guardado y que no se envíe ningún correo. |
| D-916 | **La limpieza de los casos** (respuestas 240 a 246 del autor, 17/11/2026; como D-908 y D-912). Se quitan, con su prueba, CP-637 (lo cubre CP-640) y CP-653 (es el paso 5 de CP-654, que ahora verifica también su mensaje). Pasan a ser pasos del caso que queda: CP-566 a CP-567, CP-617 a CP-615, CP-590 a CP-578, CP-624 y CP-643 a CP-623, CP-641 a CP-616, CP-759 a CP-713, CP-963 a CP-950, CP-955 a CP-960 y CP-1014 a CP-1012. CP-571 deja sus pasos del porcentaje -1 y 100, que prueba CP-585. Quedan separados, entre otros, CP-589 y CP-574, y los pares de validación y base, de modelo y armado, y de dato inválido y valor límite. |
| D-918 | **Las pruebas de caja blanca** (respuestas 248 a 255 del autor, 17/11/2026; como D-910 y D-914). Se analizan las cinco operaciones más complejas del módulo: registrar una venta en efectivo, cobrarla con Mercado Pago, anularla, confirmar una reserva (en efectivo y con Mercado Pago) y la cancelación automática de las reservas. Para cada una se listan sus decisiones, de la vista al modelo, se cuentan sus caminos independientes y se verifica, con la cobertura de cada prueba, qué caso recorre cada camino. Además, cada decisión se muta y se corren los casos citados: un camino cuenta como recorrido solo si uno de ellos falla con el mutante (lo verifica, no solo pasa por él). El análisis está en la sección 6: todos los caminos están recorridos y verificados, salvo el item de reserva sin descuento, que no puede ocurrir y queda como protección; no hay casos nuevos. |
| D-928 | **La reserva aparta unidades de forma pasiva y vence a las 48 horas** (pedido del autor, 17/11/2026; respuestas 293 a 306; plan aprobado en la respuesta 303). Las unidades de una reserva pendiente quedan apartadas sin salir del stock: la pantalla de inventario sigue mostrando la cantidad en stock, pero vender, cobrar con Mercado Pago, fraccionar y reservar desde el enlace solo pueden usar lo que no está reservado. Una reserva dura 48 horas: pasadas, se cancela sola. Deja sin efecto D-312 (y vuelve a ser cierto lo que dice CU-80, secuencia alternativa 4: &quot;con sus unidades reservadas&quot;). Pasos del plan: 1. lo reservado y el vencimiento (este documento, secciones 25 y 26); 2. la venta común (la venta en efectivo, la orden de Mercado Pago y el reparto del descuento por expiración); 3. fraccionar; 4. el enlace de la promoción; 5. la pestaña de reservas y la confirmación, que sigue controlando contra la cantidad en stock (respuesta 294 b). |
| D-929 | **Las unidades reservadas de un producto** (respuestas 293 y 304; nombre aprobado en la respuesta 306). `ventas.servicios.unidades_reservadas(producto, ahora=None)` devuelve la suma de las cantidades de los items del producto en las reservas &quot;Pendiente&quot; que todavía no vencieron en ese momento (por defecto, ahora; D-931). No cuentan las confirmadas ni las anuladas, ni una reserva con un cobro con Mercado Pago en curso: su stock ya se apartó al crear la orden, y contarla lo restaría dos veces; si la orden se rechaza, vence o se cancela, el stock vuelve y la reserva vuelve a contar. El paquete y su fraccionado se cuentan por separado, como en la venta: cada item es de su producto. Sin reservas, 0. |
| D-930 | **Las unidades reservadas de cada lote** (respuesta 295; nombre aprobado en la respuesta 306). `ventas.servicios.unidades_reservadas_por_lote(producto, ahora=None)` devuelve, con las mismas reservas que D-929, las unidades de los items del producto con descuento por expiración por la fecha de vencimiento de su lote, como {fecha de vencimiento: unidades}. Los items sin lote (con descuento por plazo) no están. Lo usan el reparto del descuento por expiración de una venta común y el enlace de la promoción (pasos 2 y 4). |
| D-931 | **La duración de la reserva** (respuestas 297 y 305; constante aprobada en la respuesta 306). `Reserva.DURACION` = 48 horas, corridas desde la fecha y hora de la reserva. A las 48 horas justas la reserva ya venció: una del 10/11/2026 a las 09:00 cuenta hasta el 12/11/2026 a las 08:59:59 y deja de contar a las 09:00. |
| D-932 | **La cancelación de las reservas vencidas** (CU-126; respuestas 297, 298 y 299; nombre aprobado en la respuesta 306). `ventas.servicios.cancelar_reservas_vencidas(ahora=None)` cancela las reservas pendientes vencidas en ese momento (por defecto, ahora): quedan &quot;Anulada&quot; con sus items y sus importes, y devuelve las canceladas. Como `cancelar_reservas_obsoletas` (D-496, D-498), bloquea cada reserva y la vuelve a leer (si otro la está confirmando o cancelando, espera y ve lo que dejó) y no toca una que ya no está pendiente ni una con un cobro con Mercado Pago en curso (si la orden no se aprueba, la cancela la llamada siguiente). Por cada una se anuncia, como una operación del sistema (sin usuario), &quot;Cancelación automática de reserva&quot;, con el detalle &quot;RVA-00000001 (pasaron 48 horas)&quot;, y se pide el correo al cliente (D-933). La llaman la tarea de cada hora (D-934) y las operaciones que usan el stock, antes de usarlo (pasos 2 a 5). |
| D-933 | **El correo de la reserva vencida** (CU-126 paso 3; texto del autor, respuesta 298). `notificar_cancelacion_reserva` (clientes) y su tarea `enviar_cancelacion_reserva` suman `vencida=False` (nombre aprobado en la respuesta 306). Con `vencida=True` el cuerpo es &quot;Hola Carlos:<br><br>Tu reserva RVA-00000001 fue cancelada porque pasaron 48 horas sin que se confirmara.<br><br>-Gama&quot;; el asunto, el envío al confirmarse la operación y la falla del correo, como D-499. |
| D-934 | **La tarea de cada hora** (respuesta 302 b; nombre aprobado en la respuesta 306). `apps.ventas.tasks.cancelar_reservas_vencidas` llama a `cancelar_reservas_vencidas()` cada hora en punto: cancela las vencidas, con sus avisos, aunque nadie use el sistema. Las operaciones que usan el stock no dependen de ella: cancelan las vencidas antes (D-932). |
| D-935 | **Cómo se prueba el paso 1.** Con los datos de la sección 20 (CP-948) y la hora fijada; el servicio recibe la hora como dato. Los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La cancelación simultánea, con dos conexiones (como CP-960). El cobro con Mercado Pago, con la pasarela simulada. |
| D-936 | **La venta común usa lo que no está reservado** (paso 2 del plan, D-928; respuestas 293, 296 y 313). `Venta.armar` controla que lo cargado de cada producto no supere lo disponible: la cantidad en stock menos sus unidades reservadas (D-929). Como la pantalla de la venta, el registro (`Venta.registrar`) y la orden de Mercado Pago (`OrdenPago.crear`) pasan por `armar`, las tres lo respetan. Si el producto tiene unidades reservadas, el error dice &quot;No hay stock suficiente: hay 8 disponibles para vender y 2 en reserva.&quot;; en un fraccionado por peso (se vende por kilo), &quot;No hay stock suficiente: hay 7,5 kg disponibles para vender y 2,5 kg en reserva.&quot;. Sin unidades reservadas, el de siempre: &quot;No hay stock suficiente: hay 10.&quot; La pantalla de inventario sigue mostrando la cantidad en stock. |
| D-937 | **Armar cancela antes las reservas vencidas** (respuestas 297, 302 b y 314). Al principio de `Venta.armar`, como vence las órdenes de Mercado Pago, se llama a `cancelar_reservas_vencidas()` (D-932), con sus anuncios y sus correos. Lo reservado ya no cuenta las vencidas aunque nadie las haya cancelado (D-929): la cancelación pone al día su estado y avisa. |
| D-938 | **Cómo se prueba el paso 2.** En un archivo nuevo, `apps/ventas/tests/test_reserva_pasiva.py`, con los datos de la sección 20 (CP-948) y la hora fijada; también los casos de este paso que están en los documentos de descuentos (CP-1676) y de inventario (CP-1677), porque necesitan reservas. La orden de Mercado Pago, con la pasarela simulada. |
| D-945 | **La reserva vencida al confirmarla o cancelarla** (reserva pasiva, pasos 4 y 5; respuestas 297, 299 y 343 del autor). `Reserva.controlar_estado`, que comparten cancelar, confirmar y empezar el cobro con Mercado Pago, después de controlar que la reserva siga pendiente y sin un cobro en curso, controla que no haya pasado `Reserva.DURACION` desde que se hizo (a las 48 horas justas ya venció, D-931). Si pasó, la cancela como la tarea (`cancelar_reservas_vencidas`, con su anuncio y su correo al cliente, D-932) y lanza el error "La reserva RVA-… se canceló: pasaron 48 horas desde que se hizo."; después, la reserva está anulada. Una reserva vencida con un cobro con Mercado Pago en curso no se cancela (D-932): el error es el del cobro. Confirmar sigue controlando contra todo el stock (respuesta 294 b). |
| D-1052 | **La fecha de anulación** (paso 2a del plan de informes; respuestas del autor 722 y 729, 20/11/2026). `Venta.fecha_hora_anulacion` (nuevo, fecha y hora; la hora, por coherencia con la fecha de la venta y la de la reserva): vacía mientras la venta está &quot;Exitosa&quot;; al anular se guarda la fecha y hora del momento (el reloj). `venta.anular(razon_anulacion, notas_anulacion, fecha)` no cambia: `fecha` sigue siendo solo el día con el que se controla el plazo (D-346, D-398). Con ella, un informe cuenta la anulación en el mes en que se hizo, no en el de la venta. |
| D-1053 | **La ganancia se conserva y la pérdida de la anulación va aparte** (respuesta del autor 723, 20/11/2026; cambia D-305 y D-325). Al anular, la ganancia y la pérdida de la venta quedan como estaban: un informe que abarca el mes de la venta usa la ganancia que tuvo, aunque después se haya anulado. `Venta.perdida_anulacion` (nuevo, importe): 0 en una venta exitosa; al anular, 0 con &quot;Devolución&quot; y, con &quot;Mercadería defectuosa&quot; u &quot;Otro&quot;, el costo de la mercadería (total − ganancia + pérdida, como decía D-305). El modelo y la base controlan, cada error en su dato: la fecha de anulación existe si y solo si la venta está anulada; la pérdida de la anulación es 0 en una venta exitosa y en una anulada por &quot;Devolución&quot;, y no es negativa. Se quita la regla &quot;una venta anulada no tiene ganancia&quot;; sigue &quot;una venta no tiene ganancia y pérdida a la vez&quot;. |
| D-1054 | **Las fechas de la reserva** (respuesta del autor 726, 20/11/2026; cambia D-297). `Reserva.fecha_hora` pasa a llamarse `fecha_hora_reservado` (cuándo se hizo; las 48 horas se cuentan desde ella). `Reserva.fecha_hora_finalizacion` (nuevo): vacía mientras la reserva está &quot;Pendiente&quot;; al confirmarla, la fecha y hora de la venta que genera (también con Mercado Pago, al aprobarse la orden); al cancelarla, a mano, al vencer o porque su descuento dejó de estar vigente, la fecha y hora del momento (el reloj), como la anulación de la venta (D-1052). El modelo y la base controlan que exista si y solo si la reserva no está pendiente. |
| D-1056 | **El admin** (respuesta del autor 727, 20/11/2026; completa D-527). Muestra, de solo lectura, la fecha y hora y la pérdida de la anulación de cada venta y la fecha y hora de finalización de cada reserva. |
| D-1057 | **Los datos que ya existen** (respuestas del autor 725, 726 y 730 a, 20/11/2026). La migración completa lo mínimo para que ninguna base falle: a cada venta anulada le pone como fecha de anulación la de la venta y pasa su pérdida a la pérdida de la anulación (la ganancia y la pérdida quedan en 0: la ganancia original no se reconstruye); a cada reserva confirmada le pone como fecha de finalización la de su venta, y a cada anulada, la de la reserva. Deshacer la migración devuelve las ventas anuladas como estaban (la pérdida de la anulación vuelve a la pérdida y la ganancia queda en 0). Si el autor quiere, después limpia y vuelve a poblar la base. |
| D-1058 | **Cómo se prueba el paso 2a.** Los casos de anular (CP-587, CP-645 a CP-647, CP-649, CP-650, CP-652 y CP-654) se adaptan a la ganancia que se conserva; los de confirmar y cancelar una reserva (CP-792, CP-949, CP-965, CP-994 y CP-1664) suman la fecha de finalización; los casos nuevos, CP-1966 a CP-1968. La hora se fija con el reloj. Las ventas anuladas y las reservas confirmadas o anuladas que las pruebas guardan directamente en la base llevan sus fechas nuevas; el cambio de nombre de la fecha de la reserva se aplica en todas las pruebas. |
| D-1301 | **La orden de pago aparta de forma pasiva, como la reserva** (pedido del autor, 27/11/2026; respuestas 1260 a 1266). Crear la orden de Mercado Pago ya no descuenta el stock ni los lotes: sus unidades quedan apartadas sin salir del stock, y vender, cobrar, fraccionar y reservar desde el enlace solo pueden usar lo que no está apartado. La pantalla de inventario sigue mostrando la cantidad en stock, que no baja mientras se espera el pago. El stock y los lotes se descuentan recién al aprobarse el pago, y recién ahí se inicia la reposición automática, si corresponde: iniciarla antes de confirmar el pago era un error (pedido del autor). Rechazar, vencer o cancelar la orden no devuelve nada, porque no se descontó nada. Cambia D-366, D-367, D-368, D-370, D-371, D-372, D-373, D-516, D-517, D-519, D-520, D-929, D-930 y D-936 de este documento; D-377 y D-527 del documento de las pantallas de ventas; D-374, D-715, D-940 y D-941 del documento del modelo de inventario; D-942 del de sus pantallas, y D-1156 del documento de auditoría de ventas y clientes. |
| D-1302 | **Las tablas de la orden** (respuestas 1260 a 1264; cambia D-366). `OrdenPago` deja de ser temporal y entra al modelo relacional (respuesta 1262), con los mismos datos de D-366 y D-516 salvo lo cargado (`cargas`), los items (`items`) y los lotes apartados (`lotes`), que se quitan. **`ItemOrdenPago`** (nueva; respuesta 1260): los items de la orden de una venta común, tal como se armaron y se cobraron, en el orden de `armar` (D-331): la orden (`CASCADE`; desde la orden, `orden.items`), el producto (`PROTECT`), el descuento (`PROTECT`, nulo sin descuento), `cantidad`, `precio_unit`, `porcentaje_desc`, `sub_total`, `descuento_monto`, `precio_total` y los datos copiados del producto (`nombre_producto`, `cod_producto`, `tipo_producto`), con las mismas reglas que `ItemReserva` (cantidad mayor que 0, importes de 0 o más, porcentaje de 0 a 99). **`LoteOrdenPago`** (nueva; respuesta 1264): de qué lote salen las unidades de un item con descuento por expiración: el item (`CASCADE`; desde el item, `item.lotes`), `fecha_expiracion_lote` y `cantidad` (mayor que 0); un mismo lote no se repite en el item. La orden de una reserva no tiene items propios: sus items son los de la reserva (D-1304). La migración quita los tres campos y crea las dos tablas; no convierte datos, porque la base real no tiene órdenes de pago (comprobado el 27/11/2026), y se aplica con un respaldo de la base antes. |
| D-1303 | **Crear la orden de una venta común** (CU-76 secuencia alternativa 6; cambia D-367). `OrdenPago.crear(usuario, cargas, comentario)` vence antes las órdenes pasadas de plazo y, en una transacción, bloquea los productos (en el orden de su clave) y arma la venta con `Venta.armar`, con todos sus controles (lo disponible ya descuenta las reservas y los cobros pendientes, D-1305). Guarda la orden &quot;Pendiente&quot; con su total y sus items (`ItemOrdenPago`), y por cada item con descuento por expiración, de qué lotes salen sus unidades (`LoteOrdenPago`): de los lotes en anticipación de su descuento, desde el que vence primero, solo las unidades que cada lote tiene sin reservar ni apartar por otro cobro, como el reparto de `armar` (D-939). Los items sin descuento por expiración no ocupan lotes, como una reserva por plazo (D-940). **No descuenta el stock ni los lotes y no inicia la reposición automática.** No registra la venta, ni el historial, ni se anuncia. Si algo falla, no queda nada guardado. Devuelve la orden. |
| D-1304 | **Crear la orden de una reserva** (CU-80 secuencia alternativa 6; cambia D-516 y D-517). `OrdenPago.crear_de_reserva(usuario, reserva)` hace los mismos controles de D-517 (la reserva obsoleta se cancela; los bloqueos, el estado, que no tenga otra orden pendiente y el stock, como al confirmar, D-506), pero **no aparta nada**: las unidades ya las aparta la reserva, que sigue contando como reservada mientras la orden espera. La orden guarda la reserva y su total, sin items propios (`ItemOrdenPago`) ni lotes: sus items son los de la reserva. |
| D-1305 | **Lo apartado por los cobros pendientes** (respuesta 1260; cambia D-929, D-930 y D-936). `ventas.servicios.unidades_en_cobro(producto)` devuelve la suma de las cantidades de los items del producto en las órdenes &quot;Pendiente&quot; de las ventas comunes (sin vencer: las operaciones que usan el stock vencen antes las órdenes pasadas de plazo, D-371); sin órdenes, 0. `unidades_en_cobro_por_lote(producto)` devuelve {fecha de vencimiento: unidades} de sus `LoteOrdenPago`. Lo disponible de un producto es la cantidad en stock menos sus unidades reservadas y sus unidades en cobro: lo usan la venta (`armar`, D-936), el reparto del descuento por expiración (D-939), descontar los lotes (D-940), fraccionar (D-941) y el enlace de la promoción, igual que las unidades reservadas. **Las reservas con un cobro en curso vuelven a contar como reservadas** (cambia D-929): la orden de una reserva no aparta nada aparte (D-1304), así que no se resta dos veces. El paquete y su fraccionado se cuentan por separado. |
| D-1306 | **El mensaje de falta de stock con cobros pendientes** (respuesta 1266, opción b; cambia D-936). Si el producto tiene unidades en un cobro pendiente, el error de `armar` las nombra aparte: &quot;No hay stock suficiente: hay 8 disponibles para vender, 2 en reserva y 1 en un cobro pendiente.&quot;; sin reservas, &quot;No hay stock suficiente: hay 8 disponibles para vender y 1 en un cobro pendiente.&quot;; con unidades en más de un cobro, &quot;… y 3 en cobros pendientes.&quot;; en un fraccionado por peso, con kg (&quot;… hay 7,5 kg disponibles para vender, 2,5 kg en reserva y 1 kg en un cobro pendiente.&quot;). Sin unidades en cobro, los mensajes de D-936 no cambian. |
| D-1307 | **Aprobar la orden** (CU-76 secuencia alternativa 6; respuesta 1265; cambia D-368 y D-519). `orden.aprobar()` bloquea la orden y la vuelve a leer; una orden que ya no está pendiente o pasada de plazo se rechaza como en D-368 (la vencida, sin devolver nada). **Venta común:** bloquea los productos de sus items (en el orden de su clave) y controla, como al confirmar una reserva (D-506), que haya stock para cada producto y que cada lote de sus `LoteOrdenPago` tenga sus unidades; si no, la aprobación se rechaza con &quot;No hay stock suficiente para registrar la venta.&quot; y, por cada producto, &quot;TOR001: hay 1.&quot; o &quot;LAT004: el lote del 15/11/2026 tiene 1.&quot;, no cambia nada y la orden sigue &quot;Pendiente&quot; hasta vencer. Si alcanza, **descuenta el stock**: las unidades de cada `LoteOrdenPago`, de su lote; las demás, como cualquier venta, desde el lote no apartado que vence primero (D-940); se inicia la reposición si el stock queda bajo el umbral; y registra la venta con `Venta.guardar_venta` (D-369) con los items de la orden tal como se cobraron (sin volver a armarla), en Mercado Pago, con el comentario, la clave de cobro, la fecha y hora de la aprobación y el cajero que creó la orden. **Reserva:** como al confirmarla con efectivo (D-505, D-506): controla el stock, lo descuenta (los items con descuento por expiración, de su lote) y registra la venta de la reserva, que queda &quot;Confirmada&quot;. En los dos casos la orden queda &quot;Aprobada&quot; con su venta y se revisan las reservas (D-497). Las pantallas tratan el rechazo por falta de stock como la falla de D-382: se anuncia como no realizado; con la simulación, la página se recarga con el mensaje del error; con el webhook, responde 500. |
| D-1308 | **Rechazar, cancelar o vencer** (cambia D-370, D-371 y D-520). `orden.terminar(estado)` bloquea la orden, la vuelve a leer y, si está &quot;Pendiente&quot;, la deja en el estado recibido; si no, la rechaza con `orden_no_pendiente`. **No devuelve stock ni lotes** (no se descontó nada) y no bloquea los productos; sus unidades dejan de estar apartadas. En la orden de una reserva, la reserva sigue &quot;Pendiente&quot;. `vencer_pendientes` sigue sin esperar nunca: saltea solo las órdenes bloqueadas por otra operación. Deja de usarse `devolver_a_lotes` (D-715, en el documento del modelo de inventario), que se quita. |
| D-1309 | **Operaciones simultáneas del cobro** (cambia D-373). Se prueban con dos conexiones a la base: dos órdenes de la última unidad (la segunda espera y se rechaza por falta de stock: la unidad está en un cobro pendiente); una orden y una venta en efectivo del mismo producto; dos aprobaciones de la misma orden (hay una sola venta y el stock se descuenta una sola vez); y una aprobación y una cancelación (gana la primera: si se aprobó, el stock queda descontado; si se canceló, no hay venta y el stock no cambia). |
| D-1310 | **Cómo se prueba la orden pasiva** (como D-521 y D-938). Con los datos de la sección 20 (CP-948) y los del paso 8, la hora fijada, la pasarela simulada, la clave del webhook configurada y el plazo de 5 minutos. Los casos de la orden que verificaban el stock apartado o devuelto (D-367, D-368, D-370, D-516 a D-520 y D-929) cambian su resultado esperado al funcionamiento nuevo; los de `devolver_a_lotes` se quitan con la función. Los casos nuevos, en `apps/ventas/tests/test_orden_pasiva.py`. |
| D-1316 | **Mercado Pago real** (pedido del autor, 28/11/2026; respuestas 1273 a 1300, decisiones aprobadas por el autor). El cobro con Mercado Pago crea la orden en Mercado Pago con el QR dinámico de la API de Orders (respuesta 1273), en la venta común y en la confirmación de una reserva. Los botones de la simulación se mantienen, para la demostración (respuestas 1262 y 1278). El sistema no devuelve dinero (respuestas 1276 y 1277, como la limitación del TF). Se usan solo las credenciales de prueba de Mercado Pago (respuesta 1275). |
| D-1317 | **La conexión con Mercado Pago** (respuestas 1279 y 1289; cambia D-379). `apps/ventas/mercadopago.py` hace los pedidos a la API de Mercado Pago con `requests`, sin el SDK, con el token de `MERCADOPAGO_ACCESS_TOKEN` y un tiempo máximo de 10 segundos por pedido: crear la orden (`POST /v1/orders`), consultarla (`GET /v1/orders/{id}`), cancelarla (`POST /v1/orders/{id}/cancel`) y, para el comando de D-1326, leer el usuario de la cuenta, crear la sucursal y crear la caja. Una falla de conexión o una respuesta de error se informa con un error propio del módulo; la respuesta de Mercado Pago que dice que el cliente está pagando (`instore_order_locked_error`) se distingue de las demás. La simulación, sus botones y `firmar_aviso` se quedan (D-379 decía que se quitaban en el paso 12). |
| D-1318 | **La orden de pago en Mercado Pago** (respuestas 1291 y 1298; cambia D-1302 y D-366). `OrdenPago` suma `id_mercadopago` (el identificador de la orden en Mercado Pago, que empieza con ORD; único, vacío nulo en una orden sin Mercado Pago) y `qr_mercadopago` (el texto del QR que devuelve Mercado Pago, para volver a dibujarlo cuando se vuelve a abrir la ventana del cobro de una reserva, D-523; vacío nulo sin Mercado Pago). Suma el estado "Sin registrar": la orden pagada en Mercado Pago cuya venta no se pudo registrar (D-1325). Los dos campos y el estado entran al modelo relacional; la migración se aplica con un respaldo de la base antes. |
| D-1319 | **Crear la orden en Mercado Pago** (respuestas 1291 y 1292; completa D-1303 y D-1304). Con `MERCADOPAGO_ACCESS_TOKEN` configurado, después de crear la orden del sistema se crea la de Mercado Pago: tipo QR, modo dinámico, la caja de `MERCADOPAGO_CAJA`, la clave de cobro como referencia (`external_reference`) y como clave de idempotencia (`X-Idempotency-Key`), el precio total y el mismo plazo de `MERCADOPAGO_PLAZO_MINUTOS`. Se guardan su identificador y el texto del QR. Si falla, la orden del sistema se cancela (sus unidades dejan de estar apartadas) y, en la venta común, se vuelve a la carga con lo cargado y el aviso "No se pudo generar el cobro con Mercado Pago. Intente nuevamente o elija otro método de pago."; en una reserva, a la ventana de la confirmación con el mismo aviso. Sin token, la orden se crea solo en el sistema, como hasta ahora. |
| D-1321 | **Preguntarle a Mercado Pago** (respuestas 1289 y 1290). Una función revisa una orden con identificador de Mercado Pago: consulta su estado con el token. Si está pagada (`processed`), su referencia es la clave de cobro de la orden y su monto es el precio total, la aprueba (D-1307, con su anuncio, D-381 y D-525). Si está cancelada o vencida en Mercado Pago, la termina en el sistema como "Cancelada" o "Vencida". Si sigue esperando el pago, no hace nada. Si la consulta falla, no cambia nada y queda en el log. La usan la consulta del estado cada 3 segundos (de la venta común y de la reserva), el webhook (D-1322), cancelar y simular (D-1323) y vencer (D-1324). Nada de lo que dice un aviso se cree: el estado sale siempre de la consulta. |
| D-1324 | **Vencer** (respuesta 1294; cambia D-1308 y D-371). Antes de vencer una orden con identificador de Mercado Pago se le pregunta su estado (D-1321), antes de bloquear nada, para no trabar a otras operaciones. Si ya está pagada, se aprueba en lugar de vencerla. Si no, se cancela en Mercado Pago y se vence en el sistema; si Mercado Pago no responde, se vence igual, porque Mercado Pago la vence sola con su mismo plazo. Las órdenes sin Mercado Pago se vencen como hasta ahora. |
| D-1325 | **El pago que no se puede registrar** (respuestas 1276, 1295, 1298, 1300 y 1301; cambia D-382, D-525 y el 500 por falta de stock de D-1307, solo para los pagos confirmados por Mercado Pago). Vale solo cuando el pago lo confirma Mercado Pago (la orden creada en Mercado Pago y pagada escaneando el QR, también con las credenciales de prueba); con la simulación (los botones) sigue lo de hoy: la página se recarga con el error y la orden sigue pendiente. Si Mercado Pago dice que una orden está pagada y la aprobación se rechaza (falta stock, o la orden ya no estaba pendiente o venció), la orden pasa a "Sin registrar" y la operación "Pago sin registrar" se anuncia una sola vez, en ese cambio, con la orden de Mercado Pago, el monto y el motivo: le llega al cajero que creó la orden y al gerente (`QUIEN_Y_GERENTE`, la tabla de destinatarios de D-1255), para que el gerente devuelva el dinero desde el panel de Mercado Pago si corresponde; y queda en los logs de auditoría como modificación del módulo Ventas, a nombre de ese cajero (respuesta 1301). El sistema no devuelve dinero. Al webhook se le responde 200, para que Mercado Pago no reenvíe el aviso. Si el cajero tiene la ventana abierta, vuelve a la carga (o, en una reserva, a la ventana de la confirmación) con "El pago se aprobó en Mercado Pago, pero no se pudo registrar la venta: [motivo]. Avise al gerente.". |
| D-1326 | **El comando `configurar_mercadopago`** (respuestas 1275 y 1296). `python manage.py configurar_mercadopago` lee con el token el usuario de la cuenta de Mercado Pago y crea la sucursal y la caja con los datos de ejemplo aprobados (respuesta 1296): la sucursal "Gama ferretería" (`GAMA001`), Calle de Ejemplo 1234, Posadas, Misiones, latitud -27.3671 y longitud -55.8961, referencia "Datos de ejemplo", de lunes a sábado de 08:00 a 12:00 y de 16:00 a 20:00; y la caja "Caja 1" (`GAMA001CAJA1`), atendida (`pdv`). Termina con "Caja creada: GAMA001CAJA1. Cargue MERCADOPAGO_CAJA=GAMA001CAJA1 en el .env.". Si la caja ya existe en Mercado Pago, lo informa y no crea otra. Sin token, informa que falta `MERCADOPAGO_ACCESS_TOKEN` y no hace nada. |
| D-1327 | **La configuración** (respuestas 1291 y 1297). Dos variables nuevas: `MERCADOPAGO_ACCESS_TOKEN` (el token de prueba; vacío por defecto: sin él, todo sigue con la orden solo en el sistema y el QR simulado) y `MERCADOPAGO_CAJA` (el identificador de la caja). `PASARELA_SIMULADA` decide solo si se muestran los botones de la simulación, con token o sin él. Se actualizan el `.env.example` y el README. `segno` (para dibujar el QR) se agrega a `requirements.txt` con su versión fija. |
| D-1328 | **Cómo se prueba Mercado Pago real.** Las pruebas nunca se conectan a Mercado Pago: sus respuestas se simulan con las formas que documenta Mercado Pago (la orden creada, pagada, cancelada y vencida; el cliente pagando; una falla de conexión; un token inválido), y se controla lo que el sistema le manda. Los casos del cobro sin token siguen como están. Los recorridos completos de la venta común y de la reserva con Mercado Pago simulado van en las pruebas de recorrido. La prueba con el QR real, escaneado con la cuenta compradora de prueba, va en el paso del despliegue. |
| D-1329 | **Los cambios al TF** (respuesta 1290). Se anotan en `Extras/Cambios_pendientes_documentacion4.md`: el requisito de Mercado Pago pasa a decir que se espera la confirmación del pago por parte de Mercado Pago (aviso por webhook o consulta del estado de la orden), y la descripción del cobro, que se muestra el QR real de Mercado Pago. |

---

## 3. Casos de prueba

### 3.1 Casos de prueba (en orden numérico)

#### CP-558 — La venta guarda sus datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-558)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La venta guarda sus datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una venta guarde todos sus datos, sin cliente y sin reserva.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 11; CO-85, CO-86 (postcondiciones); MR Venta; D-293, D-294, D-297, D-301</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez (DNI 30111222), el empaquetado activo por unidades TOR001 (Tornillo 6 mm) y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar la venta VTA-00000001 de cajero1, sin cliente ni reserva, el 26/10/2026 a las 10:30, en efectivo, con subtotal 1000,00, descuento total 100,00, precio total 900,00, ganancia 200,00, pérdida 0,00, estado &quot;Exitosa&quot; y el comentario &quot;Paga con billete grande&quot;.</td></tr><tr><td>2</td><td>Leer la venta de la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La venta tiene exactamente esos datos, sin cliente, sin reserva, sin razón ni notas de anulación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-559 — Venta con cliente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-559)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Venta con cliente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una venta pueda asociarse a un cliente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-12; MR Venta, Cliente; D-294, D-314</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez (DNI 30111222), el empaquetado activo por unidades TOR001 (Tornillo 6 mm) y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar una venta válida de cajero1 asociada al cliente Juan Pérez.</td></tr><tr><td>2</td><td>Leer la venta de la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La venta queda asociada a Juan Pérez.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-560 — Datos obligatorios y largos máximos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-560)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos obligatorios y largos máximos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace una venta a la que le falta un dato obligatorio o con un texto más largo que el permitido, informando el error en ese dato.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR Venta; D-293, D-297, D-301</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez (DNI 30111222), el empaquetado activo por unidades TOR001 (Tornillo 6 mm) y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001.</td></tr>
<tr><th rowspan="15" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar una venta sin código.</td></tr><tr><td>2</td><td>Lo mismo, sin usuario.</td></tr><tr><td>3</td><td>Lo mismo, sin fecha y hora.</td></tr><tr><td>4</td><td>Lo mismo, sin método de pago.</td></tr><tr><td>5</td><td>Lo mismo, sin estado.</td></tr><tr><td>6</td><td>Lo mismo, sin subtotal.</td></tr><tr><td>7</td><td>Lo mismo, sin descuento total.</td></tr><tr><td>8</td><td>Lo mismo, sin precio total.</td></tr><tr><td>9</td><td>Lo mismo, sin ganancia.</td></tr><tr><td>10</td><td>Lo mismo, sin pérdida.</td></tr><tr><td>11</td><td>Lo mismo, con un código de 31 caracteres.</td></tr><tr><td>12</td><td>Lo mismo, con un comentario de 201 caracteres.</td></tr><tr><td>13</td><td>Lo mismo, anulada por &quot;Otro&quot;, con notas de anulación de 201 caracteres.</td></tr><tr><td>14</td><td>Validar una venta con un comentario de 200 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los pasos 1 a 13 informan el error en el dato que falta o es demasiado largo, y no se guarda ninguna venta. El paso 14 no informa errores.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-561 — Opciones de la venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-561)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Opciones de la venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el método de pago, el estado y la razón de anulación solo admitan sus opciones.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76, CU-77; RF-13; MR Venta (enums metodo_pago, razon_anulacion); D-295, D-309</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez (DNI 30111222), el empaquetado activo por unidades TOR001 (Tornillo 6 mm) y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar una venta con método de pago &quot;Tarjeta&quot;.</td></tr><tr><td>2</td><td>Lo mismo, con estado &quot;Pendiente&quot;.</td></tr><tr><td>3</td><td>Lo mismo, anulada (ganancia 0,00, pérdida 700,00) con razón &quot;Reembolso&quot;.</td></tr><tr><td>4</td><td>Validar ventas con los métodos de pago &quot;Mercado Pago&quot; y &quot;Efectivo&quot;.</td></tr><tr><td>5</td><td>Validar ventas anuladas, con ganancia 0,00, por &quot;Devolución&quot; (pérdida 0,00), &quot;Mercadería defectuosa&quot; y &quot;Otro&quot; (pérdida 700,00).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los pasos 1 a 3 informan el error en ese dato. Los pasos 4 y 5 no informan errores.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-562 — Importes de la venta: 0 o más

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-562)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Importes de la venta: 0 o más</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que ningún importe de la venta pueda ser negativo, en la validación y en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR Venta; D-301, D-302, D-317</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez (DNI 30111222), el empaquetado activo por unidades TOR001 (Tornillo 6 mm) y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar una venta con subtotal -0,01.</td></tr><tr><td>2</td><td>Lo mismo, con descuento total, precio total, ganancia y pérdida de -0,01, uno por vez.</td></tr><tr><td>3</td><td>Guardar sin validar ventas con un importe negativo por vez, y los demás datos válidos: subtotal -0,01 (descuento 0,00, total -0,01); descuento total -0,01 (total 1000,01); precio total -0,01 (subtotal 100,00, descuento 100,01); ganancia -0,01; pérdida -0,01 (ganancia 0,00).</td></tr><tr><td>4</td><td>Validar una venta con todos los importes en 0,00.</td></tr><tr><td>5</td><td>Guardar sin validar una venta con todos los importes en 0,00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los pasos 1 y 2 informan el error en ese importe. En el paso 3 la base rechaza cada venta. El paso 4 no informa errores y en el paso 5 la venta se guarda.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-563 — Razón y notas según el estado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-563)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Razón y notas según el estado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la razón de anulación exista solo en una venta anulada, y sea obligatoria en ella; que las notas de anulación solo puedan estar en una venta anulada, y sean opcionales; y que el comentario se admita en cualquier estado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77 paso 3; RF-13; CO-88; MR Venta; D-307, D-319</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez (DNI 30111222), el empaquetado activo por unidades TOR001 (Tornillo 6 mm) y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001.</td></tr>
<tr><th rowspan="12" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar una venta &quot;Anulada&quot; (ganancia 0,00) sin razón.</td></tr><tr><td>2</td><td>Lo mismo, con la razón vacía.</td></tr><tr><td>3</td><td>Validar una venta &quot;Exitosa&quot; con razón &quot;Otro&quot;.</td></tr><tr><td>4</td><td>Validar una venta &quot;Exitosa&quot; con notas de anulación.</td></tr><tr><td>5</td><td>Guardar sin validar una venta &quot;Anulada&quot; sin razón.</td></tr><tr><td>6</td><td>Lo mismo, con la razón vacía.</td></tr><tr><td>7</td><td>Guardar sin validar una venta &quot;Exitosa&quot; con razón &quot;Otro&quot;.</td></tr><tr><td>8</td><td>Guardar sin validar una venta &quot;Exitosa&quot; con notas de anulación.</td></tr><tr><td>9</td><td>Validar y guardar sin validar una venta &quot;Anulada&quot; por &quot;Devolución&quot; (ganancia y pérdida 0,00), sin notas.</td></tr><tr><td>10</td><td>Validar y guardar sin validar una venta &quot;Anulada&quot; por &quot;Otro&quot; (ganancia 0,00, pérdida 700,00), con notas y con comentario.</td></tr><tr><td>11</td><td>Validar y guardar sin validar una venta &quot;Exitosa&quot; con comentario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los pasos 1 a 4 informan el error en la razón o en las notas. En los pasos 5 a 8 la base rechaza la venta. Los pasos 9 a 11 no informan errores y la venta se guarda.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-564 — Código único

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-564)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Código único</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no puedan existir dos ventas con el mismo código.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR Venta (cod_venta único); D-300, D-315</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez (DNI 30111222), el empaquetado activo por unidades TOR001 (Tornillo 6 mm) y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar la venta VTA-00000001.</td></tr><tr><td>2</td><td>Guardar otra venta con el código VTA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La segunda venta se rechaza; queda una sola venta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-565 — Una reserva genera una sola venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-565)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una reserva genera una sola venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una reserva pueda asociarse a una sola venta, y que varias ventas puedan no tener reserva.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 paso 7; MR Venta (id_reserva único); D-293</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez (DNI 30111222), los productos activos TOR001 (empaquetado por unidades) y CEM001F (fraccionado por peso) y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001. Existe la reserva confirmada RVA-00000001 de Juan Pérez.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar una venta asociada a RVA-00000001.</td></tr><tr><td>2</td><td>Guardar otra venta asociada a RVA-00000001.</td></tr><tr><td>3</td><td>Guardar dos ventas sin reserva.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La segunda venta del paso 2 se rechaza. Las dos ventas del paso 3 se guardan.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-567 — Código siguiente: el más alto + 1

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-567)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Código siguiente: el más alto + 1</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el código siguiente sea el más alto + 1, cualquiera sea el estado o la fecha de las ventas, que ventas y reservas se numeren por separado y que, sin ventas ni reservas, sea el primero de cada una.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 11; MR Venta, Reserva; D-300, D-315</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Para los pasos 3 y 4, no existe ninguna venta ni reserva.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen las ventas VTA-00000001 (exitosa, 26/10/2026 10:00), VTA-00000002 (anulada, 26/10/2026 11:00) y VTA-00000004 (exitosa, 25/10/2026 09:00, la de fecha más antigua), y la reserva RVA-00000001.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el código siguiente de las ventas.</td></tr><tr><td>2</td><td>Pedir el código siguiente de las reservas.</td></tr><tr><td>3</td><td>En otra situación inicial, sin ventas ni reservas, pedir el código siguiente de las ventas.</td></tr><tr><td>4</td><td>Lo mismo, de las reservas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: VTA-00000005 (el más alto + 1, aunque VTA-00000004 sea la venta más antigua y no exista VTA-00000003) y RVA-00000002. Pasos 3 y 4: VTA-00000001 y RVA-00000001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-568 — El item guarda sus datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-568)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El item guarda sus datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un item con descuento guarde la copia de los datos del producto, el descuento y sus importes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 11; CO-84 (postcondiciones); MR ItemVenta; D-293, D-296, D-301</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, una venta exitosa VTA-00000001 de cajero1, los productos activos TOR001 (empaquetado por unidades), CEM001 (empaquetado por peso, bolsa de 25 kg), CEM001F (su fraccionado por peso) y CAB001F (fraccionado por unidades), y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar en VTA-00000001 un item de TOR001 con el descuento &quot;Verano&quot;: cantidad 10, precio unitario 100,00, porcentaje 20, subtotal 1000,00, monto del descuento 200,00, precio total 800,00, nombre &quot;Tornillo 6 mm&quot;, código &quot;TOR001&quot; y tipo &quot;Empaquetado&quot;.</td></tr><tr><td>2</td><td>Leer el item de la base.</td></tr><tr><td>3</td><td>Validar un item con un nombre de producto de 100 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El item tiene exactamente esos datos y pertenece a VTA-00000001. El paso 3 no informa errores.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-569 — Item sin descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-569)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Item sin descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un item sin descuento no tenga descuento asociado y tenga porcentaje y monto del descuento en 0, que no pueden quedar vacíos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR ItemVenta, ItemReserva; D-301, D-316</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez, la venta exitosa VTA-00000001 de cajero1, la reserva pendiente RVA-00000001 de Juan Pérez, los productos activos TOR001 (empaquetado por unidades), CEM001 (empaquetado por peso, bolsa de 25 kg), CEM001F (su fraccionado por peso), CAB001F (fraccionado por unidades) y LAT001 (empaquetado expirable por unidades), y los descuentos &quot;Verano&quot; (por plazo, 20 %) sobre TOR001 y &quot;Liquidación látex&quot; (por expiración, 30 %) sobre LAT001. Salvo que se indique otra cosa, el item es de 10 unidades de TOR001 a 100,00, sin descuento: subtotal 1000,00, porcentaje 0, monto 0,00 y total 1000,00. <b>El caso se ejecuta dos veces: con un item de la venta VTA-00000001 y con un item de la reserva RVA-00000001.</b></td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar un item de TOR001 sin descuento, con porcentaje 0 y monto del descuento 0,00.</td></tr><tr><td>2</td><td>Validar un item sin porcentaje.</td></tr><tr><td>3</td><td>Validar un item sin monto del descuento.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El paso 1 se guarda sin descuento, con porcentaje 0 y monto 0,00. Los pasos 2 y 3 informan el error en ese dato.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-570 — Datos obligatorios y largos máximos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-570)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos obligatorios y largos máximos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace un item al que le falta un dato obligatorio o con un texto más largo que el permitido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR ItemVenta, ItemReserva; D-296</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez, la venta exitosa VTA-00000001 de cajero1, la reserva pendiente RVA-00000001 de Juan Pérez, los productos activos TOR001 (empaquetado por unidades), CEM001 (empaquetado por peso, bolsa de 25 kg), CEM001F (su fraccionado por peso), CAB001F (fraccionado por unidades) y LAT001 (empaquetado expirable por unidades), y los descuentos &quot;Verano&quot; (por plazo, 20 %) sobre TOR001 y &quot;Liquidación látex&quot; (por expiración, 30 %) sobre LAT001. Salvo que se indique otra cosa, el item es de 10 unidades de TOR001 a 100,00, sin descuento: subtotal 1000,00, porcentaje 0, monto 0,00 y total 1000,00. <b>El caso se ejecuta dos veces: con un item de la venta VTA-00000001 y con un item de la reserva RVA-00000001.</b></td></tr>
<tr><th rowspan="13" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar un item sin venta (o sin reserva).</td></tr><tr><td>2</td><td>Lo mismo, sin producto.</td></tr><tr><td>3</td><td>Lo mismo, sin cantidad.</td></tr><tr><td>4</td><td>Lo mismo, sin precio unitario.</td></tr><tr><td>5</td><td>Lo mismo, sin subtotal.</td></tr><tr><td>6</td><td>Lo mismo, sin precio total.</td></tr><tr><td>7</td><td>Lo mismo, sin nombre del producto.</td></tr><tr><td>8</td><td>Lo mismo, sin código del producto.</td></tr><tr><td>9</td><td>Lo mismo, sin tipo de producto.</td></tr><tr><td>10</td><td>Lo mismo, con un nombre de producto de 101 caracteres.</td></tr><tr><td>11</td><td>Lo mismo, con un código de producto de 21 caracteres.</td></tr><tr><td>12</td><td>Lo mismo, con el tipo de producto &quot;Granel&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada paso informa el error en ese dato, y no se guarda ningún item.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-571 — Valores del item

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-571)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Valores del item</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los límites de la cantidad y de los importes del item, en la validación y en la base (los del porcentaje, en CP-585).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR ItemVenta, ItemReserva; D-317, D-322</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez, la venta exitosa VTA-00000001 de cajero1, la reserva pendiente RVA-00000001 de Juan Pérez, los productos activos TOR001 (empaquetado por unidades), CEM001 (empaquetado por peso, bolsa de 25 kg), CEM001F (su fraccionado por peso), CAB001F (fraccionado por unidades) y LAT001 (empaquetado expirable por unidades), y los descuentos &quot;Verano&quot; (por plazo, 20 %) sobre TOR001 y &quot;Liquidación látex&quot; (por expiración, 30 %) sobre LAT001. Salvo que se indique otra cosa, el item es de 10 unidades de TOR001 a 100,00, sin descuento: subtotal 1000,00, porcentaje 0, monto 0,00 y total 1000,00. <b>El caso se ejecuta dos veces: con un item de la venta VTA-00000001 y con un item de la reserva RVA-00000001.</b></td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar un item con cantidad 0.</td></tr><tr><td>2</td><td>Lo mismo, con cantidad -1.</td></tr><tr><td>3</td><td>Lo mismo, con precio unitario, subtotal, monto del descuento y precio total de -0,01, uno por vez.</td></tr><tr><td>4</td><td>Guardar sin validar items con: cantidad 0 (subtotal y total 0,00); cantidad -1 (subtotal y total -100,00); precio unitario -0,01 (subtotal y total -0,10); subtotal -0,01; monto del descuento -0,01; precio total -0,01. Uno por vez.</td></tr><tr><td>5</td><td>Validar y guardar sin validar un item con cantidad 1 (subtotal y total 100,00).</td></tr><tr><td>6</td><td>Validar y guardar sin validar un item con todos los importes en 0,00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los pasos 1 a 3 informan el error en ese dato. En el paso 4 la base rechaza cada item. En los pasos 5 y 6 no hay errores y el item se guarda.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-572 — Decimales de la cantidad según el producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-572)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Decimales de la cantidad según el producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la cantidad admita hasta dos decimales solo si el producto es fraccionado y se mide por peso, y que en cualquier otro caso sea entera.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 3; MR ItemVenta, ItemReserva; D-20, D-310, D-318</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez, la venta exitosa VTA-00000001 de cajero1, la reserva pendiente RVA-00000001 de Juan Pérez, los productos activos TOR001 (empaquetado por unidades), CEM001 (empaquetado por peso, bolsa de 25 kg), CEM001F (su fraccionado por peso), CAB001F (fraccionado por unidades) y LAT001 (empaquetado expirable por unidades), y los descuentos &quot;Verano&quot; (por plazo, 20 %) sobre TOR001 y &quot;Liquidación látex&quot; (por expiración, 30 %) sobre LAT001. Salvo que se indique otra cosa, el item es de 10 unidades de TOR001 a 100,00, sin descuento: subtotal 1000,00, porcentaje 0, monto 0,00 y total 1000,00. <b>El caso se ejecuta dos veces: con un item de la venta VTA-00000001 y con un item de la reserva RVA-00000001.</b> En cada paso, el subtotal y el total son la cantidad × 100,00.</td></tr>
<tr><th rowspan="9" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar un item de TOR001 con cantidad 1,5.</td></tr><tr><td>2</td><td>Lo mismo, de CEM001 (empaquetado por peso) con 1,5.</td></tr><tr><td>3</td><td>Lo mismo, de CAB001F (fraccionado por unidades) con 1,5.</td></tr><tr><td>4</td><td>Lo mismo, de CEM001F (fraccionado por peso) con 1,255.</td></tr><tr><td>5</td><td>Validar un item de TOR001 con cantidad 2.</td></tr><tr><td>6</td><td>Lo mismo, de CEM001 con 2.</td></tr><tr><td>7</td><td>Lo mismo, de CEM001F con 1,25.</td></tr><tr><td>8</td><td>Lo mismo, de CEM001F con 2.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los pasos 1 a 4 informan el error en la cantidad. Los pasos 5 a 8 no informan errores.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-573 — Un item de reserva genera un solo item de venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-573)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un item de reserva genera un solo item de venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un item de reserva pueda asociarse a un solo item de venta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 paso 7; MR ItemVenta (id_itemreserva único); D-293</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, una venta exitosa VTA-00000001 de cajero1, los productos activos TOR001 (empaquetado por unidades), CEM001 (empaquetado por peso, bolsa de 25 kg), CEM001F (su fraccionado por peso) y CAB001F (fraccionado por unidades), y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001. Existe la reserva RVA-00000001 de Juan Pérez con un item de TOR001.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar un item de venta asociado al item de la reserva.</td></tr><tr><td>2</td><td>Guardar otro item de venta asociado al mismo item de la reserva.</td></tr><tr><td>3</td><td>Guardar dos items de venta sin item de reserva.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El item del paso 2 se rechaza. Los dos del paso 3 se guardan.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-574 — Borrados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-574)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Borrados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los items se borren con su venta y que no puedan borrarse el producto, el usuario, el cliente, el descuento ni la reserva que usa una venta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR Venta, ItemVenta; D-320</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, una venta exitosa VTA-00000001 de cajero1, los productos activos TOR001 (empaquetado por unidades), CEM001 (empaquetado por peso, bolsa de 25 kg), CEM001F (su fraccionado por peso) y CAB001F (fraccionado por unidades), y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001. VTA-00000001 tiene un item de TOR001 con el descuento &quot;Verano&quot;; la venta VTA-00000002 es del cliente Juan Pérez y de la reserva RVA-00000001.</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Borrar de la base el producto TOR001.</td></tr><tr><td>2</td><td>Borrar el usuario cajero1.</td></tr><tr><td>3</td><td>Borrar el descuento &quot;Verano&quot;.</td></tr><tr><td>4</td><td>Borrar el cliente Juan Pérez.</td></tr><tr><td>5</td><td>Borrar la reserva RVA-00000001.</td></tr><tr><td>6</td><td>Borrar la venta VTA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los pasos 1 a 5 se rechazan y no se borra nada. En el paso 6 se borran la venta y su item.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-575 — La reserva guarda sus datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-575)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La reserva guarda sus datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una reserva guarde sus datos y su cliente, sin ganancia ni pérdida.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79 paso 4; CU-80; CU-124 paso 5; MR Reserva; D-293, D-297, D-299, D-311, D-314, D-399</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez (DNI 30111222), los productos activos TOR001 (empaquetado por unidades) y CEM001F (fraccionado por peso) y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar la reserva RVA-00000001 de Juan Pérez, el 26/10/2026 a las 9:00, con subtotal 1000,00, descuento total 200,00, precio total 800,00 y estado &quot;Pendiente&quot;.</td></tr><tr><td>2</td><td>Leer la reserva de la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La reserva tiene exactamente esos datos y no tiene ganancia ni pérdida.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-576 — Datos y opciones de la reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-576)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos y opciones de la reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la reserva exija su cliente y sus datos, que el estado solo admita sus opciones, que el precio no sea negativo y que el código sea único.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80, CU-81; RNF-09; MR Reserva; D-311, D-314, D-317</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez (DNI 30111222), los productos activos TOR001 (empaquetado por unidades) y CEM001F (fraccionado por peso) y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001.</td></tr>
<tr><th rowspan="12" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar una reserva sin cliente.</td></tr><tr><td>2</td><td>Lo mismo, sin código.</td></tr><tr><td>3</td><td>Lo mismo, sin fecha y hora.</td></tr><tr><td>4</td><td>Lo mismo, sin precio total.</td></tr><tr><td>5</td><td>Lo mismo, sin estado.</td></tr><tr><td>6</td><td>Lo mismo, con estado &quot;Exitosa&quot;.</td></tr><tr><td>7</td><td>Lo mismo, con precio total -0,01.</td></tr><tr><td>8</td><td>Guardar sin validar una reserva con precio total -0,01.</td></tr><tr><td>9</td><td>Guardar dos reservas con el código RVA-00000001.</td></tr><tr><td>10</td><td>Validar reservas con los estados &quot;Pendiente&quot;, &quot;Confirmada&quot; y &quot;Anulada&quot;.</td></tr><tr><td>11</td><td>Validar y guardar sin validar una reserva con precio total 0,00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los pasos 1 a 7 informan el error en ese dato. En el paso 8 la base rechaza la reserva y en el 9 rechaza la segunda. El paso 10 no informa errores. En el paso 11 no hay errores y la reserva se guarda.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-577 — El item de la reserva guarda sus datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-577)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El item de la reserva guarda sus datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el item de la reserva guarde la copia de los datos del producto, el descuento y sus importes, con y sin descuento. Las reglas de los valores se verifican con los dos items en la sección 5.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79 paso 4; MR ItemReserva; D-296, D-301, D-316, D-318</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez (DNI 30111222), los productos activos TOR001 (empaquetado por unidades) y CEM001F (fraccionado por peso) y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001. Existe la reserva RVA-00000001 de Juan Pérez.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar en RVA-00000001 un item de TOR001 con el descuento &quot;Verano&quot; (cantidad 10, precio unitario 100,00, porcentaje 20, subtotal 1000,00, monto 200,00, precio total 800,00).</td></tr><tr><td>2</td><td>Guardar un item de CEM001F sin descuento: cantidad 1,25, precio unitario 100,00, porcentaje 0, subtotal 125,00, monto 0,00 y precio total 125,00.</td></tr><tr><td>3</td><td>Leer los items de la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos items tienen exactamente esos datos y pertenecen a RVA-00000001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-578 — Borrados de la reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-578)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Borrados de la reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los items se borren con su reserva y que no puedan borrarse el cliente, el producto ni el descuento que usa una reserva.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR Reserva, ItemReserva; D-320</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez (DNI 30111222), los productos activos TOR001 (empaquetado por unidades) y CEM001F (fraccionado por peso) y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001. Existe la reserva RVA-00000001 de Juan Pérez con un item de TOR001. Para el paso 4, el item de RVA-00000001 tiene el descuento &quot;Verano&quot; (20 %).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Borrar de la base el cliente Juan Pérez.</td></tr><tr><td>2</td><td>Borrar el producto TOR001.</td></tr><tr><td>3</td><td>Borrar la reserva RVA-00000001.</td></tr><tr><td>4</td><td>En otra situación inicial, con el item de RVA-00000001 con el descuento &quot;Verano&quot;, borrar de la base &quot;Verano&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los pasos 1 y 2 se rechazan. En el paso 3 se borran la reserva y su item. Paso 4: se rechaza; el item de la reserva sigue con el descuento &quot;Verano&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-579 — La entrada del historial guarda sus datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-579)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La entrada del historial guarda sus datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una entrada del historial guarde el descuento, la venta y la copia de los datos del descuento y del producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-100 paso 3; MR HistorialDescuento; D-293, D-298</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, la venta exitosa VTA-00000001 con un item de TOR001 (10 unidades, 20 %), el descuento por plazo &quot;Verano&quot; (20 %) y el descuento por expiración &quot;Liquidación látex&quot; (30 %).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar una entrada de &quot;Verano&quot; en VTA-00000001: nombre del descuento &quot;Verano&quot;, registrada el 26/10/2026 a las 10:30, tipo &quot;Plazo&quot;, producto &quot;Tornillo 6 mm&quot;, código &quot;TOR001&quot;, porcentaje 20 y cantidad vendida 10.</td></tr><tr><td>2</td><td>Guardar una entrada de &quot;Liquidación látex&quot;, tipo &quot;Expiración&quot;, con cantidad vendida 2,5.</td></tr><tr><td>3</td><td>Leer las entradas de la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las dos entradas tienen exactamente esos datos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-580 — Datos y valores del historial

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-580)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos y valores del historial</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace una entrada a la que le falta un dato, con un texto demasiado largo o con un valor fuera de rango.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR HistorialDescuento; D-298, D-317</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, la venta exitosa VTA-00000001 con un item de TOR001 (10 unidades, 20 %), el descuento por plazo &quot;Verano&quot; (20 %) y el descuento por expiración &quot;Liquidación látex&quot; (30 %).</td></tr>
<tr><th rowspan="21" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar una entrada sin descuento.</td></tr><tr><td>2</td><td>Lo mismo, sin venta.</td></tr><tr><td>3</td><td>Lo mismo, sin nombre del descuento.</td></tr><tr><td>4</td><td>Lo mismo, sin fecha y hora.</td></tr><tr><td>5</td><td>Lo mismo, sin tipo.</td></tr><tr><td>6</td><td>Lo mismo, sin nombre del producto.</td></tr><tr><td>7</td><td>Lo mismo, sin código del producto.</td></tr><tr><td>8</td><td>Lo mismo, sin porcentaje.</td></tr><tr><td>9</td><td>Lo mismo, sin cantidad vendida.</td></tr><tr><td>10</td><td>Lo mismo, con un nombre del descuento de 51 caracteres.</td></tr><tr><td>11</td><td>Lo mismo, con un nombre del producto de 101 caracteres.</td></tr><tr><td>12</td><td>Lo mismo, con un código del producto de 21 caracteres.</td></tr><tr><td>13</td><td>Lo mismo, con el tipo &quot;Temporada&quot;.</td></tr><tr><td>14</td><td>Lo mismo, con porcentaje 0.</td></tr><tr><td>15</td><td>Lo mismo, con porcentaje 100.</td></tr><tr><td>16</td><td>Lo mismo, con cantidad vendida 0.</td></tr><tr><td>17</td><td>Guardar sin validar una entrada con porcentaje 0.</td></tr><tr><td>18</td><td>Lo mismo, con porcentaje 100.</td></tr><tr><td>19</td><td>Lo mismo, con cantidad vendida 0.</td></tr><tr><td>20</td><td>Validar y guardar sin validar entradas con porcentaje 1 y 99.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los pasos 1 a 16 informan el error en ese dato. En los pasos 17 a 19 la base rechaza la entrada. En el paso 20 no hay errores y las entradas se guardan.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-581 — El historial protege su descuento y su venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-581)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El historial protege su descuento y su venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no puedan borrarse el descuento ni la venta de una entrada del historial.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR HistorialDescuento; D-320</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, la venta exitosa VTA-00000001 con un item de TOR001 (10 unidades, 20 %), el descuento por plazo &quot;Verano&quot; (20 %) y el descuento por expiración &quot;Liquidación látex&quot; (30 %). Existe una entrada de &quot;Liquidación látex&quot; en VTA-00000001 (ningún item usa ese descuento).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Borrar de la base el descuento &quot;Liquidación látex&quot;.</td></tr><tr><td>2</td><td>Borrar la venta VTA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos pasos se rechazan y la entrada sigue existiendo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-582 — Formato de los códigos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-582)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Formato de los códigos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el código de la venta sea &quot;VTA-&quot; y ocho dígitos, y el de la reserva &quot;RVA-&quot; y ocho dígitos, sin nada antes ni después, en la validación y en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR Venta, Reserva; D-300, D-315, D-326</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez (DNI 30111222), los productos activos TOR001 (empaquetado por unidades) y CEM001F (fraccionado por peso) y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001.</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar ventas con los códigos &quot;hola&quot;, &quot;VTA-1&quot;, &quot;VTA-000000001&quot; (nueve dígitos), &quot;VTA-0000000A&quot;, &quot;vta-00000001&quot;, &quot;RVA-00000001&quot;, &quot; VTA-00000001&quot; (con un espacio adelante) y &quot;VTA-00000001&quot; seguido de un salto de línea, uno por vez.</td></tr><tr><td>2</td><td>Guardar sin validar cada venta del paso 1.</td></tr><tr><td>3</td><td>Validar reservas con los códigos &quot;hola&quot;, &quot;RVA-0000001&quot; (siete dígitos), &quot;VTA-00000001&quot; y &quot;RVA-00000001&quot; seguido de un salto de línea, uno por vez.</td></tr><tr><td>4</td><td>Guardar sin validar cada reserva del paso 3.</td></tr><tr><td>5</td><td>Validar y guardar sin validar ventas con los códigos &quot;VTA-00000001&quot; y &quot;VTA-99999999&quot;.</td></tr><tr><td>6</td><td>Validar y guardar sin validar reservas con los códigos &quot;RVA-00000001&quot; y &quot;RVA-99999999&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los pasos 1 y 3 informan el error solo en el código. En los pasos 2 y 4 la base rechaza cada una. En los pasos 5 y 6 no hay errores y se guardan.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-583 — Los importes del item cuadran

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-583)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los importes del item cuadran</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el subtotal sea el precio unitario × la cantidad, el monto del descuento sea el subtotal × el porcentaje / 100 (los dos redondeados a dos decimales, hacia arriba en el medio) y el precio total sea el subtotal − el monto, en la validación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 11; MR ItemVenta, ItemReserva; D-301, D-322</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez, la venta exitosa VTA-00000001 de cajero1, la reserva pendiente RVA-00000001 de Juan Pérez, los productos activos TOR001 (empaquetado por unidades), CEM001 (empaquetado por peso, bolsa de 25 kg), CEM001F (su fraccionado por peso), CAB001F (fraccionado por unidades) y LAT001 (empaquetado expirable por unidades), y los descuentos &quot;Verano&quot; (por plazo, 20 %) sobre TOR001 y &quot;Liquidación látex&quot; (por expiración, 30 %) sobre LAT001. Salvo que se indique otra cosa, el item es de 10 unidades de TOR001 a 100,00, sin descuento: subtotal 1000,00, porcentaje 0, monto 0,00 y total 1000,00. <b>El caso se ejecuta dos veces: con un item de la venta VTA-00000001 y con un item de la reserva RVA-00000001.</b> En el item de la reserva con el descuento por expiración, la fecha del lote es 30/10/2026 (D-480, paso 5 de clientes: un item de reserva con descuento por expiración tiene la fecha de su lote).</td></tr>
<tr><th rowspan="10" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar un item de TOR001 sin descuento con subtotal y total 999,99.</td></tr><tr><td>2</td><td>Lo mismo, con &quot;Verano&quot; (20 %), monto 199,99 y total 800,01.</td></tr><tr><td>3</td><td>Lo mismo, sin descuento, con subtotal 1000,00 y total 999,99.</td></tr><tr><td>4</td><td>Lo mismo, con &quot;Verano&quot; (20 %), monto 200,00 y total 1000,00 (sin restar el monto).</td></tr><tr><td>5</td><td>Validar un item de CEM001F sin descuento: cantidad 1,25, precio unitario 10,10, subtotal y total 12,62 (1,25 × 10,10 = 12,625).</td></tr><tr><td>6</td><td>Validar un item de LAT001 con &quot;Liquidación látex&quot; (30 %): cantidad 1, precio unitario 10,15, subtotal 10,15, monto 3,04 y total 7,11 (10,15 × 30 / 100 = 3,045).</td></tr><tr><td>7</td><td>Validar un item de TOR001 con &quot;Verano&quot; (20 %): subtotal 1000,00, monto 200,00 y total 800,00.</td></tr><tr><td>8</td><td>Validar el item de CEM001F del paso 5 con subtotal y total 12,63.</td></tr><tr><td>9</td><td>Validar el item de LAT001 del paso 6 con monto 3,05 y total 7,10.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El paso 1 informa el error solo en el subtotal; el 2, solo en el monto; el 3 y el 4, solo en el precio total; el 5, solo en el subtotal, y el 6, solo en el monto. Los pasos 7 a 9 no informan errores.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-584 — Los importes del item cuadran en la base

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-584)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los importes del item cuadran en la base</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la base rechace un item cuyos importes no cuadran, con el mismo redondeo que la validación, aunque se guarde sin validar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR ItemVenta, ItemReserva; D-301, D-322</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez, la venta exitosa VTA-00000001 de cajero1, la reserva pendiente RVA-00000001 de Juan Pérez, los productos activos TOR001 (empaquetado por unidades), CEM001 (empaquetado por peso, bolsa de 25 kg), CEM001F (su fraccionado por peso), CAB001F (fraccionado por unidades) y LAT001 (empaquetado expirable por unidades), y los descuentos &quot;Verano&quot; (por plazo, 20 %) sobre TOR001 y &quot;Liquidación látex&quot; (por expiración, 30 %) sobre LAT001. Salvo que se indique otra cosa, el item es de 10 unidades de TOR001 a 100,00, sin descuento: subtotal 1000,00, porcentaje 0, monto 0,00 y total 1000,00. <b>El caso se ejecuta dos veces: con un item de la venta VTA-00000001 y con un item de la reserva RVA-00000001.</b></td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar sin validar cada item de los pasos 1 a 6 de CP-583, uno por vez.</td></tr><tr><td>2</td><td>Guardar sin validar el item de TOR001 con &quot;Verano&quot; del paso 7 de CP-583.</td></tr><tr><td>3</td><td>Lo mismo, el de CEM001F del paso 8.</td></tr><tr><td>4</td><td>Lo mismo, el de LAT001 del paso 9.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En el paso 1 la base rechaza cada item. En los pasos 2 a 4 el item se guarda.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-585 — Descuento y porcentaje del item

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-585)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descuento y porcentaje del item</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un item sin descuento tenga porcentaje 0 y uno con descuento tenga porcentaje de 1 a 99, en la validación y en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR ItemVenta, ItemReserva; D-316, D-317, D-323</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez, la venta exitosa VTA-00000001 de cajero1, la reserva pendiente RVA-00000001 de Juan Pérez, los productos activos TOR001 (empaquetado por unidades), CEM001 (empaquetado por peso, bolsa de 25 kg), CEM001F (su fraccionado por peso), CAB001F (fraccionado por unidades) y LAT001 (empaquetado expirable por unidades), y los descuentos &quot;Verano&quot; (por plazo, 20 %) sobre TOR001 y &quot;Liquidación látex&quot; (por expiración, 30 %) sobre LAT001. Salvo que se indique otra cosa, el item es de 10 unidades de TOR001 a 100,00, sin descuento: subtotal 1000,00, porcentaje 0, monto 0,00 y total 1000,00. <b>El caso se ejecuta dos veces: con un item de la venta VTA-00000001 y con un item de la reserva RVA-00000001.</b></td></tr>
<tr><th rowspan="11" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar un item de TOR001 sin descuento con porcentaje 20, monto 200,00 y total 800,00.</td></tr><tr><td>2</td><td>Lo mismo, con &quot;Verano&quot; y porcentaje 0 (monto 0,00, total 1000,00).</td></tr><tr><td>3</td><td>Lo mismo, con &quot;Verano&quot; y porcentaje -1 (monto -10,00, total 1010,00).</td></tr><tr><td>4</td><td>Lo mismo, con &quot;Verano&quot; y porcentaje 100 (monto 1000,00, total 0,00).</td></tr><tr><td>5</td><td>Guardar sin validar el item del paso 1.</td></tr><tr><td>6</td><td>Lo mismo, el del paso 2.</td></tr><tr><td>7</td><td>Lo mismo, el del paso 3.</td></tr><tr><td>8</td><td>Lo mismo, el del paso 4.</td></tr><tr><td>9</td><td>Validar y guardar sin validar un item con &quot;Verano&quot; y porcentaje 1 (monto 10,00, total 990,00).</td></tr><tr><td>10</td><td>Lo mismo, con porcentaje 99 (monto 990,00, total 10,00).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los pasos 1, 2 y 4 informan el error solo en el porcentaje; el paso 3, en el porcentaje y en el monto (negativo). En los pasos 5 a 8 la base rechaza el item. En los pasos 9 y 10 no hay errores y el item se guarda.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-586 — Total de la venta: subtotal − descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-586)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Total de la venta: subtotal − descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el precio total de la venta sea el subtotal menos el descuento total, en la validación y en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 11; MR Venta; D-301, D-324</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez (DNI 30111222), el empaquetado activo por unidades TOR001 (Tornillo 6 mm) y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001.</td></tr>
<tr><th rowspan="9" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar una venta con subtotal 1000,00, descuento total 100,00 y precio total 5000,00.</td></tr><tr><td>2</td><td>Lo mismo, con precio total 899,99.</td></tr><tr><td>3</td><td>Lo mismo, con precio total 1000,00 (sin restar el descuento).</td></tr><tr><td>4</td><td>Guardar sin validar la venta del paso 1.</td></tr><tr><td>5</td><td>Lo mismo, la del paso 2.</td></tr><tr><td>6</td><td>Lo mismo, la del paso 3.</td></tr><tr><td>7</td><td>Validar una venta con subtotal 1000,00, descuento total 100,00 y precio total 900,00.</td></tr><tr><td>8</td><td>Guardar sin validar la venta del paso 7.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los pasos 1 a 3 informan el error solo en el precio total. En los pasos 4 a 6 la base rechaza la venta. El paso 7 no informa errores y en el paso 8 la venta se guarda.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-587 — Ganancia y pérdida de la venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-587)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ganancia y pérdida de la venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una venta no tenga ganancia y pérdida a la vez, en la validación y en la base, y que una venta anulada conserve la ganancia o la pérdida que tuvo al venderse.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 13; CU-77 paso 6; RF-13; MR Venta; D-302, D-325, D-1053</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez (DNI 30111222), el empaquetado activo por unidades TOR001 (Tornillo 6 mm) y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001. Las ventas anuladas, con la fecha de anulación 28/10/2026 a las 10:00.</td></tr>
<tr><th rowspan="8" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar una venta exitosa con ganancia 200,00 y pérdida 300,00.</td></tr><tr><td>2</td><td>Guardar sin validar la venta del paso 1.</td></tr><tr><td>3</td><td>Validar y guardar sin validar una venta exitosa con ganancia 0,00 y pérdida 300,00.</td></tr><tr><td>4</td><td>Lo mismo, una venta exitosa con ganancia 200,00 y pérdida 0,00.</td></tr><tr><td>5</td><td>Lo mismo, una venta anulada por &quot;Devolución&quot; con ganancia 200,00, pérdida 0,00 y pérdida por anulación 0,00.</td></tr><tr><td>6</td><td>Lo mismo, una venta anulada por &quot;Mercadería defectuosa&quot; con ganancia 200,00, pérdida 0,00 y pérdida por anulación 700,00.</td></tr><tr><td>7</td><td>Lo mismo, una venta anulada por &quot;Otro&quot; con ganancia 0,00, pérdida 300,00 y pérdida por anulación 1200,00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El paso 1 informa el error solo en la pérdida y en el paso 2 la base rechaza la venta. Los pasos 3 a 7 no informan errores y la venta se guarda.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-588 — Las opciones se controlan en la base

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-588)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las opciones se controlan en la base</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la base rechace un valor que no es una de las opciones (o está vacío) en el método de pago, el estado y la razón de anulación de la venta, el estado de la reserva, el tipo de producto de los items y el tipo de descuento del historial, aunque se guarde sin validar, y que acepte cada opción.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR (enums metodo_pago, estado_venta_reserva, razon_anulacion, tipo_producto, tipo_descuento); D-295, D-309, D-311, D-327</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez, la venta exitosa VTA-00000001 de cajero1, la reserva pendiente RVA-00000001 de Juan Pérez, los productos activos TOR001 (empaquetado por unidades), CEM001 (empaquetado por peso, bolsa de 25 kg), CEM001F (su fraccionado por peso), CAB001F (fraccionado por unidades) y LAT001 (empaquetado expirable por unidades), y los descuentos &quot;Verano&quot; (por plazo, 20 %) sobre TOR001 y &quot;Liquidación látex&quot; (por expiración, 30 %) sobre LAT001. Salvo que se indique otra cosa, el item es de 10 unidades de TOR001 a 100,00, sin descuento: subtotal 1000,00, porcentaje 0, monto 0,00 y total 1000,00. <b>El caso se ejecuta dos veces: con un item de la venta VTA-00000001 y con un item de la reserva RVA-00000001.</b> La venta VTA-00000001 tiene un item de TOR001 con &quot;Verano&quot;. Los pasos 5 y 6 se ejecutan con los dos items.</td></tr>
<tr><th rowspan="9" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar sin validar ventas con método de pago &quot;Tarjeta&quot; y vacío, estado &quot;Pendiente&quot; y vacío, y anulada (ganancia 0,00, pérdida 700,00) con razón &quot;Reembolso&quot;, una por vez.</td></tr><tr><td>2</td><td>Guardar sin validar ventas con método de pago &quot;Mercado Pago&quot; y &quot;Efectivo&quot;, estado &quot;Exitosa&quot;, y anuladas por &quot;Devolución&quot;, &quot;Mercadería defectuosa&quot; y &quot;Otro&quot;, una por vez.</td></tr><tr><td>3</td><td>Guardar sin validar reservas con estado &quot;Exitosa&quot; y vacío.</td></tr><tr><td>4</td><td>Guardar sin validar reservas con los estados &quot;Pendiente&quot;, &quot;Confirmada&quot; y &quot;Anulada&quot;.</td></tr><tr><td>5</td><td>Guardar sin validar items con tipo de producto &quot;Granel&quot; y vacío.</td></tr><tr><td>6</td><td>Guardar sin validar items con tipo de producto &quot;Empaquetado&quot; y &quot;Fraccionado&quot;.</td></tr><tr><td>7</td><td>Guardar sin validar entradas del historial con tipo &quot;Temporada&quot; y vacío.</td></tr><tr><td>8</td><td>Guardar sin validar entradas del historial con tipo &quot;Plazo&quot; y &quot;Expiración&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los pasos 1, 3, 5 y 7 la base rechaza cada una. En los pasos 2, 4, 6 y 8 se guardan.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-589 — No se borran el cliente ni el item de reserva de una venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-589)</th></tr>
<tr><th align="left">Título</th><td colspan="2">No se borran el cliente ni el item de reserva de una venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una venta impida borrar su cliente aunque el cliente no tenga reservas, y que un item de la venta impida borrar el item de la reserva del que viene.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR Venta, ItemVenta; D-320</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, una venta exitosa VTA-00000001 de cajero1, los productos activos TOR001 (empaquetado por unidades), CEM001 (empaquetado por peso, bolsa de 25 kg), CEM001F (su fraccionado por peso) y CAB001F (fraccionado por unidades), y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001. Juan Pérez no tiene reservas. Para el paso 2 existe la reserva RVA-00000001 de Juan Pérez con un item de TOR001, y VTA-00000001 tiene un item de TOR001 asociado a ese item de la reserva.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar una venta de cajero1 con el cliente Juan Pérez y borrar de la base el cliente Juan Pérez.</td></tr><tr><td>2</td><td>Borrar de la base el item de la reserva RVA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos pasos se rechazan: el cliente sigue en la venta y el item de la venta sigue asociado al item de la reserva.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-605 — Arma la venta con sus items y sus importes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-605)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Arma la venta con sus items y sus importes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que armar la venta calcule cada item con la copia de los datos del producto, el descuento que le corresponde y sus importes, y los totales de la venta, sin guardar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 pasos 2 a 5; CO-84 (postcondiciones); RNF-04; D-301, D-303, D-331</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar el 27/10/2026 la venta con 2 unidades de TOR001 y 2,5 kg de CEM001F.</td></tr><tr><td>2</td><td>Consultar en la base las ventas, los items y el stock de los dos productos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la venta tiene dos items, en el orden de carga. TOR001: 2 unidades a 224,00, subtotal 448,00, descuento &quot;Primavera&quot; con 20 %, monto 89,60, total 358,40, nombre &quot;Tornillo 6 mm&quot;, código TOR001, tipo &quot;Empaquetado&quot;. CEM001F: 2,5 kg a 89,60, subtotal 224,00, sin descuento, porcentaje 0, monto 0,00, total 224,00, tipo &quot;Fraccionado&quot;. La venta tiene subtotal 672,00 (la suma de los subtotales), descuento total 89,60 (la suma de los montos) y total 582,40. Paso 2: no hay ventas ni items guardados; TOR001 sigue con 40 y CEM001F con 50 kg.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-606 — Un producto cargado dos veces se suma en un solo item

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-606)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto cargado dos veces se suma en un solo item</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si un producto se carga más de una vez, sus cantidades se sumen en un solo item, en el lugar de la primera carga.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 5; D-331</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar la venta con 1 unidad de TOR001, 1 kg de CEM001F y 2 unidades de TOR001, en ese orden.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La venta tiene dos items: primero TOR001 con 3 unidades (subtotal 672,00, monto 134,40, total 537,60) y después CEM001F con 1 kg (89,60).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-607 — Un producto con unidades a distintos descuentos se parte en dos items

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-607)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto con unidades a distintos descuentos se parte en dos items</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las unidades de un producto que reciben descuentos distintos se carguen en items separados, primero el de mayor porcentaje.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 4; RNF-05; D-303, D-331</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Existe además LAT001 (Látex interior 4 L, empaquetado expirable por unidades, precio de compra 100,00, precio de venta 224,00) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación). LAT001 tiene stock 16, en el lote A de 6 unidades que vence el 30/10/2026 (en 3 días) y el lote B de 10 que vence el 06/12/2026 (en 40 días).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar la venta con 10 unidades de LAT001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La venta tiene dos items de LAT001: primero 6 unidades con &quot;Liquidación látex&quot; (30 %): subtotal 1344,00, monto 403,20, total 940,80; después 4 unidades sin descuento: subtotal y total 896,00. La venta tiene subtotal 2240,00, descuento total 403,20 y total 1836,80.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-608 — Una venta sin productos se rechaza

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-608)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una venta sin productos se rechaza</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda armar ni registrar una venta sin productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 8 y excepción 8b; CO-85 (precondición); D-331, D-332</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar una venta sin productos.</td></tr><tr><td>2</td><td>Registrar como cajero1, en efectivo, una venta sin items.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos se rechaza, con el error en los productos. No se registra ninguna venta ni ningún item, y el stock y los lotes no cambian.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-609 — Un producto que no existe o está dado de baja no se encuentra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-609)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto que no existe o está dado de baja no se encuentra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda cargar un código que no corresponde a ningún producto activo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 4; CO-84 (precondición); D-310, D-331</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar la venta con 1 unidad del código XYZ999, que no existe.</td></tr><tr><td>2</td><td>Dar de baja TOR001 y armar la venta con 1 unidad de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos se rechaza, con el error en el código cargado (XYZ999 y TOR001).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-610 — Un producto sin precio de venta se rechaza

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-610)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto sin precio de venta se rechaza</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda cargar un producto con precio de venta 0.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 4; D-335</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Existe además el empaquetado activo PIN001 (Pincel 2&quot;), con precio de compra 0,00 (precio de venta 0,00) y stock 5.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar la venta con 1 unidad de PIN001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza, con el error en PIN001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-611 — Cantidades válidas e inválidas según el producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-611)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cantidades válidas e inválidas según el producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la cantidad sea mayor a 0 y entera, salvo en un producto fraccionado medido por peso, que admite hasta dos decimales.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 2, paso 8 y excepción 8c; D-310, D-318, D-331</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Existen además la bolsa CEM001 (empaquetado por peso, stock 10) y CAB001F (fraccionado por unidades, stock 100).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar ventas con TOR001 con 0, −1 y 1,5 unidades; con CEM001 con 1,5; con CEM001F con 2,555 kg y con CAB001F con 1,5, una por vez.</td></tr><tr><td>2</td><td>Armar ventas con CEM001F con 2,55 kg y 0,01 kg, con CEM001 con 1 y con TOR001 con 1, una por vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza cada una, con el error en el código del producto. Paso 2: se arma cada una.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-612 — La cantidad no puede superar el stock

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-612)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La cantidad no puede superar el stock</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la cantidad de cada producto no supere su stock, y que el error informe las unidades existentes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 8 y excepción 8a; D-308, D-331</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar ventas con 41 unidades de TOR001 y con 50,01 kg de CEM001F, una por vez.</td></tr><tr><td>2</td><td>Armar ventas con 40 unidades de TOR001 y con 50 kg de CEM001F, una por vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza cada una, con el error en el código del producto; el mensaje informa las unidades existentes (40 y 50). Paso 2: se arma cada una.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-613 — Se informan todos los errores a la vez

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-613)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Se informan todos los errores a la vez</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si varios productos tienen errores, se informen todos juntos, cada uno en el código de su producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 8c; D-331</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Existe además PIN001, con precio de venta 0,00 y stock 5.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar la venta con 0 unidades de TOR001, 1 de XYZ999 (no existe) y 1 de PIN001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza, con un error en TOR001, uno en XYZ999 y uno en PIN001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-614 — Los lotes vencidos se eliminan antes de armar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-614)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los lotes vencidos se eliminan antes de armar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la tarea diaria todavía no eliminó un lote vencido, armar la venta lo elimine primero: sus unidades salen del stock y no se venden.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-303, D-336</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Existe además LAT001 (Látex interior 4 L, empaquetado expirable por unidades, precio de compra 100,00, precio de venta 224,00) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación). LAT001 tiene stock 9, en un lote de 3 unidades que venció el 26/10/2026 (todavía sin eliminar) y uno de 6 que vence el 29/10/2026.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar la venta con 9 unidades de LAT001.</td></tr><tr><td>2</td><td>Consultar los lotes y el stock de LAT001.</td></tr><tr><td>3</td><td>Armar la venta con 6 unidades de LAT001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza, con el error en LAT001 que informa 6 unidades existentes. Paso 2: el lote vencido ya no está; queda el de 6 y el stock es 6. Paso 3: la venta tiene un item de 6 unidades con &quot;Liquidación látex&quot; (30 %).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-615 — Registra la venta con sus items, el stock y la ganancia

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-615)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Registra la venta con sus items, el stock y la ganancia</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que registrar la venta guarde la venta y sus items, descuente el stock y calcule la ganancia, y que cada venta registrada tome el código siguiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 pasos 11 a 13 y postcondición; CO-85, CO-86 (postcondiciones); RF-12; D-300, D-301, D-302, D-315, D-324, D-332, D-337</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Se armó el 27/10/2026 la venta con 2 unidades de TOR001 y 2,5 kg de CEM001F (la del CP-605).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar esa venta como cajero1, en efectivo, con el comentario &quot;Paga con billete grande&quot;, el 27/10/2026 a las 10:30.</td></tr><tr><td>2</td><td>Leer de la base la venta, sus items y el stock de los dos productos.</td></tr><tr><td>3</td><td>En otra situación inicial, sin la venta armada, registrar dos ventas de 1 unidad de TOR001, una después de la otra.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: La venta VTA-00000001 queda &quot;Exitosa&quot;, de cajero1, sin cliente ni reserva, del 27/10/2026 a las 10:30, en efectivo, con el comentario, sin razón ni notas de anulación; subtotal 672,00, descuento total 89,60 y total 582,40. Sus dos items son los que se armaron (CP-605). Ganancia 282,40 (582,40 − 200,00 de TOR001 − 100,00 de los 2,5 kg de CEM001F, a 1000,00 ÷ 25 el kg) y pérdida 0,00. TOR001 queda con 38 y CEM001F con 47,5 kg; la bolsa CEM001 sigue con 10. Paso 3: la primera es VTA-00000001 y la segunda VTA-00000002.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-616 — Lo registrado no cambia si cambian el producto o el descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-616)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo registrado no cambia si cambian el producto o el descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la venta y la entrada del historial de descuentos conserven la copia de los datos del producto y del descuento tal como estaban al registrarla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 11 y postcondición; CU-78 paso 4; CU-100 pasos 1 a 4 y postcondición; RNF-05; D-298, D-332, D-343</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar una venta de 2 unidades de TOR001.</td></tr><tr><td>2</td><td>Cambiar el nombre de TOR001 a &quot;Tornillo 6 mm zincado&quot; y su precio de compra a 200,00, y el porcentaje de &quot;Primavera&quot; a 50.</td></tr><tr><td>3</td><td>Leer de la base la venta y su item.</td></tr><tr><td>4</td><td>Con otra venta de 2 unidades de TOR001, cambiar el nombre de &quot;Primavera&quot; a &quot;Primavera 2026&quot; y su porcentaje a 50, y el nombre de TOR001 a &quot;Tornillo 6 mm zincado&quot;; leer de la base la entrada del historial.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 3: El item sigue con el nombre &quot;Tornillo 6 mm&quot;, precio unitario 224,00, 20 %, monto 89,60 y total 358,40; la venta sigue con total 358,40 y ganancia 158,40. Paso 4: la entrada sigue con el nombre &quot;Primavera&quot;, el porcentaje 20 y el producto &quot;Tornillo 6 mm&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-618 — Método de pago y comentario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-618)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Método de pago y comentario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el método de pago sea obligatorio y una de sus opciones, y que el comentario sea opcional y de hasta 200 caracteres.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias) y valores límite</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 pasos 6 y 8, excepciones 8b y 8c; CO-85; D-319, D-332</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar ventas de 1 unidad de TOR001 con método de pago &quot;Tarjeta&quot; y vacío, y con un comentario de 201 caracteres, una por vez.</td></tr><tr><td>2</td><td>Registrar una venta de 1 unidad de TOR001 con Mercado Pago y comentario vacío, y otra en efectivo con un comentario de 200 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza cada una, con el error en el método de pago o en el comentario; no se registra ninguna y TOR001 sigue con 40. Paso 2: se registran las dos; la de Mercado Pago queda sin comentario (nulo) y la otra con los 200 caracteres.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-619 — Una venta con total menor al costo registra pérdida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-619)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una venta con total menor al costo registra pérdida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el total cobrado es menor que el precio de compra de la mercadería, la ganancia quede en 0 y la diferencia se registre como pérdida.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 13; D-302, D-332</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Existe además el descuento por plazo &quot;Liquidación total&quot; (60 %, del 01/10 al 31/10) sobre TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar y registrar una venta de 1 unidad de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El item tiene &quot;Liquidación total&quot; (60 %): subtotal 224,00, monto 134,40, total 89,60. La venta queda con ganancia 0,00 y pérdida 10,40 (100,00 − 89,60).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-620 — El costo se redondea una sola vez, al final

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-620)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El costo se redondea una sola vez, al final</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el precio de compra de la mercadería se calcule sin redondear cada item y se redondee una sola vez, a dos decimales, al final.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 13; D-302, D-337</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Existen además CAB001F y CAB002F, fraccionados por unidades de cajas de 3 unidades (precio de compra de la caja 1000,00; precio de venta de la unidad 746,67), con stock 3 cada uno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar y registrar una venta de 1 unidad de CAB001F y 1 de CAB002F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Total 1493,34. El costo es 1000 ÷ 3 + 1000 ÷ 3 = 666,666…, que se redondea a 666,67; la ganancia es 826,67 (redondeando cada item daría 826,68).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-621 — Al registrar se descuentan los lotes desde el que vence primero

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-621)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al registrar se descuentan los lotes desde el que vence primero</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al registrar la venta de un producto con lotes, las unidades se descuenten desde el lote que vence primero y el descuento por expiración actualice su estado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 12; RNF-05; D-303, D-332</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Existe además LAT001 (Látex interior 4 L, empaquetado expirable por unidades, precio de compra 100,00, precio de venta 224,00) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación). LAT001 tiene stock 16, en el lote A de 6 unidades que vence el 30/10/2026 (en 3 días) y el lote B de 10 que vence el 06/12/2026 (en 40 días).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar y registrar una venta de 10 unidades de LAT001.</td></tr><tr><td>2</td><td>Leer de la base la venta, sus items, los lotes y el stock de LAT001, y el estado de &quot;Liquidación látex&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La venta tiene los dos items del CP-607, total 1836,80 y ganancia 836,80 (costo 1000,00). El lote A ya no existe y el B queda con 6 unidades; LAT001 queda con stock 6. &quot;Liquidación látex&quot; queda &quot;Inactivo&quot;: ningún lote vence dentro de la anticipación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-622 — Una venta que deja el stock bajo el umbral inicia la reposición

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-622)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una venta que deja el stock bajo el umbral inicia la reposición</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la venta deja el stock de un producto por debajo de su umbral, se inicie la reposición automática, una vez confirmada la venta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 12; D-41, D-332</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026. Hay un oyente de prueba en el anuncio de operaciones; las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Distribuidora Pérez S.R.L., activo, con T-40 &quot;Tornillos 6x40&quot; (TOR001, 900,00) en su catálogo.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar y registrar una venta de 30 unidades de TOR001.</td></tr><tr><td>2</td><td>Armar y registrar una venta de 1 unidad de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: TOR001 queda con 10, igual al umbral, y no se anuncia &quot;Reposición automática&quot;. Paso 2: queda con 9 y se registra una consulta automática, a Pérez, con TOR001 por su cantidad de reposición.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-623 — Si algo cambió desde que se armó, no se registra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-623)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si algo cambió desde que se armó, no se registra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al confirmar, se vuelva a armar la venta con los datos de ese momento y que, si algo cambió (también un item mostrado, aunque el total sea el mismo), no se registre nada, ni entradas en el historial de descuentos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 pasos 8 y 9, excepción 8a; RNF-04; CU-100 pasos 1 a 4 y postcondición; RNF-05; D-308, D-332, D-334, D-343</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. En cada paso se parte de la venta recién armada con 2 unidades de TOR001. Para los pasos 9 y 10, la venta armada tiene 2 unidades de TOR001 y 2,5 kg de CEM001F (la del CP-605).</td></tr>
<tr><th rowspan="11" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar el precio de compra de TOR001 a 110,00 y registrar la venta.</td></tr><tr><td>2</td><td>Cambiar el nombre de TOR001 a &quot;Tornillo 6 mm zincado&quot; y registrar la venta.</td></tr><tr><td>3</td><td>Cambiar la fórmula a ganancia 110 % (factor 2,31) y registrar la venta.</td></tr><tr><td>4</td><td>Desactivar &quot;Primavera&quot; y registrar la venta.</td></tr><tr><td>5</td><td>Crear el descuento por plazo &quot;Black Friday&quot; (25 %, del 01/10 al 30/11) sobre TOR001 y registrar la venta.</td></tr><tr><td>6</td><td>Crear el descuento por plazo &quot;Octubre&quot; (20 %, del 01/10 al 31/10) sobre TOR001, dar de baja &quot;Primavera&quot; y registrar la venta.</td></tr><tr><td>7</td><td>Registrar otra venta de 39 unidades de TOR001 y después registrar la venta.</td></tr><tr><td>8</td><td>Dar de baja TOR001 y registrar la venta.</td></tr><tr><td>9</td><td>Con la venta armada de 2 unidades de TOR001 y 2,5 kg de CEM001F, cambiar en los items mostrados el precio unitario de TOR001 a 230,00, sin cambiar ningún importe, y registrar la venta.</td></tr><tr><td>10</td><td>Lo mismo, cambiando la cantidad de CEM001F a 2,4 kg.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 6: se rechaza porque la venta cambió (en el paso 2 cambia solo el nombre y en el 6 solo el descuento, con el mismo porcentaje e importes). Paso 7: se rechaza con el error en TOR001, que informa 1 unidad existente. Paso 8: se rechaza con el error en TOR001. En todos los pasos no se registra la venta y el stock de TOR001 no cambia por ella. Pasos 9 y 10: se rechaza porque la venta cambió, aunque el total sea el mismo; no se registra ningún item y el stock y los lotes no cambian. En los pasos 4 y 7, la venta rechazada no deja entradas en el historial de descuentos (en el paso 7, la única entrada es la de la venta de 39 unidades).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-625 — Un lote que vence entre el armado y el registro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-625)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un lote que vence entre el armado y el registro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al registrar, se eliminen los lotes vencidos y se vuelva a calcular el descuento, y que si la venta se rechaza no quede nada modificado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-303, D-334, D-336</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Existe además LAT001 (Látex interior 4 L, empaquetado expirable por unidades, precio de compra 100,00, precio de venta 224,00) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación). LAT001 tiene stock 8, en un lote de 2 unidades que vence el 27/10/2026 y uno de 6 que vence el 06/12/2026. Se armó el 27/10/2026 la venta con 2 unidades de LAT001 (con &quot;Liquidación látex&quot;, 30 %).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar la venta el 28/10/2026 a las 8:00.</td></tr><tr><td>2</td><td>Consultar los lotes y el stock de LAT001.</td></tr><tr><td>3</td><td>Armar la venta con 2 unidades de LAT001 el 28/10/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza porque la venta cambió (las 2 unidades ya no tienen descuento). Paso 2: los lotes y el stock no cambiaron (8, el lote del 27/10 sigue): al rechazarse, se deshace todo. Paso 3: se elimina el lote vencido, LAT001 queda con stock 6 y la venta tiene un item de 2 unidades sin descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-626 — Dos ventas simultáneas toman códigos distintos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-626)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dos ventas simultáneas toman códigos distintos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si se registran dos ventas al mismo tiempo, la segunda espere a la primera y tome el código siguiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos, dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 11; D-315, D-338</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar una venta de 1 unidad de TOR001 sin terminar su transacción.</td></tr><tr><td>2</td><td>Desde otra conexión, registrar otra venta de 1 unidad de CEM001F.</td></tr><tr><td>3</td><td>Terminar la transacción de la primera.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: la segunda espera, sin terminar. Paso 3: la primera queda VTA-00000001 y después la segunda VTA-00000002.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-627 — Dos ventas simultáneas de la última unidad

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-627)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dos ventas simultáneas de la última unidad</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si dos ventas de la última unidad de un producto se registran al mismo tiempo, la segunda espere a la primera y se rechace por falta de stock.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos, dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 8a; D-308, D-338</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. TOR001 tiene stock 1. Las dos ventas de 1 unidad de TOR001 se armaron antes.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar la primera venta sin terminar su transacción.</td></tr><tr><td>2</td><td>Desde otra conexión, registrar la segunda venta.</td></tr><tr><td>3</td><td>Terminar la transacción de la primera.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: la segunda espera, sin terminar. Paso 3: la primera queda registrada y la segunda se rechaza con el error en TOR001, que informa 0 unidades existentes. Queda una sola venta y TOR001 con stock 0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-628 — Los importes del item se redondean hacia arriba en el medio

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-628)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los importes del item se redondean hacia arriba en el medio</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el subtotal y el monto del descuento del item se redondeen a dos decimales, hacia arriba en el medio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 5; D-301, D-322, D-331</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Existen además CEM002F, fraccionado por peso de la bolsa CEM002 de 30 kg (precio de venta de la bolsa 2240,00; precio de venta 74,67 el kg; stock 30 kg), y el descuento por plazo &quot;Granel&quot; (25 %, del 01/10 al 31/10) sobre CEM002F.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar la venta con 0,5 kg de CEM002F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El item tiene subtotal 37,34 (0,5 × 74,67 = 37,335), monto 9,34 (37,34 × 25 % = 9,335) y total 28,00.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-638 — Un producto partido en dos descuentos registra dos entradas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-638)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto partido en dos descuentos registra dos entradas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un producto cuyas unidades llevan descuentos distintos registre una entrada por cada item, cada una con su descuento, su tipo, su porcentaje y su cantidad.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-100 pasos 1 a 4 y postcondición; RNF-05; D-298, D-303, D-343</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Existe además LAT001 (Látex interior 4 L, empaquetado expirable por unidades, precio de compra 100,00, precio de venta 224,00) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación). LAT001 tiene stock 16, en el lote A de 6 unidades que vence el 30/10/2026 (en 3 días) y el lote B de 10 que vence el 06/12/2026 (en 40 días). LAT001 tiene también el descuento por plazo &quot;Octubre&quot; (15 %, del 01/10 al 31/10).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar una venta de 10 unidades de LAT001 el 27/10/2026 a las 10:30.</td></tr><tr><td>2</td><td>Leer de la base las entradas del historial.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Hay dos entradas de la venta, de LAT001 (&quot;Látex interior 4 L&quot;): &quot;Liquidación látex&quot;, tipo &quot;Expiración&quot;, 30 %, 6 unidades; y &quot;Octubre&quot;, tipo &quot;Plazo&quot;, 15 %, 4 unidades.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-639 — Solo los items con descuento registran entradas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-639)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo los items con descuento registran entradas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los items sin descuento no registren entradas en el historial.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-100 pasos 1 a 4 y postcondición; RNF-05; D-298, D-343</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Existe además LAT001 (Látex interior 4 L, empaquetado expirable por unidades, precio de compra 100,00, precio de venta 224,00) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación). LAT001 tiene stock 16, en el lote A de 6 unidades que vence el 30/10/2026 (en 3 días) y el lote B de 10 que vence el 06/12/2026 (en 40 días).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar una venta de 2,5 kg de CEM001F.</td></tr><tr><td>2</td><td>Registrar una venta de 2 unidades de TOR001 y 2,5 kg de CEM001F.</td></tr><tr><td>3</td><td>Registrar una venta de 10 unidades de LAT001.</td></tr><tr><td>4</td><td>Leer de la base las entradas del historial de cada venta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La primera venta no tiene entradas. La segunda tiene una sola, de TOR001 con &quot;Primavera&quot; y 2 unidades. La tercera tiene una sola, de LAT001 con &quot;Liquidación látex&quot; y 6 unidades (las 4 sin descuento no se registran).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-640 — Una entrada por item, con la misma venta y la misma fecha

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-640)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una entrada por item, con la misma venta y la misma fecha</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una venta con varios productos con descuento registre una entrada por item, todas de esa venta y con su fecha y hora, y que la cantidad de un fraccionado por peso se registre con sus decimales.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-100 pasos 1 a 4 y postcondición; RNF-05; D-298, D-318, D-343</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. CEM001F tiene el descuento por plazo &quot;Granel&quot; (25 %, del 01/10 al 30/11).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar una venta de 3 unidades de TOR001 y 0,5 kg de CEM001F el 27/10/2026 a las 10:30.</td></tr><tr><td>2</td><td>Leer de la base las entradas del historial.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Hay dos entradas, las dos de la venta VTA-00000001 y del 27/10/2026 a las 10:30: TOR001 con &quot;Primavera&quot; (Plazo, 20 %), 3 unidades; y CEM001F (&quot;Bolsa de cemento 25 kg - a granel&quot;) con &quot;Granel&quot; (Plazo, 25 %), 0,50 kg.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-642 — Si falla el registro del historial, no se registra la venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-642)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el registro del historial, no se registra la venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una falla al registrar las entradas del historial deshaga toda la venta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-100; CU-76 paso 11; D-298, D-332, D-343</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Existe además LAT001 (Látex interior 4 L, empaquetado expirable por unidades, precio de compra 100,00, precio de venta 224,00) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación). LAT001 tiene stock 16, en el lote A de 6 unidades que vence el 30/10/2026 (en 3 días) y el lote B de 10 que vence el 06/12/2026 (en 40 días).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Simular que el registro de las entradas del historial falla.</td></tr><tr><td>2</td><td>Registrar una venta de 2 unidades de TOR001 y 10 de LAT001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La venta no se registra: no hay ventas, items ni entradas del historial; TOR001 sigue con 40 y LAT001 con 16, con los lotes A (6) y B (10).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-644 — Un descuento renombrado antes de confirmar se registra con su nombre nuevo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-644)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un descuento renombrado antes de confirmar se registra con su nombre nuevo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el descuento cambia de nombre entre que se arma y se registra la venta, la venta se registre igual y la entrada del historial guarde el último nombre del descuento.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-100 paso 3; D-334, D-343, D-345</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar una venta de 2 unidades de TOR001.</td></tr><tr><td>2</td><td>Cambiar el nombre de &quot;Primavera&quot; a &quot;Primavera 2026&quot;, sin cambiar su porcentaje.</td></tr><tr><td>3</td><td>Registrar la venta que se armó el 27/10/2026 a las 10:30.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La venta se registra. Su entrada del historial tiene el nombre &quot;Primavera 2026&quot; y el porcentaje 20.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-645 — Anular por devolución

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-645)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Anular por devolución</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que anular una venta por &quot;Devolución&quot; la deje anulada, con la razón y las notas, y con la ganancia y la pérdida en 0.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77; CO-87, CO-88; RF-13; D-305, D-325, D-346, D-1052, D-1053</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. El 27/10/2026 a las 10:30 se registró la venta VTA-00000001 de 2 unidades de TOR001 con &quot;Primavera&quot;: total 358,40, costo 200,00, ganancia 158,40 y pérdida 0,00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Anular la venta el 28/10/2026 a las 10:15 por &quot;Devolución&quot;, con las notas &quot;El cliente devolvió la mercadería&quot;.</td></tr><tr><td>2</td><td>Leer la venta de la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Devuelve la venta anulada. En la base queda &quot;Anulada&quot;, con la razón &quot;Devolución&quot;, las notas, la fecha de anulación 28/10/2026 a las 10:15 (el momento en que se anula), pérdida por anulación 0,00, y la ganancia (158,40) y la pérdida (0,00) que tenía. El código, la fecha y hora, el cajero, el método de pago, el subtotal, el descuento total y el total no cambian.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-646 — Anular por mercadería defectuosa u otro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-646)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Anular por mercadería defectuosa u otro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que anular una venta por &quot;Mercadería defectuosa&quot; u &quot;Otro&quot; deje la ganancia en 0 y el costo como pérdida.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77; CO-87, CO-88; RF-13; D-305, D-1053, D-325, D-346</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. El 27/10/2026 a las 10:30 se registró la venta VTA-00000001 de 2 unidades de TOR001 con &quot;Primavera&quot;: total 358,40, costo 200,00, ganancia 158,40 y pérdida 0,00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Anular la venta el 28/10/2026 por &quot;Mercadería defectuosa&quot;, sin notas.</td></tr><tr><td>2</td><td>Con otra venta igual, anularla por &quot;Otro&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada paso la venta queda &quot;Anulada&quot;, con su razón, sin notas, con la ganancia (158,40) y la pérdida (0,00) que tenía y pérdida por anulación 200,00 (358,40 − 158,40 + 0,00).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-647 — Anular una venta que ya tenía pérdida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-647)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Anular una venta que ya tenía pérdida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al anular una venta vendida por debajo del costo, la pérdida pase a ser el costo (reemplaza a la anterior) o quede en 0 con &quot;Devolución&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77; CO-87, CO-88; RF-13; D-302, D-305, D-1053, D-346</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Existe además el descuento por plazo &quot;Liquidación total&quot; (60 %, del 01/10 al 31/10) sobre TOR001. Se registró una venta de 1 unidad de TOR001: total 89,60, costo 100,00, ganancia 0,00 y pérdida 10,40 (la del CP-619).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Anular la venta por &quot;Otro&quot;.</td></tr><tr><td>2</td><td>Con otra venta igual, anularla por &quot;Devolución&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ganancia (0,00) y la pérdida (10,40) quedan como estaban, y la pérdida por anulación es 100,00 (89,60 − 0,00 + 10,40). Paso 2: lo mismo, con pérdida por anulación 0,00.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-648 — Plazo para anular: hasta el día hábil 30

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-648)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Plazo para anular: hasta el día hábil 30</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los límites del plazo: se cuentan los días de lunes a sábado desde el día siguiente a la venta, en la fecha local de la venta, y el día hábil 30 todavía se puede anular.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77; CO-87, CO-88; RF-13; D-304, D-346</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. El 27/10/2026 a las 10:30 se registró la venta VTA-00000001 de 2 unidades de TOR001 con &quot;Primavera&quot;: total 358,40, costo 200,00, ganancia 158,40 y pérdida 0,00.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Anular la venta el mismo 27/10/2026.</td></tr><tr><td>2</td><td>Con otra venta igual, anularla el martes 01/12/2026 (día hábil 30; si se contaran los domingos, sería el día 35).</td></tr><tr><td>3</td><td>Con otra venta igual, intentar anularla el miércoles 02/12/2026 (día hábil 31).</td></tr><tr><td>4</td><td>Registrar una venta de 2 unidades de TOR001 el 27/10/2026 a las 23:30 (ya es 28/10 en hora universal) e intentar anularla el 01/12/2026 y el 02/12/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: la venta queda anulada. Paso 3: se rechaza con el error general El plazo de anulación se encuentra vencido. y la venta sigue &quot;Exitosa&quot;, sin cambios. Paso 4: el 01/12 se anula; el 02/12 (sobre otra venta igual) se rechaza por el plazo: la fecha de la venta es la local, 27/10.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-649 — Una venta anulada no se anula de nuevo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-649)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una venta anulada no se anula de nuevo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda anular una venta que ya está anulada y que conserve lo de su anulación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77; CO-87, CO-88; RF-13; D-304, D-346</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. El 27/10/2026 a las 10:30 se registró la venta VTA-00000001 de 2 unidades de TOR001 con &quot;Primavera&quot;: total 358,40, costo 200,00, ganancia 158,40 y pérdida 0,00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Anular la venta por &quot;Devolución&quot;, con las notas &quot;Primera&quot;.</td></tr><tr><td>2</td><td>Anularla de nuevo por &quot;Otro&quot;, con las notas &quot;Segunda&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: se rechaza con el error general La venta ya está anulada. La venta sigue con la razón &quot;Devolución&quot;, las notas &quot;Primera&quot;, ganancia 158,40, pérdida 0,00 y pérdida por anulación 0,00.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-650 — Razón y notas de la anulación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-650)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Razón y notas de la anulación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la razón sea obligatoria y una de sus opciones, que las notas tengan hasta 200 caracteres y que unas notas vacías se guarden nulas; si algo no es válido, la venta no cambia.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77; CO-87, CO-88; RF-13; D-295, D-307, D-319, D-346</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. El 27/10/2026 a las 10:30 se registró la venta VTA-00000001 de 2 unidades de TOR001 con &quot;Primavera&quot;: total 358,40, costo 200,00, ganancia 158,40 y pérdida 0,00.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Anular la venta sin razón, con la razón vacía y con la razón &quot;Reembolso&quot;, una por vez.</td></tr><tr><td>2</td><td>Anularla por &quot;Otro&quot; con notas de 201 caracteres.</td></tr><tr><td>3</td><td>Leer la venta de la base.</td></tr><tr><td>4</td><td>Con otra venta igual, anularla por &quot;Otro&quot; con notas vacías; con otra, con notas de 200 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza cada intento con el error en la razón. Paso 2: se rechaza con el error en las notas. Paso 3: la venta sigue &quot;Exitosa&quot;, sin razón ni notas, sin fecha de anulación, con ganancia 158,40, pérdida 0,00 y pérdida por anulación 0,00. Paso 4: las dos quedan anuladas; la primera, con las notas nulas, y la segunda, con sus 200 caracteres.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-651 — Anular no devuelve el stock ni cambia el resto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-651)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Anular no devuelve el stock ni cambia el resto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que anular una venta no devuelva las unidades al stock ni cambie los lotes, los items ni el historial de descuentos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77; CO-87, CO-88; RF-13; D-306, D-344, D-346</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Existe además LAT001 (Látex interior 4 L, empaquetado expirable por unidades, precio de compra 100,00, precio de venta 224,00) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación). LAT001 tiene stock 16, en el lote A de 6 unidades que vence el 30/10/2026 (en 3 días) y el lote B de 10 que vence el 06/12/2026 (en 40 días).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar una venta de 2 unidades de TOR001 y 10 de LAT001.</td></tr><tr><td>2</td><td>Anularla por &quot;Devolución&quot;.</td></tr><tr><td>3</td><td>Leer de la base el stock, los lotes, los items de la venta y el historial.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">TOR001 sigue con 38 y LAT001 con 6, con el lote B de 6 unidades. Los items y las entradas del historial (&quot;Primavera&quot; con 2 y &quot;Liquidación látex&quot; con 6) son los mismos que antes de anular.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-652 — Dos anulaciones simultáneas de la misma venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-652)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dos anulaciones simultáneas de la misma venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si dos usuarios anulan la misma venta al mismo tiempo, la segunda espere a la primera y se rechace.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos, dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77; CO-87, CO-88; RF-13; D-347</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. El 27/10/2026 a las 10:30 se registró la venta VTA-00000001 de 2 unidades de TOR001 con &quot;Primavera&quot;: total 358,40, costo 200,00, ganancia 158,40 y pérdida 0,00.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Anular la venta por &quot;Devolución&quot; sin terminar su transacción.</td></tr><tr><td>2</td><td>Desde otra conexión, anularla por &quot;Otro&quot;.</td></tr><tr><td>3</td><td>Terminar la transacción de la primera.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: la segunda espera, sin terminar. Paso 3: la segunda se rechaza con La venta ya está anulada. La venta queda anulada por &quot;Devolución&quot;, con pérdida por anulación 0,00.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-654 — Si la anulación se rechaza, la venta en memoria vuelve a sus datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-654)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si la anulación se rechaza, la venta en memoria vuelve a sus datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la anulación se rechaza, la venta con la que se intentó anular quede con los mismos datos que en la base, y no con los de la anulación rechazada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77; CO-88; CO-87, CO-88; RF-13; D-346, D-347</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. El 27/10/2026 a las 10:30 se registró la venta VTA-00000001 de 2 unidades de TOR001 con &quot;Primavera&quot;: total 358,40, costo 200,00, ganancia 158,40 y pérdida 0,00.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Intentar anular la venta el 28/10/2026 con la razón &quot;Reembolso&quot;, y consultar el estado, la razón, las notas, la ganancia, la pérdida y la fecha y la pérdida de la anulación de esa misma venta.</td></tr><tr><td>2</td><td>Lo mismo, por &quot;Otro&quot; con notas de 201 caracteres.</td></tr><tr><td>3</td><td>Lo mismo, por &quot;Otro&quot; el 02/12/2026 (plazo vencido).</td></tr><tr><td>4</td><td>Con otra venta igual, anularla por &quot;Devolución&quot; con las notas &quot;Primera&quot;, e intentar anularla de nuevo por &quot;Otro&quot; con las notas &quot;Segunda&quot; con esa misma venta.</td></tr><tr><td>5</td><td>Con otra venta igual, leerla dos veces; anularla por &quot;Devolución&quot; con una lectura e intentar anularla por &quot;Otro&quot; con la otra.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada intento se rechaza. Pasos 1 a 3: la venta sigue &quot;Exitosa&quot;, sin razón ni notas, sin fecha de anulación, con ganancia 158,40, pérdida 0,00 y pérdida por anulación 0,00. Paso 4: sigue anulada por &quot;Devolución&quot;, con las notas &quot;Primera&quot;, ganancia 158,40, pérdida 0,00 y pérdida por anulación 0,00. Paso 5: se rechaza con La venta ya está anulada.; la segunda lectura queda anulada por &quot;Devolución&quot;, como en la base. En todos los pasos, los datos de la venta en memoria son iguales a los de la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-655 — Solo una reserva pendiente cuenta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-655)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo una reserva pendiente cuenta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un producto esté en una reserva pendiente solo si una reserva &quot;Pendiente&quot; tiene un item de ese producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 paso 4; DEP-03; D-311, D-349</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las reservas se crean directamente en la base (todavía no hay una operación que las cree).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el cliente Juan Pérez y los empaquetados activos TOR001, TOR002 y TOR003 (por unidades) y la bolsa CEM001 de 25 kg (por peso, fraccionable) con su fraccionado CEM001F.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la reserva &quot;Pendiente&quot; RVA-00000001 con un item de TOR001, la &quot;Confirmada&quot; RVA-00000002 y la &quot;Anulada&quot; RVA-00000003, las dos con un item de TOR002.</td></tr><tr><td>2</td><td>Consultar si TOR001, TOR002 y TOR003 están en una reserva pendiente.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">TOR001: sí. TOR002 (solo en reservas confirmadas o anuladas): no. TOR003 (sin reservas): no.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-656 — El paquete y su fraccionado se consultan por separado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-656)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El paquete y su fraccionado se consultan por separado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la reserva pendiente de un fraccionado no cuente para su paquete, ni la del paquete para su fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 paso 4; DEP-03; D-51, D-349</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las reservas se crean directamente en la base (todavía no hay una operación que las cree).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el cliente Juan Pérez y los empaquetados activos TOR001, TOR002 y TOR003 (por unidades) y la bolsa CEM001 de 25 kg (por peso, fraccionable) con su fraccionado CEM001F.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la reserva &quot;Pendiente&quot; RVA-00000001 con un item de CEM001F y consultar CEM001F y CEM001.</td></tr><tr><td>2</td><td>En otra base, crear la reserva &quot;Pendiente&quot; RVA-00000001 con un item de CEM001 y consultar CEM001 y CEM001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: CEM001F sí, CEM001 no. Paso 2: CEM001 sí, CEM001F no.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-685 — La venta guarda su clave de cobro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-685)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La venta guarda su clave de cobro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que registrar una venta guarde la clave de cobro recibida y que, sin clave, genere una distinta para cada venta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 pasos 10 y 11; D-332, D-359</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar una venta de 2 unidades de TOR001 con la clave de cobro 6f1c0e0a-0000-4000-8000-000000000001.</td></tr><tr><td>2</td><td>Registrar dos ventas de 1 unidad de TOR001 sin indicar la clave.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la venta queda con esa clave. Paso 2: cada venta tiene una clave, distinta entre sí y de la del paso 1.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-686 — La misma clave de cobro no registra dos ventas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-686)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La misma clave de cobro no registra dos ventas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que registrar otra vez con una clave que ya tiene una venta devuelva esa venta sin registrar otra ni volver a descontar el stock, los lotes ni el historial.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 pasos 10 y 11; D-332, D-359</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. Existe además LAT001 (Látex interior 4 L, precio de venta 224,00) con stock 16 y el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar una venta de 2 unidades de TOR001 y 10 de LAT001 y registrarla con una clave.</td></tr><tr><td>2</td><td>Registrar otra vez los mismos items con la misma clave.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: devuelve la misma venta (VTA-00000001). Hay una sola venta, con sus 3 items y sus 2 entradas del historial; TOR001 queda con 38 y LAT001 con 6 (solo el lote B, con 6).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-687 — La base rechaza dos ventas con la misma clave de cobro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-687)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La base rechaza dos ventas con la misma clave de cobro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la clave de cobro sea obligatoria y única en la validación y en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra; integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR Venta; D-359</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1 y la venta VTA-00000001 con la clave de cobro 6f1c0e0a-0000-4000-8000-000000000001.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar otra venta con la misma clave.</td></tr><tr><td>2</td><td>Guardar sin validar otra venta con la misma clave.</td></tr><tr><td>3</td><td>Guardar sin validar una venta sin clave.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la validación informa el error en la clave. Pasos 2 y 3: la base rechaza la escritura.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-688 — Dos registros simultáneos con la misma clave de cobro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-688)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dos registros simultáneos con la misma clave de cobro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si llegan al mismo tiempo dos registros con la misma clave (un doble clic), el segundo espere al primero y devuelva la misma venta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos, dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 pasos 10 y 11; D-332, D-359, D-338</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar una venta de 2 unidades de TOR001 con una clave, sin terminar su transacción.</td></tr><tr><td>2</td><td>Desde otra conexión, registrar los mismos items con la misma clave.</td></tr><tr><td>3</td><td>Terminar la transacción de la primera.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: el segundo espera, sin terminar. Paso 3: el segundo devuelve la venta VTA-00000001. Hay una sola venta y TOR001 queda con 38.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-713 — Crear la orden aparta las unidades y guarda sus datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-713)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Crear la orden aparta las unidades y guarda sus datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que crear la orden arme la venta y guarde la orden pendiente con sus items y los lotes de las unidades con descuento por expiración, sin descontar el stock ni registrar la venta, y que un comentario vacío se guarde nulo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 secuencia alternativa 6; DSS de CU-76 (confirmarPago); D-366, D-367, D-1302, D-1303</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden de cajero1 de 2 unidades de TOR001, 10 de LAT001 y 2,5 kg de CEM001F, con el comentario &quot;Retira en mostrador&quot;.</td></tr><tr><td>2</td><td>En otra situación inicial, crear la orden de cajero1 de 2 unidades de TOR001, con el comentario vacío.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: La orden queda &quot;Pendiente&quot;, de cajero1, con una clave de cobro, el comentario, creada el 27/10/2026 a las 10:30, con vencimiento a las 10:35 y el total 2419,20. Sus items, en el orden de armar: TOR001, 2 con 20 % (358,40); LAT001, 6 con 30 % (940,80); LAT001, 4 sin descuento (896,00), y CEM001F, 2,5 (224,00). El item de LAT001 con 30 % tiene su lote: 6 del 30/10/2026; los demás, ninguno. El stock no cambia: TOR001 40, CEM001F 50 y LAT001 16, con el lote A (6) y el lote B (10); &quot;Liquidación látex&quot; sigue activo. Las unidades en cobro son TOR001 2, LAT001 10 (6 del lote del 30/10/2026) y CEM001F 2,5. No hay ventas, entradas del historial de descuentos ni consultas automáticas. Paso 2: la orden queda &quot;Pendiente&quot; con el comentario nulo (no un texto vacío), y TOR001 sigue con 40.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-714 — Crear una orden con errores no aparta nada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-714)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Crear una orden con errores no aparta nada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si lo cargado o el comentario no son válidos, no se cree la orden ni se aparte stock.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepciones 4 y 8a; D-331, D-366, D-367</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden sin productos.</td></tr><tr><td>2</td><td>Crear la orden con el código XXX999.</td></tr><tr><td>3</td><td>Crear la orden con 17 unidades de LAT001.</td></tr><tr><td>4</td><td>Crear la orden con 1,5 unidades de TOR001.</td></tr><tr><td>5</td><td>Crear la orden de 2 unidades de TOR001 con un comentario de 201 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el error en los productos. Pasos 2 a 4: el error de armar en el código del producto (no encontrado, falta de stock con las 16 unidades existentes, cantidad entera). Paso 5: el error en el comentario. En ningún paso se crea la orden y el stock y los lotes quedan como estaban.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-715 — Datos y opciones de la orden

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-715)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos y opciones de la orden</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las reglas de la orden en la validación y en la base: los estados, la clave única, la venta según el estado y el total.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra; integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-366</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, la venta VTA-00000001 y la orden pendiente de cajero1 con la clave 6f1c0e0a-0000-4000-8000-000000000001.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar y guardar sin validar una orden con el estado &quot;Pagada&quot;.</td></tr><tr><td>2</td><td>Validar y guardar sin validar otra orden con la misma clave.</td></tr><tr><td>3</td><td>Validar y guardar sin validar una orden &quot;Aprobada&quot; sin venta, y una &quot;Pendiente&quot; con la venta VTA-00000001.</td></tr><tr><td>4</td><td>Validar y guardar sin validar una orden con total -0,01, y una con total 0,00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 3 y total -0,01: la validación informa el error en el estado, la clave, la venta y el total, y la base rechaza la escritura. Total 0,00: se acepta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-716 — La reposición se inicia al aprobar la orden, no al crearla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-716)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La reposición se inicia al aprobar la orden, no al crearla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que crear una orden no inicie la reposición automática aunque deje lo disponible bajo el umbral, y que se inicie al aprobarla, cuando el stock queda bajo el umbral.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra; la reposición se simula (D-43)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-03; D-41, D-1301, D-1303, D-1307</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos. Las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Distribuidora Pérez S.R.L., activo, con T-40 &quot;Tornillos 6x40&quot; (TOR001, 900,00) en su catálogo.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden de 31 unidades de TOR001.</td></tr><tr><td>2</td><td>Aprobar la orden.</td></tr><tr><td>3</td><td>En otra situación inicial, crear la orden de 31 unidades de TOR001 y cancelarla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: TOR001 sigue con 40 y no se registra ninguna consulta automática. Paso 2: TOR001 queda con 9 y se registra una consulta automática, a Pérez, con TOR001. Paso 3: TOR001 sigue con 40 y no se registra ninguna consulta automática.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-717 — Dos órdenes simultáneas, o una orden y una venta, por la última unidad

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-717)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dos órdenes simultáneas, o una orden y una venta, por la última unidad</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una orden espere a otra orden o a una venta en efectivo en curso del mismo producto y se rechace si ya no hay unidades disponibles.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos, dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 8a; D-367, D-373, D-1306, D-1309</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden de 16 unidades de LAT001 sin terminar su transacción.</td></tr><tr><td>2</td><td>Desde otra conexión, crear la orden de 1 unidad de LAT001.</td></tr><tr><td>3</td><td>Terminar la transacción de la primera.</td></tr><tr><td>4</td><td>Registrar en efectivo 40 unidades de TOR001 sin terminar su transacción; desde otra conexión, crear la orden de 1 unidad de TOR001, y terminar la transacción de la venta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: la segunda espera, sin terminar. Paso 3: la segunda se rechaza, en LAT001, con &quot;No hay stock suficiente: hay 0 disponibles para vender y 16 en un cobro pendiente.&quot;; hay una sola orden y LAT001 sigue con 16 en stock. Paso 4: la orden espera a la venta y se rechaza con el error de stock de TOR001; TOR001 queda con 0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-718 — Aprobar registra la venta con los datos de la orden

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-718)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aprobar registra la venta con los datos de la orden</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que aprobar la orden descuente el stock y los lotes y registre la venta con los items de la orden, su historial y su ganancia.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 secuencia alternativa 6, pasos 11 a 13; RF-12; D-368, D-369, D-1307</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se creó a las 10:30 la orden de cajero1 de 2 unidades de TOR001, 10 de LAT001 y 2,5 kg de CEM001F, con el comentario &quot;Retira en mostrador&quot; (total 2419,20; el stock no cambió: TOR001 40, LAT001 16 y CEM001F 50).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:33, aprobar la orden.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Devuelve la venta VTA-00000001: &quot;Exitosa&quot;, de cajero1, en Mercado Pago, con el comentario &quot;Retira en mostrador&quot;, del 27/10/2026 10:33, con la clave de cobro de la orden; subtotal 2912,00, descuento 492,80 y total 2419,20; los 4 items de la orden, con sus datos; ganancia 1119,20 y pérdida 0. El historial tiene 2 entradas del 27/10/2026 10:33 (&quot;Primavera&quot;, TOR001, 2; &quot;Liquidación látex&quot;, LAT001, 6). La orden queda &quot;Aprobada&quot; con esa venta. Al aprobar se descuenta el stock: TOR001 queda con 38, CEM001F con 47,5 y LAT001 con 6: las 6 del item con 30 %, de su lote (el lote A se termina), y las otras 4 del lote B, que queda con 6; &quot;Liquidación látex&quot; queda inactivo. No quedan unidades en cobro.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-719 — Se registra con los precios de la orden aunque hayan cambiado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-719)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Se registra con los precios de la orden aunque hayan cambiado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si cambian los precios o los descuentos mientras se espera el pago, la venta se registre con lo que se cobró, y la ganancia con el precio de compra del momento.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-12; D-302, D-337, D-368</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se creó a las 10:30 la orden de cajero1 de 2 unidades de TOR001, 10 de LAT001 y 2,5 kg de CEM001F, con el comentario &quot;Retira en mostrador&quot; (total 2419,20; el stock no cambió: TOR001 40, LAT001 16 y CEM001F 50).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar el porcentaje de &quot;Primavera&quot; a 25.</td></tr><tr><td>2</td><td>Cambiar el precio de compra de TOR001 a 120,00 (precio de venta 268,80).</td></tr><tr><td>3</td><td>A las 10:33, aprobar la orden.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se registra VTA-00000001 con los items y el total de la orden: TOR001 a 224,00 con 20 % (358,40) y total 2419,20. La ganancia usa el precio de compra actual: 2419,20 − (240,00 + 1000,00 + 100,00) = 1079,20. La entrada del historial de TOR001 tiene 20 %.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-720 — Una orden que ya no está pendiente no se aprueba

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-720)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una orden que ya no está pendiente no se aprueba</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una orden aprobada, rechazada, cancelada o vencida no registre otra venta ni cambie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-368</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se creó a las 10:30 la orden de cajero1 de 2 unidades de TOR001, 10 de LAT001 y 2,5 kg de CEM001F, con el comentario &quot;Retira en mostrador&quot; (total 2419,20; el stock no cambió: TOR001 40, LAT001 16 y CEM001F 50).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aprobar la orden y aprobarla otra vez.</td></tr><tr><td>2</td><td>Con otra orden igual, rechazarla y aprobarla.</td></tr><tr><td>3</td><td>Con otra, cancelarla y aprobarla.</td></tr><tr><td>4</td><td>Con otra, vencerla y aprobarla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La segunda aprobación de cada paso se rechaza con La orden de pago ya no está pendiente. (código orden_no_pendiente). Hay una sola venta (la del paso 1) y el stock y la orden quedan como estaban antes de esa aprobación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-721 — Una orden pasada de plazo se vence al aprobarla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-721)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una orden pasada de plazo se vence al aprobarla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el límite del plazo: hasta el segundo anterior al vencimiento se aprueba; desde el vencimiento, se vence, aunque la tarea no haya corrido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-17; CU-76 excepción 10; D-368, D-371, D-1307, D-1308</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se creó a las 10:30 la orden de cajero1 de 2 unidades de TOR001, 10 de LAT001 y 2,5 kg de CEM001F, con el comentario &quot;Retira en mostrador&quot; (total 2419,20; el stock no cambió: TOR001 40, LAT001 16 y CEM001F 50).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aprobar la orden a las 10:34:59.</td></tr><tr><td>2</td><td>Con otra orden igual, creada a las 10:30, aprobarla a las 10:35:00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se registra la venta. Paso 2: se rechaza con El pago no se confirmó dentro del plazo. (código orden_vencida); no se registra la venta; la orden queda &quot;Vencida&quot; y el stock y los lotes no cambian (no se habían descontado).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-722 — Si el registro falla, la orden sigue pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-722)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si el registro falla, la orden sigue pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si falla el registro de la venta al aprobar, no quede nada registrado y la orden siga pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra; la falla del historial se simula</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-368, D-369, D-1307</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se creó a las 10:30 la orden de cajero1 de 2 unidades de TOR001, 10 de LAT001 y 2,5 kg de CEM001F, con el comentario &quot;Retira en mostrador&quot; (total 2419,20; el stock no cambió: TOR001 40, LAT001 16 y CEM001F 50).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aprobar la orden con el registro del historial de descuentos fallando.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La falla llega a quien aprobó. No hay ventas ni entradas del historial; la orden sigue &quot;Pendiente&quot;, sin venta, el stock no cambia (TOR001 40, LAT001 16, CEM001F 50) y sus unidades siguen en cobro.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-723 — Dos aprobaciones simultáneas de la misma orden

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-723)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dos aprobaciones simultáneas de la misma orden</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si Mercado Pago avisa dos veces al mismo tiempo, se registre una sola venta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos, dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-17; D-368, D-373, D-1309</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se creó a las 10:30 la orden de cajero1 de 2 unidades de TOR001, 10 de LAT001 y 2,5 kg de CEM001F, con el comentario &quot;Retira en mostrador&quot; (total 2419,20; el stock no cambió: TOR001 40, LAT001 16 y CEM001F 50).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aprobar la orden sin terminar su transacción.</td></tr><tr><td>2</td><td>Desde otra conexión, aprobar la misma orden.</td></tr><tr><td>3</td><td>Terminar la transacción de la primera.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: la segunda espera, sin terminar. Paso 3: la segunda se rechaza con orden_no_pendiente. Hay una sola venta, la orden queda &quot;Aprobada&quot; con ella y el stock se descuenta una sola vez (TOR001 38, LAT001 6, CEM001F 47,5).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-724 — Aprobación y cancelación simultáneas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-724)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aprobación y cancelación simultáneas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si se aprueba y se cancela la misma orden a la vez, gane la primera.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos, dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 10; D-368, D-370, D-373, D-1309</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se creó a las 10:30 la orden de cajero1 de 2 unidades de TOR001, 10 de LAT001 y 2,5 kg de CEM001F, con el comentario &quot;Retira en mostrador&quot; (total 2419,20; el stock no cambió: TOR001 40, LAT001 16 y CEM001F 50).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aprobar la orden sin terminar su transacción; desde otra conexión, cancelarla; terminar la transacción de la aprobación.</td></tr><tr><td>2</td><td>Con otra orden igual: cancelarla sin terminar su transacción; desde otra conexión, aprobarla; terminar la transacción de la cancelación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos la segunda operación espera y se rechaza con orden_no_pendiente. Paso 1: la orden queda &quot;Aprobada&quot; con su venta y el stock se descuenta una sola vez (TOR001 38, LAT001 6, CEM001F 47,5). Paso 2: la orden queda &quot;Cancelada&quot;, no hay venta y el stock no cambia (TOR001 40, LAT001 16, CEM001F 50).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-725 — Rechazar o cancelar deja libres las unidades sin cambiar el stock

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-725)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Rechazar o cancelar deja libres las unidades sin cambiar el stock</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que rechazar o cancelar la orden no cambie el stock ni los lotes y deje libres sus unidades.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 10; RNF-17; D-370, D-1308</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se creó a las 10:30 la orden de cajero1 de 2 unidades de TOR001, 10 de LAT001 y 2,5 kg de CEM001F, con el comentario &quot;Retira en mostrador&quot; (total 2419,20; el stock no cambió: TOR001 40, LAT001 16 y CEM001F 50).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Rechazar la orden.</td></tr><tr><td>2</td><td>Con otra orden igual, cancelarla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos la orden queda en ese estado, sin venta. El stock y los lotes no cambian: TOR001 40, CEM001F 50 y LAT001 16, con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026; &quot;Liquidación látex&quot; sigue activo. Las unidades en cobro de los tres productos vuelven a 0. No se registra ninguna venta ni entrada del historial.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-726 — Terminar una orden que ya no está pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-726)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Terminar una orden que ya no está pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una orden que ya no está pendiente no se vuelva a terminar, y que solo se acepten los estados de terminar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-370, D-1308</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se creó a las 10:30 la orden de cajero1 de 2 unidades de TOR001, 10 de LAT001 y 2,5 kg de CEM001F, con el comentario &quot;Retira en mostrador&quot; (total 2419,20; el stock no cambió: TOR001 40, LAT001 16 y CEM001F 50).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cancelar la orden y cancelarla otra vez.</td></tr><tr><td>2</td><td>Con otra orden igual, aprobarla y vencerla.</td></tr><tr><td>3</td><td>Con otra, terminarla con el estado &quot;Aprobada&quot;, &quot;Pendiente&quot; y &quot;Pagada&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la segunda cancelación se rechaza con orden_no_pendiente y TOR001 sigue con 40. Paso 2: se rechaza con orden_no_pendiente; la orden sigue &quot;Aprobada&quot; y el stock queda como lo dejó la aprobación (TOR001 38). Paso 3: cada estado se rechaza con un error y la orden sigue &quot;Pendiente&quot;, con sus unidades en cobro y el stock sin cambios.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-727 — Un lote apartado que vence durante la espera

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-727)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un lote apartado que vence durante la espera</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el lote de unidades apartadas por la orden vence mientras se espera el pago, la aprobación se rechace por falta de stock y la orden siga pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-336, D-1303, D-1307</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 23:58. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">LAT001 (precio de venta 224,00) tiene stock 20 y &quot;Liquidación látex&quot; (30 %, 5 días de anticipación) con el lote C de 4 que vence el 27/10/2026, el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Existe el usuario cajero1.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 23:58, crear la orden de 4 unidades de LAT001.</td></tr><tr><td>2</td><td>El 28/10/2026 a las 00:01, armar una venta de 1 unidad de LAT001 (quita antes los lotes vencidos).</td></tr><tr><td>3</td><td>A las 00:02, aprobar la orden.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la orden aparta las 4 unidades, con 30 %, del lote C; LAT001 sigue con 20 y sus tres lotes. Paso 2: se elimina el lote C y LAT001 queda con 16 (lotes A y B). Paso 3: se rechaza con &quot;No hay stock suficiente para registrar la venta.&quot; y &quot;LAT001: el lote del 27/10/2026 tiene 0.&quot;; no se registra la venta, LAT001 sigue con 16 y la orden sigue &quot;Pendiente&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-728 — El descuento se da de baja o se reemplaza durante la espera

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-728)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El descuento se da de baja o se reemplaza durante la espera</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el descuento por expiración se da de baja o se reemplaza mientras se espera el pago, cancelar la orden no cambie el stock ni los lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-07; D-164, D-370, D-713, D-1308</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se creó a las 10:30 la orden de cajero1 de 2 unidades de TOR001, 10 de LAT001 y 2,5 kg de CEM001F, con el comentario &quot;Retira en mostrador&quot; (total 2419,20; el stock no cambió: TOR001 40, LAT001 16 y CEM001F 50).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja &quot;Liquidación látex&quot; y cancelar la orden.</td></tr><tr><td>2</td><td>Con otra orden igual: dar de baja &quot;Liquidación látex&quot;, crear el descuento por expiración &quot;Liquidación 2&quot; (30 %, 5 días) sobre LAT001 (que conserva sus lotes) y cancelar la orden.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la orden queda &quot;Cancelada&quot;; LAT001 sigue con 16 y sus lotes no cambian, aunque el descuento esté dado de baja (los lotes son del producto, D-713): el lote A con 6 y el B con 10. Paso 2: &quot;Liquidación 2&quot; queda activo (el lote A sigue en el producto); al cancelar, LAT001 sigue con 16, con el lote A de 6 y el B de 10.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-729 — Vencer las órdenes pasadas de plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-729)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Vencer las órdenes pasadas de plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se venzan solo las órdenes pendientes cuyo vencimiento llegó, que dejan de apartar sus unidades.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-17; D-371, D-1308</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Existen tres órdenes de cajero1: X (2 unidades de TOR001, creada a las 10:30), Y (1 unidad de TOR001, creada a las 10:32) y Z (1 unidad de TOR001, creada a las 10:20 y cancelada). TOR001 tiene 40, con 3 en cobro (X y Y).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:34:59, vencer las órdenes.</td></tr><tr><td>2</td><td>A las 10:35:00, vencer las órdenes.</td></tr><tr><td>3</td><td>A las 10:37:00, vencer las órdenes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no cambia nada. Paso 2: X queda &quot;Vencida&quot;; Y sigue &quot;Pendiente&quot; y Z &quot;Cancelada&quot;; TOR001 sigue con 40 y le queda 1 en cobro. Paso 3: Y queda &quot;Vencida&quot;; TOR001 sigue con 40, sin unidades en cobro. Z no cambia en ningún paso.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-730 — Vencer las órdenes no espera a otras operaciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-730)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Vencer las órdenes no espera a otras operaciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que vencer las órdenes saltee las que están bloqueadas por otra operación en curso, sin esperarla, y que no necesite bloquear sus productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos, dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-371, D-1308</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos. Son las 10:36: la orden pasó su plazo.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se creó a las 10:30 la orden de cajero1 de 2 unidades de TOR001, 10 de LAT001 y 2,5 kg de CEM001F, con el comentario &quot;Retira en mostrador&quot; (total 2419,20; el stock no cambió: TOR001 40, LAT001 16 y CEM001F 50).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde otra conexión, bloquear la orden sin terminar la transacción; vencer las órdenes.</td></tr><tr><td>2</td><td>Terminar esa transacción; desde otra conexión, bloquear TOR001 (como lo hace una venta en curso) sin terminar la transacción; vencer las órdenes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: vencer termina sin esperar y la orden sigue &quot;Pendiente&quot;, con sus unidades en cobro. Paso 2: vencer termina sin esperar y la orden queda &quot;Vencida&quot;: vencer no bloquea los productos. En ningún paso cambia el stock (TOR001 40, LAT001 16, CEM001F 50).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-731 — Armar una venta o crear una orden vence primero las órdenes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-731)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Armar una venta o crear una orden vence primero las órdenes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, aunque la tarea no haya corrido, armar una venta y crear una orden vencen antes las órdenes pasadas de plazo y usan las unidades que dejaron de estar apartadas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-336, D-367, D-371, D-1305</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se creó a las 10:30 la orden de cajero1 de 38 unidades de TOR001: TOR001 siguió con 40, con 38 en cobro.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:36, armar una venta de 40 unidades de TOR001.</td></tr><tr><td>2</td><td>En otra ejecución, a las 10:36, crear la orden de 40 unidades de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la venta se arma con 40 unidades; la orden queda &quot;Vencida&quot; y TOR001 sigue con 40. Paso 2: se crea la orden nueva; la anterior queda &quot;Vencida&quot; y TOR001 sigue con 40, con 40 en cobro.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-732 — Tarea programada de los vencimientos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-732)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Tarea programada de los vencimientos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea esté programada cada minuto, que venza las órdenes pasadas de plazo, que siga si una falla y que no anuncie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (tarea y configuración), caja negra; la falla se simula</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-17; D-371, D-1308</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Existen dos órdenes de cajero1 creadas a las 10:30 (2 unidades de TOR001 cada una): TOR001 tiene 40, con 4 en cobro.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer la programación de Celery Beat.</td></tr><tr><td>2</td><td>A las 10:36, ejecutar la tarea con el vencimiento de la primera orden fallando.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la tarea vencer_ordenes_de_pago está programada cada minuto. Paso 2: la falla queda en el log; la primera orden sigue &quot;Pendiente&quot; y la segunda queda &quot;Vencida&quot; (TOR001 sigue con 40, con 2 en cobro). No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-733 — Producto en un cobro pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-733)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Producto en un cobro pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el punto de contacto que usa la baja del producto: solo cuenta una orden pendiente, y el paquete y su fraccionado se consultan por separado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">DEP-03; D-372</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Existen órdenes de cajero1 de 2,5 kg de CEM001F (pendiente) y de 1 unidad de TOR001 en cada uno de los estados &quot;Aprobada&quot;, &quot;Rechazada&quot;, &quot;Vencida&quot; y &quot;Cancelada&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar si CEM001F, CEM001 y TOR001 están en un cobro pendiente.</td></tr><tr><td>2</td><td>Crear la orden de 1 unidad de TOR001 y consultar otra vez TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: CEM001F sí; CEM001 y TOR001 no. Paso 2: TOR001 sí.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-760 — Cancelar una orden mientras se vende el mismo producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-760)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar una orden mientras se vende el mismo producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cancelar una orden no espere a una venta en efectivo en curso de uno de sus productos, porque no bloquea los productos, y que el stock refleje las dos operaciones.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos, dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 10; D-370, D-373, D-1308</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1; TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg); y LAT001 (Látex interior 4 L, precio de compra 100,00, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación, activo), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se creó a las 10:30 la orden de cajero1 de 2 unidades de TOR001, 10 de LAT001 y 2,5 kg de CEM001F, con el comentario &quot;Retira en mostrador&quot; (total 2419,20; el stock no cambió: TOR001 40, LAT001 16 y CEM001F 50).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar en efectivo 3 unidades de TOR001 sin terminar su transacción.</td></tr><tr><td>2</td><td>Desde otra conexión, cancelar la orden.</td></tr><tr><td>3</td><td>Terminar la transacción de la venta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: la cancelación termina sin esperar a la venta (no bloquea los productos). Paso 3: la cancelación termina sin error y la orden queda &quot;Cancelada&quot;; hay una sola venta (la de 3 unidades). TOR001 queda con 37 (40 − 3 de la venta; la orden no devuelve nada), LAT001 con 16 y CEM001F con 50.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-775 — Si el plazo de anulación sigue vigente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-775)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si el plazo de anulación sigue vigente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la venta informe si su plazo de anulación sigue vigente en un día, con los límites del plazo, la fecha local de la venta y el día de hoy por defecto, sin mirar el estado ni cambiar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77; CO-87; D-304, D-398</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, los productos activos TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) y CEM001F (fraccionado por peso de la bolsa CEM001 de 25 kg; precio de compra de la bolsa 1000,00; precio de venta 89,60 el kg; stock 50 kg), y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001. El 27/10/2026 a las 10:30 se registró la venta VTA-00000001 de 2 unidades de TOR001 con &quot;Primavera&quot;: total 358,40, costo 200,00, ganancia 158,40 y pérdida 0,00.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Preguntar si el plazo de anulación de VTA-00000001 sigue vigente el 27/10/2026, el martes 01/12/2026 (día hábil 30) y el miércoles 02/12/2026 (día hábil 31).</td></tr><tr><td>2</td><td>Preguntarlo sin indicar el día (hoy es el 27/10/2026).</td></tr><tr><td>3</td><td>Registrar una venta de 2 unidades de TOR001 el 27/10/2026 a las 23:30 (ya es 28/10 en hora universal) y preguntarlo el 01/12/2026 y el 02/12/2026.</td></tr><tr><td>4</td><td>Anular VTA-00000001 por &quot;Devolución&quot; el 27/10/2026 y preguntarlo otra vez el 27/10/2026 y el 02/12/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: verdadero, verdadero y falso. Paso 2: verdadero. Paso 3: verdadero el 01/12 y falso el 02/12: la fecha de la venta es la local, 27/10. Paso 4: verdadero y falso, como antes de anularla: solo mira el plazo. Preguntar no cambia la venta (salvo la anulación del paso 4).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-777 — Subtotal, descuento total y total de la reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-777)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Subtotal, descuento total y total de la reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la reserva exija su subtotal y su descuento total, que no sean negativos y que el precio total sea el subtotal menos el descuento total, en la validación y en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-124 paso 5; MR Reserva; D-317, D-324, D-399</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez (DNI 30111222), los productos activos TOR001 (empaquetado por unidades) y CEM001F (fraccionado por peso) y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001.</td></tr>
<tr><th rowspan="12" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar una reserva sin subtotal.</td></tr><tr><td>2</td><td>Lo mismo, sin descuento total.</td></tr><tr><td>3</td><td>Lo mismo, con subtotal -0,01 (descuento total 0,00 y precio total -0,01).</td></tr><tr><td>4</td><td>Lo mismo, con descuento total -0,01 (subtotal 1000,00 y precio total 1000,01).</td></tr><tr><td>5</td><td>Guardar sin validar las reservas de los pasos 3 y 4.</td></tr><tr><td>6</td><td>Validar una reserva con subtotal 1000,00, descuento total 100,00 y precio total 5000,00.</td></tr><tr><td>7</td><td>Lo mismo, con precio total 899,99.</td></tr><tr><td>8</td><td>Lo mismo, con precio total 1000,00 (sin restar el descuento).</td></tr><tr><td>9</td><td>Guardar sin validar las reservas de los pasos 6 a 8.</td></tr><tr><td>10</td><td>Validar y guardar sin validar una reserva con subtotal 1000,00, descuento total 100,00 y precio total 900,00.</td></tr><tr><td>11</td><td>Validar y guardar sin validar una reserva con subtotal 0,00, descuento total 0,00 y precio total 0,00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los pasos 1 a 4 informan el error en ese dato (en el paso 3, en el subtotal; en el paso 4, en el descuento total). Los pasos 6 a 8 informan el error solo en el precio total. En los pasos 5 y 9 la base rechaza cada reserva. En los pasos 10 y 11 no hay errores y la reserva se guarda.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-792 — Cancelar una reserva pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-792)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar una reserva pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cancelar una reserva pendiente la deje &quot;Anulada&quot; en la base y devuelva la reserva cancelada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-81 pasos 3 y 4; CO-94; DSD de CO-94; D-311, D-405, D-1054</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 04/11/2026 10:00 (dentro de las 48 horas de las reservas pendientes, D-945). Las reservas se crean directamente en la base (todavía no hay una operación que las cree).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el cliente Juan Pérez (DNI 30111222), el producto activo TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de venta 224,00, stock 40) con el descuento por plazo &quot;Verano&quot; (20 %), y la bolsa CEM001 de 25 kg con su fraccionado CEM001F (89,60 el kg, stock 50 kg). Existe la reserva &quot;Pendiente&quot; RVA-00000001 de Juan Pérez, del 03/11/2026 10:00, con un item de 2 unidades de TOR001 con &quot;Verano&quot;: subtotal 448,00, descuentos 89,60 y total 358,40.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el reloj en el 04/11/2026 a las 10:00, cancelar RVA-00000001.</td></tr><tr><td>2</td><td>Leer la reserva de la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: devuelve RVA-00000001, &quot;Anulada&quot;, con la fecha y hora de finalización 04/11/2026 10:00. Paso 2: en la base, RVA-00000001 está &quot;Anulada&quot;, con esa fecha y hora de finalización.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-793 — Cancelar no cambia el resto de la reserva ni el stock

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-793)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar no cambia el resto de la reserva ni el stock</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cancelar una reserva conserve su código, su fecha, su cliente, sus items y sus importes, no cambie el stock ni los lotes, y que sus productos dejen de contar como en una reserva pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y punto de contacto), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-81 paso 4; CO-94; D-312, D-349, D-405</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 04/11/2026 10:00 (dentro de las 48 horas de las reservas pendientes, D-945).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el cliente Juan Pérez (DNI 30111222), el producto activo TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de venta 224,00, stock 40) con el descuento por plazo &quot;Verano&quot; (20 %), y la bolsa CEM001 de 25 kg con su fraccionado CEM001F (89,60 el kg, stock 50 kg). Las reservas se crean directamente en la base. Existe LAT001 (Látex interior 4 L, empaquetado expirable por unidades, precio de venta 224,00) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación) y stock 16, en el lote A de 6 unidades que vence el 30/11/2026 y el lote B de 10 que vence el 06/12/2026, cargados el 03/11/2026. Existe la reserva &quot;Pendiente&quot; RVA-00000001 de Juan Pérez, del 03/11/2026 10:00, con tres items: 2 unidades de TOR001 con &quot;Verano&quot; (sub_total 448,00, descuento 89,60, total 358,40), 2,5 kg de CEM001F sin descuento (total 224,00) y 6 unidades de LAT001 sin descuento (total 1344,00); subtotal 2016,00, descuentos 89,60 y total 1926,40.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar si TOR001, CEM001F y LAT001 están en una reserva pendiente.</td></tr><tr><td>2</td><td>Cancelar RVA-00000001.</td></tr><tr><td>3</td><td>Leer de la base la reserva, sus items, el stock de TOR001, CEM001F y LAT001 y los lotes de LAT001, y consultar otra vez si TOR001, CEM001F y LAT001 están en una reserva pendiente.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los tres sí. Paso 3: RVA-00000001 está &quot;Anulada&quot; con el mismo código, la misma fecha y hora, Juan Pérez, subtotal 2016,00, descuentos 89,60 y total 1926,40; sus tres items son los mismos, con los mismos datos. TOR001 sigue con 40, CEM001F con 50 kg y LAT001 con 16, con los lotes A de 6 y B de 10. TOR001, CEM001F y LAT001 ya no están en una reserva pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-794 — Una reserva anulada o confirmada no se cancela

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-794)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una reserva anulada o confirmada no se cancela</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda cancelar una reserva que ya está anulada o que ya fue confirmada, que cada caso informe su error y que la reserva no cambie, ni en la base ni en memoria.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-81; CO-93 y CO-94 precondiciones; D-311, D-405</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 04/11/2026 10:00 (dentro de las 48 horas de las reservas pendientes, D-945).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el cliente Juan Pérez (DNI 30111222), el producto activo TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de venta 224,00, stock 40) con el descuento por plazo &quot;Verano&quot; (20 %), y la bolsa CEM001 de 25 kg con su fraccionado CEM001F (89,60 el kg, stock 50 kg). Las reservas se crean directamente en la base. Existen tres reservas de Juan Pérez, cada una con un item de 2 unidades de TOR001 con &quot;Verano&quot; (subtotal 448,00, descuentos 89,60, total 358,40): RVA-00000001 &quot;Pendiente&quot;, RVA-00000002 &quot;Anulada&quot; y RVA-00000003 &quot;Confirmada&quot;.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cancelar RVA-00000002 y consultar el estado de esa misma reserva.</td></tr><tr><td>2</td><td>Lo mismo, con RVA-00000003.</td></tr><tr><td>3</td><td>Cancelar RVA-00000001, cancelarla de nuevo con esa misma reserva y consultar su estado.</td></tr><tr><td>4</td><td>Leer las tres reservas de la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza con el error general La reserva ya está anulada.; la reserva sigue &quot;Anulada&quot;. Paso 2: se rechaza con La reserva ya fue confirmada.; sigue &quot;Confirmada&quot;. Paso 3: la primera cancelación la deja &quot;Anulada&quot;; la segunda se rechaza con La reserva ya está anulada. y sigue &quot;Anulada&quot;. Paso 4: RVA-00000001 y RVA-00000002 están &quot;Anuladas&quot; y RVA-00000003 &quot;Confirmada&quot;, con sus items y sus importes sin cambios. En todos los pasos, los datos de la reserva en memoria son iguales a los de la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-795 — Dos cancelaciones simultáneas de la misma reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-795)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dos cancelaciones simultáneas de la misma reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si dos usuarios cancelan la misma reserva al mismo tiempo, la segunda espere a la primera y se rechace.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos, dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-81; CO-94; D-405</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 04/11/2026 10:00 (dentro de las 48 horas de las reservas pendientes, D-945).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el cliente Juan Pérez (DNI 30111222), el producto activo TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de venta 224,00, stock 40) con el descuento por plazo &quot;Verano&quot; (20 %), y la bolsa CEM001 de 25 kg con su fraccionado CEM001F (89,60 el kg, stock 50 kg). Las reservas se crean directamente en la base. Existe la reserva &quot;Pendiente&quot; RVA-00000001 de Juan Pérez, del 03/11/2026 10:00, con un item de 2 unidades de TOR001 con &quot;Verano&quot;: subtotal 448,00, descuentos 89,60 y total 358,40.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cancelar RVA-00000001 sin terminar su transacción.</td></tr><tr><td>2</td><td>Desde otra conexión, cancelarla.</td></tr><tr><td>3</td><td>Terminar la transacción de la primera.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: la segunda espera, sin terminar. Paso 3: la segunda se rechaza con La reserva ya está anulada. RVA-00000001 queda &quot;Anulada&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-796 — Cancelar con una reserva leída antes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-796)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar con una reserva leída antes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la cancelación controle el estado de la reserva en la base y no el de una reserva leída antes, y que esa lectura quede con los datos de la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-81; CO-94; D-405</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 04/11/2026 10:00 (dentro de las 48 horas de las reservas pendientes, D-945).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el cliente Juan Pérez (DNI 30111222), el producto activo TOR001 (Tornillo 6 mm, empaquetado por unidades, precio de venta 224,00, stock 40) con el descuento por plazo &quot;Verano&quot; (20 %), y la bolsa CEM001 de 25 kg con su fraccionado CEM001F (89,60 el kg, stock 50 kg). Las reservas se crean directamente en la base. Existen dos reservas &quot;Pendientes&quot; de Juan Pérez, RVA-00000001 y RVA-00000002, cada una con un item de 2 unidades de TOR001 con &quot;Verano&quot; (subtotal 448,00, descuentos 89,60, total 358,40).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer RVA-00000001 dos veces (&quot;Pendiente&quot;); cancelarla con la segunda lectura y, después, con la primera.</td></tr><tr><td>2</td><td>Leer RVA-00000002 (&quot;Pendiente&quot;); dejarla &quot;Confirmada&quot; directamente en la base y cancelarla con la reserva leída.</td></tr><tr><td>3</td><td>Consultar el estado de las dos lecturas usadas para cancelar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la cancelación con la primera lectura se rechaza con La reserva ya está anulada. Paso 2: se rechaza con La reserva ya fue confirmada. Paso 3: la primera lectura de RVA-00000001 está &quot;Anulada&quot; y la de RVA-00000002, &quot;Confirmada&quot;, como en la base. En la base, RVA-00000001 queda &quot;Anulada&quot; y RVA-00000002 &quot;Confirmada&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-948 — Una reserva vigente no se cancela

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-948)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una reserva vigente no se cancela</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la revisión no cancele las reservas cuyos descuentos siguen vigentes, aunque haya bajado la cantidad de un lote.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126 (precondición); D-495, D-496</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar las reservas el 10/11/2026.</td></tr><tr><td>2</td><td>Bajar a 8 las unidades del lote del 12/11 (cargando los lotes con 8, 20 y 32) y revisar otra vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos las tres reservas siguen pendientes, no se anuncia ninguna cancelación y no se envía ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-949 — Termina el período de un plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-949)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Termina el período de un plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al terminar el período del plazo, se cancelen las reservas con un item de ese descuento, y que se anuncie cada una.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126 pasos 1, 2 y 4; D-495, D-496, D-1054</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el reloj en el 12/11/2026 a las 00:05, revisar las reservas el 12/11/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">RVA-00000001 queda &quot;Anulada&quot;, con sus items y sus importes sin cambios y la fecha y hora de finalización 12/11/2026 00:05; RVA-00000002 y RVA-00000003 siguen pendientes, sin fecha de finalización (sus lotes siguen dentro de la anticipación). Se anuncia, como una operación del sistema (sin usuario), &quot;Cancelación automática de reserva&quot; con el detalle &quot;RVA-00000001 (el descuento &quot;Verano&quot; dejó de estar vigente)&quot;. La revisión devuelve la reserva cancelada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-950 — Un lote se termina con una venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-950)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un lote se termina con una venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una venta no termine un lote reservado: se lleva lo libre de los lotes, desde el que vence primero, y las reservas con un item de ese lote siguen pendientes, también la de un producto fraccionado (modificado por D-940, respuesta 319).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126 paso 1; D-495, D-497, D-940</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Para los pasos 2 y 3, además: el fraccionado CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot; (por peso, 89,60 el kg, 100 kg) con el descuento por expiración &quot;Vto cemento suelto&quot; (40 %, 5 días) y lotes de 37,5 kg que vencen el 12/11/2026 y 62,5 kg que vencen el 30/12/2026, y la reserva pendiente RVA-00000005 (CEM001F 20,5 kg del lote del 12/11).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar una venta de 10 unidades de LAT004.</td></tr><tr><td>2</td><td>En otra situación inicial, registrar una venta de 30 kg de CEM001F.</td></tr><tr><td>3</td><td>Registrar otra venta de 7,5 kg de CEM001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: las 10 unidades salen de lo libre del lote del 15/11 (el del 12/11 está todo reservado): quedan 10 (12/11), 10 (15/11) y 30 (30/12); las tres reservas siguen pendientes y no se anuncia ninguna cancelación (si la venta falla, tampoco). Paso 2: salen 17 kg de lo libre del lote del 12/11 y 13 kg del 30/12: quedan 20,5 kg (12/11) y 49,5 kg (30/12); RVA-00000005 sigue pendiente. Paso 3: los 7,5 kg salen del lote del 30/12 (quedan 42 kg); RVA-00000005 sigue pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-951 — Un lote queda fuera de la anticipación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-951)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un lote queda fuera de la anticipación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si se reducen los días de anticipación y un lote reservado queda afuera, se cancelen las reservas con un item de ese lote, aunque el lote exista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126 paso 1; D-495, D-497</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar Vencimiento latex a 3 días de anticipación (el lote del 15/11 queda a 5 días).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">RVA-00000002 y RVA-00000003 quedan &quot;Anulada&quot; (tienen items del lote del 15/11); RVA-00000001 sigue pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-952 — Otras operaciones que quitan un lote

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-952)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Otras operaciones que quitan un lote</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la carga de lotes y el fraccionamiento revisen las reservas cuando quitan el lote de un item reservado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126 paso 1; D-495, D-497, D-941</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Además: el empaquetado expirable y fraccionable CEM001 &quot;Bolsa de cemento 25 kg&quot; (stock 2) con el descuento por expiración &quot;Vto cemento&quot; (10 %, 10 días) y un lote de 2 bolsas que vence el 13/11/2026, y la reserva pendiente RVA-00000004 (CEM001 1, del lote del 13/11).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar los lotes de LAT004 sin el del 12/11 (20 que vencen el 15/11 y 40 que vencen el 30/12).</td></tr><tr><td>2</td><td>Fraccionar una bolsa de CEM001 (queda 1 en el lote del 13/11).</td></tr><tr><td>3</td><td>Fraccionar la otra bolsa.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: RVA-00000002 queda &quot;Anulada&quot; en la misma operación. Paso 2: RVA-00000004 sigue pendiente. Paso 3: se rechaza con &quot;La cantidad a fraccionar supera el stock disponible.&quot; (la bolsa está reservada por RVA-00000004); el lote del 13/11 sigue con 1 y RVA-00000004 sigue pendiente (modificado por D-941, respuesta 319 e).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-953 — Un lote apartado por una orden de Mercado Pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-953)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un lote apartado por una orden de Mercado Pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las unidades apartadas por una orden pendiente sigan contando como su lote, y que la orden aparte lo libre de los lotes: no cancela reservas al crearse, al cancelarse ni al aprobarse (modificado por D-940, respuesta 319).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126 paso 1; RNF-17; D-495, D-497, D-940</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear una orden de Mercado Pago por 10 unidades de LAT004 (aparta 10 de lo libre del lote del 15/11) y revisar las reservas.</td></tr><tr><td>2</td><td>Cancelar la orden.</td></tr><tr><td>3</td><td>Crear otra orden igual y aprobarla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: RVA-00000002 sigue pendiente (en el paso 2, las unidades vuelven al lote del 15/11). Paso 3: al aprobarse la orden, RVA-00000002 sigue pendiente: el lote del 12/11 no se tocó.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-954 — La tarea diaria

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-954)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La tarea diaria</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea diaria cancele las reservas de los plazos que terminaron y de los lotes que vencieron, y que no cancele por un lote apartado por una orden pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126 paso 1; D-497</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr la tarea diaria del 12/11/2026.</td></tr><tr><td>2</td><td>Correr la tarea diaria del 13/11/2026 (el lote del 12/11 vence y se elimina).</td></tr><tr><td>3</td><td>En otra situación inicial, crear el 10/11 a las 23:58 una orden de Mercado Pago por las 10 unidades del lote del 12/11 y correr la tarea diaria del 11/11/2026, con la orden todavía pendiente.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: RVA-00000001 queda &quot;Anulada&quot;. Paso 2: RVA-00000002 queda &quot;Anulada&quot; (tenía un item del lote del 12/11); RVA-00000003 sigue pendiente. Paso 3: RVA-00000002 sigue pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-956 — El correo de la cancelación automática

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-956)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El correo de la cancelación automática</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el correo que recibe el cliente cuando su reserva se cancela sola: el asunto, la razón y que se envíe recién al confirmarse la operación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126 paso 3; D-499, D-500</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar las reservas el 12/11/2026.</td></tr><tr><td>2</td><td>En otra situación inicial, revisar las reservas el 12/11/2026 dentro de una operación que se deshace.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Carlos Benítez recibe un correo, con el asunto &quot;Cancelación de reserva RVA-00000001&quot; y el cuerpo &quot;Hola Carlos:<br><br>Tu reserva RVA-00000001 fue cancelada porque el descuento &quot;Verano&quot; dejó de estar vigente.<br><br>-Gama&quot;. No se envían durante la operación, sino al confirmarse. La reserva no guarda la razón. Paso 2: no se cancela ninguna reserva y no se envía ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-957 — Falla del correo de la cancelación automática

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-957)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla del correo de la cancelación automática</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si falla el correo al cliente, la cancelación se mantenga y se avise solo al gerente que debe contactarlo de forma manual.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126 excepción 3; D-499</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. El envío al correo de Carlos Benítez falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar las reservas el 12/11/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">RVA-00000001 queda &quot;Anulada&quot; y se anuncia su cancelación. Además se anuncia, como operación del sistema y solo para el gerente, &quot;Correo no enviado&quot;, con el detalle &quot;RVA-00000001: contactar a Carlos Benítez (3758421100) de forma manual&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-960 — Una reserva ya anulada o confirmada no se vuelve a cancelar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-960)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una reserva ya anulada o confirmada no se vuelve a cancelar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la revisión no cancele de nuevo una reserva anulada o confirmada, ni repita la cancelación al revisar dos veces, y que espere a una cancelación en curso de la misma reserva.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126 pasos 2 a 4; D-496, D-498, D-499</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 10/11/2026 10:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Anular RVA-00000001 y revisar las reservas el 12/11/2026.</td></tr><tr><td>2</td><td>En otra situación inicial, confirmar (en la base) RVA-00000001 y revisar las reservas el 12/11/2026.</td></tr><tr><td>3</td><td>En otra situación inicial, mientras se cancela a mano RVA-00000001 (sin terminar), revisar las reservas el 12/11/2026 desde otra conexión.</td></tr><tr><td>4</td><td>En otra situación inicial, revisar las reservas el 12/11/2026.</td></tr><tr><td>5</td><td>Volver a revisarlas el 12/11/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: no se cancela ninguna, no se anuncia nada y no se envía ningún correo; RVA-00000001 sigue anulada (paso 1) o confirmada (paso 2). Paso 3: la revisión espera a que termine la cancelación y no hace nada con RVA-00000001 (ya está anulada): no la anuncia ni envía su correo de cancelación automática. Paso 4: RVA-00000001 queda &quot;Anulada&quot;, con un anuncio y un correo. Paso 5: no se cancela ninguna, no se anuncia nada y no se envía ningún correo más; la revisión no devuelve ninguna reserva.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-964 — Los lotes vencidos que quita una venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-964)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los lotes vencidos que quita una venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si las tareas programadas no corrieron, armar una venta cancele las reservas vencidas y quite los lotes vencidos (modificado por D-937, respuesta 319: las reservas del 10/11 a las 09:00 ya vencieron el 13/11).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126 paso 1; D-495, D-497, D-937</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La tarea diaria no corrió desde el 10/11/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 13/11/2026, agregar 1 unidad de LAT004 a la carga de una venta, sin registrarla (al armarla se quita el lote vencido del 12/11).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las tres quedan &quot;Anulada&quot;: al armarse la venta se cancelan primero las vencidas (pasaron 48 horas desde el 10/11 a las 09:00), cada una con su anuncio &quot;RVA-… (pasaron 48 horas)&quot;; el lote vencido del 12/11 se quita.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-965 — Confirmar registra la venta tal como la reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-965)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar registra la venta tal como la reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que confirmar una reserva registre una venta exitosa con los items copiados de la reserva, aunque los precios hayan cambiado, la ganancia con el precio de compra del día, el cliente, la relación con la reserva y el historial de descuentos, que descuente el stock y que deje la reserva confirmada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 pasos 2 y 7 a 8; CO-90 a CO-92; D-505, D-508, D-1054</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar el precio de compra de TOR001 a 1200,00 (su precio de venta pasa a 2688,00).</td></tr><tr><td>2</td><td>Con el reloj en el 10/11/2026 a las 10:05, confirmar RVA-00000001 con efectivo, por Ana López, indicando como fecha y hora de la confirmación el 10/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se registra la venta VTA-00000001, exitosa, de Ana López, del 10/11/2026 10:00 (la fecha y hora indicada, no la del reloj), en efectivo, sin comentario, de Carlos Benítez y unida a RVA-00000001, con el item de TOR001 copiado del de la reserva (2 a 2240,00 con Verano 20 %: subtotal 4480,00, descuento 896,00, total 3584,00) y unido a su item de reserva; subtotal 4480,00, descuento 896,00 y total 3584,00; ganancia 1184,00 (el costo, 2 × 1200,00). Se registra el historial de descuentos de la venta (Verano, 20 %, 2 de TOR001). TOR001 queda con 28. RVA-00000001 queda &quot;Confirmada&quot;, con la fecha y hora de finalización de la venta (10/11/2026 10:00), también la reserva con la que se confirmó.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-966 — Los lotes que descuenta la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-966)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los lotes que descuenta la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un item con descuento por expiración descuente las unidades de su lote, aunque haya otro que vence antes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 paso 7; D-506</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar RVA-00000003 (LAT004 2 del lote del 15/11).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El lote del 15/11 queda con 18 y el del 12/11 sigue con 10; LAT004 queda con 58.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-967 — No hay stock suficiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-967)</th></tr>
<tr><th align="left">Título</th><td colspan="2">No hay stock suficiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se confirme una reserva sin stock suficiente, ni un item con descuento por expiración si su lote no tiene la cantidad, aunque haya stock en otros lotes, y que no cambie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 excepción 2; D-506</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dejar TOR001 con stock 1 y confirmar RVA-00000001.</td></tr><tr><td>2</td><td>Cargar los lotes de LAT004 con 10 (12/11), 1 (15/11) y 49 (30/12) y confirmar RVA-00000003.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza con &quot;No hay stock suficiente para confirmar la reserva. TOR001: hay 1.&quot; Paso 2: se rechaza con &quot;No hay stock suficiente para confirmar la reserva. LAT004: el lote del 15/11/2026 tiene 1.&quot; No se registra ninguna venta, el stock y los lotes no cambian y las reservas siguen pendientes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-968 — Una reserva obsoleta no se confirma: se cancela

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-968)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una reserva obsoleta no se confirma: se cancela</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si al confirmar la reserva su descuento ya no está vigente, se cancele (con su anuncio y su correo) y se informe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126; D-507</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar RVA-00000001 el 12/11/2026 a las 08:00 (Verano terminó el 11/11; la reserva todavía no venció, D-945).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza con &quot;La reserva RVA-00000001 se canceló: el descuento &quot;Verano&quot; dejó de estar vigente.&quot; RVA-00000001 queda &quot;Anulada&quot;, se anuncia su cancelación automática y Carlos Benítez recibe el correo de la cancelación. No se registra ninguna venta y el stock no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-969 — Una reserva que ya no está pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-969)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una reserva que ya no está pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se confirme una reserva anulada o ya confirmada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 (precondición); D-508</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 10/11/2026 10:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Anular RVA-00000001 y confirmarla.</td></tr><tr><td>2</td><td>Confirmar RVA-00000003 dos veces, una después de la otra.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza con &quot;La reserva ya está anulada.&quot; Paso 2: la segunda se rechaza con &quot;La reserva ya fue confirmada.&quot;; hay una sola venta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-970 — Confirmaciones y cancelaciones simultáneas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-970)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmaciones y cancelaciones simultáneas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que dos confirmaciones simultáneas de la misma reserva, o una confirmación y una cancelación, se hagan de a una.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-498, D-508</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar RVA-00000001 y, al mismo tiempo, desde otra conexión, confirmarla de nuevo.</td></tr><tr><td>2</td><td>En otra situación inicial, cancelar RVA-00000001 (sin terminar) y, al mismo tiempo, desde otra conexión, confirmarla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la segunda espera y se rechaza con &quot;La reserva ya fue confirmada.&quot;; hay una sola venta. Paso 2: la confirmación espera y se rechaza con &quot;La reserva ya está anulada.&quot;; no hay ninguna venta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-971 — Confirmar descuenta un lote que tenía otra reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-971)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar descuenta un lote que tenía otra reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la confirmación termina un lote, se cancelen las otras reservas con un item de ese lote.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-497, D-506</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas). Además, la reserva pendiente RVA-00000004 (LAT004 1 del lote del 12/11).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">RVA-00000002 queda &quot;Confirmada&quot;; el lote del 12/11 se termina y RVA-00000004 queda &quot;Anulada&quot;, con su anuncio de cancelación automática. LAT004 queda con 45.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-972 — Anular la venta de una reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-972)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Anular la venta de una reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la venta de una reserva se anule como cualquier venta y que la reserva siga confirmada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77; D-512</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar RVA-00000001.</td></tr><tr><td>2</td><td>Anular su venta por &quot;Devolución&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La venta queda &quot;Anulada&quot; y RVA-00000001 sigue &quot;Confirmada&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-981 — Lo que cambia entre el control y la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-981)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que cambia entre el control y la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el stock o el lote cambian después del control previo y antes de bloquear, la confirmación los vuelva a controlar después de bloquear y se rechace sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 excepción 2; D-497, D-506, D-508, D-514</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar RVA-00000001; después del control previo, otra venta deja TOR001 con stock 1.</td></tr><tr><td>2</td><td>Confirmar RVA-00000003; después del control previo, los lotes de LAT004 se cargan de nuevo con 10 (12/11) y 50 (30/12): el lote del 15/11 deja de existir.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza con &quot;No hay stock suficiente para confirmar la reserva. TOR001: hay 1.&quot; Paso 2: al cargar los lotes de nuevo se revisan las reservas (D-497) y RVA-00000002 y RVA-00000003, con items del lote que dejó de existir, se cancelan en ese momento; la confirmación la vuelve a leer después de bloquear y se rechaza con &quot;La reserva ya está anulada.&quot; No se registra ninguna venta, el stock y los lotes quedan como los dejó el otro cambio, RVA-00000002 y RVA-00000003 quedan &quot;Anulada&quot; y RVA-00000001 sigue pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-982 — El orden de los bloqueos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-982)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El orden de los bloqueos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la confirmación bloquee primero los productos y después la reserva, y que descuente del lote ya modificado por una operación simultánea.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-498, D-508, D-514</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde otra conexión, bloquear TOR001 (sin terminar) y, al mismo tiempo, confirmar RVA-00000001; mientras espera, bloquear RVA-00000001 desde una tercera conexión, sin esperar.</td></tr><tr><td>2</td><td>En otra situación inicial, desde otra conexión, dejar el lote del 15/11 de LAT004 con 15 (sin terminar) y, al mismo tiempo, confirmar RVA-00000003.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la confirmación espera a que termine la otra conexión y, mientras tanto, la reserva no está bloqueada (la tercera conexión la bloquea sin esperar); después se confirma y hay una venta. Paso 2: la confirmación espera y descuenta del lote ya modificado: queda con 13.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-983 — El item sin lote de un producto con lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-983)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El item sin lote de un producto con lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un item sin descuento por expiración de un producto con lotes descuente como cualquier venta, desde el lote no reservado que vence primero (modificado por D-940, respuesta 319 d).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 paso 7; D-303, D-506, D-940</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas). Además, el plazo activo &quot;Pintura&quot; (30 %, del 01/11 al 20/11) con LAT004 y la reserva pendiente RVA-00000004 de Carlos Benítez (LAT004 3, con Pintura).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar RVA-00000004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El lote del 12/11 está todo reservado por RVA-00000002: las 3 salen del lote del 15/11, que queda con 17; los demás no cambian (12/11 con 10, 30/12 con 30); LAT004 queda con 57.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-984 — El lote que se termina actualiza el descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-984)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El lote que se termina actualiza el descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la confirmación termina los lotes en la anticipación, el descuento por expiración se actualice.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-506</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas). Además, la reserva pendiente RVA-00000004 de Carlos Benítez (LAT004 10 del lote del 12/11 y 20 del lote del 15/11, con Vencimiento latex).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar RVA-00000004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los lotes del 12/11 y del 15/11 se terminan y queda solo el del 30/12, fuera de la anticipación: &quot;Vencimiento latex&quot; queda &quot;Inactivo&quot;. RVA-00000002 y RVA-00000003 quedan &quot;Anulada&quot; (sus lotes se terminaron).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-985 — La fecha de la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-985)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La fecha de la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que lo que impide confirmar se controle con la fecha de la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126; D-507, D-508</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 10/11/2026, confirmar RVA-00000001 con la fecha y hora de la confirmación del 12/11/2026 a las 10:00 (Verano terminó el 11/11).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza con &quot;La reserva RVA-00000001 se canceló: el descuento &quot;Verano&quot; dejó de estar vigente.&quot; RVA-00000001 queda &quot;Anulada&quot; y no se registra ninguna venta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-986 — Una reserva cancelada después de leerla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-986)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una reserva cancelada después de leerla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la confirmación lea el estado de la reserva de la base, aunque la reserva con la que se confirma se haya leído antes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-505, D-508</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 10/11/2026 10:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer RVA-00000001.</td></tr><tr><td>2</td><td>Desde otra lectura, cancelarla.</td></tr><tr><td>3</td><td>El 12/11/2026 (Verano terminó el 11/11), confirmar con la reserva leída en el paso 1.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza con &quot;La reserva ya está anulada.&quot;; no se envía el correo de la cancelación automática ni se registra ninguna venta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-989 — El stock justo alcanza

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-989)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El stock justo alcanza</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se confirme una reserva de un producto sin lotes cuyo stock es justo lo pedido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 paso 2; D-506</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dejar TOR001 con stock 2 y confirmar RVA-00000001 (TOR001 2).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se registra la venta y RVA-00000001 queda &quot;Confirmada&quot;; TOR001 queda con 0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-990 — Crear la orden de pago de una reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-990)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Crear la orden de pago de una reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la orden de una reserva tenga sus datos sin apartar nada aparte (la reserva ya aparta), sin registrar la venta ni cambiar la reserva.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 secuencia alternativa 6; D-515, D-516, D-517, D-521, D-1304</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:00, Ana López crea la orden de pago de RVA-00000001.</td></tr><tr><td>2</td><td>Crea la orden de pago de RVA-00000003 (LAT004 2 del lote del 15/11).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la orden queda pendiente, de Ana López, unida a RVA-00000001, sin items propios (sus items son los de la reserva) y sin nada cargado, con el total 3584,00 y vencimiento a las 10:05. TOR001 sigue con 30 y con 2 reservadas (RVA-00000001 sigue contando). Paso 2: LAT004 sigue con 60 y sus lotes no cambian (el del 12/11 con 10 y el del 15/11 con 20); la orden no guarda lotes. No se registra ninguna venta, las reservas siguen pendientes y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-991 — Lo que impide crear la orden

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-991)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que impide crear la orden</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se cree la orden de una reserva que no está pendiente, sin stock o que quedó obsoleta, y que no cambie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 excepción 2; CU-126; D-506, D-507, D-517</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 10/11/2026 10:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Anular RVA-00000003 y crear su orden.</td></tr><tr><td>2</td><td>Dejar TOR001 con stock 1 y crear la orden de RVA-00000001.</td></tr><tr><td>3</td><td>Con TOR001 de nuevo en 30, el 12/11/2026 a las 08:00 (Verano terminó el 11/11; la reserva todavía no venció, D-945) crear la orden de RVA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza con &quot;La reserva ya está anulada.&quot; Paso 2: se rechaza con &quot;No hay stock suficiente para confirmar la reserva. TOR001: hay 1.&quot; Paso 3: se rechaza con &quot;La reserva RVA-00000001 se canceló: el descuento &quot;Verano&quot; dejó de estar vigente.&quot;; RVA-00000001 queda &quot;Anulada&quot;, con su anuncio y su correo. No se crea ninguna orden y no se aparta nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-992 — La reserva con un cobro en curso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-992)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La reserva con un cobro en curso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una reserva con una orden pendiente no se pueda confirmar con efectivo, cancelar a mano ni recibir otra orden, y que se libere cuando la orden vence.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-518, D-1304, D-1308</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas). A las 10:00, Ana López creó la orden de pago de RVA-00000001 (pendiente, vence a las 10:05).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar RVA-00000001 con efectivo.</td></tr><tr><td>2</td><td>Cancelar RVA-00000001.</td></tr><tr><td>3</td><td>Crear otra orden de RVA-00000001.</td></tr><tr><td>4</td><td>A las 10:06 (la orden pasó su plazo), confirmar RVA-00000001 con efectivo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 3: se rechazan con &quot;La reserva tiene un cobro con Mercado Pago en curso.&quot;; RVA-00000001 sigue pendiente, hay una sola orden y TOR001 sigue con 30. Paso 4: la orden se vence (el stock no cambia) y RVA-00000001 se confirma: TOR001 queda con 28.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-993 — La revisión saltea la reserva con un cobro en curso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-993)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La revisión saltea la reserva con un cobro en curso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la revisión de las reservas no cancele una reserva con una orden pendiente, y que la cancele cuando la orden termina sin aprobarse.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126; D-496, D-518, D-1308</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 11/11/2026 a las 23:58, crear la orden de RVA-00000001.</td></tr><tr><td>2</td><td>El 12/11/2026 a las 00:00 (Verano terminó el 11/11), revisar las reservas.</td></tr><tr><td>3</td><td>Rechazar la orden.</td></tr><tr><td>4</td><td>Revisar las reservas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: RVA-00000001 sigue pendiente. Paso 3: la orden queda &quot;Rechazada&quot; y TOR001 sigue con 30. Paso 4: RVA-00000001 queda &quot;Anulada&quot;, con su anuncio de cancelación automática.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-994 — Aprobar la orden registra la venta y confirma la reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-994)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aprobar la orden registra la venta y confirma la reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que aprobar la orden de una reserva descuente el stock, registre la venta tal como la reserva, con Mercado Pago, y deje la reserva confirmada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 secuencia alternativa 6, pasos 7 y 8; D-519, D-1054, D-1307</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas). A las 10:00, Ana López creó la orden de pago de RVA-00000001 (TOR001 siguió con 30).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar el precio de compra de TOR001 a 1200,00.</td></tr><tr><td>2</td><td>A las 10:02, aprobar la orden.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se registra VTA-00000001, exitosa, de Ana López, del 10/11/2026 10:02, con Mercado Pago, sin comentario, de Carlos Benítez, unida a RVA-00000001 y con la clave de cobro de la orden; el item de TOR001 copiado del de la reserva y unido a su item de reserva; total 3584,00 y ganancia 1184,00. Se registra el historial de descuentos (Verano, 20 %, 2 de TOR001). La orden queda &quot;Aprobada&quot;, con la venta. TOR001 queda con 28: el stock se descuenta al aprobar. RVA-00000001 queda &quot;Confirmada&quot;, con la fecha y hora de finalización de la venta (10/11/2026 10:02).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-995 — Aprobar termina un lote que tenía otra reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-995)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aprobar termina un lote que tenía otra reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al aprobarse la orden de una reserva, se cancelen las otras reservas con un item del lote que se terminó.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-497, D-519, D-1307</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas). Además, la reserva pendiente RVA-00000004 de Carlos Benítez (LAT004 1 del lote del 12/11, con Vencimiento latex).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden de RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11).</td></tr><tr><td>2</td><td>Revisar las reservas.</td></tr><tr><td>3</td><td>Aprobar la orden.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: RVA-00000004 sigue pendiente (el lote del 12/11 no cambió: la orden no descuenta nada). Paso 3: RVA-00000002 queda &quot;Confirmada&quot; y RVA-00000004 &quot;Anulada&quot;, con su anuncio de cancelación automática.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-996 — Rechazar, cancelar y vencer la orden

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-996)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Rechazar, cancelar y vencer la orden</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la orden se rechaza, se cancela o vence, no cambien el stock ni el lote, no se registre la venta y la reserva siga pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 excepción 6; D-520, D-1308</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden de RVA-00000003 y rechazarla.</td></tr><tr><td>2</td><td>Crear otra orden de RVA-00000003 y cancelarla.</td></tr><tr><td>3</td><td>A las 10:00, crear otra orden de RVA-00000003 y, a las 10:06, vencer las órdenes pasadas de plazo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada paso, la orden queda &quot;Rechazada&quot;, &quot;Cancelada&quot; o &quot;Vencida&quot;; el lote del 15/11 sigue con 20 y LAT004 con 60 (no se descontó nada); no se registra ninguna venta y RVA-00000003 sigue pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-997 — Avisos repetidos y fuera de plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-997)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Avisos repetidos y fuera de plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un aviso repetido no registre otra venta y que una orden aprobada fuera de plazo se venza.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-368, D-519, D-1308</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden de RVA-00000001 y aprobarla dos veces.</td></tr><tr><td>2</td><td>A las 10:00, crear la orden de RVA-00000003 y aprobarla a las 10:06.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la segunda se rechaza sin cambiar nada; hay una sola venta. Paso 2: se rechaza con &quot;El pago no se confirmó dentro del plazo.&quot;; la orden queda &quot;Vencida&quot;, el lote del 15/11 sigue con 20 y RVA-00000003 sigue pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-998 — Operaciones simultáneas con la orden

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-998)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Operaciones simultáneas con la orden</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que crear la orden y confirmar con efectivo, o aprobar la orden y cancelar la reserva, al mismo tiempo, se hagan de a una.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-498, D-517, D-518, D-519, D-521</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden de RVA-00000001 (sin terminar) y, al mismo tiempo, desde otra conexión, confirmarla con efectivo.</td></tr><tr><td>2</td><td>En otra situación inicial, con la orden de RVA-00000001 creada, aprobarla (sin terminar) y, al mismo tiempo, desde otra conexión, cancelar RVA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la confirmación espera y se rechaza con &quot;La reserva tiene un cobro con Mercado Pago en curso.&quot;; no hay ninguna venta. Paso 2: la cancelación espera y se rechaza con &quot;La reserva ya fue confirmada.&quot;; hay una venta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1008 — La orden de un item sin lote de un producto con lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1008)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La orden de un item sin lote de un producto con lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al aprobar la orden de una reserva por plazo de un producto con lotes, las unidades salgan del lote no reservado que vence primero (D-940).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 secuencia alternativa 6; D-303, D-940, D-1304, D-1307</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas). Además, el plazo activo &quot;Pintura&quot; (30 %, del 01/11 al 20/11) con LAT004 y la reserva pendiente RVA-00000004 de Carlos Benítez (LAT004 3, con Pintura).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden de RVA-00000004.</td></tr><tr><td>2</td><td>Aprobar la orden.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: LAT004 sigue con 60 y sus lotes no cambian. Paso 2: se descuentan 3 unidades del lote del 15/11, que queda con 17 (el del 12/11 está todo reservado; los demás no cambian); LAT004 queda con 57 y RVA-00000004 queda &quot;Confirmada&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1009 — Los bloqueos al crear la orden

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1009)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los bloqueos al crear la orden</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que crear la orden bloquee primero los productos y después la reserva, y que espere a una cancelación en curso y la respete.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-498, D-517</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde otra conexión, bloquear TOR001 (sin terminar) y, al mismo tiempo, crear la orden de RVA-00000001; mientras espera, bloquear RVA-00000001 desde una tercera conexión, sin esperar.</td></tr><tr><td>2</td><td>En otra situación inicial, cancelar RVA-00000001 (sin terminar) y, al mismo tiempo, desde otra conexión, crear su orden.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la creación espera a que termine la otra conexión y, mientras tanto, la reserva no está bloqueada (la tercera conexión la bloquea sin esperar); después se crea la orden. Paso 2: la creación espera y se rechaza con &quot;La reserva ya está anulada.&quot;; no hay ninguna orden y TOR001 sigue con 30.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1010 — Lo que cambia entre el control y la creación de la orden

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1010)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que cambia entre el control y la creación de la orden</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el stock cambia después del control previo y antes de bloquear, la creación de la orden lo vuelva a controlar y se rechace sin apartar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 excepción 2; D-517, D-514</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden de RVA-00000001; después del control previo, otra venta deja TOR001 con stock 1.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza con &quot;No hay stock suficiente para confirmar la reserva. TOR001: hay 1.&quot;; no hay ninguna orden, TOR001 sigue con 1 y RVA-00000001 sigue pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1012 — Las ventas y las reservas solo se consultan en el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1012)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las ventas y las reservas solo se consultan en el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el admin muestre las ventas, las reservas, el historial de descuentos y las órdenes de pago, y el detalle de una venta y de una reserva con sus items, sin permitir agregar, modificar ni borrar nada, y sin acciones.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-526, D-527, D-529, D-1056</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. Hay una sesión del admin de un gerente con acceso al admin.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas). Además: RVA-00000001 se confirmó con efectivo (VTA-00000001, exitosa); RVA-00000003 se confirmó con efectivo (VTA-00000002) y su venta se anuló por &quot;Devolución&quot;; la orden de pago de RVA-00000002 se aprobó (VTA-00000003, con Mercado Pago); y la reserva pendiente RVA-00000004 de Carlos Benítez (TOR001 1, con Verano).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir en el admin la lista y el detalle de las ventas, las reservas, el historial de descuentos y las órdenes de pago.</td></tr><tr><td>2</td><td>Intentar agregar, modificar o borrar (también con la acción &quot;Eliminar&quot;) una venta, una reserva, una entrada del historial y una orden de pago.</td></tr><tr><td>3</td><td>Abrir VTA-00000001 en el admin.</td></tr><tr><td>4</td><td>Abrir RVA-00000001 en el admin.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se muestran. Paso 2: el admin no lo permite: no hay botones para agregar, modificar ni borrar, ni acciones, y un pedido directo se rechaza. Los items de la venta y de la reserva se muestran dentro de cada una, sin agregar, modificar ni borrar. No cambia nada. Paso 3: se muestran sus datos (el código, Ana López, Efectivo, el total 3584,00, y la fecha y hora y la pérdida de la anulación, vacías porque es exitosa) y su item (TOR001, 2, 3584,00), sin campos para modificar ni el botón &quot;Guardar&quot;. Paso 4: lo mismo con la reserva (Carlos Benítez, &quot;Confirmada&quot;, con su fecha y hora de finalización) y su item.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1013 — Búsqueda y filtros en el admin de ventas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1013)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Búsqueda y filtros en el admin de ventas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la búsqueda por código y los filtros del admin de las ventas, las reservas y las órdenes de pago.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-527, D-529</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. Hay una sesión del admin de un gerente con acceso al admin.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). Existe la usuaria empleada Ana López (puede gestionar las reservas). Además: RVA-00000001 se confirmó con efectivo (VTA-00000001, exitosa); RVA-00000003 se confirmó con efectivo (VTA-00000002) y su venta se anuló por &quot;Devolución&quot;; la orden de pago de RVA-00000002 se aprobó (VTA-00000003, con Mercado Pago); y la reserva pendiente RVA-00000004 de Carlos Benítez (TOR001 1, con Verano).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En las ventas, buscar &quot;VTA-00000002&quot;.</td></tr><tr><td>2</td><td>En las ventas, filtrar por el estado &quot;Anulada&quot; y, después, por el método de pago &quot;Mercado Pago&quot;.</td></tr><tr><td>3</td><td>En las reservas, buscar &quot;RVA-00000004&quot; y, después, filtrar por el estado &quot;Pendiente&quot;.</td></tr><tr><td>4</td><td>En las órdenes de pago, filtrar por el estado &quot;Aprobada&quot;.</td></tr><tr><td>5</td><td>Pedir las listas de las ventas, las reservas y las órdenes de pago.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: solo VTA-00000002. Paso 2: solo VTA-00000002 y, después, solo VTA-00000003. Paso 3: solo RVA-00000004, las dos veces. Paso 4: solo la orden de RVA-00000002. Paso 5: cada lista ofrece sus filtros: las ventas, por estado y por método de pago; las reservas y las órdenes de pago, por estado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1325 — El lote de otro producto que vence el mismo día no cuenta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1325)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El lote de otro producto que vence el mismo día no cuenta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al confirmar una reserva, el lote del item se busque en su producto y no en otro con un lote de la misma fecha.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 excepción 2; D-506, D-710</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora: 10/11/2026 10:10.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos del paso 10b (CP-965). Existe además el empaquetado expirable LAT005 &quot;Esmalte sintetico 1 L&quot; (stock 10) con lotes de 1 unidad que vence el 15/11/2026 y de 9 que vence el 30/12/2026, y su descuento por expiración &quot;Vencimiento esmalte&quot; (20 %, 10 días). LAT004 tiene un lote de 20 que vence ese mismo día. Existe la reserva pendiente RVA-00000004 de Carlos Benítez: 2 unidades de LAT005 del lote del 15/11/2026, con &quot;Vencimiento esmalte&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar RVA-00000004 con efectivo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza con &quot;No hay stock suficiente para confirmar la reserva. LAT005: el lote del 15/11/2026 tiene 1.&quot;, aunque LAT004 tenga 20 unidades que vencen ese día. No se registra ninguna venta, la reserva sigue &quot;Pendiente&quot; y el lote de LAT004 sigue con 20.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 25. Las unidades reservadas y el vencimiento de las reservas (D-928 a D-935)

#### CP-1660 — Las unidades reservadas de un producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1660)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las unidades reservadas de un producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que lo reservado de un producto sume las unidades de sus reservas pendientes, sin las confirmadas ni las anuladas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 secuencia alternativa 4; D-929</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir las unidades reservadas de TOR001 y de LAT004.</td></tr><tr><td>2</td><td>Cancelar RVA-00000001 y pasar RVA-00000003 a &quot;Confirmada&quot; en la base; pedirlas otra vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: TOR001, 2; LAT004, 17 (10 y 5 de RVA-00000002 y 2 de RVA-00000003). Paso 2: TOR001, 0; LAT004, 15. El stock de los dos productos no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1661 — Una reserva vencida no cuenta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1661)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una reserva vencida no cuenta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una reserva deje de contar como reservada a las 48 horas justas de hecha, aunque siga pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 secuencia alternativa 4; D-929, D-931</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir las unidades reservadas de TOR001 y de LAT004 el 12/11/2026 a las 08:59.</td></tr><tr><td>2</td><td>Lo mismo, a las 09:00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: TOR001, 2; LAT004, 17. Paso 2: TOR001, 0; LAT004, 0. Las tres reservas siguen &quot;Pendiente&quot; (nadie las canceló todavía).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1662 — Una reserva con un cobro con Mercado Pago en curso sigue reservada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1662)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una reserva con un cobro con Mercado Pago en curso sigue reservada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una reserva con una orden de Mercado Pago pendiente siga contando como reservada, porque la orden de una reserva no aparta nada aparte.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 secuencia alternativa 6; D-929, D-1304, D-1305</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026. La pasarela es la simulada. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Existe el cajero activo cajero1@gama.com.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden de Mercado Pago de RVA-00000001 (como el cajero) y pedir las unidades reservadas de TOR001 y su stock.</td></tr><tr><td>2</td><td>Cancelar la orden y pedirlos otra vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: TOR001 sigue con 30 en stock, con 2 reservadas y 0 en cobro. Paso 2: sigue con 30 en stock y 2 reservadas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1663 — Las unidades reservadas de cada lote

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1663)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las unidades reservadas de cada lote</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que lo reservado de cada lote junte las unidades de los items con descuento por expiración por la fecha de su lote, sin los items sin lote ni las reservas vencidas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-930</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir las unidades reservadas por lote de LAT004 y de TOR001 el 10/11/2026 a las 10:00.</td></tr><tr><td>2</td><td>Pedir las de LAT004 el 12/11/2026 a las 09:00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: LAT004, {12/11/2026: 10, 15/11/2026: 7}; TOR001, nada (su item es de un plazo, sin lote). Paso 2: LAT004, nada (las reservas vencieron).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1664 — Cancelar las reservas vencidas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1664)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar las reservas vencidas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se cancelen las reservas pendientes que cumplieron 48 horas, con sus items y sus importes, el anuncio y el correo al cliente, y que no se cancele ninguna antes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126 pasos 2 a 4; D-931, D-932, D-933, D-1054</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cancelar las vencidas el 12/11/2026 a las 08:59.</td></tr><tr><td>2</td><td>Con el reloj en el 12/11/2026 a las 09:00, cancelar las vencidas el 12/11/2026 a las 09:00.</td></tr><tr><td>3</td><td>En otra situación inicial, cancelar las vencidas el 12/11/2026 a las 09:00 dentro de una operación que se deshace.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no se cancela ninguna, no se anuncia nada y no se envía ningún correo. Paso 2: las tres quedan &quot;Anulada&quot;, con sus items y sus importes y la fecha y hora de finalización 12/11/2026 09:00, y se devuelven; se anuncia tres veces &quot;Cancelación automática de reserva&quot; (sin usuario, con éxito), con los detalles &quot;RVA-00000001 (pasaron 48 horas)&quot;, &quot;RVA-00000002 (pasaron 48 horas)&quot; y &quot;RVA-00000003 (pasaron 48 horas)&quot;; Carlos Benítez recibe tres correos, uno por reserva, con el asunto &quot;Cancelación de reserva RVA-00000001&quot; (y los de las otras dos) y el cuerpo &quot;Hola Carlos:<br><br>Tu reserva RVA-00000001 fue cancelada porque pasaron 48 horas sin que se confirmara.<br><br>-Gama&quot;. El stock no cambia. Paso 3: las tres siguen &quot;Pendiente&quot; y no se envía ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1665 — Una reserva ya anulada o confirmada no se cancela por vencida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1665)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una reserva ya anulada o confirmada no se cancela por vencida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la cancelación no toque una reserva anulada o confirmada, ni repita la cancelación al llamarla dos veces.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126 pasos 2 a 4; D-932</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026 (dentro de las 48 horas de las reservas pendientes, D-945). Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cancelar RVA-00000001, pasar RVA-00000003 a &quot;Confirmada&quot; en la base y cancelar las vencidas el 12/11/2026 a las 09:00.</td></tr><tr><td>2</td><td>Volver a cancelar las vencidas a las 10:00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: solo RVA-00000002 queda &quot;Anulada&quot; por vencida, con un anuncio y un correo; RVA-00000001 sigue anulada y RVA-00000003, confirmada. Paso 2: no se cancela ninguna, no se anuncia nada, no se envía ningún correo y no se devuelve ninguna reserva.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1666 — Una reserva vencida con un cobro con Mercado Pago en curso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1666)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una reserva vencida con un cobro con Mercado Pago en curso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se cancele por vencida una reserva con un cobro con Mercado Pago en curso, y que sí se cancele en la llamada siguiente si la orden se cancela.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126; D-932</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La pasarela es la simulada. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Existe el cajero activo cajero1@gama.com.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 12/11/2026 a las 08:58, crear la orden de Mercado Pago de RVA-00000003 (como el cajero); a las 09:00, cancelar las vencidas.</td></tr><tr><td>2</td><td>Cancelar la orden y volver a cancelar las vencidas a las 09:01.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: RVA-00000001 y RVA-00000002 quedan &quot;Anulada&quot;; RVA-00000003 sigue &quot;Pendiente&quot;, sin anuncio ni correo. Paso 2: RVA-00000003 queda &quot;Anulada&quot;, con su anuncio y su correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1667 — La cancelación espera a una confirmación en curso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1667)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La cancelación espera a una confirmación en curso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la reserva vencida se está confirmando en otra operación, la cancelación espere y no la cancele.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y modelos de ventas, dos conexiones), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126; D-497, D-498, D-932</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Existe el cajero activo cajero1@gama.com.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 12/11/2026 a las 08:59, un minuto antes de que venza, mientras se confirma RVA-00000003 en efectivo (con la reserva bloqueada, sin terminar), cancelar las vencidas de las 09:00 desde otra conexión; terminar la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La cancelación espera a que termine la confirmación y cancela por vencida solo RVA-00000002. RVA-00000003 queda &quot;Confirmada&quot;, sin anuncio de cancelación por vencida ni correo. RVA-00000001 también queda &quot;Anulada&quot;, pero la canceló la confirmación, con el anuncio y el correo de la cancelación por el descuento: la venta de LAT004 revisa las reservas (D-497) y el plazo Verano ya terminó. La cancelación por vencimiento la encuentra anulada y no la toca.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1668 — La tarea de cada hora

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1668)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La tarea de cada hora</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea esté programada cada hora en punto y que cancele las reservas vencidas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, servicio y modelos de ventas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-934</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar las tareas programadas.</td></tr><tr><td>2</td><td>Ejecutar la tarea el 12/11/2026 a las 09:00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: está la tarea apps.ventas.tasks.cancelar_reservas_vencidas, cada hora en el minuto 0. Paso 2: las tres reservas quedan &quot;Anulada&quot;, con sus anuncios y sus correos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 26. La venta común con unidades reservadas (D-936 a D-938)

#### CP-1669 — Vender lo que no está reservado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1669)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Vender lo que no está reservado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la venta común pueda llevar hasta la cantidad en stock menos lo reservado, con el mensaje que nombra lo reservado, y el mensaje de siempre sin reservas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 4; D-936</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 20 (CP-948): el cliente activo &quot;Benítez, Carlos&quot; (carlos.benitez@correo.com), el gerente activo gerente@gama.com y el cajero activo cajero1@gama.com; TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026; y las reservas pendientes de Carlos Benítez del 10/11/2026 a las 09:00: RVA-00000001 (TOR001 2, con Verano), RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11) y RVA-00000003 (LAT004 2 del lote del 15/11).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar una venta con 28 de TOR001.</td></tr><tr><td>2</td><td>Armar una venta con 29 de TOR001.</td></tr><tr><td>3</td><td>Cancelar RVA-00000001 y armar una venta con 30 de TOR001.</td></tr><tr><td>4</td><td>Armar una venta con 31 de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se arma, con 28 de TOR001. Paso 2: se rechaza, en TOR001, con &quot;No hay stock suficiente: hay 28 disponibles para vender y 2 en reserva.&quot; Paso 3: se arma, con 30. Paso 4: se rechaza con &quot;No hay stock suficiente: hay 30.&quot; El stock de TOR001 sigue en 30.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1670 — Lo reservado por varias reservas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1670)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo reservado por varias reservas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que lo disponible descuente las unidades de todas las reservas pendientes del producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 4; D-936</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 20 (CP-948): el cliente activo &quot;Benítez, Carlos&quot; (carlos.benitez@correo.com), el gerente activo gerente@gama.com y el cajero activo cajero1@gama.com; TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026; y las reservas pendientes de Carlos Benítez del 10/11/2026 a las 09:00: RVA-00000001 (TOR001 2, con Verano), RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11) y RVA-00000003 (LAT004 2 del lote del 15/11).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar una venta con 43 de LAT004.</td></tr><tr><td>2</td><td>Armar una venta con 44 de LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se arma, con 43. Paso 2: se rechaza, en LAT004, con &quot;No hay stock suficiente: hay 43 disponibles para vender y 17 en reserva.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1671 — Lo reservado de un producto por peso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1671)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo reservado de un producto por peso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el mensaje de un producto que se vende por peso, con los kilos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 4; D-936</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 20 (CP-948): el cliente activo &quot;Benítez, Carlos&quot; (carlos.benitez@correo.com), el gerente activo gerente@gama.com y el cajero activo cajero1@gama.com; TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026; y las reservas pendientes de Carlos Benítez del 10/11/2026 a las 09:00: RVA-00000001 (TOR001 2, con Verano), RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11) y RVA-00000003 (LAT004 2 del lote del 15/11). Además, CEM001 &quot;Bolsa de cemento 25 kg&quot; (por peso, fraccionable) fraccionado en 2 bolsas: su fraccionado CEM001F tiene 50 kg en stock, con el plazo &quot;Obra&quot; (10 %, del 01/11 al 30/11); y la reserva pendiente RVA-00000004 de Carlos Benítez del 10/11/2026 a las 09:00, de 2,5 kg de CEM001F con Obra.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar una venta con 47,5 kg de CEM001F.</td></tr><tr><td>2</td><td>Armar una venta con 48 kg de CEM001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se arma, con 47,5 kg. Paso 2: se rechaza, en CEM001F, con &quot;No hay stock suficiente: hay 47,5 kg disponibles para vender y 2,5 kg en reserva.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1672 — Registrar la venta respeta lo reservado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1672)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Registrar la venta respeta lo reservado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si se reserva una unidad después de mostrar la venta, el registro la rechace por el stock, sin registrar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 4; D-332, D-936</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 20 (CP-948): el cliente activo &quot;Benítez, Carlos&quot; (carlos.benitez@correo.com), el gerente activo gerente@gama.com y el cajero activo cajero1@gama.com; TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026; y las reservas pendientes de Carlos Benítez del 10/11/2026 a las 09:00: RVA-00000001 (TOR001 2, con Verano), RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11) y RVA-00000003 (LAT004 2 del lote del 15/11).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar una venta con 28 de TOR001 (se muestra).</td></tr><tr><td>2</td><td>Antes de registrarla, se guarda en la base la reserva pendiente RVA-00000004 de Carlos Benítez con 1 de TOR001 (con Verano); registrar la venta mostrada, en efectivo, como el cajero.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: se rechaza, en TOR001, con &quot;No hay stock suficiente: hay 27 disponibles para vender y 3 en reserva.&quot; No se registra ninguna venta y el stock de TOR001 sigue en 30.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1673 — La orden de Mercado Pago respeta lo reservado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1673)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La orden de Mercado Pago respeta lo reservado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la orden de Mercado Pago de una venta común solo use lo que no está reservado y que sus unidades queden en cobro sin salir del stock.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76; D-366, D-936, D-1303, D-1306</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026. La pasarela es la simulada. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 20 (CP-948): el cliente activo &quot;Benítez, Carlos&quot; (carlos.benitez@correo.com), el gerente activo gerente@gama.com y el cajero activo cajero1@gama.com; TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026; y las reservas pendientes de Carlos Benítez del 10/11/2026 a las 09:00: RVA-00000001 (TOR001 2, con Verano), RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11) y RVA-00000003 (LAT004 2 del lote del 15/11).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear una orden con 29 de TOR001, como el cajero.</td></tr><tr><td>2</td><td>Crear una orden con 28 de TOR001.</td></tr><tr><td>3</td><td>Armar una venta con 1 de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza, en TOR001, con &quot;No hay stock suficiente: hay 28 disponibles para vender y 2 en reserva.&quot;, sin crear la orden. Paso 2: se crea la orden; TOR001 sigue con 30 en stock (28 en cobro y 2 reservadas). Paso 3: se rechaza con &quot;No hay stock suficiente: hay 0 disponibles para vender, 2 en reserva y 28 en un cobro pendiente.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1674 — Armar la venta cancela las reservas vencidas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1674)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Armar la venta cancela las reservas vencidas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al armar una venta, se cancelen antes las reservas vencidas, con sus avisos, y que lo reservado ya no cuente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-126; D-932, D-937</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 20 (CP-948): el cliente activo &quot;Benítez, Carlos&quot; (carlos.benitez@correo.com), el gerente activo gerente@gama.com y el cajero activo cajero1@gama.com; TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026; y las reservas pendientes de Carlos Benítez del 10/11/2026 a las 09:00: RVA-00000001 (TOR001 2, con Verano), RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11) y RVA-00000003 (LAT004 2 del lote del 15/11).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 12/11/2026 a las 08:59, armar una venta con 30 de TOR001.</td></tr><tr><td>2</td><td>A las 09:00, armar la misma venta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza con &quot;No hay stock suficiente: hay 28 disponibles para vender y 2 en reserva.&quot; y no se cancela ninguna reserva. Paso 2: se arma, con 30 de TOR001; las tres reservas quedan &quot;Anulada&quot;, con sus anuncios &quot;Cancelación automática de reserva&quot; (&quot;RVA-00000001 (pasaron 48 horas)&quot; y las otras dos) y sus correos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1675 — La venta no toca los lotes reservados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1675)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La venta no toca los lotes reservados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una venta común aplique el descuento por expiración solo a lo no reservado de los lotes y descuente los lotes salteando lo reservado, de modo que las reservas se puedan confirmar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76; D-936, D-939, D-940</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 20 (CP-948): el cliente activo &quot;Benítez, Carlos&quot; (carlos.benitez@correo.com), el gerente activo gerente@gama.com y el cajero activo cajero1@gama.com; TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026; y las reservas pendientes de Carlos Benítez del 10/11/2026 a las 09:00: RVA-00000001 (TOR001 2, con Verano), RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11) y RVA-00000003 (LAT004 2 del lote del 15/11).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar una venta en efectivo con 20 de LAT004, como el cajero.</td></tr><tr><td>2</td><td>Confirmar RVA-00000002 y RVA-00000003 en efectivo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la venta tiene dos items de LAT004: 13 con Vencimiento latex (25 %) y 7 sin descuento. LAT004 queda con 40 en stock y lotes de 10 (12/11), 7 (15/11) y 23 (30/12); las tres reservas siguen &quot;Pendiente&quot;. Paso 2: las dos se confirman; quedan los lotes del 30/12 (23).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1678 — Lo reservado de un empaquetado por peso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1678)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo reservado de un empaquetado por peso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el mensaje de un empaquetado por peso (se vende por bolsa) diga las unidades, no los kilos. (agregado por la mutación 36 de ventas, aprobado por el autor, respuesta 321)</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, descuentos, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 4; D-936</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El cliente activo &quot;Benítez, Carlos&quot;. CEM001 &quot;Bolsa de cemento 25 kg&quot; (empaquetado, por peso, 12 bolsas en stock) con el plazo &quot;Obra&quot; (10 %, del 01/11 al 30/11), y la reserva pendiente RVA-00000004 de Carlos Benítez del 10/11/2026 a las 09:00, de 2 bolsas de CEM001 con Obra.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Armar una venta con 10 bolsas de CEM001.</td></tr><tr><td>2</td><td>Armar una venta con 11 bolsas de CEM001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se arma, con 10. Paso 2: se rechaza, en CEM001, con &quot;No hay stock suficiente: hay 10 disponibles para vender y 2 en reserva.&quot; (sin kilos).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 27. La reserva vencida al confirmarla o cancelarla (D-945)

#### CP-1692 — Confirmar una reserva vencida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1692)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar una reserva vencida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una reserva que cumplió 48 horas no se confirme: se cancela, con su anuncio y su correo, y el error lo explica.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, clientes e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80; CU-126; D-931, D-932, D-945</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com). Existe CEM001 &quot;Bolsa de cemento 25 kg&quot; (empaquetado, por peso, fraccionable, 12 bolsas en stock, umbral mínimo 5) con el plazo &quot;Obra&quot; (10 %, del 01/11 al 30/11) sobre CEM001. Existe la reserva pendiente RVA-00000004 de Carlos Benítez, del 08/11/2026 a las 09:00, de 2 bolsas de CEM001 con Obra.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 10/11/2026 a las 08:59, controlar la confirmación de RVA-00000004.</td></tr><tr><td>2</td><td>El 10/11/2026 a las 09:00, controlarla otra vez.</td></tr><tr><td>3</td><td>Controlarla otra vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no hay error; RVA-00000004 sigue pendiente. Paso 2: &quot;La reserva RVA-00000004 se canceló: pasaron 48 horas desde que se hizo.&quot;; RVA-00000004 queda Anulada, con el anuncio &quot;Cancelación automática de reserva&quot;, detalle &quot;RVA-00000004 (pasaron 48 horas)&quot;, y el correo de la cancelación a Carlos Benítez. Paso 3: &quot;La reserva ya está anulada.&quot;; no hay otro anuncio ni otro correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1693 — Cancelar una reserva vencida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1693)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar una reserva vencida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que al cancelar una reserva que cumplió 48 horas se cancele por vencida y el error lo explique.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, clientes e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-81; CU-126; D-932, D-945</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 10/11/2026 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com). Existe CEM001 &quot;Bolsa de cemento 25 kg&quot; (empaquetado, por peso, fraccionable, 12 bolsas en stock, umbral mínimo 5) con el plazo &quot;Obra&quot; (10 %, del 01/11 al 30/11) sobre CEM001. Existe la reserva pendiente RVA-00000004 de Carlos Benítez, del 08/11/2026 a las 09:00, de 2 bolsas de CEM001 con Obra.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cancelar RVA-00000004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;La reserva RVA-00000004 se canceló: pasaron 48 horas desde que se hizo.&quot;; RVA-00000004 queda Anulada, con el anuncio &quot;Cancelación automática de reserva&quot; (no &quot;Cancelación de reserva&quot;) y el correo de la cancelación por vencida a Carlos Benítez.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1694 — Una reserva vencida con un cobro con Mercado Pago en curso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1694)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una reserva vencida con un cobro con Mercado Pago en curso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una reserva vencida con un cobro en curso no se cancele al controlarla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, clientes e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80; D-932, D-945</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 10/11/2026 09:01.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com). Existe CEM001 &quot;Bolsa de cemento 25 kg&quot; (empaquetado, por peso, fraccionable, 12 bolsas en stock, umbral mínimo 5) con el plazo &quot;Obra&quot; (10 %, del 01/11 al 30/11) sobre CEM001. Existe la reserva pendiente RVA-00000004 de Carlos Benítez, del 08/11/2026 a las 09:00, de 2 bolsas de CEM001 con Obra, con una orden de Mercado Pago pendiente creada el 10/11/2026 a las 08:58, antes de que venciera la reserva (la orden vence a las 09:03).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Controlar la confirmación de RVA-00000004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;La reserva tiene un cobro con Mercado Pago en curso.&quot;; RVA-00000004 sigue pendiente y no hay anuncio ni correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 28. La fecha de anulación y las fechas de la reserva (D-1052 a D-1054, D-1057)

#### CP-1966 — La fecha y la pérdida de la anulación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1966)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La fecha y la pérdida de la anulación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la fecha de anulación exista solo en una venta anulada y que la pérdida de la anulación sea 0 en una venta exitosa y en una anulada por devolución, en la validación y en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77 paso 6; RF-13; MR Venta; D-1052, D-1053</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1, el cliente Juan Pérez (DNI 30111222), el empaquetado activo por unidades TOR001 (Tornillo 6 mm) y el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001. Las ventas, de cajero1, del 26/10/2026 a las 10:30, en efectivo: subtotal 1000,00, descuento total 100,00, total 900,00, ganancia 200,00 y pérdida 0,00 (costo 700,00).</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar y guardar sin validar una venta exitosa con fecha de anulación 28/10/2026 a las 10:00.</td></tr><tr><td>2</td><td>Lo mismo, una venta anulada por &quot;Otro&quot; sin fecha de anulación y con pérdida por anulación 700,00.</td></tr><tr><td>3</td><td>Lo mismo, una venta exitosa con pérdida por anulación 100,00.</td></tr><tr><td>4</td><td>Lo mismo, una venta anulada por &quot;Devolución&quot; el 28/10/2026 a las 10:00 con pérdida por anulación 100,00.</td></tr><tr><td>5</td><td>Lo mismo, una venta anulada por &quot;Otro&quot; el 28/10/2026 a las 10:00 con pérdida por anulación −0,01.</td></tr><tr><td>6</td><td>Validar y guardar sin validar una venta anulada por &quot;Mercadería defectuosa&quot; el 28/10/2026 a las 10:00, con ganancia 200,00 y pérdida por anulación 700,00, y una exitosa sin fecha de anulación y con pérdida por anulación 0,00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: la validación informa el error en la fecha de anulación. Pasos 3 a 5: en la pérdida por anulación. En cada uno, la base rechaza la venta. Paso 6: no hay errores y las dos se guardan.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1967 — La fecha de finalización de la reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1967)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La fecha de finalización de la reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la fecha de finalización exista si y solo si la reserva no está pendiente, en la validación y en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80; CU-81; CU-126; MR Reserva; D-1054</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente Juan Pérez (DNI 30111222). Las reservas de Juan Pérez, hechas el 26/10/2026 a las 09:00: subtotal 1000,00, descuento total 200,00 y total 800,00.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar y guardar sin validar una reserva pendiente con fecha de finalización 27/10/2026 a las 10:00.</td></tr><tr><td>2</td><td>Lo mismo, una reserva confirmada sin fecha de finalización.</td></tr><tr><td>3</td><td>Lo mismo, una reserva anulada sin fecha de finalización.</td></tr><tr><td>4</td><td>Validar y guardar sin validar una reserva pendiente sin fecha de finalización, una confirmada y una anulada con fecha de finalización 27/10/2026 a las 10:00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 3: la validación informa el error en la fecha de finalización, y la base rechaza la reserva. Paso 4: no hay errores y las tres se guardan.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1968 — La migración de las ventas y las reservas que ya existen

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1968)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La migración de las ventas y las reservas que ya existen</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la migración complete las fechas y la pérdida de la anulación de las ventas y las reservas que ya existían, y que deshacerla devuelva las ventas anuladas como estaban.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (migración y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1053, D-1054, D-1057</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La base, en la migración anterior a la de este paso.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1 y el cliente Juan Pérez (DNI 30111222). Las ventas de cajero1, en efectivo, con total 900,00: VTA-00000001 (27/10/2026 10:30), anulada por &quot;Mercadería defectuosa&quot; como la dejaba la anulación anterior (ganancia 0,00 y pérdida 700,00); VTA-00000002 (27/10/2026 11:00), anulada por &quot;Devolución&quot; (ganancia 0,00 y pérdida 0,00); VTA-00000003 (27/10/2026 12:00), exitosa (ganancia 200,00); VTA-00000004 (26/10/2026 15:00), exitosa, de la reserva RVA-00000002. Las reservas de Juan Pérez: RVA-00000001 (26/10/2026 09:00), pendiente; RVA-00000002 (26/10/2026 09:30), confirmada; RVA-00000003 (26/10/2026 10:00), anulada.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aplicar la migración.</td></tr><tr><td>2</td><td>Deshacerla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: VTA-00000001 queda con fecha de anulación 27/10/2026 10:30, pérdida por anulación 700,00, ganancia 0,00 y pérdida 0,00; VTA-00000002, con fecha de anulación 27/10/2026 11:00 y pérdida por anulación 0,00; VTA-00000003 y VTA-00000004, sin fecha de anulación y con pérdida por anulación 0,00. RVA-00000001 queda sin fecha de finalización; RVA-00000002, con la de su venta (26/10/2026 15:00); RVA-00000003, con la de la reserva (26/10/2026 10:00). Las fechas de las reservas se conservan, ahora como fecha y hora de reservado. Paso 2: VTA-00000001 vuelve a ganancia 0,00 y pérdida 700,00; VTA-00000002, a ganancia y pérdida 0,00; las reservas conservan su fecha y hora.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 29. La orden de pago pasiva (D-1301 a D-1310)

#### CP-2284 — Las reglas de los items y de los lotes de la orden

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2284)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las reglas de los items y de los lotes de la orden</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los items de la orden tengan las reglas de los items de la reserva, que un lote no se repita en un item y que borrar la orden borre sus items y sus lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1302</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-713. Se creó a las 10:30 la orden de cajero1 de 2 unidades de TOR001, 10 de LAT001 y 2,5 kg de CEM001F.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar un item de la orden con cantidad 0; con el porcentaje 100; con un subtotal negativo.</td></tr><tr><td>2</td><td>Guardar en el item de LAT001 con 30 % otro lote del 30/10/2026; un lote con cantidad 0.</td></tr><tr><td>3</td><td>Guardar un item de CEM001F (fraccionado por peso, 89,60 el kg) con cantidad 0,01, y uno de TOR001 con porcentaje 99 (una unidad con &quot;Primavera&quot;) con un lote de cantidad 1.</td></tr><tr><td>4</td><td>Borrar la orden (directamente en la base).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: la validación informa el error en el dato y la base rechaza la escritura. Paso 3: se aceptan. Paso 4: se borran también sus items y sus lotes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2"></td></tr>
</table>

#### CP-2285 — Las unidades en cobro de un producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2285)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las unidades en cobro de un producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las unidades en cobro sumen los items de las órdenes pendientes de las ventas comunes, por producto y por lote, sin contar la orden de una reserva ni las órdenes terminadas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, inventario y descuentos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1303, D-1305</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. Son las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-990 (sección 23): Ana López; TOR001 (2240,00, stock 30) en el plazo &quot;Verano&quot; (20 %); LAT004 (2240,00, stock 60) con &quot;Vencimiento latex&quot; (25 %, 10 días) y lotes de 10 (12/11/2026), 20 (15/11/2026) y 30 (30/12/2026); y las reservas pendientes RVA-00000001 (TOR001 2), RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11) y RVA-00000003 (LAT004 2 del lote del 15/11).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear una orden de Ana López con 3 de TOR001 y 5 de LAT004; pedir las unidades en cobro y las reservadas de los dos, y las de cada lote.</td></tr><tr><td>2</td><td>Crear la orden de RVA-00000001 y pedirlas otra vez.</td></tr><tr><td>3</td><td>Cancelar la primera orden y pedirlas otra vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: las 5 de LAT004 llevan 25 % y salen del lote del 15/11 (el del 12/11 está todo reservado). En cobro: TOR001 3, sin lotes; LAT004 5, {15/11/2026: 5}. Reservadas: TOR001 2; LAT004 17. Paso 2: lo mismo: la orden de la reserva no suma nada en cobro y RVA-00000001 sigue reservada. Paso 3: en cobro, TOR001 0 y LAT004 0, sin lotes; las reservadas no cambian. En ningún paso cambia el stock (TOR001 30, LAT004 60).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2"></td></tr>
</table>

#### CP-2286 — El mensaje de falta de stock con unidades en cobro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2286)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El mensaje de falta de stock con unidades en cobro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el error de falta de stock nombre aparte las unidades de los cobros pendientes, con o sin reservas, en singular y en plural y en kilos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, inventario y descuentos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 4; D-1306</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. Son las 10:00. Para el paso 4: Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-990 (sección 23): Ana López; TOR001 (2240,00, stock 30) en el plazo &quot;Verano&quot; (20 %); LAT004 (2240,00, stock 60) con &quot;Vencimiento latex&quot; (25 %, 10 días) y lotes de 10 (12/11/2026), 20 (15/11/2026) y 30 (30/12/2026); y las reservas pendientes RVA-00000001 (TOR001 2), RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11) y RVA-00000003 (LAT004 2 del lote del 15/11). Para el paso 4, los de CP-713 (CEM001F con 50 kg).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear una orden con 1 de TOR001 y armar una venta con 28 de TOR001.</td></tr><tr><td>2</td><td>Crear otra orden con 2 de TOR001 y armar una venta con 26 de TOR001.</td></tr><tr><td>3</td><td>En otra situación inicial, sin reservas, crear una orden con 1 de TOR001 y armar una venta con 30 de TOR001.</td></tr><tr><td>4</td><td>Con los datos del paso 4, crear una orden con 2,5 kg de CEM001F y armar una venta con 50 kg de CEM001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza, en TOR001, con &quot;No hay stock suficiente: hay 27 disponibles para vender, 2 en reserva y 1 en un cobro pendiente.&quot; Paso 2: &quot;No hay stock suficiente: hay 25 disponibles para vender, 2 en reserva y 3 en cobros pendientes.&quot; Paso 3: &quot;No hay stock suficiente: hay 29 disponibles para vender y 1 en un cobro pendiente.&quot; Paso 4: &quot;No hay stock suficiente: hay 47,5 kg disponibles para vender y 2,5 kg en un cobro pendiente.&quot; El stock no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2"></td></tr>
</table>

#### CP-2287 — Los lotes apartados por una orden

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2287)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los lotes apartados por una orden</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que otra venta no use con descuento las unidades de un lote apartadas por una orden, que no las descuente al registrarse y que la aprobación las descuente de su lote.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, inventario y descuentos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-939, D-940, D-1303, D-1305, D-1307</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. Son las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-990 (sección 23): Ana López; TOR001 (2240,00, stock 30) en el plazo &quot;Verano&quot; (20 %); LAT004 (2240,00, stock 60) con &quot;Vencimiento latex&quot; (25 %, 10 días) y lotes de 10 (12/11/2026), 20 (15/11/2026) y 30 (30/12/2026); y las reservas pendientes RVA-00000001 (TOR001 2), RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11) y RVA-00000003 (LAT004 2 del lote del 15/11). Existe el cajero activo cajero1@gama.com.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear una orden de Ana López con 10 de LAT004.</td></tr><tr><td>2</td><td>Registrar en efectivo, como cajero1, una venta de 20 de LAT004.</td></tr><tr><td>3</td><td>Aprobar la orden.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: las 10 llevan 25 % y quedan apartadas del lote del 15/11; los lotes no cambian. Paso 2: la venta tiene dos items de LAT004: 3 con Vencimiento latex (lo libre del lote del 15/11: 20 − 7 reservadas − 10 en cobro) y 17 sin descuento; se descuentan 3 del lote del 15/11 y 17 del lote del 30/12: quedan 10 (12/11), 17 (15/11) y 13 (30/12), y LAT004 con 40. Paso 3: se descuentan las 10 del lote del 15/11, que queda con 7 (las reservadas); LAT004 queda con 30. Las reservas siguen &quot;Pendiente&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2"></td></tr>
</table>

#### CP-2288 — Rearmar lo cargado desde los items de la orden

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2288)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Rearmar lo cargado desde los items de la orden</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que lo cargado de una orden se rearme desde sus items, un par por producto en el orden de carga, y que la orden de una reserva no tenga nada cargado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1302, D-1311</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-713. Existen la reserva y los datos de CP-990 para el paso 2.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden de cajero1 de 10 unidades de LAT001, 2 de TOR001 y 2,5 kg de CEM001F, y pedir lo cargado de la orden.</td></tr><tr><td>2</td><td>Con los datos de CP-990, crear la orden de RVA-00000001 y pedir lo cargado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la orden tiene cuatro items (LAT001 6 con 30 %, LAT001 4 sin descuento, TOR001 2 y CEM001F 2,5); lo cargado es [(&quot;LAT001&quot;, 10), (&quot;TOR001&quot;, 2), (&quot;CEM001F&quot;, 2,5)], en ese orden. Paso 2: lo cargado está vacío.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2"></td></tr>
</table>

#### CP-2289 — El enlace de la promoción no ofrece lo que está en cobro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2289)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El enlace de la promoción no ofrece lo que está en cobro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el enlace de la promoción ofrezca solo lo disponible: el stock menos lo reservado y lo que está en un cobro pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de clientes, ventas e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1305</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. Son las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-990 (sección 23): Ana López; TOR001 (2240,00, stock 30) en el plazo &quot;Verano&quot; (20 %); LAT004 (2240,00, stock 60) con &quot;Vencimiento latex&quot; (25 %, 10 días) y lotes de 10 (12/11/2026), 20 (15/11/2026) y 30 (30/12/2026); y las reservas pendientes RVA-00000001 (TOR001 2), RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11) y RVA-00000003 (LAT004 2 del lote del 15/11). Carlos Benítez tiene el enlace de la promoción &quot;Verano&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear una orden de Ana López con 3 de TOR001 y pedir lo que ofrece el enlace de Carlos Benítez.</td></tr><tr><td>2</td><td>Cancelar la orden y pedirlo otra vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el enlace ofrece 25 de TOR001 (30 − 2 reservadas − 3 en cobro). Paso 2: ofrece 28.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2"></td></tr>
</table>

#### CP-2290 — Fraccionar no usa los paquetes en cobro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2290)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fraccionar no usa los paquetes en cobro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que fraccionar controle que la cantidad no supere los paquetes disponibles: el stock menos los reservados y los que están en un cobro pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de inventario y ventas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 excepción 5a; D-1313</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La bolsa CEM001 (25 kg, stock 10) con su fraccionado CEM001F (50 kg), sin reservas. Existe el usuario cajero1.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden de cajero1 de 3 bolsas de CEM001 y fraccionar 8 bolsas.</td></tr><tr><td>2</td><td>Fraccionar 7 bolsas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza con &quot;La cantidad a fraccionar supera el stock disponible.&quot; y no cambia nada. Paso 2: se fraccionan: CEM001 queda con 3 (las de la orden) y CEM001F suma 175 kg (225 kg); la orden sigue pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2"></td></tr>
</table>

#### CP-2291 — La orden de pago en el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2291)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La orden de pago en el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el admin muestre la orden de pago con sus items y sus lotes, de solo lectura.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin y modelos de ventas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-527, D-1312</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos. Hay una sesión del admin de un gerente con acceso al admin.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-713. Se creó a las 10:30 la orden de cajero1 de 2 unidades de TOR001, 10 de LAT001 y 2,5 kg de CEM001F, con el comentario &quot;Retira en mostrador&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la orden en el admin.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestran sus datos y sus cuatro items, cada uno con su producto, cantidad e importes; el de LAT001 con 30 %, con su lote (6 del 30/10/2026). No hay lo cargado, items ni lotes en JSON, campos para modificar ni el botón &quot;Guardar&quot;. No cambia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2"></td></tr>
</table>

#### CP-2295 — Aprobar sin el stock del producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2295)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aprobar sin el stock del producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el stock del producto quedó por debajo de lo que cobra la orden (un lote venció mientras se esperaba el pago), la aprobación se rechace por falta de stock y la orden siga pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-336, D-1307</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 23:58. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">LAT001 (Látex interior 4 L, expirable, sin descuento, precio de venta 224,00) con stock 14: un lote de 4 que vence el 27/10/2026 y uno de 10 que vence el 06/12/2026. Existe el usuario cajero1.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 23:58, crear la orden de 12 unidades de LAT001.</td></tr><tr><td>2</td><td>El 28/10/2026 a las 00:00, quitar los lotes vencidos (la tarea diaria).</td></tr><tr><td>3</td><td>A las 00:01, aprobar la orden.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la orden queda pendiente, sin lotes apartados (no hay descuento); LAT001 sigue con 14. Paso 2: se elimina el lote del 27/10 y LAT001 queda con 10. Paso 3: se rechaza con &quot;No hay stock suficiente para registrar la venta.&quot; y &quot;LAT001: hay 10.&quot;; no se registra la venta, LAT001 sigue con 10 y la orden sigue &quot;Pendiente&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2"></td></tr>
</table>

### 30. Mercado Pago real (D-1316 a D-1329)

#### CP-2296 — El pedido para crear la orden en Mercado Pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2296)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pedido para crear la orden en Mercado Pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica lo que el sistema le manda a Mercado Pago para crear la orden con el QR dinámico, y que tome de la respuesta el identificador y el texto del QR.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (conexión con Mercado Pago, con la respuesta simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 secuencia alternativa 6; RNF-17; D-1317, D-1319</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-713. La orden pendiente de cajero1 de 2 unidades de TOR001 con Primavera (total 358,40), creada a las 10:30. Mercado Pago responde 201 con el identificador ORD01JV3AW3NFSTSTB669F41NACDX y, en `type_response.qr_data`, el texto del QR &quot;00020101021243650016COM.MERCADOLIBRE0201306364PRUEBA&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden en Mercado Pago.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se hace un solo pedido: `POST https://api.mercadopago.com/v1/orders`, con los encabezados `Authorization: Bearer` y el token, y `X-Idempotency-Key` con la clave de cobro de la orden, y un tiempo máximo de 10 segundos. El cuerpo tiene `type` &quot;qr&quot;, `total_amount` &quot;358.40&quot;, `external_reference` con la clave de cobro, `expiration_time` &quot;PT5M&quot;, en `config.qr`, `external_pos_id` &quot;GAMA001CAJA1&quot; y `mode` &quot;dynamic&quot;, y en `transactions.payments` un solo pago con `amount` &quot;358.40&quot; (Mercado Pago lo exige: sin él responde 400 con `required_properties`). Devuelve ORD01JV3AW3NFSTSTB669F41NACDX y el texto del QR.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2297 — Los errores de la conexión con Mercado Pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2297)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los errores de la conexión con Mercado Pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una falla de conexión o una respuesta de error se informen con el error del módulo, y que la respuesta &quot;el cliente está pagando&quot; se distinga de las demás.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (conexión con Mercado Pago, con las respuestas simuladas), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1317</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La orden de CP-2296, ya creada en Mercado Pago con ORD01JV3AW3NFSTSTB669F41NACDX.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultarla, sin conexión con Mercado Pago.</td></tr><tr><td>2</td><td>Consultarla, sin respuesta dentro de los 10 segundos.</td></tr><tr><td>3</td><td>Consultarla, con la respuesta 401 (token inválido).</td></tr><tr><td>4</td><td>Cancelarla, con la respuesta 409 y el código &quot;instore_order_locked_error&quot;.</td></tr><tr><td>5</td><td>Cancelarla, con la respuesta 409 y el código &quot;order_already_canceled&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1, 2, 3 y 5: el error de Mercado Pago. Paso 4: el error del cliente pagando, distinto del de los demás pasos. Ningún paso cambia la orden.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2298 — Crear la orden de una venta común en Mercado Pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2298)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Crear la orden de una venta común en Mercado Pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con el token, crear la orden de una venta común la cree también en Mercado Pago y guarde su identificador y su QR; y que, sin el token, no se llame a Mercado Pago.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, conexión con Mercado Pago simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 secuencia alternativa 6; D-1318, D-1319, D-1327</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-713. Mercado Pago responde a la creación como en CP-2296.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden de cajero1 de 2 unidades de TOR001.</td></tr><tr><td>2</td><td>Sin `MERCADOPAGO_ACCESS_TOKEN` (vacío), crear otra orden de 2 unidades de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la orden queda &quot;Pendiente&quot;, con `id_mercadopago` ORD01JV3AW3NFSTSTB669F41NACDX y el texto del QR en `qr_mercadopago`; se hizo un pedido de creación con su clave de cobro; TOR001 sigue con 40 (2 en cobro). Paso 2: la orden queda &quot;Pendiente&quot;, con `id_mercadopago` y `qr_mercadopago` vacíos; no se hace ningún pedido a Mercado Pago. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2299 — Crear la orden de una reserva en Mercado Pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2299)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Crear la orden de una reserva en Mercado Pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con el token, crear la orden de una reserva la cree también en Mercado Pago, con el total de la reserva, y guarde su identificador y su QR.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, conexión con Mercado Pago simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 secuencia alternativa 6; D-1318, D-1319</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026, 10:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-990. Mercado Pago responde a la creación con el identificador ORD01JV3AW3NFSTSTB669F41NACDX y el texto del QR de CP-2296.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:00, crear la orden de Ana López de RVA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se hace un pedido de creación con `total_amount` &quot;3584.00&quot;, la clave de cobro de la orden como referencia y como clave de idempotencia, y `expiration_time` &quot;PT5M&quot;. La orden queda &quot;Pendiente&quot;, con vencimiento a las 10:05, `id_mercadopago` ORD01JV3AW3NFSTSTB669F41NACDX y el texto del QR; RVA-00000001 sigue &quot;Pendiente&quot; y TOR001 con 30.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2300 — Mercado Pago falla al crear la orden

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2300)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Mercado Pago falla al crear la orden</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si Mercado Pago no crea la orden, la orden del sistema quede cancelada y sus unidades libres.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, conexión con Mercado Pago simulada), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1319</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-713.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden de cajero1 de 2 unidades de TOR001, sin conexión con Mercado Pago.</td></tr><tr><td>2</td><td>Crear otra igual, con la respuesta 401 (token inválido).</td></tr><tr><td>3</td><td>Crear otra igual, con la respuesta 404 y el código &quot;pos_not_found&quot; (la caja no existe).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los tres, la creación se rechaza con &quot;No se pudo generar el cobro con Mercado Pago. Intente nuevamente o elija otro método de pago.&quot;; la orden del sistema queda &quot;Cancelada&quot;, sin identificador de Mercado Pago; TOR001 sigue con 40 y sin unidades en cobro; no se registra ninguna venta y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2301 — Preguntarle a Mercado Pago por la orden

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2301)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Preguntarle a Mercado Pago por la orden</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la revisión de una orden apruebe, termine o deje igual la orden según lo que responde Mercado Pago, y que no repita nada en una orden ya aprobada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas e inventario, conexión con Mercado Pago simulada), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 secuencia alternativa 6; RNF-17; D-1321, D-1307</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-713. A las 10:30 cajero1 creó en Mercado Pago cuatro órdenes de 2 unidades de TOR001 (total 358,40 cada una): A (ORD01JV3AW3NFSTSTB669F41NACDX), B (ORD01JV3AW3NFSTSTB669F41NACDY), C (ORD01JV3AW3NFSTSTB669F41NACDZ) y D (ORD01JV3AW3NFSTSTB669F41NACEA). Existe además la orden E, de 1 unidad de TOR001, creada sin token (sin identificador de Mercado Pago).</td></tr>
<tr><th rowspan="8" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:31, revisar A: Mercado Pago responde que espera el pago (&quot;created&quot;).</td></tr><tr><td>2</td><td>Revisar A: Mercado Pago responde que está pagada (&quot;processed&quot;, &quot;accredited&quot;), con la referencia de la orden y el monto de su total.</td></tr><tr><td>3</td><td>Revisar A otra vez, con la misma respuesta.</td></tr><tr><td>4</td><td>Revisar B: Mercado Pago responde &quot;canceled&quot;.</td></tr><tr><td>5</td><td>Revisar C: Mercado Pago responde &quot;expired&quot;.</td></tr><tr><td>6</td><td>Revisar D, sin conexión con Mercado Pago.</td></tr><tr><td>7</td><td>Revisar E.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: A sigue &quot;Pendiente&quot;; no se registra nada. Paso 2: A queda &quot;Aprobada&quot; con VTA-00000001, con Mercado Pago, por cajero1, total 358,40; TOR001 queda con 38; se anuncia &quot;Registro de venta&quot; realizado, a nombre de cajero1, con el detalle Total $ 358,40 con Mercado Pago. Paso 3: no cambia nada, no se registra otra venta y no se anuncia nada más. Paso 4: B queda &quot;Cancelada&quot;. Paso 5: C queda &quot;Vencida&quot;. Paso 6: D sigue &quot;Pendiente&quot; y la falla queda en el log. Paso 7: no se hace ningún pedido a Mercado Pago y E sigue &quot;Pendiente&quot;. En los pasos 4 a 7 no se registra ninguna venta y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2302 — Pagada pero con otra referencia o con otro monto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2302)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Pagada pero con otra referencia o con otro monto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si Mercado Pago dice que la orden está pagada pero con otra referencia o con otro monto, no se apruebe y la orden quede &quot;Sin registrar&quot;, con su anuncio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, conexión con Mercado Pago simulada), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1321, D-1325 (respuesta 1303)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-713. A las 10:30 cajero1 creó en Mercado Pago dos órdenes de 2 unidades de TOR001 (total 358,40): A (ORD01JV3AW3NFSTSTB669F41NACDX) y B (ORD01JV3AW3NFSTSTB669F41NACDY).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar A: Mercado Pago responde que está pagada (&quot;processed&quot;) con otra referencia.</td></tr><tr><td>2</td><td>Revisar B: Mercado Pago responde que está pagada (&quot;processed&quot;), con su referencia y el monto &quot;300.00&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos, la orden queda &quot;Sin registrar&quot;, sin venta; TOR001 sigue con 40; se anuncia una vez &quot;Pago sin registrar&quot;, a nombre de cajero1, con el detalle &quot;Orden de Mercado Pago ORD01JV3AW3NFSTSTB669F41NACDX por $ 358,40: El pago de Mercado Pago no coincide con la orden.&quot; (en el paso 2, con ORD01JV3AW3NFSTSTB669F41NACDY).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2303 — Vencer una orden que está en Mercado Pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2303)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Vencer una orden que está en Mercado Pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, antes de vencer una orden de Mercado Pago, se le pregunte su estado: si ya está pagada, se aprueba; si no, se cancela allá y vence; y si Mercado Pago no responde, vence igual.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, conexión con Mercado Pago simulada), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-17; D-1324, D-371</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-713. A las 10:30 cajero1 creó en Mercado Pago tres órdenes de 2 unidades de TOR001: A (ORD01JV3AW3NFSTSTB669F41NACDX), B (ORD01JV3AW3NFSTSTB669F41NACDY) y C (ORD01JV3AW3NFSTSTB669F41NACDZ); y la orden D, de 1 unidad, sin token.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:35, vencer las órdenes pendientes. Mercado Pago responde que A está pagada (&quot;processed&quot;, &quot;accredited&quot;), con la referencia de la orden y el monto de su total; que B espera el pago (&quot;created&quot;) y acepta cancelarla; y no responde por C.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">A queda &quot;Aprobada&quot; con VTA-00000001 y se anuncia &quot;Registro de venta&quot; realizado; TOR001 queda con 38. A B se le pide la cancelación en Mercado Pago (`POST /v1/orders/ORD01JV3AW3NFSTSTB669F41NACDY/cancel`) y queda &quot;Vencida&quot;. C queda &quot;Vencida&quot;. D queda &quot;Vencida&quot; sin ningún pedido a Mercado Pago. Ninguna orden queda pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2304 — El pago confirmado por Mercado Pago sin stock para registrarlo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2304)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pago confirmado por Mercado Pago sin stock para registrarlo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si Mercado Pago confirma el pago y falta stock para registrar la venta, la orden quede &quot;Sin registrar&quot; y se anuncie una sola vez, aunque se vuelva a revisar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas e inventario, conexión con Mercado Pago simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-1325, D-1307</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 23:58. Plazo del cobro: 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-2295: LAT001 (224,00, sin descuento) con stock 14, un lote de 4 que vence el 27/10/2026 y uno de 10 que vence el 06/12/2026. Existe el usuario cajero1.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 23:58, crear la orden de 12 unidades de LAT001 (total 2688,00), que se crea en Mercado Pago con ORD01JV3AW3NFSTSTB669F41NACDX.</td></tr><tr><td>2</td><td>El 28/10/2026 a las 00:00, quitar los lotes vencidos (la tarea diaria).</td></tr><tr><td>3</td><td>A las 00:01, revisar la orden: Mercado Pago responde que está pagada (&quot;processed&quot;, &quot;accredited&quot;), con la referencia de la orden y el monto de su total.</td></tr><tr><td>4</td><td>Revisarla otra vez, con la misma respuesta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: LAT001 queda con 10. Paso 3: no se registra la venta; LAT001 sigue con 10; la orden queda &quot;Sin registrar&quot;, sin venta; se anuncia &quot;Pago sin registrar&quot;, a nombre de cajero1, con el detalle &quot;Orden de Mercado Pago ORD01JV3AW3NFSTSTB669F41NACDX por $ 2.688,00: No hay stock suficiente para registrar la venta. LAT001: hay 10.&quot;. Paso 4: no cambia nada y no se anuncia nada más: hay un solo anuncio.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2305 — El pago que llega después de vencida o cancelada la orden

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2305)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pago que llega después de vencida o cancelada la orden</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si Mercado Pago confirma el pago de una orden que el sistema ya venció o canceló, la orden quede &quot;Sin registrar&quot;, con su anuncio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de ventas, conexión con Mercado Pago simulada), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1325</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-713. A las 10:30 cajero1 creó en Mercado Pago dos órdenes de 2 unidades de TOR001 (total 358,40): A (ORD01JV3AW3NFSTSTB669F41NACDX), que quedó &quot;Vencida&quot;, y B (ORD01JV3AW3NFSTSTB669F41NACDY), que quedó &quot;Cancelada&quot;, guardadas así directamente en la base.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:40, revisar A: Mercado Pago responde que está pagada (&quot;processed&quot;, &quot;accredited&quot;), con la referencia de la orden y el monto de su total.</td></tr><tr><td>2</td><td>Revisar B: Mercado Pago responde que está pagada (&quot;processed&quot;, &quot;accredited&quot;), con la referencia de la orden y el monto de su total.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos, no se registra ninguna venta; TOR001 sigue con 40; la orden queda &quot;Sin registrar&quot; y se anuncia una vez &quot;Pago sin registrar&quot;, a nombre de cajero1, con el detalle &quot;Orden de Mercado Pago ORD01JV3AW3NFSTSTB669F41NACDX por $ 358,40: La orden de pago ya no está pendiente.&quot; (en el paso 2, con ORD01JV3AW3NFSTSTB669F41NACDY).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2306 — El estado &quot;Sin registrar&quot;

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2306)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El estado &quot;Sin registrar&quot;</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la orden acepte el estado &quot;Sin registrar&quot;, sin venta, en la validación y en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1318, D-366</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-713. La orden pendiente de cajero1 de 2 unidades de TOR001.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar la orden con el estado &quot;Sin registrar&quot; y sin venta, y guardarla.</td></tr><tr><td>2</td><td>Guardar en la base la orden con el estado &quot;Sin registrar&quot; y una venta.</td></tr><tr><td>3</td><td>Guardar en la base la orden con el estado &quot;Pagada&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se valida y se guarda. Pasos 2 y 3: la base los rechaza, como cualquier estado sin su venta correspondiente o desconocido (D-366).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2307 — El comando configurar_mercadopago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2307)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El comando configurar_mercadopago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el comando cree en Mercado Pago la sucursal y la caja con los datos de ejemplo aprobados, y que no haga nada sin token ni cree otra caja si ya existe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (comando, conexión con Mercado Pago simulada), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1326</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">`MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Mercado Pago responde a la lectura del usuario con el identificador 1403498245; a la creación de la sucursal, con el identificador 1234567; y a la de la caja, con la caja creada.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin `MERCADOPAGO_ACCESS_TOKEN` (vacío), correr `python manage.py configurar_mercadopago`.</td></tr><tr><td>2</td><td>Con el token, correrlo.</td></tr><tr><td>3</td><td>Correrlo otra vez: Mercado Pago informa que la caja GAMA001CAJA1 ya existe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: informa que falta `MERCADOPAGO_ACCESS_TOKEN` y no hace ningún pedido. Paso 2: lee el usuario y crea la sucursal (`POST /users/1403498245/stores`) con el nombre &quot;Gama ferretería&quot;, `external_id` &quot;GAMA001&quot;, la calle &quot;Calle de Ejemplo&quot; con el número &quot;1234&quot;, la ciudad &quot;Posadas&quot;, la provincia &quot;Misiones&quot;, latitud -27.3671, longitud -55.8961, la referencia &quot;Datos de ejemplo&quot; y el horario de lunes a sábado de 08:00 a 12:00 y de 16:00 a 20:00; después, la caja (`POST /v2/pos`) con el nombre &quot;Caja 1&quot;, la sucursal 1234567, `external_id` &quot;GAMA001CAJA1&quot; y el modo atendido (&quot;pdv&quot;); termina con &quot;Caja creada: GAMA001CAJA1. Cargue MERCADOPAGO_CAJA=GAMA001CAJA1 en el .env.&quot;. Paso 3: informa que la caja ya existe y no crea otra.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3.2 Clasificación de los casos por sección

| Sección | Casos de prueba |
|---|---|
| 1. Venta | CP-558 a CP-565, CP-586 a CP-587 |
| 2. Códigos de la venta y de la reserva | CP-567, CP-582 |
| 3. Item de la venta | CP-568, CP-573 a CP-574, CP-589 |
| 4. Reserva y su item | CP-575 a CP-578, CP-777 |
| 5. Reglas de los items de la venta y de la reserva | CP-569 a CP-572, CP-583 a CP-585 |
| 6. Historial de descuentos | CP-579 a CP-581 |
| 7. Opciones en la base | CP-588 |
| 8. Armar la venta | CP-605 a CP-614, CP-628 |
| 9. Registrar la venta | CP-615 a CP-616, CP-618 a CP-623, CP-625 |
| 10. Registros simultáneos | CP-626 a CP-627 |
| 11. Historial de descuentos al registrar la venta | CP-638 a CP-640, CP-642, CP-644 |
| 12. Anular la venta | CP-645 a CP-652, CP-654, CP-775 |
| 13. Punto de contacto con inventario | CP-655 a CP-656 |
| 14. Clave de cobro | CP-685 a CP-688 |
| 15. Crear la orden de pago | CP-713 a CP-717 |
| 16. Aprobar la orden | CP-718 a CP-724 |
| 17. Rechazar, cancelar y vencer la orden | CP-725 a CP-732, CP-760 |
| 18. Punto de contacto: cobro pendiente | CP-733 |
| 19. Cancelar la reserva | CP-792 a CP-796 |
| 20. Cancelación automática de las reservas | CP-948, CP-949, CP-950, CP-951, CP-952, CP-953, CP-954, CP-960, CP-964 |
| 21. El correo de la cancelación | CP-956, CP-957 |
| 22. Confirmar la reserva | CP-965, CP-966, CP-967, CP-968, CP-969, CP-970, CP-971, CP-972, CP-981, CP-982, CP-983, CP-984, CP-985, CP-986, CP-989, CP-1325 |
| 23. Confirmar la reserva con Mercado Pago | CP-990, CP-991, CP-992, CP-993, CP-994, CP-995, CP-996, CP-997, CP-998, CP-1008, CP-1009, CP-1010 |
| 24. Admin | CP-1012, CP-1013 |
| 25. Las unidades reservadas y el vencimiento de las reservas | CP-1660 a CP-1668 |
| 26. La venta común con unidades reservadas | CP-1669 a CP-1675, CP-1678 |
| 27. La reserva vencida al confirmarla o cancelarla | CP-1692, CP-1693, CP-1694 |
| 28. La fecha de anulación y las fechas de la reserva | CP-1966, CP-1967, CP-1968 |
| 29. La orden de pago pasiva | CP-2284 a CP-2291, CP-2295 |
| 30. Mercado Pago real | CP-2296 a CP-2307 |

---

## 4. Trazabilidad

### 4.1 Elemento de la documentación → casos

| Elemento | Casos de prueba |
|---|---|
| CU-03 | CP-655, CP-656 |
| CU-76 | CP-558, CP-561, CP-567, CP-568, CP-572, CP-583, CP-586, CP-587, CP-605, CP-606, CP-607, CP-608, CP-609, CP-610, CP-611, CP-612, CP-613, CP-615, CP-616, CP-618, CP-619, CP-620, CP-621, CP-622, CP-623, CP-626, CP-627, CP-628, CP-642, CP-685, CP-686, CP-688, CP-713, CP-714, CP-717, CP-718, CP-721, CP-724, CP-725, CP-760, CP-1669, CP-1670, CP-1671, CP-1672, CP-1673, CP-1675, CP-1678, CP-2296, CP-2298, CP-2301; CP-2308, CP-2310, CP-2311, CP-2321 (en PRUEBAS_ventas_pantallas.md) |
| CU-77 | CP-561, CP-563, CP-587, CP-645, CP-646, CP-647, CP-648, CP-649, CP-650, CP-651, CP-652, CP-654, CP-775, CP-972 |
| CU-78 | CP-616 |
| CU-79 | CP-575, CP-577 |
| CU-80 | CP-565, CP-573, CP-575, CP-576, CP-965, CP-966, CP-967, CP-969, CP-981, CP-983, CP-989, CP-990, CP-991, CP-994, CP-996, CP-1008, CP-1010, CP-1325, CP-1660, CP-1661, CP-1662, CP-1692, CP-1694, CP-2299; CP-2316, CP-2322 (en PRUEBAS_ventas_pantallas.md) |
| CU-81 | CP-576, CP-792, CP-793, CP-794, CP-795, CP-796, CP-1693 |
| CU-100 | CP-579, CP-616, CP-623, CP-638, CP-639, CP-640, CP-642, CP-644 |
| CU-124 | CP-575, CP-777 |
| CU-126 | CP-948, CP-949, CP-950, CP-951, CP-952, CP-953, CP-954, CP-956, CP-957, CP-960, CP-964, CP-968, CP-985, CP-991, CP-993, CP-1664, CP-1665, CP-1666, CP-1667, CP-1674, CP-1692, CP-1693; CP-1690 (en PRUEBAS_clientes_modelos.md); CP-1695, CP-1696 (en PRUEBAS_ventas_pantallas.md) |
| CO-84 | CP-568, CP-605, CP-609 |
| CO-85 | CP-558, CP-608, CP-615, CP-618 |
| CO-86 | CP-558, CP-615 |
| CO-87 | CP-645, CP-646, CP-647, CP-648, CP-649, CP-650, CP-651, CP-652, CP-654, CP-775 |
| CO-88 | CP-563, CP-645, CP-646, CP-647, CP-648, CP-649, CP-650, CP-651, CP-652, CP-654 |
| CO-90 | CP-965 |
| CO-92 | CP-965 |
| CO-93 | CP-794 |
| CO-94 | CP-792, CP-793, CP-794, CP-795, CP-796 |
| RF-03 | CP-716 |
| RF-12 | CP-559, CP-615, CP-718, CP-719 |
| RF-13 | CP-561, CP-563, CP-587, CP-645, CP-646, CP-647, CP-648, CP-649, CP-650, CP-651, CP-652, CP-654 |
| RNF-04 | CP-605, CP-623 |
| RNF-05 | CP-607, CP-614, CP-616, CP-621, CP-623, CP-625, CP-638, CP-639, CP-640, CP-727 |
| RNF-07 | CP-728 |
| RNF-09 | CP-576 |
| RNF-17 | CP-721, CP-723, CP-725, CP-729, CP-732, CP-953 |
| MR | CP-558, CP-559, CP-560, CP-561, CP-562, CP-563, CP-564, CP-565, CP-567, CP-568, CP-569, CP-570, CP-571, CP-572, CP-573, CP-574, CP-575, CP-576, CP-577, CP-578, CP-579, CP-580, CP-581, CP-582, CP-583, CP-584, CP-585, CP-586, CP-587, CP-588, CP-589, CP-687, CP-777 |
| DSS | CP-713 |
| DSD | CP-792 |
| D-20 | CP-572 |
| D-41 | CP-622, CP-716 |
| D-51 | CP-656 |
| D-164 | CP-728 |
| D-293 | CP-558, CP-560, CP-565, CP-568, CP-573, CP-575, CP-579 |
| D-294 | CP-558, CP-559 |
| D-295 | CP-561, CP-588, CP-650 |
| D-296 | CP-568, CP-570, CP-577 |
| D-297 | CP-558, CP-560, CP-575 |
| D-298 | CP-579, CP-580, CP-616, CP-638, CP-639, CP-640, CP-642 |
| D-299 | CP-575 |
| D-300 | CP-564, CP-567, CP-582, CP-615 |
| D-301 | CP-558, CP-560, CP-562, CP-568, CP-569, CP-577, CP-583, CP-584, CP-586, CP-605, CP-615, CP-628 |
| D-302 | CP-562, CP-587, CP-615, CP-619, CP-620, CP-647, CP-719 |
| D-303 | CP-605, CP-607, CP-614, CP-621, CP-625, CP-638, CP-983, CP-1008 |
| D-304 | CP-648, CP-649, CP-775 |
| D-305 | CP-587, CP-645, CP-646, CP-647 |
| D-306 | CP-651 |
| D-307 | CP-563, CP-650 |
| D-308 | CP-612, CP-623, CP-627 |
| D-309 | CP-561, CP-588 |
| D-310 | CP-572, CP-609, CP-611 |
| D-311 | CP-575, CP-576, CP-588, CP-655, CP-792, CP-794 |
| D-312 | CP-793 |
| D-314 | CP-559, CP-575, CP-576 |
| D-315 | CP-564, CP-567, CP-582, CP-615, CP-626 |
| D-316 | CP-569, CP-577, CP-585 |
| D-317 | CP-562, CP-571, CP-576, CP-580, CP-585, CP-777 |
| D-318 | CP-572, CP-577, CP-611, CP-640 |
| D-319 | CP-563, CP-618, CP-650 |
| D-320 | CP-574, CP-578, CP-581, CP-589 |
| D-322 | CP-571, CP-583, CP-584, CP-628 |
| D-323 | CP-585 |
| D-324 | CP-586, CP-615, CP-777 |
| D-325 | CP-587, CP-645, CP-646 |
| D-326 | CP-582 |
| D-327 | CP-588 |
| D-331 | CP-605, CP-606, CP-607, CP-608, CP-609, CP-611, CP-612, CP-613, CP-628, CP-714 |
| D-332 | CP-608, CP-615, CP-616, CP-618, CP-619, CP-621, CP-622, CP-623, CP-642, CP-685, CP-686, CP-688, CP-1672 |
| D-334 | CP-623, CP-625, CP-644 |
| D-335 | CP-610 |
| D-336 | CP-614, CP-625, CP-727, CP-731 |
| D-337 | CP-615, CP-620, CP-719 |
| D-338 | CP-626, CP-627, CP-688 |
| D-343 | CP-616, CP-623, CP-638, CP-639, CP-640, CP-642, CP-644 |
| D-344 | CP-651 |
| D-345 | CP-644 |
| D-346 | CP-645, CP-646, CP-647, CP-648, CP-649, CP-650, CP-651, CP-654 |
| D-347 | CP-652, CP-654 |
| D-349 | CP-655, CP-656, CP-793 |
| D-359 | CP-685, CP-686, CP-687, CP-688 |
| D-366 | CP-713, CP-714, CP-715, CP-1673 |
| D-367 | CP-713, CP-714, CP-716, CP-717, CP-731 |
| D-368 | CP-718, CP-719, CP-720, CP-721, CP-722, CP-723, CP-724, CP-997 |
| D-369 | CP-718, CP-722 |
| D-370 | CP-724, CP-725, CP-726, CP-727, CP-728, CP-760 |
| D-371 | CP-721, CP-729, CP-730, CP-731, CP-732 |
| D-372 | CP-733 |
| D-373 | CP-717, CP-723, CP-724, CP-760 |
| D-398 | CP-775 |
| D-399 | CP-575, CP-777 |
| D-405 | CP-792, CP-793, CP-794, CP-795, CP-796 |
| D-495 | CP-948, CP-949, CP-950, CP-951, CP-952, CP-953, CP-964 |
| D-496 | CP-948, CP-949, CP-960, CP-993 |
| D-497 | CP-950, CP-951, CP-952, CP-953, CP-954, CP-964, CP-971, CP-981, CP-995 |
| D-498 | CP-960, CP-970, CP-982, CP-998, CP-1009, CP-1667 |
| D-499 | CP-956, CP-957, CP-960 |
| D-500 | CP-956 |
| D-505 | CP-965, CP-986 |
| D-506 | CP-966, CP-967, CP-971, CP-981, CP-983, CP-984, CP-989, CP-991, CP-1325 |
| D-507 | CP-968, CP-985, CP-991 |
| D-508 | CP-965, CP-969, CP-970, CP-981, CP-982, CP-985, CP-986 |
| D-512 | CP-972 |
| D-514 | CP-981, CP-982, CP-1010 |
| D-515 | CP-990 |
| D-516 | CP-990 |
| D-517 | CP-990, CP-991, CP-998, CP-1008, CP-1009, CP-1010 |
| D-518 | CP-992, CP-993, CP-998 |
| D-519 | CP-994, CP-995, CP-997, CP-998 |
| D-520 | CP-996, CP-1008 |
| D-521 | CP-990, CP-998 |
| D-526 | CP-1012 |
| D-527 | CP-1012, CP-1013 |
| D-529 | CP-1012, CP-1013 |
| D-929 | CP-1660, CP-1661, CP-1662 |
| D-930 | CP-1663 |
| D-931 | CP-1661, CP-1664 |
| D-932 | CP-1664, CP-1665, CP-1666, CP-1667, CP-1674 |
| D-933 | CP-1664 |
| D-934 | CP-1668 |
| D-936 | CP-1669, CP-1670, CP-1671, CP-1672, CP-1673, CP-1675, CP-1678 |
| D-937 | CP-1674 |
| D-939 | CP-1675; CP-1676 (en PRUEBAS_descuentos_modelos.md) |
| D-940 | CP-1675; CP-1677 (en PRUEBAS_inventario_modelos.md) |
| D-941 | CP-952; CP-1681, CP-1682 (en PRUEBAS_inventario_modelos.md) |
| D-945 | CP-1692, CP-1693, CP-1694; CP-1696 (en PRUEBAS_ventas_pantallas.md) |
| D-1052 | CP-645, CP-646, CP-1966; CP-1969, CP-1970 (en PRUEBAS_ventas_pantallas.md) |
| D-1053 | CP-587, CP-645, CP-646, CP-647, CP-649, CP-650, CP-652, CP-654, CP-1966, CP-1968; CP-764, CP-765, CP-1704 (en PRUEBAS_ventas_pantallas.md) |
| D-1054 | CP-792, CP-949, CP-965, CP-994, CP-1664, CP-1967, CP-1968; CP-1971 (en PRUEBAS_ventas_pantallas.md) |
| D-1056 | CP-1012 |
| D-1057 | CP-1968 |
| D-710 | CP-1325 |
| D-713 | CP-728 |
| D-1301 | CP-713, CP-716, CP-718, CP-725, CP-1673, CP-2285, CP-2287; CP-737 (en PRUEBAS_inventario_pantallas.md) |
| D-1302 | CP-713, CP-2284, CP-2288 |
| D-1303 | CP-713, CP-716, CP-727, CP-1673, CP-2285, CP-2287; CP-742 (en PRUEBAS_ventas_pantallas.md) |
| D-1304 | CP-990, CP-992, CP-1008, CP-1662; CP-1000 (en PRUEBAS_ventas_pantallas.md) |
| D-1305 | CP-731, CP-1662, CP-2285, CP-2287, CP-2289 |
| D-1306 | CP-717, CP-1673, CP-2286 |
| D-1307 | CP-716, CP-718, CP-721, CP-722, CP-727, CP-2295, CP-994, CP-995, CP-1008, CP-2287; CP-746, CP-2293 (en PRUEBAS_ventas_pantallas.md) |
| D-1308 | CP-721, CP-725, CP-726, CP-728, CP-729, CP-730, CP-732, CP-760, CP-992, CP-993, CP-996, CP-997 |
| D-1309 | CP-717, CP-723, CP-724 |
| D-1310 | CP-2284, CP-2285, CP-2286, CP-2287, CP-2288, CP-2289, CP-2290, CP-2291, CP-2295 |
| D-1316 | CP-2321, CP-2322 (en PRUEBAS_ventas_pantallas.md) |
| D-1317 | CP-2296, CP-2297 |
| D-1318 | CP-2298, CP-2299, CP-2306; CP-2317 (en PRUEBAS_ventas_pantallas.md) |
| D-1319 | CP-2296, CP-2298, CP-2299, CP-2300; CP-2309, CP-2321, CP-2322 (en PRUEBAS_ventas_pantallas.md) |
| D-1321 | CP-2301, CP-2302; CP-2310, CP-2311, CP-2312, CP-2316, CP-2321, CP-2322 (en PRUEBAS_ventas_pantallas.md) |
| D-1324 | CP-2303 |
| D-1325 | CP-2302, CP-2304, CP-2305; CP-2318 (en PRUEBAS_ventas_pantallas.md); CP-2319 (en PRUEBAS_notificaciones_destinatarios.md); CP-2320 (en PRUEBAS_auditoria_ventas_clientes.md) |
| D-1326 | CP-2307 |
| D-1327 | CP-2298, CP-2307; CP-2308 (en PRUEBAS_ventas_pantallas.md) |
| D-1328 | CP-2296 a CP-2307; CP-2308 a CP-2318, CP-2321, CP-2322 (en PRUEBAS_ventas_pantallas.md) |
| D-1329 | Sección 5 |

---

## 5. Cambios a realizar en la documentación del TF

| Documento | Cambio | Decisión |
|---|---|---|
| Modelo relacional, Venta | Agregar `clave_cobro` (uuid, obligatorio, único): la clave de idempotencia del cobro, para no registrar dos veces la misma venta. | D-359 |
| CU-76 (secuencia alternativa 6) | Al confirmar con Mercado Pago se crea una orden de pago que aparta las unidades de forma pasiva (el stock no baja mientras se espera el pago); al aprobarse se descuenta el stock y se registra la venta con los precios de la orden, aunque hayan cambiado. Si se rechaza, vence o se cancela, sus unidades quedan libres. | D-367, D-368, D-370, D-1301, D-1303, D-1307, D-1308 |
| RNF-17 | El tiempo de espera es de 5 minutos (configurable). | D-371 |
| Modelo relacional | Agregar `OrdenPago` (clave de cobro, cajero, estado, comentario, total, fechas de creación y de vencimiento, venta y reserva), `ItemOrdenPago` (los items de la orden de una venta común, con los mismos datos que `ItemReserva`) y `LoteOrdenPago` (item, fecha de vencimiento del lote y cantidad). | D-366, D-1302 |
| Modelo relacional, Venta | `id_cliente` NOT NULL → admite nulo. | D-294 |
| Modelo relacional (enum `razon_anulacion`) y DSD CO-88 | "Reembolso" → "Devolución". | D-295 |
| Modelo relacional, ItemVenta e ItemReserva | `nombre_producto`: de 50 a 100 caracteres. | D-296 |
| Modelo relacional, Venta y Reserva | `fecha` y `hora` → un solo atributo `fecha_hora`. | D-297 |
| Modelo relacional, HistorialDescuento; CU-100 (paso 3) | Agregar `nombre_producto`, `cod_producto`, `porcentaje_desc` y `cant_vendida`. Una entrada por cada item de la venta con descuento; "producto al que afectaron" → la copia del nombre y el código del producto y la cantidad vendida. | D-298 |
| Modelo relacional, Reserva | Quitar `ganancia` y `perdida`. | D-299 |
| Modelo relacional, Reserva | Agregar `subtotal` y `descuento_total`, como en `Venta`. | D-399 |
| Modelo relacional, Venta | Agregar `subtotal` y `descuento_total`. | D-301 |
| Modelo relacional, ItemVenta e ItemReserva | `porcentaje_desc` y `descuento_monto`: NOT NULL (0 en un item sin descuento). | D-316 |
| CU-76 (paso 13) | "el costo de reposición de la mercadería vendida" → "el precio de compra de la mercadería vendida". | D-302 |
| CO-84 (postcondición) | "se asoció el descuento a la instancia iv" → las unidades se reparten en items según el descuento que les corresponde, empezando por el de mayor porcentaje. | D-303 |
| CU-77 (precondición, paso 2 y excepción 2), RF-13 (descripción y condiciones de verificación), CO-87 (precondición) | "menos de 30 días" / "dentro de 30 días" → "hasta 30 días hábiles (de lunes a sábado), contados desde el día siguiente a la venta". | D-304 |
| CU-77 (paso 6 y postcondición), RF-13, CO-88 (postcondición) | Unificar la pérdida al anular por una razón distinta de "Devolución": es el costo de la mercadería (total − ganancia + pérdida anterior) y reemplaza a la pérdida anterior; la ganancia queda en 0. Hoy RF-13 dice "el precio total", CU-77 "los ingresos" y CO-88 "en base al valor de ganancias". En la descripción de RF-13, "En caso de seleccionar 'Otro'" → "Mercadería defectuosa" u "Otro". | D-305 |
| DSD CO-88 | Quitar el error por notas vacías: las notas son opcionales. | D-307 |
| CU-76 (secuencia típica) | Agregar que el stock también se controla al cargar cada producto, como en el DSD de CO-84. | D-308 |
| CU-80 (paso 8), CO-92 (postcondición), RNF-09 (descripción y condición de verificación) | La reserva confirmada queda "Confirmada", no "Exitosa" (RNF-09 dice además "Existosa"). | D-311 |
| CU-81 | La reserva cancelada queda "Anulada", no "cancelada". | D-311 |
| Modelo relacional (enum `estado_venta_reserva`) | Separar en dos: estado de la venta ("Exitosa", "Anulada") y estado de la reserva ("Pendiente", "Confirmada", "Anulada"). | D-309, D-311 |
| CU-80 (secuencia alternativa 4) | ~~"con sus unidades reservadas" → la reserva no aparta unidades.~~ Ya no corresponde: la reserva aparta sus unidades (el TF queda como está). | D-312, D-928 |
| CU-80 (excepción 6) | &quot;la orden permanece pendiente&quot; → &quot;la reserva permanece pendiente&quot;. | D-520 |
| CO-83 y su DSD | El contrato se llama `solicitarRegistrarVenta` y el DSD `solicitarRegistroVenta`: unificar. | — |
| CO-86 y su DSD | El contrato es `confirmarRegistroVenta()` sin parámetros y el DSD `confirmarRegistroVenta(confirmacion_pago)`: unificar. | — |
| CO-90 y el DSD de CU-80 | El contrato se llama `solicitarConfirmarReserva` y el DSD `confirmarReserva(cod_reserva)`: unificar. | — |
| Página 287 | Los diagramas de CO-90 y CO-91 están cambiados: bajo "CO-90" aparece el de `seleccionarMetodoPago`. | — |
| CO-89 (referencias) | CU-77 → CU-78. | — |
| CU-83 | Se titula "Buscar ventas por cajero" en el caso de uso extendido y "Filtrar ventas por cajero" en la lista: unificar. | — |
| CU-76 (paso 4 y excepción 4) | Agregar que un producto sin precio de venta (0) se rechaza al cargarlo. | D-335 |
| CU-76 (pasos 8 y 9) | Al confirmar, la venta se vuelve a armar con los datos de ese momento y se compara entera con la mostrada: si algo cambió, no se registra y se muestra la venta recalculada. | D-308, D-334 |
| RNF-04 | Si un descuento por plazo y uno por expiración tienen el mismo porcentaje, predomina el de expiración; entre dos plazos con el mismo porcentaje, se aplica el creado primero. | D-333 |
| CU-76 (paso 12); RNF-05 | Los lotes vencidos que la tarea diaria no eliminó se eliminan antes de vender: sus unidades no se venden. | D-336 |
| CU-76 | "Exposiciones" → "Excepciones". | — |
| CU-81 (paso 6) | "orden" → "reserva". | — |
| CU-126 | Además del descuento que deja de estar vigente, una reserva se cancela sola a las 48 horas de hecha (con su aviso y su correo al cliente, como la cancelación por el descuento). | D-931, D-932, D-933 |
| CU-79, CU-113, RNF-09 | La reserva aparta sus unidades (de forma pasiva: el stock no cambia hasta confirmarla) y dura 48 horas. | D-928 |
| CU-76 (excepción 4) | Lo que se puede vender es la cantidad en stock menos las unidades reservadas; el mensaje nombra lo reservado. | D-936 |
| Modelo relacional, Venta | Agregar `fecha_hora_anulacion` (datetime; vacío mientras la venta está exitosa) y `perdida_anulacion` (number(10,2), not null: 0 en una venta exitosa y en una anulada por devolución; si no, el costo de la mercadería). Una venta anulada conserva su ganancia y su pérdida: se quita la regla de que no tiene ganancia. | D-1052, D-1053 |
| Modelo relacional, Reserva | `fecha_hora` → `fecha_hora_reservado`. Agregar `fecha_hora_finalizacion` (datetime; vacío mientras la reserva está pendiente). | D-1054 |
| CU-77 (paso 6 y postcondición), CO-88 | Al anular se registra la fecha y hora de la anulación; la ganancia y la pérdida de la venta no cambian, y la pérdida de la anulación se guarda aparte (0 por devolución; si no, el costo de la mercadería). | D-1052, D-1053 |
| CU-80, CU-81, CU-126 (postcondiciones) | Al confirmar o cancelar una reserva (a mano o sola) se registra su fecha y hora de finalización. | D-1054 |
| CU-80 (secuencia alternativa 6) | La orden de pago de una reserva no aparta nada aparte (la reserva ya aparta sus unidades); al aprobarse se descuenta el stock, como al confirmar con efectivo. | D-1304, D-1307 |
| RF-03 | Con Mercado Pago, la reposición automática se inicia al aprobarse el pago, cuando el stock queda bajo el umbral, y no al crear la orden. | D-1301, D-1307 |
| CU-76 (excepción 4) | Si hay unidades en un cobro pendiente, el mensaje de falta de stock las nombra aparte. | D-1306 |
| RNF-17 | "esperar la confirmación mediante WebHook antes de registrar la venta como exitosa" → esperar la confirmación del pago por parte de Mercado Pago (aviso por webhook o consulta del estado de la orden); un aviso de Mercado Pago no se cree: el estado se le pregunta a Mercado Pago. | D-1321, D-1322, D-1329 |
| CU-76 y CU-80 (secuencia alternativa 6) | Con Mercado Pago se muestra el QR real de la orden creada en Mercado Pago; si Mercado Pago confirma el pago y la venta no se puede registrar, la orden queda "Sin registrar" y se avisa al cajero y al gerente, que devuelve el dinero desde el panel de Mercado Pago si corresponde (el sistema no devuelve dinero). | D-1319, D-1320, D-1325, D-1329 |
| Modelo relacional, OrdenPago | Agregar `id_mercadopago` (varchar, único, nulo) y `qr_mercadopago` (texto, nulo), y el estado "Sin registrar" en el enum `estado_orden_pago`. | D-1318 |

---

## 6. Análisis de caja blanca (D-918)

Hecho el 17/11/2026, con la cobertura de cada prueba de ventas (`--cov-branch --cov-context=test`): 1570 de 1573 sentencias y 469 de 472 ramas. En cada operación, las decisiones van de la vista al modelo; los caminos independientes son el camino exitoso más uno por cada decisión con el otro resultado (V(G) = decisiones + 1). La columna &quot;Lo recorre&quot; nombra los casos que fuerzan cada resultado y verifican lo que produce.

**Verificación con mutantes.** Cada decisión que en ventas es un `if` o un `except` se mutó (la condición negada, el `except` que no atrapa o el control salteado) y se corrieron solo los casos citados para ella: **los 93 mutantes se detectan** ([Pruebas_Mutacion_Ventas_34.md](Pruebas_Mutacion_Ventas_34.md)). Las decisiones marcadas con * no se mutaron porque no son una rama del código de ventas (una llamada, un filtro, un bloqueo o una decisión de otro módulo); las verifica su caso de caja negra.

### 6.1 Registrar una venta en efectivo

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Tiene el permiso? (en cada paso) | CP-690 |
| 2 | ¿Lo cargado se puede leer? (lista, renglones, cantidad finita y bajo el tope) | CP-697 |
| 3 | Agregar: ¿el código y la cantidad son válidos? | CP-709, CP-1311 |
| 4 | Armar: ¿hay productos? | CP-608, CP-698 |
| 5 | Armar: ¿el producto existe y está activo? | CP-609, CP-695 |
| 6 | Armar: ¿tiene precio de venta? | CP-610 |
| 7 | Armar: ¿la cantidad es válida para el producto? | CP-611 |
| 8 | Armar: ¿alcanza el stock? | CP-612, CP-698 |
| 9 | Armar: ¿el total está bajo el tope? | CP-1311 |
| 10 | Confirmar: ¿el método y el comentario son válidos? | CP-698 |
| 11 | Confirmar: ¿se sigue pudiendo armar después del control? | CP-772 |
| 12 | Cobrar: ¿el comprobante está firmado y vigente? | CP-705 |
| 13 | Cobrar: ¿ese cobro ya registró la venta? (doble clic) | CP-686, CP-706 |
| 14 | Cobrar: ¿está marcada la casilla? | CP-701 |
| 15 | Registrar: ¿la venta cambió? (vuelve a la confirmación) | CP-623, CP-703 |
| 16 | ¿Cambió y ya no se puede armar? | CP-712 |
| 17 | ¿Otro rechazo del registro? (stock o producto) | CP-704, CP-773 |
| 18 | ¿Falla de forma inesperada? | CP-711 |
| 19 | ¿El producto es fraccionado? (descuenta el paquete) | CP-615 |
| 20 | ¿El item tiene descuento? ¿Por expiración? (historial y lotes) | CP-621, CP-638, CP-640 |
| 21 | ¿El stock queda bajo el umbral? (reposición) * | CP-622 |

21 decisiones: **22 caminos, todos recorridos.**

### 6.2 Cobrar una venta con Mercado Pago

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Tiene el permiso? | CP-757 |
| 2 | ¿Efectivo o Mercado Pago? ¿Pasa los controles de la confirmación? | CP-698 (pasos 6 a 8), CP-742 |
| 3 | Crear la orden: ¿hay órdenes pasadas de plazo? (las vence antes) * | CP-731 |
| 4 | Crear: ¿el armado o el comentario fallan? | CP-714 |
| 5 | Crear: ¿hay otra orden o venta en curso por la última unidad? * | CP-717 |
| 6 | Crear: ¿el producto tiene lotes? (los aparta) | CP-713 |
| 7 | Crear: ¿el stock queda bajo el umbral? * | CP-716 |
| 8 | ¿La orden es del cajero, existe y su clave se puede leer? | CP-756 |
| 9 | ¿La pasarela es la simulada? | CP-744 |
| 10 | Consulta: ¿la orden está pendiente, aprobada o terminada de otra forma? | CP-745, CP-746, CP-747, CP-748, CP-749, CP-750 |
| 11 | Webhook: ¿la firma es válida y la clave está configurada? | CP-753 |
| 12 | Webhook: ¿los datos son válidos y la orden existe? | CP-755 |
| 13 | ¿El aviso es aprobado o rechazado? | CP-746, CP-748 |
| 14 | Aprobar: ¿la orden ya no está pendiente? | CP-720, CP-723, CP-724, CP-752 |
| 15 | Aprobar: ¿pasó su plazo? (se vence) | CP-721, CP-752 |
| 16 | Aprobar: ¿falla el registro? | CP-722, CP-758 |
| 17 | Terminar: ¿el estado se admite y la orden sigue pendiente? | CP-726, CP-750 |
| 18 | Terminar: ¿hay lotes para devolver? * | CP-725 |
| 19 | Vencer: ¿la orden está bloqueada por otra operación? ¿Falla la tarea? | CP-730, CP-732 |

19 decisiones: **20 caminos, todos recorridos.**

### 6.3 Anular una venta

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Tiene el permiso? | CP-768 |
| 2 | ¿La venta existe? | CP-763, CP-767 |
| 3 | ¿Ya está anulada? (al pedirla, aceptar, volver y confirmar) | CP-763, CP-767 |
| 4 | ¿El plazo sigue vigente? (en la pantalla) | CP-763, CP-767 |
| 5 | ¿La razón y las notas son válidas? | CP-766 |
| 6 | Modelo, con la venta bloqueada: ¿otro la anuló mientras tanto? | CP-652, CP-654, CP-776 |
| 7 | Modelo: ¿el plazo sigue vigente? | CP-648 |
| 8 | ¿La razón es &quot;Devolución&quot; u otra? | CP-645, CP-646 |
| 9 | Modelo: ¿los datos son válidos? (si no, la venta vuelve a sus datos) | CP-650, CP-654 |
| 10 | ¿Falla de forma inesperada? | CP-769 |

10 decisiones: **11 caminos, todos recorridos.**

### 6.4 Confirmar una reserva (en efectivo y con Mercado Pago)

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Tiene el permiso? | CP-978, CP-1005 |
| 2 | ¿Tiene un cobro en curso? (el mismo usuario vuelve a él; otro no puede confirmarla ni cancelarla) | CP-992, CP-1004 |
| 3 | ¿Algo impide confirmar? (no existe, no está pendiente, no hay stock, quedó obsoleta), al abrir, aceptar, volver y registrar | CP-967, CP-968, CP-969, CP-977 |
| 4 | ¿El método de pago es válido? | CP-975, CP-980 |
| 5 | ¿Efectivo o Mercado Pago? | CP-975, CP-1000 |
| 6 | ¿Está marcada la casilla del cobro? | CP-976 |
| 7 | Con la reserva bloqueada: ¿cambió su estado mientras tanto? | CP-970, CP-986, CP-988 |
| 8 | Con los productos bloqueados: ¿alcanzan el stock y el lote? | CP-967, CP-981, CP-1010 |
| 9 | ¿El item tiene lote? (descuenta su lote, o desde el que vence primero) | CP-966, CP-983, CP-1008 |
| 10 | ¿Hay un lote de otro producto que vence el mismo día? * | CP-1325 |
| 11 | ¿Termina un lote que tenía otras reservas? * | CP-971, CP-995 |
| 12 | ¿Falla de forma inesperada? | CP-979, CP-1006 |
| 13 | La orden: ¿aprobada, rechazada, vencida o cancelada? | CP-1001, CP-1002, CP-1003 |

13 decisiones: **14 caminos, todos recorridos.**

### 6.5 La cancelación automática de las reservas

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Hay reservas pendientes? | CP-948, CP-949 |
| 2 | ¿El descuento del item es por plazo o por expiración? | CP-949, CP-950 |
| 3 | Plazo: ¿se sigue aplicando? | CP-949, CP-954 |
| 4 | Expiración: ¿está dado de baja, el lote quedó fuera de la anticipación o el lote ya no existe (ni apartado)? | CP-950, CP-951, CP-952, CP-953 |
| 5 | ¿El item no tiene descuento? | Ninguno: no puede ocurrir |
| 6 | Con la reserva bloqueada: ¿ya no está pendiente o tiene un cobro en curso? | CP-960, CP-993 |
| 7 | ¿Falla el correo? * | CP-957 |

7 decisiones: **8 caminos.** El 5 no se puede recorrer: todo item de reserva se crea con el descuento de su promoción, y ese descuento no se puede borrar mientras la reserva lo use. Queda como protección (respuesta 216).

### 6.6 Lo que la cobertura no ejecuta

- `descuento_obsoleto`, el item de reserva sin descuento: es la rama de protección de 6.5.
- `ItemReserva.clean`, las dos reglas de la fecha del lote: no las ejecutan las pruebas de ventas, pero las prueba CP-932, en [PRUEBAS_clientes_modelos.md](../../Clientes/pruebas/PRUEBAS_clientes_modelos.md) (D-480).
