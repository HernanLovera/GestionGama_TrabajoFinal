# Pruebas — Modelo del módulo de Clientes

| | |
|---|---|
| **Módulo** | Gestión de clientes (modelo) |
| **Alcance de esta versión** | Paso 1 del plan del módulo (D-422): el modelo de `Cliente`, con las reglas de sus datos, el DNI único, el alta, la modificación, las reservas pendientes y la baja lógica (CU-109 a CU-111, CO-123 a CO-127). Paso 4: la notificación de las promociones a los clientes, con el enlace de reserva (CU-112, RNF-06; D-454 a D-464). Cuándo la pide descuentos (D-455) está en el documento de descuentos. Paso 5: el alta de la reserva desde el enlace (CU-79, CU-113, RNF-09; D-479 a D-481); la página está en el documento de pantallas (D-465 a D-478). El DNI y el teléfono demasiado largos (D-678). |
| **Código de pruebas** | `apps/clientes/tests/test_models.py`, `apps/clientes/tests/conftest.py`; el paso 4, `apps/clientes/tests/test_notificacion_promociones.py` y, en descuentos, `apps/descuentos/tests/test_pedido_notificacion.py`; el paso 5, `apps/clientes/tests/test_alta_reserva.py` |
| **Documentos relacionados** | [PRUEBAS_ventas_modelos.md](../../Ventas/pruebas/PRUEBAS_ventas_modelos.md) (la tabla `Cliente`, D-314; las reservas) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-825 y D-422 en adelante). El estado se completa después de ejecutar la prueba.

---

## 1. Estrategia

- **Qué se prueba (paso 1).** Lo propio del modelo: las reglas de cada dato (D-424 a D-427), el DNI único (D-428), el alta, la modificación, las reservas pendientes y la baja (D-429), el estado del cliente y las operaciones simultáneas (D-430) y los mensajes (D-431). Los correos al cliente se prueban en el paso 3 (D-432).
- **Cómo.** Pruebas unitarias del modelo sobre la base de prueba (D-433). Las operaciones se usan como las usará la pantalla; &quot;guardar sin validar&quot; escribe directamente en la base, para verificar que la base rechace un DNI repetido aunque la validación no se ejecute.
- **Valores.** Cada regla se prueba con valores válidos e inválidos, incluidos los límites (7 y 8 dígitos del DNI, 10 y 15 del teléfono, 50 caracteres del nombre y del apellido, 100 del correo) y los caracteres que parecen válidos pero no lo son (dígitos de otros sistemas, letras con otras marcas, el dominio localhost, una dirección IP).
- **Qué se prueba (paso 4).** El pedido de la notificación (D-460), el correo de cada tipo de descuento (D-456, D-457), el enlace y el registro del envío (D-459), las fallas (D-461) y los anuncios (D-462, D-463), como dice D-464.
- **Qué se prueba (paso 5).** La reserva que registra el enlace, de un plazo y de una expiración, con sus items e importes (D-479), la fecha del lote en el item (D-480) y las operaciones simultáneas (D-481).
- **Operaciones simultáneas.** Se ejecutan con dos conexiones a la base: la segunda corre en otro hilo y se verifica que espere a que termine la primera.
- **Qué se prueba (D-678).** Que el DNI y el teléfono más largos que el tope de la base informen solo el mensaje del formato, en el alta y en la modificación.

---

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-422 | **Plan del módulo** (aprobado por el autor, 07/11/2026). Paso 1: el modelo de `Cliente`, con sus reglas y sus operaciones. Paso 2: la lista de clientes con la búsqueda por nombre o apellido y por DNI (CU-114, CU-115). Paso 3: las pantallas de alta, modificación y baja, con los correos al cliente al registrarlo y al darlo de baja (CU-109 a CU-111). Paso 4: la notificación de las promociones a los clientes, con el enlace de reserva (CU-112, RNF-06). Paso 5: la reserva del cliente con el formulario del enlace y el alta de la reserva (CU-113, CU-79, RNF-09). La tabla `Cliente` ya existe desde el paso 1 de ventas (D-314), sin reglas. |
| D-423 | **El teléfono no es único** (respuesta del autor, 07/11/2026). Solo el DNI es único (CU-109, RNF-08): dos clientes pueden compartir el teléfono, y también el correo. El modelo relacional marca `telefono_cliente` como único por error: se quita la restricción de la base y se anota el cambio. |
| D-424 | **Nombre y apellido** (CU-109 paso 4; respuesta del autor, 07/11/2026). Solo letras (de la A a la Z, con las vocales con tilde, la ñ y la ü, en mayúsculas o minúsculas) y espacios. Se guardan sin los espacios de los extremos; un dato con solo espacios queda vacío. |
| D-425 | **DNI y teléfono** (CU-109 paso 4; respuestas del autor, 07/11/2026). El DNI tiene 7 u 8 dígitos y el teléfono, entre 10 y 15, sin puntos, espacios, guiones ni signos. Los dígitos son solo los del 0 al 9: no se aceptan los de otros sistemas de escritura. El DNI no puede empezar con 0: así cada persona tiene una sola forma de escribirlo y la unicidad no se puede saltear (respuesta del autor, 07/11/2026; se informa con el error de formato). Se guardan como texto y sin los espacios de los extremos. |
| D-426 | **Correo** (CU-109 paso 4; respuesta del autor, 07/11/2026). El formato nombre@dominio.extensión se controla con el validador de correos de Django, sin admitir el dominio &quot;localhost&quot; y rechazando una dirección IP como dominio (entre corchetes). Se guarda como se escribió, sin los espacios de los extremos. |
| D-427 | **Largos máximos** (modelo relacional; mensajes aprobados por el autor, 07/11/2026). El nombre y el apellido, 50 caracteres; el correo, 100. El DNI y el teléfono quedan limitados por su formato. |
| D-428 | **DNI único, también con la baja** (CU-109 paso 5; RNF-08; respuesta del autor, 07/11/2026). La baja es lógica, así que el DNI de un cliente dado de baja sigue registrado: el alta con ese DNI se rechaza, nombrando al cliente y aclarando que está dado de baja. La reactivación de un cliente no se contempla por ahora. La base lo impide también ante dos altas simultáneas: la segunda informa el mismo error del DNI repetido, y no un error de la base (opción a, elegida por el autor). |
| D-429 | **Operaciones** (DSD de CO-123 a CO-127; respuesta del autor, 07/11/2026). `Cliente.crear(nombre, apellido, dni, correo, telefono)` registra y devuelve el cliente; `cliente.modificar(nombre, apellido, correo, telefono)` modifica sin el DNI, que no se cambia (CU-110 paso 3), y devuelve el cliente; `cliente.reservas_pendientes()` devuelve sus reservas pendientes, ordenadas por código; `cliente.dar_baja()` lo da de baja de forma lógica, conservando sus datos, sus reservas y sus ventas (CU-111 paso 6). Los datos inválidos se informan todos juntos, cada uno en su dato, y no se guarda nada. |
| D-430 | **Estado del cliente** (CU-110 y CU-111; respuesta del autor, 07/11/2026). No se modifica ni se da de baja un cliente dado de baja. La modificación y la baja se hacen en una transacción, con el cliente bloqueado y releído: dos operaciones simultáneas sobre el mismo cliente se hacen de a una, y la segunda ve el estado que dejó la primera. Así, en el paso 5, una reserva que llegue al mismo tiempo que la baja no queda asociada a un cliente recién dado de baja (se prueba en ese paso). |
| D-431 | **Mensajes** (aprobados por el autor, 07/11/2026). El nombre es obligatorio. (lo mismo con El apellido…, El DNI…, El correo…, El teléfono…); El nombre solo puede tener letras y espacios. (lo mismo con el apellido); El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios.; El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.; El correo debe tener el formato nombre@dominio.extensión.; Ya existe un cliente con ese DNI: &quot;Apellido, Nombre&quot;. (con (dado de baja) si lo está); El cliente ya está dado de baja.; El cliente tiene reservas pendientes: RVA-00000001, RVA-00000004. Para los largos máximos: El nombre no puede superar los 50 caracteres. (lo mismo con el apellido) y El correo no puede superar los 100 caracteres. |
| D-432 | **Los correos al cliente van en el paso 3** (respuesta del autor, 07/11/2026). El correo al registrar al cliente (CU-109 paso 7) y al darlo de baja (CU-111 paso 5) se envía desde las pantallas: si falla, la operación se mantiene y la pantalla le avisa al usuario (excepciones 7 y 5). El modelo no envía correos. |
| D-433 | **Cómo se prueba.** Pruebas unitarias del modelo sobre la base de prueba. Las reservas y las ventas de los casos se crean directamente en la base, porque su alta se implementa en otros pasos. Las operaciones simultáneas se ejecutan con dos conexiones: la segunda corre en otro hilo y se verifica que espere a que termine la primera, como en ventas. |
| D-454 | **Paso 4 en un solo paso** (respuesta del autor, 07/11/2026). La notificación de las promociones a los clientes (CU-112, RNF-06): cuándo se pide (D-455, en el documento de descuentos), a quién y qué se envía, el enlace de reserva y su registro, las fallas y los anuncios. La pantalla que abre el enlace es del paso 5. |
| D-456 | **A quién se envía** (CU-112 pasos 3 y 6, secuencia alternativa 3; respuestas del autor). Un correo a cada cliente activo (no dado de baja), con su nombre y su propio enlace. Sin clientes activos no se envía nada, no se registra nada y no se anuncia nada. Si cuando se envía el descuento ya no se aplica (se desactivó, se dio de baja o no le queda ningún lote dentro de la anticipación), no se envía nada. |
| D-457 | **Contenido del correo** (CU-112 paso 2; RNF-06; textos del autor, 07/11/2026). Asunto: Promoción disponible en Gama: &lt;nombre del descuento&gt;. **Plazo:** &quot;Hola Carlos:&quot; / &quot;Tenemos una nueva promoción disponible para vos: &quot;Verano&quot;, con un 20 % de descuento hasta el 31/03/2027 en los siguientes productos:&quot; / cada producto, por nombre (&quot;- Caja de tornillos 6x40: antes $2.240,00, ahora $1.792,00.&quot;) / &quot;Podés reservar tu compra con estos precios y descuentos desde el enlace, válido por 24 horas y de uso único:&quot; / el enlace / &quot;-Gama&quot;. **Expiración:** &quot;Tenemos una nueva promoción disponible para vos: &quot;Vencimiento latex&quot;, con un 25 % de descuento en Latex interior 4 L: antes $2.240,00, y ahora $1.680,00.&quot; / &quot;La oferta estará disponible hasta agotar unidades o hasta las siguientes fechas:&quot; / cada lote dentro de la anticipación, todos, por fecha de vencimiento (&quot;- 10 unidades, hasta el 12/11/2026.&quot;; &quot;1 unidad&quot; en singular; &quot;37,5 kg&quot; si el producto se vende por peso) / el mismo cierre. Los precios, con el signo $, punto de miles y coma decimal; el de un producto que se vende por peso, &quot;el kg&quot;. La fecha límite de un plazo es su último día, con el año en que termina el período vigente (un plazo del 01/12 al 31/01, el 15/12/2026, termina el 31/01/2027); la de un lote, su fecha de vencimiento. |
| D-458 | **Textos nuevos de los correos de registro y de baja** (textos del autor, 07/11/2026; modifican D-446). **Registro:** asunto &quot;Bienvenido a Gama Ferretería&quot;; cuerpo &quot;Hola Carlos, estás oficialmente registrado como cliente de Gama Ferretería.&quot; / &quot;Recibirás mediante este medio los avisos de nuestras promociones cuando se encuentren disponibles, teniendo la posibilidad de reservar productos de dichas promociones de forma remota.&quot; / &quot;Si en algún momento no querés seguir recibiendo notificaciones, comunicate con nosotros.&quot; / &quot;-Gama&quot;. **Baja:** asunto &quot;Baja de tu registro en Gama&quot;; cuerpo &quot;Hola Carlos:&quot; / &quot;Te informamos que ya no estás registrado como cliente de Gama, así que no recibirás más avisos de nuevas promociones.&quot; / &quot;Muchas gracias por elegirnos.&quot; / &quot;-Gama&quot;. |
| D-459 | **El enlace de reserva y el registro del envío** (CU-112 pasos 5 y 7; CU-113; tabla `EnlaceReserva` agregada por el autor al modelo relacional, 07/11/2026). Cada correo genera un registro con el cliente, el descuento, el código del enlace, la fecha y hora del envío, si el correo salió (`enviado`) y la fecha y hora de uso (vacía hasta que se use, en el paso 5). El código es aleatorio e imposible de adivinar (al menos 43 caracteres); la base guarda su huella SHA-256 (`codigo_enlace`, 64 caracteres, único) y no el código, para que una copia de la base no permita usar los enlaces vigentes (respuesta del autor). El enlace es la dirección del sistema (`URL_DEL_SISTEMA`, que el autor configura en el `.env`) seguida de `/clientes/reservar/&lt;código&gt;/`; la pantalla es del paso 5. Vence a las 24 horas del envío. Un envío que falla también queda registrado, como no enviado (respuesta del autor). Un cliente puede tener varios enlaces del mismo descuento: uno por cada aviso. El atributo se llama `fecha_hora_envio`, sin tilde. |
| D-460 | **Cómo se envía** (respuesta del autor). Clientes ofrece el punto de contacto `notificar_promocion(descuento)`, que descuentos llama (D-455). No envía nada en el momento: pide una tarea en segundo plano (Celery), recién cuando se confirma la operación que lo pidió, para que la pantalla no espere el envío de todos los correos; si la operación se deshace, no se pide. La tarea envía los correos de a uno: si uno falla, sigue con los demás. |
| D-461 | **Fallas del envío** (CU-112 excepción 6; RNF-06; respuestas del autor, 07/11/2026). Si el correo a algún cliente falla, al terminar se avisa al gerente (hay uno solo, el usuario activo con el rol gerente) de dos formas: **un correo** (RNF-06), con el asunto &quot;Clientes sin notificar: Verano&quot; y el cuerpo &quot;No se pudo enviar la promoción &quot;Verano&quot; a estos clientes:&quot; / cada cliente (&quot;- Laura Fernández (laura.fernandez@correo.com)&quot;) / &quot;Podés avisarles por otro medio.&quot; / &quot;-Gama&quot;; y **una notificación del sistema solo para él**: el anuncio &quot;Clientes sin notificar&quot;, con el detalle &quot;&quot;Verano&quot;: Laura Fernández (laura.fernandez@correo.com)&quot;. Si el correo al gerente también falla, o no hay un gerente activo, el envío termina igual. |
| D-462 | **Anuncio del envío** (CU-112 paso 7; respuesta del autor). Al terminar, si había clientes, se anuncia a los usuarios, como una operación del sistema: &quot;Notificación de promoción&quot;, con el detalle &quot;X de Y clientes notificados de &quot;Verano&quot;&quot;. |
| D-463 | **Anuncios solo para el gerente** (CU-117: &quot;Algunos procesos sólo serán notificados al gerente&quot;; respuesta del autor). El anuncio de las operaciones admite un dato opcional, `solo_gerente`, que indica que el aviso es solo para el gerente; el futuro módulo de notificaciones lo tendrá en cuenta. Solo lo lleva el anuncio de los clientes sin notificar; los demás anuncios no lo llevan y no cambian. **Nota (D-1266, 23/11/2026):** el dato `solo_gerente` ya no existe; a quién le llega cada notificación lo decide la tabla de destinatarios del módulo de notificaciones (D-1255). |
| D-464 | **Cómo se prueba.** La tarea del envío se corre directamente, con la fecha como dato (como la tarea diaria de descuentos). Los correos quedan guardados en memoria; la falla del envío a un correo se simula con un envío que falla para esa dirección. La dirección del sistema se fija para las pruebas (`http://gama.prueba`), sin depender del `.env`. En las pruebas de descuentos, el punto de contacto se simula (es la frontera con clientes, D-43), y en las de clientes, la tarea. |
| D-479 | **El alta de la reserva** (CU-79; CU-113 paso 6; RNF-09; respuestas del autor, 07/11/2026). `EnlaceReserva.reservar(codigo, cantidades, mostrados, fecha_hora=None)` registra la reserva: recibe el código del enlace, las cantidades validadas por producto ({código: cantidad}) y el precio y el porcentaje mostrados de cada uno ({código: (precio, porcentaje)}, D-472); la fecha y hora, por defecto, ahora. Devuelve la reserva. Los problemas se informan como errores de validación con los mensajes de la página: los del enlace (D-467) y el de los datos que cambiaron (D-472), generales; el de las unidades que no alcanzan, en `cantidad_&lt;código&gt;` (D-471). **Descuento:** cada item lleva siempre el descuento de la promoción del correo, aunque ese día el producto tenga otro mayor (respuesta del autor, 08/11/2026). **Plazo:** un item por producto. **Expiración:** un item por lote, desde el que vence primero entre los de la anticipación, cada uno con la fecha de su lote (D-480; respuesta del autor del 07/11/2026). **Importes** como en la venta: subtotal = precio × cantidad, descuento = subtotal × porcentaje / 100, cada uno redondeado a centavos (la mitad sube), total = subtotal − descuento; la reserva suma los de sus items. **Datos:** el código RVA siguiente, el cliente, la fecha y hora, el estado &quot;Pendiente&quot; y la copia del nombre, el código y el tipo de cada producto. El enlace guarda la fecha y hora de uso. No cambia el stock (D-312). **En una sola transacción:** se bloquea el enlace y se vuelve a controlar (D-467); se bloquea el cliente y se controla que siga activo; se bloquean los productos, y los precios, los porcentajes y lo disponible se toman de esa misma lectura (D-472, D-469). Con cualquier problema no se registra nada y el enlace no se gasta (CU-79 excepción 3). |
| D-480 | **La fecha del lote en el item de la reserva** (respuesta del autor del 07/11/2026, guardada para las reservas; cambio del modelo relacional). `ItemReserva` suma `fecha_expiracion_lote`: la fecha de vencimiento del lote del que salen sus unidades (la fecha identifica al lote, D-410; se guarda la fecha y no una referencia que quedaría vacía al eliminarse el lote, como pidió el autor). Solo un item con descuento por expiración la tiene, y siempre: &quot;Un item con descuento por expiración tiene la fecha del lote.&quot; / &quot;Solo un item con descuento por expiración tiene la fecha del lote.&quot; Se controla en el modelo. Requiere una migración de ventas. |
| D-481 | **Operaciones simultáneas** (D-430; respuestas del autor). Dos reservas simultáneas con el mismo enlace (dos clics o dos pestañas) se hacen de a una por el bloqueo del enlace: la segunda ve el enlace usado. La reserva y la baja simultáneas del mismo cliente se hacen de a una por el bloqueo del cliente: si la reserva va primero, la baja ve la reserva pendiente y se rechaza; si la baja va primero, la reserva ve al cliente dado de baja y se rechaza (D-467). Una reserva y otra operación que cambia sus productos (una venta, una carga de lotes) se hacen de a una por el bloqueo de los productos: la reserva controla lo que dejó la otra. |
| D-528 | **El admin de clientes** (respuestas del autor, 09/11/2026; el paso 11 de ventas, D-526). Herramienta de respaldo durante el desarrollo, como el de inventario y el de descuentos. De un cliente se modifican el nombre, el apellido, el correo y el teléfono, con `Cliente.modificar` (los mismos controles y mensajes que la pantalla); el DNI y la baja son de solo lectura, y un cliente dado de baja solo se consulta. No se agrega (el alta tiene su pantalla y su correo) ni se borra. La acción &quot;Dar de baja los seleccionados&quot; usa `dar_baja` e informa, por cliente, &quot;Pérez, Juan: dado de baja.&quot; o el rechazo del modelo (&quot;Pérez, Juan: …&quot;). Desde el admin no se envía ningún correo: el correo de la baja lo manda la pantalla (decisión del autor). Los clientes se buscan por nombre, apellido y DNI y se filtran por la baja. Los enlaces de reserva solo se consultan. Cómo se prueba: D-529 (en [PRUEBAS_ventas_modelos.md](../../Ventas/pruebas/PRUEBAS_ventas_modelos.md)). |
| D-582 | **Solo vale el último enlace de cada promoción** (pedido del autor, 10/11/2026; modifica D-459 y D-467). Cuando a un cliente se le registra un aviso nuevo de la misma promoción, sus enlaces anteriores de esa promoción dejan de valer, aunque el correo nuevo no haya podido enviarse: así, si el descuento se desactivó para corregirlo y se volvió a activar, el cliente no reserva con el enlace del aviso anterior. Un enlace está reemplazado si existe otro enlace del mismo cliente y del mismo descuento registrado después. Al abrirlo, y en cada paso de la página, se informa El enlace ya no es válido: te enviamos uno más nuevo para esta promoción. Es un control más de D-467, después del de un enlace usado y antes del vencimiento: no válido → ya usado → reemplazado → vencido → promoción no disponible. Con un enlace reemplazado no se registra ninguna reserva y el enlace no se gasta. Si el cliente confirma una reserva en el mismo instante en que se registra el aviso nuevo, la reserva puede quedar registrada con el enlace anterior: es como si hubiera reservado justo antes del aviso (respuesta del autor). Sin cambios en la base de datos. |
| D-678 | **El DNI y el teléfono demasiado largos** (D-425, D-427, D-431; como D-675 de usuarios; aprobado por el autor, 12/11/2026). El DNI y el teléfono tienen un tope de largo en la base (15 y 20 caracteres) que Django controla con su propio mensaje genérico, y su formato (7 u 8 dígitos; de 10 a 15 dígitos) ya limita el largo, como dice D-427. Un valor que supera el tope no cumple el formato: se informa solo el mensaje del formato, no también el del tope. Vale para todo lo que controla el modelo: el alta (`Cliente.crear`) y la modificación del teléfono (`modificar`; el DNI no se modifica), y por lo tanto para las pantallas del alta y de la modificación. El modelo extiende el control de los datos de Django (`clean_fields`) para descartar el error del tope cuando el formato ya falló, como `Usuario`. |
| D-708 | **Valores por defecto del cliente y del enlace de reserva** (respuesta del autor, 12/11/2026; como D-704 a D-707). `Cliente.baja` es falso por defecto (un cliente nuevo nunca está dado de baja) y `EnlaceReserva.enviado` también (el envío crea el enlace sin enviar y lo marca como enviado si el correo sale). No cambian lo que hace el sistema; el modelo relacional los agrega. |
| D-744 | **Reactivar un cliente** (CU-127; CO-136, CO-137 y sus DSD; respuestas del autor, 13/11/2026). `cliente.reactivar()` vuelve a dejar activo a un cliente dado de baja (la baja pasa a falso), con sus datos, sus reservas y sus ventas sin cambios, y lo devuelve. Solo se reactiva un cliente dado de baja: si no, El cliente no está dado de baja. Se hace en una transacción, con el cliente bloqueado y releído (como D-430), para que dos operaciones simultáneas se hagan de a una. Los enlaces de reserva enviados antes de la baja no se tocan: vuelven a valer mientras no venzan (respuesta del autor: es un caso muy poco probable y el enlace vence a las 24 horas). |
| D-745 | **Reactivar desde el admin** (respuesta del autor, 13/11/2026; como la baja, D-528). La acción &quot;Reactivar los seleccionados&quot; del admin de clientes usa `reactivar()` en cada uno e informa el resultado: &quot;Gómez, Ana: reactivado.&quot;, o el error del modelo como error (&quot;Pérez, Juan: El cliente no está dado de baja.&quot;). No envía correos. |
| D-919 | **La limpieza de los casos** (respuestas 258 a 261 del autor, 17/11/2026; como D-908, D-912 y D-916). Pasan a ser pasos del caso que queda: CP-826 a CP-825 (los espacios de los extremos en el alta), CP-840 a CP-839 (lo mismo en la modificación) y CP-842 a CP-837 (el correo y el teléfono de otro cliente, al modificar). Quedan separados los pares de datos válidos e inválidos, la misma regla en operaciones distintas y la base frente a la validación. |
| D-921 | **Las pruebas de caja blanca** (respuestas 263 a 265 del autor, 17/11/2026; como D-910, D-914 y D-918). Se analizan tres operaciones: la reserva desde el enlace, el envío de la promoción y el alta de un cliente (la modificación y la baja quedan afuera, respuesta 263). Para cada una se listan sus decisiones, de la vista al modelo, se cuentan sus caminos independientes y se verifica, con la cobertura de cada prueba (las de clientes, ventas y descuentos), qué caso recorre cada camino; cada decisión se muta y un camino cuenta como recorrido solo si uno de sus casos falla. Dos caminos no los recorría ningún caso: se escriben CP-1650 y CP-1651, de caja blanca, con el resultado esperado de la documentación. El control de que el precio mostrado sea finito es redundante y queda como protección (respuesta 265), igual que la línea de `Cliente.crear` que vuelve a validar después de que la base rechaza el DNI. El análisis está en la sección 6. |
| D-943 | **Lo disponible en el enlace con unidades reservadas** (reserva pasiva, pasos 4 y 5, D-928 en el documento del modelo de ventas; respuestas 335, 336, 339 y 340 del autor, 17/11/2026; modifica D-479). `oferta_del_descuento` aparta lo reservado (`unidades_reservadas` y `unidades_reservadas_por_lote`, D-929 en ventas). **En un plazo**, lo disponible es el stock menos las unidades reservadas del producto. **En una expiración**, cada lote dentro de la anticipación ofrece sus unidades menos las reservadas de ese lote (un lote que queda en 0 no se ofrece), y lo disponible es lo menor entre la suma de esos lotes y el stock menos todas las unidades reservadas del producto (las reservas por plazo no ocupan un lote pero sí el stock: en todo lugar donde se usa el stock se apartan las reservadas, respuesta 336). Al registrar, la cantidad se reparte desde el lote que vence primero, como siempre. Un producto sin nada disponible no se ofrece; si no queda ninguno, "La promoción ya no está disponible.". El error de una cantidad que no alcanza no cambia ("No hay unidades suficientes: hay 10."): al cliente no se le informan las reservas de otros (respuesta 339). Al mostrar el enlace no hace falta cancelar las reservas vencidas (la cuenta ya no las incluye); `EnlaceReserva.reservar` vence antes los cobros de Mercado Pago y cancela las reservas vencidas, como la venta y el fraccionamiento (respuesta 340). El correo de la promoción no cambia (respuesta 338): quien abre el enlace después de otra reserva ve menos unidades que las del correo. Las pruebas, en `apps/ventas/tests/test_reserva_pasiva.py`, como en los pasos anteriores (respuesta 344). |

---

## 3. Casos de prueba

### 1. Alta de cliente

#### CP-825 — Alta con datos válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-825)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta con datos válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta registre al cliente con los datos recibidos, sin los espacios de los extremos, activo, y lo devuelva.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 pasos 4 a 6; CO-123; DSD CO-123; CU-109 paso 4; D-424, D-425, D-426, D-429</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin clientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el cliente con los datos válidos.</td></tr><tr><td>2</td><td>En otra situación inicial, sin clientes, crear el cliente con el nombre &quot; José María &quot;, el apellido &quot; Núñez Agüero &quot;, el DNI &quot; 30123456 &quot;, el correo &quot; juan.perez@gmail.com &quot; y el teléfono &quot; 3874123456 &quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Queda registrado un cliente con esos datos, activo (no dado de baja). La operación devuelve el cliente registrado. Paso 2: se registra con &quot;José María&quot;, &quot;Núñez Agüero&quot;, &quot;30123456&quot;, &quot;juan.perez@gmail.com&quot; y &quot;3874123456&quot;, sin los espacios de los extremos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-827 — Datos obligatorios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-827)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos obligatorios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta rechace un dato vacío, informando el error en ese dato.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 paso 4 y excepción 4a; CO-123; DSD CO-123; D-431</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin clientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el cliente con los datos válidos y, uno por vez, el nombre, el apellido, el DNI, el correo o el teléfono vacíos.</td></tr><tr><td>2</td><td>Crear el cliente con los datos válidos y el nombre &quot;   &quot; (solo espacios).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el error en el dato vacío: El nombre es obligatorio., El apellido es obligatorio., El DNI es obligatorio., El correo es obligatorio. o El teléfono es obligatorio. Paso 2: El nombre es obligatorio. En ningún caso se registra el cliente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-828 — Letras admitidas en el nombre y el apellido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-828)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Letras admitidas en el nombre y el apellido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el nombre y el apellido admitan letras, con tildes, la ñ y la ü, en mayúsculas o minúsculas, y espacios entre las palabras.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 paso 4; D-424</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin clientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el cliente con el nombre &quot;Ñandú&quot; y el apellido &quot;Güemes&quot;.</td></tr><tr><td>2</td><td>Crear otro con el nombre &quot;Ángela Inés&quot; y el apellido &quot;Muñoz Ortúzar&quot; (DNI 30123457).</td></tr><tr><td>3</td><td>Crear otro con el nombre &quot;ÚRSULA&quot; y el apellido &quot;AGÜERO PEÑA&quot; (DNI 30123458).</td></tr><tr><td>4</td><td>Crear otro con el nombre &quot;Güido&quot; y el apellido &quot;Ñúñez&quot; (DNI 30123459).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los cuatro clientes se registran, con el nombre y el apellido tal como se escribieron.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-829 — Caracteres no admitidos en el nombre y el apellido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-829)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Caracteres no admitidos en el nombre y el apellido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el nombre y el apellido rechacen números, signos y letras con otras marcas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 paso 4 y excepción 4b; D-424, D-431</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin clientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el cliente con los datos válidos y, uno por vez, el nombre &quot;Juan1&quot;, &quot;Juan-Pablo&quot;, &quot;Juan.&quot;, &quot;Jöhn&quot; (ö) o &quot;Jùan&quot; (acento grave).</td></tr><tr><td>2</td><td>Crear el cliente con los datos válidos y, uno por vez, el apellido &quot;Pérez2&quot;, &quot;O’Connor&quot; o &quot;Pérez_López&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el error en el nombre: El nombre solo puede tener letras y espacios. Paso 2: el error en el apellido: El apellido solo puede tener letras y espacios. En ningún caso se registra el cliente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-830 — Largo del nombre y del apellido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-830)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Largo del nombre y del apellido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el largo máximo del nombre y del apellido (50 caracteres), contados sin los espacios de los extremos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional; D-427</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin clientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el cliente con un nombre de 50 letras rodeado de espacios.</td></tr><tr><td>2</td><td>Crear otro con un apellido de 50 letras (DNI 30123457).</td></tr><tr><td>3</td><td>Crear el cliente con los datos válidos y, uno por vez, un nombre o un apellido de 51 letras.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: los clientes se registran. Paso 3: el error en el dato: El nombre no puede superar los 50 caracteres. o El apellido no puede superar los 50 caracteres.; no se registra.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-831 — Formato del DNI

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-831)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Formato del DNI</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el DNI admita solo 7 u 8 dígitos del 0 al 9, sin empezar con 0.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite y partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 paso 4 y excepción 4b; D-425, D-431</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin clientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear clientes con el DNI &quot;1234567&quot;, &quot;12345678&quot; y &quot;90123456&quot;.</td></tr><tr><td>2</td><td>Crear el cliente con los datos válidos y, uno por vez, el DNI &quot;123456&quot;, &quot;123456789&quot;, &quot;30.123.456&quot;, &quot;30 123 456&quot;, &quot;3012345a&quot;, &quot;٣٠١٢٣٤٥٦&quot; (ocho dígitos arábigos), &quot;01234567&quot; o &quot;0123456&quot; (empiezan con 0).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los tres se registran. Paso 2: el error en el DNI: El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios.; no se registra.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-832 — Formato del teléfono

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-832)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Formato del teléfono</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el teléfono admita solo entre 10 y 15 dígitos del 0 al 9.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite y partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 paso 4 y excepción 4b; D-425, D-431</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin clientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear clientes con el teléfono &quot;3874123456&quot; (10 dígitos) y &quot;543874123456789&quot; (15).</td></tr><tr><td>2</td><td>Crear el cliente con los datos válidos y, uno por vez, el teléfono &quot;387412345&quot; (9), &quot;5438741234567890&quot; (16), &quot;387-4123456&quot;, &quot;387 4123456&quot;, &quot;+543874123456&quot; o &quot;٣٨٧٤١٢٣٤٥٦&quot; (diez dígitos arábigos).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los dos se registran. Paso 2: el error en el teléfono: El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.; no se registra.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-833 — Correos válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-833)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Correos válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se acepten los correos con el formato nombre@dominio.extensión, y que se guarden como se escribieron.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 paso 4; RNF-08; D-426</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin clientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear clientes con el correo &quot;juan.perez@gmail.com&quot;, &quot;j+promos@mail.com.ar&quot;, &quot;JUAN@GMAIL.COM&quot; y &quot;&quot;juan.perez&quot;@gmail.com&quot; (el nombre entre comillas).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los cuatro se registran, con el correo tal como se escribió.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-834 — Correos inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-834)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Correos inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechacen los correos sin el formato nombre@dominio.extensión, también con el dominio localhost o una dirección IP, y los de más de 100 caracteres.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 paso 4 y excepción 4a; D-426, D-427, D-431</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin clientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el cliente con los datos válidos y, uno por vez, el correo &quot;juanperez.gmail.com&quot;, &quot;juan@&quot;, &quot;@gmail.com&quot;, &quot;juan@gmail&quot;, &quot;juan@localhost&quot;, &quot;juan@[192.168.0.1]&quot;, &quot;juan perez@gmail.com&quot; o &quot;juan@gm&quot; + salto de línea + &quot;ail.com&quot;.</td></tr><tr><td>2</td><td>Crear el cliente con los datos válidos y un correo con el formato correcto de 100 caracteres; y otro de 101 (DNI 30123457).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el error en el correo: El correo debe tener el formato nombre@dominio.extensión.; no se registra. Paso 2: el de 100 caracteres se registra; el de 101, el error El correo no puede superar los 100 caracteres. y no se registra.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-835 — Varios errores a la vez

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-835)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Varios errores a la vez</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta informe todos los errores juntos, cada uno en su dato.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 excepciones 4a y 4b; D-429</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin clientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el cliente con los datos válidos, el nombre &quot;Juan1&quot;, el DNI &quot;123&quot; y el correo &quot;juan@&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informan tres errores, cada uno en su dato (el nombre, el DNI y el correo); el apellido y el teléfono no tienen error. No se registra el cliente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-836 — DNI repetido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-836)</th></tr>
<tr><th align="left">Título</th><td colspan="2">DNI repetido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se registre un cliente con el DNI de otro, también si el otro está dado de baja, y que el error nombre al cliente que lo tiene.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 paso 5 y excepción 5; CO-123; DSD CO-123; RNF-08; D-428, D-431</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456). Existe también el cliente &quot;Gómez, Ana&quot; (DNI 28111222), dado de baja. Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear un cliente con los datos válidos y el DNI 30123456.</td></tr><tr><td>2</td><td>Crear un cliente con los datos válidos y el DNI 28111222.</td></tr><tr><td>3</td><td>Crear un cliente con los datos válidos y el DNI &quot; 30123456 &quot; (con espacios).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 3: el error en el DNI: Ya existe un cliente con ese DNI: &quot;Pérez, Juan&quot;. Paso 2: Ya existe un cliente con ese DNI: &quot;Gómez, Ana&quot; (dado de baja). En ningún caso se registra otro cliente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-837 — Teléfono y correo repetidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-837)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Teléfono y correo repetidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que dos clientes puedan tener el mismo teléfono y el mismo correo, al darlos de alta y al modificarlos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-08; D-423</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456). Para el paso 2, existe también el cliente activo &quot;López, María&quot; (DNI 31555666, correo maria.lopez@gmail.com, teléfono 3815000111).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el cliente &quot;López, María&quot; con el DNI 31555666, el correo juan.perez@gmail.com y el teléfono 3874123456.</td></tr><tr><td>2</td><td>En otra situación inicial, con López, María ya registrada con sus datos, modificarla con el correo juan.perez@gmail.com y el teléfono 3874123456.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Se registra: los dos clientes tienen el mismo correo y el mismo teléfono. Paso 2: se guarda: los dos clientes tienen el mismo correo y el mismo teléfono.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-838 — Dos altas simultáneas con el mismo DNI

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-838)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dos altas simultáneas con el mismo DNI</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que dos altas al mismo tiempo con el mismo DNI dejen un solo cliente, y que la segunda informe el error del DNI repetido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y base de datos, dos conexiones), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 paso 5; RNF-08; D-428</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin clientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar el alta de Pérez, Juan (DNI 30123456) en una conexión, sin terminar su transacción.</td></tr><tr><td>2</td><td>En otra conexión, crear &quot;López, María&quot; con el mismo DNI.</td></tr><tr><td>3</td><td>Terminar la primera transacción.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La segunda alta espera a que termine la primera. Queda un solo cliente con ese DNI (Pérez, Juan), y la segunda alta informa el error en el DNI: Ya existe un cliente con ese DNI: &quot;Pérez, Juan&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Modificación de cliente

#### CP-839 — Modificar con datos válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-839)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar con datos válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación guarde el nombre, el apellido, el correo y el teléfono, sin los espacios de los extremos y sin cambiar el DNI ni la baja, y devuelva el cliente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-110 pasos 3 a 5; CO-125; DSD CO-125; CU-110 paso 4; D-424, D-425, D-426, D-429</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar a Pérez, Juan con el nombre &quot;Juan Carlos&quot;, el apellido &quot;Pérez Gil&quot;, el correo &quot;jc.perez@hotmail.com&quot; y el teléfono &quot;3875999888&quot;.</td></tr><tr><td>2</td><td>En otra situación inicial, modificar a Pérez, Juan con el nombre &quot; Juan Carlos &quot;, el apellido &quot; Pérez &quot;, el correo &quot; jc.perez@hotmail.com &quot; y el teléfono &quot; 3875999888 &quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Quedan guardados los cuatro datos nuevos; el DNI sigue siendo 30123456 y el cliente sigue activo. La operación devuelve el cliente. Paso 2: se guardan &quot;Juan Carlos&quot;, &quot;Pérez&quot;, &quot;jc.perez@hotmail.com&quot; y &quot;3875999888&quot;, sin los espacios de los extremos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-841 — Modificar con datos inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-841)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar con datos inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación aplique las mismas reglas del alta y no cambie nada si algún dato es inválido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-110 paso 4 y excepción 4; CO-125; DSD CO-125; D-431</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar a Pérez, Juan con sus datos y, uno por vez: el nombre vacío; el apellido &quot;Pérez2&quot;; el correo &quot;juan@localhost&quot;; el teléfono &quot;387-412&quot;; un nombre de 51 letras.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada caso informa el error en ese dato, con el mensaje del alta. El cliente guardado no cambia, y el cliente con el que se pidió la modificación también conserva sus datos originales, sin volver a leerlo de la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-843 — No se modifica un cliente dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-843)</th></tr>
<tr><th align="left">Título</th><td colspan="2">No se modifica un cliente dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda modificar un cliente dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-110 precondición; D-430, D-431</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente &quot;Gómez, Ana&quot; (DNI 28111222), dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar a Gómez, Ana con el nombre &quot;Ana María&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa El cliente ya está dado de baja. El cliente guardado no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. Reservas pendientes y baja de cliente

#### CP-844 — Reservas pendientes del cliente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-844)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Reservas pendientes del cliente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se obtengan solo las reservas pendientes del cliente, ordenadas por código.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-111 paso 2; DSD CO-126; D-429</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456). Pérez, Juan tiene las reservas RVA-00000004 (Pendiente), RVA-00000002 (Anulada), RVA-00000003 (Confirmada) y RVA-00000001 (Pendiente). Existe también el cliente activo &quot;López, María&quot; (DNI 31555666), con la reserva RVA-00000005 (Pendiente), y el cliente activo &quot;Díaz, Luis&quot; (DNI 32777888), sin reservas.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Obtener las reservas pendientes de Pérez, Juan.</td></tr><tr><td>2</td><td>Las de López, María.</td></tr><tr><td>3</td><td>Las de Díaz, Luis.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: RVA-00000001 y RVA-00000004, en ese orden. Paso 2: RVA-00000005. Paso 3: ninguna.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-845 — Dar de baja un cliente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-845)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dar de baja un cliente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la baja sea lógica: el cliente queda dado de baja, con sus datos, sus reservas y sus ventas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-111 pasos 4 y 6; CO-127; DSD CO-127; D-429</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456). Pérez, Juan tiene las reservas RVA-00000002 (Anulada) y RVA-00000003 (Confirmada) y la venta VTA-00000001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja a Pérez, Juan.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pérez, Juan queda dado de baja, con sus datos sin cambios. Las dos reservas y la venta siguen existiendo y asociadas a él.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-846 — La baja se rechaza con reservas pendientes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-846)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La baja se rechaza con reservas pendientes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se dé de baja un cliente con reservas pendientes, y que el error las liste.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-111 paso 2 y excepción 2; CO-127; DSD CO-126; D-429, D-431</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456). Pérez, Juan tiene las reservas RVA-00000004 (Pendiente), RVA-00000002 (Anulada) y RVA-00000001 (Pendiente).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja a Pérez, Juan.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa El cliente tiene reservas pendientes: RVA-00000001, RVA-00000004. Pérez, Juan sigue activo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-847 — Dar de baja un cliente ya dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-847)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dar de baja un cliente ya dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se dé de baja dos veces un cliente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-111 precondición; D-430, D-431</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente &quot;Gómez, Ana&quot; (DNI 28111222), dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja a Gómez, Ana.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa El cliente ya está dado de baja. Gómez, Ana sigue dado de baja, sin cambios.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-848 — Operaciones simultáneas sobre el mismo cliente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-848)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Operaciones simultáneas sobre el mismo cliente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la baja y la modificación de un mismo cliente al mismo tiempo se hagan de a una, y que la segunda vea el estado que dejó la primera.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y base de datos, dos conexiones), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-110; CU-111; D-430</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar la baja de Pérez, Juan en una conexión, sin terminar su transacción; en otra, darlo de baja; terminar la primera.</td></tr><tr><td>2</td><td>Con Pérez, Juan activo otra vez: iniciar su baja en una conexión, sin terminar; en otra, modificarlo con el nombre &quot;Juan Carlos&quot;; terminar la primera.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos, la segunda operación espera a que termine la primera y después informa El cliente ya está dado de baja. Pérez, Juan queda dado de baja una sola vez y con el nombre Juan.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. Integridad en la base

#### CP-849 — El DNI es único en la base y el teléfono no

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-849)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El DNI es único en la base y el teléfono no</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la base rechace dos clientes con el mismo DNI aunque se guarden sin validar, y que admita dos con el mismo teléfono.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-08; modelo relacional; D-423, D-428</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar sin validar otro cliente con el DNI 30123456.</td></tr><tr><td>2</td><td>Guardar sin validar otro cliente con el DNI 31555666 y el teléfono 3874123456.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la base lo rechaza. Paso 2: la base lo acepta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 5. Pedido de la notificación

#### CP-896 — El pedido se envía en segundo plano, después de confirmar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-896)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pedido se envía en segundo plano, después de confirmar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el punto de contacto deje el envío para una tarea en segundo plano, que se pide recién cuando se confirma la operación que lo pidió; si la operación se deshace, no se pide.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y servicios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-112; D-460</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 15/02/2026. La tarea del envío se simula y registra con qué descuento se la pide.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;: 2240,00. Existe el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la notificación de Verano dentro de una operación que se confirma.</td></tr><tr><td>2</td><td>Pedirla dentro de una operación que se deshace.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la tarea se pide una vez, con Verano, recién al confirmar la operación. Paso 2: no se pide. En ningún caso se envía un correo durante la operación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 6. Envío de la promoción

#### CP-897 — Correo de un descuento por plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-897)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Correo de un descuento por plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el correo de la promoción de un plazo: uno por cada cliente activo, con su nombre, el asunto, los productos con sus precios, la fecha límite y su enlace.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y tarea de clientes, con los modelos de descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-112 pasos 2 a 6; RNF-06; D-456, D-457, D-459</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 15/02/2026. La dirección del sistema es http://gama.prueba (configuración de prueba); los correos quedan guardados en memoria. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;: 2240,00. Existe el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Verano incluye también el empaquetado TOR003 &quot;Caja de tornillos 10x80&quot;, dado de baja. Clientes: &quot;Benítez, Carlos&quot; (carlos.benitez@correo.com), &quot;Fernández, Laura&quot; (laura.fernandez@correo.com) y &quot;Romero, Diego&quot; (diego.romero@correo.com), activos, y &quot;Gómez, Ana&quot; (ana.gomez@correo.com), dado de baja. Existe el usuario gerente activo gerente@gama.com.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr el envío de la promoción Verano.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se envían tres correos, uno a cada cliente activo (no a Ana Gómez), con el asunto &quot;Promoción disponible en Gama: Verano&quot;. El de Carlos Benítez dice: &quot;Hola Carlos:<br><br>Tenemos una nueva promoción disponible para vos: &quot;Verano&quot;, con un 20 % de descuento hasta el 31/03/2026 en los siguientes productos:<br><br>- Caja de tornillos 6x40: antes $2.240,00, ahora $1.792,00.<br>- Caja de tornillos 8x60: antes $2.240,00, ahora $1.792,00.<br><br>Podés reservar tu compra con estos precios y descuentos desde el enlace, válido por 24 horas y de uso único:<br>http://gama.prueba/clientes/reservar/&lt;código&gt;/<br><br>-Gama&quot;, con su código en el enlace; los de los demás, lo mismo con su nombre y su propio enlace. TOR003, dado de baja, no aparece.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-898 — Correo de un descuento por expiración

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-898)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Correo de un descuento por expiración</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el correo de la promoción de un descuento por expiración: el producto con sus precios y cada lote dentro de la anticipación, con sus unidades y su vencimiento.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y tarea de clientes, con los modelos de descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-112 pasos 2 a 6; RNF-06; D-456, D-457</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 10/11/2026. La dirección del sistema es http://gama.prueba (configuración de prueba); los correos quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de LAT004 &quot;Latex interior 4 L&quot; (por unidades): 2240,00. Existe el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) con lotes de 20 unidades que vencen el 15/11/2026, 10 que vencen el 12/11/2026 y 30 que vencen el 30/12/2026. Existe el cliente activo &quot;Benítez, Carlos&quot; (carlos.benitez@correo.com).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr el envío de la promoción Vencimiento latex.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se envía un correo a Carlos Benítez con el asunto &quot;Promoción disponible en Gama: Vencimiento latex&quot; y el cuerpo &quot;Hola Carlos:<br><br>Tenemos una nueva promoción disponible para vos: &quot;Vencimiento latex&quot;, con un 25 % de descuento en Latex interior 4 L: antes $2.240,00, y ahora $1.680,00.<br><br>La oferta estará disponible hasta agotar unidades o hasta las siguientes fechas:<br>- 10 unidades, hasta el 12/11/2026.<br>- 20 unidades, hasta el 15/11/2026.<br><br>Podés reservar tu compra con estos precios y descuentos desde el enlace, válido por 24 horas y de uso único:<br>http://gama.prueba/clientes/reservar/&lt;código&gt;/<br><br>-Gama&quot;: los dos lotes de la anticipación, por fecha de vencimiento; el que vence el 30/12/2026 no aparece.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-899 — Datos de un producto por peso y de un lote

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-899)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos de un producto por peso y de un lote</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica cómo se escriben las unidades y los precios de un producto que se vende por peso, y una sola unidad.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y tarea de clientes, con los modelos de descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-112 paso 2; RNF-06; D-457</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 10/11/2026. La dirección del sistema es http://gama.prueba (configuración de prueba); los correos quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el fraccionado CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot; (por peso, precio de venta 89,60 el kg) con el descuento por expiración &quot;Vto cemento suelto&quot; (40 %, 5 días) y un lote de 37,5 kg que vence el 12/11/2026; y el empaquetado LAT004 con el descuento &quot;Vencimiento latex&quot; (25 %, 10 días) y un lote de 1 unidad que vence el 12/11/2026. Existe el cliente activo Carlos Benítez.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr el envío de la promoción Vto cemento suelto.</td></tr><tr><td>2</td><td>Correr el envío de la promoción Vencimiento latex.</td></tr><tr><td>3</td><td>Correr el envío del plazo &quot;Cemento&quot; (10 %, del 01/11 al 30/11) con el empaquetado CEM001 &quot;Bolsa de cemento 25 kg&quot; (medido por peso, se vende por bolsa; precio de venta 2240,00).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el correo dice &quot;en Bolsa de cemento 25 kg - a granel: antes $89,60 el kg, y ahora $53,76 el kg.&quot; y &quot;- 37,5 kg, hasta el 12/11/2026.&quot; Paso 2: dice &quot;- 1 unidad, hasta el 12/11/2026.&quot; Paso 3: dice &quot;- Bolsa de cemento 25 kg: antes $2.240,00, ahora $2.016,00.&quot;, sin &quot;el kg&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-900 — Fecha límite de un plazo que cruza el fin de año

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-900)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fecha límite de un plazo que cruza el fin de año</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la fecha límite de un plazo lleve el año en que termina el período vigente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y tarea de clientes, con los modelos de descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-112 paso 2; RNF-06; D-457</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La dirección del sistema es http://gama.prueba (configuración de prueba); los correos quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el plazo activo &quot;Fin de año&quot; (10 %, del 01/12 al 31/01) con TOR001, y el cliente activo Carlos Benítez.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr el envío el 15/12/2026.</td></tr><tr><td>2</td><td>Correrlo el 10/01/2027.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos casos el correo dice &quot;hasta el 31/01/2027&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-901 — Un enlace por cliente, guardado de forma segura

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-901)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un enlace por cliente, guardado de forma segura</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada correo lleve un enlace propio, que quede registrado el envío y que la base no guarde el código del enlace sino su huella.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y tarea de clientes, con los modelos de descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-112 pasos 5 y 7; CU-113 (precondición); D-459</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 15/02/2026. La dirección del sistema es http://gama.prueba (configuración de prueba); los correos quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;: 2240,00. Existe el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Clientes: &quot;Benítez, Carlos&quot; (carlos.benitez@correo.com), &quot;Fernández, Laura&quot; (laura.fernandez@correo.com) y &quot;Romero, Diego&quot; (diego.romero@correo.com), activos, y &quot;Gómez, Ana&quot; (ana.gomez@correo.com), dado de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr el envío de la promoción Verano.</td></tr><tr><td>2</td><td>Volver a correrlo (otro aviso del mismo descuento).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: quedan registrados tres enlaces, uno por cliente activo, del descuento Verano, enviados, sin usar y con la fecha y hora del envío. Cada correo lleva un código distinto, de al menos 43 caracteres, y la base guarda la huella SHA-256 de ese código, no el código. Paso 2: se registran otros tres enlaces, con códigos nuevos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-902 — Sin clientes activos no se envía nada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-902)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin clientes activos no se envía nada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si no hay clientes activos, no se envíe ningún correo, no se registre nada y no se anuncie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y tarea de clientes, con los modelos de descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-112 secuencia alternativa 3; D-456</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 15/02/2026. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;: 2240,00. Existe el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe solo el cliente Ana Gómez, dado de baja. Existe el usuario gerente activo gerente@gama.com.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr el envío de la promoción Verano.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se envía ningún correo, no se registra ningún enlace y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-903 — Un descuento que ya no se aplica no se notifica

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-903)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un descuento que ya no se aplica no se notifica</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si al correr el envío el descuento ya no se aplica, no se envíe nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y tarea de clientes, con los modelos de descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-112 (precondición); D-456</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 15/02/2026. Hay un oyente de prueba en el anuncio de operaciones. Verano se desactiva después de pedido el envío.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;: 2240,00. Existe el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Clientes: &quot;Benítez, Carlos&quot; (carlos.benitez@correo.com), &quot;Fernández, Laura&quot; (laura.fernandez@correo.com) y &quot;Romero, Diego&quot; (diego.romero@correo.com), activos, y &quot;Gómez, Ana&quot; (ana.gomez@correo.com), dado de baja. El descuento por expiración Vencimiento latex no tiene ningún lote dentro de la anticipación, y el plazo &quot;Viejo&quot; está dado de baja.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr el envío de Verano.</td></tr><tr><td>2</td><td>Correr el de Vencimiento latex.</td></tr><tr><td>3</td><td>Correr el de Viejo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En ningún caso se envía un correo, se registra un enlace ni se anuncia algo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 7. Anuncios y fallas

#### CP-904 — Anuncio del envío

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-904)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Anuncio del envío</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al terminar, se anuncie a los usuarios cuántos clientes fueron notificados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y tarea de clientes, con los modelos de descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-112 paso 7; RNF-10; D-462</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 15/02/2026. La dirección del sistema es http://gama.prueba (configuración de prueba); los correos quedan guardados en memoria. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;: 2240,00. Existe el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Clientes: &quot;Benítez, Carlos&quot; (carlos.benitez@correo.com), &quot;Fernández, Laura&quot; (laura.fernandez@correo.com) y &quot;Romero, Diego&quot; (diego.romero@correo.com), activos, y &quot;Gómez, Ana&quot; (ana.gomez@correo.com), dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr el envío de la promoción Verano.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se anuncia una sola vez, como una operación del sistema (sin usuario): &quot;Notificación de promoción&quot;, con el detalle &quot;3 de 3 clientes notificados de &quot;Verano&quot;&quot;, realizada. No se anuncia nada para el gerente y no se le envía ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-905 — Falla del envío a un cliente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-905)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla del envío a un cliente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el correo a un cliente falla, se siga con los demás, quede registrado como no enviado, y se avise al gerente por correo y con una notificación del sistema solo para él.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y tarea de clientes, con los modelos de descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-112 excepción 6; RNF-06; CU-117; D-459, D-461, D-462, D-463</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 15/02/2026. La dirección del sistema es http://gama.prueba (configuración de prueba); los correos quedan guardados en memoria. Hay un oyente de prueba en el anuncio de operaciones. El envío al correo de Laura Fernández falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;: 2240,00. Existe el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Clientes: &quot;Benítez, Carlos&quot; (carlos.benitez@correo.com), &quot;Fernández, Laura&quot; (laura.fernandez@correo.com) y &quot;Romero, Diego&quot; (diego.romero@correo.com), activos, y &quot;Gómez, Ana&quot; (ana.gomez@correo.com), dado de baja. Existe el usuario gerente activo gerente@gama.com.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr el envío de la promoción Verano.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Carlos Benítez y Diego Romero reciben su correo; el enlace de Laura Fernández queda registrado como no enviado. El gerente recibe un correo con el asunto &quot;Clientes sin notificar: Verano&quot; y el cuerpo &quot;No se pudo enviar la promoción &quot;Verano&quot; a estos clientes:<br>- Laura Fernández (laura.fernandez@correo.com)<br><br>Podés avisarles por otro medio.<br><br>-Gama&quot;. Se anuncian, como operaciones del sistema: &quot;Clientes sin notificar&quot;, con el detalle &quot;&quot;Verano&quot;: Laura Fernández (laura.fernandez@correo.com)&quot;, solo para el gerente; y &quot;Notificación de promoción&quot;, con el detalle &quot;2 de 3 clientes notificados de &quot;Verano&quot;&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-906 — Falla del correo al gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-906)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla del correo al gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si también falla el correo al gerente o no hay un gerente activo, el envío termine igual, con sus anuncios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio y tarea de clientes, con los modelos de descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-112 excepción 6; D-461</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 15/02/2026. La dirección del sistema es http://gama.prueba (configuración de prueba); los correos quedan guardados en memoria. Hay un oyente de prueba en el anuncio de operaciones. El envío al correo de Laura Fernández falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;: 2240,00. Existe el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Clientes: &quot;Benítez, Carlos&quot; (carlos.benitez@correo.com), &quot;Fernández, Laura&quot; (laura.fernandez@correo.com) y &quot;Romero, Diego&quot; (diego.romero@correo.com), activos, y &quot;Gómez, Ana&quot; (ana.gomez@correo.com), dado de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el gerente activo y su correo que también falla: correr el envío de Verano.</td></tr><tr><td>2</td><td>Sin ningún gerente activo: correr el envío de Verano.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos casos el envío termina sin error, Carlos Benítez y Diego Romero reciben su correo, y se anuncian &quot;Clientes sin notificar&quot; (solo para el gerente) y &quot;Notificación de promoción&quot; con &quot;2 de 3&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 8. El enlace en la base

#### CP-907 — El código del enlace es único en la base

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-907)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El código del enlace es único en la base</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la base rechace dos enlaces con el mismo código, aunque se guarden sin validar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional (EnlaceReserva); D-459</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente Carlos Benítez, el plazo Verano y un enlace registrado de Carlos Benítez para Verano.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar sin validar otro enlace con el mismo código.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La base lo rechaza.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 9. Alta de la reserva

#### CP-930 — Reserva de un descuento por plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-930)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Reserva de un descuento por plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la reserva que registra el enlace de un plazo: sus datos, cada item con el descuento de la promoción y sus importes, y el enlace gastado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo de clientes con los de ventas, descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79 pasos 2 a 4; CO-132; RNF-09; D-479</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código. TOR001 tiene además el plazo activo &quot;Herramientas&quot; (30 %, del 01/02 al 28/02).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Reservar con el enlace: TOR001, 2; TOR002, 3.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se registra la reserva RVA-00000001 de Carlos Benítez, pendiente, del 15/02/2026 10:00, con subtotal 7630,96, descuento total 1526,19 y total 6104,77, con dos items, en el orden de la página: TOR001 (cantidad 2, precio unitario 2240,00, Verano, 20 %, subtotal 4480,00, descuento 896,00, total 3584,00; aunque Herramientas tenga más porcentaje) y TOR002 (cantidad 3, precio unitario 1050,32, Verano, 20 %, subtotal 3150,96, descuento 630,19, total 2520,77); cada uno con el nombre, el código y el tipo del producto copiados, sin fecha de lote. El enlace queda usado el 15/02/2026 a las 10:00. El stock no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-931 — Reserva de un descuento por expiración, separada por lote

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-931)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Reserva de un descuento por expiración, separada por lote</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la cantidad de un producto con descuento por expiración se separe en un item por lote, desde el que vence primero, cada uno con la fecha de su lote.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo de clientes con los de ventas, descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79 secuencia alternativa 3; D-479, D-480</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 10/11/2026 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, precio de venta 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 20 unidades que vencen el 15/11/2026, 10 que vencen el 12/11/2026 y 30 que vencen el 30/12/2026. Existe un enlace de Carlos Benítez para Vencimiento latex, enviado el 10/11/2026 a las 09:00, sin usar. Existe el fraccionado expirable CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot; (por peso, precio de venta 89,60 el kg, stock 100 kg) con el descuento por expiración &quot;Vto cemento suelto&quot; (40 %, 5 días de anticipación) y lotes de 37,5 kg que vencen el 12/11/2026 y 62,5 kg que vencen el 30/12/2026, y un enlace de Carlos Benítez para Vto cemento suelto, enviado el 10/11/2026 a las 09:00, sin usar.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Reservar con el enlace de Vencimiento latex: LAT004, 25.</td></tr><tr><td>2</td><td>Reservar con el enlace de Vto cemento suelto: CEM001F, 20,5.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: una reserva con dos items de LAT004, los dos con Vencimiento latex y 25 %: 10 unidades del lote del 12/11/2026 (subtotal 22400,00, descuento 5600,00, total 16800,00) y 15 del lote del 15/11/2026 (subtotal 33600,00, descuento 8400,00, total 25200,00); la reserva, con subtotal 56000,00, descuento 14000,00 y total 42000,00. Paso 2: una reserva con un item de 20,5 kg del lote del 12/11/2026 (precio unitario 89,60, 40 %, subtotal 1836,80, descuento 734,72, total 1102,08).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-932 — La fecha del lote en el item

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-932)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La fecha del lote en el item</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que solo un item con descuento por expiración tenga la fecha de su lote, y que siempre la tenga.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR ItemReserva; D-480</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el plazo Verano, el descuento por expiración Vencimiento latex y una reserva pendiente de Carlos Benítez.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar un item con Vencimiento latex sin la fecha del lote.</td></tr><tr><td>2</td><td>Validar un item con Verano y la fecha 12/11/2026.</td></tr><tr><td>3</td><td>Validar un item sin descuento y la fecha 12/11/2026.</td></tr><tr><td>4</td><td>Validar un item con Vencimiento latex y la fecha 12/11/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Un item con descuento por expiración tiene la fecha del lote.&quot; Pasos 2 y 3: &quot;Solo un item con descuento por expiración tiene la fecha del lote.&quot; Paso 4: es válido.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-935 — El alta rechaza lo que ya no es actual

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-935)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta rechaza lo que ya no es actual</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta de la reserva vuelva a controlar, con los datos del momento, que lo mostrado sea lo actual, que los productos se ofrezcan y que alcancen las unidades: si no, no registra nada ni gasta el enlace.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo de clientes con los de ventas, descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79 excepción 3; D-472, D-479</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Reservar con el enlace TOR001, 2, con el precio mostrado 2000,00 (el actual es 2240,00).</td></tr><tr><td>2</td><td>Reservar TOR001, 2, con el porcentaje mostrado 25 (el actual es 20).</td></tr><tr><td>3</td><td>Reservar TOR009 (no está en la promoción), 1.</td></tr><tr><td>4</td><td>Reservar TOR002, 13.</td></tr><tr><td>5</td><td>Reservar sin ningún producto.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 3: se rechaza con &quot;Los datos de la promoción cambiaron. Revisá tu reserva y volvé a enviarla.&quot; Paso 4: se rechaza con &quot;No hay unidades suficientes: hay 12.&quot; en la cantidad de TOR002. Paso 5: se rechaza con &quot;Seleccioná al menos un producto.&quot; En ningún caso se registra una reserva, y el enlace sigue sin usar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 10. Operaciones simultáneas de la reserva

#### CP-933 — Dos envíos simultáneos del mismo enlace

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-933)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dos envíos simultáneos del mismo enlace</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que dos reservas simultáneas con el mismo enlace se hagan de a una y que la segunda no se registre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo de clientes con los de ventas, descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-113 (precondición); D-481</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Reservar con el enlace (TOR001, 2) y, al mismo tiempo, desde otra conexión, reservar con el mismo enlace (TOR002, 1).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La segunda espera a que termine la primera y se rechaza con &quot;El enlace ya fue utilizado para realizar una reserva.&quot; Queda una sola reserva, con TOR001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-934 — La reserva y la baja del cliente al mismo tiempo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-934)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La reserva y la baja del cliente al mismo tiempo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una reserva y la baja simultáneas del mismo cliente se hagan de a una, y que nunca quede una reserva de un cliente dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo de clientes con los de ventas, descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-111; CO-127; D-430, D-481</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Reservar con el enlace (TOR001, 2) y, al mismo tiempo, desde otra conexión, dar de baja a Carlos Benítez.</td></tr><tr><td>2</td><td>Con otro cliente y otro enlace en el mismo estado: darlo de baja y, al mismo tiempo, desde otra conexión, reservar con su enlace.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la baja espera a la reserva y se rechaza con &quot;El cliente tiene reservas pendientes: RVA-00000001.&quot;; el cliente sigue activo. Paso 2: la reserva espera a la baja y se rechaza con &quot;El enlace no es válido.&quot;; no se registra ninguna reserva y el enlace sigue sin usar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-937 — La reserva espera a otra operación sobre sus productos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-937)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La reserva espera a otra operación sobre sus productos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si otra operación está cambiando un producto de la reserva (por ejemplo, una venta en curso), la reserva espere a que termine y controle lo que dejó.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo de clientes con los de ventas, descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-479, D-481</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde una conexión, bloquear TOR001 y dejar su stock en 1 (como una venta en curso) y, al mismo tiempo, desde otra conexión, reservar con el enlace TOR001, 2; después, terminar la primera operación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La reserva espera a que termine la primera operación y se rechaza con &quot;No hay unidades suficientes: hay 1.&quot; en la cantidad de TOR001. No se registra ninguna reserva y el enlace sigue sin usar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 11. El admin

#### CP-1015 — Lo que no se hace desde el admin de clientes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1015)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que no se hace desde el admin de clientes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que desde el admin no se agreguen ni se borren clientes, y que los enlaces de reserva solo se consulten.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin y modelo de clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-528</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión del admin de un gerente con acceso al admin.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los clientes activos &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456) y &quot;López, María&quot; (DNI 31555666, correo maria.lopez@gmail.com, teléfono 3815000111), y el cliente dado de baja &quot;Gómez, Ana&quot; (DNI 28111222). López, María tiene la reserva pendiente RVA-00000001. Pérez, Juan tiene un enlace de reserva.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Intentar agregar un cliente y borrar a Pérez, Juan (también con la acción &quot;Eliminar&quot;).</td></tr><tr><td>2</td><td>Intentar agregar, modificar o borrar el enlace de Pérez, Juan.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El admin no lo permite: no hay botones para hacerlo y un pedido directo se rechaza. Los enlaces se muestran. No cambia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1016 — Modificar un cliente desde el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1016)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar un cliente desde el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que desde el admin se modifiquen solo el nombre, el apellido, el correo y el teléfono, con los mismos controles que la pantalla, y que un cliente dado de baja solo se consulte.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin y modelo de clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-110; D-424, D-431, D-528</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión del admin de un gerente con acceso al admin.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los clientes activos &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456) y &quot;López, María&quot; (DNI 31555666, correo maria.lopez@gmail.com, teléfono 3815000111), y el cliente dado de baja &quot;Gómez, Ana&quot; (DNI 28111222). López, María tiene la reserva pendiente RVA-00000001. Pérez, Juan tiene un enlace de reserva.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir a Pérez, Juan en el admin.</td></tr><tr><td>2</td><td>Guardar el nombre &quot; Juan Carlos &quot;, el teléfono &quot;3874999999&quot; y, en el pedido, el DNI &quot;99999999&quot;.</td></tr><tr><td>3</td><td>Guardar el nombre &quot;Juan2&quot;.</td></tr><tr><td>4</td><td>Abrir a Gómez, Ana en el admin.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pueden modificar el nombre, el apellido, el correo y el teléfono; el DNI y la baja se muestran de solo lectura. Paso 2: queda &quot;Juan Carlos&quot;, sin los espacios de los extremos, con el teléfono 3874999999 y el DNI 30123456 (el DNI enviado se ignora). Paso 3: se rechaza con &quot;El nombre solo puede tener letras y espacios.&quot; en el nombre y no cambia nada. Paso 4: todos sus datos son de solo lectura. No se envía ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1017 — Dar de baja desde el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1017)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dar de baja desde el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la acción de la baja use la operación del modelo, informe lo que no se pudo y no envíe correos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin y modelo de clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-111; D-429, D-430, D-528</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión del admin de un gerente con acceso al admin.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los clientes activos &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456) y &quot;López, María&quot; (DNI 31555666, correo maria.lopez@gmail.com, teléfono 3815000111), y el cliente dado de baja &quot;Gómez, Ana&quot; (DNI 28111222). López, María tiene la reserva pendiente RVA-00000001. Pérez, Juan tiene un enlace de reserva.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la lista del admin, seleccionar a Pérez, Juan, López, María y Gómez, Ana y elegir la acción &quot;Dar de baja los seleccionados&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pérez, Juan queda dado de baja: &quot;Pérez, Juan: dado de baja.&quot; López, María no: &quot;López, María: El cliente tiene reservas pendientes: RVA-00000001.&quot; (como error). Gómez, Ana sigue igual: &quot;Gómez, Ana: El cliente ya está dado de baja.&quot; (como error). No se envía ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1018 — Búsqueda y filtro en el admin de clientes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1018)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Búsqueda y filtro en el admin de clientes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el admin de clientes busque por nombre, apellido y DNI y filtre por la baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin y modelo de clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-528</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión del admin de un gerente con acceso al admin.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los clientes activos &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456) y &quot;López, María&quot; (DNI 31555666, correo maria.lopez@gmail.com, teléfono 3815000111), y el cliente dado de baja &quot;Gómez, Ana&quot; (DNI 28111222). López, María tiene la reserva pendiente RVA-00000001. Pérez, Juan tiene un enlace de reserva.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;María&quot;, &quot;Pérez&quot; y &quot;28111222&quot;.</td></tr><tr><td>2</td><td>Filtrar por los dados de baja y, después, por los que no lo están.</td></tr><tr><td>3</td><td>Pedir la lista de clientes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: López, María; Pérez, Juan; Gómez, Ana. Paso 2: solo Gómez, Ana y, después, López, María y Pérez, Juan. Paso 3: la lista ofrece el filtro por la baja.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1019 — La modificación desde el admin no reactiva a un cliente dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1019)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación desde el admin no reactiva a un cliente dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si otro usuario da de baja al cliente mientras se lo modifica desde el admin, el cliente siga dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin y modelo de clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-430, D-514, D-528</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión del admin de un gerente con acceso al admin.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los clientes activos &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456) y &quot;López, María&quot; (DNI 31555666, correo maria.lopez@gmail.com, teléfono 3815000111), y el cliente dado de baja &quot;Gómez, Ana&quot; (DNI 28111222). López, María tiene la reserva pendiente RVA-00000001. Pérez, Juan tiene un enlace de reserva.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar a Pérez, Juan desde el admin con el teléfono &quot;3874999999&quot;; justo antes de guardar, otro usuario lo da de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pérez, Juan sigue dado de baja, con su teléfono 3874123456: el cambio se rechaza (el admin muestra su página de error, por decisión del autor).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 12. Solo vale el último enlace de cada promoción

#### CP-1136 — Un aviso nuevo reemplaza el enlace anterior

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1136)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un aviso nuevo reemplaza el enlace anterior</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, registrado un enlace nuevo del mismo cliente y la misma promoción, el anterior deje de valer, también si el correo nuevo no salió, y que no afecte a otras promociones ni a otros clientes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-112; CU-113; D-459; D-467; D-582</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot;, el descuento por plazo activo &quot;Verano&quot; (20 %, con TOR001 y TOR002 con stock) y su enlace &quot;codigo-anterior&quot;, enviado el 15/02/2026 a las 9:00. Existen además el cliente activo &quot;Fernández, Laura&quot; con su enlace de Verano, y el descuento por plazo activo &quot;Otoño&quot; con un enlace de Carlos, los dos enviados el 15/02/2026 a las 9:30.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace anterior de Carlos.</td></tr><tr><td>2</td><td>Registrar un enlace nuevo de Verano para Carlos, enviado a las 10:00, y abrir el anterior y el nuevo.</td></tr><tr><td>3</td><td>Abrir el enlace de Laura y el de Otoño de Carlos.</td></tr><tr><td>4</td><td>Registrar otro enlace de Verano para Carlos, a las 11:00, cuyo correo no salió, y abrir el de las 10:00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se abre. Paso 2: el anterior informa El enlace ya no es válido: te enviamos uno más nuevo para esta promoción.; el nuevo se abre. Paso 3: los dos se abren. Paso 4: el de las 10:00 informa El enlace ya no es válido: te enviamos uno más nuevo para esta promoción.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1137 — El orden de los controles del enlace reemplazado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1137)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El orden de los controles del enlace reemplazado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un enlace usado informe que ya se usó aunque esté reemplazado, y que uno reemplazado informe el reemplazo aunque esté vencido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-467; D-582</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot;, el descuento por plazo activo &quot;Verano&quot; (20 %, con TOR001 y TOR002 con stock) y su enlace &quot;codigo-anterior&quot;, enviado el 15/02/2026 a las 9:00. Existe un enlace nuevo de Verano para Carlos, enviado el 15/02/2026 a las 10:00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 17/02/2026 (más de 24 horas después), abrir el enlace anterior.</td></tr><tr><td>2</td><td>Marcar el enlace anterior como usado y abrirlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: El enlace ya no es válido: te enviamos uno más nuevo para esta promoción. Paso 2: El enlace ya fue utilizado para realizar una reserva.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1138 — No se reserva con un enlace reemplazado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1138)</th></tr>
<tr><th align="left">Título</th><td colspan="2">No se reserva con un enlace reemplazado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la reserva con un enlace reemplazado se rechace, sin registrar nada y sin gastar el enlace.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79; CU-113; D-479; D-582</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot;, el descuento por plazo activo &quot;Verano&quot; (20 %, con TOR001 y TOR002 con stock) y su enlace &quot;codigo-anterior&quot;, enviado el 15/02/2026 a las 9:00. Existe un enlace nuevo de Verano para Carlos, enviado el 15/02/2026 a las 10:00.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Reservar con el enlace anterior 2 unidades de TOR001, con el precio y el porcentaje mostrados.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa El enlace ya no es válido: te enviamos uno más nuevo para esta promoción. No se registra ninguna reserva, el enlace anterior sigue sin usar y el stock no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1139 — Desactivar y reactivar el descuento: solo vale el enlace del último aviso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1139)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Desactivar y reactivar el descuento: solo vale el enlace del último aviso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la situación completa: el aviso al activar el descuento, la desactivación y la reactivación, que envía un aviso nuevo y deja sin valor el enlace del primero.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (descuentos, tarea del envío y modelo de clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-98; CU-99; CU-112; CU-113; D-460; D-582</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los correos quedan en memoria y la tarea del envío se ejecuta en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; y los productos TOR001 y TOR002 con stock.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el descuento por plazo &quot;Verano&quot; (20 %, vigente), que avisa a Carlos.</td></tr><tr><td>2</td><td>Desactivarlo y volver a activarlo, que avisa de nuevo.</td></tr><tr><td>3</td><td>Abrir el enlace del primer correo y el del segundo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Carlos recibe un correo con un enlace. Paso 2: recibe un segundo correo con otro enlace. Paso 3: el del primer correo informa El enlace ya no es válido: te enviamos uno más nuevo para esta promoción.; el del segundo se abre.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 13. El DNI y el teléfono demasiado largos

#### CP-1279 — El DNI y el teléfono demasiado largos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1279)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El DNI y el teléfono demasiado largos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un DNI o un teléfono más largos que el tope de la base informen solo el mensaje del formato, en el alta y en la modificación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-425; D-427; D-431; D-678</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin clientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot; y teléfono &quot;3874123456&quot;. Para el paso 3, existe el cliente activo &quot;Pérez, Juan&quot;, con esos datos.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta con los datos válidos y el DNI &quot;1234567890123456&quot; (16 dígitos).</td></tr><tr><td>2</td><td>Dar de alta con los datos válidos y el teléfono &quot;387412345678901234567&quot; (21 dígitos).</td></tr><tr><td>3</td><td>Modificar a Pérez con el teléfono &quot;387412345678901234567&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza solo con El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios. en el DNI. Pasos 2 y 3: se rechaza solo con El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones. en el teléfono. En ninguno se informa además el tope de la columna (&quot;Asegúrese de que este valor tenga como máximo…&quot;). No se registra ningún cliente nuevo y Pérez no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 14. Reactivación

#### CP-1337 — Reactivar un cliente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1337)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Reactivar un cliente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la reactivación deje activo al cliente, con sus datos, sus reservas y sus ventas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-127 paso 4 y postcondición; CO-137; DSD CO-137; D-744</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456) y el cliente &quot;Gómez, Ana&quot; (DNI 28111222, correo ana.gomez@gmail.com, teléfono 3814111222), dado de baja. Gómez, Ana tiene la reserva RVA-00000002 (Anulada) y la venta VTA-00000001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Reactivar a Gómez, Ana.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Gómez, Ana queda activa, con sus datos sin cambios. La reserva y la venta siguen existiendo y asociadas a ella.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1338 — Reactivar un cliente activo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1338)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Reactivar un cliente activo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se reactive un cliente que no está dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-136 precondición; DSD CO-136; D-744</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456) y el cliente &quot;Gómez, Ana&quot; (DNI 28111222, correo ana.gomez@gmail.com, teléfono 3814111222), dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Reactivar a Pérez, Juan.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa El cliente no está dado de baja. Pérez, Juan sigue activo, sin cambios.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1339 — La reactivación relee el cliente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1339)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La reactivación relee el cliente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la reactivación controle el estado actual del cliente, no el que se leyó antes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-430, D-744</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456) y el cliente &quot;Gómez, Ana&quot; (DNI 28111222, correo ana.gomez@gmail.com, teléfono 3814111222), dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer a Gómez, Ana; mientras tanto, otro usuario la reactiva; reactivar el cliente leído.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa El cliente no está dado de baja. Gómez, Ana queda activa, una sola vez.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1340 — Reactivar desde el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1340)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Reactivar desde el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la acción de la reactivación use la operación del modelo, informe lo que no se pudo y no envíe correos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-127; D-528, D-744, D-745</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión del admin de un gerente con acceso al admin.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, correo juan.perez@gmail.com, teléfono 3874123456) y el cliente &quot;Gómez, Ana&quot; (DNI 28111222, correo ana.gomez@gmail.com, teléfono 3814111222), dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la lista del admin, seleccionar a Gómez, Ana y a Pérez, Juan y elegir la acción &quot;Reactivar los seleccionados&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Gómez, Ana queda activa: &quot;Gómez, Ana: reactivado.&quot;. Pérez, Juan sigue igual: &quot;Pérez, Juan: El cliente no está dado de baja.&quot; (como error). No se envía ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 15. El enlace con unidades reservadas (D-943)

#### CP-1686 — Lo disponible en un plazo con unidades reservadas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1686)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo disponible en un plazo con unidades reservadas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el enlace de un plazo ofrezca el stock menos lo reservado y no deje reservar más.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo de clientes con los de ventas, descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79 pasos 1 a 4 y excepción 3; D-479, D-943</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 10/11/2026 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com). Existe CEM001 &quot;Bolsa de cemento 25 kg&quot; (empaquetado, por peso, fraccionable, 12 bolsas en stock, umbral mínimo 5) con el plazo &quot;Obra&quot; (10 %, del 01/11 al 30/11) sobre CEM001. Existe la reserva pendiente RVA-00000004 de Carlos Benítez, del 10/11/2026 a las 09:00, de 2 bolsas de CEM001 con Obra. Existe un enlace de Carlos Benítez para Obra, enviado el 10/11/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace.</td></tr><tr><td>2</td><td>Reservar con el enlace: CEM001, 11.</td></tr><tr><td>3</td><td>Reservar con el enlace: CEM001, 10.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la oferta tiene CEM001 con 10 disponibles. Paso 2: &quot;No hay unidades suficientes: hay 10.&quot; en la cantidad de CEM001; no se registra nada y el enlace sigue sin usar. Paso 3: se registra RVA-00000005 con un item de 10 bolsas de CEM001 con Obra y el enlace queda usado. RVA-00000004 sigue pendiente; el stock de CEM001 sigue en 12.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1687 — Todas las unidades reservadas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1687)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Todas las unidades reservadas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un producto con todas sus unidades reservadas no se ofrezca.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo de clientes con los de ventas, descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79 excepción 1; D-943</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 10/11/2026 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com). Existe CEM001 &quot;Bolsa de cemento 25 kg&quot; (empaquetado, por peso, fraccionable, 12 bolsas en stock, umbral mínimo 5) con el plazo &quot;Obra&quot; (10 %, del 01/11 al 30/11) sobre CEM001. Existe la reserva pendiente RVA-00000004 de Carlos Benítez, del 10/11/2026 a las 09:00, de 12 bolsas de CEM001 con Obra. Existe un enlace de Carlos Benítez para Obra, enviado el 10/11/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;La promoción ya no está disponible.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1688 — Lo disponible en una expiración, por lote

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1688)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo disponible en una expiración, por lote</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada lote de una expiración ofrezca sus unidades menos las reservadas de ese lote, que un lote sin unidades libres no se ofrezca y que la reserva salga de los lotes libres.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo de clientes con los de ventas, descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79 secuencia alternativa 3; D-479, D-480, D-943</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 10/11/2026 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com). Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, precio de venta 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Existe la reserva pendiente RVA-00000004 de Carlos Benítez, del 10/11/2026 a las 09:00, de 10 unidades de LAT004 con Vencimiento latex, del lote del 12/11/2026. Existe un enlace de Carlos Benítez para Vencimiento latex, enviado el 10/11/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace.</td></tr><tr><td>2</td><td>Reservar con el enlace: LAT004, 20.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la oferta tiene LAT004 con 20 disponibles y un solo lote: 20 unidades que vencen el 15/11/2026 (el del 12/11/2026 está reservado entero). Paso 2: se registra RVA-00000005 con un item de 20 unidades de LAT004 con Vencimiento latex, del lote del 15/11/2026.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1689 — El tope del stock en una expiración

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1689)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El tope del stock en una expiración</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que lo disponible en una expiración no supere el stock menos todo lo reservado, aunque las reservas por plazo no ocupen un lote.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo de clientes con los de ventas, descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79 pasos 1 a 4 y excepción 3; D-479, D-480, D-943</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 10/11/2026 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com). Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, precio de venta 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. LAT004 tiene además el plazo &quot;Pinturas&quot; (10 %, del 01/11 al 30/11). Existe la reserva pendiente RVA-00000004 de Carlos Benítez, del 10/11/2026 a las 09:00, de 45 unidades de LAT004 con Pinturas (sin lote). Existe un enlace de Carlos Benítez para Vencimiento latex, enviado el 10/11/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace.</td></tr><tr><td>2</td><td>Reservar con el enlace: LAT004, 16.</td></tr><tr><td>3</td><td>Reservar con el enlace: LAT004, 15.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la oferta tiene LAT004 con 15 disponibles (60 en stock menos 45 reservadas), con los lotes de 10 unidades del 12/11/2026 y 20 del 15/11/2026. Paso 2: &quot;No hay unidades suficientes: hay 15.&quot;; no se registra nada. Paso 3: se registra RVA-00000005 con dos items de LAT004 con Vencimiento latex: 10 unidades del lote del 12/11/2026 y 5 del lote del 15/11/2026.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1690 — Reservar cancela antes las reservas vencidas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1690)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Reservar cancela antes las reservas vencidas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que al registrar la reserva del enlace se cancelen antes las reservas vencidas, con su anuncio y su correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo de clientes con los de ventas, descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79; CU-126; D-932 (en ventas), D-943</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 10/11/2026 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com). Existe CEM001 &quot;Bolsa de cemento 25 kg&quot; (empaquetado, por peso, fraccionable, 12 bolsas en stock, umbral mínimo 5) con el plazo &quot;Obra&quot; (10 %, del 01/11 al 30/11) sobre CEM001. Existe la reserva pendiente RVA-00000004 de Carlos Benítez, del 08/11/2026 a las 09:00, de 2 bolsas de CEM001 con Obra (ya pasaron 48 horas). Existe un enlace de Carlos Benítez para Obra, enviado el 10/11/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace.</td></tr><tr><td>2</td><td>Reservar con el enlace: CEM001, 12.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la oferta tiene CEM001 con 12 disponibles (la reserva vencida no cuenta). Paso 2: RVA-00000004 queda Anulada, con el anuncio &quot;Cancelación automática de reserva&quot;, detalle &quot;RVA-00000004 (pasaron 48 horas)&quot;, y el correo de la cancelación a Carlos Benítez; se registra RVA-00000005 con 12 bolsas de CEM001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1697 — Reservar vence antes los cobros pasados de plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1697)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Reservar vence antes los cobros pasados de plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que al registrar la reserva del enlace se venzan antes los cobros con Mercado Pago pasados de plazo: sus unidades vuelven y la reserva vencida que trababan se cancela. (agregado por la mutación 38 de ventas, aprobado por el autor, respuesta 352)</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo de clientes con los de ventas, descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79; CU-126; D-932 (en ventas), D-943, D-1304 (en ventas)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 10/11/2026 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com). Existe CEM001 &quot;Bolsa de cemento 25 kg&quot; (empaquetado, por peso, fraccionable, 12 bolsas en stock, umbral mínimo 5) con el plazo &quot;Obra&quot; (10 %, del 01/11 al 30/11) sobre CEM001. Existe la reserva pendiente RVA-00000004 de Carlos Benítez, del 08/11/2026 a las 09:00, de 2 bolsas de CEM001 con Obra, con una orden de Mercado Pago creada el 10/11/2026 a las 08:58 (no aparta nada aparte: las 2 bolsas las aparta la reserva; venció a las 09:03 sin pagarse; sigue pendiente en la base). Existe un enlace de Carlos Benítez para Obra, enviado el 10/11/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Reservar con el enlace: CEM001, 12.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La orden queda vencida; el stock sigue en 12. RVA-00000004 queda Anulada, con el anuncio &quot;Cancelación automática de reserva&quot;, detalle &quot;RVA-00000004 (pasaron 48 horas)&quot;, y el correo de la cancelación a Carlos Benítez. Se registra RVA-00000005 con 12 bolsas de CEM001 con Obra.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

### 4.1 Casos en orden numérico

| CP | Título | Sección |
|---|---|---|
| CP-825 | Alta con datos válidos | 1 |
| CP-827 | Datos obligatorios | 1 |
| CP-828 | Letras admitidas en el nombre y el apellido | 1 |
| CP-829 | Caracteres no admitidos en el nombre y el apellido | 1 |
| CP-830 | Largo del nombre y del apellido | 1 |
| CP-831 | Formato del DNI | 1 |
| CP-832 | Formato del teléfono | 1 |
| CP-833 | Correos válidos | 1 |
| CP-834 | Correos inválidos | 1 |
| CP-835 | Varios errores a la vez | 1 |
| CP-836 | DNI repetido | 1 |
| CP-837 | Teléfono y correo repetidos | 1 |
| CP-838 | Dos altas simultáneas con el mismo DNI | 1 |
| CP-839 | Modificar con datos válidos | 2 |
| CP-841 | Modificar con datos inválidos | 2 |
| CP-843 | No se modifica un cliente dado de baja | 2 |
| CP-844 | Reservas pendientes del cliente | 3 |
| CP-845 | Dar de baja un cliente | 3 |
| CP-846 | La baja se rechaza con reservas pendientes | 3 |
| CP-847 | Dar de baja un cliente ya dado de baja | 3 |
| CP-848 | Operaciones simultáneas sobre el mismo cliente | 3 |
| CP-849 | El DNI es único en la base y el teléfono no | 4 |
| CP-896 | El pedido se envía en segundo plano, después de confirmar | 5 |
| CP-897 | Correo de un descuento por plazo | 6 |
| CP-898 | Correo de un descuento por expiración | 6 |
| CP-899 | Datos de un producto por peso y de un lote | 6 |
| CP-900 | Fecha límite de un plazo que cruza el fin de año | 6 |
| CP-901 | Un enlace por cliente, guardado de forma segura | 6 |
| CP-902 | Sin clientes activos no se envía nada | 6 |
| CP-903 | Un descuento que ya no se aplica no se notifica | 6 |
| CP-904 | Anuncio del envío | 7 |
| CP-905 | Falla del envío a un cliente | 7 |
| CP-906 | Falla del correo al gerente | 7 |
| CP-907 | El código del enlace es único en la base | 8 |
| CP-930 | Reserva de un descuento por plazo | 9 |
| CP-931 | Reserva de un descuento por expiración, separada por lote | 9 |
| CP-932 | La fecha del lote en el item | 9 |
| CP-933 | Dos envíos simultáneos del mismo enlace | 10 |
| CP-934 | La reserva y la baja del cliente al mismo tiempo | 10 |
| CP-935 | El alta rechaza lo que ya no es actual | 9 |
| CP-937 | La reserva espera a otra operación sobre sus productos | 10 |
| CP-1015 | Lo que no se hace desde el admin de clientes | 11 |
| CP-1016 | Modificar un cliente desde el admin | 11 |
| CP-1017 | Dar de baja desde el admin | 11 |
| CP-1018 | Búsqueda y filtro en el admin de clientes | 11 |
| CP-1019 | La modificación desde el admin no reactiva a un cliente dado de baja | 11 |
| CP-1136 | Un aviso nuevo reemplaza el enlace anterior | 12 |
| CP-1137 | El orden de los controles del enlace reemplazado | 12 |
| CP-1138 | No se reserva con un enlace reemplazado | 12 |
| CP-1139 | Desactivar y reactivar el descuento: solo vale el enlace del último aviso | 12 |
| CP-1279 | El DNI y el teléfono demasiado largos | 13 |
| CP-1337 | Reactivar un cliente | 14 |
| CP-1338 | Reactivar un cliente activo | 14 |
| CP-1339 | La reactivación relee el cliente | 14 |
| CP-1340 | Reactivar desde el admin | 14 |
| CP-1686 | Lo disponible en un plazo con unidades reservadas | 15 |
| CP-1687 | Todas las unidades reservadas | 15 |
| CP-1688 | Lo disponible en una expiración, por lote | 15 |
| CP-1689 | El tope del stock en una expiración | 15 |
| CP-1690 | Reservar cancela antes las reservas vencidas | 15 |
| CP-1697 | Reservar vence antes los cobros pasados de plazo | 15 |

### 4.2 Sección → casos

| Sección | CP |
|---|---|
| 1. Alta de cliente | CP-825, CP-827, CP-828, CP-829, CP-830, CP-831, CP-832, CP-833, CP-834, CP-835, CP-836, CP-837, CP-838 |
| 2. Modificación de cliente | CP-839, CP-841, CP-843 |
| 3. Reservas pendientes y baja de cliente | CP-844, CP-845, CP-846, CP-847, CP-848 |
| 4. Integridad en la base | CP-849 |
| 5. Pedido de la notificación | CP-896 |
| 6. Envío de la promoción | CP-897, CP-898, CP-899, CP-900, CP-901, CP-902, CP-903 |
| 7. Anuncios y fallas | CP-904, CP-905, CP-906 |
| 8. El enlace en la base | CP-907 |
| 9. Alta de la reserva | CP-930, CP-931, CP-932, CP-935 |
| 10. Operaciones simultáneas de la reserva | CP-933, CP-934, CP-937 |
| 11. El admin | CP-1015, CP-1016, CP-1017, CP-1018, CP-1019 |
| 12. Solo vale el último enlace de cada promoción | CP-1136, CP-1137, CP-1138, CP-1139 |
| 13. El DNI y el teléfono demasiado largos | CP-1279 |
| 14. Reactivación | CP-1337, CP-1338, CP-1339, CP-1340 |
| 15. El enlace con unidades reservadas | CP-1686, CP-1687, CP-1688, CP-1689, CP-1690, CP-1697 |

### 4.3 Elemento de la documentación → casos

| Elemento | CP |
|---|---|
| CU-79 | CP-930, CP-931, CP-935, CP-1138, CP-1686, CP-1687, CP-1688, CP-1689, CP-1690, CP-1697 |
| CU-98 | CP-1139 |
| CU-99 | CP-1139 |
| CU-109 | CP-825, CP-827, CP-828, CP-829, CP-831, CP-832, CP-833, CP-834, CP-835, CP-836, CP-838 |
| CU-110 | CP-839, CP-841, CP-843, CP-848, CP-1016 |
| CU-111 | CP-844, CP-845, CP-846, CP-847, CP-848, CP-934, CP-1017 |
| CU-112 | CP-896, CP-897, CP-898, CP-899, CP-900, CP-901, CP-902, CP-903, CP-904, CP-905, CP-906, CP-1136, CP-1139 |
| CU-113 | CP-901, CP-933, CP-1136, CP-1138, CP-1139 |
| CU-117 | CP-905 |
| CU-127 | CP-1337, CP-1340 |
| CO-123 | CP-825, CP-827, CP-836 |
| CO-125 | CP-839, CP-841 |
| CO-126 | CP-844, CP-846 |
| CO-127 | CP-845, CP-846, CP-934 |
| CO-132 | CP-930 |
| CO-136 | CP-1338 |
| CO-137 | CP-1337 |
| RNF-06 | CP-897, CP-898, CP-899, CP-900, CP-905 |
| RNF-08 | CP-833, CP-836, CP-837, CP-838, CP-849 |
| RNF-09 | CP-930 |
| RNF-10 | CP-904 |
| MR | CP-932 |
| DSD | CP-825, CP-827, CP-836, CP-839, CP-841, CP-844, CP-845, CP-846, CP-1337, CP-1338 |
| D-423 | CP-837, CP-849 |
| D-424 | CP-825, CP-828, CP-829, CP-839, CP-1016 |
| D-425 | CP-825, CP-831, CP-832, CP-839, CP-1279 |
| D-426 | CP-825, CP-833, CP-834, CP-839 |
| D-427 | CP-830, CP-834, CP-1279 |
| D-428 | CP-836, CP-838, CP-849 |
| D-429 | CP-825, CP-835, CP-839, CP-844, CP-845, CP-846, CP-1017 |
| D-430 | CP-843, CP-847, CP-848, CP-934, CP-1017, CP-1019, CP-1339 |
| D-431 | CP-827, CP-829, CP-831, CP-832, CP-834, CP-836, CP-841, CP-843, CP-846, CP-847, CP-1016, CP-1279 |
| D-456 | CP-897, CP-898, CP-902, CP-903 |
| D-457 | CP-897, CP-898, CP-899, CP-900 |
| D-459 | CP-897, CP-901, CP-905, CP-907, CP-1136 |
| D-460 | CP-896, CP-1139 |
| D-461 | CP-905, CP-906 |
| D-462 | CP-904, CP-905 |
| D-463 | CP-905 |
| D-467 | CP-1136, CP-1137 |
| D-472 | CP-935 |
| D-479 | CP-930, CP-931, CP-935, CP-937, CP-1138; CP-936 (en PRUEBAS_clientes_pantallas.md); CP-1686, CP-1688, CP-1689 |
| D-480 | CP-931, CP-932, CP-1688, CP-1689 |
| D-481 | CP-933, CP-934, CP-937 |
| D-514 | CP-1019 |
| D-528 | CP-1015, CP-1016, CP-1017, CP-1018, CP-1019, CP-1340 |
| D-582 | CP-1136, CP-1137, CP-1138, CP-1139; CP-1140 (en PRUEBAS_clientes_pantallas.md) |
| D-678 | CP-1279; CP-1280 (en PRUEBAS_clientes_pantallas.md) |
| D-744 | CP-1337, CP-1338, CP-1339, CP-1340 |
| D-745 | CP-1340 |
| D-921 | CP-1650, CP-1651 (en PRUEBAS_clientes_pantallas.md) |
| D-943 | CP-1686, CP-1687, CP-1688, CP-1689, CP-1690, CP-1697; CP-1691 (en PRUEBAS_clientes_pantallas.md) |

---

## 5. Cambios a realizar en la documentación del TF

| Documento | Cambio | Decisión |
|---|---|---|
| Modelo relacional, Cliente | `telefono_cliente` deja de ser único: solo el DNI es único. | D-423 |
| CU-109 (paso 4) | El nombre y el apellido admiten también la ü. | D-424 |
| CU-109 (paso 4) | El DNI no puede empezar con 0. | D-425 |
| CU-109 (paso 4) | El correo con formato nombre@dominio.extensión no admite el dominio localhost ni una dirección IP. | D-426 |
| CU-113 (paso 6 y postcondición), CU-79 (precondición y paso 1), CO-133 y RNF-09 | El formulario de reserva es una página del sistema que registra la reserva directamente; no se envía un correo al sistema ni el sistema lo lee. | D-465 |
| CO-131 (precondiciones) | Están copiadas de CO-128 (el proveedor, la consulta de disponibilidad de stock): deben referirse al cliente y al correo de la promoción. | D-465 |
| DSD de CO-132 | La cantidad debe ser mayor a 0, no al menos 1: los productos por peso admiten decimales (CU-113). | D-465 |
| Modelo relacional, ItemReserva | Agregar `fecha_expiracion_lote` (date, opcional): la fecha de vencimiento del lote, solo en los items con descuento por expiración. | D-480 |
| RNF-06 y CU-112 (excepción 6) | Además del correo al gerente con los clientes que no pudieron ser notificados, el sistema le envía una notificación solo a él. | D-461, D-463 |
| CU-109 (paso 5 y excepción 5) | El DNI de un cliente dado de baja también cuenta como existente: el alta se rechaza, aclarando que el cliente está dado de baja. | D-428 |
| CU-113 (secuencia típica y postcondición) y RNF-09 | Al recibir un aviso nuevo de la misma promoción, el enlace anterior deja de valer: solo vale el último. | D-582 |
| Modelo relacional, Cliente y EnlaceReserva | Agregar los valores por defecto: `baja` false en Cliente y `enviado` false en EnlaceReserva. | D-708 |

---

## 6. Análisis de caja blanca (D-921)

Hecho el 17/11/2026, con la cobertura de cada prueba de clientes, ventas y descuentos (`--cov-branch --cov-context=test`): 819 de 833 sentencias y todas las decisiones de clientes. En cada operación, las decisiones van de la vista al modelo; los caminos independientes son el camino exitoso más uno por cada decisión con el otro resultado (V(G) = decisiones + 1). La columna &quot;Lo recorre&quot; nombra los casos que fuerzan cada resultado y verifican lo que produce; los casos nuevos van en negrita.

**Verificación con mutantes.** Cada decisión que es un `if` o un `except` del código de clientes se mutó y se corrieron solo los casos citados para ella: **los 54 mutantes se detectan** ([Pruebas_Mutacion_Clientes_14.md](Pruebas_Mutacion_Clientes_14.md)). La decisión marcada con * es un filtro de la consulta y no se mutó.

### 6.1 La reserva desde el enlace

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿El enlace existe y se envió? | CP-911 |
| 2 | ¿El cliente está dado de baja? | CP-911, CP-925, CP-934, CP-936 |
| 3 | ¿El enlace ya se usó? | CP-913, CP-923, CP-925, CP-928, CP-933 |
| 4 | ¿Lo reemplazó uno más nuevo? | CP-1136, CP-1137, CP-1138, CP-1140 |
| 5 | ¿Venció? | CP-912, CP-925 |
| 6 | ¿El descuento se sigue aplicando? | CP-914, CP-924 |
| 7 | ¿Es por plazo o por expiración? | CP-909, CP-931 |
| 8 | ¿El producto tiene precio y unidades disponibles? | CP-910, CP-914 |
| 9 | ¿Queda algún producto para reservar? | CP-914, CP-924 |
| 10 | Pantalla: ¿el enlace se rechaza? (al abrirlo, en Realizar reserva, Aceptar y Cancelar) | CP-911 a CP-914, CP-923 a CP-925, CP-928, CP-1140 |
| 11 | Formulario: ¿los productos y las cantidades son válidos? | CP-916 a CP-919, CP-927 |
| 12 | Formulario: ¿lo mostrado es lo actual? | CP-921, CP-922, CP-927 |
| 13 | Aceptar: ¿el formulario sigue siendo válido? | CP-924, CP-927 |
| 14 | Registro: ¿hay productos? ¿Alcanzan las unidades? | CP-935, CP-936, CP-937 |
| 15 | ¿Se separa en lotes? | CP-931 |
| 16 | ¿El registro rechaza la reserva? ¿Por el enlace? | CP-936 |
| 17 | Rechazado el registro, ¿el enlace sigue valiendo al volver a abrirlo? | **CP-1651** |
| 18 | ¿Falla de forma inesperada? | CP-926 |

18 decisiones: **19 caminos.** Sin recorrer antes del análisis: el 17. El control de que el precio mostrado sea finito (dentro de la decisión 12) es redundante: un precio &quot;NaN&quot; o &quot;Infinity&quot; ya da &quot;los datos cambiaron&quot; en la comparación siguiente; queda como protección (respuesta 265).

### 6.2 El envío de la promoción

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿El descuento se sigue aplicando? | CP-903 |
| 2 | ¿Hay clientes activos? | CP-902 |
| 3 | ¿Es por plazo o por expiración? | CP-897, CP-898 |
| 4 | ¿El plazo cruza el fin de año? | CP-900 |
| 5 | ¿El producto se vende por peso? | CP-899 |
| 6 | ¿Falla el correo a un cliente? | CP-905, CP-906 |
| 7 | ¿Quedaron clientes sin notificar? | CP-905 |
| 8 | ¿Hay un gerente activo? | CP-905, CP-906 |
| 9 | ¿Falla el correo al gerente? | CP-906 |
| 10 | ¿Un producto está dado de baja, o un lote fuera de la anticipación? * | CP-897, CP-898 |

10 decisiones: **11 caminos, todos recorridos.**

### 6.3 El alta de un cliente

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Tiene el permiso? | CP-865 |
| 2 | Aceptar: ¿los datos son válidos? | CP-871, CP-1280 |
| 3 | Cancelar: ¿los datos son válidos? | CP-869 |
| 4 | Confirmar: ¿siguen siendo válidos? (también si otro registró el DNI antes de confirmar) | CP-872, CP-889 |
| 5 | Modelo: ¿los datos son válidos? | CP-827, CP-831 |
| 6 | Modelo: ¿el DNI está repetido? | CP-836, CP-872 |
| 7 | Base: ¿rechaza el DNI? (dos altas simultáneas) | CP-838 |
| 8 | Vista: ¿el modelo rechazó el alta después de que el formulario la aceptó? | **CP-1650** |
| 9 | ¿Falla de forma inesperada? | CP-874 |
| 10 | ¿Falla el correo? | CP-873 |

10 decisiones: **11 caminos.** Sin recorrer antes del análisis: el 8. La línea de `Cliente.crear` que vuelve a lanzar el error después de que la base rechaza el DNI no se puede recorrer: el control del modelo que corre antes ya informa el DNI repetido. Queda como protección (respuesta 216).

### 6.4 Lo que la cobertura no ejecuta y queda afuera

Las vistas de la modificación y de la reactivación tienen el mismo camino que el 8 del alta (el modelo rechaza después del control de la pantalla, porque otro usuario dio de baja o reactivó al cliente en ese momento). No se analizan: el autor dejó la modificación y la baja afuera (respuesta 263).
