# Pruebas — Pantallas del módulo de Clientes

| | |
|---|---|
| **Módulo** | Gestión de clientes (vistas, formularios y plantillas) |
| **Alcance de esta versión** | Paso 2 del plan del módulo (D-422): la lista de clientes con la búsqueda por nombre o apellido (CU-114) y por DNI (CU-115). Paso 3: el alta, la modificación y la baja de clientes, con los correos al cliente (CU-109 a CU-111). Paso 5: la página de reserva que abre el enlace del correo de la promoción (CU-113, CU-79, RNF-09; D-465 a D-478). El DNI y el teléfono demasiado largos en el alta (D-678). El recorrido completo de cada caso de uso (D-950). El rendimiento del alta (D-1297, en PRUEBAS_general.md; RNF-12). |
| **Código de pruebas** | `apps/clientes/tests/test_vistas_clientes.py` (paso 2), `apps/clientes/tests/test_vistas_abm.py` (paso 3), `apps/clientes/tests/test_reserva_cliente.py` (paso 5), y el recorrido completo de CU-79, CU-112 y CU-113 (D-950) en `test_reserva_cliente.py` y `apps/clientes/tests/test_notificacion_promociones.py`, sección 21 |
| **Documento del modelo** | [PRUEBAS_clientes_modelos.md](PRUEBAS_clientes_modelos.md) (D-422 a D-433; el alta de la reserva, D-479 a D-481) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-850 y D-434 en adelante). El estado se completa después de ejecutar la prueba.

---

## 1. Estrategia

- **Qué se prueba (paso 2).** La pantalla de clientes: el acceso y el botón del menú (D-437), la lista con sus datos y su orden (D-434), la búsqueda por nombre o apellido y por DNI (D-435), la paginación y el total (D-436) y lo enviado alterado (D-439).
- **Cómo.** Pruebas de integración con el cliente de pruebas de Django: cada caso pide la pantalla como lo haría el navegador, así que ejercita juntos la vista, el formulario, la plantilla y el modelo. Lo que se verifica es lo que ve el usuario (la página que recibe) y la lista de clientes que la pantalla muestra.
- **Datos.** Los clientes se crean con la operación del modelo (`Cliente.crear`); los dados de baja, con `dar_baja`.
- **Datos alterados.** Se envía lo que la pantalla nunca enviaría (un campo desconocido, un carácter nulo), como lo haría un pedido armado a mano.
- **Qué se prueba (paso 3).** El alta, la modificación y la baja: los botones según los permisos y el estado (D-448, D-452), las ventanas y su flujo (D-441 a D-443), las confirmaciones (D-444), los mensajes (D-445), los correos al cliente (D-446), los anuncios (D-447), el cliente inexistente o dado de baja (D-449) y lo enviado alterado (D-450). Los correos y sus fallas, como dice D-453.
- **Qué se prueba (paso 5).** La página del enlace, sin sesión: los controles del enlace (D-467), el encabezado y la tabla (D-468, D-469), lo que necesita el script (D-470), la validación (D-471), los datos que cambiaron (D-472), la confirmación, el registro y el mensaje (D-473, D-474), Cancelar (D-475), el anuncio y la falla (D-476) y la seguridad (D-477), como dice D-478.

---

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-434 | **Lista de clientes** (imagen de la pantalla aportada por el autor; respuestas del autor, 07/11/2026). Muestra todos los clientes, los activos y los dados de baja, ordenados por apellido y después por nombre. Cada fila: el nombre y el apellido (&quot;Carlos Benítez&quot;), el DNI con puntos (&quot;28.456.789&quot;), el correo, el teléfono tal como se guardó (solo los dígitos: opción a, elegida por el autor) y el estado: &quot;Activo&quot; (verde) o &quot;Inactivo&quot; (gris), según si el cliente está dado de baja. |
| D-435 | **Búsqueda** (CU-114, CU-115; respuestas del autor, 07/11/2026). Una barra de búsqueda y un selector &quot;Nombre&quot; / &quot;DNI&quot;, como en la imagen. Busca a medida que se escribe, sin botón; la búsqueda se usa sin los espacios de los extremos, y sin texto no restringe. **Por nombre:** los clientes cuyo nombre, apellido o nombre completo (&quot;Carlos Benítez&quot;) contiene el texto, sin distinguir mayúsculas; las tildes sí se distinguen, como dice el CU (&quot;Benitez&quot; no encuentra a &quot;Benítez&quot;; opción a, elegida por el autor). **Por DNI:** los clientes cuyo DNI contiene el texto, sin contar los puntos escritos (&quot;28.456&quot; encuentra 28456789). |
| D-436 | **Paginación y total.** 15 clientes por página, como en las otras listas. El total de resultados (de todas las páginas) se muestra en el encabezado: &quot;N clientes&quot; o &quot;1 cliente&quot;. Sin resultados: No se encontraron clientes. |
| D-437 | **Permiso para ver los clientes.** `clientes.ver_clientes` (respuesta provisoria: gerente y empleado, los actores de CU-114 y CU-115), como en las otras pantallas. Sin él, el botón Clientes del menú lateral no aparece y, si se pide la pantalla igual, se muestra que no tiene acceso. |
| D-438 | **Agregar y acciones, en el paso 3** (respuesta del autor, 07/11/2026). El botón &quot;Agregar cliente&quot; y la columna de acciones (modificar y dar de baja) se agregan en el paso 3, con sus ventanas. Un cliente inactivo no tiene los botones de modificar ni de dar de baja (indicación del autor). |
| D-439 | **Lo enviado se controla con un formulario** (pautas del autor; como D-413 y D-418). `FiltroClientesForm` controla la búsqueda (`q`) y el campo (`campo`): un campo desconocido busca por nombre, y un dato que no se puede validar (por ejemplo, con un carácter nulo) toma su valor por defecto (sin texto, o &quot;nombre&quot;), sin error. Los enlaces de las páginas llevan solo lo validado. Las consultas (mostrar y buscar) no se anuncian, como en las otras listas. |
| D-440 | **Nombres y cómo se verifica.** La dirección `clientes/`, con el nombre `clientes:clientes`; los parámetros `q`, `campo` (`nombre` o `dni`) y `page`; los datos que la pantalla entrega a la plantilla: la página de clientes (`clientes`) y el total (`total_resultados`). Al buscar desde la pantalla (un pedido de HTMX) se devuelve solo la tabla con el total. Lo demás se verifica sobre la página que recibe el usuario. Los permisos no se simulan: se usan usuarios con distintos roles (&quot;cajero&quot; representa un rol sin el permiso). |
| D-441 | **Flujo del alta** (CU-109; imagen de la ventana aportada por el autor; indicaciones del autor, 07/11/2026; como el alta de productos, D-106 y D-107). El botón &quot;Agregar cliente&quot;, arriba de la lista, abre la ventana &quot;Agregar cliente&quot; con los campos Nombres, Apellido, DNI, Correo y Teléfono y los botones Aceptar y Cancelar. Aceptar valida: con un error, lo muestra en su campo; si todo está bien, pide la confirmación. La confirmación es la misma ventana que usa inventario, con los botones Aceptar y Cancelar (indicación del autor): Cancelar vuelve al formulario con los datos y Aceptar registra. El campo se llama &quot;Nombres&quot; y no &quot;Nombre completo&quot;: es solo el o los nombres, porque el apellido va aparte (respuesta del autor). Después de confirmar, la pantalla se recarga y el mensaje aparece arriba de la lista. |
| D-442 | **Flujo de la modificación** (CU-110; indicación del autor). Igual al alta: la ventana &quot;Modificar cliente&quot; con solo los datos modificables (Nombres, Apellido, Correo y Teléfono; el DNI no se modifica ni se muestra), con la información actual precargada. |
| D-443 | **Flujo de la baja** (CU-111). El botón de dar de baja abre la confirmación, con el aviso El cliente dejará de recibir las notificaciones de promociones y de poder reservar productos. (CU-111 paso 3). Si el cliente tiene reservas pendientes, la ventana informa el error del modelo, con sus códigos (respuesta del autor: alcanza con los códigos), sin la confirmación. Al confirmar, el modelo vuelve a controlarlo: una reserva pendiente creada mientras tanto se informa en la ventana, sin dar de baja. |
| D-444 | **Textos de las confirmaciones** (indicación del autor, 07/11/2026): ¿Está seguro de que quiere dar de alta / modificar / dar de baja al cliente Carlos Benítez (28.456.789)? El nombre es el nombre y el apellido, y el DNI va con puntos. En la modificación se nombra al cliente con sus datos actuales, como en la modificación de productos. |
| D-445 | **Mensajes después de confirmar** (aprobados por el autor, 07/11/2026). Éxito: Cliente &quot;Carlos Benítez&quot; registrado con éxito. / modificado con éxito. (con el nombre nuevo) / dado de baja con éxito. Si falla el correo, se agrega un aviso: en el alta, No se pudo enviar el correo al cliente: no fue notificado de su registro. (CU-109 excepción 7); en la baja, No se pudo enviar el correo al cliente: debe ser notificado por otro medio. (CU-111 excepción 5). Falla inesperada: No se pudo registrar el cliente. / No se pudo modificar el cliente. / No se pudo dar de baja el cliente. |
| D-446 | **Correos al cliente** (los textos los modificó D-458; CU-109 paso 7; CU-111 paso 5; textos aprobados por el autor, 07/11/2026). Se envían al correo del cliente justo después de guardar la operación, en el momento (no en una tarea aparte), con un tiempo máximo de espera de 10 segundos: si fallan, la operación se mantiene y la pantalla lo avisa (D-445). **Alta:** asunto &quot;Bienvenido a Gama&quot;; cuerpo &quot;Hola Carlos: quedaste registrado como cliente de Gama. Vas a recibir por este medio los avisos de nuestras promociones vigentes, teniendo la posibilidad de reservar productos de dichas promociones de forma remota.&quot; **Baja:** asunto &quot;Baja de tu registro en Gama&quot;; cuerpo &quot;Hola Carlos: ya no estás registrado como cliente de Gama, así que no vas a recibir más avisos de promociones.&quot; El saludo usa los nombres del cliente. La modificación no envía correo (CU-110). La configuración del servidor de correo (SMTP) la hizo el autor en el `.env` y en `config/settings/base.py`. |
| D-447 | **Anuncio de las operaciones** (RNF-10, como en los otros módulos). &quot;Alta de cliente&quot;, &quot;Modificación de cliente&quot; y &quot;Baja de cliente&quot;, con el nombre y el apellido del cliente como detalle (en la modificación, los nuevos). Una falla inesperada también se anuncia, como falla. |
| D-448 | **Permisos** (respuesta del autor, 07/11/2026). `clientes.alta_cliente`, `clientes.modificar_cliente` y `clientes.baja_cliente` (respuesta provisoria: gerente y empleado, los actores de CU-109 a CU-111). Cada botón aparece solo con su permiso; un pedido sin el permiso informa que no tiene acceso. |
| D-449 | **El cliente se identifica por su id** (respuesta del autor, 07/11/2026), como los productos y los descuentos; los DSS de CU-110 y CU-111 lo piden por DNI. Un cliente que no existe se informa con El cliente no existe.; uno dado de baja, con el mensaje del modelo, El cliente ya está dado de baja. Se controla al abrir cada ventana y en cada paso. |
| D-450 | **Lo enviado se controla con formularios** (pautas del autor, como D-413 y D-418). Los formularios del alta y de la modificación aplican las reglas del modelo, con sus mensajes. Los datos que viajan ocultos hasta Confirmar son los validados y Cancelar vuelve a validar. Confirmar valida otra vez lo recibido, y los datos que el formulario no tiene se ignoran. Los datos se envían con los nombres del modelo relacional, como en los contratos: `nombre_cliente`, `apellido_cliente`, `dni_cliente`, `correo_cliente` y `telefono_cliente`. |
| D-451 | **Nombres.** Las direcciones `clientes:agregar_cliente`, `confirmar_agregar_cliente`, `volver_agregar_cliente` y `aplicar_agregar_cliente`; `editar_cliente`, `confirmar_editar_cliente`, `volver_editar_cliente` y `aplicar_editar_cliente` (con el id); `baja_cliente` y `aplicar_baja_cliente` (con el id). Al formulario se lo entrega a la plantilla como `form`. |
| D-452 | **Columna de acciones** (imagen de la lista; D-438). En cada fila, el botón de modificar (lápiz) y el de dar de baja (tacho), uno sobre otro, como en la imagen y en las otras listas. Un cliente inactivo no los tiene. |
| D-453 | **Cómo se prueba.** Como en las otras pantallas: los permisos se quitan con la respuesta provisoria; la falla inesperada se simula haciendo fallar el guardado en la base. Los correos quedan guardados en memoria (Django no envía nada real en las pruebas), y la falla del correo se simula con un envío que falla. |
| D-465 | **Paso 5: la reserva del cliente desde el enlace** (plan del módulo, D-422; CU-113, CU-79, RNF-09; imágenes de las pantallas y respuestas del autor, 07/11/2026). La página que abre el enlace del correo de la promoción (D-459), con la que el cliente reserva productos del descuento. El alta de la reserva está en el documento del modelo (D-479 a D-481). **Diferencias con la documentación** (anotadas para que el autor las corrija): CU-113, CU-79, CO-133 y RNF-09 dicen que el formulario envía un correo al sistema y que el sistema lo lee; el formulario es una página del sistema que registra la reserva directamente. Las precondiciones de CO-131 están copiadas de CO-128 (hablan del proveedor). El DSD de CO-132 pide una cantidad de al menos 1, y CU-113 admite decimales en los productos por peso: se usa &quot;mayor a 0&quot;. |
| D-466 | **La página y sus direcciones** (respuestas del autor). Se abre sin iniciar sesión: al cliente lo identifica el código del enlace. Es una página aparte, sin la barra lateral del sistema, con el diseño de la imagen del autor, y se adapta al celular. Le habla al cliente de vos, como los correos. Las direcciones, con el código: `clientes:reservar` (`clientes/reservar/&lt;código&gt;/`, la tabla), `clientes:confirmar_reserva` (`…/confirmar/`, valida y pide la confirmación), `clientes:aplicar_reserva` (`…/aplicar/`, registra) y `clientes:cancelar_reserva` (`…/cancelar/`). |
| D-467 | **Los controles del enlace** (CU-113, precondición; DSD de CO-131; respuestas del autor). Se hacen al abrir la página y en cada paso (pedir la confirmación, aceptar y cancelar), en este orden; con cualquiera, la página muestra solo el mensaje: un código que no existe, el de un correo que no salió (`enviado` falso) o el de un cliente dado de baja: &quot;El enlace no es válido.&quot; (el mismo mensaje, para no dar información a quien pruebe códigos); un enlace usado: &quot;El enlace ya fue utilizado para realizar una reserva.&quot;; si pasaron más de 24 horas desde el envío (a las 24 horas justas todavía vale): &quot;El enlace expiró: pasaron más de 24 horas desde su envío.&quot;; si el descuento ya no se aplica o no le queda ningún producto para reservar: &quot;La promoción ya no está disponible.&quot; |
| D-468 | **El encabezado** (CU-113 paso 3; respuestas del autor). El título &quot;Realizar reserva&quot;. Debajo, en un plazo: &quot;Promoción &quot;Verano&quot;: 20 % de descuento hasta el 31/03/2026&quot;, con la fecha límite del correo (D-457). En una expiración: &quot;Promoción &quot;Vencimiento latex&quot;: 25 % de descuento&quot; y, debajo, un renglón por cada lote dentro de la anticipación, del que vence primero al último: &quot;10 unidades de este producto vencerán el 12/11&quot; (&quot;1 unidad de este producto vencerá el 12/11&quot; en singular; &quot;37,5 kg de este producto vencerán el 12/11&quot; si se vende por peso). |
| D-469 | **La tabla** (CU-113 paso 3; imagen del autor; respuestas del autor). Columnas: Nombre, Precio, Desc. %, Precio c. descuento (en la imagen, &quot;Precio final&quot;; nombre del autor), Disponible, Cantidad a reservar, Total y ¿Reservar?. Los productos del descuento, como están al abrir la página, ordenados por nombre, sin los dados de baja, los que no tienen precio de venta y los que no tienen unidades disponibles. **Disponible:** en un plazo, el stock del producto; en una expiración, la suma de las unidades de los lotes dentro de la anticipación (CU-113). Los precios, con el signo $ pegado, punto de miles y coma decimal ($1.050,32), como en los correos (respuesta del autor: la imagen es solo un ejemplo); el de un producto que se vende por peso, &quot;el kg&quot;; el porcentaje, &quot;20 %&quot;; lo disponible, entero o, por peso, con sus decimales y &quot;kg&quot;. **Valores iniciales:** la casilla sin marcar y la cantidad en 1, bloqueada; la cantidad se habilita al marcar la casilla. **Total:** el de cada fila, para su cantidad, calculado como la reserva (subtotal menos descuento, cada uno redondeado a centavos, y por lote en una expiración: D-479), y debajo de la tabla, &quot;Total de la reserva: $…&quot;, la suma de las filas marcadas. Los botones &quot;Realizar reserva&quot; y &quot;Cancelar&quot;. La reserva no aparta unidades (D-312): el autor sabe que varios clientes pueden reservar las mismas, y al confirmar la reserva se vuelve a controlar el stock. |
| D-470 | **El script de la página** (pedido del autor: el total en tiempo real; respuesta del autor sobre las pautas). Un archivo propio, `static/js/reservar.js`, como los otros scripts del sistema. Al marcar o desmarcar una casilla, habilita o bloquea su cantidad; al cambiar una cantidad, actualiza el Total de su fila y el de la reserva, sin consultar al servidor. Solo muestra: lee el precio, el porcentaje y los lotes de atributos de la tabla (que Django escapa) y escribe los totales como texto, nunca como HTML. El servidor nunca recibe los totales: los calcula siempre él. Las pruebas automáticas no ejecutan el script (verifican que la página traiga lo que usa); el autor lo verifica a mano. |
| D-471 | **Lo enviado se controla con un formulario** (CU-113 paso 5 y excepción 5; DSD de CO-132 y CO-133; pautas del autor). `ReservaClienteForm`, armado con los productos de la tabla, recibe los productos marcados (`producto`, con su código) y la cantidad de cada uno (`cantidad_&lt;código&gt;`). Las filas sin marcar y los datos que el formulario no tiene se ignoran. Errores, en la fila de cada producto: &quot;La cantidad es obligatoria.&quot;; &quot;La cantidad debe ser un número.&quot; (si no se puede leer como un número; el mensaje de ventas, respuesta del autor del 08/11/2026); &quot;La cantidad debe ser mayor a 0.&quot;; &quot;La cantidad de este producto debe ser entera.&quot; (si no se vende por peso); &quot;La cantidad admite hasta dos decimales.&quot;; &quot;No hay unidades suficientes: hay 12.&quot; (&quot;hay 37,5 kg.&quot; por peso). Sin ningún producto marcado, arriba de la tabla: &quot;Seleccioná al menos un producto.&quot; Con un error, la tabla vuelve con las marcas y las cantidades escritas. Al formulario se lo entrega a la plantilla como `form`: el error de cada cantidad va en su campo (`cantidad_&lt;código&gt;`) y el de ningún producto, en los errores generales. |
| D-472 | **Los datos de la promoción cambiaron** (opción a, elegida por el autor; como las ventas, D-308). La página envía, junto con cada fila, el precio de venta y el porcentaje que mostró (`precio_&lt;código&gt;`, con punto decimal, como 2240.00, y `porcentaje_&lt;código&gt;`, entero), solo para compararlos: nunca se usan para la reserva. El script lee de ahí el precio y el porcentaje. Al pedir la confirmación y al aceptar, si el precio o el porcentaje de un producto marcado no son los actuales, o un producto marcado ya no se ofrece, la reserva no sigue: la tabla se muestra con los datos actuales y el aviso &quot;Los datos de la promoción cambiaron. Revisá tu reserva y volvé a enviarla.&quot;, y los productos que siguen conservan la marca y la cantidad. Un cambio en un producto sin marcar no importa. |
| D-473 | **La confirmación** (indicación del autor: primero la confirmación, después el registro). Realizar reserva, con los datos válidos, abre sobre la tabla la confirmación de inventario (D-444), con &quot;¿Estás seguro de que querés realizar la reserva?&quot; y debajo &quot;Total: $6.104,77&quot;, y los botones Aceptar y Cancelar. Lleva, ocultos, los datos validados; Aceptar los valida otra vez. Cancelar cierra la confirmación y deja la tabla, sin registrar ni gastar nada. |
| D-474 | **Después de registrar** (imagen y respuestas del autor). La página se reemplaza por un panel con &quot;¡Listo, Carlos! Tu reserva RVA-00000001 quedó registrada. Te esperamos en Gama para retirarla.&quot; (el nombre, que son los nombres del cliente, resaltado) y debajo &quot;Ya podés cerrar esta pestaña&quot;, sin botones (los navegadores no dejan que una página cierre la pestaña que abrió el usuario). Si el cliente recarga o vuelve a abrir el enlace, ve &quot;El enlace ya fue utilizado para realizar una reserva.&quot;: no se registra otra reserva. Si la reserva no se puede registrar porque algo cambió (D-472), porque ya no alcanza una cantidad o porque el enlace dejó de valer, no se registra nada, el enlace no se gasta y la página lo informa (la tabla actual con sus errores, o el mensaje del enlace), para que el cliente pueda corregir y volver a enviar (CU-79 excepción 3). |
| D-475 | **Cancelar** (respuestas del autor, 07/11/2026). Cancelar no gasta el enlace: el sistema no puede saber cuándo el cliente cierra la pestaña, así que gastarlo solo por cancelar no sería coherente. Muestra solo &quot;No se realizó ninguna reserva. Podés volver a usar el enlace hasta el 16/02/2026 a las 09:00.&quot; (el envío más 24 horas) y debajo &quot;Ya podés cerrar esta pestaña&quot;, sin pedir confirmación, porque no se pierde nada. Abrir la página tampoco gasta el enlace (algunos programas de correo y antivirus abren los enlaces para revisarlos): solo lo gasta una reserva registrada. |
| D-476 | **Anuncio y falla inesperada** (CU-79 paso 5; RNF-10). Al registrar, se anuncia como una operación del sistema (sin usuario): &quot;Nueva reserva&quot;, con el detalle &quot;RVA-00000001 de Carlos Benítez (28.456.789)&quot;. Una falla inesperada al guardar no registra nada ni gasta el enlace; la página muestra &quot;No se pudo registrar la reserva. Intentá nuevamente.&quot; y se anuncia como falla, con el detalle del cliente (&quot;Carlos Benítez (28.456.789)&quot;), porque la reserva no llegó a tener código. No se envía un correo al cliente (respuesta del autor: no está documentado). |
| D-477 | **Seguridad de la página** (pautas del autor; respuestas del autor). El código del enlace es imposible de adivinar (D-459). Los envíos llevan el token CSRF de Django, que funciona sin sesión. La página solo muestra el nombre del cliente (al registrar) y no carga nada de otros sitios, así que el código de la dirección no llega a terceros. El enlace viaja sin cifrar mientras el sistema se use con la dirección de la red local (HTTP): el autor lo acepta por ser un proyecto académico; con un dominio público habrá que usar HTTPS. |
| D-478 | **Cómo se prueba.** Como en las otras pantallas, con el cliente de pruebas de Django, pero sin iniciar sesión. Los enlaces se crean con un código conocido por la prueba (se guarda su huella, D-459). La fecha y la hora se fijan. Lo que cambia entre dos pasos se cambia en la base entre los dos pedidos. El script no se ejecuta (D-470). El token CSRF se verifica con un cliente de pruebas que lo exige. La falla inesperada se simula haciendo fallar el guardado. |
| D-582 | **Solo vale el último enlace de cada promoción.** Ver D-582 en [PRUEBAS_clientes_modelos.md](PRUEBAS_clientes_modelos.md): un enlace reemplazado por un aviso nuevo de la misma promoción informa El enlace ya no es válido: te enviamos uno más nuevo para esta promoción. al abrir la página y en cada paso. |
| D-678 | **El DNI y el teléfono demasiado largos.** Ver D-678 en [PRUEBAS_clientes_modelos.md](PRUEBAS_clientes_modelos.md): un DNI o un teléfono más largos que el tope de la base informan solo el mensaje del formato; en las pantallas del alta y de la modificación, cada uno en su dato. |
| D-746 | **Flujo de la reactivación** (CU-127; CO-136, CO-137; respuestas del autor, 13/11/2026; como la baja, D-443 a D-447; modifica lo que la tabla decía de los clientes inactivos). Un cliente inactivo tiene, donde están los botones de acción, el botón &quot;Reactivar&quot; (D-747), solo con el permiso `clientes.reactivar_cliente` (D-752 del documento del modelo de roles). Abre la confirmación común: ¿Está seguro de que quiere reactivar al cliente Carlos Benítez (28.456.789)?, con el aviso El cliente volverá a recibir las notificaciones de promociones y a poder reservar productos., y Aceptar y Cancelar. Aceptar reactiva con `reactivar()` (D-744), anuncia &quot;Reactivación de cliente&quot; con el nombre y el apellido, le envía el correo (asunto &quot;Reactivación de tu registro en Gama&quot;; cuerpo &quot;Hola Carlos: / Te informamos que volviste a estar registrado como cliente de Gama, así que vas a recibir de nuevo los avisos de nuevas promociones. / -Gama&quot;) y recarga la pantalla, que muestra Cliente &quot;Carlos Benítez&quot; reactivado con éxito. Si el correo falla, se agrega No se pudo enviar el correo al cliente: debe ser notificado por otro medio. (CU-127 secuencia alternativa 4). Ante una falla inesperada: No se pudo reactivar el cliente., se anuncia la falla y no se envía el correo. En los dos pasos, la ventana de aviso informa: sin el permiso, No tiene acceso para reactivar clientes.; un cliente que no existe, El cliente no existe.; uno activo (también si lo reactivaron mientras tanto), El cliente no está dado de baja. |
| D-747 | **El botón &quot;Reactivar&quot;** (indicación del autor, 13/11/2026). Dice &quot;Reactivar&quot;, es dorado y tiene el ícono de un rayo. Tiene su propio estilo, `btn-reactivar`, en `modales.css`, porque lo usan la pantalla de clientes y la de usuarios. |
| D-748 | **Nombres y cómo se prueba.** Las vistas, en `apps/clientes/views/clientes.py`; las direcciones, con el id del cliente, como en la baja: `clientes:reactivar_cliente` (la confirmación) y `clientes:aplicar_reactivar_cliente` (Aceptar, solo POST). Las pruebas, en `apps/clientes/tests/test_vistas_abm.py`, como las de la baja. |
| D-920 | **La limpieza de los casos** (respuestas 258 a 261 del autor, 17/11/2026; como D-909, D-913 y D-917). Se quita, con su prueba, CP-861 (las consultas no se anuncian: no es suficientemente significativo). Pasan a ser pasos del caso que queda: CP-868 a CP-867, CP-856 a CP-855, CP-850 a CP-863, CP-1345 a CP-865 y CP-1341 a CP-864. Quedan separados la misma situación en operaciones distintas y los distintos momentos de la reserva; CP-860 y CP-1341 conservan sus verificaciones (respuesta 261). |
| D-944 | **La página del enlace con unidades reservadas** (reserva pasiva, pasos 4 y 5; respuestas 337 y 341 del autor, 17/11/2026; modifica D-474). Lo disponible de cada producto es el de D-943 (en el documento del modelo). **El encabezado** de una expiración muestra, por cada lote, las unidades libres de ese lote ("20 unidades de este producto vencerán el 15/11"); un lote sin unidades libres no aparece. Si lo disponible está limitado por el stock (D-943), los lotes muestran igual lo libre de cada uno: el tope se ve en la columna de lo disponible y en el error. **Después de registrar**, el panel dice "¡Listo, Carlos! Tu reserva RVA-00000001 quedó registrada. Te esperamos en Gama para retirarla. Tu reserva queda disponible durante 48 horas." (respuesta 341, con la frase de la respuesta 300). |
| D-950 | **El recorrido completo de cada caso de uso** (pedido del autor, 17/11/2026; respuestas 359 a 367; como D-905 y D-906). Un caso por CU (CU-79, CU-112 y CU-113) que recorre su secuencia típica entera por las pantallas reales, desde donde empieza hasta el final, y verifica lo que muestra cada paso, la postcondición en la base, el mensaje de éxito, el anuncio y los correos. No compara los textos palabra por palabra (respuesta 366): eso lo cubren los demás casos. Las excepciones y las secuencias alternativas quedan afuera. Verifican el funcionamiento actual: donde el TF todavía no tiene aplicadas las correcciones pendientes, siguen lo decidido al implementar cada CU (esas decisiones están en sus referencias). Las pruebas están en los archivos existentes del módulo (`test_reserva_cliente.py` y `test_notificacion_promociones.py`, sección 21). |

---

## 3. Casos de prueba

### 1. Acceso a la pantalla de clientes

#### CP-851 — Sin el permiso de ver los clientes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-851)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de ver los clientes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso, la pantalla muestre que no tiene acceso y no muestre los clientes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-114 y CU-115 (actores); RF-20; RF-21; D-437</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario activo con el rol &quot;cajero&quot;, que no tiene el permiso de ver los clientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Clientes de prueba: &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100, activo); &quot;Benítez, Ana&quot; (DNI 1234567, ana.benitez@correo.com, teléfono 543758421100123, activo); &quot;Fernández, Laura&quot; (DNI 33210987, laura.fernandez@correo.com, teléfono 3758465522, activo); &quot;Romero, Diego&quot; (DNI 40112334, diego.romero@correo.com, teléfono 3758498877, dado de baja).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de clientes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra que no tiene acceso; no aparecen &quot;Benítez&quot; ni &quot;Fernández&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-852 — Botón del menú según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-852)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón del menú según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón Clientes del menú lateral aparezca solo con el permiso, y que lleve a la pantalla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; RF-21; D-437</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los clientes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe también un usuario activo con el rol &quot;cajero&quot;, sin el permiso.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de clientes como empleado.</td></tr><tr><td>2</td><td>Pedirla como cajero.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el menú tiene el botón Clientes, que lleva a la pantalla de clientes. Paso 2: no lo tiene.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Lista de clientes

#### CP-853 — Muestra todos los clientes, ordenados por apellido y nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-853)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Muestra todos los clientes, ordenados por apellido y nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la lista muestre los clientes activos y los dados de baja, ordenados por apellido y después por nombre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-114 y CU-115 (secuencia alternativa / excepción 1); D-434</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los clientes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Clientes de prueba: &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100, activo); &quot;Benítez, Ana&quot; (DNI 1234567, ana.benitez@correo.com, teléfono 543758421100123, activo); &quot;Fernández, Laura&quot; (DNI 33210987, laura.fernandez@correo.com, teléfono 3758465522, activo); &quot;Romero, Diego&quot; (DNI 40112334, diego.romero@correo.com, teléfono 3758498877, dado de baja).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de clientes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestran los cuatro, en este orden: Ana Benítez, Carlos Benítez, Laura Fernández y Diego Romero.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-854 — Datos de cada cliente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-854)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos de cada cliente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada fila muestre el nombre y el apellido, el DNI con puntos, el correo, el teléfono tal como se guardó y el estado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-434</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los clientes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Clientes de prueba: &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100, activo); &quot;Benítez, Ana&quot; (DNI 1234567, ana.benitez@correo.com, teléfono 543758421100123, activo); &quot;Fernández, Laura&quot; (DNI 33210987, laura.fernandez@correo.com, teléfono 3758465522, activo); &quot;Romero, Diego&quot; (DNI 40112334, diego.romero@correo.com, teléfono 3758498877, dado de baja).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de clientes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La fila de Carlos Benítez: &quot;Carlos Benítez&quot;, &quot;28.456.789&quot;, &quot;carlos.benitez@correo.com&quot;, &quot;3758421100&quot; y &quot;Activo&quot;. La de Ana Benítez: el DNI &quot;1.234.567&quot; y el teléfono &quot;543758421100123&quot;. La de Diego Romero: &quot;Inactivo&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-855 — Paginación y total

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-855)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Paginación y total</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se muestren 15 clientes por página y el total de resultados de todas las páginas, en el encabezado, en singular si hay uno solo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-114 y CU-115 paso 3; D-436</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los clientes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen 16 clientes activos, con los apellidos &quot;Cliente A&quot; a &quot;Cliente P&quot;. Para los pasos 3 y 4, otros datos: Clientes de prueba: &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100, activo); &quot;Benítez, Ana&quot; (DNI 1234567, ana.benitez@correo.com, teléfono 543758421100123, activo); &quot;Fernández, Laura&quot; (DNI 33210987, laura.fernandez@correo.com, teléfono 3758465522, activo); &quot;Romero, Diego&quot; (DNI 40112334, diego.romero@correo.com, teléfono 3758498877, dado de baja).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla.</td></tr><tr><td>2</td><td>Pedir la página 2.</td></tr><tr><td>3</td><td>Con los datos del paso 3, buscar &quot;laura&quot; por nombre, desde la pantalla.</td></tr><tr><td>4</td><td>Pedir la pantalla completa con la búsqueda &quot;laura&quot; por nombre (por ejemplo, desde una dirección guardada).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Página 1: 15 clientes; página 2: 1; entre las dos, los 16. El total es 16 y el encabezado muestra &quot;16 clientes&quot;. Pasos 3 y 4: el encabezado muestra &quot;1 cliente&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-857 — Sin resultados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-857)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin resultados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el mensaje cuando la búsqueda no encuentra ningún cliente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-436</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los clientes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Clientes de prueba: &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100, activo); &quot;Benítez, Ana&quot; (DNI 1234567, ana.benitez@correo.com, teléfono 543758421100123, activo); &quot;Fernández, Laura&quot; (DNI 33210987, laura.fernandez@correo.com, teléfono 3758465522, activo); &quot;Romero, Diego&quot; (DNI 40112334, diego.romero@correo.com, teléfono 3758498877, dado de baja).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;xyz&quot; por nombre.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se muestra ningún cliente, el total es 0 y se informa &quot;No se encontraron clientes.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. Búsqueda por nombre o apellido y por DNI

#### CP-858 — Buscar por nombre o apellido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-858)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar por nombre o apellido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la búsqueda por nombre devuelva los clientes cuyo nombre, apellido o nombre completo contiene el texto, sin distinguir mayúsculas pero sí las tildes, también los dados de baja, y que sin texto no restrinja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-114 pasos 1-3 y excepción 1; D-435</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los clientes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Clientes de prueba: &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100, activo); &quot;Benítez, Ana&quot; (DNI 1234567, ana.benitez@correo.com, teléfono 543758421100123, activo); &quot;Fernández, Laura&quot; (DNI 33210987, laura.fernandez@correo.com, teléfono 3758465522, activo); &quot;Romero, Diego&quot; (DNI 40112334, diego.romero@correo.com, teléfono 3758498877, dado de baja).</td></tr>
<tr><th rowspan="9" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar por nombre &quot;carlos&quot;.</td></tr><tr><td>2</td><td>&quot;BENÍTEZ&quot;.</td></tr><tr><td>3</td><td>&quot;nánd&quot;.</td></tr><tr><td>4</td><td>&quot;Carlos Ben&quot;.</td></tr><tr><td>5</td><td>&quot;rome&quot;.</td></tr><tr><td>6</td><td>&quot;Benitez&quot; (sin tilde).</td></tr><tr><td>7</td><td>&quot;  laura  &quot; (con espacios en los extremos).</td></tr><tr><td>8</td><td>Sin texto.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Carlos Benítez. Paso 2: Ana y Carlos Benítez. Paso 3: Laura Fernández. Paso 4: Carlos Benítez. Paso 5: Diego Romero (dado de baja). Paso 6: ninguno. Paso 7: Laura Fernández. Paso 8: los cuatro.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-859 — Buscar por DNI

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-859)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar por DNI</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la búsqueda por DNI devuelva los clientes cuyo DNI contiene el texto, ignorando los puntos escritos, y que sin texto no restrinja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-115 pasos 1-3 y excepción 1; D-435</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los clientes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Clientes de prueba: &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100, activo); &quot;Benítez, Ana&quot; (DNI 1234567, ana.benitez@correo.com, teléfono 543758421100123, activo); &quot;Fernández, Laura&quot; (DNI 33210987, laura.fernandez@correo.com, teléfono 3758465522, activo); &quot;Romero, Diego&quot; (DNI 40112334, diego.romero@correo.com, teléfono 3758498877, dado de baja).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar por DNI &quot;28456&quot;.</td></tr><tr><td>2</td><td>&quot;28.456&quot;.</td></tr><tr><td>3</td><td>&quot;4&quot;.</td></tr><tr><td>4</td><td>&quot;Carlos&quot;.</td></tr><tr><td>5</td><td>Sin texto.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Carlos Benítez. Paso 2: Carlos Benítez. Paso 3: Ana Benítez, Carlos Benítez y Diego Romero. Paso 4: ninguno. Paso 5: los cuatro.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-860 — Búsqueda sin botón

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-860)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Búsqueda sin botón</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la búsqueda se haga a medida que se escribe: la pantalla tiene la barra y el selector, sin un botón Buscar, y al buscar se devuelve solo la tabla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-114 paso 2; CU-115 paso 2; D-435, D-440</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los clientes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Clientes de prueba: &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100, activo); &quot;Benítez, Ana&quot; (DNI 1234567, ana.benitez@correo.com, teléfono 543758421100123, activo); &quot;Fernández, Laura&quot; (DNI 33210987, laura.fernandez@correo.com, teléfono 3758465522, activo); &quot;Romero, Diego&quot; (DNI 40112334, diego.romero@correo.com, teléfono 3758498877, dado de baja).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla.</td></tr><tr><td>2</td><td>Buscar &quot;carlos&quot; por nombre, desde la pantalla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: tiene la barra de búsqueda y el selector con &quot;Nombre&quot; y &quot;DNI&quot;, y no tiene un botón &quot;Buscar&quot;. Paso 2: la respuesta es solo la tabla (sin el menú lateral), con Carlos Benítez, y el contador del encabezado (&quot;1 cliente&quot;), marcado para reemplazar al de la pantalla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. Datos enviados controlados con formularios

#### CP-862 — Búsqueda con datos alterados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-862)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Búsqueda con datos alterados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un valor desconocido o que no se puede validar tome su valor por defecto, sin error, y que los enlaces de las páginas lleven solo lo validado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-435, D-436, D-439</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los clientes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En los pasos 1 a 3: clientes de prueba: &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100, activo); &quot;Benítez, Ana&quot; (DNI 1234567, ana.benitez@correo.com, teléfono 543758421100123, activo); &quot;Fernández, Laura&quot; (DNI 33210987, laura.fernandez@correo.com, teléfono 3758465522, activo); &quot;Romero, Diego&quot; (DNI 40112334, diego.romero@correo.com, teléfono 3758498877, dado de baja). En el paso 4: 16 clientes activos con el apellido &quot;Gómez&quot;.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;rome&quot; con el campo &quot;otro&quot;.</td></tr><tr><td>2</td><td>Buscar &quot;car&quot; + carácter nulo + &quot;los&quot; por nombre.</td></tr><tr><td>3</td><td>Buscar &quot;carlos&quot; con el campo &quot;nom&quot; + carácter nulo + &quot;bre&quot;.</td></tr><tr><td>4</td><td>Buscar &quot;gómez&quot; con el campo &quot;otro&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Ninguno da error. Paso 1: busca por nombre: Diego Romero. Paso 2: la búsqueda no restringe: los cuatro. Paso 3: busca por nombre: Carlos Benítez. Paso 4: se muestran 15 clientes y hay un enlace a la página 2, que lleva la búsqueda &quot;gómez&quot; y el campo &quot;nombre&quot;, y no el campo &quot;otro&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 5. Acceso a las operaciones de los clientes

#### CP-863 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-863)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pantalla de clientes y todas las ventanas y los pedidos del alta, la modificación y la baja pidan iniciar sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 a CU-111 (precondición); CU-114 y CU-115 (precondición); D-437, D-448, D-451</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir, uno por vez, cada dirección del alta, de la modificación de Carlos Benítez y de su baja.</td></tr><tr><td>2</td><td>Pedir la pantalla de clientes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En todos los casos, también la pantalla de clientes, se redirige al inicio de sesión; no cambia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-864 — Botones según los permisos y el estado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-864)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botones según los permisos y el estado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón Agregar cliente y los botones de modificar, dar de baja y reactivar de cada fila aparezcan solo con su permiso, que un cliente inactivo no tenga los de modificar ni dar de baja, y que solo un cliente inactivo tenga el de reactivar, con su estilo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; RF-21; CU-127 paso 1; D-438, D-448, D-452, D-746, D-747</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). En el paso 3, el usuario tiene además el permiso de reactivar clientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100). Existe el cliente &quot;Romero, Diego&quot; (DNI 40112334), dado de baja. Para los pasos 3 y 4, otros datos: Existen el cliente &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100), dado de baja, y el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, juan.perez@gmail.com, teléfono 3874123456).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de clientes.</td></tr><tr><td>2</td><td>Pedirla sin el permiso de alta; sin el de modificar; sin el de dar de baja (uno por vez).</td></tr><tr><td>3</td><td>Con los datos del paso 3, pedir la pantalla con el permiso de reactivar clientes.</td></tr><tr><td>4</td><td>Lo mismo, con un usuario que no tiene el permiso de reactivar clientes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: está el botón Agregar cliente; la fila de Carlos Benítez tiene los botones de modificar y de dar de baja; la de Diego Romero (inactivo) no tiene ninguno. Paso 2: en cada caso falta solo el botón de ese permiso. Paso 3: en la fila de Carlos Benítez (dado de baja) está el botón &quot;Reactivar&quot; (clase `btn-reactivar`), que pide su reactivación; la fila de Juan Pérez (activo) no lo tiene. Paso 4: ninguna fila lo tiene.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-865 — Sin el permiso se informa que no tiene acceso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-865)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso se informa que no tiene acceso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso de la operación (también la reactivación), cada pedido informe que no tiene acceso y no cambie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; RF-21; CU-127 precondición; D-448, D-746</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100). Datos válidos del alta: nombres &quot;Carlos&quot;, apellido &quot;Benítez&quot;, DNI &quot;28456789&quot;, correo &quot;carlos.benitez@correo.com&quot; y teléfono &quot;3758421100&quot;. Para el paso 4, otros datos: Existen el cliente &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100), dado de baja, y el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, juan.perez@gmail.com, teléfono 3874123456).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin el permiso de alta: pedir el formulario, Aceptar, Cancelar y Confirmar del alta.</td></tr><tr><td>2</td><td>Sin el permiso de modificar: lo mismo con la modificación de Carlos Benítez.</td></tr><tr><td>3</td><td>Sin el permiso de dar de baja: pedir la baja de Carlos Benítez y confirmarla.</td></tr><tr><td>4</td><td>Sin el permiso de reactivar (con los datos del paso 4): pedir la reactivación de Carlos Benítez y aceptarla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En todos los casos se informa que no tiene acceso (en el paso 4, No tiene acceso para reactivar clientes.). No se registra, modifica, da de baja ni reactiva a nadie, no se envía ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 6. Alta de cliente

#### CP-866 — El formulario del alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-866)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El formulario del alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón Agregar cliente abra la ventana del alta, como en la imagen del autor.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 pasos 1 y 2; CO-122; D-441</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario del alta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se abre la ventana &quot;Agregar cliente&quot; con los campos Nombres, Apellido, DNI, Correo y Teléfono, vacíos, y los botones Aceptar y Cancelar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-867 — Aceptar pide la confirmación sin registrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-867)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar pide la confirmación sin registrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar con datos válidos pida la confirmación, nombrando al cliente con su DNI, sin registrar nada, y que los datos que viajan ocultos hasta Confirmar sean los validados: sin los espacios de los extremos y sin datos que el formulario no tiene.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 paso 3; CO-123; D-441, D-444, D-450</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos del alta: nombres &quot;Carlos&quot;, apellido &quot;Benítez&quot;, DNI &quot;28456789&quot;, correo &quot;carlos.benitez@correo.com&quot; y teléfono &quot;3758421100&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Aceptar con los datos válidos.</td></tr><tr><td>2</td><td>Enviar Aceptar con los datos válidos, los nombres &quot; Carlos &quot;, el DNI &quot; 28456789 &quot; y, además, el dato &quot;baja&quot; con el valor 1.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Se pregunta ¿Está seguro de que quiere dar de alta al cliente Carlos Benítez (28.456.789)?, con los botones Aceptar y Cancelar. No se registra ningún cliente, no se envía ningún correo y no se anuncia nada. Paso 2: viajan ocultos los nombres &quot;Carlos&quot;, el apellido &quot;Benítez&quot;, el DNI &quot;28456789&quot;, el correo y el teléfono; &quot;baja&quot; no viaja.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-869 — Cancelar de la confirmación del alta valida los datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-869)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar de la confirmación del alta valida los datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Cancelar vuelva al formulario con los datos validados y que, si llegan alterados, muestre el error en el dato, sin la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 secuencia alternativa 3; D-441, D-450</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos del alta: nombres &quot;Carlos&quot;, apellido &quot;Benítez&quot;, DNI &quot;28456789&quot;, correo &quot;carlos.benitez@correo.com&quot; y teléfono &quot;3758421100&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Cancelar con los datos válidos y los nombres &quot;  Carlos  &quot;.</td></tr><tr><td>2</td><td>Enviar Cancelar con los datos válidos y el DNI &quot;123&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se muestra el formulario con &quot;Carlos&quot; y los demás datos, sin errores ni la confirmación. Paso 2: el formulario con el error en el DNI. No se registra nada, no se envía ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-870 — Confirmar registra, envía el correo y anuncia

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-870)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar registra, envía el correo y anuncia</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Confirmar registre al cliente, le envíe el correo del registro, anuncie la operación y recargue la pantalla con el mensaje de éxito.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 pasos 6 a 8; CO-123; DSD CO-123; D-441, D-445, D-446, D-447, D-458</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos del alta: nombres &quot;Carlos&quot;, apellido &quot;Benítez&quot;, DNI &quot;28456789&quot;, correo &quot;carlos.benitez@correo.com&quot; y teléfono &quot;3758421100&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Confirmar con los datos válidos.</td></tr><tr><td>2</td><td>Pedir la pantalla de clientes (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se registra Carlos Benítez, activo, y la respuesta recarga la pantalla. Se envía un correo a carlos.benitez@correo.com con el asunto &quot;Bienvenido a Gama Ferretería&quot; y el cuerpo &quot;Hola Carlos, estás oficialmente registrado como cliente de Gama Ferretería. / Recibirás mediante este medio los avisos de nuestras promociones cuando se encuentren disponibles, teniendo la posibilidad de reservar productos de dichas promociones de forma remota. / Si en algún momento no querés seguir recibiendo notificaciones, comunicate con nosotros. / -Gama&quot; (los textos de D-458) Se anuncia &quot;Alta de cliente&quot; con el detalle &quot;Carlos Benítez&quot;. Paso 2: arriba de la lista, Cliente &quot;Carlos Benítez&quot; registrado con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-871 — Un dato inválido del alta se informa en su campo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-871)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un dato inválido del alta se informa en su campo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar con un dato inválido o un DNI repetido informe el error en su campo, sin la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 excepciones 4a, 4b y 5; D-431, D-441</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente &quot;Romero, Diego&quot; (DNI 40112334), dado de baja. Datos válidos del alta: nombres &quot;Carlos&quot;, apellido &quot;Benítez&quot;, DNI &quot;28456789&quot;, correo &quot;carlos.benitez@correo.com&quot; y teléfono &quot;3758421100&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Aceptar con los datos válidos y, uno por vez: los nombres vacíos; el apellido &quot;Benítez2&quot;; el DNI &quot;30.123.456&quot;; el correo &quot;carlos@localhost&quot;; el teléfono &quot;3758-421100&quot;; el DNI 40112334.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada caso muestra el formulario con el error en ese dato, con el mensaje del modelo: El nombre es obligatorio.; El apellido solo puede tener letras y espacios.; El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios.; El correo debe tener el formato nombre@dominio.extensión.; El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.; Ya existe un cliente con ese DNI: &quot;Romero, Diego&quot; (dado de baja). Ninguno pide la confirmación. No se registra nada, no se envía ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-872 — Al confirmar el alta, los datos ya no son válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-872)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar el alta, los datos ya no son válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si al confirmar el DNI ya lo tiene otro cliente (registrado mientras tanto), se vuelva al formulario con el error, sin registrar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 paso 5 y excepción 5; D-441</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos del alta: nombres &quot;Carlos&quot;, apellido &quot;Benítez&quot;, DNI &quot;28456789&quot;, correo &quot;carlos.benitez@correo.com&quot; y teléfono &quot;3758421100&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación con los datos válidos.</td></tr><tr><td>2</td><td>Registrar mientras tanto a &quot;López, María&quot; con el DNI 28456789.</td></tr><tr><td>3</td><td>Enviar Confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra el formulario con el error en el DNI: Ya existe un cliente con ese DNI: &quot;López, María&quot;. Carlos Benítez no se registra, no se envía ningún correo y no se anuncia el alta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-873 — Falla del correo del alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-873)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla del correo del alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el envío del correo falla, el cliente quede registrado y se avise que no fue notificado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 excepción 7; D-445, D-446</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria. El envío de correos falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos del alta: nombres &quot;Carlos&quot;, apellido &quot;Benítez&quot;, DNI &quot;28456789&quot;, correo &quot;carlos.benitez@correo.com&quot; y teléfono &quot;3758421100&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Confirmar con los datos válidos.</td></tr><tr><td>2</td><td>Pedir la pantalla de clientes (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Carlos Benítez queda registrado y se anuncia &quot;Alta de cliente&quot;. Paso 2: arriba de la lista, Cliente &quot;Carlos Benítez&quot; registrado con éxito. y No se pudo enviar el correo al cliente: no fue notificado de su registro.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-874 — Falla inesperada al registrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-874)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al registrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el registro falla de forma inesperada, no se registre nada, no se envíe el correo y se informe que no se pudo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109; D-445, D-447</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria. Guardar en la base falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos del alta: nombres &quot;Carlos&quot;, apellido &quot;Benítez&quot;, DNI &quot;28456789&quot;, correo &quot;carlos.benitez@correo.com&quot; y teléfono &quot;3758421100&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Confirmar con los datos válidos.</td></tr><tr><td>2</td><td>Pedir la pantalla de clientes (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no se registra ningún cliente ni se envía ningún correo; se anuncia la falla del &quot;Alta de cliente&quot;, y la respuesta recarga la pantalla. Paso 2: arriba de la lista, No se pudo registrar el cliente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 7. Modificación de cliente

#### CP-875 — El formulario de la modificación con los datos actuales

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-875)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El formulario de la modificación con los datos actuales</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón de modificar abra la ventana con los datos modificables precargados, sin el DNI.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-110 pasos 1 y 2; CO-124; DSD CO-124; D-442</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de la modificación de Carlos Benítez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se abre la ventana &quot;Modificar cliente&quot; con Nombres &quot;Carlos&quot;, Apellido &quot;Benítez&quot;, Correo &quot;carlos.benitez@correo.com&quot; y Teléfono &quot;3758421100&quot;; no tiene el DNI. Tiene los botones Aceptar y Cancelar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-876 — Cliente inexistente o dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-876)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cliente inexistente o dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación y la baja de un cliente que no existe o que está dado de baja se informen en la ventana, en cada paso, sin cambiar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-110 y CU-111 (precondición); DSD CO-126; D-449</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente &quot;Romero, Diego&quot; (DNI 40112334), dado de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario, Aceptar, Cancelar y Confirmar de la modificación de un cliente que no existe; lo mismo con Diego Romero.</td></tr><tr><td>2</td><td>Pedir la baja y confirmarla de un cliente que no existe; lo mismo con Diego Romero.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Para el que no existe se informa El cliente no existe.; para Diego Romero, El cliente ya está dado de baja. No cambia nada, no se envía ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-877 — Aceptar de la modificación pide la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-877)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar de la modificación pide la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar con datos válidos pida la confirmación con el nombre actual y el DNI, que los datos ocultos sean los validados y que no se modifique nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-110 paso 3; CO-125; D-442, D-444, D-450</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Aceptar de Carlos Benítez con los nombres &quot;  Juan Carlos  &quot;, su apellido, el correo &quot;jc.benitez@correo.com&quot;, su teléfono y, además, el DNI 99999999.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se pregunta ¿Está seguro de que quiere modificar al cliente Carlos Benítez (28.456.789)? Viajan ocultos los nombres &quot;Juan Carlos&quot;, el apellido, el correo y el teléfono; el DNI no viaja. Carlos Benítez no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-878 — Cancelar de la confirmación de la modificación valida los datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-878)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar de la confirmación de la modificación valida los datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Cancelar vuelva al formulario con los datos validados y que, si llegan alterados, muestre el error.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-110 secuencia alternativa 3; D-442, D-450</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Cancelar de Carlos Benítez con los nombres &quot;  Juan Carlos  &quot; y sus demás datos.</td></tr><tr><td>2</td><td>Enviar Cancelar con el teléfono &quot;abc&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el formulario con &quot;Juan Carlos&quot;, sin errores ni la confirmación. Paso 2: el formulario con el error en el teléfono. Carlos Benítez no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-879 — Confirmar modifica y anuncia

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-879)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar modifica y anuncia</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Confirmar guarde los cambios, anuncie la operación con el nombre nuevo y recargue la pantalla con el mensaje, sin enviar correos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-110 pasos 5 y 6; CO-125; DSD CO-125; D-442, D-445, D-447</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Confirmar de Carlos Benítez con los nombres Juan Carlos, el apellido Benítez Gil, el correo jc.benitez@correo.com y el teléfono 3758999888.</td></tr><tr><td>2</td><td>Pedir la pantalla de clientes (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: quedan guardados los cuatro datos; el DNI no cambia. La respuesta recarga la pantalla y se anuncia &quot;Modificación de cliente&quot; con el detalle &quot;Juan Carlos Benítez Gil&quot;. No se envía ningún correo. Paso 2: arriba de la lista, Cliente &quot;Juan Carlos Benítez Gil&quot; modificado con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-880 — Un dato inválido de la modificación se informa en su campo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-880)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un dato inválido de la modificación se informa en su campo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar con un dato inválido informe el error en su campo, sin la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-110 excepción 4; D-431, D-442</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Aceptar de Carlos Benítez con sus datos y, uno por vez: el apellido vacío; los nombres &quot;Carl0s&quot;; el correo &quot;carlos@[10.0.0.1]&quot;; el teléfono &quot;375842110&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada caso muestra el formulario con el error en ese dato, con el mensaje del modelo: El apellido es obligatorio.; El nombre solo puede tener letras y espacios.; El correo debe tener el formato nombre@dominio.extensión.; El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones. Ninguno pide la confirmación. Carlos Benítez no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-881 — Al confirmar la modificación, el cliente ya fue dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-881)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar la modificación, el cliente ya fue dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el cliente se dio de baja mientras tanto, Confirmar lo informe sin modificar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-110; D-430, D-442, D-449</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación de la modificación de Carlos Benítez.</td></tr><tr><td>2</td><td>Darlo de baja mientras tanto.</td></tr><tr><td>3</td><td>Enviar Confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa El cliente ya está dado de baja. Carlos Benítez no cambia y no se anuncia la modificación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-882 — Falla inesperada al modificar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-882)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al modificar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la modificación falla de forma inesperada, no cambie nada y se informe que no se pudo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-110; D-445, D-447</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria. Guardar en la base falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Confirmar de Carlos Benítez con los nombres Juan Carlos.</td></tr><tr><td>2</td><td>Pedir la pantalla de clientes (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Carlos Benítez no cambia; se anuncia la falla de la &quot;Modificación de cliente&quot;, y la respuesta recarga la pantalla. Paso 2: arriba de la lista, No se pudo modificar el cliente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 8. Baja de cliente

#### CP-883 — Pedir la baja muestra la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-883)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Pedir la baja muestra la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón de dar de baja pida la confirmación, con el aviso de lo que deja de recibir el cliente, sin dar de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-111 pasos 1 a 3; CO-126; DSD CO-126; D-443, D-444</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de Carlos Benítez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se pregunta ¿Está seguro de que quiere dar de baja al cliente Carlos Benítez (28.456.789)?, con el aviso El cliente dejará de recibir las notificaciones de promociones y de poder reservar productos. y los botones Aceptar y Cancelar. Carlos Benítez sigue activo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-884 — Un cliente con reservas pendientes no se da de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-884)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un cliente con reservas pendientes no se da de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el cliente tiene reservas pendientes, la ventana lo informe con sus códigos, sin la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-111 paso 2 y excepción 2; DSD CO-126; D-443</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100). Carlos Benítez tiene las reservas RVA-00000004 (Pendiente), RVA-00000002 (Anulada) y RVA-00000001 (Pendiente).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de Carlos Benítez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La ventana informa El cliente tiene reservas pendientes: RVA-00000001, RVA-00000004., sin el botón Aceptar. Carlos Benítez sigue activo, no se envía ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-885 — Confirmar da de baja, envía el correo y anuncia

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-885)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar da de baja, envía el correo y anuncia</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Confirmar dé de baja al cliente, le envíe el correo de la baja, anuncie la operación y recargue la pantalla, donde el cliente queda inactivo y sin botones.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-111 pasos 4 a 7; CO-127; DSD CO-127; D-443, D-445, D-446, D-447, D-458</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la baja de Carlos Benítez.</td></tr><tr><td>2</td><td>Pedir la pantalla de clientes (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Carlos Benítez queda dado de baja y la respuesta recarga la pantalla. Se envía un correo a carlos.benitez@correo.com con el asunto &quot;Baja de tu registro en Gama&quot; y el cuerpo &quot;Hola Carlos: / Te informamos que ya no estás registrado como cliente de Gama, así que no recibirás más avisos de nuevas promociones. / Muchas gracias por elegirnos. / -Gama&quot; (los textos de D-458) Se anuncia &quot;Baja de cliente&quot; con el detalle &quot;Carlos Benítez&quot;. Paso 2: arriba de la lista, Cliente &quot;Carlos Benítez&quot; dado de baja con éxito.; su fila dice Inactivo y no tiene los botones de modificar ni de dar de baja.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-886 — Lo que impide la baja se informa al confirmarla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-886)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que impide la baja se informa al confirmarla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el cliente tiene una reserva pendiente al confirmar (creada mientras tanto), se informe sin dar de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-111 excepción 2; CO-127; D-443</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de Carlos Benítez.</td></tr><tr><td>2</td><td>Crear mientras tanto la reserva RVA-00000001 (Pendiente) de Carlos Benítez.</td></tr><tr><td>3</td><td>Confirmar la baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La ventana informa El cliente tiene reservas pendientes: RVA-00000001. Carlos Benítez sigue activo, no se envía ningún correo y no se anuncia la baja.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-887 — Falla del correo de la baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-887)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla del correo de la baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el envío del correo falla, el cliente quede dado de baja y se avise que debe ser notificado por otro medio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-111 excepción 5; D-445, D-446</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria. El envío de correos falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la baja de Carlos Benítez.</td></tr><tr><td>2</td><td>Pedir la pantalla de clientes (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Carlos Benítez queda dado de baja y se anuncia &quot;Baja de cliente&quot;. Paso 2: arriba de la lista, Cliente &quot;Carlos Benítez&quot; dado de baja con éxito. y No se pudo enviar el correo al cliente: debe ser notificado por otro medio.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-888 — Falla inesperada al dar de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-888)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al dar de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la baja falla de forma inesperada, el cliente siga activo, no se envíe el correo y se informe que no se pudo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-111; D-445, D-447</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria. Guardar en la base falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la baja de Carlos Benítez.</td></tr><tr><td>2</td><td>Pedir la pantalla de clientes (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Carlos Benítez sigue activo y no se envía ningún correo; se anuncia la falla de la &quot;Baja de cliente&quot;, y la respuesta recarga la pantalla. Paso 2: arriba de la lista, No se pudo dar de baja el cliente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 9. Datos alterados al confirmar

#### CP-889 — Confirmar con datos alterados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-889)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar con datos alterados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Confirmar vuelva a validar lo recibido: datos inválidos vuelven al formulario con el error, y los datos que el formulario no tiene se ignoran.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-441, D-442, D-450</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100). Datos válidos del alta: nombres &quot;Carlos&quot;, apellido &quot;Benítez&quot;, DNI &quot;28456789&quot;, correo &quot;carlos.benitez@correo.com&quot; y teléfono &quot;3758421100&quot;.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Confirmar del alta con los datos válidos, el DNI 30123456 y el correo &quot;x@localhost&quot;.</td></tr><tr><td>2</td><td>Enviar Confirmar del alta con los datos válidos, el DNI 30123457 y, además, el dato &quot;baja&quot; con el valor 1.</td></tr><tr><td>3</td><td>Enviar Confirmar de la modificación de Carlos Benítez con sus datos y, además, el DNI 99999999.</td></tr><tr><td>4</td><td>Enviar Confirmar de la modificación de Carlos Benítez con sus datos y el teléfono &quot;abc&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el formulario con el error en el correo; no se registra nada. Paso 2: se registra un cliente activo con el DNI 30123457. Paso 3: Carlos Benítez se guarda con su DNI 28456789, sin cambios. Paso 4: el formulario con el error en el teléfono; Carlos Benítez no cambia. Se envía un solo correo (el del alta del paso 2).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 10. Apertura del enlace de reserva

#### CP-908 — La página de un descuento por plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-908)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La página de un descuento por plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el enlace abra, sin iniciar sesión, la página de reserva con la promoción y sus productos, y que abrirla no registre ni gaste nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-113 pasos 2 y 3; CO-131; D-466, D-468, D-469</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra, sin pedir iniciar sesión y sin la barra lateral del sistema, la página &quot;Realizar reserva&quot; con la línea &quot;Promoción &quot;Verano&quot;: 20 % de descuento hasta el 31/03/2026&quot; y la tabla con las columnas Nombre, Precio, Desc. %, Precio c. descuento, Disponible, Cantidad a reservar, Total y ¿Reservar?. Las filas, por nombre: &quot;Caja de tornillos 6x40&quot;, $2.240,00, 20 %, $1.792,00, 30; y &quot;Caja de tornillos 8x60&quot;, $1.050,32, 20 %, $840,26, 12. Debajo, los botones &quot;Realizar reserva&quot; y &quot;Cancelar&quot;. No se registra ninguna reserva y el enlace sigue sin usar. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-909 — La página de un descuento por expiración

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-909)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La página de un descuento por expiración</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la línea de la promoción de un descuento por expiración, con un renglón por cada lote dentro de la anticipación, y lo disponible: la suma de esos lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-113 paso 3; D-468, D-469</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 10/11/2026 10:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, precio de venta 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 20 unidades que vencen el 15/11/2026, 10 que vencen el 12/11/2026 y 30 que vencen el 30/12/2026. Existe un enlace de Carlos Benítez para Vencimiento latex, enviado el 10/11/2026 a las 09:00, sin usar. Existe el fraccionado expirable CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot; (por peso, precio de venta 89,60 el kg, stock 100 kg) con el descuento por expiración &quot;Vto cemento suelto&quot; (40 %, 5 días de anticipación) y lotes de 37,5 kg que vencen el 12/11/2026 y 62,5 kg que vencen el 30/12/2026, y un enlace de Carlos Benítez para Vto cemento suelto, enviado el 10/11/2026 a las 09:00, sin usar.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace de Vencimiento latex.</td></tr><tr><td>2</td><td>Abrir el enlace de Vto cemento suelto.</td></tr><tr><td>3</td><td>Dejar el lote de LAT004 que vence el 12/11/2026 con 1 unidad (el stock queda en 51) y abrir el enlace de Vencimiento latex.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la línea &quot;Promoción &quot;Vencimiento latex&quot;: 25 % de descuento&quot; y debajo, en este orden, &quot;10 unidades de este producto vencerán el 12/11&quot; y &quot;20 unidades de este producto vencerán el 15/11&quot; (el lote del 30/12 no aparece); la fila &quot;Latex interior 4 L&quot;, $2.240,00, 25 %, $1.680,00, disponible 30 (no el stock, 60). Paso 2: &quot;37,5 kg de este producto vencerán el 12/11&quot; (el lote del 30/12 no aparece); la fila $89,60 el kg, 40 %, $53,76 el kg, disponible 37,5 kg (no el stock, 100 kg). Paso 3: &quot;1 unidad de este producto vencerá el 12/11&quot;; disponible 21.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-910 — Productos que no se muestran

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-910)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Productos que no se muestran</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la página muestre los productos del descuento ordenados por nombre, sin los dados de baja, los que no tienen precio de venta y los que no tienen unidades disponibles.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-113 paso 3; D-469</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código. Verano incluye también ARA001 &quot;Arandela plana 8 mm&quot; (precio 150,00, stock 100), TOR003 &quot;Caja de tornillos 10x80&quot; (dado de baja), TOR004 &quot;Caja de tornillos 4x30&quot; (sin precio de venta: 0,00) y TOR005 &quot;Caja de tornillos 5x50&quot; (stock 0).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La tabla tiene tres filas, en este orden: Arandela plana 8 mm, Caja de tornillos 6x40 y Caja de tornillos 8x60. TOR003, TOR004 y TOR005 no aparecen.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-911 — Un enlace que no es válido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-911)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un enlace que no es válido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un código que no existe, el de un correo que no salió o el de un cliente dado de baja muestren el mismo mensaje, sin la tabla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-131; D-467</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la dirección con un código que no existe.</td></tr><tr><td>2</td><td>Marcar el enlace como no enviado y abrirlo.</td></tr><tr><td>3</td><td>Volver a marcarlo como enviado, dar de baja a Carlos Benítez y abrirlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los tres casos la página muestra solo &quot;El enlace no es válido.&quot;, sin la tabla ni los botones. No se registra ninguna reserva y el enlace sigue sin usar. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-912 — Un enlace vencido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-912)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un enlace vencido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el enlace valga hasta 24 horas después del envío, inclusive, y que después muestre que expiró.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-113 (precondición); CO-131; D-467</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace el 16/02/2026 a las 09:00 (24 horas justas).</td></tr><tr><td>2</td><td>Abrirlo el 16/02/2026 a las 09:01.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se muestra la tabla. Paso 2: la página muestra solo &quot;El enlace expiró: pasaron más de 24 horas desde su envío.&quot;, sin la tabla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-913 — Un enlace ya utilizado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-913)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un enlace ya utilizado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un enlace usado muestre que ya se utilizó, también cuando además está vencido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-113 (precondición); CO-131; D-467</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código. El enlace se usó el 15/02/2026 a las 09:30.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace el 15/02/2026 a las 10:00.</td></tr><tr><td>2</td><td>Abrirlo el 17/02/2026 a las 10:00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos casos la página muestra solo &quot;El enlace ya fue utilizado para realizar una reserva.&quot;, sin la tabla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-914 — La promoción ya no está disponible

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-914)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La promoción ya no está disponible</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el descuento ya no se aplica o no le queda ningún producto para reservar, la página lo informe sin la tabla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-113 paso 3; D-467, D-469</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. Fecha y hora de referencia: 10/11/2026 10:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código. Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, precio de venta 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 20 unidades que vencen el 15/11/2026, 10 que vencen el 12/11/2026 y 30 que vencen el 30/12/2026. Existe un enlace de Carlos Benítez para Vencimiento latex, enviado el 10/11/2026 a las 09:00, sin usar.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desactivar Verano y abrir su enlace.</td></tr><tr><td>2</td><td>Volver a activarlo, dejar sin stock a TOR001 y TOR002 y abrir el enlace.</td></tr><tr><td>3</td><td>Dar de baja Verano y abrir el enlace.</td></tr><tr><td>4</td><td>Dejar a LAT004 con 30 unidades, todas en el lote que vence el 30/12/2026 (fuera de la anticipación), y abrir el enlace de Vencimiento latex.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los cuatro casos la página muestra solo &quot;La promoción ya no está disponible.&quot;, sin la tabla. No se registra ninguna reserva y el enlace sigue sin usar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 11. La tabla y el script

#### CP-915 — Valores iniciales y datos para el script

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-915)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Valores iniciales y datos para el script</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica cómo empieza la tabla y que la página traiga lo que usa el script para habilitar las cantidades y calcular los totales, sin depender de otros sitios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-469, D-470, D-477</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada fila empieza con la casilla sin marcar y la cantidad en 1, bloqueada; el Total de cada fila es el de una unidad ($1.792,00 y $840,26), y debajo de la tabla dice &quot;Total de la reserva: $0,00&quot;. La página carga el script `reservar.js`; cada fila lleva para el script su precio de venta y su porcentaje (y, en una expiración, sus lotes). El formulario lleva el token de seguridad (CSRF). La página no carga nada de otros sitios: sus estilos y scripts son del sistema.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 12. Validación de la reserva

#### CP-916 — Sin productos seleccionados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-916)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin productos seleccionados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Realizar reserva sin ningún producto marcado lo informe sin pedir la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-113 excepción 5; CO-133; D-471</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace.</td></tr><tr><td>2</td><td>Tocar Realizar reserva sin marcar ningún producto.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra la tabla con el error &quot;Seleccioná al menos un producto.&quot; arriba de ella. No se pide la confirmación. No se registra ninguna reserva y el enlace sigue sin usar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-917 — Cantidad vacía, en 0 o negativa

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-917)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cantidad vacía, en 0 o negativa</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la cantidad de un producto marcado sea obligatoria y mayor a 0, con el error en su fila.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-113 paso 5 y excepción 5; CO-132; D-471</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Marcar TOR001 con la cantidad vacía y tocar Realizar reserva.</td></tr><tr><td>2</td><td>Marcarlo con 0.</td></tr><tr><td>3</td><td>Marcarlo con -2.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: en la fila de TOR001, &quot;La cantidad es obligatoria.&quot; Pasos 2 y 3: &quot;La cantidad debe ser mayor a 0.&quot; La fila sigue marcada, con la cantidad escrita. No se pide la confirmación. No se registra ninguna reserva y el enlace sigue sin usar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-918 — Cantidades enteras y con decimales

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-918)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cantidades enteras y con decimales</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que solo un producto que se vende por peso admita decimales, y hasta dos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-113 paso 5; D-471</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código. Existe el fraccionado expirable CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot; (por peso, precio de venta 89,60 el kg, stock 100 kg) con el descuento por expiración &quot;Vto cemento suelto&quot; (40 %, 5 días de anticipación) y lotes de 37,5 kg que vencen el 12/11/2026 y 62,5 kg que vencen el 30/12/2026, y un enlace de Carlos Benítez para Vto cemento suelto, enviado el 10/11/2026 a las 09:00, sin usar.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En el enlace de Verano, marcar TOR001 con 2,5 y tocar Realizar reserva.</td></tr><tr><td>2</td><td>En el enlace de Vto cemento suelto, marcar CEM001F con 0,5.</td></tr><tr><td>3</td><td>Marcarlo con 1,255.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;La cantidad de este producto debe ser entera.&quot; Paso 2: se pide la confirmación. Paso 3: &quot;La cantidad admite hasta dos decimales.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-919 — Más de lo disponible

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-919)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Más de lo disponible</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la cantidad no supere lo disponible: el stock en un plazo y las unidades de los lotes dentro de la anticipación en una expiración.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-113 excepción 5; D-469, D-471</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. Fecha y hora de referencia: 10/11/2026 10:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código. Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, precio de venta 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 20 unidades que vencen el 15/11/2026, 10 que vencen el 12/11/2026 y 30 que vencen el 30/12/2026. Existe un enlace de Carlos Benítez para Vencimiento latex, enviado el 10/11/2026 a las 09:00, sin usar. Existe el fraccionado expirable CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot; (por peso, precio de venta 89,60 el kg, stock 100 kg) con el descuento por expiración &quot;Vto cemento suelto&quot; (40 %, 5 días de anticipación) y lotes de 37,5 kg que vencen el 12/11/2026 y 62,5 kg que vencen el 30/12/2026, y un enlace de Carlos Benítez para Vto cemento suelto, enviado el 10/11/2026 a las 09:00, sin usar.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En el enlace de Verano, marcar TOR002 con 13 y tocar Realizar reserva.</td></tr><tr><td>2</td><td>Marcarlo con 12.</td></tr><tr><td>3</td><td>En el enlace de Vencimiento latex, marcar LAT004 con 31.</td></tr><tr><td>4</td><td>En el enlace de Vto cemento suelto, marcar CEM001F con 38.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;No hay unidades suficientes: hay 12.&quot; Paso 2: se pide la confirmación. Paso 3: &quot;No hay unidades suficientes: hay 30.&quot; (aunque el stock es 60). Paso 4: &quot;No hay unidades suficientes: hay 37,5 kg.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-920 — Las filas sin marcar y los datos ajenos se ignoran

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-920)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las filas sin marcar y los datos ajenos se ignoran</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la cantidad de una fila sin marcar y los datos que el formulario no tiene no se tengan en cuenta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-471</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Marcar TOR001 con 2, dejar TOR002 sin marcar con la cantidad &quot;abc&quot; y tocar Realizar reserva.</td></tr><tr><td>2</td><td>Repetirlo enviando además un campo desconocido.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos casos se pide la confirmación, solo con TOR001, sin errores.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-921 — Los datos de la promoción cambiaron

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-921)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los datos de la promoción cambiaron</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si cambió el precio o el porcentaje de un producto marcado, o si ya no se ofrece, la reserva no siga y la tabla se muestre con los datos actuales.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-469, D-472</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace; después, cambiar el precio de venta de TOR001 a 2300,00, y tocar Realizar reserva con TOR001 marcado con 2.</td></tr><tr><td>2</td><td>Abrir el enlace; después, cambiar el porcentaje de Verano a 25 %, y repetirlo.</td></tr><tr><td>3</td><td>Abrir el enlace; después, dar de baja TOR002, y tocar Realizar reserva con TOR002 marcado.</td></tr><tr><td>4</td><td>Abrir el enlace; después, cambiar el precio de venta de TOR002 (sin marcar), y tocar Realizar reserva con TOR001 marcado.</td></tr><tr><td>5</td><td>Tocar Realizar reserva con TOR001 marcado, pero enviando un precio mostrado distinto del actual.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1, 2, 3 y 5: se muestra la tabla con los datos actuales y el aviso &quot;Los datos de la promoción cambiaron. Revisá tu reserva y volvé a enviarla.&quot; (en el paso 1, TOR001 a $2.300,00; en el 3, sin TOR002); los productos que siguen en la tabla conservan la marca y la cantidad. No se pide la confirmación. Paso 4: se pide la confirmación (cambió un producto no marcado). No se registra ninguna reserva y el enlace sigue sin usar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 13. Confirmación y registro de la reserva

#### CP-922 — Realizar reserva pide la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-922)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Realizar reserva pide la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con los datos válidos, se pida la confirmación con el total, sin registrar nada, y que Cancelar la cierre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-113 paso 4; D-473</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Marcar TOR001 con 2 y TOR002 con 3 y tocar Realizar reserva.</td></tr><tr><td>2</td><td>Tocar Cancelar en la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se abre la confirmación &quot;¿Estás seguro de que querés realizar la reserva?&quot; con &quot;Total: $6.104,77&quot; y los botones Aceptar y Cancelar; lleva los productos y las cantidades validados. Paso 2: se cierra la confirmación y queda la tabla. No se registra ninguna reserva y el enlace sigue sin usar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-923 — Aceptar registra la reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-923)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar registra la reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar registre la reserva, gaste el enlace, muestre el mensaje de éxito y lo anuncie, y que el enlace no sirva más.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79; CU-113 paso 6; RNF-09; D-474, D-476, D-479</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Marcar TOR001 con 2 y TOR002 con 3, tocar Realizar reserva y Aceptar.</td></tr><tr><td>2</td><td>Volver a abrir el enlace.</td></tr><tr><td>3</td><td>Volver a enviar el mismo Aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se registra la reserva RVA-00000001 de Carlos Benítez, pendiente, del 15/02/2026 10:00, con subtotal $7.630,96, descuento $1.526,19 y total $6.104,77 (los items, en CP-930); el enlace queda usado el 15/02/2026 a las 10:00. La página muestra solo &quot;¡Listo, Carlos! Tu reserva RVA-00000001 quedó registrada. Te esperamos en Gama para retirarla. Tu reserva queda disponible durante 48 horas.&quot; (la última frase, por D-944), con &quot;Carlos&quot; resaltado, y debajo &quot;Ya podés cerrar esta pestaña&quot;, sin botones. Se anuncia, como una operación del sistema (sin usuario): &quot;Nueva reserva&quot;, con el detalle &quot;RVA-00000001 de Carlos Benítez (28.456.789)&quot;, realizada. Paso 2: la página muestra &quot;El enlace ya fue utilizado para realizar una reserva.&quot;. Paso 3: muestra &quot;El enlace ya fue utilizado para realizar una reserva.&quot; y no se registra otra reserva.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-924 — Al aceptar, algo cambió

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-924)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al aceptar, algo cambió</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar vuelva a controlar todo con los datos del momento: si algo cambió, no registra, no gasta el enlace y muestra la tabla actual.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79 excepción 3; D-467, D-472, D-474</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación con TOR001 2 y TOR002 3; cambiar el stock de TOR002 a 2; tocar Aceptar.</td></tr><tr><td>2</td><td>Pedirla otra vez con TOR001 2; cambiar el precio de venta de TOR001; tocar Aceptar.</td></tr><tr><td>3</td><td>Pedirla otra vez con TOR001 2; desactivar Verano; tocar Aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la tabla con &quot;No hay unidades suficientes: hay 2.&quot; en la fila de TOR002. Paso 2: la tabla actual con el aviso &quot;Los datos de la promoción cambiaron. Revisá tu reserva y volvé a enviarla.&quot;. Paso 3: &quot;La promoción ya no está disponible.&quot;. En ningún caso se registra una reserva ni se anuncia algo, y el enlace sigue sin usar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-925 — El enlace deja de valer entre los pasos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-925)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El enlace deja de valer entre los pasos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los controles del enlace se repitan al pedir la confirmación y al aceptar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-131; D-467</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace y tocar Realizar reserva con TOR001 2 el 16/02/2026 a las 09:01.</td></tr><tr><td>2</td><td>Pedir la confirmación con TOR001 2; mientras tanto, usar el enlace desde otra pestaña con TOR002 1; tocar Aceptar.</td></tr><tr><td>3</td><td>Pedir la confirmación con TOR001 2; dar de baja a Carlos Benítez; tocar Aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;El enlace expiró: pasaron más de 24 horas desde su envío.&quot; Paso 2: &quot;El enlace ya fue utilizado para realizar una reserva.&quot;; queda solo la reserva de la otra pestaña. Paso 3: &quot;El enlace no es válido.&quot;; no se registra ninguna reserva.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-926 — Falla inesperada al registrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-926)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al registrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una falla inesperada al guardar se informe, sin registrar nada ni gastar el enlace, y se anuncie como falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-476</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada. Hay un oyente de prueba en el anuncio de operaciones. El guardado de la reserva falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación con TOR001 2 y tocar Aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La página muestra &quot;No se pudo registrar la reserva. Intentá nuevamente.&quot; No se registra ninguna reserva y el enlace sigue sin usar. Se anuncia &quot;Nueva reserva&quot; como falla, con el detalle &quot;Carlos Benítez (28.456.789)&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-927 — Aceptar con datos alterados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-927)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar con datos alterados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar vuelva a validar lo recibido, aunque se haya alterado después de la confirmación, también con valores que no se pueden leer como números.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-471, D-472, D-473</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Aceptar con TOR001 y la cantidad 50.</td></tr><tr><td>2</td><td>Enviar Aceptar con un producto que no está en la promoción (TOR009) marcado.</td></tr><tr><td>3</td><td>Enviar Aceptar sin ningún producto marcado.</td></tr><tr><td>4</td><td>Enviar Aceptar con TOR001 y la cantidad &quot;abc&quot;, y después con &quot;NaN&quot;.</td></tr><tr><td>5</td><td>Enviar Aceptar con TOR001 y la cantidad &quot;1e999999&quot; (un número enorme).</td></tr><tr><td>6</td><td>Enviar Aceptar con TOR001 2 y el precio mostrado &quot;abc&quot;, y después &quot;NaN&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la tabla con &quot;No hay unidades suficientes: hay 30.&quot; en TOR001. Paso 2: la tabla con el aviso &quot;Los datos de la promoción cambiaron. Revisá tu reserva y volvé a enviarla.&quot; Paso 3: la tabla con &quot;Seleccioná al menos un producto.&quot; Paso 4: en los dos casos, &quot;La cantidad debe ser un número.&quot; en TOR001. Paso 5: &quot;No hay unidades suficientes: hay 30.&quot;, sin ninguna falla. Paso 6: en los dos casos, el aviso &quot;Los datos de la promoción cambiaron. Revisá tu reserva y volvé a enviarla.&quot; No se registra ninguna reserva y el enlace sigue sin usar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-936 — Algo cambia justo antes de registrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-936)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Algo cambia justo antes de registrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si algo cambia entre la validación de Aceptar y el registro de la reserva (otro cliente se lleva el stock, cambia un precio o el cliente es dado de baja), la página muestre la tabla actual con el error o el mensaje del enlace, sin registrar nada ni gastar el enlace.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79 excepción 3; D-467, D-472, D-474, D-479</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada. Hay un oyente de prueba en el anuncio de operaciones. El cambio se hace en la base justo antes del registro, después de la validación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Aceptar con TOR001 2 y TOR002 3; justo antes del registro, el stock de TOR002 baja a 2.</td></tr><tr><td>2</td><td>Enviar Aceptar con TOR001 2; justo antes del registro, el precio de venta de TOR001 cambia a 2300,00.</td></tr><tr><td>3</td><td>Enviar Aceptar con TOR001 2; justo antes del registro, Carlos Benítez es dado de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la tabla actual con &quot;No hay unidades suficientes: hay 2.&quot; en la fila de TOR002. Paso 2: la tabla actual, con TOR001 a $2.300,00, y el aviso &quot;Los datos de la promoción cambiaron. Revisá tu reserva y volvé a enviarla.&quot; Paso 3: &quot;El enlace no es válido.&quot;, sin la tabla. En ningún caso hay un error del servidor ni se anuncia algo. No se registra ninguna reserva y el enlace sigue sin usar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 14. Cancelar

#### CP-928 — Cancelar no gasta el enlace

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-928)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar no gasta el enlace</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Cancelar no registre nada ni gaste el enlace, que informe hasta cuándo se puede volver a usar, y que respete los controles del enlace.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-467, D-475</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace y tocar Cancelar.</td></tr><tr><td>2</td><td>Volver a abrir el enlace.</td></tr><tr><td>3</td><td>Usar el enlace (registrar una reserva) y abrir la dirección de Cancelar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la página muestra solo &quot;No se realizó ninguna reserva. Podés volver a usar el enlace hasta el 16/02/2026 a las 09:00.&quot; y debajo &quot;Ya podés cerrar esta pestaña&quot;; no se registra nada, el enlace sigue sin usar y no se anuncia nada. Paso 2: se muestra la tabla. Paso 3: &quot;El enlace ya fue utilizado para realizar una reserva.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 15. Seguridad de la página

#### CP-929 — Sin el token de seguridad se rechaza

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-929)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el token de seguridad se rechaza</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los envíos de la página se rechacen sin el token CSRF, aunque no haya sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-477</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada. La verificación del token CSRF está activa (como en el navegador).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Realizar reserva con TOR001 2 sin el token.</td></tr><tr><td>2</td><td>Enviar Aceptar con TOR001 2 sin el token.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos envíos se rechazan (acceso prohibido). No se registra ninguna reserva y el enlace sigue sin usar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 16. El enlace reemplazado

#### CP-1140 — La página de un enlace reemplazado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1140)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La página de un enlace reemplazado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la página muestre que el enlace fue reemplazado al abrirlo y en cada paso, también si el aviso nuevo llega mientras el cliente la tiene abierta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-113; D-467; D-582</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot;, el descuento por plazo activo &quot;Verano&quot; (20 %, con TOR001 y TOR002 con stock) y su enlace &quot;codigo-anterior&quot;, enviado el 15/02/2026 a las 9:00.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la página del enlace anterior.</td></tr><tr><td>2</td><td>Registrar un enlace nuevo de Verano para Carlos (10:00).</td></tr><tr><td>3</td><td>Con la página abierta, pedir la confirmación de 2 unidades de TOR001 con el enlace anterior, y después aceptarla y cancelarla.</td></tr><tr><td>4</td><td>Abrir la página del enlace nuevo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se muestra la tabla. Paso 3: en los tres pedidos se muestra solo el mensaje El enlace ya no es válido: te enviamos uno más nuevo para esta promoción., sin la tabla, y no se registra ninguna reserva. Paso 4: se muestra la tabla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 17. El DNI y el teléfono demasiado largos

#### CP-1280 — El DNI y el teléfono demasiado largos en el alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1280)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El DNI y el teléfono demasiado largos en el alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que en el formulario del alta un DNI o un teléfono más largos que el tope de la base muestren solo el mensaje del formato, cada uno en su dato.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 excepción 4b; D-427; D-678</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos del alta: nombres &quot;Carlos&quot;, apellido &quot;Benítez&quot;, DNI &quot;28456789&quot;, correo &quot;carlos.benitez@correo.com&quot; y teléfono &quot;3758421100&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Aceptar con los datos válidos y el DNI &quot;1234567890123456&quot; (16 dígitos).</td></tr><tr><td>2</td><td>Enviar Aceptar con los datos válidos y el teléfono &quot;387412345678901234567&quot; (21 dígitos).</td></tr><tr><td>3</td><td>Enviar Aceptar con los dos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el formulario muestra solo El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios. en el DNI. Paso 2: solo El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones. en el teléfono. Paso 3: los dos, cada uno en su dato. En ninguno aparece el mensaje del tope de la columna (&quot;Asegúrese de que este valor tenga como máximo…&quot;) ni se pide la confirmación. No se registra nada, no se envía ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 18. Reactivación de cliente

#### CP-1342 — Pedir la reactivación muestra la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1342)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Pedir la reactivación muestra la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón Reactivar pida la confirmación, con el aviso de lo que vuelve a recibir el cliente, sin reactivarlo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-127 pasos 1 a 3; CO-136; DSD CO-136; D-746</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos, de darlos de baja y de reactivarlos). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100), dado de baja, y el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, juan.perez@gmail.com, teléfono 3874123456).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la reactivación de Carlos Benítez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se pregunta ¿Está seguro de que quiere reactivar al cliente Carlos Benítez (28.456.789)?, con el aviso El cliente volverá a recibir las notificaciones de promociones y a poder reservar productos. y los botones Aceptar (que envía a la reactivación de Carlos Benítez) y Cancelar. Carlos Benítez sigue dado de baja; no se envía ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1343 — Aceptar reactiva, envía el correo y anuncia

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1343)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar reactiva, envía el correo y anuncia</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar reactive al cliente, le envíe el correo, anuncie la operación y recargue la pantalla, donde el cliente queda activo, con sus botones.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-127 pasos 4 y 5; CO-137; DSD CO-137; D-746</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos, de darlos de baja y de reactivarlos). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100), dado de baja, y el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, juan.perez@gmail.com, teléfono 3874123456).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar la reactivación de Carlos Benítez.</td></tr><tr><td>2</td><td>Pedir la pantalla de clientes (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Carlos Benítez queda activo y la respuesta recarga la pantalla. Se envía un correo a carlos.benitez@correo.com con el asunto &quot;Reactivación de tu registro en Gama&quot; y el cuerpo &quot;Hola Carlos: / Te informamos que volviste a estar registrado como cliente de Gama, así que vas a recibir de nuevo los avisos de nuevas promociones. / -Gama&quot;. Se anuncia &quot;Reactivación de cliente&quot; con el detalle &quot;Carlos Benítez&quot;. Paso 2: arriba de la lista, Cliente &quot;Carlos Benítez&quot; reactivado con éxito.; su fila dice Activo y tiene los botones de modificar y de dar de baja, sin el de reactivar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1344 — Los clientes que no se reactivan

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1344)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los clientes que no se reactivan</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un cliente activo, uno que no existe y uno reactivado mientras tanto no se reactiven, en ninguno de los dos pasos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-136 precondición; DSD CO-136; D-746</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos, de darlos de baja y de reactivarlos). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100), dado de baja, y el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, juan.perez@gmail.com, teléfono 3874123456).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la reactivación de Juan Pérez y aceptarla.</td></tr><tr><td>2</td><td>Lo mismo con un cliente que no existe.</td></tr><tr><td>3</td><td>Pedir la reactivación de Carlos Benítez; antes de aceptar, otro usuario lo reactiva; aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 3: El cliente no está dado de baja. Paso 2: El cliente no existe. En ninguno se envía un correo ni se anuncia nada por el pedido rechazado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1346 — Falla del correo de la reactivación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1346)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla del correo de la reactivación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el envío del correo falla, el cliente quede reactivado y se avise que debe ser notificado por otro medio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-127 secuencia alternativa 4; D-746</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos, de darlos de baja y de reactivarlos). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria. El envío de correos falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100), dado de baja, y el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, juan.perez@gmail.com, teléfono 3874123456).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar la reactivación de Carlos Benítez.</td></tr><tr><td>2</td><td>Pedir la pantalla de clientes (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Carlos Benítez queda activo y se anuncia &quot;Reactivación de cliente&quot;. Paso 2: arriba de la lista, Cliente &quot;Carlos Benítez&quot; reactivado con éxito. y No se pudo enviar el correo al cliente: debe ser notificado por otro medio.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1347 — Falla inesperada al reactivar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1347)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al reactivar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la reactivación falla de forma inesperada, el cliente siga dado de baja, no se envíe el correo y se informe que no se pudo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-127; RNF-10; D-746</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos, de darlos de baja y de reactivarlos). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria. Guardar en la base falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100), dado de baja, y el cliente activo &quot;Pérez, Juan&quot; (DNI 30123456, juan.perez@gmail.com, teléfono 3874123456).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar la reactivación de Carlos Benítez.</td></tr><tr><td>2</td><td>Pedir la pantalla de clientes (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Carlos Benítez sigue dado de baja y no se envía ningún correo; se anuncia la falla de la &quot;Reactivación de cliente&quot;, y la respuesta recarga la pantalla. Paso 2: arriba de la lista, No se pudo reactivar el cliente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 19. Caja blanca de las operaciones (D-921)

#### CP-1650 — Al registrar el alta, otro usuario registró el mismo DNI

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1650)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al registrar el alta, otro usuario registró el mismo DNI</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el modelo rechaza el alta que el formulario aceptó (otro usuario registró el mismo DNI en ese instante), se vuelva al formulario con el error en el DNI, sin registrar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja blanca (camino 8 del alta)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-109 paso 5 y excepción 5; D-441, D-921</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los clientes, de darlos de alta, de modificarlos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos del alta: nombres &quot;Carlos&quot;, apellido &quot;Benítez&quot;, DNI &quot;28456789&quot;, correo &quot;carlos.benitez@correo.com&quot; y teléfono &quot;3758421100&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Confirmar con los datos válidos, mientras otro usuario registra a &quot;López, María&quot; con el DNI 28456789 entre la validación del formulario y el registro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se recarga la pantalla. El formulario muestra el error en el DNI: Ya existe un cliente con ese DNI: &quot;López, María&quot;. Carlos Benítez no se registra, no se envía ningún correo y no se anuncia el alta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1651 — El registro rechaza la reserva y el enlace tampoco vale

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1651)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El registro rechaza la reserva y el enlace tampoco vale</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el registro rechaza la reserva y, al volver a abrir el enlace para mostrar la tabla, el enlace ya no vale, la página muestre el mensaje del enlace, sin registrar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja blanca (camino 17 de la reserva)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79 excepción 3; D-467, D-472, D-474, D-921</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada. Hay un oyente de prueba en el anuncio de operaciones. Los cambios se hacen en la base: el del stock, justo antes del registro; la baja del cliente, justo después de que el registro rechaza la reserva.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789). Existen los empaquetados TOR001 &quot;Caja de tornillos 6x40&quot; (por unidades, precio de venta 2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (por unidades, precio de venta 1050,32, stock 12), y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe un enlace de Carlos Benítez para Verano, enviado el 15/02/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar Aceptar con TOR001 2 y TOR002 3; justo antes del registro, el stock de TOR002 baja a 2, y justo después del rechazo, Carlos Benítez es dado de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La página muestra solo &quot;El enlace no es válido.&quot;, sin la tabla ni un error del servidor. No se registra ninguna reserva, el enlace sigue sin usar y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 20. El enlace con unidades reservadas (D-944)

#### CP-1691 — El encabezado y lo disponible con unidades reservadas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1691)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El encabezado y lo disponible con unidades reservadas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la página muestre en cada lote sus unidades libres y en lo disponible el tope del stock.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelos de clientes, ventas, descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79 paso 1; D-474, D-943, D-944</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 10/11/2026 10:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com). Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, precio de venta 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. LAT004 tiene además el plazo &quot;Pinturas&quot; (10 %, del 01/11 al 30/11). Existen las reservas pendientes de Carlos Benítez, del 10/11/2026 a las 09:00: RVA-00000004, de 5 unidades de LAT004 con Vencimiento latex, del lote del 12/11/2026, y RVA-00000005, de 40 unidades de LAT004 con Pinturas (sin lote). Existe un enlace de Carlos Benítez para Vencimiento latex, enviado el 10/11/2026 a las 09:00, sin usar; la prueba conoce su código.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la página del enlace.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El encabezado muestra &quot;5 unidades de este producto vencerán el 12/11&quot; y &quot;20 unidades de este producto vencerán el 15/11&quot;. LAT004 tiene 15 disponibles (60 en stock menos 45 reservadas).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 21. Recorrido completo de los casos de uso (D-950)

#### CP-1705 — Recorrido completo del alta de una reserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1705)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo del alta de una reserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica lo que hace el sistema con la solicitud de reserva de un cliente: controla las unidades disponibles (sin las de otras reservas), registra la reserva pendiente con sus datos, gasta el enlace y lo anuncia, sin cambiar el stock.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos de clientes, ventas, descuentos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-79; CU-113 paso 6; RNF-09; D-465, D-472, D-479, D-928, D-943, D-944, D-950</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. No hay sesión iniciada. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (1050,32, stock 12) y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789) y su enlace para Verano, enviado el 15/02/2026 a las 09:00, sin usar; y la reserva pendiente RVA-00000001 de Laura Fernández, del 15/02/2026 a las 09:30, de 4 unidades de TOR002 con Verano.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Carlos abre el enlace, marca TOR001 con 2 y TOR002 con 3, toca &quot;Realizar reserva&quot; y &quot;Aceptar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Antes de registrar, la página ofrecía TOR002 con 8 disponibles (12 − 4 reservadas, D-943). Se registra RVA-00000002 de Carlos Benítez, &quot;Pendiente&quot;, del 15/02/2026 10:00, con subtotal 7630,96, descuento 1526,19 y total 6104,77, y dos items con Verano (20 %) y la copia del nombre, el código y el tipo de cada producto; el stock no cambia (30 y 12); TOR002 queda con 5 disponibles; el enlace queda usado; la página muestra el mensaje de la reserva registrada (D-944); se anuncia &quot;Nueva reserva&quot;, realizada, sin usuario.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1708 — Recorrido completo de la notificación de una promoción

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1708)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de la notificación de una promoción</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la notificación de una promoción de principio a fin: un descuento que entra en vigencia al darse de alta por la pantalla envía a cada cliente activo un correo con los productos, los precios, la fecha límite y su propio enlace de reserva, registra los enlaces y lo anuncia.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos, tareas y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-112; CU-87; RNF-06, RNF-08, RNF-09; D-456, D-457, D-459, D-460, D-582, D-950</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. Hay una sesión iniciada con una empleada (puede dar de alta descuentos por plazo). Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 40) y los clientes Carlos Benítez y Laura Fernández, activos, y Ana Gómez, dada de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta por la pantalla el plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con TOR001: &quot;Guardar&quot; y &quot;Confirmar&quot;.</td></tr><tr><td>2</td><td>Abrir el enlace del correo de Carlos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: sale un correo a Carlos y otro a Laura (no a Ana, D-456), con el asunto de la promoción, TOR001 con el precio antes ($2.240,00) y ahora ($1.792,00), la fecha límite 31/03/2026 y un enlace de reserva propio; queda guardado un enlace por cliente, enviado y sin usar; se anuncia &quot;Notificación de promoción&quot;, realizada (2 de 2 clientes). Paso 2: el enlace abre la página de la reserva de Verano con TOR001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1709 — Recorrido completo de la reserva de productos del cliente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1709)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de la reserva de productos del cliente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la reserva del cliente de principio a fin: recibe el correo de la promoción, abre su enlace, elige los productos y las cantidades, confirma y el enlace deja de valer.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos de clientes, ventas y descuentos, y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-113; CU-112; RNF-09; D-465 a D-478, D-582, D-944, D-950</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. Carlos no tiene sesión. Los correos quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) y TOR002 &quot;Caja de tornillos 8x60&quot; (1050,32, stock 12) y el plazo activo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con los dos. Existe el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Se envía la promoción de Verano; Carlos abre el enlace de su correo.</td></tr><tr><td>2</td><td>Marcar TOR001 con 2 y tocar &quot;Realizar reserva&quot;.</td></tr><tr><td>3</td><td>Tocar &quot;Aceptar&quot;.</td></tr><tr><td>4</td><td>Volver a abrir el enlace.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la página muestra la promoción con su fecha límite y, de cada producto, el precio, el descuento, el precio con descuento y lo disponible (TOR001: 30; TOR002: 12). Paso 2: se pide la confirmación con el total; no se registra nada. Paso 3: queda registrada la reserva pendiente RVA-00000001 de Carlos con 2 TOR001; la página muestra el mensaje de la reserva registrada (D-944). Paso 4: la página informa que el enlace ya fue utilizado; no se registra otra reserva.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 22. El rendimiento del alta (D-1297)

#### CP-2274 — El alta de un cliente en menos de 5 segundos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2274)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta de un cliente en menos de 5 segundos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con la base cargada, el alta de un cliente responda en menos de 5 segundos (RNF-12).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Rendimiento (integración: vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-12; el alta de cliente; D-1297 (en docs/general/pruebas/PRUEBAS_general.md)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El volumen de D-1297, cargado con las operaciones del sistema antes de medir: 1000 productos empaquetados (REN0001 a REN1000, &quot;Caja de tornillos 6x40 n.º 1&quot; a &quot;n.º 1000&quot;, precio de compra 100,00 más su número, stock 1000), 500 ventas en los dos meses terminados, 200 clientes, 100 proveedores (Distribuidora Pérez S.R.L., ventas@perez.com.ar, con un catálogo de los 1000 productos a 90,00), 1000 logs (el alta de cada producto) y 100 usuarios activos (la gerente Gabriela Gómez y 99 empleados), más la cuenta pendiente de María Gómez. Una sesión de la gerente. Los correos quedan en memoria; las tareas se ejecutan en el momento; los archivos van a una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Carlos Benítez, DNI 28456789, carlos.benitez@correo.com, 3758421100.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar los datos en &quot;Agregar cliente&quot; y tocar &quot;Aceptar&quot;: se pide la confirmación.</td></tr><tr><td>2</td><td>Tocar &quot;Confirmar&quot; y medir el tiempo hasta la respuesta, con lo que dispara (correos, anuncios y tareas).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: menos de 5 segundos. Carlos queda registrado, le llega el correo de bienvenida y la pantalla se recarga.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

### 4.1 Casos en orden numérico

| CP | Título | Sección |
|---|---|---|
| CP-851 | Sin el permiso de ver los clientes | 1 |
| CP-852 | Botón del menú según el permiso | 1 |
| CP-853 | Muestra todos los clientes, ordenados por apellido y nombre | 2 |
| CP-854 | Datos de cada cliente | 2 |
| CP-855 | Paginación y total | 2 |
| CP-857 | Sin resultados | 2 |
| CP-858 | Buscar por nombre o apellido | 3 |
| CP-859 | Buscar por DNI | 3 |
| CP-860 | Búsqueda sin botón | 3 |
| CP-862 | Búsqueda con datos alterados | 4 |
| CP-863 | Sin sesión se pide iniciar sesión | 5 |
| CP-864 | Botones según los permisos y el estado | 5 |
| CP-865 | Sin el permiso se informa que no tiene acceso | 5 |
| CP-866 | El formulario del alta | 6 |
| CP-867 | Aceptar pide la confirmación sin registrar | 6 |
| CP-869 | Cancelar de la confirmación del alta valida los datos | 6 |
| CP-870 | Confirmar registra, envía el correo y anuncia | 6 |
| CP-871 | Un dato inválido del alta se informa en su campo | 6 |
| CP-872 | Al confirmar el alta, los datos ya no son válidos | 6 |
| CP-873 | Falla del correo del alta | 6 |
| CP-874 | Falla inesperada al registrar | 6 |
| CP-875 | El formulario de la modificación con los datos actuales | 7 |
| CP-876 | Cliente inexistente o dado de baja | 7 |
| CP-877 | Aceptar de la modificación pide la confirmación | 7 |
| CP-878 | Cancelar de la confirmación de la modificación valida los datos | 7 |
| CP-879 | Confirmar modifica y anuncia | 7 |
| CP-880 | Un dato inválido de la modificación se informa en su campo | 7 |
| CP-881 | Al confirmar la modificación, el cliente ya fue dado de baja | 7 |
| CP-882 | Falla inesperada al modificar | 7 |
| CP-883 | Pedir la baja muestra la confirmación | 8 |
| CP-884 | Un cliente con reservas pendientes no se da de baja | 8 |
| CP-885 | Confirmar da de baja, envía el correo y anuncia | 8 |
| CP-886 | Lo que impide la baja se informa al confirmarla | 8 |
| CP-887 | Falla del correo de la baja | 8 |
| CP-888 | Falla inesperada al dar de baja | 8 |
| CP-889 | Confirmar con datos alterados | 9 |
| CP-908 | La página de un descuento por plazo | 10 |
| CP-909 | La página de un descuento por expiración | 10 |
| CP-910 | Productos que no se muestran | 10 |
| CP-911 | Un enlace que no es válido | 10 |
| CP-912 | Un enlace vencido | 10 |
| CP-913 | Un enlace ya utilizado | 10 |
| CP-914 | La promoción ya no está disponible | 10 |
| CP-915 | Valores iniciales y datos para el script | 11 |
| CP-916 | Sin productos seleccionados | 12 |
| CP-917 | Cantidad vacía, en 0 o negativa | 12 |
| CP-918 | Cantidades enteras y con decimales | 12 |
| CP-919 | Más de lo disponible | 12 |
| CP-920 | Las filas sin marcar y los datos ajenos se ignoran | 12 |
| CP-921 | Los datos de la promoción cambiaron | 12 |
| CP-922 | Realizar reserva pide la confirmación | 13 |
| CP-923 | Aceptar registra la reserva | 13 |
| CP-924 | Al aceptar, algo cambió | 13 |
| CP-925 | El enlace deja de valer entre los pasos | 13 |
| CP-926 | Falla inesperada al registrar | 13 |
| CP-927 | Aceptar con datos alterados | 13 |
| CP-928 | Cancelar no gasta el enlace | 14 |
| CP-929 | Sin el token de seguridad se rechaza | 15 |
| CP-936 | Algo cambia justo antes de registrar | 13 |
| CP-1140 | La página de un enlace reemplazado | 16 |
| CP-1280 | El DNI y el teléfono demasiado largos en el alta | 17 |
| CP-1342 | Pedir la reactivación muestra la confirmación | 18 |
| CP-1343 | Aceptar reactiva, envía el correo y anuncia | 18 |
| CP-1344 | Los clientes que no se reactivan | 18 |
| CP-1346 | Falla del correo de la reactivación | 18 |
| CP-1347 | Falla inesperada al reactivar | 18 |
| CP-1650 | Al registrar el alta, otro usuario registró el mismo DNI | 19 |
| CP-1651 | El registro rechaza la reserva y el enlace tampoco vale | 19 |
| CP-1691 | El encabezado y lo disponible con unidades reservadas | 20 |
| CP-1705 | Recorrido completo del alta de una reserva | 21 |
| CP-1708 | Recorrido completo de la notificación de una promoción | 21 |
| CP-1709 | Recorrido completo de la reserva de productos del cliente | 21 |
| CP-2274 | El alta de un cliente en menos de 5 segundos | 22 |

### 4.2 Sección → casos

| Sección | CP |
|---|---|
| 1. Acceso a la pantalla de clientes | CP-851, CP-852 |
| 2. Lista de clientes | CP-853, CP-854, CP-855, CP-857 |
| 3. Búsqueda por nombre o apellido y por DNI | CP-858, CP-859, CP-860 |
| 4. Datos enviados controlados con formularios | CP-862 |
| 5. Acceso a las operaciones de los clientes | CP-863, CP-864, CP-865 |
| 6. Alta de cliente | CP-866, CP-867, CP-869, CP-870, CP-871, CP-872, CP-873, CP-874 |
| 7. Modificación de cliente | CP-875, CP-876, CP-877, CP-878, CP-879, CP-880, CP-881, CP-882 |
| 8. Baja de cliente | CP-883, CP-884, CP-885, CP-886, CP-887, CP-888 |
| 9. Datos alterados al confirmar | CP-889 |
| 10. Apertura del enlace de reserva | CP-908, CP-909, CP-910, CP-911, CP-912, CP-913, CP-914 |
| 11. La tabla y el script | CP-915 |
| 12. Validación de la reserva | CP-916, CP-917, CP-918, CP-919, CP-920, CP-921 |
| 13. Confirmación y registro de la reserva | CP-922, CP-923, CP-924, CP-925, CP-926, CP-927, CP-936 |
| 14. Cancelar | CP-928 |
| 15. Seguridad de la página | CP-929 |
| 16. El enlace reemplazado | CP-1140 |
| 17. El DNI y el teléfono demasiado largos | CP-1280 |
| 18. Reactivación de cliente | CP-1342, CP-1343, CP-1344, CP-1346, CP-1347 |
| 19. Caja blanca de las operaciones | CP-1650, CP-1651 |
| 20. El enlace con unidades reservadas | CP-1691 |
| 21. Recorrido completo de los casos de uso | CP-1705, CP-1708, CP-1709 |
| 22. El rendimiento del alta | CP-2274 |

### 4.3 Elemento de la documentación → casos

| Elemento | CP |
|---|---|
| CU-79 | CP-923, CP-924, CP-936, CP-1651, CP-1691, CP-1705 |
| CU-109 | CP-863, CP-866, CP-867, CP-869, CP-870, CP-871, CP-872, CP-873, CP-874, CP-1280, CP-1650 |
| CU-110 | CP-875, CP-876, CP-877, CP-878, CP-879, CP-880, CP-881, CP-882 |
| CU-111 | CP-863, CP-876, CP-883, CP-884, CP-885, CP-886, CP-887, CP-888 |
| CU-112 | CP-1708 |
| CU-113 | CP-908, CP-909, CP-910, CP-912, CP-913, CP-914, CP-916, CP-917, CP-918, CP-919, CP-922, CP-923, CP-1140, CP-1709 |
| CU-114 | CP-851, CP-853, CP-855, CP-858, CP-860, CP-863 |
| CU-115 | CP-851, CP-853, CP-855, CP-859, CP-860, CP-863 |
| CU-127 | CP-864, CP-865, CP-1342, CP-1343, CP-1346, CP-1347 |
| CO-122 | CP-866 |
| CO-123 | CP-867, CP-870 |
| CO-124 | CP-875 |
| CO-125 | CP-877, CP-879 |
| CO-126 | CP-876, CP-883, CP-884 |
| CO-127 | CP-885, CP-886 |
| CO-131 | CP-908, CP-911, CP-912, CP-913, CP-925 |
| CO-132 | CP-917 |
| CO-133 | CP-916 |
| CO-136 | CP-1342, CP-1344 |
| CO-137 | CP-1343 |
| RF-20 | CP-851, CP-852, CP-864, CP-865 |
| RF-21 | CP-851, CP-852, CP-864, CP-865 |
| RNF-09 | CP-923 |
| RNF-10 | CP-1347 |
| DSD | CP-870, CP-875, CP-876, CP-879, CP-883, CP-884, CP-885, CP-1342, CP-1343, CP-1344 |
| D-427 | CP-1280 |
| D-430 | CP-881 |
| D-431 | CP-871, CP-880 |
| D-434 | CP-853, CP-854 |
| D-435 | CP-858, CP-859, CP-860, CP-862 |
| D-436 | CP-855, CP-857, CP-862 |
| D-437 | CP-851, CP-852, CP-863 |
| D-438 | CP-864 |
| D-439 | CP-862 |
| D-440 | CP-860 |
| D-441 | CP-866, CP-867, CP-869, CP-870, CP-871, CP-872, CP-889, CP-1650 |
| D-442 | CP-875, CP-877, CP-878, CP-879, CP-880, CP-881, CP-889 |
| D-443 | CP-883, CP-884, CP-885, CP-886 |
| D-444 | CP-867, CP-877, CP-883 |
| D-445 | CP-870, CP-873, CP-874, CP-879, CP-882, CP-885, CP-887, CP-888 |
| D-446 | CP-870, CP-873, CP-885, CP-887 |
| D-447 | CP-870, CP-874, CP-879, CP-882, CP-885, CP-888 |
| D-448 | CP-863, CP-864, CP-865 |
| D-449 | CP-876, CP-881 |
| D-450 | CP-867, CP-869, CP-877, CP-878, CP-889 |
| D-451 | CP-863 |
| D-452 | CP-864 |
| D-458 | CP-870, CP-885 |
| D-466 | CP-908 |
| D-467 | CP-911, CP-912, CP-913, CP-914, CP-924, CP-925, CP-928, CP-936, CP-1140, CP-1651 |
| D-468 | CP-908, CP-909 |
| D-469 | CP-908, CP-909, CP-910, CP-914, CP-915, CP-919, CP-921 |
| D-470 | CP-915 |
| D-471 | CP-916, CP-917, CP-918, CP-919, CP-920, CP-927 |
| D-472 | CP-921, CP-924, CP-927, CP-936, CP-1651 |
| D-473 | CP-922, CP-927 |
| D-474 | CP-923, CP-924, CP-936, CP-1651, CP-1691 |
| D-475 | CP-928 |
| D-476 | CP-923, CP-926 |
| D-477 | CP-915, CP-929 |
| D-479 | CP-923, CP-936 |
| D-582 | CP-1140 |
| D-678 | CP-1280; CP-1279 (en PRUEBAS_clientes_modelos.md) |
| D-746 | CP-864, CP-865, CP-1342, CP-1343, CP-1344, CP-1346, CP-1347 |
| D-747 | CP-864 |
| D-921 | CP-1650, CP-1651 |
| D-943 | CP-1691 |
| D-944 | CP-923, CP-1691 |
| D-950 | CP-1705, CP-1708, CP-1709 |
| RNF-12 | CP-2274 |
| D-1297 (en docs/general/pruebas/PRUEBAS_general.md) | CP-2274 |
