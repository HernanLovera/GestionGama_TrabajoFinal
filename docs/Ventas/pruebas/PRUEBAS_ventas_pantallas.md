# Pruebas — Pantallas del módulo de Ventas

| | |
|---|---|
| **Módulo** | Gestión de ventas (vistas y plantillas) |
| **Alcance de esta versión** | Paso 6 del plan del módulo: la pantalla de ventas con sus pestañas, la lista, los filtros y la búsqueda (CU-82 a CU-86), la ventana de los productos de una venta (CU-78) y el historial de descuentos (CU-100). Paso 7: el registro de una venta en efectivo (CU-76). Paso 8: el cobro con Mercado Pago con la pasarela simulada y el webhook. Corrección del registro: los controles pasan a formularios (D-390 a D-395). Paso 9: anular una venta desde la pantalla (CU-77), con un formulario y una dirección por paso (D-396, D-397). Paso 9b: la pestaña de reservas, con la lista, los filtros, la búsqueda y la ventana de los productos de una reserva (CU-122 a CU-125; D-400 a D-404). Paso 10a: cancelar una reserva desde la pestaña de reservas (CU-81; D-406 a D-409). Corrección de las pautas: lo enviado se controla con formularios, y la consulta del cobro sin la pantalla de carga (D-482 a D-493). Paso 10b: el correo al cliente al cancelar una reserva (CU-81 paso 5; D-499, en el documento del modelo). Paso 10c: confirmar una reserva con efectivo (CU-80; D-509 a D-511, y las del modelo). El recorrido completo de una reserva, del alta del cliente a la confirmación (D-906). El recorrido completo de cada caso de uso (D-951). Paso 2a del plan de informes: la fecha y la pérdida de la anulación y la fecha de finalización de la reserva en pantalla (D-1055). El rendimiento del alta (D-1297, en PRUEBAS_general.md; RNF-12). |
| **Código de pruebas** | `apps/ventas/tests/test_vistas_ventas.py` (secciones 1 a 4), `apps/ventas/tests/test_vistas_detalle.py` (sección 5), `apps/ventas/tests/test_vistas_historial.py` (sección 6), `apps/ventas/tests/test_vistas_registro.py` (sección 7), `apps/ventas/tests/test_vistas_cobro.py` (sección 8), `apps/ventas/tests/test_vistas_anular.py` (sección 9), `apps/ventas/tests/test_vistas_reservas.py` (secciones 10 y 11), `apps/ventas/tests/test_vistas_cancelar_reserva.py` (sección 12); el paso 10c, `apps/ventas/tests/test_vistas_confirmar_reserva.py`; el recorrido completo de una reserva (D-906), en el mismo archivo, sección 18; el recorrido completo de CU-76 y CU-77 (D-951), en `test_vistas_registro.py` y `test_vistas_anular.py`, sección 20 |
| **Documentos relacionados** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-293 a D-350), [PRUEBAS_descuentos_pantallas.md](../../Descuentos/pruebas/PRUEBAS_descuentos_pantallas.md) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-657 y D-351 en adelante). El estado se completa después de ejecutar la prueba.

---

## 1. Estrategia

- **Qué se prueba.** La pantalla de ventas: que muestre lo que piden los CU, RF-15 y las decisiones del autor, con los datos del modelo. Las reglas del modelo ya las verifica su documento y no se repiten.
- **Cómo.** Pruebas de integración con el cliente de pruebas de Django: cada caso pide la pantalla como lo haría el navegador, y ejercita juntos la vista, la plantilla y el modelo.
- **Datos.** Las ventas se registran con las operaciones del modelo (`armar`, `registrar`, `anular`) con fecha y hora como dato; el cliente de una venta se asigna directamente en la base (no hay operación todavía). La reposición automática se simula (D-43). Los permisos no se simulan.
- **Qué se prueba (paso 7).** La ventana del registro de venta en efectivo: la carga, agregar y quitar, la confirmación con la casilla del cobro, el registro, el doble envío, cancelar y el permiso (D-360 a D-365). La fecha y la hora se fijan en la de referencia (congeladas en las pruebas), porque el registro usa el momento actual.
- **Qué se prueba (paso 8).** El cobro con Mercado Pago (D-376 a D-382): la confirmación con el QR simulado, la consulta del estado, el aprobado, el rechazo, el vencimiento y la cancelación, el webhook (la firma, los datos inválidos, los avisos repetidos, sin sesión ni CSRF), la simulación y el acceso. El webhook se llama como lo haría la pasarela: un POST con el cuerpo y la firma. La hora se congela.
- **Qué se prueba (formularios del registro).** Que cada error del registro se informe en su campo, leyendo el formulario que recibe la plantilla (`form_agregar_producto`, `form_confirmar_venta`, `form_cobro`) y verificando que el texto aparezca en la ventana (D-390 a D-393).
- **Qué se prueba (paso 9b).** La pestaña de reservas (D-400 a D-404): la barra, la lista con sus columnas, el orden y las páginas, la columna de las acciones, cada filtro y la búsqueda, sus combinaciones y los valores inválidos, la ventana de los productos de una reserva y el acceso. Las reservas se crean directamente en la base, con sus items y con importes que cuadran (D-322, D-399): todavía no hay una operación que las cree (módulo de clientes). Lo que se hace en el navegador (limpiar los filtros) se revisa a mano.
- **Qué se prueba (paso 10a).** Cancelar una reserva (D-406 a D-409): el botón según el estado y el permiso, la ventana con los datos de la reserva y la pregunta, las reservas que no se pueden cancelar al pedir la ventana y al confirmar, la cancelación con su recarga, su mensaje y su anuncio, el cambio de la reserva entre el control de la pantalla y la cancelación (simulado en ese momento), la falla inesperada (simulada) y el acceso. Las reservas son las de la pestaña (paso 9b). Cerrar la ventana con &quot;Volver&quot; o la cruz se resuelve en el navegador: se verifica que esos botones no pidan nada al servidor.
- **Qué se prueba (corrección de las pautas).** Los datos enviados que no se pueden validar o no corresponden en los filtros, los enlaces de las páginas, quitar un producto, el método y el comentario al volver a mostrar la carga, la orden del cobro, la simulación y el aviso de la pasarela, y la consulta del cobro sin la pantalla de carga (D-482 a D-493).
- **Qué no entra.** El Mercado Pago real (paso 12), anular una venta (paso 9), las reservas y lo que se resuelve solo en el navegador (desplegar la fila al hacer clic, limpiar los filtros), que se revisa a mano: las pruebas verifican que el contenido esté en la respuesta.

---

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-351 | **Permiso para ver las ventas.** `ventas.ver_ventas` (respuesta provisoria: gerente y empleado, los actores de CU-78 y CU-82 a CU-86), como `inventario.ver_inventario` y `descuentos.ver_descuentos`. Sin él, el botón &quot;Ventas&quot; del menú lateral no aparece y, si se pide la pantalla igual, se muestra que no tiene acceso. También lo piden la ventana de los productos de una venta y el historial de descuentos. Las consultas (mostrar, filtrar, buscar, ver productos, ver el historial) no modifican nada y no se anuncian. Se activan la dirección `/ventas/` y el botón del menú. |
| D-352 | **Pestañas &quot;Ventas&quot; y &quot;Reservas&quot;** (respuestas del autor, 28/10/2026), como en descuentos (D-183): parámetro `pestana` = &quot;ventas&quot; (la que se muestra por defecto) o &quot;reservas&quot;; una pestaña desconocida muestra la de ventas. Cambiar de pestaña es un enlace normal. Hasta el paso de las reservas, la pestaña &quot;Reservas&quot; muestra solo el aviso La consulta de reservas todavía no está disponible. Los botones de la barra superior y los filtros son de la pestaña &quot;Ventas&quot;. |
| D-353 | **Barra superior de la pestaña Ventas** (respuestas del autor, 28/10/2026): el título &quot;Ventas&quot; con el contador (&quot;N ventas&quot;), el botón principal &quot;Registrar venta&quot; y, a su derecha, el botón secundario &quot;Consultar historial de descuentos&quot;, como los de las clasificaciones en inventario. &quot;Registrar venta&quot; se muestra pero no hace nada hasta el paso 7. |
| D-354 | **Lista de ventas** (RF-15, CU-78): código, fecha y hora, cajero (su nombre completo), total cobrado, estado (&quot;Exitosa&quot; o &quot;Anulada&quot;) y el botón &quot;Ver productos (N)&quot; (N: cantidad de items). De la más reciente a la más antigua, 15 por página, con el total de resultados (&quot;1 venta&quot;, &quot;N ventas&quot;). Al hacer clic en una venta, la fila se despliega con el método de pago, la ganancia, la pérdida y el comentario (o &quot;Sin comentario&quot;); el cliente, si tiene; y, si está anulada, la razón y las notas. Sin resultados: No se encontraron ventas., con la sugerencia de ajustar o limpiar los filtros. **Completado por D-1055 (21/11/2026).** |
| D-355 | **Ventana &quot;Ver productos&quot;** (CU-78; armada como el HTML anterior, por indicación del autor): dos columnas. &quot;Datos de la venta&quot;: código, fecha y hora, cajero, método de pago, estado, ganancia, pérdida, comentario, el cliente si tiene y, si está anulada, la razón y las notas. &quot;Lista de productos&quot;: nombre, código, cantidad, precio unitario, descuento (el porcentaje, o una raya) y total de cada item, tal como se guardaron al vender; abajo, el subtotal, los descuentos (solo si hay) y el precio total. Si la venta no existe: La venta no existe. **Completado por D-1055 (21/11/2026).** |
| D-356 | **Filtros y búsqueda** (CU-82 a CU-86; respuestas del autor, 28/10/2026): estado (Todas, Exitosas o Anuladas), cajero (&quot;Todos&quot; y los usuarios que registraron alguna venta, por nombre), fecha (la jornada en hora local, sin la hora), método de pago (Todos, Efectivo o Mercado Pago) y código (contiene el texto, sin distinguir mayúsculas, sin los espacios de los extremos, mientras se escribe). Se combinan entre sí; hay un botón para limpiarlos. Al cambiarlos, la pantalla pide solo la lista y el contador (HTMX). Un filtro vacío equivale a &quot;Todos&quot;; un valor inválido (un cajero o un estado que no existe, una fecha mal escrita) no produce un error: muestra que no se encontraron ventas. |
| D-357 | **Historial de descuentos** (CU-100; pedido del autor, 28/10/2026): el botón &quot;Consultar historial de descuentos&quot; abre una ventana como la del historial de un producto, con todas las entradas, de la más reciente a la más antigua, de a 10 por página: fecha y hora, código de la venta, descuento, tipo, porcentaje, código y nombre del producto, y cantidad vendida. Sin filtros. No tiene un permiso propio: lo ve quien puede ver las ventas (D-351). Sin entradas: Todavía no se aplicó ningún descuento en una venta. |
| D-360 | **Permiso para registrar ventas** (respuestas del autor, 28/10/2026). `ventas.registrar_venta` (respuesta provisoria: gerente y empleado, los actores de CU-76). Sin él, el botón &quot;Registrar venta&quot; no aparece y, si se pide la ventana o cualquier operación del registro igual, se informa No tiene acceso para registrar ventas. |
| D-361 | **La ventana del registro** (respuestas del autor, 28/10/2026; armada como el HTML anterior). Dos columnas: a la izquierda, la cantidad (1 por defecto; vuelve a 1 después de cada producto agregado), el código con el botón &quot;Agregar&quot; (Enter en el código también agrega: es lo que hace el escáner), el método de pago (&quot;Efectivo&quot;; &quot;Mercado Pago&quot; visible pero deshabilitado hasta el paso 8) y el comentario; a la derecha, el comprobante: nombre, código, cantidad, precio, descuento y total de cada renglón, con un botón para quitarlo, y el subtotal, los descuentos y el total. La venta en curso vive en la ventana: lo cargado (solo códigos y cantidades) viaja oculto en el formulario y el servidor la arma de nuevo con `Venta.armar` en cada paso; los precios nunca vienen del navegador. Escanear un producto equivale a cargar su código con la cantidad del campo, también en un fraccionado: no se pide la cantidad aparte (cambia RF-14). |
| D-362 | **Agregar y quitar.** Agregar suma la cantidad al producto: el mismo código cargado varias veces queda en el mismo renglón (o en sus dos renglones, si lleva dos descuentos). Si el producto no se puede agregar (no existe, no tiene precio, la cantidad no es válida, no hay stock), se informa el error de `armar` y lo cargado antes queda igual. Quitar un renglón quita el producto completo, aunque esté en dos renglones; para cambiar la cantidad, se quita y se vuelve a cargar. Si lo cargado llega roto o alterado (no es una lista de códigos y cantidades), la ventana vuelve sin productos con el aviso No se pudo leer la venta en curso. Cárguela de nuevo., y conserva el método de pago y el comentario. |
| D-363 | **Confirmar la venta y el cobro** (respuestas del autor, 28/10/2026). &quot;Confirmar venta&quot; controla que haya al menos un producto (Cargue al menos un producto.), el método de pago (Mercado Pago se rechaza hasta el paso 8), el comentario (hasta 200 caracteres) y que `armar` no informe errores; si algo falla, vuelve a la carga con el error en su dato. Si está bien, muestra la confirmación, como el HTML anterior: el resumen recalculado, el método, el comentario y, para efectivo, la casilla &quot;El cobro fue efectuado&quot;: el botón para confirmar el cobro se habilita al marcarla, y el servidor también la exige (sin ella: Confirme que el cobro fue efectuado.). En el paso 8, para Mercado Pago, la casilla se reemplaza por el QR. &quot;Volver&quot; regresa a la carga con lo cargado, el método y el comentario. El comprobante que se confirma viaja firmado por el servidor (`django.core.signing`), con su clave de cobro (D-359), y vence a la hora: si la firma no coincide, se responde como lo cargado roto (D-362); si venció, se vuelve a la carga con La confirmación venció. Confírmela de nuevo. |
| D-364 | **Registrar.** Confirmar el cobro registra con `Venta.registrar`, con los items del comprobante firmado y su clave de cobro, y lo anuncia como &quot;Registro de venta&quot; con el detalle Total $ X en efectivo (el código se asigna al registrar). Si se registra, la página se recarga y la lista muestra Venta VTA-… registrada con éxito. Si la venta cambió, se muestra la confirmación con el comprobante nuevo, una clave nueva y el aviso de que cambió; si `armar` informa un error (por ejemplo, falta stock), se vuelve a la carga con el error. El mismo cobro enviado dos veces registra una sola venta y las dos respuestas muestran el mismo éxito. |
| D-365 | **Cancelar** (CU-76, secuencia alternativa del paso 7). Con productos cargados, &quot;Cancelar&quot; pregunta ¿Cancelar la venta? Se perderán los productos cargados., con &quot;Sí, cancelar&quot; (cierra la ventana) y &quot;Volver&quot; (regresa a la carga). Sin productos, cierra la ventana directamente. Cargar, quitar, confirmar la venta, volver y cancelar no modifican nada y no se anuncian. |
| D-376 | **Mercado Pago en la ventana del registro** (respuestas del autor, 28/10/2026, paso 8; cambia D-361, D-363 y D-365 para Mercado Pago). &quot;Mercado Pago&quot; se puede elegir. &quot;Confirmar venta&quot; con Mercado Pago hace los mismos controles que con efectivo y, si están bien, **crea la orden** (`OrdenPago.crear`, D-367), que aparta el stock. Si falla (por ejemplo, otro vendió el stock), se vuelve a la carga con el error. La confirmación muestra el resumen de la orden, el método y el comentario y, en lugar de la casilla, el **QR simulado**: un recuadro con el texto &quot;QR simulado&quot;, el total y Vence a las HH:MM, con Esperando el pago… y el botón &quot;Cancelar el cobro&quot;. La ventana identifica la orden por su clave de cobro y, cada 3 segundos, consulta su estado. Mientras está pendiente, la consulta no cambia la ventana. Crear la orden no se anuncia. |
| D-377 | **El resultado del cobro en la ventana** (CU-76 excepción 10; RNF-17). Al consultar el estado: si la orden se aprobó, la página se recarga y la lista muestra Venta VTA-… registrada con éxito.; si se rechazó, se vuelve a la carga con lo cargado, Mercado Pago y el comentario, y el aviso El pago fue rechazado. Reintente o elija otro método de pago.; si venció (la consulta también la vence si pasó su plazo, D-371), lo mismo con El pago no se confirmó dentro del plazo. Reintente o elija otro método de pago. &quot;Cancelar el cobro&quot; cancela la orden (`terminar`, D-370) y vuelve a la carga con lo cargado, sin aviso; si la orden ya no estaba pendiente, responde según su estado (por ejemplo, si ya se aprobó, recarga con el éxito). Si el cajero cierra la ventana, la orden sigue: si se aprueba, la venta se registra igual. Rechazar, vencer y cancelar no se anuncian. |
| D-378 | **El webhook y su seguridad** (RNF-17; riesgo R-02; respuestas del autor, 28/10/2026). `POST /ventas/pasarela/aviso/`, sin sesión y sin la protección CSRF (la pasarela no tiene el token), porque lo llama Mercado Pago. El cuerpo es JSON: `{&quot;orden&quot;: clave de cobro, &quot;estado&quot;: &quot;aprobado&quot; o &quot;rechazado&quot;}`, con la firma en el encabezado `X-Firma`: HMAC-SHA256 del cuerpo con la clave secreta `MERCADOPAGO_WEBHOOK_SECRET` (en el `.env`; no es el access token, que usa nuestro sistema para llamar a Mercado Pago). La firma se compara en tiempo constante. Una firma ausente o que no coincide, o una clave secreta sin configurar, se rechaza (403) y queda en el log, sin cambiar nada. Con la firma válida: un cuerpo que no es ese JSON o un estado desconocido, 400; una orden que no existe, 404. Si no, aprueba (`aprobar`, D-368) o rechaza (`terminar`) la orden y responde 200; un aviso de una orden que ya no está pendiente o que venció responde 200 sin registrar nada, para que Mercado Pago no lo reenvíe. El monto y los productos salen siempre de la orden guardada, nunca del aviso. Solo acepta POST. |
| D-379 | **La pasarela simulada** (respuestas del autor, 28/10/2026). `PASARELA_SIMULADA` (verdadero por defecto) muestra en la confirmación los botones &quot;Simular pago aprobado&quot; y &quot;Simular pago rechazado&quot;. Cada uno arma el aviso, lo firma con la clave secreta (`firmar_aviso`, en `apps/ventas/pasarela.py`, junto con `firma_valida`) y lo procesa igual que el webhook; después responde como la consulta del estado. Con la pasarela no simulada, los botones no aparecen y la dirección responde que no existe (404). En el paso 12 se quitan la opción, los botones y `firmar_aviso`, y `firma_valida` y el webhook se adaptan al formato de Mercado Pago. |
| D-380 | **Quién puede consultar, cancelar y simular.** Las tres operaciones piden la sesión y el permiso `ventas.registrar_venta` (sin él, No tiene acceso para registrar ventas.), y solo actúan sobre una orden del mismo cajero: una clave que no es de una orden suya (de otro cajero, inexistente o mal formada) se responde como lo cargado roto (D-362), sin cambiar nada. |
| D-381 | **Anuncio del registro con Mercado Pago** (punto 8 aprobado por el autor). La aprobación (por el webhook o por la simulación) se anuncia como &quot;Registro de venta&quot; a nombre del cajero que creó la orden, con el detalle Total $ X con Mercado Pago. Un aviso repetido o de una orden que ya no está pendiente no se anuncia (la aprobación se rechaza como un error de validación, que no se anuncia). |
| D-382 | **Falla inesperada al aprobar.** Si el registro falla de forma inesperada, se anuncia como no realizado y la orden sigue pendiente. Con la simulación, la página se recarga con No se pudo registrar la venta. Intente nuevamente.; con el webhook, responde 500, para que Mercado Pago reintente. |
| D-383 | **Permiso para anular ventas** (respuestas del autor, 01/11/2026). `ventas.anular_venta` (respuesta provisoria: gerente y empleado, los actores de CU-77). Cualquier usuario con el permiso anula cualquier venta, también las de otros cajeros: lo registra la auditoría (D-348). Sin el permiso no aparece la columna &quot;Acciones&quot; ni el botón y, si se pide la ventana o la anulación igual, se informa No tiene acceso para anular ventas. |
| D-384 | **El botón de anular** (pedido del autor). La lista suma al final la columna &quot;Acciones&quot; con un botón rojo, como el de dar de baja un producto, con un &quot;−&quot; en lugar del tacho. Se ve en la fila, sin desplegarla, y aparece **siempre**: también en las ventas anuladas y en las que tienen el plazo vencido. Abre la ventana de la anulación de esa venta. |
| D-385 | **Pedir la anulación** (CU-77 pasos 1 y 2, excepción 2; CO-87; DSD de CO-87). Al tocar el botón, el sistema busca la venta y controla, con la fecha de hoy y el plazo de D-304: si no existe, La venta no existe.; si ya está anulada, La venta ya está anulada.; si el plazo venció, El plazo de anulación se encuentra vencido. (si las dos cosas pasan, se informa que ya está anulada). Cada error se muestra en la ventana de aviso común. Si se puede anular, abre la ventana de la anulación. Abrirla no modifica nada ni se anuncia. |
| D-386 | **La ventana de la anulación** (CU-77 pasos 3 y 4, secuencia alternativa 4; imagen del autor, 01/11/2026). Tres columnas. &quot;Datos de la venta&quot; y &quot;Lista de productos&quot; son las de la ventana &quot;Ver productos&quot; (D-355), que pasan a una plantilla compartida (`_detalle_venta.html`) que usan las dos ventanas. La tercera, &quot;Anular venta&quot;: &quot;Razón de anulación&quot; (una lista con &quot;Seleccionar…&quot;, sin valor, elegido de entrada, y las tres razones) y &quot;Notas de la anulación&quot; (texto opcional de hasta 200 caracteres, con la indicación &quot;Texto&quot;; se llama como el dato de la venta anulada, D-355, para no confundirlo con el comentario de la venta), y los botones &quot;Aceptar&quot; y &quot;Cancelar&quot;. &quot;Cancelar&quot; y la cruz cierran la ventana sin pedir nada al servidor: la venta no cambia. |
| D-387 | **Confirmar la anulación** (CU-77 pasos 4 a 7, excepción 4; CO-88; DSD de CO-88). &quot;Aceptar&quot; anula con `Venta.anular` (D-346, D-347), con la razón, las notas y la fecha de hoy. Si la razón falta o no es una de las tres, o las notas superan los 200 caracteres, vuelve la ventana con el error debajo del dato y con lo elegido y lo escrito, y la venta no cambia (las notas vacías no son un error, aunque el DSD de CO-88 las trate así: D-346). Si la venta ya no se puede anular (otro usuario la anuló mientras la ventana estaba abierta, el plazo venció o la venta no existe), se informa en la ventana de aviso. Si se anula, la pantalla se recarga con sus filtros y muestra Venta VTA-… anulada con éxito.; se anuncia &quot;Anulación de venta&quot; con el código de la venta como detalle, sin la razón. Los errores de los datos no se anuncian. Si la anulación falla de forma inesperada, la pantalla se recarga con No se pudo anular la venta. Intente nuevamente., la venta no cambia y se anuncia como no realizada. |
| D-388 | **Anulación y seguridad.** La ventana se pide con GET y la anulación solo con POST, con la protección CSRF; otro método se rechaza (405). Las dos piden la sesión y el permiso. Se anula también una venta cobrada con Mercado Pago: el sistema no devuelve el dinero (las limitaciones del TF lo dejan fuera), solo cambia la venta. Anular no cambia el stock, los lotes, los items ni el historial de descuentos (D-306, D-344). |
| D-389 | **La confirmación de la anulación** (pedido del autor, 01/11/2026; cambia D-387). &quot;Aceptar&quot; ya no anula: primero controla que la venta se pueda anular (si no, la ventana de aviso) y la razón y las notas (si hay un error, vuelve la ventana con el error en el dato). Si todo está bien, abre la ventana de confirmación, como las de descuentos: el ícono de advertencia, ¿Está seguro de que quiere anular la venta VTA-…? Esta acción no se puede deshacer. y los botones &quot;Sí, anular&quot; y &quot;Volver&quot;, que reenvían la razón y las notas ocultas. &quot;Sí, anular&quot; anula como D-387, con los mismos controles (si en el medio otro usuario la anuló o el plazo venció, la ventana de aviso; si la razón o las notas llegan alteradas, vuelve la ventana de la anulación con el error). &quot;Volver&quot; vuelve a la ventana de la anulación con la razón y las notas como se habían cargado, sin errores (si la venta ya no se puede anular, la ventana de aviso). Aceptar, confirmar y volver usan la misma dirección de la anulación, con POST. Ni la confirmación ni volver modifican ni anuncian nada. |
| D-390 | **Los controles del registro van en formularios** (pedido del autor, 01/11/2026; corrige la implementación del paso 7 y del paso 8). Lo que se envía en el registro se controla en formularios de `apps/ventas/forms.py`, no en la vista: `AgregarProductoForm` (&quot;Agregar&quot;: la cantidad, el código y lo cargado), `ConfirmarVentaForm` (&quot;Confirmar venta&quot;, con efectivo y con Mercado Pago: el método de pago, el comentario y lo cargado), `CobroForm` (&quot;Confirmar el cobro&quot;: el comprobante firmado y la casilla) y `CargasForm` (quitar, volver y cancelar: solo lo cargado). La ventana de la carga tiene dos formularios separados, uno por botón, como la ventana de los lotes en descuentos. Los mensajes son los de D-362 y D-363. |
| D-391 | **Lo cargado es un campo de cada formulario** (respuesta del autor, 01/11/2026). `cargas` es un campo de `CargasForm`, `AgregarProductoForm` y `ConfirmarVentaForm`, que controla que sea una lista de códigos y cantidades; si no lo es, la ventana responde como dice D-362 (sin productos, con el aviso No se pudo leer la venta en curso. Cárguela de nuevo.). El comprobante firmado de la confirmación lo controla `CobroForm`: si la firma no coincide, como lo cargado roto; si venció, como dice D-363. `CobroForm` no tiene el campo `cargas`: el cobro toma lo cargado del comprobante firmado (corrección del 01/11/2026, aprobada por el autor). |
| D-392 | **Dónde se informa cada error** (respuestas del autor, 01/11/2026). &quot;Agregar&quot;: el código vacío (Ingrese el código del producto.) en el código; una cantidad que no es un número (La cantidad debe ser un número.) en la cantidad; los errores de `Venta.armar` del producto que se agrega (no fue encontrado, sin precio, cantidad no válida, sin stock), que el modelo informa en el código del producto (D-331), en el código. El formulario llama a `armar` al controlarse. &quot;Confirmar venta&quot;: sin productos (Cargue al menos un producto.) y los errores de `armar` en lo cargado, que se muestran arriba de la lista del comprobante; el método de pago (Seleccione un método de pago.) y el comentario (El comentario admite hasta 200 caracteres.), cada uno en su campo. Con Mercado Pago, un error al crear la orden también va en lo cargado. &quot;Confirmar el cobro&quot;: la casilla sin marcar (Confirme que el cobro fue efectuado.) en la casilla. Lo que informe `Venta.registrar` al registrar (la venta cambió, falta stock) aparece recién al hacer la operación: la vista lo agrega al formulario, como en inventario. Si la venta ya no se puede armar, se vuelve a la carga con el error en lo cargado. |
| D-393 | **Nombres de los formularios en la plantilla** (respuesta del autor, 01/11/2026). La vista pasa los formularios a la plantilla como `form_agregar_producto`, `form_confirmar_venta` y `form_cobro`; `CargasForm` no se muestra. Los campos conservan los nombres que ya envía la ventana: `codigo`, `cantidad`, `cargas`, `metodo_de_pago`, `comentario`, `comprobante` y `cobro_efectuado`. |
| D-394 | **La cantidad acepta la coma y el punto decimal** (respuesta del autor, 01/11/2026; hueco de la mutación 16). Al agregar un producto, la cantidad se puede escribir con coma (2,5), que es la forma de escribirla en Argentina, o con punto (2.5), porque algunos teclados numéricos solo tienen el punto: las dos valen 2,5. |
| D-395 | **El comentario se guarda sin los espacios de los extremos** (respuesta del autor, 01/11/2026; hueco de la mutación 16). Al confirmar la venta se quitan los espacios del principio y del final del comentario; un comentario hecho solo de espacios queda vacío. |
| D-396 | **La anulación con un formulario y una dirección por paso** (pedido del autor, 04/11/2026; cambia D-389, como fraccionar un producto). Cuatro direcciones: `anular_venta` (`&lt;pk&gt;/anular/`, GET: la ventana), `confirmar_anulacion` (`&lt;pk&gt;/anular/confirmar/`, POST: &quot;Aceptar&quot;), `volver_anulacion` (`&lt;pk&gt;/anular/volver/`, POST: &quot;Volver&quot;) y `aplicar_anulacion` (`&lt;pk&gt;/anular/aplicar/`, POST: &quot;Sí, anular&quot;). Las cuatro controlan primero, en la vista, el permiso, que la venta exista, que no esté anulada y que su plazo siga vigente (`Venta.plazo_anulacion_vigente`, D-398); si algo falla, la ventana de aviso con los mensajes de D-385. La razón y las notas se controlan en el formulario `AnularVentaForm` de `apps/ventas/forms.py` (la razón, obligatoria, una de las tres; las notas, opcionales, de hasta 200 caracteres), con los mensajes de D-387; la vista usa solo los datos validados del formulario, nunca los enviados. &quot;Aceptar&quot; valida: con un error vuelve la ventana con el error debajo del dato; si no, abre la confirmación, una ventana propia de ventas (`_modal_confirmar_anulacion.html`) con el ícono de advertencia, ¿Está seguro de que quiere anular la venta VTA-…? Esta acción no se puede deshacer. y los botones &quot;Sí, anular&quot; y &quot;Volver&quot;, con la razón y las notas validadas como campos ocultos. &quot;Volver&quot; también valida con el formulario: vuelve a la ventana con la razón y las notas validadas, sin errores; si llegan alteradas, la ventana muestra el error en el dato. &quot;Sí, anular&quot; valida de nuevo (con un error, vuelve la ventana con el error) y anula con `Venta.anular`, que vuelve a controlar todo dentro del bloqueo (D-347): si en el medio otro usuario la anuló o el plazo venció, la ventana de aviso. El éxito, el anuncio y la falla inesperada, como D-387. Ni la ventana, ni la confirmación, ni volver modifican o anuncian nada. |
| D-397 | **Las notas de la anulación sin los espacios de los extremos** (respuesta del autor, 04/11/2026; como el comentario de la venta, D-395). Al aceptar se quitan los espacios del principio y del final de las notas; unas notas de solo espacios quedan vacías y se guardan nulas (D-346). El máximo de 200 caracteres se cuenta sin esos espacios. |
| D-400 | **La pestaña Reservas** (RF-15; acordado con el autor el 04/11/2026; respuestas del 06/11/2026, paso 9b; cambia D-352). La pestaña &quot;Reservas&quot; deja de mostrar el aviso y muestra su barra superior: el título &quot;Reservas&quot; con el contador (&quot;N reservas&quot;), sin botones (las reservas se crean desde el módulo de clientes); sus filtros (D-403) y la lista (D-401). No muestra las ventas, sus filtros ni sus botones. La pide el mismo permiso que las ventas (`ventas.ver_ventas`, D-351): sin él, se informa que no tiene acceso. Las consultas no modifican nada y no se anuncian. |
| D-401 | **Lista de reservas** (RF-15; CU-122 a CU-125, paso 5; respuestas del autor, 06/11/2026). Columnas, en orden: código, fecha y hora, cliente (nombre y apellido; también si está dado de baja), total (el precio total de la reserva; pedido del autor), estado (&quot;Pendiente&quot;, &quot;Confirmada&quot; o &quot;Anulada&quot;), &quot;Ver productos (N)&quot; (N: cantidad de items) y acciones (D-402). La fila queda fija: no se despliega. De la más reciente a la más antigua, 15 por página, con el total de resultados (&quot;1 reserva&quot;, &quot;N reservas&quot;); los enlaces de las páginas conservan los filtros. Sin resultados: No se encontraron reservas., con la sugerencia de ajustar o limpiar los filtros. |
| D-402 | **Acciones de la reserva** (CU-80, CU-81; acordado el 04/11/2026). Las reservas pendientes tienen los botones &quot;Confirmar&quot; y &quot;Cancelar reserva&quot;; las demás, &quot;—&quot;. En el paso 9b los botones se muestran pero no hacen nada (no piden nada al servidor) y los ve todo el que puede ver las ventas; en los pasos 10a (cancelar) y 10b (confirmar), cada uno pasa a pedir su propio permiso. |
| D-403 | **Filtros y búsqueda de las reservas, con un formulario** (CU-122, CU-123, CU-125; respuestas del autor, 06/11/2026). Los filtros se controlan con el formulario `FiltroReservasForm` de `apps/ventas/forms.py`, y la vista usa solo sus datos validados (a diferencia de las otras listas, que leen los filtros directamente y se corrigen antes de cerrar el módulo). Tres campos, con los nombres que envía la pantalla: `estado` (&quot;Todas&quot;, sin valor y elegida de entrada; &quot;Pendientes&quot;, &quot;Confirmadas&quot; y &quot;Anuladas&quot;), `cliente` (&quot;Todos&quot;, sin valor, y todos los clientes, también los dados de baja y los que no tienen reservas, como &quot;Apellido, Nombre&quot;, sin el DNI, ordenados por apellido y nombre) y `q` (el código contiene el texto, sin distinguir mayúsculas, sin los espacios de los extremos, mientras se escribe). Se combinan entre sí y conservan los demás; hay un botón para limpiarlos. Al cambiarlos, la pantalla pide solo la lista y el contador (HTMX), como en ventas (D-356). Un filtro vacío equivale a &quot;Todas&quot; o &quot;Todos&quot;. Si el formulario no es válido (un estado o un cliente que no existe, un texto de búsqueda más largo que un código), no se produce un error: no se muestran reservas (&quot;0 reservas&quot;). Los filtros elegidos quedan marcados en la pantalla. |
| D-404 | **Ver productos de una reserva** (CU-124; respuestas del autor, 06/11/2026). El botón &quot;Ver productos (N)&quot; abre una ventana, por la dirección `reservas/&lt;pk&gt;/productos/`, con la plantilla propia `_detalle_reserva.html`. Dos columnas, como la de ventas (D-355). &quot;Datos de la reserva&quot;: código, fecha y hora, estado y cliente (nombre y apellido, sin DNI, teléfono ni correo). &quot;Lista de productos&quot;: nombre, código, cantidad, precio unitario, descuento (el porcentaje, o una raya) y total de cada item, tal como se guardaron al reservar; abajo, el subtotal, los descuentos (solo si hay) y el precio total, guardados en la reserva (D-399). Si la reserva no existe: La reserva no existe. Pide la sesión y el permiso de ver las ventas; no modifica nada ni se anuncia. **Completado por D-1055 (21/11/2026).** |
| D-406 | **Permiso para cancelar reservas** (CU-81 precondición; CO-93 y CO-94 precondiciones; respuestas del autor, 06/11/2026, paso 10a). `ventas.cancelar_reserva` (respuesta provisoria: gerente y empleado, los actores de CU-81, como D-383). Cualquier usuario con el permiso cancela cualquier reserva pendiente: lo registra la auditoría (D-348). Sin el permiso no aparece el botón &quot;Cancelar reserva&quot; (&quot;Confirmar&quot; sigue como dice D-402 hasta el paso 10b) y, si se pide la ventana o la cancelación igual, se informa No tiene acceso para cancelar reservas. **Cambiado por D-509 (paso 10c):** el permiso es `ventas.gestionar_reservas`, para confirmar y cancelar, y el aviso, &quot;No tiene acceso para gestionar reservas.&quot; |
| D-407 | **Pedir la cancelación** (CU-81 pasos 1 y 2; CO-93; DSD de CO-93; cambia D-402 para &quot;Cancelar reserva&quot;). En las reservas pendientes, &quot;Cancelar reserva&quot; pide la ventana de la cancelación por la dirección `reservas/&lt;pk&gt;/cancelar/` (GET). Antes de mostrarla, la vista controla el permiso, que la reserva exista (si no, La reserva no existe.) y que siga pendiente (si no, La reserva ya está anulada. o La reserva ya fue confirmada.); si algo falla, la ventana de aviso común. El botón solo aparece en las pendientes; el control es para cuando el pedido llega igual (dos usuarios con la pantalla abierta o un pedido armado a mano). Abrir la ventana no modifica nada ni se anuncia. |
| D-408 | **La ventana de la cancelación** (CU-81 pasos 2 y 3, secuencia alternativa 3; respuestas del autor, 06/11/2026). Muestra las dos columnas de la ventana &quot;Ver productos&quot; de la reserva (D-404) y, abajo, ¿Está seguro de que quiere cancelar la reserva RVA-…? La reserva quedará anulada y no se puede deshacer., con los botones &quot;Sí, cancelar&quot; y &quot;Volver&quot;. &quot;Volver&quot; y la cruz cierran la ventana sin pedir nada al servidor: la reserva sigue pendiente (secuencia alternativa 3). Las dos columnas quedan solas en `_detalle_reserva.html`, sin el marco de la ventana, y las comparten la ventana &quot;Ver productos&quot; (`_modal_productos_reserva.html`, nueva) y la de la cancelación (`_modal_cancelar_reserva.html`, nueva), como en ventas (D-386). &quot;Ver productos&quot; se sigue viendo igual. |
| D-409 | **Confirmar la cancelación** (CU-81 pasos 3, 4 y 6; CO-94; DSD de CO-94). &quot;Sí, cancelar&quot; envía el pedido a `reservas/&lt;pk&gt;/cancelar/aplicar/`, que solo acepta POST, con la protección CSRF; la ventana solo acepta GET; otro método se rechaza (405). El pedido no lleva datos (la reserva es la de la dirección), así que no tiene formulario. La vista repite los controles de D-407 y cancela con `reserva.cancelar()` (D-405), que los vuelve a controlar dentro del bloqueo: si en el medio otro usuario la canceló o la confirmó, la ventana de aviso con su mensaje, sin recargar. Si se cancela, la pantalla se recarga con la pestaña y los filtros que tenía y muestra Reserva RVA-… cancelada con éxito.; se anuncia &quot;Cancelación de reserva&quot; con el código de la reserva como detalle. Si la cancelación falla de forma inesperada, la pantalla se recarga con No se pudo cancelar la reserva. Intente nuevamente., la reserva no cambia y se anuncia como no realizada. Los rechazos no se anuncian. No cambian los items, los importes, el stock ni los lotes (D-405). |
| D-482 | **Corrección de las pautas en ventas** (pautas del autor; relevamiento del 04/11/2026; decisión del autor del 07/11/2026: después del módulo de clientes). Lo que llega del navegador a las pantallas de ventas se controla con formularios y se usa desde lo validado, como en descuentos (D-413) e inventario (D-418). Lo que ve el usuario no cambia. Quedan como están, por decisión del autor: el número de página y el encabezado que indica un pedido de HTMX. En el webhook se siguen leyendo el contenido y la firma del pedido, porque la firma se verifica sobre esos datos exactos (D-491). |
| D-483 | **Los filtros de la lista de ventas** (respuesta del autor, 08/11/2026; como inventario, D-419). `FiltroVentasForm` controla la pestaña, el estado, el cajero, la fecha, el método de pago y la búsqueda. Una pestaña desconocida muestra la de ventas. Un estado, cajero, fecha o método de pago que no corresponde a ninguno no muestra ninguna venta, como ahora (CP-672). Un valor que no se puede validar (por ejemplo, con un carácter nulo) toma su valor por defecto, sin error. La búsqueda se toma sin los espacios de los extremos. |
| D-484 | **Los enlaces de las páginas** (respuesta del autor; como descuentos, D-414). En la lista de ventas y en la de reservas, los enlaces de las páginas llevan solo los filtros validados, no lo que se recibió. |
| D-485 | **Quitar un producto** (respuesta del autor). `QuitarProductoForm` controla lo cargado y el código del producto a quitar. Un código que no está en lo cargado, o que no se puede validar, no quita nada, sin error. |
| D-486 | **El método de pago y el comentario al volver a mostrar la carga** (respuesta del autor). Los formularios de agregar, quitar, volver y cancelar también reciben el método de pago y el comentario que la ventana reenvía, y los controlan sin dar error: un método desconocido, o que no se puede validar, vuelve a &quot;Efectivo&quot;; el comentario se toma sin los espacios de los extremos, y si no se puede validar, vacío. |
| D-487 | **Lo cargado cuando "Confirmar venta" tiene un error** (opción a, elegida por el autor). Un error en lo cargado lo saca de lo validado; el formulario guarda aparte lo cargado ya leído y controlado, para volver a mostrarlo con el error, en lugar de leerlo otra vez del pedido. |
| D-488 | **El comprobante vencido** (respuesta del autor). Si el comprobante del cobro venció, el formulario del cobro guarda aparte su contenido (la firma ya está controlada), para volver a la carga con lo que tenía, en lugar de leerlo otra vez del pedido: lo cargado y el comentario, que antes se perdía (respuesta del autor, 08/11/2026). El método no se toma del comprobante: el comprobante solo existe en el cobro en efectivo. |
| D-489 | **La orden del cajero** (respuesta del autor). `OrdenCajeroForm` controla la clave de la orden y busca la orden de ese cajero, en la consulta del estado, en cancelar el cobro y en la simulación. Si la clave no es válida o la orden no es del cajero, se vuelve a la carga con &quot;No se pudo leer la venta en curso. Cárguela de nuevo.&quot;, como ahora (D-380). Desde el paso 10d (aprobado por el autor, 08/11/2026), `OrdenCajeroForm` recibe además la reserva: sin ella, solo acepta las órdenes de las ventas comunes; con ella, solo la orden de esa reserva (D-524). |
| D-490 | **El resultado de la simulación** (respuesta del autor). Un campo con dos opciones, &quot;aprobado&quot; y &quot;rechazado&quot;: cualquier otro valor cuenta como rechazado, como ahora. |
| D-491 | **El aviso de la pasarela** (respuesta del autor). El contenido del pedido y la firma del encabezado se siguen leyendo en la vista, porque la firma se verifica sobre esos datos exactos. Con la firma válida, los datos del aviso (la orden y el estado) se controlan con `AvisoPasarelaForm`: si no se pueden validar, la respuesta es 400, como un aviso mal formado. Los datos de más se ignoran. Las demás respuestas no cambian (403 sin firma válida, 404 si la orden no existe). |
| D-492 | **La consulta del cobro sin la pantalla de carga** (pedido del autor, 08/11/2026). La consulta del estado del cobro, que se repite cada 3 segundos mientras se espera el pago, no muestra la pantalla de carga: aparecía por un instante en cada consulta. El elemento que la hace lleva la marca `data-sin-carga`, como los botones de esa ventana. |
| D-493 | **Cómo se prueba.** Como en descuentos e inventario: se envían pedidos armados a mano (valores desconocidos, un carácter nulo, códigos y claves ajenos, avisos alterados) y se verifica que no haya errores del servidor y que todo siga funcionando igual. Los enlaces de las páginas se verifican con lo que la pantalla le entrega a la plantilla. La pantalla de carga se resuelve en el navegador: la prueba verifica que la marca esté en la respuesta. |
| D-509 | **Un solo permiso para gestionar las reservas** (respuesta del autor del 07/11/2026; cambia D-406). `ventas.gestionar_reservas` (respuesta provisoria: gerente y empleado, los actores de CU-80 y CU-81) habilita confirmar y cancelar las reservas, y reemplaza a `ventas.cancelar_reserva`. Sin él no aparecen los botones Confirmar ni Cancelar reserva, y un pedido sin el permiso informa &quot;No tiene acceso para gestionar reservas.&quot; |
| D-510 | **La ventana de la confirmación** (CU-80 pasos 1 a 6; DSS de CU-80; respuestas del autor; opción b del método de pago, elegida por el autor). Una dirección por paso, con el id de la reserva: `reservas/&lt;pk&gt;/confirmar/` (GET, la ventana &quot;Confirmar reserva&quot;: el detalle de la reserva como su ventana de productos, D-404, el selector &quot;Método de pago&quot; con &quot;Efectivo&quot; elegido y &quot;Mercado Pago&quot; deshabilitado hasta el paso 10d (desde el paso 10d se puede elegir, D-522), y los botones Aceptar y Cancelar, que cierra la ventana), `…/confirmar/cobro/` (POST, Aceptar: la confirmación del cobro, como en la venta, con la casilla &quot;El cobro fue efectuado&quot; y los botones &quot;Confirmar cobro&quot;, deshabilitado hasta marcarla, y Volver), `…/confirmar/volver/` (POST, Volver: la ventana con el método elegido) y `…/confirmar/aplicar/` (POST, Confirmar cobro: registra); sus nombres: `ventas:confirmar_reserva`, `ventas:cobro_confirmacion_reserva`, `ventas:volver_confirmacion_reserva` y `ventas:aplicar_confirmacion_reserva`, como los de la cancelación (D-407). El método y la casilla se controlan con un formulario (`ConfirmarReservaForm`): en este paso el único método válido es el efectivo (&quot;Seleccione un método de pago.&quot;), y sin la casilla, &quot;Confirme que el cobro fue efectuado.&quot; Los datos de la reserva se leen siempre de la base: lo demás que llegue se ignora. Lo que impide confirmar (la reserva no existe, ya no está pendiente, no hay stock o quedó obsoleta) se controla al abrir la ventana, al aceptar y al registrar, y se informa en la ventana de aviso. |
| D-511 | **Mensajes y anuncio** (respuestas del autor). Al registrar, la pantalla se recarga con &quot;Reserva RVA-00000001 confirmada: venta VTA-00000001 registrada con éxito.&quot; y se anuncia &quot;Confirmación de reserva&quot;, por el usuario, con el detalle &quot;RVA-00000001 (venta VTA-00000001)&quot;. Una falla inesperada no registra nada: la pantalla se recarga con &quot;No se pudo confirmar la reserva. Intente nuevamente.&quot; y se anuncia como falla, con el detalle &quot;RVA-00000001&quot;; la falla queda además en el registro del sistema (ajuste aprobado por el autor, 08/11/2026). |
| D-522 | **La ventana con Mercado Pago** (CU-80 pasos 3 y 4 y secuencia alternativa 6; respuestas del autor, 08/11/2026; cambia D-510). &quot;Mercado Pago&quot; se puede elegir. Aceptar con Mercado Pago crea la orden (D-516) y, en lugar de la confirmación del cobro, muestra la ventana del cobro: el detalle de la reserva, el método, el recuadro &quot;QR simulado&quot; con el total y Vence a las HH:MM, Esperando el pago… y los botones &quot;Simular pago aprobado&quot; y &quot;Simular pago rechazado&quot; (con la pasarela simulada, D-379) y &quot;Cancelar el cobro&quot;. La ventana consulta el estado de la orden cada 3 segundos, sin la pantalla de carga; mientras está pendiente, la consulta no cambia la ventana. La casilla del cobro y Confirmar cobro siguen siendo solo para el efectivo. |
| D-523 | **Volver a la ventana del cobro** (respuesta del autor). Si la reserva tiene una orden pendiente del mismo usuario, Confirmar abre la ventana del cobro de esa orden, sin crear otra. Si la orden es de otro usuario, Confirmar y Cancelar reserva informan en la ventana de aviso &quot;La reserva tiene un cobro con Mercado Pago en curso.&quot; (D-518). |
| D-524 | **El resultado en la ventana** (CU-80 excepción 6; respuestas del autor). Una dirección por paso, con el id de la reserva: `reservas/&lt;pk&gt;/confirmar/cobro/estado/` (la consulta), `…/confirmar/cobro/cancelar/` (Cancelar el cobro) y `…/confirmar/cobro/simular/` (la simulación); sus nombres: `ventas:estado_cobro_reserva`, `ventas:cancelar_cobro_reserva` y `ventas:simular_pago_reserva`. Piden la sesión y el permiso de gestionar las reservas (D-509) y solo actúan sobre una orden de esa reserva creada por el mismo usuario: si no, la ventana de aviso informa &quot;No se pudo leer el cobro de la reserva.&quot;, sin cambiar nada. Si la orden se aprobó, la página se recarga con &quot;Reserva RVA-00000001 confirmada: venta VTA-00000001 registrada con éxito.&quot;. Si se rechazó, vuelve a la ventana de la confirmación (el método de pago) con el aviso &quot;El pago fue rechazado. Reintente o elija otro método de pago.&quot;; si venció (la consulta también la vence si pasó su plazo), con &quot;El pago no se confirmó dentro del plazo. Reintente o elija otro método de pago.&quot;. Cancelar el cobro la cancela y vuelve a esa ventana sin aviso; si la orden ya no estaba pendiente, responde según su estado. Al volver se controla la reserva como al abrir la ventana (D-510). |
| D-525 | **Anuncio y fallas** (respuestas del autor; como D-381, D-382 y D-511). La aprobación (por el webhook o la simulación) se anuncia como &quot;Confirmación de reserva&quot;, a nombre de quien creó la orden, con el detalle &quot;RVA-00000001 (venta VTA-00000001)&quot;. Crear la orden, rechazar, vencer y cancelar no se anuncian. Una falla inesperada al crear la orden o al aprobar con la simulación recarga la pantalla con &quot;No se pudo confirmar la reserva. Intente nuevamente.&quot; y se anuncia como falla; si fue al aprobar, la orden sigue pendiente. Con el webhook, responde 500 para que la pasarela reintente. |
| D-703 | **Los números fuera de rango al cargar una venta** (aprobado por el autor, 12/11/2026, al encontrar que un precio de 31 cifras rompía la pantalla; modelo relacional: `ItemVenta.cantidad` number(8,2) y los importes number(10,2)). La cantidad que se agrega no puede superar 999.999,99: &quot;La cantidad no puede superar 999.999,99.&quot;, también un número gigante, sin romperse. Si lo cargado hace que el importe más alto de la venta (el subtotal, antes de los descuentos, porque todos los importes se guardan con ese mismo tope) pase 99.999.999,99, se rechaza al agregar (no recién al cobrar), como los demás errores de Agregar: &quot;El total de la venta supera el máximo permitido.&quot; Lo cargado que reenvía la ventana con una cantidad fuera de ese tope se trata como alterado: la ventana vuelve vacía con &quot;No se pudo leer la venta en curso. Cárguela de nuevo.&quot; |
| D-906 | **El recorrido completo de una reserva** (pedido del autor, 16/11/2026: cada función con un caso de su flujo completo, como si se hubiera escrito en la fase roja del módulo; respuestas 198 a 200 y 202). Un caso recorre, por las pantallas reales y en orden: el gerente da de alta al cliente (CU-109); el gerente da de alta un descuento por plazo vigente ese día, buscando y eligiendo el producto (CU-87); al cliente le llega el aviso de la promoción con su enlace (CU-112); el cliente abre el enlace, elige el producto y la cantidad, y confirma la reserva (CU-113, CU-79); el cajero la ve en la pestaña de reservas y la confirma en efectivo (CU-80): queda confirmada, con su venta con el descuento, y el stock se descuenta. Se preparan el gerente, el cajero y el producto; el envío de los correos en segundo plano corre en el momento (Celery, en modo inmediato en las pruebas); la fecha y la hora se fijan como en la sección 15. Solo se preparan de antemano los datos que no pertenecen al recorrido. Verifica solo el funcionamiento (lo que queda registrado, a quién sale cada correo y lo que se ve), no los textos, que ya prueban los casos de cada etapa (respuesta 198). La prueba va en `test_vistas_confirmar_reserva.py`, sección 18. |
| D-917 | **La limpieza de los casos** (respuestas 240 a 246 del autor, 17/11/2026; como D-909 y D-913). Se quitan, con su prueba: CP-741 (lo cubre CP-691), CP-999 (lo cubre CP-974), CP-973 (lo cubre CP-781), CP-673 (no es suficientemente significativo) y CP-947 (solo estético). Pasan a ser pasos del caso que queda: CP-797 a CP-781 (sin el permiso), CP-743 a CP-698, CP-710 y CP-1312 a CP-697, CP-944 y CP-1007 a CP-756, CP-958 a CP-800, CP-987 a CP-977, CP-1011 a CP-988, CP-943 a CP-707, CP-941 a CP-696, CP-945 a CP-748 y CP-946 a CP-755. Quedan separados los pares de dato inválido y valor límite, los de cada lista o dirección y los que llegan al mismo error por caminos distintos. |
| D-946 | **Las reservas vencidas en la pestaña** (reserva pasiva, pasos 4 y 5; respuestas 342 y 343 del autor; detalla D-400 y D-407). Al mostrar la pestaña de reservas, `mostrar_reservas` cancela antes las reservas vencidas (`cancelar_reservas_vencidas`, D-932 en el documento del modelo): aparecen Anuladas, con su anuncio y su correo. Si una reserva vence con la pestaña abierta, tocar Confirmar o Cancelar la cancela por vencida (D-945) y la ventana de aviso dice "La reserva RVA-… se canceló: pasaron 48 horas desde que se hizo.". |
| D-951 | **El recorrido completo de cada caso de uso** (pedido del autor, 17/11/2026; respuestas 359 a 367; como D-905 y D-906). Un caso por CU (CU-76 y CU-77) que recorre su secuencia típica entera por las pantallas reales, desde donde empieza hasta el final, y verifica lo que muestra cada paso, la postcondición en la base, el mensaje de éxito, el anuncio y los correos. No compara los textos palabra por palabra (respuesta 366): eso lo cubren los demás casos. Las excepciones y las secuencias alternativas quedan afuera. Verifican el funcionamiento actual: donde el TF todavía no tiene aplicadas las correcciones pendientes, siguen lo decidido al implementar cada CU (esas decisiones están en sus referencias). Las pruebas están en los archivos existentes del módulo (`test_vistas_registro.py` y `test_vistas_anular.py`, sección 20). |
| D-1055 | **La anulación y la finalización en pantalla** (paso 2a del plan de informes; respuestas del autor 724, 729 y 731, 20/11/2026; completa D-354, D-355 y D-404). Solo en una venta anulada, el detalle desplegable de la lista y la ventana &quot;Ver productos&quot; agregan &quot;Pérdida por anulación&quot; y &quot;Fecha de anulación&quot; (dd/mm/aaaa hh:mm), junto a la razón y las notas; &quot;Ganancia&quot; y &quot;Pérdida&quot; muestran las de la venta, que se conservan al anular (D-1053). Solo en una reserva confirmada o anulada, su ventana &quot;Ver productos&quot; agrega &quot;Fecha de finalización&quot; (dd/mm/aaaa hh:mm). La lista de reservas no cambia: &quot;Fecha y hora&quot; sigue siendo la de la reserva. |
| D-1311 | **Volver a la carga desde los items de la orden** (respuesta 1263, opción b; cambia D-377). Cuando el pago se rechaza, vence o se cancela, la ventana vuelve a la carga con lo cargado rearmado desde los items de la orden (`ItemOrdenPago`): un par (código, cantidad) por producto, sumando sus items, en el orden en que se cargaron (`OrdenPago.cargas_de_la_orden()`). Es lo mismo que se había cargado: la carga ya guarda una entrada por producto (D-361), y las filas por descuento las vuelve a armar la ventana. El resto de D-377 no cambia. |
| D-1312 | **El admin de las órdenes de pago** (cambia D-527). La orden de pago se muestra, de solo lectura, con sus items (`ItemOrdenPago`) dentro, cada uno con sus lotes, como la reserva con sus items; sin lo cargado, los items ni los lotes en JSON, que ya no existen. |
| D-1320 | **La ventana del cobro con Mercado Pago real** (respuestas 1274, 1278 y 1291; cambia D-376 y D-522). Con la orden creada en Mercado Pago, en lugar del recuadro "QR simulado" se ve el QR real, dibujado en el servidor con `segno` como imagen SVG a partir del texto que devolvió Mercado Pago, con el total y "Vence a las HH:MM". Sin token, sigue el recuadro de hoy. En los dos casos, los botones "Simular pago aprobado" y "Simular pago rechazado" aparecen mientras `PASARELA_SIMULADA` sea verdadero; "Esperando el pago…" y "Cancelar el cobro" no cambian. Vale para la venta común y para la reserva. |
| D-1322 | **El webhook con Mercado Pago real** (respuesta 1289; cambia D-378 y D-491). La misma dirección (`POST /ventas/pasarela/aviso/`, respuesta 1288) recibe dos formatos. Con el encabezado `X-Firma`, el aviso simulado, como hasta ahora (D-378, D-491). Sin él, es un aviso de Mercado Pago solo si trae `type=order` y el identificador de la orden (`data.id`, de la dirección o del cuerpo): del aviso solo se toma ese identificador y la orden se revisa con D-1321. Sin `X-Firma` ni esos datos, se rechaza con 403 como un aviso sin firma (D-378). Un aviso de Mercado Pago con el sistema sin token responde 200 y queda en el log, porque no hay cómo consultar la orden. La firma de Mercado Pago no se valida, porque Mercado Pago informa que los avisos de Código QR no se pueden validar con la clave secreta; por eso nada del aviso se cree. Responde 200, salvo una falla inesperada (500, para que Mercado Pago reintente); un identificador que no es de ninguna orden también responde 200 y queda en el log. |
| D-1323 | **Cancelar y simular con Mercado Pago real** (respuestas 1278, 1293 y 1299; cambia D-377 y D-524). "Cancelar el cobro" y los dos botones de la simulación, si la orden está en Mercado Pago, primero la cancelan allá. Si Mercado Pago la cancela, siguen como hasta ahora. Si responde que el cliente está pagando, no se cancela ni se simula nada y la ventana muestra "El cliente está pagando. Espere el resultado.". Si la orden ya estaba pagada, se aprueba (D-1321). Si Mercado Pago no responde, no se cancela ni se simula nada y la ventana muestra "No se pudo comunicar con Mercado Pago. Intente nuevamente.". Vale para la venta común y para la reserva. |

---

## 3. Casos de prueba

### 3.1 Casos de prueba (en orden numérico)

#### CP-657 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-657)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin una sesión iniciada, la pantalla de ventas lleve al inicio de sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-82 a CU-86 (precondición); RF-15</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de ventas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se redirige al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-658 — Sin el permiso de ver las ventas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-658)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de ver las ventas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un usuario sin el permiso vea que no tiene acceso, sin las ventas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-82 a CU-86 (precondición); RF-15; RF-20; RF-21; D-351</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario de un rol sin el permiso de ver las ventas (&quot;cajero&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Están las ventas de la precondición común.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de ventas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra que no tiene acceso; no aparece ninguna de las tres ventas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-659 — Botón del menú según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-659)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón del menú según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón &quot;Ventas&quot; del menú lateral aparezca solo para quien tiene el permiso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; RF-21; D-351</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una empleada (Ana López, con el permiso) y un usuario &quot;cajero&quot; (sin el permiso), cada uno con su sesión.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de ventas como Ana López.</td></tr><tr><td>2</td><td>Pedirla como el usuario cajero.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el menú tiene el botón &quot;Ventas&quot;, que lleva a la pantalla de ventas. Paso 2: no lo tiene.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-660 — La pestaña Ventas es la de inicio, con sus botones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-660)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pestaña Ventas es la de inicio, con sus botones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pantalla abra en la pestaña &quot;Ventas&quot;, con el contador y los botones &quot;Registrar venta&quot; (todavía sin acción) y &quot;Consultar historial de descuentos&quot;, en ese orden.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-15; D-352, D-353</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de ventas sin indicar la pestaña.</td></tr><tr><td>2</td><td>Pedirla con la pestaña &quot;ventas&quot; y con una pestaña desconocida (&quot;pagos&quot;).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los tres pedidos: se muestran las dos pestañas, &quot;Ventas&quot; y &quot;Reservas&quot;, con &quot;Ventas&quot; marcada; el contador dice &quot;3 ventas&quot;; están los botones &quot;Registrar venta&quot;, que pide la ventana del registro (hasta el paso 7 no pedía nada: D-353), y a su derecha &quot;Consultar historial de descuentos&quot;, que abre el historial; y la lista de ventas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-661 — La pestaña Reservas, con su barra y sin lo de ventas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-661)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pestaña Reservas, con su barra y sin lo de ventas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pestaña &quot;Reservas&quot; muestre su barra superior, sus filtros y la lista de reservas, sin la lista, los filtros ni los botones de la pestaña &quot;Ventas&quot;. (Hasta el paso 9b, verificaba el aviso La consulta de reservas todavía no está disponible.)</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-15; D-352, D-400</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con el permiso de ver las ventas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de ventas con la pestaña &quot;reservas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestran las dos pestañas, con &quot;Reservas&quot; marcada; el título &quot;Reservas&quot; con el contador &quot;4 reservas&quot;, sin botones; los filtros de estado y de cliente, la búsqueda por código y el botón para limpiarlos (el formulario de los filtros pide la lista de la pestaña de reservas); y la lista de reservas. No aparecen el aviso de que la consulta no está disponible, las ventas, sus filtros ni los botones &quot;Registrar venta&quot; y &quot;Consultar historial de descuentos&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-662 — Datos y orden de las ventas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-662)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos y orden de las ventas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada venta muestre su código, la fecha y hora, el cajero, el total cobrado, el estado y el botón de sus productos, de la más reciente a la más antigua.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-15; CU-78 paso 3; D-354</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de ventas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las ventas aparecen en el orden VTA-00000003, VTA-00000002, VTA-00000001. VTA-00000003: 28/10/2026 09:15, Ana López, $ 179,20, &quot;Anulada&quot;, &quot;Ver productos (1)&quot;. VTA-00000002: 27/10/2026 23:30, Bruno Díaz, $ 224,00, &quot;Exitosa&quot;, &quot;Ver productos (1)&quot;. VTA-00000001: 27/10/2026 10:30, Ana López, $ 358,40, &quot;Exitosa&quot;, &quot;Ver productos (1)&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-663 — La fila desplegada muestra el resto de la venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-663)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La fila desplegada muestra el resto de la venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la fila desplegada de cada venta muestre el método de pago, la ganancia, la pérdida y el comentario; el cliente si tiene; y la razón y las notas si está anulada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-15; CU-78 paso 3 y secuencia alternativa; D-354</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;). La venta VTA-00000002 tiene el cliente Juan Pérez (asignado directamente en la base).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de ventas y leer la fila desplegable de cada venta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">VTA-00000001: Efectivo, ganancia $ 158,40, pérdida $ 0,00, el comentario &quot;Paga con billete grande&quot;, sin cliente y sin datos de anulación. VTA-00000002: Mercado Pago, ganancia $ 124,00, pérdida $ 0,00, &quot;Sin comentario&quot; y el cliente Juan Pérez. VTA-00000003: Efectivo, ganancia $ 0,00, pérdida $ 0,00, la razón &quot;Devolución&quot; y las notas &quot;El cliente se arrepintió&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-664 — Paginación y total

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-664)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Paginación y total</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la lista muestre 15 ventas por página y el total de resultados, en plural o en singular.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-82 a CU-86 paso 5; D-354</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 28/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Hay 16 ventas registradas por Ana López, una por minuto desde las 08:00.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de ventas.</td></tr><tr><td>2</td><td>Pedir la página 2.</td></tr><tr><td>3</td><td>Buscar el código VTA-00000016, filtrando (pedido de HTMX) y pidiendo la pantalla completa.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el contador dice &quot;16 ventas&quot; y se muestran 15, de VTA-00000016 a VTA-00000002. Paso 2: se muestra VTA-00000001. Paso 3: en las dos respuestas, el contador dice &quot;1 venta&quot; (en singular).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-665 — Sin resultados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-665)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin resultados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si ninguna venta coincide, la lista lo informe y sugiera ajustar o limpiar los filtros.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-82 a CU-86 paso 5; D-354</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar el código VTA-99.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El contador dice &quot;0 ventas&quot; y la lista muestra No se encontraron ventas., con la sugerencia de ajustar o limpiar los filtros.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-666 — Filtrar por estado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-666)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por estado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el filtro por estado: todas, exitosas o anuladas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-82; RF-15; D-356</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por &quot;Exitosas&quot;.</td></tr><tr><td>2</td><td>Filtrar por &quot;Anuladas&quot;.</td></tr><tr><td>3</td><td>Filtrar por &quot;Todas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: VTA-00000002 y VTA-00000001. Paso 2: VTA-00000003. Paso 3: las tres.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-667 — Filtrar por cajero

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-667)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por cajero</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el filtro por cajero ofrezca solo a los usuarios que registraron alguna venta, por su nombre, y que filtre por el elegido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-83; RF-15; D-356</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer las opciones del filtro de cajero.</td></tr><tr><td>2</td><td>Filtrar por Ana López.</td></tr><tr><td>3</td><td>Filtrar por Bruno Díaz.</td></tr><tr><td>4</td><td>Filtrar por &quot;Todos&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Todos&quot;, Ana López y Bruno Díaz, en ese orden; Carla Ruiz no aparece. Paso 2: VTA-00000003 y VTA-00000001. Paso 3: VTA-00000002. Paso 4: las tres.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-668 — Filtrar por fecha

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-668)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por fecha</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el filtro por fecha muestre las ventas de la jornada indicada en hora local, sin considerar la hora.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias) y valores límite</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-84; RF-15; D-356</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por el 27/10/2026.</td></tr><tr><td>2</td><td>Filtrar por el 28/10/2026.</td></tr><tr><td>3</td><td>Filtrar por el 26/10/2026.</td></tr><tr><td>4</td><td>Quitar la fecha.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: VTA-00000002 (23:30 en hora local, que ya es 28/10 en hora universal) y VTA-00000001. Paso 2: VTA-00000003. Paso 3: ninguna. Paso 4: las tres.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-669 — Filtrar por método de pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-669)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por método de pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el filtro por método de pago: todos, efectivo o Mercado Pago.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-85; RF-15; D-356</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por &quot;Efectivo&quot;.</td></tr><tr><td>2</td><td>Filtrar por &quot;Mercado Pago&quot;.</td></tr><tr><td>3</td><td>Filtrar por &quot;Todos&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: VTA-00000003 y VTA-00000001. Paso 2: VTA-00000002. Paso 3: las tres.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-670 — Buscar por código

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-670)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar por código</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la búsqueda muestre las ventas cuyo código contiene el texto, sin distinguir mayúsculas y minúsculas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-86; RF-15; D-356</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;00002&quot;.</td></tr><tr><td>2</td><td>Buscar &quot;vta-0000000&quot;.</td></tr><tr><td>3</td><td>Buscar &quot;  3 &quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: VTA-00000002. Paso 2: las tres. Paso 3: VTA-00000003 (se ignoran los espacios de los extremos).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-671 — Los filtros se combinan y la lista se actualiza sin recargar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-671)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los filtros se combinan y la lista se actualiza sin recargar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los filtros y la búsqueda se combinen, y que al cambiarlos la pantalla reciba solo la lista y el contador.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-82 a CU-86 paso 4; CU-86 paso 2; D-356</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por Ana López, &quot;Efectivo&quot; y &quot;Exitosas&quot;.</td></tr><tr><td>2</td><td>Agregar la fecha 28/10/2026.</td></tr><tr><td>3</td><td>Repetir el paso 1 como lo pide la pantalla al cambiar un filtro (pedido de HTMX).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: VTA-00000001. Paso 2: ninguna. Paso 3: la respuesta trae la lista con VTA-00000001 y el contador &quot;1 venta&quot;, sin el resto de la pantalla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-672 — Valores inválidos: ninguna venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-672)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Valores inválidos: ninguna venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un valor inválido en un filtro muestre que no se encontraron ventas, sin error, y que un filtro vacío equivalga a &quot;Todos&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-15; D-356</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la lista, uno por vez, con el cajero &quot;999&quot; (no existe), el cajero &quot;abc&quot;, la fecha &quot;32/13/2026&quot;, la fecha &quot;ayer&quot;, el estado &quot;pendiente&quot; y el método de pago &quot;Tarjeta&quot;.</td></tr><tr><td>2</td><td>Pedir la lista con todos los filtros vacíos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: cada pedido responde sin error, con &quot;0 ventas&quot; y el mensaje de que no se encontraron ventas. Paso 2: las tres ventas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-674 — Ver productos: datos de la venta y su lista

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-674)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ver productos: datos de la venta y su lista</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana de los productos muestre los datos de la venta y la lista de productos con sus totales.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-78 pasos 2 a 5; RF-15; D-355</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir &quot;Ver productos&quot; de VTA-00000001.</td></tr><tr><td>2</td><td>Abrir &quot;Ver productos&quot; de VTA-00000002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: datos de la venta: VTA-00000001, 27/10/2026 10:30, Ana López, Efectivo, &quot;Exitosa&quot;, ganancia $ 158,40, pérdida $ 0,00 y el comentario. Lista: Tornillo 6 mm, TOR001, 2, $ 224,00, 20 %, $ 358,40. Subtotal $ 448,00, descuentos − $ 89,60 y precio total $ 358,40. Paso 2: la lista tiene Bolsa de cemento 25 kg - a granel, CEM001F, 2,5, $ 89,60, una raya en el descuento y $ 224,00; no aparece la línea de descuentos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-675 — Ver productos de una venta anulada o con cliente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-675)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ver productos de una venta anulada o con cliente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana muestre la razón y las notas de una venta anulada y el cliente de una venta que lo tiene.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-78 secuencia alternativa; RF-15; D-355</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;). La venta VTA-00000002 tiene el cliente Juan Pérez (asignado directamente en la base).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir &quot;Ver productos&quot; de VTA-00000003.</td></tr><tr><td>2</td><td>Abrir &quot;Ver productos&quot; de VTA-00000002.</td></tr><tr><td>3</td><td>Abrir &quot;Ver productos&quot; de VTA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Anulada&quot;, la razón &quot;Devolución&quot; y las notas &quot;El cliente se arrepintió&quot;. Paso 2: el cliente Juan Pérez, sin datos de anulación. Paso 3: sin cliente y sin datos de anulación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-676 — Ver productos muestra los datos del momento de la venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-676)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ver productos muestra los datos del momento de la venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana muestre los datos de los productos tal como estaban al vender, aunque después hayan cambiado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-78 paso 4; D-355</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar el nombre de TOR001 a &quot;Tornillo 6 mm zincado&quot; y su precio de compra a 200,00.</td></tr><tr><td>2</td><td>Abrir &quot;Ver productos&quot; de VTA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La lista sigue mostrando Tornillo 6 mm, $ 224,00 y $ 358,40.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-677 — Ver productos: acceso y venta inexistente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-677)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ver productos: acceso y venta inexistente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana pida sesión y el permiso de ver las ventas, y que avise si la venta no existe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-78 (precondición); D-351, D-355</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir &quot;Ver productos&quot; de VTA-00000001 sin sesión.</td></tr><tr><td>2</td><td>Abrirla con el usuario cajero (sin el permiso).</td></tr><tr><td>3</td><td>Abrir la de una venta que no existe, con Ana López.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se redirige al inicio de sesión. Paso 2: se muestra que no tiene acceso, sin los datos de la venta. Paso 3: el aviso La venta no existe.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-678 — El historial muestra todas las entradas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-678)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El historial muestra todas las entradas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el historial de descuentos muestre todas las entradas, de la más reciente a la más antigua, con sus datos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-100; D-298, D-357</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;). Las entradas del historial son las de VTA-00000001 (Primavera, 2 unidades) y VTA-00000003 (Primavera, 1 unidad; la venta está anulada).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir &quot;Consultar historial de descuentos&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestran dos entradas, en este orden: 28/10/2026 09:15, VTA-00000003, Primavera, Plazo, 20 %, TOR001, Tornillo 6 mm, 1; y 27/10/2026 10:30, VTA-00000001, Primavera, Plazo, 20 %, TOR001, Tornillo 6 mm, 2.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-679 — Paginación del historial

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-679)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Paginación del historial</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el historial muestre 10 entradas por página y que se pueda pasar de página sin cerrar la ventana.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-357</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 28/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Hay 11 ventas de 1 unidad de TOR001 con &quot;Primavera&quot;, una por minuto desde las 08:00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el historial.</td></tr><tr><td>2</td><td>Pasar a la página 2.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: 10 entradas, de VTA-00000011 a VTA-00000002, e indica &quot;Página 1 de 2&quot;. Paso 2: la entrada de VTA-00000001 e indica &quot;Página 2 de 2&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-680 — Historial sin entradas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-680)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Historial sin entradas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si todavía no se aplicó ningún descuento en una venta, el historial lo informe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-357</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Solo existe la venta VTA-00000002 (sin descuento).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el historial.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra Todavía no se aplicó ningún descuento en una venta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-681 — Historial: acceso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-681)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Historial: acceso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el historial pida sesión y el permiso de ver las ventas, y que no modifique nada ni se anuncie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-351, D-357</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el historial sin sesión.</td></tr><tr><td>2</td><td>Abrirlo con el usuario cajero (sin el permiso).</td></tr><tr><td>3</td><td>Abrirlo con Ana López.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se redirige al inicio de sesión. Paso 2: se muestra que no tiene acceso, sin las entradas. Paso 3: se muestra; las entradas no cambian y no se registra ningún anuncio.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-689 — Botón Registrar venta según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-689)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón Registrar venta según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón &quot;Registrar venta&quot; abra la ventana del registro solo para quien tiene el permiso de registrar ventas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 (precondición); D-353, D-360</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de ventas como Ana López.</td></tr><tr><td>2</td><td>Quitarle el permiso de registrar ventas (conserva el de verlas) y pedirla de nuevo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el botón &quot;Registrar venta&quot; pide la ventana del registro. Paso 2: el botón no aparece.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-690 — Sin el permiso de registrar ventas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-690)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de registrar ventas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso, la ventana y cada operación del registro informen que no tiene acceso y no registren nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 (precondición); D-360</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas. Ana López no tiene el permiso de registrar ventas (conserva el de verlas).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana del registro, agregar, quitar, confirmar la venta, volver, cancelar y confirmar el cobro, uno por vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada pedido responde No tiene acceso para registrar ventas. No se registra ninguna venta, el stock no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-691 — La ventana del registro empieza vacía

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-691)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana del registro empieza vacía</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana al abrirla: la carga con la cantidad en 1, el método de pago, el comentario y el comprobante vacío, con sus dos formularios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 pasos 1, 2 y 6; D-361, D-376, D-390, D-393</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana del registro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestran la cantidad (1), el código, el botón &quot;Agregar&quot;, el método de pago con &quot;Efectivo&quot; y &quot;Mercado Pago&quot; (los dos habilitados desde el paso 8, D-376), el comentario, el comprobante sin renglones con subtotal, descuentos y total en $ 0,00, y los botones &quot;Confirmar venta&quot; y &quot;Cancelar&quot;. Lo cargado está vacío. La ventana tiene el formulario de agregar (`form_agregar_producto`, con la cantidad, el código y lo cargado) y el de confirmar la venta (`form_confirmar_venta`, con el método de pago, el comentario y lo cargado).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-692 — Agregar un producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-692)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Agregar un producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que agregar un producto lo sume al comprobante con sus importes, que lo cargado lo conserve y que la cantidad vuelva a 1.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 pasos 3 a 5; D-331, D-361, D-362</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Agregar 2 unidades de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El comprobante tiene el renglón Tornillo 6 mm, TOR001, 2, $ 224,00, 20 %, $ 358,40; subtotal $ 448,00, descuentos $ 89,60 y total $ 358,40. Lo cargado tiene TOR001 con 2 y la cantidad vuelve a 1. No se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-693 — Escanear un producto varias veces suma en el mismo renglón

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-693)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Escanear un producto varias veces suma en el mismo renglón</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cargar el mismo código varias veces sume la cantidad en el renglón existente, también en un fraccionado, con la cantidad del campo, escrita con coma o con punto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 5; RF-14; D-361, D-362, D-394</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Agregar TOR001 tres veces con la cantidad 1 (como al escanearlo).</td></tr><tr><td>2</td><td>Agregar CEM001F con la cantidad 1 y después con la cantidad 2,5 (con coma).</td></tr><tr><td>3</td><td>En una venta nueva, agregar CEM001F con la cantidad 1 y después con la cantidad 2.5 (con punto).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: un solo renglón de TOR001 con 3 unidades ($ 537,60). Pasos 2 y 3: un solo renglón de CEM001F con 3,5 kg ($ 313,60); el sistema no pide la cantidad aparte.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-694 — Un producto con dos descuentos se muestra en dos renglones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-694)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto con dos descuentos se muestra en dos renglones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un producto cuyas unidades reciben descuentos distintos aparezca en dos renglones.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 4; RNF-05; D-303, D-362</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Agregar 10 unidades de LAT001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Dos renglones de LAT001: 6 con 30 % ($ 940,80) y 4 sin descuento ($ 896,00). Total $ 1.836,80.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-695 — Un producto que no se puede agregar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-695)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto que no se puede agregar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el producto no se puede agregar, se informe el error y lo cargado antes quede igual.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias) y valores límite</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepciones 4, 8a y 8c; D-331, D-362, D-392</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Agregar, uno por vez: el código XYZ999; TOR001 con cantidad 0; TOR001 con 1,5; CEM001F con 2,555; TOR001 con 39 (2 + 39 supera el stock de 40).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada intento informa su error en el código (el producto no fue encontrado; la cantidad debe ser mayor a 0; debe ser entera; admite hasta dos decimales; no hay stock suficiente: hay 40) y el comprobante sigue con el renglón de 2 unidades de TOR001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-696 — Quitar un producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-696)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Quitar un producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que quitar un renglón quite el producto completo, aunque esté en dos renglones, y deje el resto, y que un código que no está cargado o que no se puede validar no quite nada, sin error.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 5; D-362, D-485</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 y 10 de LAT001.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Quitar un renglón de LAT001.</td></tr><tr><td>2</td><td>Quitar el renglón de TOR001.</td></tr><tr><td>3</td><td>En otra situación inicial, con 2 unidades de TOR001 cargadas, quitar TOR009 (no está cargado).</td></tr><tr><td>4</td><td>Quitar un código con un carácter nulo.</td></tr><tr><td>5</td><td>Quitar TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: quedan solo el renglón de TOR001 y lo cargado tiene solo TOR001. Paso 2: el comprobante queda vacío, con total $ 0,00. Pasos 3 y 4: el comprobante sigue con el renglón de TOR001, sin errores. Paso 5: el comprobante queda vacío.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-697 — Lo cargado llega roto o alterado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-697)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo cargado llega roto o alterado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si lo cargado no se puede leer (en cualquier operación, también con una cantidad que no es finita o que supera el tope), la ventana vuelva sin productos con el aviso y conserve el método de pago y el comentario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-361, D-362, D-391, D-703</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas. En el paso 4, la sesión es la de un cajero (tiene el permiso de registrar ventas).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Para el paso 4, otros datos: existe el producto TOR001 con precio de venta 2240,00, stock 50.000.000 y el descuento &quot;Primavera&quot; (20 %) vigente.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Agregar 1 unidad de TOR001 enviando, uno por vez, lo cargado como: un texto que no es una lista; una lista con una cantidad que no es un número; una lista con un renglón incompleto. En los tres, con el comentario &quot;Cliente frecuente&quot;.</td></tr><tr><td>2</td><td>Quitar, confirmar la venta, volver y pedir cancelar enviando lo cargado como un texto que no es una lista, uno por vez.</td></tr><tr><td>3</td><td>Agregar 1 unidad de TOR001 enviando lo cargado como el número 5, como una lista con la cantidad Infinity y como una lista con la cantidad NaN, uno por vez.</td></tr><tr><td>4</td><td>Agregar TOR001 (cantidad 2) enviando como lo cargado [[&quot;TOR001&quot;, &quot;1000000&quot;]], y lo mismo con la cantidad 9999999999999999999999999999999 (31 cifras).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Cada pedido responde sin error, con el comprobante vacío, el aviso No se pudo leer la venta en curso. Cárguela de nuevo. y el comentario &quot;Cliente frecuente&quot;. Pasos 2 y 3: cada pedido responde sin error, con el comprobante vacío y el mismo aviso; no se registra nada. Paso 4: en los dos, la ventana vuelve vacía con &quot;No se pudo leer la venta en curso. Cárguela de nuevo.&quot;, sin romperse.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-698 — Confirmar una venta que no está completa

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-698)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar una venta que no está completa</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los controles al confirmar la venta: al menos un producto, el método de pago, el comentario y el stock; si algo falla, se vuelve a la carga con el error y lo cargado, y con Mercado Pago no se crea la orden.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias) y valores límite</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 8 y excepciones 8a a 8c; D-363, D-376, D-392</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas. Para los pasos 6 a 8, la pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40).</td></tr>
<tr><th rowspan="9" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar sin productos.</td></tr><tr><td>2</td><td>Confirmar sin método de pago.</td></tr><tr><td>3</td><td>Confirmar con el método &quot;Debito&quot;, que no existe.</td></tr><tr><td>4</td><td>Confirmar con un comentario de 201 caracteres.</td></tr><tr><td>5</td><td>Registrar desde otra ventana una venta de 39 unidades de TOR001 y confirmar la venta.</td></tr><tr><td>6</td><td>En otra situación inicial, confirmar con Mercado Pago sin productos.</td></tr><tr><td>7</td><td>Confirmar con Mercado Pago y un comentario de 201 caracteres.</td></tr><tr><td>8</td><td>Registrar desde otra ventana una venta de 39 unidades de TOR001 y confirmar con Mercado Pago.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Cargue al menos un producto., en lo cargado. Paso 2: Seleccione un método de pago., en el método de pago. Paso 3: Seleccione un método de pago. (desde el paso 8, D-376), en el método de pago. Paso 4: El comentario admite hasta 200 caracteres., en el comentario. Paso 5: el error de TOR001, que informa 1 unidad existente, en lo cargado. En todos se vuelve a la carga con lo cargado y no se registra nada. Pasos 6 a 8: los mismos errores que en los pasos 1, 4 y 5, en el mismo dato; se vuelve a la carga y no se crea ninguna orden.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-699 — Confirmar la venta muestra el resumen y la casilla del cobro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-699)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar la venta muestra el resumen y la casilla del cobro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de confirmación: el resumen recalculado, el método, el comentario, la casilla del cobro sin marcar y el botón deshabilitado hasta marcarla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 pasos 7 y 9; D-363, D-390, D-393</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Elegir &quot;Efectivo&quot;, escribir el comentario &quot;Paga con billete grande&quot; y confirmar la venta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra el resumen (Tornillo 6 mm, 2, $ 224,00, 20 %, $ 358,40; subtotal $ 448,00, descuentos $ 89,60, total $ 358,40), &quot;Efectivo&quot;, el comentario, la casilla &quot;El cobro fue efectuado&quot; sin marcar, el botón de confirmar el cobro deshabilitado y &quot;Volver&quot;. El comprobante viaja firmado, con su clave de cobro. La confirmación tiene el formulario del cobro (`form_cobro`, con el comprobante y la casilla). No se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-700 — Volver desde la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-700)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Volver desde la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Volver&quot; regrese a la carga con lo cargado, el método y el comentario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 9; D-363</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40). Se confirmó la venta, en efectivo, con el comentario &quot;Paga con billete grande&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Elegir &quot;Volver&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se vuelve a la carga con el renglón de TOR001, &quot;Efectivo&quot; y el comentario. No se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-701 — Sin marcar la casilla no se registra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-701)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin marcar la casilla no se registra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el servidor exija la casilla del cobro, aunque el pedido llegue sin ella.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 10; D-363, D-392</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40). Se confirmó la venta en efectivo.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar el cobro sin la casilla marcada (pedido enviado sin ella).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa Confirme que el cobro fue efectuado., en la casilla, y se sigue en la confirmación. No se registra ninguna venta y el stock no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-702 — Confirmar el cobro registra la venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-702)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar el cobro registra la venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que confirmar el cobro con la casilla registre la venta, la anuncie, cierre la ventana y muestre el éxito en la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 pasos 10 a 14 y postcondición; RF-12; D-332, D-359, D-364, D-395</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40). Se confirmó la venta en efectivo, con el comentario &quot;  Paga con billete grande  &quot; (con dos espacios al principio y al final).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Marcar la casilla y confirmar el cobro.</td></tr><tr><td>2</td><td>Pedir la pantalla de ventas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se registra VTA-00000001, &quot;Exitosa&quot;, de Ana López, en efectivo, con el comentario Paga con billete grande (sin los espacios de los extremos), total $ 358,40 y la clave de cobro del comprobante; TOR001 queda con 38. La respuesta le pide a la página que se recargue. Se anuncia &quot;Registro de venta&quot; de Ana López con el detalle Total $ 358,40 en efectivo. Paso 2: arriba de la lista, Venta VTA-00000001 registrada con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-703 — Si la venta cambió, se muestra de nuevo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-703)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si la venta cambió, se muestra de nuevo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la venta cambió entre la confirmación y el cobro, no se registre y se muestre la confirmación con el comprobante nuevo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 9; D-334, D-364</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40). Se confirmó la venta en efectivo.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar el porcentaje de &quot;Primavera&quot; a 25.</td></tr><tr><td>2</td><td>Marcar la casilla y confirmar el cobro.</td></tr><tr><td>3</td><td>Marcar la casilla y confirmar el cobro de la confirmación nueva.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: no se registra; se muestra la confirmación con el aviso La venta cambió desde que se mostró: revísela y confírmela de nuevo., el renglón con 25 % y el total $ 336,00, y la casilla sin marcar. Paso 3: se registra VTA-00000001 con total $ 336,00.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-704 — Sin stock al confirmar el cobro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-704)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin stock al confirmar el cobro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si falta stock al confirmar el cobro, no se registre y se vuelva a la carga con el error.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 8a; D-308, D-364, D-392</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40). Se confirmó la venta en efectivo.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar desde otra ventana una venta de 39 unidades de TOR001.</td></tr><tr><td>2</td><td>Marcar la casilla y confirmar el cobro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se registra la venta; se vuelve a la carga con lo cargado y el error de TOR001, que informa 1 unidad existente, en lo cargado. Hay una sola venta (la de 39).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-705 — Un comprobante alterado o vencido no se registra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-705)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un comprobante alterado o vencido no se registra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la confirmación del cobro rechace un comprobante cuya firma no coincide o que venció.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-363, D-364, D-391, D-488</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40). Se confirmó la venta en efectivo.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar el cobro con el comprobante firmado alterado (un carácter cambiado).</td></tr><tr><td>2</td><td>Confirmar el cobro 61 minutos después de mostrarse la confirmación.</td></tr><tr><td>3</td><td>Confirmar la venta con el comentario &quot;Paga con billete grande&quot; y confirmar el cobro 61 minutos después.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no se registra; la ventana vuelve sin productos con No se pudo leer la venta en curso. Cárguela de nuevo. Paso 2: no se registra; se vuelve a la carga con lo cargado y el aviso La confirmación venció. Confírmela de nuevo. Paso 3: se vuelve a la carga con lo cargado y con el comentario &quot;Paga con billete grande&quot; (D-488).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-706 — El mismo cobro enviado dos veces registra una sola venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-706)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El mismo cobro enviado dos veces registra una sola venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la confirmación del cobro llega dos veces (doble clic), se registre una sola venta y las dos respuestas muestren el mismo éxito.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-359, D-364</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40). Se confirmó la venta en efectivo.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Marcar la casilla y confirmar el cobro dos veces con el mismo comprobante.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Hay una sola venta, VTA-00000001, y TOR001 queda con 38. Las dos respuestas le piden a la página que se recargue con Venta VTA-00000001 registrada con éxito. Se anuncia un solo registro.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-707 — Cancelar el registro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-707)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar el registro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cancelar con productos pida confirmación (se pierden los productos) y permita volver, y que sin productos se cierre directamente, y que la ventana de cancelar reenvíe el método de pago y el comentario controlados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 secuencia alternativa 7; D-365, D-486</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la ventana vacía, leer el botón &quot;Cancelar&quot;.</td></tr><tr><td>2</td><td>Cargar 2 unidades de TOR001 y pedir cancelar.</td></tr><tr><td>3</td><td>Elegir &quot;Volver&quot;.</td></tr><tr><td>4</td><td>Con 2 unidades de TOR001 cargadas, pedir cancelar con el método &quot;Bitcoin&quot; y el comentario &quot; Paga con transferencia &quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Cancelar&quot; cierra la ventana sin pedir nada al servidor. Paso 2: se pregunta ¿Cancelar la venta? Se perderán los productos cargados., con &quot;Sí, cancelar&quot; (cierra la ventana) y &quot;Volver&quot;. Paso 3: se vuelve a la carga con el renglón de TOR001. No se registra nada. Paso 4: la ventana de cancelar reenvía, ocultos, el método &quot;Efectivo&quot; y el comentario &quot;Paga con transferencia&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-708 — Cargar y confirmar no modifican nada ni se anuncian

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-708)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cargar y confirmar no modifican nada ni se anuncian</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que agregar, quitar, confirmar la venta, volver y cancelar no registren ventas, no cambien el stock ni los lotes y no anuncien nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-361 a D-365; D-362, D-363</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Agregar 2 unidades de TOR001 y 10 de LAT001, quitar LAT001, confirmar la venta, volver y pedir cancelar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No hay ventas, el stock y los lotes no cambian y no se anuncia ninguna operación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-709 — Agregar sin código o con una cantidad que no es un número

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-709)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Agregar sin código o con una cantidad que no es un número</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que agregar con el código vacío o con una cantidad que no es un número (tampoco &quot;NaN&quot; ni &quot;Infinity&quot;, que se leen como números especiales) informe el error y deje lo cargado igual.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 8c; D-362, D-392</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Agregar con el código vacío.</td></tr><tr><td>2</td><td>Agregar TOR001 con la cantidad &quot;abc&quot;.</td></tr><tr><td>3</td><td>Agregar TOR001 con la cantidad &quot;NaN&quot;.</td></tr><tr><td>4</td><td>Agregar TOR001 con la cantidad &quot;Infinity&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Ingrese el código del producto., en el código. Pasos 2 a 4: La cantidad debe ser un número., en la cantidad. En todos, el comprobante sigue con el renglón de 2 unidades de TOR001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-711 — Una falla inesperada al registrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-711)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una falla inesperada al registrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el registro falla por un motivo inesperado (por ejemplo, la base de datos no responde), se informe, se anuncie como no realizado y no quede ninguna venta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra; con un simulador de la falla</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 paso 14; D-364</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40). Se confirmó la venta en efectivo.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Simular que el registro de la venta falla.</td></tr><tr><td>2</td><td>Marcar la casilla y confirmar el cobro.</td></tr><tr><td>3</td><td>Pedir la pantalla de ventas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: la respuesta le pide a la página que se recargue. No hay ventas y TOR001 sigue con 40. Se anuncia &quot;Registro de venta&quot; de Ana López como no realizado. Paso 3: arriba de la lista, No se pudo registrar la venta. Intente nuevamente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-712 — La venta cambió y ya no se puede armar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-712)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La venta cambió y ya no se puede armar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la venta cambió al confirmar el cobro y al volver a armarla ya no se puede (por ejemplo, otro vendió el stock en ese instante), se vuelva a la carga con el error.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra; con un simulador del segundo armado</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-334, D-364, D-392</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40). Se confirmó la venta en efectivo.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar el porcentaje de &quot;Primavera&quot; a 25.</td></tr><tr><td>2</td><td>Simular que, después del registro rechazado, armar la venta informa No hay stock suficiente: hay 1. para TOR001.</td></tr><tr><td>3</td><td>Marcar la casilla y confirmar el cobro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se registra la venta; se vuelve a la carga con lo cargado y el error de TOR001 en lo cargado (una sola vez), sin un error del servidor.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-742 — Confirmar con Mercado Pago crea la orden y muestra el QR

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-742)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar con Mercado Pago crea la orden y muestra el QR</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que confirmar la venta con Mercado Pago cree la orden, deje sus unidades en cobro sin descontar el stock y muestre el resumen con el QR simulado en lugar de la casilla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 secuencia alternativa 6; DSS de CU-76; D-367, D-376, D-1303</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Elegir Mercado Pago, escribir el comentario &quot;Retira en mostrador&quot; y confirmar la venta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se crea la orden pendiente de Ana López, con vencimiento a las 10:35, y TOR001 sigue con 40 (2 en cobro). La ventana muestra el renglón de TOR001; el subtotal $ 448,00, los descuentos $ 89,60 y el total $ 358,40; Mercado Pago; el comentario; el recuadro &quot;QR simulado&quot; con $ 358,40 y Vence a las 10:35; Esperando el pago…, y los botones &quot;Simular pago aprobado&quot; (envía la clave de la orden y el resultado aprobado), &quot;Simular pago rechazado&quot; (la clave y el resultado rechazado) y &quot;Cancelar el cobro&quot; (la clave). La consulta del estado se hace cada 3 segundos y envía la clave de la orden. No hay casilla del cobro. No se registra ninguna venta y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-744 — Sin la pasarela simulada no se puede simular

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-744)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin la pasarela simulada no se puede simular</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con la pasarela no simulada, no aparezcan los botones de la simulación y que su dirección responda que no existe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-379</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela no es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Elegir Mercado Pago y confirmar la venta.</td></tr><tr><td>2</td><td>Pedir la simulación del pago aprobado de esa orden.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se muestra el QR simulado sin los botones &quot;Simular pago aprobado&quot; y &quot;Simular pago rechazado&quot;. Paso 2: responde que no existe (404); la orden sigue pendiente y no se registra ninguna venta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-745 — Consultar el estado mientras se espera el pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-745)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Consultar el estado mientras se espera el pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, mientras la orden está pendiente y en plazo, la consulta no cambie la ventana ni nada más.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-17; D-376</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot; y se confirmó la venta: la orden quedó pendiente, con vencimiento a las 10:35, y TOR001 siguió con 40 (2 en cobro).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:32, consultar el estado.</td></tr><tr><td>2</td><td>A las 10:34:59, consultar el estado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos la respuesta no tiene contenido (la ventana queda igual), la orden sigue pendiente y TOR001 con 40. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-746 — Simular el pago aprobado registra la venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-746)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Simular el pago aprobado registra la venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el pago aprobado registre la venta con los datos de la orden, la anuncie y muestre el éxito en la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 secuencia alternativa 6, pasos 11 a 14; RF-12; D-368, D-379, D-381, D-1307</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot; y se confirmó la venta: la orden quedó pendiente, con vencimiento a las 10:35, y TOR001 siguió con 40 (2 en cobro).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:32, simular el pago aprobado.</td></tr><tr><td>2</td><td>Pedir la pantalla de ventas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se registra VTA-00000001, &quot;Exitosa&quot;, de Ana López, en Mercado Pago, con el comentario, total $ 358,40, del 27/10/2026 10:32 y con la clave de cobro de la orden; TOR001 queda con 38 (se descuenta al aprobar). La orden queda &quot;Aprobada&quot;. La respuesta le pide a la página que se recargue. Se anuncia &quot;Registro de venta&quot; de Ana López con el detalle Total $ 358,40 con Mercado Pago. Paso 2: arriba de la lista, Venta VTA-00000001 registrada con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-747 — La consulta informa el pago aprobado por el webhook

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-747)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La consulta informa el pago aprobado por el webhook</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el aviso aprobado llega por el webhook, la consulta siguiente de la ventana muestre el éxito.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-17; D-377, D-378</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot; y se confirmó la venta: la orden quedó pendiente, con vencimiento a las 10:35, y TOR001 siguió con 40 (2 en cobro).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:32, llega el aviso firmado de pago aprobado de la orden.</td></tr><tr><td>2</td><td>Consultar el estado.</td></tr><tr><td>3</td><td>Pedir la pantalla de ventas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se registra VTA-00000001 y se anuncia una vez. Paso 2: la respuesta le pide a la página que se recargue. Paso 3: arriba de la lista, Venta VTA-00000001 registrada con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-748 — Pago rechazado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-748)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Pago rechazado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con el pago rechazado, no se registre la venta, el stock no cambie y la ventana vuelva a la carga con el aviso, y que un resultado de la simulación que no es &quot;aprobado&quot; cuente como rechazado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 10; RNF-17; D-370, D-377, D-382, D-490</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot; y se confirmó la venta: la orden quedó pendiente, con vencimiento a las 10:35, y TOR001 siguió con 40 (2 en cobro).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Simular el pago rechazado.</td></tr><tr><td>2</td><td>En otra ejecución: llega el aviso firmado de pago rechazado y se consulta el estado.</td></tr><tr><td>3</td><td>Simular el pago con el resultado &quot;quizás&quot;.</td></tr><tr><td>4</td><td>Repetir el cobro y simular con el resultado con un carácter nulo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los pasos 1 y 2 la orden queda &quot;Rechazada&quot;, TOR001 sigue con 40 y no se registra ninguna venta. La ventana vuelve a la carga con el renglón de TOR001, Mercado Pago, el comentario y el aviso El pago fue rechazado. Reintente o elija otro método de pago. No se anuncia nada. Pasos 3 y 4: la orden queda rechazada y la ventana vuelve a la carga con el aviso del rechazo; no se registra ninguna venta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-749 — El pago no se confirma dentro del plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-749)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pago no se confirma dentro del plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el plazo termina sin aviso, la consulta venza la orden aunque la tarea no haya corrido y vuelva a la carga con el aviso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 10; RNF-17; D-371, D-377</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot; y se confirmó la venta: la orden quedó pendiente, con vencimiento a las 10:35, y TOR001 siguió con 40 (2 en cobro).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:35:00, consultar el estado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La orden queda &quot;Vencida&quot;, TOR001 sigue con 40 y no se registra ninguna venta. La ventana vuelve a la carga con el renglón de TOR001, Mercado Pago, el comentario y el aviso El pago no se confirmó dentro del plazo. Reintente o elija otro método de pago. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-750 — Cancelar el cobro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-750)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar el cobro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cancelar el cobro cancele la orden y vuelva a la carga, y que una orden ya terminada responda según su estado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 10; D-370, D-377</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot; y se confirmó la venta: la orden quedó pendiente, con vencimiento a las 10:35, y TOR001 siguió con 40 (2 en cobro).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cancelar el cobro.</td></tr><tr><td>2</td><td>En otra ejecución: simular el pago aprobado y después cancelar el cobro.</td></tr><tr><td>3</td><td>En otra ejecución: llega el aviso firmado de pago rechazado y después se cancela el cobro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la orden queda &quot;Cancelada&quot;, TOR001 sigue con 40 y la ventana vuelve a la carga con el renglón de TOR001, Mercado Pago y el comentario, sin aviso. Paso 2: no se cancela; la orden sigue &quot;Aprobada&quot;, hay una sola venta y la respuesta le pide a la página que se recargue. Paso 3: la orden sigue &quot;Rechazada&quot; y la ventana vuelve a la carga con el aviso El pago fue rechazado. Reintente o elija otro método de pago. No se anuncia ninguna cancelación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-751 — Cerrar la ventana no detiene el cobro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-751)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cerrar la ventana no detiene el cobro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el cajero cierra la ventana mientras se espera el pago, la venta se registre igual cuando llega el aviso aprobado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-12; D-377, D-378</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas. El cajero cerró la ventana: no hay más consultas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot; y se confirmó la venta: la orden quedó pendiente, con vencimiento a las 10:35, y TOR001 siguió con 40 (2 en cobro).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:33, llega el aviso firmado de pago aprobado de la orden.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El webhook responde 200; se registra VTA-00000001 de Ana López con total $ 358,40 y se anuncia &quot;Registro de venta&quot; con el detalle Total $ 358,40 con Mercado Pago.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-752 — El webhook procesa los avisos firmados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-752)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El webhook procesa los avisos firmados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el webhook apruebe o rechace la orden, que un aviso repetido o de una orden que ya no está pendiente no cambie nada, y que un aprobado fuera de plazo no registre la venta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-17; R-02; D-368, D-370, D-378, D-381</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot; y se confirmó la venta: la orden quedó pendiente, con vencimiento a las 10:35, y TOR001 siguió con 40 (2 en cobro).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Llega el aviso firmado de pago aprobado.</td></tr><tr><td>2</td><td>Llega otra vez el mismo aviso.</td></tr><tr><td>3</td><td>En otra ejecución: llega el aviso firmado de pago rechazado, y después el de aprobado.</td></tr><tr><td>4</td><td>En otra ejecución: a las 10:35:00 llega el aviso firmado de pago aprobado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Todos responden 200. Paso 1: se registra VTA-00000001 y se anuncia una vez. Paso 2: no cambia nada ni se anuncia: hay una sola venta. Paso 3: la orden queda &quot;Rechazada&quot;, TOR001 sigue con 40 y el aviso aprobado no registra nada. Paso 4: la orden queda &quot;Vencida&quot;, TOR001 sigue con 40 y no se registra ninguna venta ni se anuncia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-753 — El webhook rechaza los avisos sin una firma válida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-753)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El webhook rechaza los avisos sin una firma válida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un aviso sin firma, con una firma que no coincide o con la clave secreta sin configurar no cambie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-17; R-02; D-378</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot; y se confirmó la venta: la orden quedó pendiente, con vencimiento a las 10:35, y TOR001 siguió con 40 (2 en cobro).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar el aviso de pago aprobado sin el encabezado de la firma.</td></tr><tr><td>2</td><td>Enviarlo con una firma que no es hexadecimal.</td></tr><tr><td>3</td><td>Enviarlo firmado con otra clave.</td></tr><tr><td>4</td><td>Firmarlo con la clave correcta y cambiar después &quot;aprobado&quot; en el cuerpo por &quot;aprobado &quot;.</td></tr><tr><td>5</td><td>Con la clave secreta vacía, enviarlo firmado con una clave vacía.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Todos responden 403 y quedan en el log como avisos rechazados. La orden sigue pendiente, TOR001 con 40, no se registra ninguna venta y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-754 — El webhook no pide sesión ni el token CSRF y solo acepta POST

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-754)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El webhook no pide sesión ni el token CSRF y solo acepta POST</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el webhook acepte el aviso de la pasarela, que no tiene sesión ni el token del formulario, y que rechace otros métodos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-17; D-378</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot; y se confirmó la venta: la orden quedó pendiente, con vencimiento a las 10:35, y TOR001 siguió con 40 (2 en cobro).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión y con el control de CSRF activo, enviar el aviso firmado de pago aprobado.</td></tr><tr><td>2</td><td>Pedir el webhook con GET.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: responde 200 y se registra VTA-00000001. Paso 2: responde 405 y no cambia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-755 — El webhook con datos inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-755)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El webhook con datos inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las respuestas del webhook a un aviso bien firmado con datos inválidos, y que el monto del aviso no se use, también con una orden o un estado que no se pueden validar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-17; R-02; D-378, D-379, D-491</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot; y se confirmó la venta: la orden quedó pendiente, con vencimiento a las 10:35, y TOR001 siguió con 40 (2 en cobro).</td></tr>
<tr><th rowspan="11" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar firmado un cuerpo que no es JSON.</td></tr><tr><td>2</td><td>Enviar firmado {&quot;estado&quot;: &quot;aprobado&quot;} (sin la orden).</td></tr><tr><td>3</td><td>Enviar firmado el aviso con el estado &quot;pendiente&quot;.</td></tr><tr><td>4</td><td>Enviar firmado el aviso con la orden &quot;abc&quot;.</td></tr><tr><td>5</td><td>Enviar firmado el aviso aprobado de una clave que no tiene orden.</td></tr><tr><td>6</td><td>Enviar firmado un cuerpo JSON que no es un objeto ([1, 2]).</td></tr><tr><td>7</td><td>Enviar firmado el aviso aprobado de la orden con &quot;total&quot;: &quot;1.00&quot;.</td></tr><tr><td>8</td><td>Enviar al webhook, firmado, un aviso con la orden con un carácter nulo.</td></tr><tr><td>9</td><td>Uno con la orden como número (123).</td></tr><tr><td>10</td><td>Uno con el estado con un carácter nulo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 4 y 6: responden 400. Paso 5: responde 404. En los pasos 1 a 6 no cambia nada. Paso 7: responde 200 y se registra VTA-00000001 con el total de la orden, $ 358,40. Pasos 8 a 10: responden 400 y la orden sigue pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-756 — Una orden de otro cajero o que no existe

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-756)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una orden de otro cajero o que no existe</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que consultar, cancelar o simular el cobro de una orden que no es del cajero, que no existe, cuya clave no se puede leer o que es de una reserva no la modifique.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-380, D-489, D-524</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas. Para el paso 4: Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot; y se confirmó la venta: la orden quedó pendiente, con vencimiento a las 10:35, y TOR001 siguió con 40 (2 en cobro). Existe además la orden pendiente de Bruno Díaz (empleado) de 1 unidad de TOR001: TOR001 tiene 40 (3 en cobro). Para el paso 4, otros datos: Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). A las 10:00 Ana López tocó Aceptar con Mercado Pago en RVA-00000001: la orden quedó pendiente, con vencimiento a las 10:05, y TOR001 con 30.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar, cancelar y simular el pago aprobado con la clave de la orden de Bruno Díaz.</td></tr><tr><td>2</td><td>Hacer lo mismo con una clave que no tiene orden y con el texto &quot;abc&quot;.</td></tr><tr><td>3</td><td>Consultar el estado con la clave &quot;no-es-una-clave&quot;, cancelar el cobro con una clave con un carácter nulo y simular el pago aprobado sin la clave.</td></tr><tr><td>4</td><td>Con los datos del paso 4, pedir la consulta del estado, Cancelar el cobro y Simular pago aprobado de la venta común con la clave de la orden de RVA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: En todos los casos la ventana vuelve sin productos con el aviso No se pudo leer la venta en curso. Cárguela de nuevo. Las dos órdenes siguen pendientes, TOR001 con 40 y no se registra ninguna venta. Paso 3: en los tres casos la ventana vuelve a la carga, vacía, con el mismo aviso, y la orden sigue pendiente. Paso 4: en los tres casos, la ventana de la venta vuelve sin productos con el mismo aviso; la orden sigue pendiente, TOR001 con 30, RVA-00000001 pendiente y no se registra ninguna venta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-757 — Acceso a las operaciones del cobro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-757)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Acceso a las operaciones del cobro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que consultar, cancelar y simular pidan la sesión y el permiso de registrar ventas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-360, D-380</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot; y se confirmó la venta: la orden quedó pendiente, con vencimiento a las 10:35, y TOR001 siguió con 40 (2 en cobro).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión, consultar, cancelar y simular el cobro.</td></tr><tr><td>2</td><td>Con un usuario sin el permiso ventas.registrar_venta, hacer lo mismo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide iniciar sesión. Paso 2: No tiene acceso para registrar ventas. En los dos casos la orden sigue pendiente y no se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-758 — Una falla inesperada al aprobar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-758)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una falla inesperada al aprobar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el registro de la venta falla de forma inesperada, la orden siga pendiente, se anuncie la falla y se informe según quién aprobó.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra; la falla se simula</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-382</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot; y se confirmó la venta: la orden quedó pendiente, con vencimiento a las 10:35, y TOR001 siguió con 40 (2 en cobro).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Simular el pago aprobado con el registro de la venta fallando.</td></tr><tr><td>2</td><td>En otra ejecución: llega el aviso firmado de pago aprobado con el registro de la venta fallando.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta le pide a la página que se recargue y la lista muestra No se pudo registrar la venta. Intente nuevamente. Paso 2: el webhook responde 500. En los dos, la orden sigue pendiente, no hay ventas y se anuncia &quot;Registro de venta&quot; como no realizado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-761 — El botón de anular en la lista

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-761)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón de anular en la lista</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la lista muestre la columna &quot;Acciones&quot; con el botón de anular en todas las ventas, y solo con el permiso, y que el detalle desplegado de cada venta ocupe todas las columnas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77 paso 1; D-383, D-384</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: miércoles 28/10/2026 10:00. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: subtotal 448,00, descuentos 89,60, total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;); VTA-00000004 (22/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo de anulación terminó el 27/10/2026); VTA-00000005 (23/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo termina hoy, 28/10/2026). TOR001 tiene 35 unidades en stock.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la pantalla de ventas.</td></tr><tr><td>2</td><td>Con el permiso ventas.anular_venta quitado al rol empleado, abrir la pantalla otra vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la tabla tiene la columna &quot;Acciones&quot; y, en la fila de cada una de las cinco ventas (también VTA-00000003, anulada, y VTA-00000004, con el plazo vencido), el botón rojo &quot;−&quot; con la etiqueta Anular la venta VTA-…, que pide la ventana de la anulación de esa venta; el detalle de cada venta, al desplegarla, ocupa las siete columnas de la fila. Paso 2: no aparecen la columna &quot;Acciones&quot; ni ningún botón de anular; la lista sigue igual, con el detalle de cada venta en sus seis columnas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-762 — La ventana de la anulación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-762)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana de la anulación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón abra la ventana con los datos de la venta, su lista de productos y la columna para anularla, sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77 pasos 1 a 3 y secuencia alternativa 4; CO-87; D-385, D-386, D-396</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: miércoles 28/10/2026 10:00. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: subtotal 448,00, descuentos 89,60, total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;); VTA-00000004 (22/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo de anulación terminó el 27/10/2026); VTA-00000005 (23/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo termina hoy, 28/10/2026). TOR001 tiene 35 unidades en stock.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar el botón de anular de VTA-00000001.</td></tr><tr><td>2</td><td>Tocar el botón de anular de VTA-00000005.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se abre la ventana con tres columnas. &quot;Datos de la venta&quot;: VTA-00000001, 27/10/2026 10:30, Ana López, Efectivo, &quot;Exitosa&quot;, ganancia $ 158,40, pérdida $ 0,00 y el comentario. &quot;Lista de productos&quot;: Tornillo 6 mm, TOR001, 2, $ 224,00, 20 %, $ 358,40; subtotal $ 448,00, descuentos − $ 89,60 y precio total $ 358,40. &quot;Anular venta&quot;: la razón con &quot;Seleccionar…&quot; elegido y las opciones Devolución, Mercadería defectuosa y Otro; &quot;Notas de la anulación&quot; vacío, con la indicación &quot;Texto&quot; y un máximo de 200 caracteres; &quot;Aceptar&quot;, que envía la razón y las notas a la confirmación de la anulación de VTA-00000001, y &quot;Cancelar&quot; y la cruz, que cierran la ventana sin pedir nada al servidor. Paso 2: se abre la ventana de VTA-00000005 (su plazo termina hoy). En los dos pasos las ventas siguen exitosas, sin cambios, y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-763 — Pedir la anulación de una venta que no se puede anular

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-763)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Pedir la anulación de una venta que no se puede anular</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al tocar el botón, una venta anulada, con el plazo vencido o inexistente se informe en la ventana de aviso, sin abrir la ventana de la anulación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77 paso 2, excepción 2; CO-87; DSD de CO-87; D-385, D-396</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: miércoles 28/10/2026 10:00. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: subtotal 448,00, descuentos 89,60, total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;); VTA-00000004 (22/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo de anulación terminó el 27/10/2026); VTA-00000005 (23/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo termina hoy, 28/10/2026). TOR001 tiene 35 unidades en stock.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar el botón de anular de VTA-00000003.</td></tr><tr><td>2</td><td>Tocar el botón de anular de VTA-00000004.</td></tr><tr><td>3</td><td>Pedir la ventana de la anulación de una venta que no existe.</td></tr><tr><td>4</td><td>Anular VTA-00000004 a mano en la base (por &quot;Otro&quot;) y tocar otra vez su botón.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana de aviso con La venta ya está anulada. Paso 2: El plazo de anulación se encuentra vencido. Paso 3: La venta no existe. Paso 4: La venta ya está anulada. En ningún paso aparece la ventana de la anulación, ninguna venta cambia (salvo la anulación a mano del paso 4) y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-764 — Anular por Devolución

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-764)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Anular por Devolución</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que aceptar con la razón &quot;Devolución&quot; y notas anule la venta, deje la ganancia y la pérdida en 0, informe el éxito y anuncie la operación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77 pasos 4 a 7; RF-13; CO-88; D-387, D-388, D-389, D-396</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: miércoles 28/10/2026 10:00. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: subtotal 448,00, descuentos 89,60, total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;); VTA-00000004 (22/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo de anulación terminó el 27/10/2026); VTA-00000005 (23/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo termina hoy, 28/10/2026). TOR001 tiene 35 unidades en stock.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la ventana de la anulación de VTA-00000001, elegir &quot;Devolución&quot;, escribir las notas &quot;El cliente devolvió los tornillos&quot;, aceptar y confirmar con &quot;Sí, anular&quot;.</td></tr><tr><td>2</td><td>Abrir la pantalla de ventas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: al confirmar, la respuesta le pide a la página que se recargue. VTA-00000001 queda &quot;Anulada&quot;, con la razón &quot;Devolución&quot;, las notas, la fecha de anulación del momento, pérdida por anulación 0,00, y la ganancia (158,40) y la pérdida (0,00) que tenía; sus items, el stock de TOR001 (35) y el historial de descuentos no cambian. Se anuncia &quot;Anulación de venta&quot; de Ana López con el detalle VTA-00000001, como realizada. Paso 2: arriba de la lista se lee Venta VTA-00000001 anulada con éxito.; la fila de VTA-00000001 muestra &quot;Anulada&quot; y, al desplegarla, la razón y las notas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-765 — Anular por Mercadería defectuosa u Otro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-765)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Anular por Mercadería defectuosa u Otro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que con otra razón la ganancia pase a 0 y el costo de la mercadería a pérdida, también en una venta de otro cajero cobrada con Mercado Pago, y que las notas sean opcionales.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77 pasos 4 a 7; RF-13; CO-88; D-383, D-387, D-388, D-389, D-396, D-397</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: miércoles 28/10/2026 10:00. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: subtotal 448,00, descuentos 89,60, total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;); VTA-00000004 (22/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo de anulación terminó el 27/10/2026); VTA-00000005 (23/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo termina hoy, 28/10/2026). TOR001 tiene 35 unidades en stock.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Anular VTA-00000002 (de Bruno Díaz, Mercado Pago) con &quot;Mercadería defectuosa&quot; y sin notas (aceptar y confirmar con &quot;Sí, anular&quot;).</td></tr><tr><td>2</td><td>Anular VTA-00000005 con &quot;Otro&quot; y unas notas de 200 caracteres (aceptar y confirmar con &quot;Sí, anular&quot;).</td></tr><tr><td>3</td><td>Anular VTA-00000001 con &quot;Otro&quot; y unas notas de solo espacios (aceptar y confirmar con &quot;Sí, anular&quot;).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: VTA-00000002 queda &quot;Anulada&quot;, con la razón, sin notas (nulas), con la ganancia (124,00) y la pérdida (0,00) que tenía y pérdida por anulación 100,00 (224,00 − 124,00); arriba de la lista, Venta VTA-00000002 anulada con éxito. Paso 2: VTA-00000005 queda &quot;Anulada&quot;, con las 200 caracteres de notas, con la ganancia (79,20) y la pérdida (0,00) que tenía y pérdida por anulación 100,00 (179,20 − 79,20). Paso 3: VTA-00000001 queda &quot;Anulada&quot;, sin notas (nulas), con la ganancia (158,40) y la pérdida (0,00) que tenía y pérdida por anulación 200,00 (358,40 − 158,40). Cada anulación se anuncia como &quot;Anulación de venta&quot; con su código. El stock de TOR001 (35) y de CEM001F (47,5) no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-766 — Anular con datos inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-766)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Anular con datos inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la razón falta o no es válida o las notas superan los 200 caracteres, vuelva la ventana con el error en el dato y la venta no cambie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias, valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77 excepción 4; CO-88 precondición; D-387, D-389, D-396</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: miércoles 28/10/2026 10:00. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: subtotal 448,00, descuentos 89,60, total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;); VTA-00000004 (22/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo de anulación terminó el 27/10/2026); VTA-00000005 (23/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo termina hoy, 28/10/2026). TOR001 tiene 35 unidades en stock.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar la anulación de VTA-00000001 sin elegir la razón, con las notas &quot;Sin razón&quot;.</td></tr><tr><td>2</td><td>Enviar la anulación de VTA-00000001 con la razón &quot;Robo&quot;.</td></tr><tr><td>3</td><td>Aceptar la anulación de VTA-00000001 con &quot;Otro&quot; y unas notas de 201 caracteres.</td></tr><tr><td>4</td><td>Confirmar directamente con &quot;Sí, anular&quot; la anulación de VTA-00000001 con la razón &quot;Robo&quot; (datos alterados en el navegador).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: vuelve la ventana de la anulación de VTA-00000001 con Seleccione la razón de la anulación. debajo de la razón y las notas &quot;Sin razón&quot; escritas. Paso 2: El valor &#x27;Robo&#x27; no es una opción válida. debajo de la razón. Paso 3: Asegúrese de que este valor tenga como máximo 200 caracteres (tiene 201). debajo de las notas, con &quot;Otro&quot; elegido y las notas escritas. Paso 4: vuelve la ventana de la anulación con El valor &#x27;Robo&#x27; no es una opción válida. debajo de la razón. En los pasos 1 a 3 no aparece la confirmación. En los cuatro pasos VTA-00000001 sigue exitosa, sin cambios, y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-767 — Confirmar la anulación de una venta que ya no se puede anular

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-767)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar la anulación de una venta que ya no se puede anular</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si al aceptar, al volver o al confirmar la venta ya está anulada, tiene el plazo vencido o no existe, se informe en la ventana de aviso sin cambiar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77 paso 2, excepción 2; CO-88; D-387, D-389, D-396</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: miércoles 28/10/2026 10:00. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: subtotal 448,00, descuentos 89,60, total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;); VTA-00000004 (22/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo de anulación terminó el 27/10/2026); VTA-00000005 (23/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo termina hoy, 28/10/2026). TOR001 tiene 35 unidades en stock.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la ventana de la anulación de VTA-00000001 abierta, otro usuario la anula por &quot;Devolución&quot;; aceptar con &quot;Otro&quot; y las notas &quot;Segunda&quot;.</td></tr><tr><td>2</td><td>Enviar la razón &quot;Otro&quot; de VTA-00000003 a cada una de las tres direcciones: aceptar, volver y confirmar con &quot;Sí, anular&quot;.</td></tr><tr><td>3</td><td>Lo mismo con VTA-00000004.</td></tr><tr><td>4</td><td>Lo mismo con una venta que no existe.</td></tr><tr><td>5</td><td>Aceptar la anulación de VTA-00000005 con &quot;Otro&quot;; mientras la confirmación está abierta, otro usuario la anula por &quot;Devolución&quot;; confirmar con &quot;Sí, anular&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana de aviso con La venta ya está anulada.; VTA-00000001 conserva la razón &quot;Devolución&quot; de la primera anulación, sin las notas &quot;Segunda&quot;. Paso 2: en las tres, La venta ya está anulada.; VTA-00000003 conserva su razón y sus notas. Paso 3: en las tres, El plazo de anulación se encuentra vencido.; VTA-00000004 sigue exitosa. Paso 4: en las tres, La venta no existe. Paso 5: La venta ya está anulada.; VTA-00000005 conserva la razón &quot;Devolución&quot;. En ningún paso aparecen la confirmación ni la ventana de la anulación, y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-768 — Acceso a la anulación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-768)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Acceso a la anulación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las cuatro direcciones de la anulación pidan la sesión y el permiso, que cada una acepte solo su método y que las tres que reciben datos pidan el token CSRF.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77 precondición; CO-87 y CO-88 precondiciones; D-383, D-388, D-396</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: miércoles 28/10/2026 10:00. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: subtotal 448,00, descuentos 89,60, total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;); VTA-00000004 (22/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo de anulación terminó el 27/10/2026); VTA-00000005 (23/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo termina hoy, 28/10/2026). TOR001 tiene 35 unidades en stock.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión, pedir la ventana de la anulación de VTA-00000001 y enviar la razón &quot;Otro&quot; a aceptar, volver y confirmar.</td></tr><tr><td>2</td><td>Con el permiso ventas.anular_venta quitado al rol empleado, hacer lo mismo.</td></tr><tr><td>3</td><td>Con permiso, pedir la ventana con POST y con PUT, y pedir aceptar, volver y confirmar con GET.</td></tr><tr><td>4</td><td>Con permiso, enviar la razón &quot;Otro&quot; a aceptar, volver y confirmar sin el token CSRF.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: en las cuatro, se pide iniciar sesión. Paso 2: en las cuatro, No tiene acceso para anular ventas. Paso 3: cada pedido se rechaza (405). Paso 4: cada pedido se rechaza (403). En todos los pasos VTA-00000001 sigue exitosa y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-769 — Una falla inesperada al anular

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-769)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una falla inesperada al anular</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la anulación falla de forma inesperada, la venta no cambie, se informe y se anuncie la falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra; la falla se simula</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-387, D-389, D-396</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: miércoles 28/10/2026 10:00. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: subtotal 448,00, descuentos 89,60, total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;); VTA-00000004 (22/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo de anulación terminó el 27/10/2026); VTA-00000005 (23/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo termina hoy, 28/10/2026). TOR001 tiene 35 unidades en stock.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar con &quot;Sí, anular&quot; la anulación de VTA-00000001 con &quot;Otro&quot;, con la anulación fallando de forma inesperada.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La respuesta le pide a la página que se recargue y la lista muestra No se pudo anular la venta. Intente nuevamente. VTA-00000001 sigue exitosa y se anuncia &quot;Anulación de venta&quot; con el detalle VTA-00000001 como no realizada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-770 — Aceptar pide la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-770)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar pide la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que aceptar con datos válidos no anule la venta y abra la ventana de confirmación, que reenvía la razón y las notas validadas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77 paso 4; D-387, D-389, D-396, D-397</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: miércoles 28/10/2026 10:00. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: subtotal 448,00, descuentos 89,60, total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;); VTA-00000004 (22/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo de anulación terminó el 27/10/2026); VTA-00000005 (23/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo termina hoy, 28/10/2026). TOR001 tiene 35 unidades en stock.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la ventana de la anulación de VTA-00000001, elegir &quot;Devolución&quot;, escribir las notas &quot;El cliente devolvió los tornillos&quot; y aceptar.</td></tr><tr><td>2</td><td>Aceptar la anulación de VTA-00000001 con &quot;Otro&quot; y sin notas.</td></tr><tr><td>3</td><td>Aceptar la anulación de VTA-00000001 con &quot;Otro&quot; y las notas &quot;  El cliente devolvió los tornillos  &quot; (con espacios al principio y al final).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se abre la ventana de confirmación con el ícono de advertencia, ¿Está seguro de que quiere anular la venta VTA-00000001? Esta acción no se puede deshacer., la razón &quot;Devolución&quot; y las notas como campos ocultos, y los botones &quot;Sí, anular&quot;, que los envía a confirmar la anulación de VTA-00000001, y &quot;Volver&quot;, que los envía para volver a la ventana de la anulación de VTA-00000001. No aparece la ventana de la anulación. Paso 2: la misma confirmación, con la razón &quot;Otro&quot; y las notas vacías. Paso 3: la misma confirmación, con la razón &quot;Otro&quot; y las notas &quot;El cliente devolvió los tornillos&quot;, sin los espacios. En los tres pasos VTA-00000001 sigue exitosa, sin cambios, y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-771 — Volver de la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-771)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Volver de la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Volver&quot; regrese a la ventana de la anulación con la razón y las notas como se habían cargado, sin anular, y que controle lo que recibe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77 paso 4; D-389, D-396, D-397</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: miércoles 28/10/2026 10:00. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: subtotal 448,00, descuentos 89,60, total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;); VTA-00000004 (22/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo de anulación terminó el 27/10/2026); VTA-00000005 (23/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo termina hoy, 28/10/2026). TOR001 tiene 35 unidades en stock.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar la anulación de VTA-00000001 con &quot;Devolución&quot; y las notas &quot;El cliente devolvió los tornillos&quot;, y en la confirmación tocar &quot;Volver&quot;.</td></tr><tr><td>2</td><td>Aceptar la anulación de VTA-00000005 con &quot;Otro&quot;; mientras la confirmación está abierta, otro usuario anula VTA-00000005 por &quot;Devolución&quot;; tocar &quot;Volver&quot;.</td></tr><tr><td>3</td><td>Tocar &quot;Volver&quot; de la anulación de VTA-00000001 con la razón &quot;Robo&quot; (datos alterados en el navegador).</td></tr><tr><td>4</td><td>Tocar &quot;Volver&quot; de la anulación de VTA-00000001 con &quot;Otro&quot; y las notas &quot;  El cliente devolvió los tornillos  &quot; (con espacios al principio y al final).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: vuelve la ventana de la anulación de VTA-00000001 con &quot;Devolución&quot; elegida, las notas escritas y ningún error. VTA-00000001 sigue exitosa. Paso 2: la ventana de aviso con La venta ya está anulada.; VTA-00000005 conserva la razón &quot;Devolución&quot;. Paso 3: vuelve la ventana de la anulación de VTA-00000001 con El valor &#x27;Robo&#x27; no es una opción válida. debajo de la razón; VTA-00000001 sigue exitosa. Paso 4: vuelve la ventana de la anulación de VTA-00000001 con &quot;Otro&quot; elegida, las notas &quot;El cliente devolvió los tornillos&quot; sin los espacios y ningún error; VTA-00000001 sigue exitosa. En ningún paso se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-772 — Lo cargado deja de poder armarse al confirmar la venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-772)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo cargado deja de poder armarse al confirmar la venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si otro vende el stock entre el control de &quot;Confirmar venta&quot; y la operación (mostrar la confirmación o crear la orden de Mercado Pago), se vuelva a la carga con el error en lo cargado y no se cree nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra; con un simulador del armado posterior al control y de la creación de la orden</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 8a; D-376, D-392, D-487</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Simular que, después del control del formulario, armar la venta informa No hay stock suficiente: hay 1. para TOR001, y confirmar la venta en efectivo.</td></tr><tr><td>2</td><td>Simular que crear la orden informa No hay stock suficiente: hay 1. para TOR001, y confirmar la venta con Mercado Pago.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos se vuelve a la carga con lo cargado (TOR001 con 2) y el error de TOR001 en lo cargado, una sola vez, sin un error del servidor. No se registra ninguna venta, no se crea ninguna orden y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-773 — Un rechazo del registro que el armado no repite

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-773)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un rechazo del registro que el armado no repite</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si al confirmar el cobro el registro rechaza la venta con un error de un producto que no aparece al volver a armarla, ese error se informe igual en lo cargado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra; con un simulador del registro</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 8a; D-364, D-392</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 (comprobante: 1 renglón, total 358,40) y se confirmó la venta en efectivo. Se confirmó la venta en efectivo.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Simular que registrar la venta informa Error simulado del registro. para TOR001.</td></tr><tr><td>2</td><td>Marcar la casilla y confirmar el cobro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se registra la venta; se vuelve a la carga con lo cargado (el renglón de TOR001) y Error simulado del registro. en lo cargado, una sola vez. El stock no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-774 — Volver o quitar cuando lo cargado ya no se puede armar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-774)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Volver o quitar cuando lo cargado ya no se puede armar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si lo cargado ya no se puede armar (otro vendió el stock), volver a la carga y quitar un producto informen el error en lo cargado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 excepción 8a; D-362, D-365, D-392</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se cargaron 2 unidades de TOR001 y 1 de LAT001 y se confirmó la venta en efectivo. Se confirmó la venta en efectivo.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar desde otra ventana una venta de 39 unidades de TOR001.</td></tr><tr><td>2</td><td>Elegir &quot;Volver&quot;.</td></tr><tr><td>3</td><td>Quitar LAT001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: se vuelve a la carga con lo cargado (TOR001 con 2 y LAT001 con 1) y No hay stock suficiente: hay 1. en lo cargado. Paso 3: lo cargado queda con TOR001 con 2, con el mismo error en lo cargado. No se registra otra venta que la de 39 unidades.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-776 — La venta se anula entre el control de la pantalla y la anulación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-776)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La venta se anula entre el control de la pantalla y la anulación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si otro usuario anula la venta después de que la pantalla controló que se podía anular y antes de anularla, el rechazo de la anulación se informe en la ventana de aviso sin cambiar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra; la anulación del otro usuario se simula en ese momento</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77 excepción 2; CO-88; D-347, D-387, D-396</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: miércoles 28/10/2026 10:00. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: subtotal 448,00, descuentos 89,60, total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;); VTA-00000004 (22/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo de anulación terminó el 27/10/2026); VTA-00000005 (23/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo termina hoy, 28/10/2026). TOR001 tiene 35 unidades en stock.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar con &quot;Sí, anular&quot; la anulación de VTA-00000001 con &quot;Otro&quot; y las notas &quot;Segunda&quot;; otro usuario la anula por &quot;Devolución&quot; justo después de que la pantalla controló que se podía anular.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La ventana de aviso con La venta ya está anulada.; la página no se recarga. VTA-00000001 conserva la razón &quot;Devolución&quot; de la primera anulación, sin las notas &quot;Segunda&quot;. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-778 — Datos y orden de las reservas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-778)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos y orden de las reservas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la lista muestre cada reserva con sus columnas, de la más reciente a la más antigua, sin desplegar la fila.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-15; CU-122 paso 5; D-401</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con el permiso de ver las ventas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pestaña de reservas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las columnas son, en orden: código, fecha y hora, cliente, total, estado, productos y acciones. Las filas, en este orden: RVA-00000004 (05/11/2026 11:00, Luis Acosta, $ 268,80, Pendiente, &quot;Ver productos (2)&quot;); RVA-00000003 (05/11/2026 09:15, Juan Pérez, $ 179,20, Anulada, &quot;Ver productos (1)&quot;); RVA-00000002 (04/11/2026 18:30, María Gómez, $ 224,00, Confirmada, &quot;Ver productos (1)&quot;); RVA-00000001 (04/11/2026 10:00, Juan Pérez, $ 358,40, Pendiente, &quot;Ver productos (1)&quot;). El cliente dado de baja se muestra igual que los demás. Las filas no tienen una parte desplegable con más información.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-779 — Páginas de la lista y contador

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-779)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Páginas de la lista y contador</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la lista muestre 15 reservas por página, que el contador cuente todos los resultados y que los enlaces de las páginas conserven los filtros.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-15; CU-122 paso 5; D-401, D-403</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con el permiso de ver las ventas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80). Además, se agregan 15 reservas pendientes de María Gómez del 01/11/2026, una por cada hora desde las 8:00 hasta las 22:00 (19 reservas en total; 16 de María Gómez).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pestaña de reservas.</td></tr><tr><td>2</td><td>Filtrar por María Gómez.</td></tr><tr><td>3</td><td>Pedir la página 2 con el mismo filtro.</td></tr><tr><td>4</td><td>Filtrar por Luis Acosta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el contador dice &quot;19 reservas&quot; y la página muestra 15. Paso 2: el contador dice &quot;16 reservas&quot;, la página muestra 15 y los enlaces de las páginas llevan el filtro de María Gómez. Paso 3: muestra 1, la más antigua (la del 01/11/2026 a las 8:00), con el contador &quot;16 reservas&quot;. Paso 4: el contador dice &quot;1 reserva&quot; y no hay enlaces a otras páginas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-780 — Sin reservas que mostrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-780)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin reservas que mostrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el mensaje cuando no hay reservas o ninguna coincide con los filtros.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-15; D-401</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con el permiso de ver las ventas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar el código &quot;9999&quot;.</td></tr><tr><td>2</td><td>Borrar todas las reservas y pedir la pestaña de reservas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos: el contador dice &quot;0 reservas&quot;, la lista muestra No se encontraron reservas. con la sugerencia de ajustar o limpiar los filtros.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-781 — Columna Acciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-781)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Columna Acciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que solo las reservas pendientes tengan los botones &quot;Confirmar&quot; y &quot;Cancelar reserva&quot;, que piden sus ventanas, que las demás muestren una raya y que, sin el permiso de gestionar las reservas, no aparezcan.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 paso 1; CU-81 paso 1; D-402, D-406, D-407, D-509</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con los permisos de ver las ventas y de gestionar las reservas, D-509) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pestaña de reservas.</td></tr><tr><td>2</td><td>Quitarle a Ana López el permiso de gestionar las reservas y pedirla otra vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: RVA-00000004 y RVA-00000001 tienen los botones &quot;Confirmar&quot;, que pide la ventana de la confirmación (CP-974), y &quot;Cancelar reserva&quot;, que pide la ventana de la cancelación (CP-798). RVA-00000003 y RVA-00000002 muestran &quot;—&quot; en lugar de los botones. Paso 2: ninguna reserva tiene los botones &quot;Cancelar reserva&quot; ni &quot;Confirmar&quot;, ni sus direcciones: todas muestran &quot;—&quot; (D-509).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-782 — Filtrar por estado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-782)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por estado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el filtro por estado: sus opciones, la opción elegida de entrada y el resultado de cada una.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-125; RF-15; D-403</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con el permiso de ver las ventas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pestaña de reservas.</td></tr><tr><td>2</td><td>Filtrar por &quot;Pendientes&quot;.</td></tr><tr><td>3</td><td>Filtrar por &quot;Confirmadas&quot;.</td></tr><tr><td>4</td><td>Filtrar por &quot;Anuladas&quot;.</td></tr><tr><td>5</td><td>Filtrar por &quot;Todas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el filtro ofrece, en orden, &quot;Todas&quot;, &quot;Pendientes&quot;, &quot;Confirmadas&quot; y &quot;Anuladas&quot;, con &quot;Todas&quot; elegida, y se ven las 4 reservas. Paso 2: RVA-00000004 y RVA-00000001 (&quot;2 reservas&quot;). Paso 3: RVA-00000002. Paso 4: RVA-00000003. Paso 5: las 4. En cada paso, la opción usada queda elegida en el filtro.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-783 — Filtrar por cliente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-783)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por cliente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el filtro por cliente: todos los clientes, también los dados de baja y los que no tienen reservas, por apellido y nombre, y el resultado de elegir uno.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-122; RF-15; D-403</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con el permiso de ver las ventas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pestaña de reservas.</td></tr><tr><td>2</td><td>Filtrar por Juan Pérez.</td></tr><tr><td>3</td><td>Filtrar por Pedro Díaz.</td></tr><tr><td>4</td><td>Filtrar por &quot;Todos&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el filtro ofrece, en orden, &quot;Todos&quot; (elegido), &quot;Acosta, Luis&quot;, &quot;Díaz, Pedro&quot;, &quot;Gómez, María&quot; y &quot;Pérez, Juan&quot;, sin el DNI. Paso 2: RVA-00000003 y RVA-00000001, y &quot;Pérez, Juan&quot; queda elegido. Paso 3: No se encontraron reservas. Paso 4: las 4.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-784 — Buscar por código

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-784)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar por código</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la búsqueda por código: contiene el texto, sin distinguir mayúsculas y sin los espacios de los extremos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-123; RF-15; D-403</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con el permiso de ver las ventas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;0003&quot;.</td></tr><tr><td>2</td><td>Buscar &quot;rva-0000000&quot;.</td></tr><tr><td>3</td><td>Buscar &quot;  00004  &quot;.</td></tr><tr><td>4</td><td>Buscar un texto vacío.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: RVA-00000003. Paso 2: las 4. Paso 3: RVA-00000004, y el campo muestra &quot;00004&quot;. Paso 4: las 4 (CU-123, secuencia alternativa 1).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-785 — Filtros combinados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-785)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtros combinados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el estado, el cliente y el código se combinen, y que al cambiarlos la pantalla pida solo la lista y el contador.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-122 paso 4; CU-123 paso 2; CU-125 paso 4; D-403</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con el permiso de ver las ventas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por Juan Pérez y &quot;Pendientes&quot;.</td></tr><tr><td>2</td><td>Lo mismo, y buscar &quot;0003&quot;.</td></tr><tr><td>3</td><td>Filtrar por Juan Pérez y &quot;Anuladas&quot;, y buscar &quot;0003&quot;.</td></tr><tr><td>4</td><td>Pedir la lista como lo hace la pantalla al cambiar un filtro (pedido parcial), con Juan Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: RVA-00000001. Paso 2: No se encontraron reservas. Paso 3: RVA-00000003. Paso 4: la respuesta trae solo la lista y el contador (&quot;2 reservas&quot;), sin las pestañas ni los filtros.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-786 — Valores inválidos en los filtros

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-786)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Valores inválidos en los filtros</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un valor de filtro que no corresponde a ninguna opción (escrito a mano en la dirección) no produzca un error y no muestre reservas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-122; CU-125; D-403</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con el permiso de ver las ventas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pestaña de reservas con el estado &quot;Exitosa&quot;.</td></tr><tr><td>2</td><td>Lo mismo, con un cliente que no existe (99999).</td></tr><tr><td>3</td><td>Lo mismo, con el cliente &quot;abc&quot;.</td></tr><tr><td>4</td><td>Lo mismo, con un texto de búsqueda de 31 caracteres.</td></tr><tr><td>5</td><td>Pedir la lista parcial con el estado &quot;Exitosa&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada paso la pantalla responde con normalidad (sin error), el contador dice &quot;0 reservas&quot; y la lista muestra No se encontraron reservas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-787 — Ver productos de una reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-787)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ver productos de una reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de los productos de una reserva: los datos de la reserva, la lista de productos en el orden en que se reservaron, los importes y la cruz para cerrarla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-124; RF-15; D-404</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con el permiso de ver las ventas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir los productos de RVA-00000004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La ventana tiene dos columnas. &quot;Datos de la reserva&quot;: código RVA-00000004, fecha y hora 05/11/2026 11:00, estado Pendiente y cliente Luis Acosta (sin DNI, teléfono ni correo). &quot;Lista de productos&quot;, en el orden en que se reservaron: Tornillo 6 mm, TOR001, 1, $ 224,00, 20 %, $ 179,20; y después Bolsa de cemento 25 kg - a granel, CEM001F, 1, $ 89,60, &quot;—&quot;, $ 89,60. Abajo: subtotal $ 313,60, descuentos $ 44,80 y precio total $ 268,80. La ventana tiene la cruz, que la cierra sin pedir nada al servidor. No se anuncia nada y la reserva no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-788 — Los productos de la reserva, tal como se reservaron

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-788)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los productos de la reserva, tal como se reservaron</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana muestre los datos copiados al reservar, aunque el producto haya cambiado después, y los importes guardados en la reserva.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-124 pasos 4 y 5; D-399, D-404</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con el permiso de ver las ventas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar el nombre de TOR001 a &quot;Tornillo 8 mm&quot; y su precio de compra, de modo que su precio de venta pase a 448,00, y cambiar el porcentaje del descuento &quot;Primavera&quot; al 30 % (desactivarlo ya no se puede: está aplicado en una reserva pendiente, D-502).</td></tr><tr><td>2</td><td>Pedir los productos de RVA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La lista muestra Tornillo 6 mm, TOR001, 2, $ 224,00, 20 %, $ 358,40, y abajo subtotal $ 448,00, descuentos $ 89,60 y precio total $ 358,40.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-789 — Reserva sin descuentos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-789)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Reserva sin descuentos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una reserva sin descuentos no muestre la línea de los descuentos y muestre una raya en el descuento de cada producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-124 pasos 4 y 5; D-404</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con el permiso de ver las ventas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir los productos de RVA-00000002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Datos de la reserva&quot;: RVA-00000002, 04/11/2026 18:30, Confirmada, María Gómez. La lista muestra Bolsa de cemento 25 kg - a granel, CEM001F, 2,5, $ 89,60, &quot;—&quot;, $ 224,00. Abajo: subtotal $ 224,00 y precio total $ 224,00, sin la línea de los descuentos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-790 — Reserva que no existe

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-790)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Reserva que no existe</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el mensaje cuando se piden los productos de una reserva que no existe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-124; D-404</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con el permiso de ver las ventas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir los productos de una reserva que no existe (99999).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La ventana muestra La reserva no existe. La ventana de una reserva se pide por la dirección /ventas/reservas/&lt;clave de la reserva&gt;/productos/ (D-404).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-791 — Acceso a la pestaña y a los productos de las reservas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-791)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Acceso a la pestaña y a los productos de las reservas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pestaña de reservas, la lista parcial y los productos de una reserva pidan la sesión y el permiso de ver las ventas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; RF-21; D-351, D-400, D-404</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con el permiso de ver las ventas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión, pedir la pestaña de reservas, la lista parcial y los productos de RVA-00000001.</td></tr><tr><td>2</td><td>Con la sesión del usuario cajero (sin el permiso), pedir lo mismo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: cada pedido lleva al inicio de sesión. Paso 2: cada pedido informa que no tiene acceso, sin mostrar reservas, clientes ni productos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-798 — La ventana de la cancelación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-798)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana de la cancelación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón abra la ventana con los datos de la reserva, su lista de productos y la pregunta de la cancelación, sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-81 pasos 1 a 3 y secuencia alternativa 3; CO-93; DSS de CU-81; D-407, D-408</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con los permisos de ver las ventas y de cancelar reservas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar &quot;Cancelar reserva&quot; de RVA-00000004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se abre la ventana con las dos columnas de &quot;Ver productos&quot;. &quot;Datos de la reserva&quot;: código RVA-00000004, fecha y hora 05/11/2026 11:00, estado Pendiente y cliente Luis Acosta. &quot;Lista de productos&quot;, en el orden en que se reservaron: Tornillo 6 mm, TOR001, 1, $ 224,00, 20 %, $ 179,20; y después Bolsa de cemento 25 kg - a granel, CEM001F, 1, $ 89,60, &quot;—&quot;, $ 89,60; subtotal $ 313,60, descuentos $ 44,80 y precio total $ 268,80. Abajo, ¿Está seguro de que quiere cancelar la reserva RVA-00000004? La reserva quedará anulada y no se puede deshacer., con el botón &quot;Sí, cancelar&quot;, que envía con POST y el token CSRF el pedido a /ventas/reservas/&lt;clave&gt;/cancelar/aplicar/ de RVA-00000004, y &quot;Volver&quot; y la cruz, que cierran la ventana sin pedir nada al servidor. RVA-00000004 sigue pendiente y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-799 — Pedir la cancelación de una reserva que no se puede cancelar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-799)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Pedir la cancelación de una reserva que no se puede cancelar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al pedir la ventana de la cancelación, una reserva anulada, confirmada o inexistente se informe en la ventana de aviso, sin abrir la ventana de la cancelación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-81 paso 2; CO-93 precondición; DSD de CO-93; D-407</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con los permisos de ver las ventas y de cancelar reservas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de la cancelación de RVA-00000003 (anulada).</td></tr><tr><td>2</td><td>Lo mismo, de RVA-00000002 (confirmada).</td></tr><tr><td>3</td><td>Lo mismo, de una reserva que no existe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana de aviso con La reserva ya está anulada. Paso 2: La reserva ya fue confirmada. Paso 3: La reserva no existe. En ningún paso aparece la ventana de la cancelación, ninguna reserva cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-800 — Cancelar una reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-800)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar una reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Sí, cancelar&quot; deje la reserva anulada sin cambiar nada más, recargue la pantalla con la pestaña y los filtros que tenía, informe el éxito y anuncie la operación, y que le envíe el correo al cliente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-81 pasos 3, 4 y 6; CO-94; DSD de CO-94; D-405, D-409, D-499</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa. Para el paso 4: Hay una sesión iniciada con un usuario que puede gestionar las reservas. Fecha y hora de referencia: martes 10/11/2026 10:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con los permisos de ver las ventas y de cancelar reservas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80). Para el paso 4, otros datos: Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la pestaña de reservas filtrada por &quot;Pendientes&quot;, confirmar con &quot;Sí, cancelar&quot; la cancelación de RVA-00000001.</td></tr><tr><td>2</td><td>Recargar la pantalla con la misma dirección (pestaña de reservas, estado &quot;Pendientes&quot;).</td></tr><tr><td>3</td><td>Leer de la base RVA-00000001, sus items y el stock de TOR001.</td></tr><tr><td>4</td><td>Con los datos del paso 4, cancelar RVA-00000001 de Carlos Benítez desde la pestaña de reservas y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta le pide a la página que se recargue; se anuncia &quot;Cancelación de reserva&quot; con el detalle RVA-00000001, realizada por Ana López. Paso 2: la pantalla muestra Reserva RVA-00000001 cancelada con éxito., sigue en la pestaña de reservas con &quot;Pendientes&quot; elegido, y la lista muestra solo RVA-00000004 (&quot;1 reserva&quot;). Paso 3: RVA-00000001 está &quot;Anulada&quot;, con Juan Pérez, la misma fecha y hora, su item de 2 unidades de TOR001 con &quot;Primavera&quot; y subtotal 448,00, descuentos 89,60 y total 358,40; el stock de TOR001 no cambió. Paso 4: RVA-00000001 queda &quot;Anulada&quot; y Carlos Benítez recibe un correo con el asunto &quot;Cancelación de reserva RVA-00000001&quot; y el cuerpo &quot;Hola Carlos: Te informamos que tu reserva RVA-00000001 fue cancelada. -Gama&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-801 — Confirmar la cancelación de una reserva que no se puede cancelar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-801)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar la cancelación de una reserva que no se puede cancelar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si &quot;Sí, cancelar&quot; llega para una reserva anulada, confirmada o inexistente, se informe en la ventana de aviso sin recargar la página ni cambiar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-81; CO-94 precondición; D-405, D-407, D-409</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con los permisos de ver las ventas y de cancelar reservas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Sí, cancelar&quot; para RVA-00000003 (anulada).</td></tr><tr><td>2</td><td>Lo mismo, para RVA-00000002 (confirmada).</td></tr><tr><td>3</td><td>Lo mismo, para una reserva que no existe.</td></tr><tr><td>4</td><td>Cancelar RVA-00000001 con &quot;Sí, cancelar&quot; y enviarlo otra vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana de aviso con La reserva ya está anulada. Paso 2: La reserva ya fue confirmada. Paso 3: La reserva no existe. Paso 4: el primer envío cancela RVA-00000001; el segundo, la ventana de aviso con La reserva ya está anulada. En los avisos la página no se recarga, ninguna reserva cambia (salvo la cancelación del paso 4) y no se anuncia nada (salvo esa cancelación).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-802 — La reserva cambia entre el control de la pantalla y la cancelación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-802)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La reserva cambia entre el control de la pantalla y la cancelación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si otro usuario cancela o confirma la reserva después de que la pantalla controló que se podía cancelar y antes de cancelarla, el rechazo se informe en la ventana de aviso sin cambiar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra; el cambio del otro usuario se simula en ese momento</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-81; CO-94; D-405, D-409</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con los permisos de ver las ventas y de cancelar reservas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar con &quot;Sí, cancelar&quot; la cancelación de RVA-00000001; otro usuario la cancela justo después de que la pantalla controló que se podía cancelar.</td></tr><tr><td>2</td><td>Lo mismo, con RVA-00000004; justo después del control, queda &quot;Confirmada&quot; directamente en la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana de aviso con La reserva ya está anulada.; RVA-00000001 queda &quot;Anulada&quot; por la cancelación del otro usuario. Paso 2: La reserva ya fue confirmada.; RVA-00000004 sigue &quot;Confirmada&quot;. En los dos pasos la página no se recarga y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-803 — Acceso a la cancelación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-803)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Acceso a la cancelación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las dos direcciones de la cancelación pidan la sesión y el permiso, que cada una acepte solo su método y que la cancelación pida el token CSRF.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-81 precondición; CO-93 y CO-94 precondiciones; RF-20; RF-21; D-406, D-409, D-509</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con los permisos de ver las ventas y de gestionar las reservas, D-509) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión, pedir la ventana de la cancelación de RVA-00000001 y enviar &quot;Sí, cancelar&quot;, con un pedido común y con uno de HTMX.</td></tr><tr><td>2</td><td>Con el permiso ventas.gestionar_reservas quitado al rol empleado, hacer lo mismo con la sesión de Ana López.</td></tr><tr><td>3</td><td>Con permiso, pedir la ventana con POST y con PUT, y enviar &quot;Sí, cancelar&quot; con GET y con PUT.</td></tr><tr><td>4</td><td>Con permiso, enviar &quot;Sí, cancelar&quot; sin el token CSRF.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: en cada pedido se pide iniciar sesión (el pedido de HTMX recibe la indicación de ir al inicio de sesión). Paso 2: en los dos, No tiene acceso para gestionar reservas., sin mostrar la reserva. Paso 3: cada pedido se rechaza (405). Paso 4: se rechaza (403). En todos los pasos RVA-00000001 sigue pendiente y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-804 — Una falla inesperada al cancelar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-804)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una falla inesperada al cancelar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la cancelación falla de forma inesperada, la reserva no cambie, se informe y se anuncie la falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra; la falla se simula</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-409</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con los permisos de ver las ventas y de cancelar reservas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar con &quot;Sí, cancelar&quot; la cancelación de RVA-00000001, con la cancelación fallando de forma inesperada.</td></tr><tr><td>2</td><td>Recargar la pantalla en la pestaña de reservas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta le pide a la página que se recargue; se anuncia &quot;Cancelación de reserva&quot; con el detalle RVA-00000001 como no realizada. Paso 2: la pantalla muestra No se pudo cancelar la reserva. Intente nuevamente. RVA-00000001 sigue pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-938 — Filtros de ventas que no se pueden validar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-938)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtros de ventas que no se pueden validar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un filtro de la lista de ventas que no se puede validar (con un carácter nulo) tome su valor por defecto, sin error, y que una pestaña desconocida muestre la de ventas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-15; D-483</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la lista con un carácter nulo en el estado, en el cajero, en la fecha, en el método de pago y en la búsqueda, uno por vez.</td></tr><tr><td>2</td><td>Pedirla con la pestaña &quot;compras&quot; y con la pestaña con un carácter nulo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: en los cinco casos la lista se muestra sin error, como si ese filtro estuviera vacío (todas las ventas que dejan los demás). Paso 2: se muestra la pestaña de ventas, con todas las ventas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-939 — Las páginas de la lista de ventas llevan solo lo validado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-939)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las páginas de la lista de ventas llevan solo lo validado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los enlaces de las páginas de la lista de ventas lleven solo los filtros validados, sin copiar lo recibido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-15; D-483, D-484</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: miércoles 28/10/2026. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado, sin ventas); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la lista con el estado &quot;Exitosa&quot;, la búsqueda &quot;  VTA  &quot; (con espacios), un parámetro desconocido &quot;x=1&quot; y la página 1.</td></tr><tr><td>2</td><td>Pedirla con el estado con un carácter nulo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los enlaces de las páginas llevan el estado &quot;Exitosa&quot; y la búsqueda &quot;VTA&quot;, sin los espacios, y no llevan &quot;x&quot; ni la página. Paso 2: no llevan el estado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-940 — Las páginas de la lista de reservas llevan solo lo validado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-940)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las páginas de la lista de reservas llevan solo lo validado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los enlaces de las páginas de la pestaña de reservas lleven solo los filtros validados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-122; D-403, D-484</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con el permiso de ver las ventas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pestaña de reservas con el estado &quot;Pendiente&quot;, un parámetro desconocido &quot;x=1&quot; y la página 1.</td></tr><tr><td>2</td><td>Pedirla con un estado que no es una opción (&quot;Vencida&quot;).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los enlaces de las páginas llevan la pestaña y el estado &quot;Pendiente&quot;, y no llevan &quot;x&quot; ni la página. Paso 2: no se muestran reservas (como antes) y los enlaces llevan solo la pestaña.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-942 — El método de pago y el comentario al volver a mostrar la carga

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-942)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El método de pago y el comentario al volver a mostrar la carga</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al volver a mostrar la carga (agregar, quitar, volver), el método de pago y el comentario que se reenvían se controlen sin error: un método desconocido vuelve a Efectivo y el comentario se toma sin los espacios de los extremos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76; D-486</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, stock 40, umbral 10) con el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg, 50 kg); y LAT001 (Látex interior 4 L, precio de venta 224,00, stock 16) con el descuento por expiración &quot;Liquidación látex&quot; (30 %, 5 días de anticipación), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Agregar 2 unidades de TOR001 con el método &quot;Mercado Pago&quot; y el comentario &quot;  Paga con transferencia  &quot;.</td></tr><tr><td>2</td><td>Agregar 1 unidad más con el método &quot;Bitcoin&quot;.</td></tr><tr><td>3</td><td>Quitar TOR001 con el método y el comentario con un carácter nulo.</td></tr><tr><td>4</td><td>Volver de la confirmación con el método &quot;Mercado Pago&quot; y el comentario &quot;Paga con transferencia&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la carga queda con &quot;Mercado Pago&quot; elegido y el comentario &quot;Paga con transferencia&quot;. Paso 2: con &quot;Efectivo&quot;. Paso 3: con &quot;Efectivo&quot; y sin comentario. Paso 4: con &quot;Mercado Pago&quot; y el comentario. En ningún caso hay un error.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-959 — Falla del correo de la cancelación a mano

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-959)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla del correo de la cancelación a mano</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si falla el correo, la cancelación se mantenga y se avise solo al gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-81 paso 5; D-499</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario que puede gestionar las reservas. Fecha y hora de referencia: martes 10/11/2026 10:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. El envío al correo de Carlos Benítez falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cancelar RVA-00000001 y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">RVA-00000001 queda &quot;Anulada&quot; con el mensaje de éxito de siempre, y se anuncia solo para el gerente &quot;Correo no enviado&quot;, con el detalle &quot;RVA-00000001: contactar a Carlos Benítez (3758421100) de forma manual&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-974 — La ventana de la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-974)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana de la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Confirmar abra la ventana con el detalle de la reserva tal como se registró y la elección del método de pago, sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 pasos 1 a 3; CO-90; D-510, D-522</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar Confirmar en RVA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se abre la ventana &quot;Confirmar reserva&quot; con los datos y los productos de RVA-00000001 como en su ventana de productos (Caja de tornillos 6x40, TOR001, 2, $ 2.240,00, 20 %, $ 3.584,00; subtotal $ 4.480,00, descuentos $ 896,00, total $ 3.584,00), el selector &quot;Método de pago&quot; con &quot;Efectivo&quot; elegido y &quot;Mercado Pago&quot; habilitado (desde el paso 10d, D-522), y los botones Aceptar, que pide la confirmación del cobro (`ventas:cobro_confirmacion_reserva`), y Cancelar, que solo cierra la ventana. No cambia nada ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-975 — Aceptar pide el cobro y Volver regresa

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-975)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar pide el cobro y Volver regresa</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar con efectivo muestre la confirmación del cobro, que Volver regrese a la ventana con el método elegido y que un método desconocido o vacío se rechace (Mercado Pago, desde el paso 10d, en CP-1000).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 pasos 3 a 5; CO-91; D-510</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la ventana de RVA-00000001, tocar Aceptar con Efectivo.</td></tr><tr><td>2</td><td>Tocar Volver.</td></tr><tr><td>3</td><td>Enviar Aceptar con un método desconocido.</td></tr><tr><td>4</td><td>Enviar Aceptar sin método de pago.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana muestra el detalle, la casilla &quot;El cobro fue efectuado&quot; y los botones &quot;Confirmar cobro&quot; (deshabilitado hasta marcar la casilla) y Volver; marcar la casilla habilita &quot;Confirmar cobro&quot;, que envía la casilla (`cobro_efectuado`) y el método elegido a `ventas:aplicar_confirmacion_reserva` y se deshabilita apenas se toca; Volver pide `ventas:volver_confirmacion_reserva`; no se registra nada. Paso 2: vuelve a la ventana &quot;Confirmar reserva&quot; con Efectivo elegido. Pasos 3 y 4: vuelve a la ventana con el error &quot;Seleccione un método de pago.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-976 — Confirmar el cobro registra la venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-976)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar el cobro registra la venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que confirmar el cobro registre la venta, recargue la pantalla con el mensaje y lo anuncie, y que sin la casilla no se registre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 pasos 6 a 9; CO-92; D-510, D-511</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Confirmar cobro de RVA-00000001 sin la casilla.</td></tr><tr><td>2</td><td>Enviarlo con la casilla marcada.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: vuelve a la confirmación del cobro con el error &quot;Confirme que el cobro fue efectuado.&quot;; no se registra nada. Paso 2: se registra VTA-00000001, RVA-00000001 queda &quot;Confirmada&quot;, la pantalla se recarga con &quot;Reserva RVA-00000001 confirmada: venta VTA-00000001 registrada con éxito.&quot; y se anuncia &quot;Confirmación de reserva&quot; por Ana López, con el detalle &quot;RVA-00000001 (venta VTA-00000001)&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-977 — Lo que impide confirmar, al abrir la ventana y al registrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-977)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que impide confirmar, al abrir la ventana y al registrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana informe por qué no se puede confirmar: la reserva no existe, ya no está pendiente, no hay stock o quedó obsoleta, al abrirla, al aceptar, al volver y al registrar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 excepción 2; D-506, D-507, D-510</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de una reserva que no existe.</td></tr><tr><td>2</td><td>Anular RVA-00000003 y pedir su ventana.</td></tr><tr><td>3</td><td>Dejar TOR001 con stock 1 y pedir la ventana de RVA-00000001.</td></tr><tr><td>4</td><td>Volver a la situación inicial; pedir la ventana de RVA-00000001 el 11/11 y, el 12/11 a las 08:00 (la reserva todavía no venció, D-945), confirmar el cobro.</td></tr><tr><td>5</td><td>En otra situación inicial, dejar TOR001 con stock 1 y enviar Aceptar de RVA-00000001 con Efectivo.</td></tr><tr><td>6</td><td>Cargar los lotes de LAT004 con 10 (12/11), 1 (15/11) y 49 (30/12) y enviar Volver de RVA-00000003 con Efectivo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el aviso &quot;La reserva no existe.&quot; Paso 2: &quot;La reserva ya está anulada.&quot; Paso 3: &quot;No hay stock suficiente para confirmar la reserva. TOR001: hay 1.&quot; Paso 4: al confirmar el cobro, el aviso &quot;La reserva RVA-00000001 se canceló: el descuento &quot;Verano&quot; dejó de estar vigente.&quot;; RVA-00000001 queda &quot;Anulada&quot;. En ningún caso se registra una venta. Paso 5: la ventana de aviso informa &quot;No hay stock suficiente para confirmar la reserva. TOR001: hay 1.&quot; Paso 6: la ventana de aviso informa &quot;No hay stock suficiente para confirmar la reserva. LAT004: el lote del 15/11/2026 tiene 1.&quot; No se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-978 — Acceso a la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-978)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Acceso a la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada paso de la confirmación pida la sesión y el permiso de gestionar las reservas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 (precondición); D-509</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana, Aceptar, Volver y Confirmar cobro sin sesión.</td></tr><tr><td>2</td><td>Pedirlos con un usuario sin el permiso de gestionar las reservas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide iniciar sesión. Paso 2: el aviso &quot;No tiene acceso para gestionar reservas.&quot; En ningún caso se registra una venta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-979 — Falla inesperada al confirmar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-979)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al confirmar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una falla inesperada al registrar se informe, sin registrar nada, y se anuncie como falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-511</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. Hay un oyente de prueba en el anuncio de operaciones. El guardado de la venta falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar el cobro de RVA-00000001 con la casilla marcada.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla se recarga con &quot;No se pudo confirmar la reserva. Intente nuevamente.&quot;; RVA-00000001 sigue pendiente, no hay ninguna venta y el stock no cambia. Se anuncia &quot;Confirmación de reserva&quot; como falla, con el detalle &quot;RVA-00000001&quot;, y la falla queda en el registro del sistema.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-980 — Datos alterados al confirmar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-980)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos alterados al confirmar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los pasos de la confirmación tomen la reserva siempre de la base y controlen lo enviado con su formulario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-510</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Confirmar cobro de RVA-00000001 con datos de más (otro total, otro cliente, otros items) y la casilla marcada.</td></tr><tr><td>2</td><td>Enviar Aceptar con un carácter nulo en el método de pago.</td></tr><tr><td>3</td><td>Enviar Confirmar cobro de RVA-00000003 con el método &quot;Mercado Pago&quot; (armado a mano) y la casilla marcada.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se registra la venta con los datos de la reserva (total 3584,00, Carlos Benítez); los datos de más se ignoran. Paso 2: vuelve a la ventana con el error &quot;Seleccione un método de pago.&quot;, sin una falla. Paso 3: vuelve a la ventana con el error &quot;Seleccione un método de pago.&quot;; no se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-988 — La reserva cambia al registrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-988)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La reserva cambia al registrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la reserva deja de estar pendiente entre el control de la pantalla y el registro, o la creación de la orden de Mercado Pago, se informe el motivo en la ventana de aviso y no como una falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-508, D-510, D-511, D-514, D-517, D-525</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. Para el paso 2, la pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Confirmar cobro de RVA-00000001 con la casilla marcada; justo antes de que se registre, otro usuario la cancela.</td></tr><tr><td>2</td><td>Tocar Aceptar con Mercado Pago en RVA-00000001; justo antes de que se cree la orden, otro usuario la cancela.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: La ventana de aviso informa &quot;La reserva ya está anulada.&quot;; la pantalla no se recarga, no aparece &quot;No se pudo confirmar la reserva. Intente nuevamente.&quot;, no se anuncia ninguna falla y no hay ninguna venta. Paso 2: la ventana de aviso informa &quot;La reserva ya está anulada.&quot;; la pantalla no se recarga, no aparece &quot;No se pudo confirmar la reserva. Intente nuevamente.&quot;, no se anuncia ninguna falla, no hay ninguna orden y TOR001 sigue con 30.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1000 — Aceptar con Mercado Pago crea la orden y muestra el cobro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1000)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar con Mercado Pago crea la orden y muestra el cobro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar con Mercado Pago cree la orden, sin apartar nada aparte de la reserva, y muestre el QR simulado en lugar de la casilla del cobro.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 secuencia alternativa 6; D-516, D-522, D-1304</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:00, en la ventana de RVA-00000001, tocar Aceptar con Mercado Pago.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se crea la orden pendiente de Ana López para RVA-00000001, con vencimiento a las 10:05, y TOR001 sigue con 30. La ventana muestra el detalle de RVA-00000001; Mercado Pago; el recuadro &quot;QR simulado&quot; con $ 3.584,00 y Vence a las 10:05; Esperando el pago…, y los botones &quot;Simular pago aprobado&quot; (envía la clave de la orden y el resultado aprobado a `ventas:simular_pago_reserva`), &quot;Simular pago rechazado&quot; (la clave y el resultado rechazado) y &quot;Cancelar el cobro&quot; (la clave, a `ventas:cancelar_cobro_reserva`). La consulta del estado (`ventas:estado_cobro_reserva`) se hace cada 3 segundos, sin la pantalla de carga, y envía la clave. No hay casilla del cobro. No se registra ninguna venta y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1001 — El pago aprobado confirma la reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1001)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pago aprobado confirma la reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el pago aprobado, por la simulación o por el webhook, registre la venta, confirme la reserva, se anuncie y la ventana lo informe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 secuencia alternativa 6, pasos 7 a 9; D-519, D-524, D-525</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). A las 10:00 Ana López tocó Aceptar con Mercado Pago en RVA-00000001: la orden quedó pendiente, con vencimiento a las 10:05, y TOR001 con 28. También RVA-00000003 tiene su orden pendiente, de Ana López.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar el estado de la orden de RVA-00000001.</td></tr><tr><td>2</td><td>A las 10:02, tocar Simular pago aprobado.</td></tr><tr><td>3</td><td>Pedir la pantalla de ventas.</td></tr><tr><td>4</td><td>Llega el aviso firmado de pago aprobado de la orden de RVA-00000003 y, después, se consulta su estado.</td></tr><tr><td>5</td><td>Llega otra vez el aviso firmado de pago aprobado de la orden de RVA-00000003.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana no cambia. Paso 2: se registra VTA-00000001 con Mercado Pago, RVA-00000001 queda &quot;Confirmada&quot;, se anuncia &quot;Confirmación de reserva&quot; a nombre de Ana López con el detalle &quot;RVA-00000001 (venta VTA-00000001)&quot; y la respuesta le pide a la página que se recargue. Paso 3: arriba de la lista, &quot;Reserva RVA-00000001 confirmada: venta VTA-00000001 registrada con éxito.&quot; Paso 4: se registra VTA-00000002, RVA-00000003 queda &quot;Confirmada&quot;, se anuncia una vez y la consulta pide recargar la página. Paso 5: responde 200, no se registra nada y no se anuncia nada más (ni como falla): hay un solo anuncio de RVA-00000003.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1002 — El pago rechazado o vencido vuelve al método de pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1002)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pago rechazado o vencido vuelve al método de pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el pago rechazado o vencido vuelva a la ventana de la confirmación con su aviso, sin cambiar el stock, y deje la reserva pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 excepción 6; D-520, D-524, D-507</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). A las 10:00 Ana López tocó Aceptar con Mercado Pago en RVA-00000001: la orden quedó pendiente, con vencimiento a las 10:05, y TOR001 con 28.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar Simular pago rechazado.</td></tr><tr><td>2</td><td>A las 10:01, tocar Aceptar con Mercado Pago otra vez y, a las 10:07, consultar el estado.</td></tr><tr><td>3</td><td>En otra situación inicial, el 11/11/2026 a las 23:58 tocar Aceptar con Mercado Pago en RVA-00000001 y, el 12/11/2026 a las 00:01 (Verano terminó el 11/11), tocar Simular pago rechazado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: vuelve a la ventana &quot;Confirmar reserva&quot; de RVA-00000001 con el aviso &quot;El pago fue rechazado. Reintente o elija otro método de pago.&quot;; la orden queda &quot;Rechazada&quot; y TOR001 sigue con 30. Paso 2: la consulta vence la orden y vuelve a esa ventana con el aviso &quot;El pago no se confirmó dentro del plazo. Reintente o elija otro método de pago.&quot;; TOR001 sigue con 30. No se registra ninguna venta, RVA-00000001 sigue pendiente y no se anuncia nada. Paso 3: al volver se controla la reserva: RVA-00000001 se cancela y la ventana de aviso informa &quot;La reserva RVA-00000001 se canceló: el descuento &quot;Verano&quot; dejó de estar vigente.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1003 — Cancelar el cobro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1003)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar el cobro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Cancelar el cobro cancele la orden y vuelva al método de pago, y que, si la orden ya se había aprobado, informe el éxito.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 secuencia alternativa 4; D-520, D-524</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). A las 10:00 Ana López tocó Aceptar con Mercado Pago en RVA-00000001: la orden quedó pendiente, con vencimiento a las 10:05, y TOR001 con 28.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar Cancelar el cobro.</td></tr><tr><td>2</td><td>Tocar Aceptar con Mercado Pago otra vez; llega el aviso firmado de pago aprobado y, después, tocar Cancelar el cobro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la orden queda &quot;Cancelada&quot;, TOR001 sigue con 30 y vuelve a la ventana &quot;Confirmar reserva&quot; sin aviso. Paso 2: la orden ya estaba aprobada: no cambia y la respuesta pide recargar la página, que muestra &quot;Reserva RVA-00000001 confirmada: venta VTA-00000001 registrada con éxito.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1004 — Volver al cobro en curso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1004)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Volver al cobro en curso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Confirmar abra la ventana del cobro de la orden pendiente del mismo usuario y que otro usuario no pueda confirmar ni cancelar la reserva.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-518, D-523</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. Ana López cerró la ventana sin cancelar el cobro.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). A las 10:00 Ana López tocó Aceptar con Mercado Pago en RVA-00000001: la orden quedó pendiente, con vencimiento a las 10:05, y TOR001 con 30.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ana López toca Confirmar en RVA-00000001.</td></tr><tr><td>2</td><td>El gerente (gerente@gama.com) toca Confirmar y Cancelar reserva en RVA-00000001.</td></tr><tr><td>3</td><td>El gerente envía Aceptar con efectivo y Sí, cancelar de RVA-00000001.</td></tr><tr><td>4</td><td>A las 10:06 (la orden pasó su plazo), Ana López toca Confirmar en RVA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se abre la ventana del cobro de la misma orden (QR simulado con $ 3.584,00 y Vence a las 10:05), sin crear otra. Pasos 2 y 3: la ventana de aviso informa &quot;La reserva tiene un cobro con Mercado Pago en curso.&quot; Hay una sola orden, pendiente; RVA-00000001 sigue pendiente y TOR001 con 30. Paso 4: la orden se vence (el stock no cambia) y se abre la ventana &quot;Confirmar reserva&quot; con el método de pago, sin el cobro.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1005 — Acceso al cobro de la reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1005)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Acceso al cobro de la reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la consulta, la cancelación y la simulación pidan la sesión y el permiso, y que solo actúen sobre la orden de la reserva y del mismo usuario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-379, D-509, D-524, D-522, D-523</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479). A las 10:00 Ana López tocó Aceptar con Mercado Pago en RVA-00000001: la orden quedó pendiente, con vencimiento a las 10:05, y TOR001 con 28. El gerente (gerente@gama.com) tiene la orden pendiente de RVA-00000003.</td></tr>
<tr><th rowspan="8" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión, pedir la consulta, la cancelación y la simulación de RVA-00000001.</td></tr><tr><td>2</td><td>Sin el permiso de gestionar las reservas, pedirlas.</td></tr><tr><td>3</td><td>Pedirlas para RVA-00000001 con la clave de la orden del gerente, con una clave que no tiene orden y con el texto &quot;abc&quot;.</td></tr><tr><td>4</td><td>Pedirlas para RVA-00000003 con la clave de la orden de RVA-00000001.</td></tr><tr><td>5</td><td>Con la pasarela no simulada, pedir la simulación.</td></tr><tr><td>6</td><td>Sin el permiso de gestionar las reservas, Ana López toca Confirmar en RVA-00000001 (su orden sigue pendiente).</td></tr><tr><td>7</td><td>Con la pasarela no simulada, Ana López toca Confirmar en RVA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se redirige al inicio de sesión. Paso 2: &quot;No tiene acceso para gestionar reservas.&quot; Pasos 3 y 4: la ventana de aviso informa &quot;No se pudo leer el cobro de la reserva.&quot; Paso 5: la dirección no existe (404). En todos los casos las dos órdenes siguen pendientes y no se registra ninguna venta. Paso 6: &quot;No tiene acceso para gestionar reservas.&quot;, sin la ventana del cobro. Paso 7: se abre la ventana del cobro de su orden, sin los botones &quot;Simular pago aprobado&quot; ni &quot;Simular pago rechazado&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1006 — Falla inesperada en el cobro de la reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1006)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada en el cobro de la reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una falla inesperada al crear la orden o al aprobarla se informe, sin dejar nada a medias, y se anuncie como falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-382, D-525</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el guardado de la orden fallando, tocar Aceptar con Mercado Pago en RVA-00000001.</td></tr><tr><td>2</td><td>Con la orden creada y el guardado de la venta fallando, tocar Simular pago aprobado.</td></tr><tr><td>3</td><td>Con el guardado de la venta fallando, llega el aviso firmado de pago aprobado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: la página se recarga con &quot;No se pudo confirmar la reserva. Intente nuevamente.&quot; y se anuncia &quot;Confirmación de reserva&quot; como falla. Paso 1: no hay ninguna orden y TOR001 sigue con 30. Paso 2: la orden sigue pendiente. Paso 3: responde 500 y la orden sigue pendiente. No se registra ninguna venta y RVA-00000001 sigue pendiente. La falla del aviso del paso 3 queda en el registro del sistema.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1311 — Agregar con números fuera de rango

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1311)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Agregar con números fuera de rango</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el tope de la cantidad que se agrega y el del total de la venta, que se controla sobre el subtotal (antes de los descuentos).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76; D-362; D-703</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un cajero (tiene el permiso de registrar ventas).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el producto TOR001 con precio de venta 2240,00, stock 50.000.000 y el descuento &quot;Primavera&quot; (20 %) vigente.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Agregar TOR001 con la cantidad 1.000.000 y con 9999999999999999999999999999999 (31 cifras).</td></tr><tr><td>2</td><td>Agregar TOR001 con la cantidad 50.000 (subtotal: 112.000.000,00; total, con el 20 %: 89.600.000,00).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no se agrega; se informa &quot;La cantidad no puede superar 999.999,99.&quot;, sin romper la pantalla. Paso 2: no se agrega; se informa &quot;El total de la venta supera el máximo permitido.&quot;. En los dos, lo cargado no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1629 — Del alta del cliente a la reserva confirmada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1629)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Del alta del cliente a la reserva confirmada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las etapas encajen: un cliente dado de alta recibe la promoción de un descuento nuevo, reserva desde el enlace y el cajero confirma la reserva.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo: vistas, formularios, plantillas, modelos, correos y tareas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109, CU-87, CU-112, CU-113, CU-79, CU-80; RNF-09; D-906</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Es martes 10/11/2026, 10:00. El gerente y la cajera Ana López (Empleado) tienen cada uno su sesión iniciada. No hay clientes, descuentos ni reservas. El cliente abre el enlace en su propio navegador, sin sesión.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el gerente, la cajera Ana López (Empleado) y el producto TOR001, con stock 40.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El gerente da de alta al cliente Carlos Benítez (DNI 28456789, carlos.benitez@correo.com): Aceptar y Confirmar.</td></tr><tr><td>2</td><td>El gerente da de alta el descuento por plazo &quot;Noviembre&quot; (20 %, del 01/11 al 30/11): busca TOR001, lo elige, guarda y confirma.</td></tr><tr><td>3</td><td>Carlos abre el enlace del correo de la promoción, marca TOR001 con cantidad 3, realiza la reserva y acepta.</td></tr><tr><td>4</td><td>La cajera abre la pestaña de reservas, presiona Confirmar en la reserva, elige Efectivo, acepta, marca que el cobro fue efectuado y confirma el cobro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Carlos queda registrado y activo. Paso 2: le sale a Carlos el correo de la promoción, con su enlace. Paso 3: la página del enlace se abre y queda la reserva pendiente de Carlos. Paso 4: la pestaña tiene el botón de la reserva; la pantalla se recarga; la reserva queda confirmada, con una venta exitosa en efectivo de Carlos, con TOR001 por 3 al 20 % y el mismo total que la reserva (menor que el subtotal); el stock de TOR001 queda en 37.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1695 — La pestaña cancela las reservas vencidas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1695)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pestaña cancela las reservas vencidas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que al abrir la pestaña de reservas las vencidas ya aparezcan Anuladas, con su anuncio y su correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelos de ventas, clientes e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-122; CU-126; D-932, D-946</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 10/11/2026 10:00. Hay una sesión iniciada con el gerente. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com). Existe CEM001 &quot;Bolsa de cemento 25 kg&quot; (empaquetado, por peso, fraccionable, 12 bolsas en stock, umbral mínimo 5) con el plazo &quot;Obra&quot; (10 %, del 01/11 al 30/11) sobre CEM001. Existen las reservas pendientes de Carlos Benítez de 2 bolsas de CEM001 con Obra RVA-00000004, del 08/11/2026 a las 09:00, y RVA-00000005, del 10/11/2026 a las 09:00.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la pestaña de reservas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La lista muestra RVA-00000004 Anulada y RVA-00000005 Pendiente. Se anuncia &quot;Cancelación automática de reserva&quot;, detalle &quot;RVA-00000004 (pasaron 48 horas)&quot;, y sale el correo de la cancelación a Carlos Benítez.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1696 — Confirmar o cancelar una reserva que venció con la pestaña abierta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1696)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar o cancelar una reserva que venció con la pestaña abierta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Confirmar y Cancelar sobre una reserva que venció después de abrir la pestaña la cancelen por vencida y lo informen.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelos de ventas, clientes e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80; CU-81; CU-126; D-407, D-945, D-946</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente. La pestaña se abrió el 10/11/2026 a las 08:30.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com). Existe CEM001 &quot;Bolsa de cemento 25 kg&quot; (empaquetado, por peso, fraccionable, 12 bolsas en stock, umbral mínimo 5) con el plazo &quot;Obra&quot; (10 %, del 01/11 al 30/11) sobre CEM001. Existen las reservas pendientes de Carlos Benítez de 2 bolsas de CEM001 con Obra RVA-00000004, del 08/11/2026 a las 09:00, y RVA-00000005, del 08/11/2026 a las 09:40.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 10/11/2026 a las 09:30, tocar Confirmar en RVA-00000004.</td></tr><tr><td>2</td><td>El 10/11/2026 a las 09:45, tocar Cancelar en RVA-00000005.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana de aviso dice &quot;La reserva RVA-00000004 se canceló: pasaron 48 horas desde que se hizo.&quot;; RVA-00000004 queda Anulada y RVA-00000005 sigue pendiente (todavía no venció). Paso 2: la ventana de aviso dice &quot;La reserva RVA-00000005 se canceló: pasaron 48 horas desde que se hizo.&quot;; RVA-00000005 queda Anulada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1703 — Recorrido completo del registro de una venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1703)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo del registro de una venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el registro de una venta en efectivo de principio a fin: la carga de los productos con sus descuentos, la confirmación, el cobro, el stock y los lotes descontados, la ganancia, el mensaje y el anuncio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos de ventas, descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76; RF-12, RF-14, RNF-04, RNF-05; D-302, D-308, D-333, D-334, D-360 a D-365, D-936, D-951</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026, 10:30. Hay una sesión iniciada con Ana López (empleada; puede registrar ventas). Hay un oyente de prueba en el anuncio de operaciones; la reposición automática es la real.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 (precio de compra 100,00, venta 224,00, stock 40) con el plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12); LAT001 &quot;Látex interior 4 L&quot; (expirable, compra 100,00, venta 224,00, stock 16) con &quot;Liquidación látex&quot; (30 %, 5 días de anticipación) y los lotes A de 6 (vence el 30/10/2026) y B de 10 (vence el 06/12/2026). No hay reservas.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la pantalla de ventas, tocar &quot;Registrar venta&quot;.</td></tr><tr><td>2</td><td>Agregar TOR001 con 2 y LAT001 con 8.</td></tr><tr><td>3</td><td>Elegir efectivo y tocar &quot;Confirmar&quot;.</td></tr><tr><td>4</td><td>Marcar la casilla del cobro y confirmar el cobro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana empieza vacía. Paso 2: el comprobante muestra TOR001, 2 con Primavera (20 %); LAT001, las 6 unidades del lote A con Liquidación látex (30 %) y las otras 2 sin descuento (D-333); subtotal $ 2.240,00, descuentos $ 492,80 y total $ 1.747,20. Paso 3: se muestra el comprobante con sus importes y la casilla del cobro; no se registra nada. Paso 4: se registra VTA-00000001, &quot;Exitosa&quot;, en efectivo, por Ana López, con la fecha y la hora, total 1747,20 y la copia de cada producto; TOR001 queda con 38 y LAT001 con 8 (el lote A se termina y el B queda con 8); la ganancia es 747,20 (1747,20 − 10 × 100,00); la pantalla se recarga con el mensaje de éxito; se anuncia &quot;Registro de venta&quot;, realizado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1704 — Recorrido completo de la anulación de una venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1704)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de la anulación de una venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la anulación de una venta de principio a fin: el botón de la lista, la ventana con el detalle, la razón, la confirmación, la ganancia y la pérdida, el mensaje y el anuncio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos de ventas e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-77; RF-13; D-383 a D-389, D-396, D-397, D-951</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: miércoles 28/10/2026, 10:00. Hay una sesión iniciada con Ana López (empleada; puede anular ventas). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Las ventas de la precondición común de las pantallas; entre ellas VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 TOR001 con Primavera, total 358,40, ganancia 158,40, exitosa). TOR001 tiene 35 en stock.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la lista de ventas, tocar &quot;Anular&quot; en VTA-00000001.</td></tr><tr><td>2</td><td>Elegir la razón &quot;Mercadería defectuosa&quot;, escribir la nota &quot;Tornillos oxidados&quot; y tocar &quot;Aceptar&quot;.</td></tr><tr><td>3</td><td>Confirmar la anulación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana muestra los datos de la venta, su lista de productos, la razón (Devolución, Mercadería defectuosa, Otro) y las notas. Paso 2: se pide la confirmación; la venta sigue &quot;Exitosa&quot;. Paso 3: VTA-00000001 queda &quot;Anulada&quot;, con la razón y la nota, la ganancia (158,40) y la pérdida (0,00) que tenía, y la pérdida por anulación en 200,00 (el costo de la mercadería: total − ganancia); sus items no cambian y el stock de TOR001 sigue en 35; la pantalla se recarga con el mensaje de éxito; se anuncia &quot;Anulación de venta&quot;, realizada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1969 — La anulación en el detalle de la lista de ventas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1969)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La anulación en el detalle de la lista de ventas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, solo en una venta anulada, el detalle desplegable muestre la pérdida y la fecha de la anulación, con la ganancia y la pérdida que tuvo la venta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-78; RF-15; D-354, D-1052, D-1053, D-1055</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: miércoles 28/10/2026 10:00. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: subtotal 448,00, descuentos 89,60, total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;); VTA-00000004 (22/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo de anulación terminó el 27/10/2026); VTA-00000005 (23/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo termina hoy, 28/10/2026). TOR001 tiene 35 unidades en stock.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el reloj en el 28/10/2026 a las 10:00, anular VTA-00000002 por &quot;Mercadería defectuosa&quot;, sin notas.</td></tr><tr><td>2</td><td>Pedir la lista de ventas y mirar el detalle desplegable de VTA-00000002, VTA-00000003 y VTA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">VTA-00000002: Ganancia $ 124,00, Pérdida $ 0,00, Pérdida por anulación $ 100,00 y Fecha de anulación 28/10/2026 10:00, junto a la razón &quot;Mercadería defectuosa&quot;. VTA-00000003: Ganancia $ 79,20, Pérdida $ 0,00, Pérdida por anulación $ 0,00 y Fecha de anulación 28/10/2026 09:30. VTA-00000001 (exitosa): Ganancia $ 158,40 y Pérdida $ 0,00, sin &quot;Pérdida por anulación&quot; ni &quot;Fecha de anulación&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1970 — La anulación en la ventana Ver productos de una venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1970)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La anulación en la ventana Ver productos de una venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, solo en una venta anulada, la ventana &quot;Ver productos&quot; muestre la pérdida y la fecha de la anulación, con la ganancia y la pérdida que tuvo la venta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-78; RF-15; D-355, D-1052, D-1053, D-1055</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: miércoles 28/10/2026 10:00. Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado), Bruno Díaz (gerente) y Carla Ruiz (empleado); los productos TOR001 (Tornillo 6 mm, precio de compra 100,00, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg; la bolsa cuesta 1000,00). Ventas registradas: VTA-00000001 (27/10/2026 10:30, Ana López, efectivo, 2 unidades de TOR001: subtotal 448,00, descuentos 89,60, total 358,40, ganancia 158,40, comentario &quot;Paga con billete grande&quot;, exitosa); VTA-00000002 (27/10/2026 23:30, Bruno Díaz, Mercado Pago, 2,5 kg de CEM001F: total 224,00, ganancia 124,00, exitosa); VTA-00000003 (28/10/2026 09:15, Ana López, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, anulada por &quot;Devolución&quot; el 28/10/2026 a las 09:30, con las notas &quot;El cliente se arrepintió&quot;); VTA-00000004 (22/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo de anulación terminó el 27/10/2026); VTA-00000005 (23/09/2026 10:00, Bruno Díaz, efectivo, 1 unidad de TOR001: total 179,20, ganancia 79,20, exitosa; su plazo termina hoy, 28/10/2026). TOR001 tiene 35 unidades en stock.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el reloj en el 28/10/2026 a las 10:00, anular VTA-00000002 por &quot;Mercadería defectuosa&quot;, sin notas.</td></tr><tr><td>2</td><td>Pedir los productos de VTA-00000002.</td></tr><tr><td>3</td><td>Pedir los productos de VTA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: en &quot;Datos de la venta&quot;, Ganancia $ 124,00, Pérdida $ 0,00, Pérdida por anulación $ 100,00 y Fecha de anulación 28/10/2026 10:00, junto a la razón y las notas. Paso 3: Ganancia $ 158,40 y Pérdida $ 0,00, sin &quot;Pérdida por anulación&quot; ni &quot;Fecha de anulación&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1971 — La fecha de finalización en los productos de una reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1971)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La fecha de finalización en los productos de una reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, solo en una reserva confirmada o anulada, la ventana &quot;Ver productos&quot; muestre la fecha de finalización.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-124; RF-15; D-404, D-1054, D-1055</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: jueves 05/11/2026 12:00 (dentro de las 48 horas de las reservas pendientes, D-945). Hay una sesión iniciada con Ana López, salvo que el caso diga otra cosa.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen los usuarios Ana López (empleado, con el permiso de ver las ventas) y &quot;cajero&quot; (sin ese permiso); los productos TOR001 (Tornillo 6 mm, precio de venta 224,00, con el descuento por plazo &quot;Primavera&quot; del 20 %, del 21/09 al 20/12) y CEM001F (Bolsa de cemento 25 kg - a granel, 89,60 el kg); los clientes Juan Pérez, María Gómez, Luis Acosta (dado de baja) y Pedro Díaz (sin reservas). Reservas, con sus items copiados del producto al reservar: RVA-00000001 (04/11/2026 10:00, Juan Pérez, pendiente: 2 unidades de TOR001 con &quot;Primavera&quot;; subtotal 448,00, descuentos 89,60, total 358,40); RVA-00000002 (04/11/2026 18:30, María Gómez, confirmada el 04/11/2026 a las 19:00: 2,5 kg de CEM001F sin descuento; subtotal 224,00, descuentos 0,00, total 224,00); RVA-00000003 (05/11/2026 09:15, Juan Pérez, anulada el 05/11/2026 a las 10:00: 1 unidad de TOR001 con &quot;Primavera&quot;; subtotal 224,00, descuentos 44,80, total 179,20); RVA-00000004 (05/11/2026 11:00, Luis Acosta, pendiente: 1 unidad de TOR001 con &quot;Primavera&quot; y 1 kg de CEM001F sin descuento; subtotal 313,60, descuentos 44,80, total 268,80).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir los productos de RVA-00000002.</td></tr><tr><td>2</td><td>Pedir los productos de RVA-00000003.</td></tr><tr><td>3</td><td>Pedir los productos de RVA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: en &quot;Datos de la reserva&quot;, la fecha y hora 04/11/2026 18:30 y la Fecha de finalización 04/11/2026 19:00. Paso 2: la Fecha de finalización 05/11/2026 10:00. Paso 3 (pendiente): sin &quot;Fecha de finalización&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2271 — El registro de una venta en menos de 5 segundos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2271)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El registro de una venta en menos de 5 segundos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con la base cargada, el registro de una venta responda en menos de 5 segundos (RNF-12).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Rendimiento (integración: vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-12; CU-76; D-1297 (en docs/general/pruebas/PRUEBAS_general.md)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El volumen de D-1297, cargado con las operaciones del sistema antes de medir: 1000 productos empaquetados (REN0001 a REN1000, &quot;Caja de tornillos 6x40 n.º 1&quot; a &quot;n.º 1000&quot;, precio de compra 100,00 más su número, stock 1000), 500 ventas en los dos meses terminados, 200 clientes, 100 proveedores (Distribuidora Pérez S.R.L., ventas@perez.com.ar, con un catálogo de los 1000 productos a 90,00), 1000 logs (el alta de cada producto) y 100 usuarios activos (la gerente Gabriela Gómez y 99 empleados), más la cuenta pendiente de María Gómez. Una sesión de la gerente. Los correos quedan en memoria; las tareas se ejecutan en el momento; los archivos van a una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">2 REN0001 (precio de venta 226,24), en efectivo.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En &quot;Registrar venta&quot;, agregar 2 REN0001 y confirmar en efectivo: el comprobante y la casilla del cobro.</td></tr><tr><td>2</td><td>Tocar &quot;Confirmar cobro&quot; y medir el tiempo hasta la respuesta, con lo que dispara (correos, anuncios y tareas).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: menos de 5 segundos. Queda registrada VTA-00000501, Exitosa, por 452,48, y la pantalla se recarga.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2292 — Volver a la carga con un producto en varios items

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2292)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Volver a la carga con un producto en varios items</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al rechazarse el pago, la carga se rearme desde los items de la orden con un renglón por producto cargado, aunque la venta lo haya separado en varios items.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, pasarela simulada y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-377, D-1311</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-742: TOR001 (224,00, stock 40) con &quot;Primavera&quot; (20 %); CEM001F (89,60 el kg, 50 kg); y LAT001 (224,00, stock 16) con &quot;Liquidación látex&quot; (30 %, 5 días), con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar 10 unidades de LAT001 y 2 de TOR001, elegir Mercado Pago y confirmar la venta.</td></tr><tr><td>2</td><td>Tocar Simular pago rechazado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: la ventana vuelve a la carga con lo cargado LAT001 10 y TOR001 2, en ese orden, y los renglones LAT001 6 con 30 %, LAT001 4 sin descuento y TOR001 2 con 20 %; Mercado Pago y el aviso El pago fue rechazado. Reintente o elija otro método de pago. No se registra ninguna venta y el stock no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2"></td></tr>
</table>

#### CP-2293 — La aprobación rechazada por falta de stock

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2293)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La aprobación rechazada por falta de stock</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si al aprobarse el pago falta el stock de un lote, la pantalla y el webhook lo traten como una falla: se anuncia como no realizado y la orden sigue pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, webhook, pasarela simulada y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-382, D-1307</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 23:58. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">LAT001 (224,00) con stock 20 y &quot;Liquidación látex&quot; (30 %, 5 días), con el lote C de 4 que vence el 27/10/2026, el A de 6 que vence el 30/10/2026 y el B de 10 que vence el 06/12/2026.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 23:58, cargar 4 unidades de LAT001, elegir Mercado Pago y confirmar la venta.</td></tr><tr><td>2</td><td>El 28/10/2026 a las 00:00, quitar los lotes vencidos (la tarea diaria).</td></tr><tr><td>3</td><td>A las 00:01, tocar Simular pago aprobado y pedir la pantalla de ventas.</td></tr><tr><td>4</td><td>Enviar al webhook el aviso firmado del pago aprobado de la orden.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 3: la página se recarga y la lista muestra &quot;No hay stock suficiente para registrar la venta. LAT001: el lote del 27/10/2026 tiene 0.&quot;; se anuncia &quot;Registro de venta&quot; como no realizado. Paso 4: el webhook responde 500 y se anuncia otra vez como no realizado. En los dos, no se registra ninguna venta, la orden sigue pendiente y LAT001 sigue con 16.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2"></td></tr>
</table>

### 25. Mercado Pago real en pantalla (D-1316 a D-1329)

#### CP-2308 — La ventana del cobro con el QR de Mercado Pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2308)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana del cobro con el QR de Mercado Pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con la orden creada en Mercado Pago, la ventana muestre el QR real en lugar del recuadro simulado, con los botones de la simulación solo si la pasarela simulada está activa; y que sin token siga el recuadro.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla, modelos y conexión con Mercado Pago simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 secuencia alternativa 6; RNF-17; D-1320, D-376</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada (`PASARELA_SIMULADA` verdadero), la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-742: TOR001 (224,00, stock 40) con Primavera (20 %). Se cargaron 2 unidades de TOR001 (total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot;. Mercado Pago responde a la creación de la orden con ORD01JV3AW3NFSTSTB669F41NACDX y el texto del QR de CP-2296.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la venta.</td></tr><tr><td>2</td><td>Con `PASARELA_SIMULADA` falso, volver a cargar 2 unidades de TOR001 y confirmar la venta con Mercado Pago.</td></tr><tr><td>3</td><td>Sin `MERCADOPAGO_ACCESS_TOKEN` (vacío), volver a cargarlas y confirmar con Mercado Pago.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se crea la orden pendiente en Mercado Pago; la ventana muestra el QR como imagen SVG (dibujada a partir del texto del QR), con $ 358,40 y Vence a las 10:35; no aparece el recuadro &quot;QR simulado&quot;; Esperando el pago…, &quot;Simular pago aprobado&quot;, &quot;Simular pago rechazado&quot; y &quot;Cancelar el cobro&quot;; la consulta cada 3 segundos. Paso 2: el QR y &quot;Cancelar el cobro&quot;, sin los botones de la simulación. Paso 3: no se hace ningún pedido a Mercado Pago y la ventana muestra el recuadro &quot;QR simulado&quot;, como en CP-742.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2309 — Mercado Pago falla al crear la orden, en pantalla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2309)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Mercado Pago falla al crear la orden, en pantalla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si Mercado Pago no crea la orden, la venta vuelva a la carga y la reserva a la ventana de la confirmación, con el aviso, y que sus unidades queden libres.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas, modelos y conexión con Mercado Pago simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1319</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada (`PASARELA_SIMULADA` verdadero), la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones. No hay ventas registradas. Para el paso 2, los datos y la fecha de CP-1000 (10/11/2026, 10:00).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-742: TOR001 (224,00, stock 40) con Primavera (20 %). Se cargaron 2 unidades de TOR001 (total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot;. Mercado Pago no responde. Para el paso 2, los datos de CP-1000.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la venta.</td></tr><tr><td>2</td><td>En la ventana de RVA-00000001, tocar Aceptar con Mercado Pago.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana vuelve a la carga con TOR001 (2), Mercado Pago, el comentario y el aviso &quot;No se pudo generar el cobro con Mercado Pago. Intente nuevamente o elija otro método de pago.&quot;; la orden queda &quot;Cancelada&quot; y TOR001, con 40 y sin unidades en cobro. Paso 2: vuelve a la ventana de la confirmación de RVA-00000001 con el mismo aviso; la orden queda &quot;Cancelada&quot; y la reserva sigue &quot;Pendiente&quot;. No se registra ninguna venta y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2310 — La consulta cada 3 segundos le pregunta a Mercado Pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2310)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La consulta cada 3 segundos le pregunta a Mercado Pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la consulta del estado de la ventana le pregunte a Mercado Pago y registre la venta en cuanto Mercado Pago dice que está pagada, sin esperar el aviso del webhook.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, modelos y conexión con Mercado Pago simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 secuencia alternativa 6; RNF-17; D-1321, D-377</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada (`PASARELA_SIMULADA` verdadero), la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-742: TOR001 (224,00, stock 40) con Primavera (20 %). Se cargaron 2 unidades de TOR001 (total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot; y se confirmó: la orden se creó en Mercado Pago con ORD01JV3AW3NFSTSTB669F41NACDX.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar el estado: Mercado Pago responde que espera el pago (&quot;created&quot;).</td></tr><tr><td>2</td><td>A las 10:32, consultar el estado: Mercado Pago responde que está pagada (&quot;processed&quot;, &quot;accredited&quot;), con la referencia de la orden y el monto de su total.</td></tr><tr><td>3</td><td>Pedir la pantalla de ventas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana no cambia; no se registra nada. Paso 2: se registra VTA-00000001 con Mercado Pago; TOR001 queda con 38; se anuncia &quot;Registro de venta&quot; realizado, a nombre de Ana López; la respuesta le pide a la página que se recargue. Paso 3: arriba de la lista, &quot;Venta VTA-00000001 registrada con éxito.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2311 — El webhook con el aviso de Mercado Pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2311)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El webhook con el aviso de Mercado Pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el webhook tome del aviso de Mercado Pago solo el identificador de la orden, la revise preguntándole a Mercado Pago y responda 200; también con un identificador desconocido o sin token.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, modelos y conexión con Mercado Pago simulada), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 secuencia alternativa 6; RNF-17; D-1322, D-1321</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada (`PASARELA_SIMULADA` verdadero), la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ana López confirmó a las 10:30 dos ventas de 2 unidades de TOR001 con Mercado Pago: la orden A (ORD01JV3AW3NFSTSTB669F41NACDX) y la orden B (ORD01JV3AW3NFSTSTB669F41NACDY). Cuando se le pregunta, Mercado Pago responde que las dos están pagadas, cada una con su referencia y su monto.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar el aviso de Mercado Pago (sin `X-Firma`), a `/ventas/pasarela/aviso/?data.id=ORD01JV3AW3NFSTSTB669F41NACDX&amp;type=order`, con el cuerpo de ejemplo de la documentación de Mercado Pago (&quot;action&quot;: &quot;order.processed&quot;).</td></tr><tr><td>2</td><td>Enviar el aviso de Mercado Pago de B con el identificador y el tipo solo en el cuerpo (&quot;type&quot;: &quot;order&quot;, &quot;data&quot;: {&quot;id&quot;: &quot;ORD01JV3AW3NFSTSTB669F41NACDY&quot;}), sin datos en la dirección.</td></tr><tr><td>3</td><td>Enviar el aviso de Mercado Pago con el identificador &quot;ORD01JV3AW3NFSTSTB669F41NOEXI&quot;, que no es de ninguna orden.</td></tr><tr><td>4</td><td>Sin `MERCADOPAGO_ACCESS_TOKEN` (vacío), enviar otra vez el aviso del paso 1.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se le pregunta a Mercado Pago por ORD01JV3AW3NFSTSTB669F41NACDX; A queda &quot;Aprobada&quot; con VTA-00000001; responde 200; se anuncia &quot;Registro de venta&quot;. Paso 2: B queda &quot;Aprobada&quot; con VTA-00000002; responde 200. Paso 3: responde 200, no cambia nada y queda en el log. Paso 4: responde 200, no se hace ningún pedido a Mercado Pago, no cambia nada y queda en el log. Ningún aviso pide sesión ni el token CSRF.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2312 — El webhook no le cree al aviso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2312)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El webhook no le cree al aviso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un aviso de Mercado Pago que dice que la orden está pagada no registre nada si Mercado Pago, al preguntarle, responde que sigue esperando el pago.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, modelos y conexión con Mercado Pago simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">R-02; D-1322, D-1321</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada (`PASARELA_SIMULADA` verdadero), la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-742: TOR001 (224,00, stock 40) con Primavera (20 %). Se cargaron 2 unidades de TOR001 (total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot; y se confirmó: la orden se creó en Mercado Pago con ORD01JV3AW3NFSTSTB669F41NACDX. Cuando se le pregunta, Mercado Pago responde que espera el pago (&quot;created&quot;).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar el aviso de Mercado Pago (sin `X-Firma`), a `/ventas/pasarela/aviso/?data.id=ORD01JV3AW3NFSTSTB669F41NACDX&amp;type=order`, con el cuerpo de ejemplo de la documentación de Mercado Pago (&quot;action&quot;: &quot;order.processed&quot;), que dice que la orden está pagada.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se le pregunta a Mercado Pago por ORD01JV3AW3NFSTSTB669F41NACDX; responde 200; la orden sigue &quot;Pendiente&quot;, TOR001 con 40, no se registra ninguna venta y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2313 — El webhook sin firma ni datos de Mercado Pago, y la falla inesperada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2313)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El webhook sin firma ni datos de Mercado Pago, y la falla inesperada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un aviso sin `X-Firma` y sin los datos de Mercado Pago se rechace como un aviso sin firma, y que una falla inesperada al revisar responda 500 para que Mercado Pago reintente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, modelos y conexión con Mercado Pago simulada), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">R-02; D-1322, D-378</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada (`PASARELA_SIMULADA` verdadero), la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-742: TOR001 (224,00, stock 40) con Primavera (20 %). Se cargaron 2 unidades de TOR001 (total 358,40), se eligió Mercado Pago con el comentario &quot;Retira en mostrador&quot; y se confirmó: la orden se creó en Mercado Pago con ORD01JV3AW3NFSTSTB669F41NACDX. Cuando se le pregunta, Mercado Pago responde que está pagada (&quot;processed&quot;, &quot;accredited&quot;), con la referencia de la orden y el monto de su total.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar un aviso sin `X-Firma`, con el cuerpo {&quot;orden&quot;: la clave de la orden, &quot;estado&quot;: &quot;aprobado&quot;}.</td></tr><tr><td>2</td><td>Enviar un aviso sin `X-Firma`, con `data.id` pero sin el tipo &quot;order&quot;.</td></tr><tr><td>3</td><td>Enviar el aviso de Mercado Pago (sin `X-Firma`), a `/ventas/pasarela/aviso/?data.id=ORD01JV3AW3NFSTSTB669F41NACDX&amp;type=order`, con el cuerpo de ejemplo de la documentación de Mercado Pago (&quot;action&quot;: &quot;order.processed&quot;), con una falla inesperada al registrar la venta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: responden 403 y quedan en el log como avisos rechazados, sin preguntarle nada a Mercado Pago. Paso 3: responde 500 y se anuncia &quot;Registro de venta&quot; como no realizado. En los tres, la orden sigue &quot;Pendiente&quot;, TOR001 con 40 y no se registra ninguna venta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2314 — Cancelar el cobro con Mercado Pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2314)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar el cobro con Mercado Pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Cancelar el cobro&quot; primero cancele la orden en Mercado Pago y que, si el cliente está pagando, la orden ya se pagó o Mercado Pago no responde, actúe según cada caso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla, modelos y conexión con Mercado Pago simulada), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 secuencia alternativa 6; D-1323, D-377</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada (`PASARELA_SIMULADA` verdadero), la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ana López confirmó a las 10:30 cuatro ventas de 2 unidades de TOR001 con Mercado Pago, cada una en su ventana: A (ORD01JV3AW3NFSTSTB669F41NACDX), B (ORD01JV3AW3NFSTSTB669F41NACDY), C (ORD01JV3AW3NFSTSTB669F41NACDZ) y D (ORD01JV3AW3NFSTSTB669F41NACEA).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la ventana de A, tocar &quot;Cancelar el cobro&quot;: Mercado Pago la cancela.</td></tr><tr><td>2</td><td>En la de B: Mercado Pago responde 409 con &quot;instore_order_locked_error&quot;.</td></tr><tr><td>3</td><td>En la de C: Mercado Pago responde que ya no se puede cancelar y, al preguntarle, que está pagada (&quot;processed&quot;, &quot;accredited&quot;), con la referencia de la orden y el monto de su total.</td></tr><tr><td>4</td><td>En la de D: Mercado Pago no responde.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide la cancelación en Mercado Pago (`POST /v1/orders/ORD01JV3AW3NFSTSTB669F41NACDX/cancel`); A queda &quot;Cancelada&quot; y la ventana vuelve a la carga con TOR001 (2), sin aviso. Paso 2: B sigue &quot;Pendiente&quot; y la ventana sigue en el cobro con &quot;El cliente está pagando. Espere el resultado.&quot;. Paso 3: C queda &quot;Aprobada&quot; con su venta, se anuncia &quot;Registro de venta&quot; y la respuesta le pide a la página que se recargue. Paso 4: D sigue &quot;Pendiente&quot; y la ventana sigue en el cobro con &quot;No se pudo comunicar con Mercado Pago. Intente nuevamente.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2315 — Los botones de la simulación con Mercado Pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2315)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los botones de la simulación con Mercado Pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los botones de la simulación primero cancelen la orden en Mercado Pago y después simulen el resultado, y que no simulen nada si el cliente está pagando o Mercado Pago no responde.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla, modelos y conexión con Mercado Pago simulada), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1323, D-379</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada (`PASARELA_SIMULADA` verdadero), la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones. No hay ventas registradas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ana López confirmó a las 10:30 cuatro ventas de 2 unidades de TOR001 con Mercado Pago, cada una en su ventana: A (ORD01JV3AW3NFSTSTB669F41NACDX), B (ORD01JV3AW3NFSTSTB669F41NACDY), C (ORD01JV3AW3NFSTSTB669F41NACDZ) y D (ORD01JV3AW3NFSTSTB669F41NACEA).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la ventana de A, tocar &quot;Simular pago aprobado&quot;: Mercado Pago la cancela.</td></tr><tr><td>2</td><td>En la de B, tocar &quot;Simular pago rechazado&quot;: Mercado Pago la cancela.</td></tr><tr><td>3</td><td>En la de C, tocar &quot;Simular pago aprobado&quot;: Mercado Pago responde 409 con &quot;instore_order_locked_error&quot;.</td></tr><tr><td>4</td><td>En la de D, tocar &quot;Simular pago rechazado&quot;: Mercado Pago no responde.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide la cancelación de A en Mercado Pago; A queda &quot;Aprobada&quot; con VTA-00000001, TOR001 baja 2, se anuncia &quot;Registro de venta&quot; y la página se recarga, como en CP-746. Paso 2: se pide la cancelación de B; B queda &quot;Rechazada&quot; y la ventana vuelve a la carga con &quot;El pago fue rechazado. Reintente o elija otro método de pago.&quot;. Paso 3: C sigue &quot;Pendiente&quot;, la ventana sigue en el cobro con &quot;El cliente está pagando. Espere el resultado.&quot; y no se registra nada. Paso 4: D sigue &quot;Pendiente&quot; y la ventana sigue en el cobro con &quot;No se pudo comunicar con Mercado Pago. Intente nuevamente.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2316 — El cobro de una reserva con Mercado Pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2316)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El cobro de una reserva con Mercado Pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que en la ventana del cobro de una reserva la consulta le pregunte a Mercado Pago, y que cancelar y simular primero cancelen la orden allá.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas, modelos y conexión con Mercado Pago simulada), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 secuencia alternativa 6 y excepción 6; D-1320, D-1321, D-1323, D-524</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026, 10:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-1000. A las 10:00 Ana López tocó Aceptar con Mercado Pago en RVA-00000001 y en RVA-00000003: sus órdenes se crearon en Mercado Pago con ORD01JV3AW3NFSTSTB669F41NACDX y ORD01JV3AW3NFSTSTB669F41NACDY.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la ventana del cobro de RVA-00000001.</td></tr><tr><td>2</td><td>Consultar el estado de la orden de RVA-00000001: Mercado Pago responde que está pagada (&quot;processed&quot;, &quot;accredited&quot;), con la referencia de la orden y el monto de su total.</td></tr><tr><td>3</td><td>En la ventana de RVA-00000003, tocar &quot;Cancelar el cobro&quot;: Mercado Pago responde 409 con &quot;instore_order_locked_error&quot;.</td></tr><tr><td>4</td><td>En la de RVA-00000003, tocar &quot;Simular pago rechazado&quot;: Mercado Pago la cancela.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el QR como imagen SVG, sin el recuadro &quot;QR simulado&quot;, con $ 3.584,00 y Vence a las 10:05, y los botones. Paso 2: se registra VTA-00000001, RVA-00000001 queda &quot;Confirmada&quot;, se anuncia &quot;Confirmación de reserva&quot; y la respuesta pide recargar la página. Paso 3: la orden de RVA-00000003 sigue &quot;Pendiente&quot; y la ventana muestra &quot;El cliente está pagando. Espere el resultado.&quot;. Paso 4: se pide la cancelación en Mercado Pago; la orden queda &quot;Rechazada&quot; y vuelve a la ventana de la confirmación con &quot;El pago fue rechazado. Reintente o elija otro método de pago.&quot;; RVA-00000003 sigue &quot;Pendiente&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2317 — Volver a abrir el cobro de una reserva muestra el mismo QR

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2317)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Volver a abrir el cobro de una reserva muestra el mismo QR</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al volver a abrir la ventana del cobro de una reserva con su orden pendiente, se dibuje el mismo QR guardado, sin crear otra orden en Mercado Pago.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas, modelos y conexión con Mercado Pago simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1318, D-523</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026, 10:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-1000. Mercado Pago responde a la creación de la orden con ORD01JV3AW3NFSTSTB669F41NACDX y el texto del QR de CP-2296.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:00, en la ventana de RVA-00000001, tocar Aceptar con Mercado Pago.</td></tr><tr><td>2</td><td>Cerrar la ventana y, a las 10:02, tocar Confirmar en RVA-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se crea la orden en Mercado Pago (un pedido) y la ventana muestra el QR. Paso 2: se abre la ventana del cobro de la misma orden, con el mismo QR (dibujado del texto guardado) y Vence a las 10:05; no se hace ningún pedido de creación a Mercado Pago y no se crea otra orden.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2318 — El pago sin registrar con la ventana abierta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2318)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pago sin registrar con la ventana abierta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si Mercado Pago confirma el pago y la venta no se puede registrar, el cajero con la ventana abierta vea el aviso y vuelva a la carga (o a la confirmación de la reserva).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas, modelos y conexión con Mercado Pago simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1325</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 23:58. Hay una sesión iniciada con Ana López (empleada). La pasarela es la simulada y el plazo del cobro es de 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones. Para el paso 3, los datos y la fecha de CP-1000.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-2293: LAT001 (224,00) con stock 20 y &quot;Liquidación látex&quot; (30 %, 5 días), con el lote C de 4 que vence el 27/10/2026, el A de 6 que vence el 30/10/2026 y el B de 10 que vence el 06/12/2026.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 23:58, cargar 4 unidades de LAT001, elegir Mercado Pago y confirmar la venta (la orden se crea en Mercado Pago con ORD01JV3AW3NFSTSTB669F41NACDX).</td></tr><tr><td>2</td><td>El 28/10/2026 a las 00:00, quitar los lotes vencidos; a las 00:01, consultar el estado: Mercado Pago responde que está pagada (&quot;processed&quot;, &quot;accredited&quot;), con la referencia de la orden y el monto de su total.</td></tr><tr><td>3</td><td>Con los datos de CP-1000, tocar Aceptar con Mercado Pago en RVA-00000002 (orden ORD01JV3AW3NFSTSTB669F41NACDY); quitar las 10 unidades del lote del 12/11 directamente en la base; consultar el estado: Mercado Pago responde que está pagada (&quot;processed&quot;, &quot;accredited&quot;), con la referencia de la orden y el monto de su total.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: la orden queda &quot;Sin registrar&quot;, no se registra ninguna venta y LAT001 sigue con 16; se anuncia &quot;Pago sin registrar&quot;; la ventana vuelve a la carga con LAT001 (4), Mercado Pago y el aviso &quot;El pago se aprobó en Mercado Pago, pero no se pudo registrar la venta: No hay stock suficiente para registrar la venta. LAT001: el lote del 27/10/2026 tiene 0. Avise al gerente.&quot;. Paso 3: la orden queda &quot;Sin registrar&quot;, RVA-00000002 sigue &quot;Pendiente&quot; y la ventana vuelve a la confirmación de RVA-00000002 con el aviso que empieza con &quot;El pago se aprobó en Mercado Pago, pero no se pudo registrar la venta:&quot; y termina con &quot;Avise al gerente.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2321 — Recorrido completo del registro de una venta con Mercado Pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2321)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo del registro de una venta con Mercado Pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el registro de una venta cobrada con Mercado Pago de principio a fin: la carga, la orden creada en Mercado Pago con su QR, el aviso del pago, la venta, el stock, el mensaje, el anuncio y el log.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos de ventas, descuentos, inventario y auditoría, conexión con Mercado Pago simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-76 secuencia alternativa 6; RF-12, RNF-17; D-1316, D-1319, D-1320, D-1321, D-1322, D-1307</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026, 10:30. Hay una sesión iniciada con Ana López (empleada; puede registrar ventas). La pasarela es la simulada y el plazo del cobro es de 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago. Hay un oyente de prueba en el anuncio de operaciones; la reposición automática es la real.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-1703: TOR001 (compra 100,00, venta 224,00, stock 40) con Primavera (20 %); LAT001 (compra 100,00, venta 224,00, stock 16) con Liquidación látex (30 %, 5 días) y los lotes A de 6 (30/10/2026) y B de 10 (06/12/2026). Mercado Pago responde a la creación de la orden con ORD01JV3AW3NFSTSTB669F41NACDX y el texto del QR de CP-2296. No hay reservas.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la pantalla de ventas, tocar &quot;Registrar venta&quot;.</td></tr><tr><td>2</td><td>Agregar TOR001 con 2 y LAT001 con 8.</td></tr><tr><td>3</td><td>Elegir Mercado Pago y tocar &quot;Confirmar&quot;.</td></tr><tr><td>4</td><td>Llega el aviso de Mercado Pago (sin `X-Firma`), a `/ventas/pasarela/aviso/?data.id=ORD01JV3AW3NFSTSTB669F41NACDX&amp;type=order`, con el cuerpo de ejemplo de la documentación de Mercado Pago (&quot;action&quot;: &quot;order.processed&quot;); Mercado Pago, al preguntarle, responde que está pagada (&quot;processed&quot;, &quot;accredited&quot;), con la referencia de la orden y el monto de su total.</td></tr><tr><td>5</td><td>Consultar el estado y pedir la pantalla de ventas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: el comprobante de CP-1703 (total $ 1.747,20). Paso 3: se crea la orden pendiente en Mercado Pago con `total_amount` &quot;1747.20&quot;; la ventana muestra el QR, $ 1.747,20 y Vence a las 10:35; TOR001 sigue con 40 y LAT001 con 16. Paso 4: el webhook responde 200; se registra VTA-00000001, &quot;Exitosa&quot;, con Mercado Pago, por Ana López, total 1747,20; TOR001 queda con 38 y LAT001 con 8 (el lote A se termina y el B queda con 8); la ganancia es 747,20; se anuncia &quot;Registro de venta&quot; realizado, con el detalle Total $ 1.747,20 con Mercado Pago, y queda su log. Paso 5: la consulta pide recargar y la lista muestra &quot;Venta VTA-00000001 registrada con éxito.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2322 — Recorrido completo de la confirmación de una reserva con Mercado Pago

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2322)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de la confirmación de una reserva con Mercado Pago</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la confirmación de una reserva cobrada con Mercado Pago de principio a fin: la orden creada en Mercado Pago con su QR, la consulta que encuentra el pago, la venta, la reserva confirmada, el stock, el mensaje y el anuncio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, plantillas, modelos de ventas e inventario, conexión con Mercado Pago simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-80 secuencia alternativa 6; RNF-09, RNF-17; D-1316, D-1319, D-1320, D-1321, D-1307</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Ana López (empleada; puede ver las ventas y gestionar las reservas). Fecha de referencia: martes 10/11/2026, 10:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación. La pasarela es la simulada, la clave secreta del webhook está configurada y el plazo del cobro es de 5 minutos. `MERCADOPAGO_ACCESS_TOKEN` configurado con un token de prueba y `MERCADOPAGO_CAJA` con GAMA001CAJA1. Las respuestas de Mercado Pago se simulan (D-1328): ninguna prueba se conecta a Mercado Pago.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-1000. Mercado Pago responde a la creación de la orden con ORD01JV3AW3NFSTSTB669F41NACDX y el texto del QR de CP-2296.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la pestaña de reservas, tocar Confirmar en RVA-00000001.</td></tr><tr><td>2</td><td>Elegir Mercado Pago y tocar Aceptar.</td></tr><tr><td>3</td><td>A las 10:02, consultar el estado: Mercado Pago responde que está pagada (&quot;processed&quot;, &quot;accredited&quot;), con la referencia de la orden y el monto de su total.</td></tr><tr><td>4</td><td>Pedir la pantalla de ventas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana de la confirmación de RVA-00000001. Paso 2: se crea la orden pendiente en Mercado Pago con `total_amount` &quot;3584.00&quot;; la ventana muestra el QR, $ 3.584,00 y Vence a las 10:05; TOR001 sigue con 30. Paso 3: se registra VTA-00000001 con Mercado Pago; RVA-00000001 queda &quot;Confirmada&quot;; TOR001 queda con 28; se anuncia &quot;Confirmación de reserva&quot; con el detalle &quot;RVA-00000001 (venta VTA-00000001)&quot;; la respuesta pide recargar. Paso 4: arriba de la lista, &quot;Reserva RVA-00000001 confirmada: venta VTA-00000001 registrada con éxito.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3.2 Clasificación de los casos por sección

| Sección | Casos de prueba |
|---|---|
| 1. Acceso a la pantalla | CP-657, CP-658, CP-659 |
| 2. Pestañas y barra superior | CP-660 |
| 3. Lista de ventas | CP-662, CP-663, CP-664, CP-665 |
| 4. Filtros y búsqueda | CP-666, CP-667, CP-668, CP-669, CP-670, CP-671, CP-672 |
| 5. Ver productos de una venta | CP-674, CP-675, CP-676, CP-677 |
| 6. Historial de descuentos | CP-678, CP-679, CP-680, CP-681 |
| 7. Registrar una venta | CP-689, CP-690, CP-691, CP-692, CP-693, CP-694, CP-695, CP-696, CP-697, CP-698, CP-699, CP-700, CP-701, CP-702, CP-703, CP-704, CP-705, CP-706, CP-707, CP-708, CP-709, CP-711, CP-712, CP-772, CP-773, CP-774 |
| 8. Cobro con Mercado Pago | CP-742, CP-744, CP-745, CP-746, CP-747, CP-748, CP-749, CP-750, CP-751, CP-752, CP-753, CP-754, CP-755, CP-756, CP-757, CP-758 |
| 9. Anular una venta | CP-761, CP-762, CP-763, CP-764, CP-765, CP-766, CP-767, CP-768, CP-769, CP-770, CP-771, CP-776 |
| 10. Pestaña de reservas | CP-661, CP-778, CP-779, CP-780, CP-781, CP-782, CP-783, CP-784, CP-785, CP-786, CP-791 |
| 11. Ver productos de una reserva | CP-787, CP-788, CP-789, CP-790 |
| 12. Cancelar una reserva | CP-798, CP-799, CP-800, CP-801, CP-802, CP-803, CP-804 |
| 13. Datos enviados controlados con formularios | CP-938, CP-939, CP-940, CP-942 |
| 14. El correo de la cancelación de una reserva | CP-959 |
| 15. Confirmar una reserva | CP-974, CP-975, CP-976, CP-977, CP-978, CP-979, CP-980, CP-988 |
| 16. Confirmar una reserva con Mercado Pago | CP-1000, CP-1001, CP-1002, CP-1003, CP-1004, CP-1005, CP-1006 |
| 17. Los números fuera de rango | CP-1311 |
| 18. El recorrido completo de una reserva | CP-1629 |
| 19. Las reservas vencidas en la pestaña | CP-1695, CP-1696 |
| 20. Recorrido completo de los casos de uso | CP-1703, CP-1704 |
| 21. La anulación en pantalla | CP-1969, CP-1970 |
| 22. La fecha de finalización de la reserva en pantalla | CP-1971 |
| 23. El rendimiento del registro (D-1297) | CP-2271 |
| 24. La orden de pago pasiva en pantalla | CP-2292, CP-2293 |
| 25. Mercado Pago real en pantalla | CP-2308 a CP-2318, CP-2321, CP-2322 |

---

## 4. Trazabilidad

### 4.1 Elemento de la documentación → casos

| Elemento | Casos de prueba |
|---|---|
| CU-76 | CP-689, CP-690, CP-691, CP-692, CP-693, CP-694, CP-695, CP-696, CP-698, CP-699, CP-700, CP-701, CP-702, CP-703, CP-704, CP-707, CP-709, CP-711, CP-742, CP-746, CP-748, CP-749, CP-750, CP-772, CP-773, CP-774, CP-942, CP-1311, CP-1703, CP-2308, CP-2309, CP-2310, CP-2311, CP-2312, CP-2313, CP-2314, CP-2315, CP-2318, CP-2321 |
| CU-77 | CP-761, CP-762, CP-763, CP-764, CP-765, CP-766, CP-767, CP-768, CP-770, CP-771, CP-776, CP-1704 |
| CU-78 | CP-662, CP-663, CP-674, CP-675, CP-676, CP-677 |
| CU-79 | CP-1629 |
| CU-80 | CP-781, CP-974, CP-975, CP-976, CP-977, CP-978, CP-1000, CP-1001, CP-1002, CP-1003, CP-1629, CP-1696, CP-2309, CP-2316, CP-2317, CP-2318, CP-2322 |
| CU-81 | CP-781, CP-798, CP-799, CP-800, CP-801, CP-802, CP-803, CP-959, CP-1696 |
| CU-82 | CP-657, CP-658, CP-664, CP-665, CP-666, CP-671 |
| CU-83 | CP-667 |
| CU-84 | CP-668 |
| CU-85 | CP-669 |
| CU-86 | CP-657, CP-658, CP-664, CP-665, CP-670, CP-671 |
| CU-87 | CP-1629 |
| CU-100 | CP-678 |
| CU-109 | CP-1629 |
| CU-112 | CP-1629 |
| CU-113 | CP-1629 |
| CU-122 | CP-778, CP-779, CP-783, CP-785, CP-786, CP-940, CP-1695 |
| CU-123 | CP-784, CP-785 |
| CU-124 | CP-787, CP-788, CP-789, CP-790 |
| CU-125 | CP-782, CP-785, CP-786 |
| CO-87 | CP-762, CP-763, CP-768 |
| CO-88 | CP-764, CP-765, CP-766, CP-767, CP-768, CP-776 |
| CO-90 | CP-974 |
| CO-91 | CP-975 |
| CO-92 | CP-976 |
| CO-93 | CP-798, CP-799, CP-803 |
| CO-94 | CP-800, CP-801, CP-802, CP-803 |
| RF-12 | CP-702, CP-746, CP-751 |
| RF-13 | CP-764, CP-765 |
| RF-14 | CP-693 |
| RF-15 | CP-657, CP-658, CP-660, CP-661, CP-662, CP-663, CP-666, CP-667, CP-668, CP-669, CP-670, CP-672, CP-674, CP-675, CP-778, CP-779, CP-780, CP-782, CP-783, CP-784, CP-787, CP-938, CP-939 |
| RF-20 | CP-658, CP-659, CP-791, CP-803 |
| RF-21 | CP-658, CP-659, CP-791, CP-803 |
| RNF-05 | CP-694 |
| RNF-09 | CP-1629 |
| RNF-17 | CP-745, CP-747, CP-748, CP-749, CP-752, CP-753, CP-754, CP-755 |
| R-02 | CP-752, CP-753, CP-755 |
| DSS | CP-742, CP-798 |
| DSD | CP-763, CP-799, CP-800 |
| D-298 | CP-678 |
| D-303 | CP-694 |
| D-308 | CP-704 |
| D-331 | CP-692, CP-695 |
| D-332 | CP-702 |
| D-334 | CP-703, CP-712 |
| D-347 | CP-776 |
| D-351 | CP-658, CP-659, CP-677, CP-681, CP-791 |
| D-352 | CP-660, CP-661 |
| D-353 | CP-660, CP-689 |
| D-354 | CP-662, CP-663, CP-664, CP-665 |
| D-355 | CP-674, CP-675, CP-676, CP-677 |
| D-356 | CP-666, CP-667, CP-668, CP-669, CP-670, CP-671, CP-672 |
| D-357 | CP-678, CP-679, CP-680, CP-681 |
| D-359 | CP-702, CP-706 |
| D-360 | CP-689, CP-690, CP-757 |
| D-361 | CP-691, CP-692, CP-693, CP-697, CP-708 |
| D-362 | CP-692, CP-693, CP-694, CP-695, CP-696, CP-697, CP-708, CP-709, CP-774, CP-1311 |
| D-363 | CP-698, CP-699, CP-700, CP-701, CP-705, CP-708 |
| D-364 | CP-702, CP-703, CP-704, CP-705, CP-706, CP-711, CP-712, CP-773 |
| D-365 | CP-707, CP-708, CP-774 |
| D-367 | CP-742 |
| D-368 | CP-746, CP-752 |
| D-370 | CP-748, CP-750, CP-752 |
| D-371 | CP-749 |
| D-376 | CP-691, CP-698, CP-742, CP-745, CP-772 |
| D-377 | CP-747, CP-748, CP-749, CP-750, CP-751 |
| D-378 | CP-747, CP-751, CP-752, CP-753, CP-754, CP-755 |
| D-379 | CP-744, CP-746, CP-755, CP-1005 |
| D-380 | CP-756, CP-757 |
| D-381 | CP-746, CP-752 |
| D-382 | CP-748, CP-758, CP-1006 |
| D-383 | CP-761, CP-765, CP-768 |
| D-384 | CP-761 |
| D-385 | CP-762, CP-763 |
| D-386 | CP-762 |
| D-387 | CP-764, CP-765, CP-766, CP-767, CP-769, CP-770, CP-776 |
| D-388 | CP-764, CP-765, CP-768 |
| D-389 | CP-764, CP-765, CP-766, CP-767, CP-769, CP-770, CP-771 |
| D-390 | CP-691, CP-699 |
| D-391 | CP-697, CP-705 |
| D-392 | CP-695, CP-698, CP-701, CP-704, CP-709, CP-712, CP-772, CP-773, CP-774 |
| D-393 | CP-691, CP-699 |
| D-394 | CP-693 |
| D-395 | CP-702 |
| D-396 | CP-762, CP-763, CP-764, CP-765, CP-766, CP-767, CP-768, CP-769, CP-770, CP-771, CP-776 |
| D-397 | CP-765, CP-770, CP-771 |
| D-399 | CP-788 |
| D-400 | CP-661, CP-791 |
| D-401 | CP-778, CP-779, CP-780 |
| D-402 | CP-781 |
| D-403 | CP-779, CP-782, CP-783, CP-784, CP-785, CP-786, CP-940 |
| D-404 | CP-787, CP-788, CP-789, CP-790, CP-791 |
| D-405 | CP-800, CP-801, CP-802 |
| D-406 | CP-781, CP-803 |
| D-407 | CP-781, CP-798, CP-799, CP-801, CP-1696 |
| D-408 | CP-798 |
| D-409 | CP-800, CP-801, CP-802, CP-803, CP-804 |
| D-483 | CP-938, CP-939 |
| D-484 | CP-939, CP-940 |
| D-485 | CP-696 |
| D-486 | CP-707, CP-942 |
| D-487 | CP-772 |
| D-488 | CP-705 |
| D-489 | CP-756 |
| D-490 | CP-748 |
| D-491 | CP-755 |
| D-499 | CP-800, CP-959 |
| D-506 | CP-977 |
| D-507 | CP-977, CP-1002 |
| D-508 | CP-988 |
| D-509 | CP-781, CP-803, CP-978, CP-1005 |
| D-510 | CP-974, CP-975, CP-976, CP-977, CP-980, CP-988 |
| D-511 | CP-976, CP-979, CP-988 |
| D-514 | CP-988 |
| D-516 | CP-1000 |
| D-517 | CP-988 |
| D-518 | CP-1004 |
| D-519 | CP-1001 |
| D-520 | CP-1002, CP-1003 |
| D-522 | CP-974, CP-1000, CP-1005 |
| D-523 | CP-1004, CP-1005 |
| D-524 | CP-756, CP-1001, CP-1002, CP-1003, CP-1005 |
| D-525 | CP-988, CP-1001, CP-1006 |
| D-703 | CP-697, CP-1311 |
| D-906 | CP-1629 |
| D-945 | CP-1696 |
| D-946 | CP-1695, CP-1696 |
| D-951 | CP-1703, CP-1704 |
| D-1055 | CP-764, CP-765, CP-1704, CP-1969, CP-1970, CP-1971 |
| RNF-12 | CP-2271 |
| D-1297 (en docs/general/pruebas/PRUEBAS_general.md) | CP-2271 |
| D-1303 (en PRUEBAS_ventas_modelos.md) | CP-742 |
| D-1304 (en PRUEBAS_ventas_modelos.md) | CP-1000 |
| D-1307 (en PRUEBAS_ventas_modelos.md) | CP-746, CP-2293 |
| D-1311 | CP-2292 |
| D-1312 | CP-2291 (en PRUEBAS_ventas_modelos.md) |
| D-1320 | CP-2308, CP-2316, CP-2321, CP-2322 |
| D-1322 | CP-2311, CP-2312, CP-2313, CP-2321 |
| D-1323 | CP-2314, CP-2315, CP-2316 |

---

## 5. Cambios a realizar en la documentación del TF

| Documento | Cambio | Decisión |
|---|---|---|
| CU-78 | Agregar que la consulta se abre desde &quot;Ver productos&quot; de la lista, en una ventana con los datos de la venta y su lista de productos. | D-355 |
| RF-15 | Agregar el historial de descuentos, que se consulta desde la pantalla de ventas, y la pestaña de reservas. | D-352, D-357 |
| RF-14 | Al escanear un producto fraccionado no se pide la cantidad aparte: se carga con la cantidad del campo, como cualquier producto, y escanear varias veces suma en el mismo renglón. | D-361 |
| CU-76 (secuencia alternativa 6), RNF-17 | El cobro con Mercado Pago muestra un QR, espera el aviso de la pasarela (webhook firmado) y consulta el estado cada 3 segundos; se puede cancelar. | D-376 a D-378 |
| CU-76 (pasos 9 y 10) | Para efectivo, la confirmación del cobro es una casilla que habilita el botón; para Mercado Pago, el QR. | D-363 |
| CU-77 (pasos 1 a 4) | La anulación se pide con el botón de la columna &quot;Acciones&quot; de la lista y se hace en una ventana con los datos de la venta, su lista de productos, la razón y las notas de la anulación; antes de anular se pide una confirmación. | D-384 a D-386, D-389, D-396 |
| DSD de CO-88 | Las notas de la anulación vacías no son un error: son opcionales, como dicen CU-77 y RF-13. | D-387 |
| CU-81 (pasos 1 a 3) | La cancelación se pide con el botón &quot;Cancelar reserva&quot; de la lista de reservas, solo en las pendientes, y se confirma en una ventana con los datos de la reserva y su lista de productos. | D-407, D-408 |
| CU-78, CU-124 | Una venta anulada muestra también la pérdida y la fecha de la anulación, y una reserva confirmada o anulada, su fecha de finalización. | D-1055 |
