# Pruebas — Modelo del módulo de Proveedores

| | |
|---|---|
| **Módulo** | Gestión de proveedores (modelo) |
| **Alcance de esta versión** | Paso 1 del plan del módulo (D-766, D-795): todo el modelo del módulo. `Proveedor`, con las reglas de sus datos, el correo único, el alta, la modificación, los pendientes del proveedor y la baja lógica (CU-28 a CU-30, CO-32 a CO-36); y las tablas de las consultas de disponibilidad y del catálogo (`Consulta`, `RespuestaProveedor`, `ItemConsulta`, `CatalogoPrecios`, `ItemCatalogoPrecios`, `ArchivoExcel`), con sus reglas, unicidades y borrados. Paso 4: el catálogo de precios: la lectura del archivo, su procesamiento, el alta y la modificación con el archivo, el rendimiento (RNF-12) y la limpieza de los temporales (D-825 a D-843), con las pruebas agregadas por la mutación 4 (D-845). Paso 5: los catálogos que llegan por correo: la revisión de la casilla, el remitente, los adjuntos, las fallas, el bloqueo, la tarea y el comando (D-847 a D-856). Paso 7: el estado Errónea de la consulta y la cantidad máxima del item (D-897). |
| **Código de pruebas** | `apps/proveedores/tests/test_models.py` (secciones 1 a 4), `apps/proveedores/tests/test_tablas.py` (secciones 5 a 10), `apps/proveedores/tests/test_catalogo.py` (secciones 11 a 15, con `catalogos.py`, que arma los archivos), `apps/proveedores/tests/test_buzon.py` (sección 16, con la casilla simulada), `apps/proveedores/tests/conftest.py`. Las ventanas del paso 4, en [PRUEBAS_proveedores_pantallas.md](PRUEBAS_proveedores_pantallas.md) |
| **Documentos relacionados** | [Dependencias_externas_inventario.md](../../Inventario/pruebas/Dependencias_externas_inventario.md) (DEP-02 y DEP-05, los puntos de contacto de proveedores con inventario) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-1386 y D-766 en adelante). "Resultado obtenido" y "Estado" se completan después de implementar: los del paso 1, desde las fases verdes 1 y 2 de proveedores (CP-1438 se rehízo en la mutación 1, D-797); los del paso 4, desde la fase verde 5; los del paso 5, desde la fase verde 7 y la mutación 6. CP-1418 y CP-1428 cambian con el paso 7 (D-897): desde la fase verde 13 y la mutación 12.

---

## 1. Estrategia

- **Qué se prueba (paso 1, proveedor).** Las reglas de cada dato (D-767 a D-770), el correo único (D-771), el alta, la modificación, los pendientes y la baja (D-772, D-774), el estado del proveedor y las operaciones simultáneas (D-773) y los mensajes (D-776).
- **Qué se prueba (paso 1, tablas).** Que cada tabla guarde sus datos, los obligatorios, los largos, las opciones, los valores válidos y límite, las reglas que relacionan sus datos (D-780 a D-793), las unicidades y los borrados (D-794). Cada valor que la validación rechaza también lo rechaza la base; los errores se verifican por el dato en el que se informan, no por su texto, como en ventas.
- **Cómo.** Pruebas unitarias del modelo sobre la base de prueba (D-779). Las operaciones se usan como las usará la pantalla; "guardar sin validar" escribe directamente en la base, para verificar que la base rechace un correo repetido aunque la validación no se ejecute.
- **Valores.** Cada regla se prueba con valores válidos e inválidos, incluidos los límites (10 y 15 dígitos del teléfono, 50 caracteres del nombre, 80 del correo y de la dirección) y los caracteres que parecen válidos pero no lo son (dígitos de otros sistemas, el dominio localhost, una dirección IP).
- **Pedidos pendientes.** Son del módulo de pedidos, que todavía no existe: se simula su punto de contacto (D-775), como en inventario (D-43).
- **Consultas, respuestas, items, catálogos y archivos.** Se guardan directamente en la base, con los nombres del modelo relacional (D-778): sus operaciones son de otros pasos.
- **Operaciones simultáneas.** Se ejecutan con dos conexiones a la base: la segunda corre en otro hilo y se verifica que espere a que termine la primera.

---

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-766 | **Plan del módulo** (aprobado por el autor, 14/11/2026). 1: el modelo de `Proveedor`. 2: la lista con la búsqueda por nombre (CU-31). 3: las pantallas de alta, modificación y baja, sin el catálogo (CU-28 a CU-30). 4: el catálogo de precios: sus modelos, la lectura del archivo, la comparación con el anterior y la carga desde el alta y la modificación (CU-27, RF-08, RF-09, RNF-12). 5: los catálogos recibidos por correo (CU-27). 6: consultar y descargar el catálogo (CU-36). 7: el modelo de las consultas de disponibilidad. 8: la consulta manual (CU-32). 9: la respuesta del proveedor (CU-33). 10: el cierre y la comparación (CU-34). 11: la consulta automática (CU-35). 12: ver una consulta y los pendientes de un proveedor (CU-37, CU-41). 13: el gráfico y aplicar un precio de compra (CU-38 a CU-40). 14: el admin y los datos de ejemplo. Lo que depende de pedidos (la baja, el pedido desde la comparación, el pedido automático, los pedidos pendientes) usa puntos de contacto en `apps/pedidos/servicios.py`, que el módulo de pedidos completa después. La respuesta del proveedor se guarda desde una página del sistema y no vuelve por correo. Un catálogo nuevo cambia solo el catálogo interno del proveedor, nunca el inventario (el precio del inventario cambia solo con CU-40). Los catálogos se aceptan en .xlsx y .csv. Los cambios al TF están en la sección 5. Modificado por D-795 (el paso 1 define todo el modelo; 13 pasos). |
| D-767 | **Teléfono y dirección opcionales** (CU-28 paso 2; respuesta del autor, 14/11/2026). El modelo relacional los marca NOT NULL: sin dato se guardan como texto vacío, así la columna sigue siendo NOT NULL y el modelo relacional no cambia. Un dato con solo espacios queda vacío. La dirección es texto libre, sin los espacios de los extremos. |
| D-768 | **Nombre** (CU-28 paso 4; respuesta del autor, 14/11/2026). Obligatorio, cualquier texto (letras, números y signos, como &quot;Distribuidora Pérez S.R.L.&quot;), sin los espacios de los extremos. No es único: dos proveedores pueden llamarse igual. |
| D-769 | **Correo** (CU-28 pasos 4 y 5; respuesta del autor, 14/11/2026). Obligatorio. El formato nombre@dominio.extensión se controla como en clientes (D-426): el validador de correos de Django, sin el dominio &quot;localhost&quot; y rechazando una dirección IP como dominio. Se guarda como se escribió, sin los espacios de los extremos. Es único **sin distinguir mayúsculas** (en el paso 5 el sistema reconoce al proveedor por el correo que envía el catálogo); la base también lo impide. La restricción solo prohíbe un dominio llamado localhost en el correo: el sistema se prueba igual en la PC (respuesta del autor). |
| D-770 | **Teléfono y largos máximos** (CU-28 paso 4; modelo relacional; respuesta del autor, 14/11/2026). El teléfono, como en clientes (D-425): entre 10 y 15 dígitos del 0 al 9, sin espacios, guiones ni signos, sin los espacios de los extremos; no es único. El nombre, hasta 50 caracteres; el correo y la dirección, hasta 80. Un teléfono más largo que el tope de la base informa solo el mensaje del formato (como D-678). |
| D-771 | **Correo de un proveedor dado de baja** (CU-28 paso 5; respuesta del autor, 14/11/2026, opción a). La baja es lógica: el correo de un proveedor dado de baja sigue registrado y el alta con ese correo se rechaza, nombrando al proveedor y aclarando que está dado de baja. No hay un caso de uso para reactivar proveedores; si se agrega más adelante, resuelve este caso. Ante dos altas simultáneas con el mismo correo, la segunda informa el mismo error del correo repetido, no un error de la base (como D-428). |
| D-772 | **Operaciones** (DSD de CO-32 a CO-36; respuesta del autor, 14/11/2026). `Proveedor.crear(nombre, correo, direccion, telefono)` registra y devuelve el proveedor; `proveedor.modificar(nombre, direccion, telefono)` modifica sin el correo, que no se cambia (CU-29 paso 3), y devuelve el proveedor; `proveedor.consultas_pendientes()` devuelve las consultas de disponibilidad pendientes en las que participa, ordenadas por código (la &quot;obtenerConsultasDisponibilidadPendientes&quot; del DSD de CO-35; propuesta en las pruebas, aprobada); `proveedor.dar_baja()` lo da de baja de forma lógica, conservando sus datos y su historial (CU-30 paso 5). Los datos inválidos se informan todos juntos, cada uno en su dato, y no se guarda nada. El archivo del catálogo se suma al alta y a la modificación en el paso 4. |
| D-773 | **Estado del proveedor** (CU-29, CU-30; respuesta del autor, 14/11/2026; como D-430). No se modifica ni se da de baja un proveedor dado de baja. La modificación y la baja se hacen en una transacción, con el proveedor bloqueado y releído: dos operaciones simultáneas sobre el mismo proveedor se hacen de a una, y la segunda ve el estado que dejó la primera. |
| D-774 | **La baja con pendientes** (CU-30 paso 2 y secuencia alternativa 2; CO-36; DSD de CO-35; respuestas del autor, 14/11/2026). La baja se rechaza si el proveedor tiene pedidos pendientes (D-775) o consultas de disponibilidad pendientes, listándolos. Una consulta está pendiente mientras nadie respondió, o no respondieron todos los consultados y no pasaron las 48 horas: es su estado &quot;Pendiente&quot;. Cuenta para el proveedor aunque él ya haya respondido, y también si ya pasaron las 48 horas pero la consulta sigue pendiente (la tarea que la cierra todavía no corrió): mientras siga pendiente puede terminar en un pedido a él. Las consultas de otros proveedores no cuentan. Con D-795, las tablas de las consultas se crean en este mismo paso. |
| D-775 | **Punto de contacto con pedidos** (DSD de CO-35: &quot;obtenerPedidosPendientes&quot;; respuesta del autor, 14/11/2026). `pedidos_pendientes_del_proveedor(proveedor)` en `apps/pedidos/servicios.py` devuelve los códigos de los pedidos pendientes del proveedor. Provisorio hasta implementar el módulo de pedidos: devuelve la lista vacía (como D-679). Lo usa también CU-37 (paso 12). En las pruebas se simula donde lo usa el modelo de proveedores; la respuesta provisoria no se prueba (no es el funcionamiento final). |
| D-776 | **Mensajes** (aprobados por el autor, 14/11/2026; los de clientes adaptados, D-431). El nombre es obligatorio.; El correo es obligatorio.; El correo debe tener el formato nombre@dominio.extensión.; El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.; El nombre no puede superar los 50 caracteres.; El correo no puede superar los 80 caracteres.; La dirección no puede superar los 80 caracteres.; Ya existe un proveedor con ese correo: &quot;Nombre&quot;. (con (dado de baja) si lo está); El proveedor ya está dado de baja.; El proveedor tiene pedidos o consultas de disponibilidad pendientes: PED-…, CON-00000003. (primero los pedidos, como los devuelve pedidos; después las consultas, por código). |
| D-777 | **Los datos de los proveedores no se cifran** (RNF-14; respuesta del autor, 14/11/2026). Son datos de contacto de empresas; cifrarlos impediría buscar por nombre y controlar el correo único. Se quita &quot;proveedores&quot; de RNF-14 (sección 5). |
| D-778 | **Consultas de disponibilidad: lo que necesita el paso 1** (modelo relacional; respuestas del autor, 14/11/2026). `Consulta`: `cod_consulta`, `usuario`, `fecha_hora_creacion`, `fecha_hora_expiracion`, `mensaje` y `estado`. `RespuestaProveedor`: `proveedor`, `consulta`, `precio_total_consulta` y `estado` (&quot;Pendiente&quot; o &quot;Respondida&quot;). Los estados, en un `TextChoices` de la clase, como en `Venta`. `cod_consulta` es nuevo (cambio del modelo relacional): texto de hasta 30 caracteres, único, con el formato CON- y ocho dígitos (CON-00000001), el siguiente al más alto, como `cod_venta` y `cod_reserva`. El enum `estado_consulta` no está definido en el modelo relacional: sus valores son &quot;Pendiente&quot; y &quot;Finalizada&quot; (D-783). |
| D-779 | **Cómo se prueba.** Pruebas unitarias del modelo sobre la base de prueba. Las consultas, las respuestas, los items, los catálogos y los archivos de los casos se guardan directamente en la base, porque sus operaciones son de otros pasos. El punto de contacto con pedidos se simula (D-775). Las operaciones simultáneas se ejecutan con dos conexiones: la segunda corre en otro hilo y se verifica que espere a que termine la primera, como en clientes. El caso de la consulta vencida que sigue pendiente fija la hora del sistema después del vencimiento. |
| D-780 | **Quién inicia la consulta** (CU-32, CU-35; modelo relacional; respuestas del autor, 14/11/2026). La consulta manual tiene siempre su usuario. La automática (CU-35) la inicia el sistema: no tiene usuario (cambio del modelo relacional: `id_usuario` puede quedar vacío). Se agrega `es_automatica` (sí/no): CU-34 termina la automática en un pedido automático y CU-35 no repite una automática pendiente del mismo producto (cambio del modelo relacional). Se controla en el modelo y en la base. |
| D-781 | **Mensaje de la consulta** (CU-32 pasos 5 y 6; respuesta del autor, 14/11/2026). En la manual es obligatorio, de hasta 200 caracteres; la automática no tiene mensaje. Se controla en el modelo y en la base. |
| D-782 | **Vencimiento de la consulta** (CU-32 paso 7, CU-35 paso 3, RF-07; respuesta del autor, 14/11/2026). `fecha_hora_expiracion` es siempre la creación más 48 horas exactas. Se controla en el modelo y en la base. |
| D-783 | **Estados de la consulta** (respuesta del autor, 14/11/2026; completa D-778). &quot;Pendiente&quot; (esperando respuestas) y &quot;Finalizada&quot; (respondieron todos o pasaron las 48 horas). No se guarda si terminó en un pedido: el pedido queda registrado en su módulo. Es el enum `estado_consulta` que falta en el modelo relacional. |
| D-784 | **El enlace de la respuesta** (CU-32 paso 7, CU-33, CO-128; respuesta del autor, 14/11/2026; como `EnlaceReserva`, D-459). Cada `RespuestaProveedor` guarda la huella SHA-256 del código de su enlace (`codigo_enlace`, 64 caracteres, única), si el correo salió (`enviado`) y la fecha y hora de la respuesta (`fecha_hora_respuesta`). Sus estados son &quot;Pendiente&quot; y &quot;Respondida&quot;: el enlace está usado cuando la respuesta está respondida. Una respuesta respondida tiene su fecha y hora; una pendiente, no. Cambio del modelo relacional. |
| D-785 | **Proveedor al que no le llegó el correo** (CU-32 excepción 7; respuesta del autor, 14/11/2026). Queda registrado con su respuesta como no enviada y no cuenta como pendiente de respuesta: la consulta no espera 48 horas a quien nunca recibió el correo. Se prueba en los pasos de la consulta y del cierre. |
| D-786 | **Un proveedor por consulta** (respuesta del autor, 14/11/2026). La base impide dos respuestas del mismo proveedor en la misma consulta (cambio del modelo relacional). |
| D-787 | **Precio total de la respuesta** (CU-34 paso 2; respuesta del autor, 14/11/2026). `precio_total_consulta` es la suma de los precios totales de los productos que el proveedor tiene disponibles; queda vacío mientras no responde, y también si respondió que no tiene nada disponible: queda **sin oferta** y no se tiene en cuenta en el análisis (D-796). Importe de hasta 99.999.999,99, con dos decimales, no negativo. La suma la calcula la respuesta (paso 8); el modelo controla que una respuesta pendiente no tenga precio. |
| D-788 | **Items de la consulta** (modelo relacional; CO-40; respuestas del autor, 14/11/2026). Cada item pertenece a la respuesta de un proveedor, como en el modelo relacional: cada proveedor tiene sus propios items con sus precios, y los productos y cantidades son los mismos en todas las respuestas de la consulta. CO-40, que lo asocia a la consulta, se corrige en el TF. La cantidad solicitada es entera y mayor que 0; un producto aparece una sola vez por respuesta (cambio del modelo relacional); el producto es empaquetado (el modelo relacional lo une a `ProductoEmpaquetado`, D-51). |
| D-789 | **Precios del item según la disponibilidad** (CU-33 pasos 3 y 5; CO-129; respuestas del autor, 14/11/2026). Sin responder (`hay_disponible` vacío): sin precios. Disponible: el precio unitario y el precio total son obligatorios, mayores que 0, con hasta dos decimales (hasta 99.999.999,99). No disponible: sin precios. En el modelo y en la base, un precio donde no corresponde es un error. En la respuesta del proveedor (paso 8) el campo del precio de un no disponible está bloqueado, y si igual llegara un precio, se ignora: no se guarda ni se informa un error. |
| D-790 | **Catálogo e inventario se relacionan por el código** (CU-35 paso 3, CU-39 pasos 2 y 3; respuesta del autor, 14/11/2026). El `cod_producto` de un item del catálogo es el código del producto en el inventario: el código identificatorio del fabricante, el mismo para un mismo producto (marca y modelo). No hay una referencia al producto: así, un item del catálogo cuyo producto no está en el inventario no queda sin nada a qué asociarse; se guarda en el catálogo como cualquier otro (RF-08) y queda relacionado cuando se da de alta un producto con ese código. |
| D-791 | **Items del catálogo** (modelo relacional; respuestas del autor, 14/11/2026). Uno por cada producto del archivo, creados al procesarlo (paso 4). Código obligatorio, de hasta 20 caracteres, único en cada catálogo (cambio del modelo relacional); precio de compra obligatorio (cambio del modelo relacional: un producto sin precio no sirve para comparar), no negativo, con dos decimales, hasta 99.999.999,99; nombre opcional, de hasta 300 caracteres (D-869; antes, 50 y, con D-846, 100). |
| D-792 | **Catálogo del proveedor** (modelo relacional; CU-36 precondición; respuesta del autor, 14/11/2026). Uno por proveedor. Se crea con el primer archivo (paso 4), no al dar de alta al proveedor. |
| D-793 | **Archivos del catálogo** (CU-27 paso 4, RF-08; respuestas del autor, 14/11/2026). El archivo se guarda en el servidor (`archivo` es su ruta, hasta 100 caracteres); `nombre_archivo`, hasta 100; `hash_sha256`, hasta 70; la fecha y hora de subida (`fecha_subida` pasa de fecha a fecha y hora); `mas_reciente` es sí/no (en lugar de char(1)), y un proveedor tiene un solo archivo más reciente (lo impide la base). Todos obligatorios. Se mantiene el nombre `ArchivoExcel`, aunque también acepta .csv. Dónde se guardan los archivos en la PC y en el servidor, en el paso 4. Cambios del modelo relacional. |
| D-794 | **Borrados** (respuesta del autor, 14/11/2026; como D-321). No se borra nada que esté referenciado: un proveedor con respuestas, catálogo o archivos; una consulta con respuestas; una respuesta con items; un catálogo con items; un producto en una consulta; el usuario de una consulta. La baja siempre es lógica. |
| D-795 | **El paso 1 define todo el modelo del módulo** (pedido del autor, 14/11/2026, como el paso 1 de ventas e IMPL-110 de usuarios; modifica D-766). El paso 1 crea las siete tablas (`Proveedor`, `Consulta`, `RespuestaProveedor`, `ItemConsulta`, `CatalogoPrecios`, `ItemCatalogoPrecios`, `ArchivoExcel`) con sus reglas, y las operaciones de `Proveedor`. Así la baja controla las consultas pendientes desde este paso. El plan queda en 13 pasos: 1 el modelo del módulo; 2 la lista; 3 alta, modificación y baja; 4 el procesamiento del catálogo; 5 los catálogos por correo; 6 consultar el catálogo; 7 la consulta manual; 8 la respuesta del proveedor; 9 el cierre y la comparación; 10 la consulta automática; 11 ver una consulta y los pendientes de un proveedor; 12 el gráfico y aplicar un precio; 13 el admin y los datos de ejemplo. |
| D-796 | **Cómo se ordenan las respuestas** (CU-34 paso 2, RF-07; respuesta del autor, 14/11/2026; para el paso 9). Primero tienen prioridad los proveedores con más productos disponibles de la consulta; entre los que tienen la misma cantidad, la respuesta más económica (el precio total menor). Un proveedor que no tiene nada disponible queda como sin oferta y no se tiene en cuenta en el análisis. Ejemplo: de cuatro proveedores, si dos tienen disponible un solo producto y los otros dos tienen más, la más económica se elige entre estos dos. Cambio de CU-34 y RF-07, que solo hablan de ordenar de la más a la menos económica. |
| D-797 | **Cierre de la mutación del paso 1** (respuestas del autor, 14/11/2026). CP-1438 se rehace en ocho casos: cada uno arma solo el dato que se borra y el único que lo usa, porque con todo armado junto otra relación impedía el borrado y no se notaba si una permitía borrar (M75, M76, M79, M80, M82). La restricción de la base sobre los estados de la respuesta se mantiene aunque sea redundante (la de los datos según el estado ya admite solo &quot;Pendiente&quot; y &quot;Respondida&quot;): su mutante (M52) queda como equivalente. |
| D-825 | **Las columnas del catálogo** (RNF-12: &quot;mapear la tabla&quot;; respuestas del autor, 14/11/2026). La fila 1 trae los títulos y los productos empiezan en la fila 2. Se buscan tres columnas por su título, sin distinguir mayúsculas ni tildes y en cualquier orden: el código (&quot;Codigo&quot; o &quot;Codigo del producto&quot;), el nombre (&quot;Nombre&quot; o &quot;Nombre del producto&quot;) y el precio (&quot;Precio&quot; o &quot;Precio unitario&quot;). Las columnas de más se ignoran. |
| D-826 | **El formato del archivo** (respuestas del autor, 14/11/2026). Solo .xlsx y .csv (D-766), por la extensión, sin distinguir mayúsculas. En el .xlsx, el precio sale de la celda numérica. En el .csv: separado por punto y coma o por coma; el precio, como &quot;1234,56&quot;, &quot;1.234,56&quot; o &quot;1234.56&quot;; codificado en UTF-8 (con o sin la marca de Excel) o en Windows-1252. |
| D-827 | **Las reglas de cada fila** (D-791; respuestas del autor, 14/11/2026). El código es obligatorio, de hasta 20 caracteres, y se toma sin los espacios de los extremos y en mayúsculas (como los códigos del inventario, D-104, para reconocer el mismo producto). El nombre es opcional, de hasta 300 (D-869; antes, 50 y, con D-846, 100). El precio es obligatorio, un número de 0 o más con hasta dos decimales. Las filas vacías se saltean. |
| D-828 | **Un archivo con problemas se rechaza entero** (RF-08: &quot;si el archivo no respeta la estructura esperada, no se modifica ningún dato&quot;; respuestas del autor, 14/11/2026). Se rechaza si le falta una de las tres columnas, si no tiene ningún producto, si una fila tiene un problema o si un código se repite. Los problemas se informan con su número de fila, hasta 10, después del total: &quot;El catálogo tiene 1 problema:&quot; / &quot;El catálogo tiene 3 problemas:&quot; / &quot;El catálogo tiene 23 problemas (se muestran los primeros 10):&quot;. Mensajes: Falta la columna del código. (del nombre, del precio); El catálogo no tiene productos.; Fila 7: falta el código.; Fila 7: el código no puede superar los 20 caracteres.; Fila 7: el nombre no puede superar los 300 caracteres. (50 hasta D-846 y 100 hasta D-869); Fila 7: falta el precio.; Fila 7: el precio no es un número.; Fila 7: el precio no puede ser negativo.; Fila 7: el precio tiene más de dos decimales.; Fila 7: el precio no puede superar 99.999.999,99. (el máximo de la base; agregado al implementar, aprobado por el autor); Fila 9: el código TOR001 está repetido (también en la fila 3). |
| D-829 | **El tamaño y los archivos que no se leen** (respuestas del autor, 14/11/2026). Hasta 5 MB. Se rechazan con un solo mensaje, sin el total: El archivo debe ser .xlsx o .csv.; El archivo supera los 5 MB.; No se pudo leer el archivo. (un .xlsx dañado, o un .csv que no está en UTF-8 ni en Windows-1252). |
| D-830 | **Qué cambia en el catálogo** (CU-27 paso 3 y secuencia alternativa 3; RF-08: el proveedor envía el &quot;catálogo completo&quot;; respuestas del autor, 14/11/2026). Un código nuevo se agrega; uno que ya estaba se actualiza (precio y nombre); uno que ya no viene se quita, para que el catálogo quede igual al archivo. &quot;Con el precio cambiado&quot; cuenta solo los que cambiaron de precio. Un catálogo nuevo cambia solo el catálogo del proveedor, nunca el inventario (D-766). |
| D-831 | **El registro del archivo** (CU-27 paso 4 y secuencia alternativa 4; respuestas del autor, 14/11/2026). El archivo se guarda en `catalogos/` con su nombre original, su huella SHA-256 y la fecha y hora; pasa a ser el más reciente y el anterior deja de serlo. Un archivo con el mismo contenido que el catálogo actual (los mismos códigos, nombres y precios) no se registra ni cambia nada: el catálogo no tiene cambios. Se decide por el contenido y no por la huella (corrección aprobada por el autor, 14/11/2026): Excel guarda dentro del archivo la fecha en que se guardó, y el mismo catálogo guardado de nuevo tiene otra huella. La huella se sigue guardando, para la trazabilidad. |
| D-832 | **Todo o nada, en el alta y en la modificación** (CU-28 excepción 4a; CO-32, CO-34; respuestas del autor, 14/11/2026). El catálogo es opcional (CU-28 paso 2; DSD de CO-32 y CO-34). `Proveedor.crear(nombre, correo, direccion, telefono, archivo=None, responsable=None)` y `proveedor.modificar(nombre, direccion, telefono, archivo=None, responsable=None)` cargan el catálogo si reciben el archivo, en la misma transacción: si el catálogo se rechaza o falla, no se registra ni se modifica nada. `responsable` es quien hace la operación, para el anuncio (se llamaba `usuario` en la propuesta; el autor lo cambió porque `ejecutar_operacion` ya tiene un dato con ese nombre). |
| D-833 | **El catálogo se procesa en el momento** (RNF-12; respuesta del autor, 14/11/2026), dentro de la misma operación, para informar el error en la ventana. |
| D-834 | **Los nombres** (respuestas del autor, 14/11/2026). La lectura va en un módulo de apoyo nuevo, `apps/proveedores/catalogo.py`: `leer_catalogo(archivo)` devuelve los productos, cada uno como (código, nombre, precio), o rechaza el archivo con los mensajes (D-828, D-829). `proveedor.resumen_catalogo(filas)` dice qué cambiaría sin cambiar nada, y `proveedor.cargar_catalogo(archivo, responsable=None)` procesa y guarda; los dos devuelven el resumen: el total de productos y los códigos nuevos, con el precio cambiado y quitados (ordenados), y si no tiene cambios (propuesta en las pruebas). |
| D-835 | **El anuncio del catálogo procesado** (CU-27 paso 5; RF-08; respuesta del autor, 14/11/2026). &quot;Actualización de catálogo&quot;, para todos, con el detalle &quot;Distribuidora Pérez S.R.L.: 2 nuevos (TOR003, TOR004), 1 con el precio cambiado (TOR001), 1 que ya no está (TOR002)&quot;, con los códigos completos; en singular cuando es uno, y sin las partes que no pasaron. Lo hace `cargar_catalogo`, para que lo use también el paso 5. Un catálogo sin cambios no se anuncia (aprobado por el autor). Si solo cambian nombres de productos, el detalle dice &quot;sin cambios de precios ni de productos&quot;. |
| D-836 | **El archivo entre la ventana y la confirmación** (respuestas del autor, 14/11/2026; opción b). En el primer Aceptar, si todo es válido, el archivo se guarda en `temporales/` con un nombre al azar, y la confirmación lleva oculto `catalogo_temporal`, una referencia firmada por Django (el nombre temporal y el original) que vence a las 5 horas. Al aceptar, se verifica la firma, se vuelve a leer y validar el archivo, se procesa, se guarda en `catalogos/` y se borra el temporal. Si la referencia es inválida, venció o el archivo ya no está: El archivo del catálogo ya no está disponible: vuelva a elegirlo., sin registrar ni modificar nada. Cancelar en la confirmación borra el temporal y vuelve al formulario sin el archivo; con otro dato inválido el archivo tampoco se conserva: hay que volver a elegirlo (aceptado por el autor). Con la opción b no se infringen las pautas de seguridad (revisado con el autor). |
| D-837 | **La limpieza de los temporales** (respuesta del autor, 14/11/2026). Una tarea diaria, a las 00:00 (`apps.proveedores.tasks.limpiar_temporales`), borra los archivos de `temporales/` de más de un día (los de las ventanas que se cerraron sin aceptar ni cancelar). No toca los catálogos guardados. Su programación va en `CELERY_BEAT_SCHEDULE` de `base.py`, que el autor agrega a mano. |
| D-838 | **El campo del catálogo** (imagen aportada por el autor; respuestas del autor, 14/11/2026). &quot;Catálogo del proveedor (opcional)&quot;, en el alta y en la modificación: un recuadro para arrastrar el archivo o elegirlo (&quot;Arrastre el archivo aquí o haga clic para seleccionarlo&quot;, &quot;Solo .xlsx o .csv · máximo 5 MB&quot;), con los cuatro estados de la imagen (vacío, con el mouse encima o arrastrando, con el archivo cargado —su nombre, su tamaño, el ícono XLSX o CSV y solo el botón X para quitarlo— y con error). Un solo archivo (el campo no acepta varios). Los mensajes del navegador (El archivo debe ser .xlsx o .csv.; El archivo supera los 5 MB.) son solo una ayuda: el servidor lo controla siempre; ese comportamiento lo verifica el autor en el navegador. En la modificación, debajo: &quot;Catálogo actual: lista_perez.xlsx, subido el 10/11/2026 a las 09:00&quot;, o &quot;Sin catálogo&quot;. Si llega más de un archivo: Solo se puede subir un archivo., sin procesar ninguno (no es un rechazo del catálogo: no se avisa al gerente). |
| D-839 | **El resumen en la confirmación** (respuesta del autor, 14/11/2026). Debajo de la pregunta, en la ventana de confirmación común: &quot;Catálogo lista_perez.xlsx: 120 productos (15 nuevos, 8 con el precio cambiado, 2 que ya no están).&quot; (sin las partes que no pasan), o &quot;Catálogo lista_perez.xlsx: no tiene cambios.&quot;. Después de una modificación con un catálogo sin cambios, el mensaje de éxito suma El catálogo no tiene cambios. |
| D-840 | **Cómo se prueba** (respuesta del autor, 14/11/2026). Los archivos se arman en la prueba (el .xlsx con openpyxl y el .csv como texto) y todo lo que se guarda va a una carpeta temporal de la prueba, no a `media/`. El correo al gerente queda en memoria (Celery corre en el momento en las pruebas). El vencimiento de la referencia se prueba fijando la hora; como la sesión vence a las 2 horas sin uso, en cada momento se vuelve a iniciar. |
| D-841 | **El tiempo de procesamiento** (RNF-12; respuesta del autor, 14/11/2026). Un caso mide la lectura, el resumen y el procesamiento de un catálogo de 1000 artículos que reemplaza a otro de 1000 (200 con el precio cambiado, 100 nuevos y 100 quitados): menos de 60 segundos. |
| D-842 | **El aviso de un catálogo rechazado** (CU-27 excepción 2; RF-08; respuestas del autor, 14/11/2026; corregida al implementar). En el **alta**, un catálogo rechazado se informa solo en la ventana: el proveedor todavía no existe y su nombre puede no ser válido. En la **modificación** (y, en el paso 5, en los catálogos que llegan por correo), cualquier rechazo del archivo (D-828, D-829) se avisa al gerente, nombrando al proveedor con su nombre actual: el anuncio &quot;Catálogo rechazado&quot;, solo para el gerente (como D-463), con el detalle &quot;Distribuidora Pérez S.R.L. (lista_perez.xlsx): &lt;los mensajes&gt;&quot;, y un correo, en segundo plano (Celery), al gerente activo: asunto &quot;Catálogo rechazado: Distribuidora Pérez S.R.L.&quot;; cuerpo &quot;No se pudo analizar el catálogo lista_perez.xlsx del proveedor Distribuidora Pérez S.R.L.:&quot;, el total y cada problema en su renglón (&quot;- Falta la columna del precio.&quot;), y &quot;-Gama&quot;. En la ventana se avisa en el primer Aceptar, que es cuando se lee el archivo; el anuncio lleva al usuario que lo subió. El anuncio lo hace `avisar_rechazo_del_catalogo` y el correo, la tarea `enviar_correo_de_rechazo` (`apps/proveedores/tasks.py`). |
| D-843 | **Dónde se guardan los archivos** (respuesta del autor, 14/11/2026). `MEDIA_ROOT`: en la PC, la carpeta `media/` del proyecto (en el `.gitignore`); en el servidor, la que indique el `.env` (`/srv/gestiongama/media`). El autor la agregó a `base.py` y agregó `openpyxl==3.1.5` a `requirements.txt` (verificado). Los archivos no se publican: Nginx solo publica `/static/`; la descarga es del paso 6, con su permiso. |
| D-844 | **Ajustes de la implementación** (respuestas del autor, 14/11/2026). Funciones auxiliares aprobadas: en la vista, `guardar_temporal`, `borrar_temporal`, `avisar_rechazo`, `resumen_del_catalogo`, `confirmacion` y `limpiar_formulario`; en el formulario, `ruta_del_temporal`, con las constantes `SAL_DEL_TEMPORAL` y `NO_DISPONIBLE`; en el módulo de lectura, `PROBLEMAS_A_MOSTRAR`; en el modelo, `detalle_de_la_actualizacion`. CP-1460 y CP-1469 (paso 3) verifican ahora también los campos `archivo_excel` y `catalogo_temporal` del formulario. La programación de la limpieza (`limpiar-catalogos-temporales`, a las 00:00) la agrega el autor en `CELERY_BEAT_SCHEDULE` de `base.py`. |
| D-845 | **Las pruebas agregadas por la mutación 4** (respuestas del autor, 14/11/2026). La mutación 4 dejó 25 mutantes sin detectar; se agregan pasos a los casos del paso 4 y un caso nuevo para detectarlos: los límites de la lectura (exactamente 5 MB, el precio 0, el precio máximo 99.999.999,99 y uno de más, exactamente diez problemas), el código numérico, un precio lógico o infinito, dos columnas que faltan, un catálogo que solo cambia nombres (CP-1518: se guarda y se anuncia &quot;sin cambios de precios ni de productos&quot;), una referencia firmada que apunta afuera de los temporales, el resumen en singular, el usuario del anuncio y el mensaje de éxito en la modificación, el catálogo más reciente en la ventana, Cancelar con una referencia que ya no sirve, el correo del rechazo con un empleado activo, sin un gerente activo (sin error y sin registrar un error en el log) o con un envío que falla, un temporal de menos de un día y los campos de la ventana. **Quedan sin prueba** (decisión del autor): que no se pueda pedir el correo en segundo plano (habría que simular la cola de tareas) y una carpeta dentro de los temporales (el sistema nunca la crea), y el código numérico con decimales de Excel (1001.0), que no se puede provocar con un .xlsx armado en la prueba (openpyxl lo lee como 1001): se toma como equivalente. |
| D-846 | **El nombre del item del catálogo, de hasta 100 caracteres** (decisión del autor, 14/11/2026; cambia D-791 y D-827). El nombre del producto en el catálogo admite hasta 100 caracteres, como el nombre de un producto del inventario (`Producto.nombre`, varchar2(100) en el modelo relacional) y de los items de venta y de reserva: en el modelo (`ItemCatalogoPrecios`, con la migración `proveedores.0002`) y en la lectura del archivo (Fila N: el nombre no puede superar los 100 caracteres.). Cambio del modelo relacional: `ItemCatalogoPrecios.nombre_producto` varchar2(50) → varchar2(100). CP-1432 y CP-1491 pasan a 100 y 101 caracteres; CP-1494 paso 2 lee y guarda un nombre de 100 (agregado por la mutación 5, aprobado por el autor). D-869 lo lleva a 300. |
| D-847 | **La revisión de la casilla** (CU-27 paso 1; RF-08; respuestas del autor, 14/11/2026). El sistema no recibe los correos: los recibe el servidor de la casilla (por ejemplo, Gmail). Una tarea de Celery (`revisar_catalogos_por_correo`, cada 5 minutos, en `CELERY_BEAT_SCHEDULE` como `revisar-catalogos-por-correo`) entra a la casilla por IMAP (con cifrado, puerto 993 por defecto) y toma los correos **no leídos** de la bandeja de entrada (INBOX), en el orden en que llegaron; cada uno se marca como leído al tomarlo, se procese o se rechace, y no se mueve a otra carpeta. El autor eligió revisar cada 5 minutos (y no el aviso inmediato de IMAP IDLE, que necesita un proceso más corriendo siempre). La configuración va en el `.env` (`CATALOGOS_IMAP_HOST`, `CATALOGOS_IMAP_PUERTO`, `CATALOGOS_IMAP_USUARIO`, `CATALOGOS_IMAP_CONTRASENA`) y se lee en `base.py` (lo agrega el autor); sin servidor, la revisión no hace nada, así funciona en localhost sin configurarla. Se recomienda la misma cuenta que envía los correos del sistema, con una contraseña de aplicación. |
| D-848 | **El remitente** (CU-27 precondición; respuestas del autor, 14/11/2026). El proveedor se reconoce por la dirección del remitente, comparada con su correo sin distinguir mayúsculas. Un remitente que no es un proveedor (publicidad, otros correos) y un proveedor dado de baja (sus catálogos dejan de procesarse, como avisa la baja) se ignoran, sin avisar. |
| D-849 | **Los adjuntos** (CU-27 paso 2 y excepción 2; respuestas del autor, 14/11/2026). Solo cuentan los adjuntos .xlsx o .csv (por la extensión del nombre, sin distinguir mayúsculas); los demás (un PDF, una imagen, un .xls, el logo incrustado en la firma) no cuentan. Sin ninguno, el correo se ignora sin avisar, tenga o no otros adjuntos. Con uno, se procesa como el catálogo de la ventana (paso 4): `leer_catalogo` y `cargar_catalogo`, sin usuario (lo hace el sistema); si se rechaza, se avisa al gerente (D-842). Con más de uno, no se procesa ninguno y se avisa al gerente: &quot;El correo tiene más de un catálogo adjunto (.xlsx o .csv): debe enviarse uno solo.&quot;, nombrando los archivos separados por coma. |
| D-850 | **El nombre del archivo y el orden** (respuestas del autor, 14/11/2026). El archivo se guarda con el nombre del adjunto tal como lo mandó el proveedor, aunque tenga tildes o espacios. Varios correos en una misma revisión se procesan en el orden en que llegaron: cada uno es un catálogo completo, así que el último deja el catálogo final y cada uno queda registrado como archivo. |
| D-851 | **Si no se puede conectar a la casilla** (respuesta del autor, 14/11/2026). Si el servidor no responde, la contraseña es incorrecta o la conexión se corta a mitad de la revisión, se registra en el log y se vuelve a intentar en la revisión siguiente, sin avisar al gerente (si no, recibiría un aviso cada 5 minutos). |
| D-852 | **El bloqueo** (respuesta del autor, 14/11/2026). Una revisión que empieza mientras otra está en curso no hace nada, para no procesar dos veces el mismo correo. El bloqueo es una llave propia en el caché (`proveedores:revisando_catalogos`): no frena a ninguna otra tarea. Se libera al terminar la revisión y vence a los 30 minutos, por si una revisión se corta sin liberarlo. |
| D-853 | **Una falla inesperada** (respuestas del autor, 14/11/2026). Si un correo no se puede procesar por una falla del sistema (la base, el disco), el catálogo no se carga, la revisión sigue con los demás correos, el error queda en el log y se le avisa al gerente por el sistema y por correo, como un catálogo rechazado (D-842), con el mensaje &quot;No se pudo procesar el catálogo por un error inesperado.&quot;: así sabe que tiene que pedirlo de nuevo. Si la falla es de la base, puede que el aviso del sistema tampoco se guarde; queda el correo. |
| D-854 | **Organización** (respuestas del autor, 14/11/2026). Un módulo nuevo, `apps/proveedores/buzon.py` (como `usuarios/google.py` y `ventas/pasarela.py`, que hablan con un servicio externo): `revisar_catalogos()` revisa la casilla con el bloqueo y devuelve cuántos correos revisó, o nada si no se revisó (sin configurar, otra revisión en curso o sin conexión); la lectura de cada correo, en funciones del mismo módulo. La tarea `revisar_catalogos_por_correo` (en `tasks.py`) y el comando `python manage.py revisar_catalogos` (para probarlo a mano, sin esperar a la tarea; aprobado por el autor) llaman a `revisar_catalogos`. El comando muestra &quot;Correos revisados: N.&quot; o &quot;No se revisó la casilla: no está configurada, hay otra revisión en curso o no se pudo conectar (el detalle queda en el registro).&quot;. |
| D-855 | **Cómo se prueba** (respuesta del autor, 14/11/2026; como D-464). La casilla es un servicio externo: en las pruebas se reemplaza `imaplib.IMAP4_SSL` por una casilla simulada (`CasillaSimulada`, en la prueba), que guarda los correos de cada caso y sabe cuáles se leyeron. Los correos se arman con la biblioteca `email` de Python, con catálogos .xlsx y .csv reales. Ninguna prueba se conecta a una casilla real. |
| D-856 | **Cambios al TF** (respuesta del autor, 14/11/2026). CU-27: el remitente se reconoce por el correo del proveedor; los correos de proveedores dados de baja y los que no traen un catálogo (.xlsx o .csv) se ignoran; con más de un catálogo adjunto se rechaza. Anotado en `Cambios_pendientes_documentacion3.md`, sección 1.7. |
| D-857 | **Las pruebas agregadas por la mutación 6** (respuestas del autor, 14/11/2026). La mutación del paso 5 dejó 5 mutantes sin detectar; se agregan pasos para detectarlos: la extensión del adjunto en mayúsculas (CP-1521 paso 2), una falla al buscar al proveedor (CP-1529 paso 2: el correo queda leído, el error en el log, sin avisar porque no se sabe de qué proveedor era, y la revisión sigue), la conexión que se corta a mitad de la revisión y la falla al cerrar la sesión (CP-1530 pasos 4 y 5) y el comando con la casilla sin correos nuevos (CP-1534 paso 3: Correos revisados: 0.). La casilla simulada puede cortar la conexión en un correo y fallar al cerrar la sesión. |
| D-869 | **El nombre del item del catálogo, de hasta 300 caracteres** (decisión del autor, 15/11/2026; cambia D-846). Para que un catálogo no se rechace entero por un nombre largo (D-828), el nombre del producto en el catálogo admite hasta 300 caracteres: en el modelo (`ItemCatalogoPrecios`, con la migración `proveedores.0003`) y en la lectura del archivo (Fila N: el nombre no puede superar los 300 caracteres.). Cambio del modelo relacional: `ItemCatalogoPrecios.nombre_producto` varchar2(300). CP-1432 y CP-1491 pasan a 300 y 301 caracteres, y CP-1494 paso 2 lee y guarda un nombre de 300. El nombre de un producto del inventario sigue en 100 (89 al ingresarlo, por el fraccionado): para usar en el inventario el nombre de un catálogo, el gráfico de precios (paso 12) avisa si supera los 89. |
| D-882 | **El código de un producto del catálogo: solo letras y números** (problema encontrado por el autor, 15/11/2026; respuestas 123 y 124). El código se compara con el del inventario (D-790), que solo admite letras mayúsculas de la A a la Z y números (D-104): un catálogo con códigos como EMP-00021 se guardaba, pero nunca coincidía en el gráfico de precios. Al leer el archivo, el código (sin los espacios de los extremos y en mayúsculas) con cualquier otro carácter (guiones, puntos, espacios en el medio, letras con tilde o la ñ) es un problema de la fila: &quot;Fila N: el código solo puede tener letras y números, sin espacios ni otros símbolos.&quot;, y el catálogo se rechaza entero (D-828). El modelo (`ItemCatalogoPrecios.cod_producto`) tiene el mismo control que el inventario (migración `proveedores.0004`, sin cambios en la base). Los items ya guardados con otros símbolos se corrigen al volver a cargar el catálogo (el autor ya lo hizo). CP-1579; CP-1432 paso 10. |
| D-897 | **El estado Errónea y la cantidad máxima** (respuestas del autor 162 a, 171 y 174, 15/11/2026; cambian D-783 y D-788). `Consulta` tiene un tercer estado, &quot;Errónea&quot; (con tilde, valor y rótulo): la consulta cuyo correo no le llegó a ningún proveedor. `ItemConsulta.cant_solicitada` no puede superar 100.000 (&quot;La cantidad no puede superar 100.000.&quot;). Los dos se controlan en el modelo y en la base: migración `proveedores.0005`. Se prueban en el documento del modelo (CP-1418, CP-1428). |

---

## 3. Casos de prueba

### 1. Alta de proveedor

#### CP-1386 — Alta con datos válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1386)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta con datos válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta registre al proveedor con los datos recibidos, activo, y lo devuelva.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 pasos 3 a 6; CO-32; DSD CO-32; D-772</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin proveedores. Datos válidos: nombre &quot;Distribuidora Pérez S.R.L.&quot;, correo &quot;ventas@perez.com.ar&quot;, dirección &quot;Av. San Martín 1234, Salta&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el proveedor con los datos válidos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Queda registrado un proveedor con esos datos, activo (no dado de baja). La operación devuelve el proveedor registrado.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1387 — Alta sin teléfono ni dirección

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1387)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta sin teléfono ni dirección</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el teléfono y la dirección sean opcionales y se guarden vacíos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 2; modelo relacional; D-767</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin proveedores. Datos válidos: nombre &quot;Distribuidora Pérez S.R.L.&quot;, correo &quot;ventas@perez.com.ar&quot;, dirección &quot;Av. San Martín 1234, Salta&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el proveedor con el teléfono y la dirección vacíos.</td></tr><tr><td>2</td><td>En otra base vacía, crearlo con el teléfono y la dirección con solo espacios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos casos queda registrado con el teléfono y la dirección como texto vacío, y el resto de los datos recibidos.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1388 — Se quitan los espacios de los extremos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1388)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Se quitan los espacios de los extremos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta guarde los datos sin los espacios de los extremos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 4; D-767 a D-770</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin proveedores. Datos válidos: nombre &quot;Distribuidora Pérez S.R.L.&quot;, correo &quot;ventas@perez.com.ar&quot;, dirección &quot;Av. San Martín 1234, Salta&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el proveedor con los datos válidos rodeados de espacios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los cuatro datos quedan guardados sin los espacios de los extremos.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1389 — Datos obligatorios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1389)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos obligatorios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el nombre y el correo sean obligatorios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 4 y excepción 4b; DSD CO-32; D-768, D-769, D-776</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin proveedores. Datos válidos: nombre &quot;Distribuidora Pérez S.R.L.&quot;, correo &quot;ventas@perez.com.ar&quot;, dirección &quot;Av. San Martín 1234, Salta&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el proveedor con el nombre vacío.</td></tr><tr><td>2</td><td>Crearlo con el nombre con solo espacios.</td></tr><tr><td>3</td><td>Crearlo con el correo vacío.</td></tr><tr><td>4</td><td>Crearlo con el correo con solo espacios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza cada alta con el error en su dato: &quot;El nombre es obligatorio.&quot; o &quot;El correo es obligatorio.&quot;. No se registra ningún proveedor.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1390 — Nombre: caracteres y largo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1390)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Nombre: caracteres y largo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el nombre admita cualquier texto y su largo máximo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 4; modelo relacional; D-768, D-770, D-776</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin proveedores. Datos válidos: nombre &quot;Distribuidora Pérez S.R.L.&quot;, correo &quot;ventas@perez.com.ar&quot;, dirección &quot;Av. San Martín 1234, Salta&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear proveedores con los nombres &quot;Ferretería 9 de Julio&quot;, &quot;Pinturas &amp; Afines (Sucursal 2)&quot;, &quot;O'Higgins Hnos. - Mayorista&quot; y &quot;ÑANDÚ S.A.&quot;, cada uno con su correo.</td></tr><tr><td>2</td><td>Crear uno con un nombre de 50 caracteres rodeado de espacios.</td></tr><tr><td>3</td><td>Crear otro con un nombre de 51 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los nombres de los pasos 1 y 2 se guardan tal cual (el de 50, sin los espacios). El del paso 3 se rechaza: &quot;El nombre no puede superar los 50 caracteres.&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1391 — Teléfono: formato

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1391)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Teléfono: formato</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el formato del teléfono, también con uno más largo que el tope de la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 4 y excepción 4b; D-770, D-776</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin proveedores. Datos válidos: nombre &quot;Distribuidora Pérez S.R.L.&quot;, correo &quot;ventas@perez.com.ar&quot;, dirección &quot;Av. San Martín 1234, Salta&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear proveedores con los teléfonos 3874123456 (10 dígitos) y 543874123456789 (15).</td></tr><tr><td>2</td><td>Crear uno con cada teléfono: 387412345 (9), 5438741234567890 (16), 387-4123456, 387 4123456, +543874123456, el número con dígitos arábigos orientales y 387412345678901234567 (21).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los del paso 1 se guardan. Cada uno del paso 2 se rechaza solo con &quot;El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.&quot;, sin registrar nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1392 — Correos válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1392)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Correos válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se acepten correos con el formato correcto y se guarden como se escribieron.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 4; D-769</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin proveedores. Datos válidos: nombre &quot;Distribuidora Pérez S.R.L.&quot;, correo &quot;ventas@perez.com.ar&quot;, dirección &quot;Av. San Martín 1234, Salta&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear proveedores con los correos ventas@perez.com.ar, compras+catalogo@mayorista.com, VENTAS@GOMEZ.COM y &quot;ventas.norte&quot;@lopez.com.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Quedan registrados los cuatro, con el correo como se escribió.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1393 — Correo: formato y largo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1393)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Correo: formato y largo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechacen los correos con formato incorrecto y el largo máximo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 4 y excepción 4b; modelo relacional; D-769, D-770, D-776</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin proveedores. Datos válidos: nombre &quot;Distribuidora Pérez S.R.L.&quot;, correo &quot;ventas@perez.com.ar&quot;, dirección &quot;Av. San Martín 1234, Salta&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear un proveedor con cada correo: ventasperez.com.ar, ventas@, @perez.com.ar, ventas@perez, ventas@localhost, ventas@[192.168.0.1], &quot;ventas perez@perez.com.ar&quot; y uno con un salto de línea.</td></tr><tr><td>2</td><td>Crear uno con un correo válido de 80 caracteres, y otro con uno de 81.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada correo del paso 1 se rechaza con &quot;El correo debe tener el formato nombre@dominio.extensión.&quot;. En el paso 2, el de 80 se registra y el de 81 se rechaza con &quot;El correo no puede superar los 80 caracteres.&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1394 — Dirección: largo máximo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1394)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dirección: largo máximo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el largo máximo de la dirección.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional; D-767, D-770, D-776</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin proveedores. Datos válidos: nombre &quot;Distribuidora Pérez S.R.L.&quot;, correo &quot;ventas@perez.com.ar&quot;, dirección &quot;Av. San Martín 1234, Salta&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear un proveedor con una dirección de 80 caracteres rodeada de espacios.</td></tr><tr><td>2</td><td>Crear otro con una de 81.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La de 80 se guarda sin los espacios; la de 81 se rechaza: &quot;La dirección no puede superar los 80 caracteres.&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1395 — Varios errores a la vez

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1395)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Varios errores a la vez</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se informen todos los errores juntos, cada uno en su dato.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 excepción 4b; D-772</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin proveedores. Datos válidos: nombre &quot;Distribuidora Pérez S.R.L.&quot;, correo &quot;ventas@perez.com.ar&quot;, dirección &quot;Av. San Martín 1234, Salta&quot; y teléfono &quot;3874123456&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear un proveedor con el nombre vacío, el correo &quot;ventas@&quot; y el teléfono &quot;387-412&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza con los tres errores, cada uno en su dato. No se registra nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1396 — Correo repetido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1396)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Correo repetido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se registren dos proveedores con el mismo correo, sin distinguir mayúsculas, también con uno dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 5 y excepción 5; D-769, D-771, D-776</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Proveedores guardados en la base: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, activo) y &quot;Ferretera Gómez&quot; (pedidos@gomez.com, dado de baja).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear un proveedor con el correo ventas@perez.com.ar.</td></tr><tr><td>2</td><td>Crearlo con VENTAS@Perez.com.AR.</td></tr><tr><td>3</td><td>Crearlo con &quot; ventas@perez.com.ar &quot;.</td></tr><tr><td>4</td><td>Crearlo con pedidos@gomez.com.</td></tr><tr><td>5</td><td>Crearlo con Pedidos@Gomez.com.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechazan todos, en el correo. Pasos 1 a 3: Ya existe un proveedor con ese correo: &quot;Distribuidora Pérez S.R.L.&quot;. Pasos 4 y 5: Ya existe un proveedor con ese correo: &quot;Ferretera Gómez&quot; (dado de baja). Siguen registrados solo los dos proveedores.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1397 — Nombre, teléfono y dirección repetidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1397)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Nombre, teléfono y dirección repetidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el nombre, el teléfono y la dirección no sean únicos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional; D-768, D-770</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, dirección &quot;Av. San Martín 1234, Salta&quot;, teléfono 3874123456).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear un proveedor con los mismos nombre, dirección y teléfono que Pérez y el correo otro@perez.com.ar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se registra: quedan dos proveedores con el mismo nombre, dirección y teléfono.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1398 — Dos altas simultáneas con el mismo correo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1398)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dos altas simultáneas con el mismo correo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, de dos altas simultáneas con el mismo correo, la segunda espere y se rechace con el error del correo repetido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo, concurrencia), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 5; D-771, D-779</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Base de prueba sin proveedores.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En una transacción, crear el proveedor con los datos válidos.</td></tr><tr><td>2</td><td>Antes de confirmarla, desde otra conexión, crear &quot;Otro proveedor&quot; con Ventas@Perez.com.ar.</td></tr><tr><td>3</td><td>Confirmar la primera.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La segunda alta espera a que termine la primera y se rechaza en el correo: Ya existe un proveedor con ese correo: &quot;Distribuidora Pérez S.R.L.&quot;. Queda registrado solo el primero.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 2. Modificación de proveedor

#### CP-1399 — Modificar con datos válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1399)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar con datos válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación cambie el nombre, la dirección y el teléfono, no el correo, y devuelva el proveedor.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-29 pasos 3 a 6; CO-34; DSD CO-34; D-772</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, dirección &quot;Av. San Martín 1234, Salta&quot;, teléfono 3874123456).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar a Pérez con el nombre &quot;Pérez Mayorista&quot;, la dirección &quot;Belgrano 50, Jujuy&quot; y el teléfono 3885999888.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pérez queda con esos datos, el mismo correo y activo. La operación devuelve el proveedor.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1400 — Quitar el teléfono y la dirección

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1400)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Quitar el teléfono y la dirección</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación deje vacíos el teléfono y la dirección, y quite los espacios de los extremos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-29 paso 4; D-767</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, dirección &quot;Av. San Martín 1234, Salta&quot;, teléfono 3874123456).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar a Pérez con el nombre &quot;  Pérez Mayorista  &quot;, la dirección con solo espacios y el teléfono vacío.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pérez queda con el nombre &quot;Pérez Mayorista&quot; y el teléfono y la dirección vacíos.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1401 — Modificar con datos inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1401)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar con datos inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una modificación inválida se rechace en su dato y no cambie nada, ni en la base ni en el proveedor usado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-29 excepción 4b; DSD CO-34; D-767 a D-770, D-776</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, dirección &quot;Av. San Martín 1234, Salta&quot;, teléfono 3874123456).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar a Pérez con el nombre vacío.</td></tr><tr><td>2</td><td>Con un nombre de 51 caracteres.</td></tr><tr><td>3</td><td>Con el teléfono 387-412.</td></tr><tr><td>4</td><td>Con un teléfono de 21 dígitos.</td></tr><tr><td>5</td><td>Con una dirección de 81 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada modificación se rechaza con el mensaje de su dato. Pérez conserva todos sus datos, en la base y en el objeto con el que se pidió la modificación.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1402 — No se modifica un proveedor dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1402)</th></tr>
<tr><th align="left">Título</th><td colspan="2">No se modifica un proveedor dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se modifique un proveedor dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-29 precondición; D-773, D-776</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El proveedor &quot;Ferretera Gómez&quot;, dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar a Gómez con el nombre &quot;Gómez Hnos.&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza: &quot;El proveedor ya está dado de baja.&quot;. Gómez no cambia.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 3. Pendientes y baja de proveedor

#### CP-1403 — Consultas pendientes del proveedor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1403)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Consultas pendientes del proveedor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se obtengan las consultas pendientes en las que participa el proveedor, aunque ya haya respondido, ordenadas por código.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-30 paso 2; DSD CO-35; D-772, D-774, D-778</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. Consultas guardadas en la base (creadas el 10/11/2026 a las 9, vencen el 12/11/2026 a las 9): CON-00000004 pendiente, a Pérez y López; CON-00000002 finalizada, a Pérez; CON-00000003 pendiente, a Pérez (que ya respondió) y López; CON-00000005 pendiente, a López. Además, el proveedor activo &quot;Díaz Bulonera&quot;, sin consultas.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir las consultas pendientes de Pérez, de López y de Díaz.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pérez: CON-00000003 y CON-00000004. López: CON-00000003, CON-00000004 y CON-00000005. Díaz: ninguna.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1404 — Dar de baja un proveedor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1404)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dar de baja un proveedor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la baja sea lógica, consulte los pedidos pendientes del proveedor y conserve sus datos y su historial.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-30 pasos 2 y 5; CO-36; DSD CO-35, CO-36; D-772, D-774, D-775</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. Consultas guardadas en la base (creadas el 10/11/2026 a las 9, vencen el 12/11/2026 a las 9): CON-00000002 finalizada, a Pérez; CON-00000005 pendiente, a López. El punto de contacto con pedidos simulado no devuelve pedidos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja a Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pérez queda dado de baja, con sus datos sin cambios y su consulta CON-00000002. Se consultaron los pedidos pendientes de Pérez.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1405 — La baja se rechaza con pedidos pendientes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1405)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La baja se rechaza con pedidos pendientes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se dé de baja un proveedor con pedidos pendientes, listándolos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-30 secuencia alternativa 2; CO-36; D-774 a D-776</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, dirección &quot;Av. San Martín 1234, Salta&quot;, teléfono 3874123456). El punto de contacto con pedidos simulado devuelve el pedido PED-00000007.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja a Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza: &quot;El proveedor tiene pedidos o consultas de disponibilidad pendientes: PED-00000007.&quot;. Pérez sigue activo.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1406 — La baja se rechaza con consultas pendientes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1406)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La baja se rechaza con consultas pendientes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se dé de baja un proveedor con consultas pendientes, aunque ya haya respondido y aunque hayan pasado las 48 horas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-30 secuencia alternativa 2; CO-36; D-774, D-776</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. Consultas guardadas en la base (creadas el 10/11/2026 a las 9, vencen el 12/11/2026 a las 9): CON-00000004 pendiente, a Pérez y López, sin respuestas; CON-00000003 pendiente, a Pérez (que ya respondió) y López; CON-00000002 finalizada, a Pérez. Son las 10 del 15/11/2026 (las dos pendientes ya vencieron). El punto de contacto con pedidos simulado no devuelve pedidos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja a Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza: &quot;El proveedor tiene pedidos o consultas de disponibilidad pendientes: CON-00000003, CON-00000004.&quot;. Pérez sigue activo.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1407 — La baja se rechaza con pedidos y consultas pendientes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1407)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La baja se rechaza con pedidos y consultas pendientes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el mensaje liste primero los pedidos y después las consultas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-30 secuencia alternativa 2; D-774, D-776</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, dirección &quot;Av. San Martín 1234, Salta&quot;, teléfono 3874123456). La consulta CON-00000004, pendiente, a Pérez. El punto de contacto con pedidos simulado devuelve PED-00000007 y PED-00000009.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja a Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza: &quot;El proveedor tiene pedidos o consultas de disponibilidad pendientes: PED-00000007, PED-00000009, CON-00000004.&quot;. Pérez sigue activo.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1408 — Dar de baja un proveedor ya dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1408)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dar de baja un proveedor ya dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se dé de baja dos veces un proveedor.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-30; D-773, D-776</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El proveedor &quot;Ferretera Gómez&quot;, dado de baja. El punto de contacto con pedidos simulado no devuelve pedidos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja a Gómez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza: &quot;El proveedor ya está dado de baja.&quot;. Gómez no cambia.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1409 — La segunda operación espera y ve la baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1409)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La segunda operación espera y ve la baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una baja o una modificación simultánea con la baja del mismo proveedor espere y vea la baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo, concurrencia), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-29, CU-30; D-773, D-779</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, dirección &quot;Av. San Martín 1234, Salta&quot;, teléfono 3874123456). El punto de contacto con pedidos simulado no devuelve pedidos.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En una transacción, dar de baja a Pérez.</td></tr><tr><td>2</td><td>Antes de confirmarla, desde otra conexión, dar de baja a Pérez (primera variante) o modificar su nombre a &quot;Pérez Mayorista&quot; (segunda variante).</td></tr><tr><td>3</td><td>Confirmar la primera.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La segunda operación espera a que termine la primera y se rechaza: &quot;El proveedor ya está dado de baja.&quot;. Pérez queda dado de baja con su nombre original.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 4. Integridad en la base

#### CP-1410 — Unicidades en la base

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1410)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Unicidades en la base</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la base impida un correo repetido sin distinguir mayúsculas y permita repetir el nombre y el teléfono.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (base de datos), caja blanca</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 5; modelo relacional; D-769, D-768, D-770</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, dirección &quot;Av. San Martín 1234, Salta&quot;, teléfono 3874123456).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar directamente en la base, sin validar, otro proveedor con el correo ventas@perez.com.ar, y otro con VENTAS@PEREZ.COM.AR.</td></tr><tr><td>2</td><td>Guardar directamente otro con el mismo nombre y teléfono que Pérez y el correo otro@perez.com.ar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la base rechaza los dos. Paso 2: se guarda; quedan dos proveedores con ese teléfono.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 5. Consulta

#### CP-1411 — Guarda sus datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1411)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Guarda sus datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la consulta guarde sus datos, manual y automática.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional (Consulta); CO-37, CO-41; D-778, D-780, D-781</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un usuario con el rol Empleado. Datos válidos de la consulta manual: código CON-00000001, el empleado, no automática, creada el 10/11/2026 a las 9, vence el 12/11/2026 a las 9, mensaje &quot;Necesitamos reponer stock.&quot;, pendiente.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar la consulta manual con los datos válidos.</td></tr><tr><td>2</td><td>Guardar una automática: sin usuario y sin mensaje.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las dos quedan guardadas con sus datos: la manual con su usuario y su mensaje; la automática sin usuario, sin mensaje y marcada como automática.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1412 — Datos obligatorios y largos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1412)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos obligatorios y largos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los datos obligatorios y los largos máximos. &quot;Validar&quot; es la validación completa del modelo; &quot;guardar sin validar&quot; escribe directamente en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional; CU-32 paso 6; D-778, D-781</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un usuario con el rol Empleado. Datos válidos de la consulta manual: código CON-00000001, el empleado, no automática, creada el 10/11/2026 a las 9, vence el 12/11/2026 a las 9, mensaje &quot;Necesitamos reponer stock.&quot;, pendiente.</td></tr>
<tr><th rowspan="8" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar sin código.</td></tr><tr><td>2</td><td>Sin fecha y hora de creación.</td></tr><tr><td>3</td><td>Sin fecha y hora de vencimiento.</td></tr><tr><td>4</td><td>Sin estado.</td></tr><tr><td>5</td><td>Con un código de 31 caracteres.</td></tr><tr><td>6</td><td>Con un mensaje de 201 caracteres.</td></tr><tr><td>7</td><td>Validar con un mensaje de 200 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 6: se rechaza, con el error en el dato. Paso 7: se acepta.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1413 — Formato del código

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1413)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Formato del código</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el código sea CON- y ocho dígitos, en la validación y en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-778</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un usuario con el rol Empleado. Datos válidos de la consulta manual: código CON-00000001, el empleado, no automática, creada el 10/11/2026 a las 9, vence el 12/11/2026 a las 9, mensaje &quot;Necesitamos reponer stock.&quot;, pendiente.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar con cada código: hola, CON-1, CON-000000001, CON-0000000A, con-00000001, PED-00000001.</td></tr><tr><td>2</td><td>Guardar sin validar con cada uno.</td></tr><tr><td>3</td><td>Validar y guardar con CON-00000001 y con CON-99999999.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: se rechazan, con el error solo en el código. Paso 3: se aceptan.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1414 — Código único

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1414)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Código único</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no haya dos consultas con el mismo código.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-778</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un usuario con el rol Empleado. Datos válidos de la consulta manual: código CON-00000001, el empleado, no automática, creada el 10/11/2026 a las 9, vence el 12/11/2026 a las 9, mensaje &quot;Necesitamos reponer stock.&quot;, pendiente. Ya está guardada CON-00000001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar otra consulta con el código CON-00000001.</td></tr><tr><td>2</td><td>Guardarla sin validar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las dos se rechazan; queda una sola consulta.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1415 — Usuario según el tipo de consulta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1415)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Usuario según el tipo de consulta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la manual tenga usuario y la automática no lo necesite.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32, CU-35; D-780</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un usuario con el rol Empleado. Datos válidos de la consulta manual: código CON-00000001, el empleado, no automática, creada el 10/11/2026 a las 9, vence el 12/11/2026 a las 9, mensaje &quot;Necesitamos reponer stock.&quot;, pendiente.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar la consulta manual sin usuario.</td></tr><tr><td>2</td><td>Guardarla sin validar.</td></tr><tr><td>3</td><td>Validar y guardar una automática sin usuario y sin mensaje.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: se rechaza (en la validación, solo en el usuario). Paso 3: se acepta.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1416 — Mensaje según el tipo de consulta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1416)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Mensaje según el tipo de consulta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la manual tenga mensaje y la automática no.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32 pasos 5 y 6; D-781</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un usuario con el rol Empleado. Datos válidos de la consulta manual: código CON-00000001, el empleado, no automática, creada el 10/11/2026 a las 9, vence el 12/11/2026 a las 9, mensaje &quot;Necesitamos reponer stock.&quot;, pendiente.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar la consulta manual con el mensaje vacío.</td></tr><tr><td>2</td><td>Guardarla sin validar.</td></tr><tr><td>3</td><td>Validar una automática con el mensaje &quot;Reponer&quot;.</td></tr><tr><td>4</td><td>Guardarla sin validar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechazan las cuatro; en la validación, solo en el mensaje.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1417 — Vencimiento a las 48 horas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1417)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Vencimiento a las 48 horas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la consulta venza exactamente 48 horas después de creada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32 paso 7, RF-07; D-782</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un usuario con el rol Empleado. Datos válidos de la consulta manual: código CON-00000001, el empleado, no automática, creada el 10/11/2026 a las 9, vence el 12/11/2026 a las 9, mensaje &quot;Necesitamos reponer stock.&quot;, pendiente.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar y guardar sin validar con el vencimiento a las 47 h 59 min de la creación.</td></tr><tr><td>2</td><td>Con el vencimiento a las 48 h 1 min.</td></tr><tr><td>3</td><td>Con el vencimiento igual a la creación.</td></tr><tr><td>4</td><td>Con la creación el 10/11/2026 a las 9:30 y el vencimiento el 12/11/2026 a las 9:30.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 3: se rechazan (en la validación, solo en el vencimiento). Paso 4: se acepta.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1418 — Estados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1418)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Estados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los estados de la consulta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-783, D-897</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un usuario con el rol Empleado. Datos válidos de la consulta manual: código CON-00000001, el empleado, no automática, creada el 10/11/2026 a las 9, vence el 12/11/2026 a las 9, mensaje &quot;Necesitamos reponer stock.&quot;, pendiente.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar y guardar sin validar con el estado &quot;Respondida&quot;.</td></tr><tr><td>2</td><td>Con el estado &quot;Cancelada&quot;.</td></tr><tr><td>3</td><td>Con &quot;Pendiente&quot;, con &quot;Finalizada&quot; y con &quot;Errónea&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: se rechazan, solo en el estado. Paso 3: se aceptan.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 6. Respuesta del proveedor

#### CP-1419 — Guarda sus datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1419)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Guarda sus datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la respuesta guarde sus datos: pendiente, respondida, no enviada y respondida sin oferta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional (RespuestaProveedor); CO-38, CO-130; D-784, D-785, D-787</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La consulta CON-00000001 y el proveedor &quot;Distribuidora Pérez S.R.L.&quot;. Datos válidos de su respuesta: pendiente, sin precio total ni fecha de respuesta, enviada, con la huella SHA-256 de un código de enlace.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar la respuesta pendiente.</td></tr><tr><td>2</td><td>Guardar una respondida, con la fecha y hora de la respuesta (11/11/2026, 15 h) y el precio total 1500,00.</td></tr><tr><td>3</td><td>Guardar una no enviada.</td></tr><tr><td>4</td><td>Guardar una respondida sin oferta (sin nada disponible): sin precio total.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las cuatro quedan guardadas con sus datos.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1420 — Datos obligatorios y largos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1420)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos obligatorios y largos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los datos obligatorios y el largo del código del enlace.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional; D-784</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La consulta CON-00000001 y el proveedor &quot;Distribuidora Pérez S.R.L.&quot;. Datos válidos de su respuesta: pendiente, sin precio total ni fecha de respuesta, enviada, con la huella SHA-256 de un código de enlace.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar sin proveedor.</td></tr><tr><td>2</td><td>Sin consulta.</td></tr><tr><td>3</td><td>Sin estado.</td></tr><tr><td>4</td><td>Sin código del enlace.</td></tr><tr><td>5</td><td>Con un código del enlace de 65 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechazan todas, con el error en el dato.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1421 — Un proveedor por consulta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1421)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un proveedor por consulta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un proveedor tenga una sola respuesta en cada consulta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-786</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La consulta CON-00000001 y el proveedor &quot;Distribuidora Pérez S.R.L.&quot;. Datos válidos de su respuesta: pendiente, sin precio total ni fecha de respuesta, enviada, con la huella SHA-256 de un código de enlace. Ya está guardada la respuesta de Pérez. El proveedor &quot;López Herramientas&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar otra respuesta de Pérez en la misma consulta, con otro código.</td></tr><tr><td>2</td><td>Guardarla sin validar.</td></tr><tr><td>3</td><td>Guardar una respuesta de López en la misma consulta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: se rechaza. Paso 3: se acepta.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1422 — Código del enlace único

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1422)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Código del enlace único</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que dos respuestas no compartan el código del enlace.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-784</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La consulta CON-00000001 y el proveedor &quot;Distribuidora Pérez S.R.L.&quot;. Datos válidos de su respuesta: pendiente, sin precio total ni fecha de respuesta, enviada, con la huella SHA-256 de un código de enlace. Ya está guardada la respuesta de Pérez. El proveedor &quot;López Herramientas&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar la respuesta de López con el mismo código del enlace que la de Pérez.</td></tr><tr><td>2</td><td>Guardarla sin validar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las dos se rechazan.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1423 — Datos según el estado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1423)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos según el estado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la fecha de la respuesta y el precio total correspondan al estado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-784, D-787</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La consulta CON-00000001 y el proveedor &quot;Distribuidora Pérez S.R.L.&quot;. Datos válidos de su respuesta: pendiente, sin precio total ni fecha de respuesta, enviada, con la huella SHA-256 de un código de enlace.</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar una respondida sin fecha y hora de respuesta.</td></tr><tr><td>2</td><td>Guardarla sin validar.</td></tr><tr><td>3</td><td>Validar una pendiente con fecha y hora de respuesta.</td></tr><tr><td>4</td><td>Guardarla sin validar.</td></tr><tr><td>5</td><td>Validar una pendiente con precio total 1500,00.</td></tr><tr><td>6</td><td>Guardarla sin validar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechazan todas; en la validación, solo en el dato que no corresponde.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1424 — Estados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1424)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Estados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los estados de la respuesta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-784</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La consulta CON-00000001 y el proveedor &quot;Distribuidora Pérez S.R.L.&quot;. Datos válidos de su respuesta: pendiente, sin precio total ni fecha de respuesta, enviada, con la huella SHA-256 de un código de enlace.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar y guardar sin validar con el estado &quot;Finalizada&quot;.</td></tr><tr><td>2</td><td>Con el estado &quot;Rechazada&quot;.</td></tr><tr><td>3</td><td>Validar y guardar una pendiente y una respondida.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: se rechazan, solo en el estado. Paso 3: se aceptan.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1425 — Precio total

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1425)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Precio total</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los valores del precio total de una respuesta respondida.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional (number(10,2)); D-787</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La consulta CON-00000001 y el proveedor &quot;Distribuidora Pérez S.R.L.&quot;. Datos válidos de su respuesta: pendiente, sin precio total ni fecha de respuesta, enviada, con la huella SHA-256 de un código de enlace.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar una respondida con precio total -0,01.</td></tr><tr><td>2</td><td>Con 1500,001.</td></tr><tr><td>3</td><td>Con 100.000.000,00.</td></tr><tr><td>4</td><td>Guardar sin validar una con -0,01.</td></tr><tr><td>5</td><td>Validar y guardar una con 99.999.999,99.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 4: se rechazan (en la validación, solo en el precio total). Paso 5: se acepta.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 7. Item de la consulta

#### CP-1426 — Guarda sus datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1426)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Guarda sus datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el item guarde sus datos: sin responder, disponible y no disponible.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional (ItemConsulta); CO-40, CO-129; D-788, D-789</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La respuesta pendiente de Pérez en la consulta CON-00000001 y el producto empaquetado TOR001. Datos válidos del item: 20 unidades, sin responder (disponibilidad y precios vacíos). Disponible: precio unitario 75,00 y total 1500,00.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar el item sin responder.</td></tr><tr><td>2</td><td>Guardar uno disponible, a 75,00 y 1500,00.</td></tr><tr><td>3</td><td>Guardar uno no disponible.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los tres quedan guardados con sus datos.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1427 — Datos obligatorios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1427)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos obligatorios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la respuesta, el producto y la cantidad sean obligatorios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional; D-788</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La respuesta pendiente de Pérez en la consulta CON-00000001 y el producto empaquetado TOR001. Datos válidos del item: 20 unidades, sin responder (disponibilidad y precios vacíos). Disponible: precio unitario 75,00 y total 1500,00.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar sin respuesta.</td></tr><tr><td>2</td><td>Sin producto.</td></tr><tr><td>3</td><td>Sin cantidad.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechazan todas, con el error en el dato.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1428 — Cantidad solicitada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1428)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cantidad solicitada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la cantidad sea entera, mayor que 0 y de hasta 100.000.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32 paso 6; CO-40; D-788, D-897</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La respuesta pendiente de Pérez en la consulta CON-00000001 y el producto empaquetado TOR001. Datos válidos del item: 20 unidades, sin responder (disponibilidad y precios vacíos). Disponible: precio unitario 75,00 y total 1500,00.</td></tr>
<tr><th rowspan="10" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar con cantidad 0.</td></tr><tr><td>2</td><td>Guardarla sin validar.</td></tr><tr><td>3</td><td>Validar con cantidad -1.</td></tr><tr><td>4</td><td>Guardarla sin validar.</td></tr><tr><td>5</td><td>Validar con cantidad 2,5.</td></tr><tr><td>6</td><td>Validar y guardar con cantidad 1.</td></tr><tr><td>7</td><td>Validar con cantidad 100.001.</td></tr><tr><td>8</td><td>Guardarla sin validar.</td></tr><tr><td>9</td><td>Validar y guardar con cantidad 100.000.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 5, 7 y 8: se rechazan (en la validación, solo en la cantidad). Pasos 6 y 9: se aceptan.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1429 — Un producto por respuesta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1429)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto por respuesta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un producto aparezca una sola vez en cada respuesta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional; D-788</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La respuesta pendiente de Pérez en la consulta CON-00000001 y el producto empaquetado TOR001. Datos válidos del item: 20 unidades, sin responder (disponibilidad y precios vacíos). Disponible: precio unitario 75,00 y total 1500,00. Ya está guardado el item de TOR001 en la respuesta de Pérez. López también fue consultado.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar otro item de TOR001 en la respuesta de Pérez.</td></tr><tr><td>2</td><td>Guardarlo sin validar.</td></tr><tr><td>3</td><td>Guardar un item de TOR001 en la respuesta de López.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: se rechaza. Paso 3: se acepta.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1430 — Precios según la disponibilidad

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1430)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Precios según la disponibilidad</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los precios correspondan a la disponibilidad, con sus valores válidos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-33 pasos 3 y 5, excepción 5; CO-129; D-789</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La respuesta pendiente de Pérez en la consulta CON-00000001 y el producto empaquetado TOR001. Datos válidos del item: 20 unidades, sin responder (disponibilidad y precios vacíos). Disponible: precio unitario 75,00 y total 1500,00.</td></tr>
<tr><th rowspan="14" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar y guardar sin validar: un item sin responder con precio unitario.</td></tr><tr><td>2</td><td>Sin responder, con precio total.</td></tr><tr><td>3</td><td>No disponible, con los dos precios.</td></tr><tr><td>4</td><td>Disponible, sin precio unitario.</td></tr><tr><td>5</td><td>Disponible, sin precio total.</td></tr><tr><td>6</td><td>Disponible, con precio unitario 0,00.</td></tr><tr><td>7</td><td>Disponible, con precio total -0,01.</td></tr><tr><td>8</td><td>Validar uno disponible con precio unitario 75,001.</td></tr><tr><td>9</td><td>Validar uno disponible con precio total 100.000.000,00.</td></tr><tr><td>10</td><td>Validar y guardar uno sin responder y sin precios.</td></tr><tr><td>11</td><td>Uno no disponible y sin precios.</td></tr><tr><td>12</td><td>Uno disponible a 75,00 y 1500,00.</td></tr><tr><td>13</td><td>Uno disponible a 0,01 y 99.999.999,99.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 9: se rechazan; en la validación, solo en los precios que no corresponden o no son válidos. Pasos 10 a 13: se aceptan.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 8. Catálogo de precios

#### CP-1431 — El catálogo del proveedor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1431)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El catálogo del proveedor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el catálogo guarde su proveedor y que haya uno por proveedor.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional (CatalogoPrecios); D-792</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. Datos válidos de un item del catálogo: código TOR001, nombre &quot;Caja de tornillos 6x40&quot;, precio de compra 950,00.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar el catálogo de Pérez.</td></tr><tr><td>2</td><td>Validar y guardar sin validar otro catálogo de Pérez.</td></tr><tr><td>3</td><td>Guardar el catálogo de López.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: queda guardado. Paso 2: se rechaza. Paso 3: se acepta.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1432 — Item del catálogo: datos, obligatorios y largos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1432)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Item del catálogo: datos, obligatorios y largos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los datos del item del catálogo, los obligatorios y los largos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional (ItemCatalogoPrecios); D-791, D-846, D-869, D-882</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. Datos válidos de un item del catálogo: código TOR001, nombre &quot;Caja de tornillos 6x40&quot;, precio de compra 950,00. El catálogo de Pérez.</td></tr>
<tr><th rowspan="11" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar el item con los datos válidos.</td></tr><tr><td>2</td><td>Validar sin catálogo.</td></tr><tr><td>3</td><td>Sin código.</td></tr><tr><td>4</td><td>Sin precio de compra.</td></tr><tr><td>5</td><td>Con un código de 21 caracteres.</td></tr><tr><td>6</td><td>Con un nombre de 301 caracteres.</td></tr><tr><td>7</td><td>Guardar sin validar uno sin precio de compra.</td></tr><tr><td>8</td><td>Validar uno con un código de 20 caracteres y un nombre de 300.</td></tr><tr><td>9</td><td>Validar y guardar uno sin nombre.</td></tr><tr><td>10</td><td>Validar uno con el código TOR-001 (con un guion).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: queda guardado con sus datos. Pasos 2 a 7: se rechazan (en la validación, con el error en el dato). Pasos 8 y 9: se aceptan. Paso 10: se rechaza, con el error en el código (D-882).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1433 — Item del catálogo: precio de compra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1433)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Item del catálogo: precio de compra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los valores del precio de compra.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional (number(10,2)); D-791</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. Datos válidos de un item del catálogo: código TOR001, nombre &quot;Caja de tornillos 6x40&quot;, precio de compra 950,00. El catálogo de Pérez.</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar con precio -0,01.</td></tr><tr><td>2</td><td>Con 950,001.</td></tr><tr><td>3</td><td>Con 100.000.000,00.</td></tr><tr><td>4</td><td>Guardar sin validar uno con -0,01.</td></tr><tr><td>5</td><td>Validar y guardar uno con 0,00.</td></tr><tr><td>6</td><td>Validar y guardar uno con 99.999.999,99.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 4: se rechazan (en la validación, solo en el precio). Pasos 5 y 6: se aceptan.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1434 — Código único en cada catálogo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1434)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Código único en cada catálogo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un código aparezca una sola vez en cada catálogo y pueda repetirse en otro.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-791</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. Datos válidos de un item del catálogo: código TOR001, nombre &quot;Caja de tornillos 6x40&quot;, precio de compra 950,00. Los catálogos de Pérez (con el item TOR001) y de López.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar otro item TOR001 en el catálogo de Pérez.</td></tr><tr><td>2</td><td>Guardarlo sin validar.</td></tr><tr><td>3</td><td>Guardar un item TOR001 en el catálogo de López.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: se rechaza. Paso 3: se acepta.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 9. Archivo del catálogo

#### CP-1435 — Guarda sus datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1435)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Guarda sus datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el archivo guarde sus datos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional (ArchivoExcel); CU-27 paso 4; D-793</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. Datos válidos de un archivo: ruta catalogos/lista_perez.xlsx, nombre lista_perez.xlsx, huella SHA-256 del contenido, subido el 10/11/2026 a las 9, el más reciente.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar el archivo de Pérez con los datos válidos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Queda guardado con sus datos, también la fecha y la hora de subida.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1436 — Datos obligatorios y largos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1436)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos obligatorios y largos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los datos obligatorios y los largos máximos del archivo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional; D-793</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. Datos válidos de un archivo: ruta catalogos/lista_perez.xlsx, nombre lista_perez.xlsx, huella SHA-256 del contenido, subido el 10/11/2026 a las 9, el más reciente.</td></tr>
<tr><th rowspan="10" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar sin proveedor.</td></tr><tr><td>2</td><td>Sin ruta.</td></tr><tr><td>3</td><td>Sin nombre.</td></tr><tr><td>4</td><td>Sin huella.</td></tr><tr><td>5</td><td>Sin fecha y hora de subida.</td></tr><tr><td>6</td><td>Con una ruta de 101 caracteres.</td></tr><tr><td>7</td><td>Con un nombre de 101 caracteres.</td></tr><tr><td>8</td><td>Con una huella de 71 caracteres.</td></tr><tr><td>9</td><td>Validar con una ruta y un nombre de 100 caracteres y una huella de 70.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 8: se rechazan, con el error en el dato. Paso 9: se acepta.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1437 — Un solo archivo más reciente por proveedor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1437)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un solo archivo más reciente por proveedor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un proveedor tenga un solo archivo más reciente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-27 secuencia alternativa 4; D-793</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. Datos válidos de un archivo: ruta catalogos/lista_perez.xlsx, nombre lista_perez.xlsx, huella SHA-256 del contenido, subido el 10/11/2026 a las 9, el más reciente. Ya está guardado el archivo más reciente de Pérez.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Validar otro archivo de Pérez marcado como el más reciente.</td></tr><tr><td>2</td><td>Guardarlo sin validar.</td></tr><tr><td>3</td><td>Guardar dos archivos de Pérez que no son los más recientes.</td></tr><tr><td>4</td><td>Guardar el archivo más reciente de López.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: se rechaza. Pasos 3 y 4: se aceptan.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 1 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 10. Borrados

#### CP-1438 — No se borra lo que está referenciado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1438)</th></tr>
<tr><th align="left">Título</th><td colspan="2">No se borra lo que está referenciado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se borren los datos que otros datos del módulo usan.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-794</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">En cada paso se arma solo el dato que se borra y el único dato que lo usa (la consulta CON-00000001 del empleado, la respuesta de Pérez, el producto TOR001, el catálogo de Pérez), para que ninguna otra relación impida el borrado.</td></tr>
<tr><th rowspan="9" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Borrar a Pérez, que tiene solo una respuesta.</td></tr><tr><td>2</td><td>Borrar la consulta, que tiene solo una respuesta.</td></tr><tr><td>3</td><td>Borrar la respuesta, que tiene un item.</td></tr><tr><td>4</td><td>Borrar el producto TOR001, que está en un item de la consulta.</td></tr><tr><td>5</td><td>Borrar el empleado, que tiene solo una consulta, sin respuestas.</td></tr><tr><td>6</td><td>Borrar a Pérez, que tiene solo su catálogo, sin items.</td></tr><tr><td>7</td><td>Borrar el catálogo de Pérez, que tiene un item.</td></tr><tr><td>8</td><td>Borrar a Pérez, que tiene solo un archivo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Ningún borrado se hace: cada uno informa que el dato está protegido. Siguen el dato que se quiso borrar y el que lo usa.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 2 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 11. Lectura del catálogo

#### CP-1485 — Lee un .xlsx

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1485)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lee un .xlsx</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la lectura de un .xlsx: las tres columnas por su título, en cualquier orden, con columnas de más, el nombre opcional, el precio 0 y un código numérico.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-27 paso 2; RF-08; D-825 a D-827, D-834, D-845</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Archivos armados en la prueba.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Un .xlsx (lista_perez.xlsx) con los títulos Código, Nombre y Precio y los productos TOR001, TOR002 y CEM001.</td></tr><tr><td>2</td><td>Un .xlsx con los títulos Marca, PRECIO UNITARIO, codigo del producto, Nombre del Producto y Stock, el código &quot;  tor001 &quot; y una fila vacía.</td></tr><tr><td>3</td><td>Un .xlsx con TOR001 sin nombre.</td></tr><tr><td>4</td><td>Un .xlsx con TOR001 a precio 0.</td></tr><tr><td>5</td><td>Un .xlsx con el código numérico 1001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los tres productos, con los precios 950,00, 1200,50 y 8200,00. Paso 2: un solo producto, TOR001 (en mayúsculas, sin espacios). Paso 3: TOR001 con el nombre vacío. Paso 4: TOR001 a 0,00. Paso 5: el código 1001, como texto.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1486 — Lee un .csv

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1486)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lee un .csv</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la lectura de un .csv con punto y coma o coma, los precios con coma o punto decimal y las codificaciones aceptadas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-826</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Archivos armados en la prueba.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Un .csv con punto y coma, en UTF-8 con la marca de Excel, y el precio 1.234,56.</td></tr><tr><td>2</td><td>Con coma, en UTF-8, y el precio 1234.56.</td></tr><tr><td>3</td><td>Con punto y coma, en Windows-1252, y el precio 1234,56.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los tres: TOR001, Caja de tornillos 6x40, 1234,56.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1487 — Otro formato

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1487)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Otro formato</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se acepten solo .xlsx y .csv, sin distinguir mayúsculas en la extensión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-826, D-829</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Archivos armados en la prueba.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer lista.xls, lista.docx, lista.txt y un archivo sin extensión.</td></tr><tr><td>2</td><td>Leer un .xlsx llamado LISTA.XLSX.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: cada uno se rechaza con El archivo debe ser .xlsx o .csv. Paso 2: se lee.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1488 — Más de 5 MB

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1488)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Más de 5 MB</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el tamaño máximo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-829, D-845</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un .csv de más de 5 MB y uno de exactamente 5 MB (5.242.880 bytes).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer el de más de 5 MB.</td></tr><tr><td>2</td><td>Leer el de exactamente 5 MB.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza con El archivo supera los 5 MB. Paso 2: se lee, con todos sus productos.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1489 — Un archivo que no se puede leer

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1489)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un archivo que no se puede leer</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica un .xlsx dañado y un .csv con una codificación no aceptada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-829</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Archivos armados en la prueba.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer un .xlsx que no es un libro de Excel.</td></tr><tr><td>2</td><td>Leer un .csv con bytes que no son UTF-8 ni Windows-1252.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos se rechazan con No se pudo leer el archivo.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1490 — Falta una columna o no hay productos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1490)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falta una columna o no hay productos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los problemas de estructura.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-825, D-828</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Archivos armados en la prueba.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Un .xlsx sin la columna del código (título Producto).</td></tr><tr><td>2</td><td>Sin la del nombre (Descripción).</td></tr><tr><td>3</td><td>Sin la del precio (Costo).</td></tr><tr><td>4</td><td>Solo con los títulos.</td></tr><tr><td>5</td><td>Sin la del nombre ni la del precio (Descripción y Costo).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 4: cada uno se rechaza con El catálogo tiene 1 problema: y su mensaje (Falta la columna del código. / del nombre. / del precio. / El catálogo no tiene productos.). Paso 5: El catálogo tiene 2 problemas:, Falta la columna del nombre. y Falta la columna del precio. (D-845).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1491 — Los problemas de cada fila

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1491)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los problemas de cada fila</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los problemas de las filas, con su número.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-827, D-828, D-845, D-846, D-869</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un .xlsx con una fila buena (2) y una por cada problema (3 a 9): sin código, código de 21, nombre de 301, sin precio, precio de texto, precio negativo, precio con tres decimales; la fila 10 con el precio máximo (99.999.999,99, bien), la 11 con 100.000.000, la 12 con un valor lógico (VERDADERO) y la 13 con el texto inf.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leerlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza con El catálogo tiene 10 problemas: y un mensaje por fila, en orden (Fila 3: falta el código. … Fila 9: el precio tiene más de dos decimales.; Fila 11: el precio no puede superar 99.999.999,99.; Fila 12 y Fila 13: el precio no es un número.).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 10 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1579 — Un código con otros símbolos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1579)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un código con otros símbolos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el código tenga solo letras y números.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-27 paso 2; RF-08; D-882</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un .xlsx con TOR-001 (fila 2), TOR.002 (3), TOR 003 (4), CAÑ001 (5) y tor004 (6).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leerlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza con El catálogo tiene 4 problemas: y, para las filas 2 a 5, Fila N: el código solo puede tener letras y números, sin espacios ni otros símbolos. (tor004 pasa a TOR004 y se acepta).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1492 — Un código repetido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1492)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un código repetido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un código no se repita, sin distinguir mayúsculas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-827, D-828</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un .xlsx con TOR001 (fila 2), CEM001 y tor001 (fila 4).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leerlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza: El catálogo tiene 1 problema: / Fila 4: el código TOR001 está repetido (también en la fila 2).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1493 — Más de diez problemas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1493)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Más de diez problemas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se informe el total y solo los diez primeros.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-828, D-845</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un .xlsx con 23 productos sin precio y uno con 10.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer el de 23.</td></tr><tr><td>2</td><td>Leer el de 10.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: El catálogo tiene 23 problemas (se muestran los primeros 10): y los problemas de las filas 2 a 11. Paso 2: El catálogo tiene 10 problemas: (sin la aclaración) y los diez problemas.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 12. Procesamiento del catálogo

#### CP-1494 — El primer catálogo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1494)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El primer catálogo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el primer catálogo cree el catálogo, sus productos y el registro del archivo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-27 pasos 3 y 4; RF-08, RF-09; D-830, D-831, D-834, D-846, D-869</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot;, sin catálogo. Un .xlsx (lista_perez.xlsx) con los títulos Código, Nombre y Precio y los productos TOR001, TOR002 y CEM001. Son las 9:00 del 10/11/2026.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar el catálogo de Pérez.</td></tr><tr><td>2</td><td>En otra prueba, cargarle a Pérez un catálogo con TOR001 y un nombre de exactamente 300 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el catálogo tiene los tres productos con sus nombres y precios. Queda registrado el archivo: de Pérez, lista_perez.xlsx, el más reciente, del 10/11/2026 a las 9:00, guardado en catalogos/, con su huella de 64 caracteres. El resumen: 3 productos, los tres nuevos, ninguno cambiado ni quitado. Paso 2: TOR001 queda guardado con el nombre completo (D-846, D-869).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 10 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1495 — Un catálogo nuevo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1495)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un catálogo nuevo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un catálogo nuevo agregue, actualice y quite productos, y registre el archivo como el más reciente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-27 paso 3, secuencias alternativas 3 y 4; RF-08; D-830, D-831</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Pérez con su primer catálogo, lista_perez.xlsx, cargado el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00). Un catálogo nuevo (lista_diciembre.xlsx): TOR001 a 990 (cambia el precio), CEM001 con otro nombre, TOR003 y TOR004 (nuevos); TOR002 ya no está.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar el catálogo nuevo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El catálogo queda con TOR001 a 990, CEM001 con el nombre nuevo, TOR003 y TOR004, sin TOR002. lista_perez.xlsx deja de ser el más reciente y lista_diciembre.xlsx lo es. Sigue habiendo un solo catálogo. El resumen: 4 productos, nuevos TOR003 y TOR004, con el precio cambiado TOR001, quitado TOR002.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1496 — El mismo archivo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1496)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El mismo archivo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un archivo idéntico al más reciente no cambie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-831, D-835</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Pérez con su primer catálogo, lista_perez.xlsx, cargado el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar el mismo contenido con otro nombre (otra_copia.xlsx).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El resumen dice que no tiene cambios; el catálogo y los archivos no cambian; no se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1497 — El resumen no cambia nada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1497)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El resumen no cambia nada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el resumen diga qué cambiaría sin cambiar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-834, D-839</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Pérez con su primer catálogo, lista_perez.xlsx, cargado el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00). Los productos leídos: TOR001 a 990 y TOR009.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el resumen.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">2 productos: nuevo TOR009, con el precio cambiado TOR001, quitados CEM001 y TOR002. El catálogo y los archivos no cambian.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1498 — El anuncio de la actualización

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1498)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El anuncio de la actualización</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el anuncio del catálogo procesado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-27 paso 5; RF-08; D-835</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Pérez con su primer catálogo, lista_perez.xlsx, cargado el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00). Un catálogo nuevo (lista_diciembre.xlsx): TOR001 a 990 (cambia el precio), CEM001 con otro nombre, TOR003 y TOR004 (nuevos); TOR002 ya no está. El gerente.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar el catálogo nuevo, como el gerente.</td></tr><tr><td>2</td><td>Cargar el primer catálogo de Pérez (sin catálogo) con solo TOR001, sin usuario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Actualización de catálogo&quot;, del gerente, con Distribuidora Pérez S.R.L.: 2 nuevos (TOR003, TOR004), 1 con el precio cambiado (TOR001), 1 que ya no está (TOR002). Paso 2: sin usuario, con Distribuidora Pérez S.R.L.: 1 nuevo (TOR001).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1499 — Un archivo inválido no cambia nada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1499)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un archivo inválido no cambia nada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un catálogo rechazado no cambie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-08; D-828</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Pérez con su primer catálogo, lista_perez.xlsx, cargado el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar un .xlsx con un producto sin precio.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza; el catálogo y los archivos no cambian; no se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1518 — Un catálogo que solo cambia nombres

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1518)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un catálogo que solo cambia nombres</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un catálogo con los mismos precios y algún nombre distinto se guarde.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-08; D-831, D-835, D-845</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Pérez con su primer catálogo, lista_perez.xlsx, cargado el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar lista_renombrada.xlsx: los mismos productos y precios, con CEM001 como Bolsa de cemento portland 25 kg.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El resumen no tiene nuevos, cambiados ni quitados, pero no es sin cambios; CEM001 queda con el nombre nuevo; lista_renombrada.xlsx es el archivo más reciente; se anuncia Distribuidora Pérez S.R.L.: sin cambios de precios ni de productos.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (mutación 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 13. Alta y modificación con el catálogo

#### CP-1500 — Alta y modificación con el catálogo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1500)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta y modificación con el catálogo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta y la modificación carguen el catálogo, y que uno inválido no deje registrar ni modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (lectura y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 2 y excepción 4a; CU-29; CO-32, CO-34; D-832</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Archivos armados en la prueba.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta a Pérez con Un .xlsx (lista_perez.xlsx) con los títulos Código, Nombre y Precio y los productos TOR001, TOR002 y CEM001.</td></tr><tr><td>2</td><td>Dar de alta a Pérez con un .xlsx con un producto sin precio.</td></tr><tr><td>3</td><td>Modificar a Pérez (con catálogo) con el nombre Pérez Mayorista y un catálogo con solo TOR009.</td></tr><tr><td>4</td><td>Modificar a Pérez con el nombre Pérez Mayorista y un catálogo sin productos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Pérez queda con los tres productos y lista_perez.xlsx como el más reciente. Paso 2: se rechaza y no queda ningún proveedor, catálogo ni archivo. Paso 3: Pérez Mayorista, con solo TOR009. Paso 4: se rechaza; el nombre y el catálogo no cambian.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 14. Rendimiento

#### CP-1501 — Mil artículos en menos de un minuto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1501)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Mil artículos en menos de un minuto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica RNF-12.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Rendimiento</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-12; D-841</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot;, sin catálogo. Su primer catálogo, de 1000 artículos.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer, resumir y cargar un catálogo de 1000 artículos que reemplaza al anterior: 200 con el precio cambiado, 100 nuevos y 100 que ya no están.</td></tr><tr><td>2</td><td>Medir el tiempo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Menos de 60 segundos. El resumen: 200 cambiados, 100 quitados, 100 nuevos; el catálogo queda con 1000 productos.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 15. Limpieza de los archivos temporales

#### CP-1502 — Borra los temporales de más de un día

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1502)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Borra los temporales de más de un día</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la tarea de limpieza.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (tarea), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-836, D-837</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">En temporales/, un archivo de hace dos días, uno de hace 20 horas y uno reciente; en catalogos/, un archivo de hace dos días.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr la tarea.</td></tr><tr><td>2</td><td>Correrla sin la carpeta temporales/.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se borra solo el temporal de hace dos días; quedan el de hace 20 horas, el reciente y el catálogo guardado. Paso 2: no falla.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1503 — Programada a las 00:00

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1503)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Programada a las 00:00</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la programación de la tarea.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (configuración)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-837</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La configuración del sistema.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar la tarea en la programación de Celery.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Está una sola vez, a las 00:00.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 16. Catálogos por correo

#### CP-1519 — Se procesa el catálogo de un proveedor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1519)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Se procesa el catálogo de un proveedor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el catálogo que manda un proveedor por correo se procese.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (revisión de la casilla, lectura, modelo y avisos; casilla simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-27 pasos 1 a 5; RF-08; D-847, D-848, D-849</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La casilla de los catálogos configurada (imap.gama.com, puerto 993, catalogos@gama.com) y reemplazada por una casilla simulada con los correos de la prueba (D-855). &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar), activo, con su catálogo lista_perez.xlsx: TOR001, TOR002 y CEM001. El gerente activo (gerente@gama.com).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar la casilla con un correo no leído de &quot;Ventas Pérez &lt;VENTAS@Perez.com.ar&gt;&quot; con lista_diciembre.xlsx: TOR001 a 990, CEM001 y TOR003.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se revisa 1 correo: la casilla se abre con el servidor, el puerto, el usuario y la contraseña configurados, en INBOX; el correo queda leído y la sesión se cierra. El catálogo de Pérez queda con CEM001, TOR001 y TOR003; lista_diciembre.xlsx es el archivo más reciente. Se anuncia, sin usuario, &quot;Actualización de catálogo&quot;: Distribuidora Pérez S.R.L.: 1 nuevo (TOR003), 1 con el precio cambiado (TOR001), 1 que ya no está (TOR002). No se envía ningún correo.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 7 y mutación 6 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1520 — Un catálogo sin cambios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1520)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un catálogo sin cambios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un catálogo igual al actual no cambie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (revisión de la casilla, lectura, modelo y avisos; casilla simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-831, D-849</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La casilla de los catálogos configurada (imap.gama.com, puerto 993, catalogos@gama.com) y reemplazada por una casilla simulada con los correos de la prueba (D-855). &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar), activo, con su catálogo lista_perez.xlsx: TOR001, TOR002 y CEM001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar la casilla con un correo de Pérez con otra_copia.xlsx, con los mismos productos y precios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El correo queda leído; el catálogo y los archivos no cambian; no se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 7 y mutación 6 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1521 — Un nombre de archivo con tildes y espacios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1521)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un nombre de archivo con tildes y espacios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el archivo se guarde con el nombre que mandó el proveedor y que la extensión no distinga mayúsculas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (revisión de la casilla, lectura, modelo y avisos; casilla simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-849, D-850, D-857</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La casilla de los catálogos configurada (imap.gama.com, puerto 993, catalogos@gama.com) y reemplazada por una casilla simulada con los correos de la prueba (D-855). &quot;López Herramientas&quot; (contacto@lopez.com), activo, sin catálogo.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar la casilla con un correo de López con &quot;Lista de precios — noviembre ñandú.xlsx&quot;.</td></tr><tr><td>2</td><td>En otra prueba, con un correo de López con LISTA.CSV (la extensión en mayúsculas).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el archivo de López queda registrado con ese nombre, como el más reciente. Paso 2: LISTA.CSV se procesa y queda registrado (D-857).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 7 y mutación 6 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1522 — Remitentes que no son proveedores activos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1522)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Remitentes que no son proveedores activos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se ignoren los correos de otros remitentes y de proveedores dados de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (revisión de la casilla, lectura, modelo y avisos; casilla simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-27 precondición; D-848</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La casilla de los catálogos configurada (imap.gama.com, puerto 993, catalogos@gama.com) y reemplazada por una casilla simulada con los correos de la prueba (D-855). &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar), activo, con su catálogo lista_perez.xlsx: TOR001, TOR002 y CEM001. &quot;Ferretera Gómez&quot; (pedidos@gomez.com), dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar la casilla con un correo de ofertas@publicidad.com y uno de pedidos@gomez.com, los dos con un catálogo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se revisan 2 correos y quedan leídos; ningún catálogo cambia; no se anuncia nada ni se envía ningún correo.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 7 y mutación 6 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1523 — Correos sin un catálogo adjunto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1523)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Correos sin un catálogo adjunto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se ignoren los correos sin un .xlsx ni un .csv.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (revisión de la casilla, lectura, modelo y avisos; casilla simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-849</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La casilla de los catálogos configurada (imap.gama.com, puerto 993, catalogos@gama.com) y reemplazada por una casilla simulada con los correos de la prueba (D-855). &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar), activo, con su catálogo lista_perez.xlsx: TOR001, TOR002 y CEM001. El gerente activo (gerente@gama.com).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar la casilla con tres correos de Pérez: sin adjuntos; con factura.pdf y lista.xls; con solo un logo incrustado en el cuerpo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se revisan 3 correos y quedan leídos; el catálogo no cambia; no se anuncia nada ni se envía ningún correo.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 7 y mutación 6 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1524 — Un catálogo entre otros adjuntos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1524)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un catálogo entre otros adjuntos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se procese el único catálogo, ignorando los demás adjuntos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (revisión de la casilla, lectura, modelo y avisos; casilla simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-849</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La casilla de los catálogos configurada (imap.gama.com, puerto 993, catalogos@gama.com) y reemplazada por una casilla simulada con los correos de la prueba (D-855). &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar), activo, con su catálogo lista_perez.xlsx: TOR001, TOR002 y CEM001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar la casilla con un correo de Pérez con factura.pdf, lista.csv (TOR001 a 990), foto.jpg y un logo incrustado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El catálogo de Pérez queda con TOR001 a 990; lista.csv es el archivo más reciente; se anuncia la actualización.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 7 y mutación 6 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1525 — Más de un catálogo adjunto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1525)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Más de un catálogo adjunto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que con más de un catálogo no se procese ninguno y se avise al gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (revisión de la casilla, lectura, modelo y avisos; casilla simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-842, D-849</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La casilla de los catálogos configurada (imap.gama.com, puerto 993, catalogos@gama.com) y reemplazada por una casilla simulada con los correos de la prueba (D-855). &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar), activo, con su catálogo lista_perez.xlsx: TOR001, TOR002 y CEM001. El gerente activo (gerente@gama.com).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar la casilla con un correo de Pérez con lista_a.xlsx y lista_b.csv.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El correo queda leído; el catálogo y los archivos no cambian; se anuncia, sin usuario y solo para el gerente, &quot;Catálogo rechazado&quot;: Distribuidora Pérez S.R.L. (lista_a.xlsx, lista_b.csv): El correo tiene más de un catálogo adjunto (.xlsx o .csv): debe enviarse uno solo.; un correo al gerente con el asunto Catálogo rechazado: Distribuidora Pérez S.R.L. y ese mensaje.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 7 y mutación 6 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1526 — Un catálogo con problemas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1526)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un catálogo con problemas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un catálogo rechazado se avise al gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (revisión de la casilla, lectura, modelo y avisos; casilla simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-27 excepción 2; RF-08; D-828, D-842</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La casilla de los catálogos configurada (imap.gama.com, puerto 993, catalogos@gama.com) y reemplazada por una casilla simulada con los correos de la prueba (D-855). &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar), activo, con su catálogo lista_perez.xlsx: TOR001, TOR002 y CEM001. El gerente activo (gerente@gama.com).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar la casilla con un correo de Pérez con lista.xlsx sin la columna del precio (título Costo).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El catálogo no cambia; se anuncia, sin usuario, &quot;Catálogo rechazado&quot;: Distribuidora Pérez S.R.L. (lista.xlsx): El catálogo tiene 1 problema: Falta la columna del precio.; el correo al gerente con el cuerpo de D-842.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 7 y mutación 6 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1527 — Varios correos, en el orden en que llegaron

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1527)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Varios correos, en el orden en que llegaron</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el orden y que cada correo se procese.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (revisión de la casilla, lectura, modelo y avisos; casilla simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-850</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La casilla de los catálogos configurada (imap.gama.com, puerto 993, catalogos@gama.com) y reemplazada por una casilla simulada con los correos de la prueba (D-855). &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar), activo, con su catálogo lista_perez.xlsx: TOR001, TOR002 y CEM001. &quot;López Herramientas&quot; (contacto@lopez.com), activo, sin catálogo.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar la casilla con tres correos: de Pérez con lista_1.xlsx (TOR001 a 990, CEM001 y TOR003.), de López con lopez.xlsx y de Pérez con lista_2.xlsx (TOR001 a 1000).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se revisan 3 correos y quedan leídos. Pérez queda con TOR001 a 1000,00 y sus archivos, en orden: lista_perez.xlsx, lista_1.xlsx y lista_2.xlsx (el más reciente). López queda con lopez.xlsx. Se anuncian tres actualizaciones.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 7 y mutación 6 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1528 — Solo los correos no leídos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1528)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo los correos no leídos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un correo ya leído no se procese.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (revisión de la casilla, lectura, modelo y avisos; casilla simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-847</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La casilla de los catálogos configurada (imap.gama.com, puerto 993, catalogos@gama.com) y reemplazada por una casilla simulada con los correos de la prueba (D-855). &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar), activo, con su catálogo lista_perez.xlsx: TOR001, TOR002 y CEM001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar la casilla con un correo de Pérez con un catálogo, ya leído.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se revisan 0 correos; el catálogo no cambia; no se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 7 y mutación 6 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1529 — Una falla inesperada no corta la revisión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1529)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una falla inesperada no corta la revisión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el aviso de una falla del sistema y que la revisión siga.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (revisión de la casilla, lectura, modelo y avisos; casilla simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-853, D-857</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La casilla de los catálogos configurada (imap.gama.com, puerto 993, catalogos@gama.com) y reemplazada por una casilla simulada con los correos de la prueba (D-855). &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar), activo, con su catálogo lista_perez.xlsx: TOR001, TOR002 y CEM001. &quot;López Herramientas&quot; (contacto@lopez.com), activo, sin catálogo. El gerente activo (gerente@gama.com). En el paso 1, guardar el archivo falla (la base no responde).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar la casilla con un correo de Pérez con lista.xlsx y uno de López con lopez.xlsx.</td></tr><tr><td>2</td><td>En otra prueba, sin la falla al guardar: la búsqueda del proveedor falla con el primer correo (la base no responde).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se revisan 2 correos y quedan leídos; ningún catálogo cambia; se anuncian, solo para el gerente, dos &quot;Catálogo rechazado&quot;: Distribuidora Pérez S.R.L. (lista.xlsx): No se pudo procesar el catálogo por un error inesperado. y López Herramientas (lopez.xlsx): …; dos correos al gerente con ese mensaje; el error queda en el log. Paso 2: se revisan los 2 correos y quedan leídos; el de Pérez no cambia nada y su error queda en el log, sin avisar (no se sabe de qué proveedor era); el de López se procesa (D-857).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 7 y mutación 6 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1530 — No se puede conectar a la casilla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1530)</th></tr>
<tr><th align="left">Título</th><td colspan="2">No se puede conectar a la casilla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las fallas de conexión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (revisión de la casilla, lectura, modelo y avisos; casilla simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-851, D-857</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La casilla de los catálogos configurada (imap.gama.com, puerto 993, catalogos@gama.com) y reemplazada por una casilla simulada con los correos de la prueba (D-855). &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar), activo, con su catálogo lista_perez.xlsx: TOR001, TOR002 y CEM001. &quot;López Herramientas&quot; (contacto@lopez.com), activo, sin catálogo.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar la casilla cuando el servidor no responde.</td></tr><tr><td>2</td><td>Revisarla cuando la contraseña es incorrecta.</td></tr><tr><td>3</td><td>Después de cada una, revisarla con la casilla andando.</td></tr><tr><td>4</td><td>Con un correo de Pérez y uno de López, la conexión se corta al pedir el segundo.</td></tr><tr><td>5</td><td>Con un correo de Pérez, falla el cierre de la sesión.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: no se revisa (no devuelve un número); el catálogo no cambia; no se anuncia nada ni se envía ningún correo; el error queda en el log. Paso 3: la revisión se hace (el bloqueo no quedó puesto) y el correo queda leído. Paso 4: se revisa 1 correo: el de Pérez se procesa y el de López queda sin leer, para la revisión siguiente; no se avisa nada; el error queda en el log y el bloqueo, liberado. Paso 5: se revisa 1 correo y se procesa; el error del cierre queda en el log.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 7 y mutación 6 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1531 — Sin la casilla configurada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1531)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin la casilla configurada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que sin servidor no se revise nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (revisión de la casilla, lectura, modelo y avisos; casilla simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-847</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Sin servidor en la configuración. &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar), activo, con su catálogo lista_perez.xlsx: TOR001, TOR002 y CEM001. Un correo de Pérez no leído.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar la casilla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se revisa: no se conecta a la casilla y el correo sigue sin leer.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 7 y mutación 6 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1532 — El bloqueo de la revisión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1532)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El bloqueo de la revisión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no haya dos revisiones a la vez y que el bloqueo sea solo de los catálogos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (revisión de la casilla, lectura, modelo y avisos; casilla simulada), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-852</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La casilla de los catálogos configurada (imap.gama.com, puerto 993, catalogos@gama.com) y reemplazada por una casilla simulada con los correos de la prueba (D-855). &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar), activo, con su catálogo lista_perez.xlsx: TOR001, TOR002 y CEM001. Son las 10:00.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Mientras una revisión está en curso, empezar otra.</td></tr><tr><td>2</td><td>En la misma revisión, 31 minutos después, empezar otra.</td></tr><tr><td>3</td><td>En otra prueba, con el bloqueo puesto y otra llave del caché, revisar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la segunda no hace nada. Paso 2: ya se hace (el bloqueo venció a los 30 minutos). Al terminar, el bloqueo queda liberado. Paso 3: no se conecta a la casilla; la otra llave del caché no cambia.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 7 y mutación 6 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1533 — La tarea programada cada 5 minutos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1533)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La tarea programada cada 5 minutos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la programación y que la tarea revise la casilla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (configuración y tarea), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-847, D-854</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La casilla de los catálogos configurada (imap.gama.com, puerto 993, catalogos@gama.com) y reemplazada por una casilla simulada con los correos de la prueba (D-855). &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar), activo, con su catálogo lista_perez.xlsx: TOR001, TOR002 y CEM001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar la tarea en CELERY_BEAT_SCHEDULE.</td></tr><tr><td>2</td><td>Ejecutar la tarea con un correo de Pérez con lista.xlsx.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: una sola entrada, apps.proveedores.tasks.revisar_catalogos_por_correo, cada 5 minutos. Paso 2: el correo queda leído y lista.xlsx es el archivo más reciente de Pérez.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 7 y mutación 6 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1534 — El comando revisar_catalogos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1534)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El comando revisar_catalogos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el comando para revisar la casilla a mano.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (comando), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-854, D-857</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La casilla de los catálogos configurada (imap.gama.com, puerto 993, catalogos@gama.com) y reemplazada por una casilla simulada con los correos de la prueba (D-855). &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar), activo, con su catálogo lista_perez.xlsx: TOR001, TOR002 y CEM001.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar python manage.py revisar_catalogos con un correo de Pérez.</td></tr><tr><td>2</td><td>Ejecutarlo sin servidor en la configuración.</td></tr><tr><td>3</td><td>Ejecutarlo con la casilla sin correos nuevos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Correos revisados: 1. Paso 2: No se revisó la casilla: no está configurada, hay otra revisión en curso o no se pudo conectar (el detalle queda en el registro). Paso 3: Correos revisados: 0. (D-857).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 7 y mutación 6 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| CU-28 (alta de proveedor), CO-32 y su DSD | CP-1386 a CP-1398 |
| CU-29 (modificación de proveedor), CO-33, CO-34 y su DSD | CP-1399 a CP-1402, CP-1409 |
| CU-30 (baja de proveedor), CO-35, CO-36 y sus DSD | CP-1403 a CP-1409 |
| RF-09 (registrar y modificar proveedores) | CP-1386, CP-1399 |
| Modelo relacional (`Proveedor`) | CP-1390, CP-1393, CP-1394, CP-1397, CP-1410 |
| Modelo relacional (`Consulta`), CU-32, CU-35, CO-37, CO-41, RF-07 | CP-1403, CP-1411 a CP-1418 |
| Modelo relacional (`RespuestaProveedor`), CU-32 paso 7, CU-33, CO-38, CO-128, CO-130 | CP-1419 a CP-1425 |
| Modelo relacional (`ItemConsulta`), CU-32 paso 6, CU-33, CO-40, CO-129 | CP-1426 a CP-1430 |
| Modelo relacional (`CatalogoPrecios`, `ItemCatalogoPrecios`), CU-27, CU-36, RF-08, RF-10 | CP-1431 a CP-1434 |
| Modelo relacional (`ArchivoExcel`), CU-27 paso 4, RF-08 | CP-1435 a CP-1437 |
| Borrados (baja lógica) | CP-1438 |
| CU-27 (análisis y conversión del catálogo), RF-08 | CP-1485 a CP-1499, CP-1518 |
| CU-28, CU-29 (el catálogo en el alta y la modificación), CO-32, CO-34, RF-09 | CP-1500 |
| RNF-12 (rendimiento) | CP-1501 |
| Los archivos temporales (D-836, D-837) | CP-1502, CP-1503 |
| CU-27 (los catálogos que llegan por correo), RF-08 | CP-1519 a CP-1534 |

---

## 5. Cambios a realizar en la documentación del TF

Anotados también en `Cambios_pendiente_documentacion2.md` (sección 1.1 y sección 1.7).

| Dónde | Cambio | Decisión |
|---|---|---|
| Modelo relacional, `Consulta` | Agregar `cod_consulta`: varchar2(30), not null, único; CON- y ocho dígitos. | D-778 |
| Modelo relacional, `Proveedor` | `correo_proveedor` único sin distinguir mayúsculas. `telefono_proveedor` y `direccion_proveedor` siguen NOT NULL: sin dato se guarda texto vacío. | D-767, D-769 |
| Modelo relacional, enum `estado_consulta` | Definirlo: &quot;Pendiente&quot;, &quot;Finalizada&quot; y &quot;Errónea&quot; (D-897). | D-783, D-897 |
| Modelo relacional, `item_consulta.cant_solicitada` | No puede superar 100.000. | D-897 |
| Modelo relacional, `Consulta` | `id_usuario` puede quedar vacío (solo en la automática); agregar `es_automatica` (bool). | D-780 |
| Modelo relacional, `RespuestaProveedor` | Agregar `codigo_enlace` (varchar2(64), único), `enviado` (bool) y `fecha_hora_respuesta` (datetime). Único por (`id_proveedor`, `id_consulta`). | D-784, D-786 |
| Modelo relacional, `ItemConsulta` | Único por (`id_respuesta`, `id_producto`). | D-788 |
| Modelo relacional, `ItemCatalogoPrecios` | `precio_compra` not null. Único por (`id_catalogo`, `cod_producto`). | D-791 |
| Modelo relacional, `ItemCatalogoPrecios` | `nombre_producto` varchar2(50) → varchar2(300). | D-846, D-869 |
| Modelo relacional, `ArchivoExcel` | `fecha_subida` date → datetime; `mas_reciente` char(1) → bool; un solo archivo más reciente por proveedor. | D-793 |
| CO-40 (postcondición) | El item se asocia a la respuesta de cada proveedor, no a la consulta. | D-788 |
| CU-33 (pasos 3 y 5, excepción 5) | Los precios se piden solo de los productos disponibles. | D-789 |
| RF-08 (descripción) | Los productos del catálogo anterior que no vienen en el nuevo se quitan (el proveedor envía el catálogo completo); cambia solo el catálogo del proveedor. | D-830 |
| CU-27 (paso 2) y RF-08 | Las columnas se reconocen por su título: Codigo / Codigo del producto, Nombre / Nombre del producto, Precio / Precio unitario, sin distinguir mayúsculas ni tildes; el .csv puede usar punto y coma o coma. | D-825, D-826 |
| CU-27 (excepción 2) y CU-29 (excepción 4a) | Un catálogo rechazado al modificar un proveedor (o que llega por correo) se avisa al gerente por el sistema y por correo, con los problemas (hasta 10, con el total). En el alta (CU-28, excepción 4a) se informa solo en la ventana. | D-828, D-842 |
| CU-34 (paso 2) y RF-07 | Las respuestas se ordenan primero por la cantidad de productos disponibles (más primero) y después por el precio total (más económica primero); un proveedor sin nada disponible queda sin oferta y no se analiza. | D-796 |
| RF-08 (descripción y condición de verificación) | Un catálogo nuevo cambia solo los precios del catálogo interno del proveedor, no el inventario. | D-766 |
| CU-27, CU-28, CU-29, RF-08, RF-09 | Formatos del catálogo: solo .xlsx y .csv. | D-766 |
| CU-33 (paso 6), CO-130, CU-34 (paso 1 y excepción 1a), RF-07 | La respuesta del proveedor se guarda desde una página del sistema, no vuelve por correo; se quita la excepción 1a. | D-766 |
| RNF-14 | Quitar &quot;proveedores&quot; de la información que se guarda cifrada. | D-777 |
| CU-27 (precondición, pasos 1 y 2, excepción 2) | El remitente se reconoce por el correo del proveedor; los correos de proveedores dados de baja y los que no traen un catálogo (.xlsx o .csv) se ignoran; con más de un catálogo adjunto, se rechaza y se avisa al gerente. | D-848, D-849, D-856 |
