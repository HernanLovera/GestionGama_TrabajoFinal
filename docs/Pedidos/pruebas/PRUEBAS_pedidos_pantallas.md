# Pruebas — Pantallas del módulo de Pedidos

| | |
|---|---|
| **Módulo** | Gestión de pedidos (pantallas) |
| **Alcance de esta versión** | Paso 2 del plan del módulo: la pantalla de pedidos, con el botón del menú, el permiso, la lista, la búsqueda por código y los filtros por estado y por fecha (CU-106 a CU-108, D-1001 a D-1003); los tres permisos del módulo (D-1004) y la pantalla de inicio (D-1005). Paso 3: crear un pedido a mano (CU-101, D-1011 a D-1015). Paso 4: consultar un pedido (CU-105, D-1016 y D-1017). Paso 5: confirmar la llegada (CU-103, D-1018 a D-1021). Paso 6: confirmar el rechazo (CU-104, D-1022 a D-1026). Paso 7: los pedidos en los pendientes del proveedor (CU-37, D-1027 a D-1029; sus casos están en los documentos de proveedores y en el del modelo de pedidos). Paso 8: realizar un pedido desde una consulta (CU-34 secuencia alternativa 3, D-1032 a D-1035; la operación y el correo, D-1030 y D-1031, en el documento del modelo). Paso 10b: el recorrido del pedido automático (CU-102, CP-1954; las decisiones D-1040 a D-1042, en el documento del modelo). El rendimiento del alta (D-1297, en PRUEBAS_general.md; RNF-12). |
| **Código de pruebas** | `apps/pedidos/tests/test_vistas_pedidos.py`; `apps/pedidos/tests/test_vistas_crear_pedido.py` (paso 3); `apps/pedidos/tests/test_vistas_ver_pedido.py` (paso 4); `apps/pedidos/tests/test_vistas_llegada.py` (paso 5); `apps/pedidos/tests/test_vistas_rechazo.py` (paso 6); `apps/pedidos/tests/test_vistas_pedido_desde_consulta.py` (paso 8); la migración de los permisos, en `apps/roles/tests/test_models.py`; la pantalla de inicio y el menú, en `apps/usuarios/tests/test_sesion.py` |
| **Documentos relacionados** | [PRUEBAS_pedidos_modelos.md](PRUEBAS_pedidos_modelos.md) (el modelo); [PRUEBAS_proveedores_pantallas.md](../../Proveedores/pruebas/PRUEBAS_proveedores_pantallas.md) (la pestaña de las consultas, el mismo patrón) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-1855 y D-1001 en adelante). "Estado" se completa después de implementar: los del paso 2, desde la fase verde 2 y la mutación 2 de pedidos.

---

## 1. Estrategia

- **Qué se prueba.** El acceso y el botón del menú (D-1001, D-1005), la pantalla con su barra, sus columnas y su lista (D-1001), los botones de los pasos siguientes según los permisos (D-1002), la paginación, la búsqueda y los filtros (D-1003).
- **Cómo.** Pruebas de integración: cada una pide la pantalla con el cliente de pruebas de Django, como el navegador, y verifica la página que recibe el usuario y la lista que muestra, como la pestaña de las consultas.
- **Permisos.** No se simulan: se usan usuarios con distintos roles (el empleado tiene los tres permisos; el &quot;Consultor de pedidos&quot;, solo el de ver; el &quot;Cajero&quot;, ninguno).
- **Datos.** Los pedidos se guardan directamente en la base, como en el paso 1: su creación es del paso 3.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1001 | **La pantalla de pedidos** (CU-106 a CU-108; imagen del autor; respuestas del autor 547, 551, 554, 555 y 556, 19/11/2026). `/pedidos/` (`pedidos:pedidos`), con el permiso `pedidos.ver_pedidos`; sin él, la página de que no tiene acceso; sin sesión, se pide iniciarla. El botón &quot;Pedidos&quot; del menú lleva a la pantalla, solo con ese permiso, y queda marcado en ella. Encabezado &quot;Pedidos&quot; con el total (&quot;N pedidos&quot; o &quot;1 pedido&quot;). La barra: arriba, &quot;Buscar&quot; (la caja &quot;Buscar pedido&quot;), &quot;Fecha creación/finalización&quot; (un campo de fecha, respuesta 553) y el botón &quot;Limpiar filtros&quot; (deja marcado &quot;Todos&quot;, vacía la búsqueda y la fecha y vuelve a pedir la lista, como en ventas; respuesta 559), con &quot;Crear pedido&quot; a la derecha; debajo, el filtro de estado con botones de opción, como en ventas y en inventario (no un desplegable): &quot;Todos&quot; (marcado de entrada), &quot;Pendientes&quot;, &quot;Recibidos&quot; y &quot;Rechazados&quot; (respuesta 558). Las columnas: Código, Fecha de creación, Fecha de finalización (&quot;—&quot; si no tiene), Proveedor, Estado (la etiqueta del estado), Contenido pedido (el botón &quot;Ver&quot;) y Acciones (&quot;Confirmar llegada&quot; y &quot;Rechazar pedido&quot; en los pendientes; &quot;—&quot; en los demás). Las fechas, solo el día (dd/mm/aaaa). Del más nuevo al más viejo, 15 por página. Sin pedidos: &quot;No hay pedidos registrados.&quot;; sin resultados: &quot;No se encontraron pedidos que coincidan con la búsqueda.&quot;. Ver y buscar no se anuncian. |
| D-1002 | **Los botones de los pasos siguientes** (respuesta del autor 555, 19/11/2026; como D-803 en proveedores). Se ven desde este paso y funcionan en el suyo: &quot;Crear pedido&quot;, solo con `pedidos.realizar_pedido` (paso 3); &quot;Ver&quot;, en todos (paso 4); &quot;Confirmar llegada&quot; y &quot;Rechazar pedido&quot;, solo en los pendientes y con `pedidos.confirmar_pedido` (pasos 6 y 7). |
| D-1003 | **La búsqueda y los filtros** (CU-106 a CU-108; respuestas del autor 549 y 553, 19/11/2026). La caja busca por el código: los que lo contienen, sin distinguir mayúsculas, sin los espacios de los extremos. El estado filtra por uno de los tres. La fecha muestra los pedidos creados o finalizados ese día (CU-107). Los tres se combinan, llegan en la dirección (`q`, `estado` y `fecha`, en formato aaaa-mm-dd, el del campo de fecha) y los controla `FiltroPedidosForm`: un valor que no se puede validar no restringe, sin error. Al buscar o filtrar se devuelve solo la tabla, con el total del encabezado; los enlaces de las páginas llevan lo validado. |
| D-1004 | **Los permisos** (RF-20; respuestas del autor 527 y 548, 19/11/2026). La migración de roles `0009_permisos_de_pedidos` crea, para Gerente y Empleado: `pedidos.ver_pedidos` (&quot;Permite ingresar a la lista de pedidos, ver los pedidos y su información, y realizar búsquedas mediante texto o filtros.&quot;), `pedidos.realizar_pedido` (&quot;Permite realizar pedidos de mercancía a los proveedores, también a partir de una consulta de disponibilidad.&quot;) y `pedidos.confirmar_pedido` (&quot;Permite confirmar la llegada o el rechazo de un pedido de mercancía.&quot;). Su caso, CP-1868, en el documento del modelo de roles. Cambian los casos que cuentan los permisos o listan los módulos: CP-1032, CP-1033, CP-1055, CP-1061, CP-1067 y CP-1124 (roles), CP-1193 y CP-1313 (la ventana de roles y la casilla de cada módulo, con el módulo Pedidos; CP-1313 se agregó al implementar) y CP-1126 (usuarios): 40 permisos, 35 del Empleado. |
| D-1005 | **La pantalla de inicio y el menú** (respuestas del autor 550 y 551, 19/11/2026; cambia D-586 en el documento de pantallas de usuarios). Después de iniciar sesión se va a la primera pantalla que el usuario puede ver, en el orden del menú: inventario, ventas, pedidos, proveedores, clientes y descuentos (proveedores faltaba: un rol con solo ese permiso iba a la pantalla sin pantallas). CP-1146 suma un usuario con solo ver pedidos y otro con solo ver proveedores. CP-1148 y CP-1149 dejan de estar omitidos: el botón &quot;Pedidos&quot; ya no se muestra sin el permiso. Nombres (respuesta 552): `apps/pedidos/views/` (con `pedidos.py`), `FiltroPedidosForm` en `apps/pedidos/forms.py`, `pedidos/pedidos.html` y `pedidos/partials/_tabla_pedidos.html`; pruebas en `apps/pedidos/tests/test_vistas_pedidos.py`. |
| D-1011 | **La ventana &quot;Crear pedido&quot;** (CU-101 pasos 1 a 4, CO-113, CO-114; imagen del autor; respuestas del autor 563, 564, 569 y 574, 19/11/2026). El botón &quot;Crear pedido&quot; de la pantalla la abre sin cambiar la dirección (como CP-1535 en proveedores). &quot;Crear pedido&quot;, &quot;Seleccione el proveedor&quot; y un desplegable con &quot;Elegí un proveedor...&quot; de entrada y los proveedores por nombre: solo los activos con un catálogo que tenga al menos una fila que se pueda pedir (vinculada a un empaquetado activo y con precio mayor a 0); sin ninguno, &quot;No hay proveedores con productos para pedir.&quot;. Aceptar sin elegir: &quot;Debe seleccionar un proveedor.&quot; (excepción 4); uno que dejó de servir: &quot;El proveedor no existe.&quot;. Cancelar y la X la cierran. Todas las ventanas del paso piden `pedidos.realizar_pedido`, en el servidor: sin él, &quot;No tiene acceso para realizar pedidos.&quot;; sin sesión, se pide iniciarla. |
| D-1012 | **La ventana &quot;Agregar productos&quot;** (CU-101 pasos 4 a 6, CO-115; imagen del autor; respuestas del autor 563, 565, 571, 572 y 576, 19/11/2026). &quot;Agregar productos&quot;, &quot;Proveedor seleccionado: Distribuidora Pérez S.R.L.&quot; y el buscador, como el de la consulta (D-890 en proveedores): a medida que se escribe, hasta 10 filas del catálogo de ese proveedor que se pueden pedir, cuyo producto contiene el texto en el nombre o en el código, sin distinguir mayúsculas, por nombre, cada una como &quot;Martillo carpintero – MAR001&quot;; vacío, &quot;Escriba el nombre o el código del producto.&quot;; sin coincidencias, &quot;No se encontraron productos que coincidan con la búsqueda.&quot;. Al tocar una, se agrega a la tabla, con la cantidad en 1 (si ya estaba, &quot;El producto ya está en la lista.&quot;; si no se puede pedir o es de otro proveedor, &quot;El producto no existe.&quot;). La tabla: Nombre, Código prod., Marca, Modelo, Tamaño (los del producto del inventario), Precio C. (el del catálogo), Cantidad a pedir y el botón para quitarlo, sin título (&quot;Quitar &lt;nombre&gt; de la lista&quot;); vacía, &quot;Todavía no se agregó ningún producto.&quot;. Debajo, &quot;N productos seleccionados&quot; (&quot;1 producto seleccionado&quot;), Aceptar y Cancelar. Aceptar valida: sin productos, &quot;Debe ingresar la cantidad de al menos un producto.&quot;; cada cantidad, en su fila, con los mensajes de la consulta; con errores, la ventana conserva todo. |
| D-1013 | **La confirmación** (CU-101 paso 5; respuestas del autor 566 y 577, 19/11/2026). &quot;¿Está seguro de que quiere realizar el pedido a Distribuidora Pérez S.R.L.?&quot;, cada producto como &quot;Martillo carpintero (MAR001): 20 × $ 9.500,00 = $ 190.000,00&quot; y &quot;Total: $ 214.000,00&quot;. Viajan ocultos el proveedor, las filas, las cantidades y el precio mostrado de cada fila (solo para comparar, D-1008). &quot;Confirmar&quot; registra; &quot;Cancelar&quot; vuelve a &quot;Agregar productos&quot; con todo lo cargado. Confirmar todavía no registra nada. |
| D-1014 | **El registro** (CU-101 pasos 7 a 9 y excepción 8; respuestas del autor 526 y 567, 19/11/2026). &quot;Confirmar&quot; realiza el pedido (D-1008): la pantalla de pedidos se recarga con &quot;Pedido PED-00000001 realizado con éxito.&quot; y se anuncia &quot;Pedido de mercancía&quot; (&quot;PED-00000001 a Distribuidora Pérez S.R.L.: 2 productos&quot;). Si el catálogo cambió, vuelve a &quot;Agregar productos&quot;, con las filas que siguen pudiéndose pedir, sus cantidades y el aviso &quot;El catálogo del proveedor cambió: revise el pedido.&quot;. Si el proveedor dejó de servir, &quot;El proveedor no existe.&quot;, en una ventana que solo se cierra. Si el correo no sale, la pantalla se recarga con &quot;No se pudo enviar el correo al proveedor. Intente nuevamente.&quot;, no queda el pedido y se anuncia como falla. |
| D-1015 | **Cancelar, los nombres y las pruebas** (respuestas del autor 570, 573 y 575, 19/11/2026). Cancelar en &quot;Agregar productos&quot; (y su X) pregunta &quot;¿Está seguro de que quiere cancelar el pedido? Se perderán los productos cargados.&quot;, con Aceptar (cierra todo, sin registrar nada) y Cancelar (vuelve a &quot;Agregar productos&quot; con todo lo cargado). Vistas y direcciones: `nuevo_pedido` (`nuevo/`), `productos_pedido` (`nuevo/productos/`), `buscar_producto_pedido` (`nuevo/buscar/`), `agregar_producto_pedido` (`nuevo/agregar/`), `confirmar_pedido` (`nuevo/confirmar/`), `volver_pedido` (`nuevo/volver/`), `cancelar_pedido` (`nuevo/cancelar/`) y `aplicar_pedido` (`nuevo/aplicar/`), en `apps/pedidos/views/crear.py`; formularios `ProveedorPedidoForm`, `ProductosPedidoForm`, `BusquedaProductoPedidoForm` y `AgregarProductoPedidoForm`; plantillas `_modal_proveedor_pedido.html`, `_modal_productos_pedido.html`, `_sugerencias_pedido.html`, `_lista_productos_pedido.html`, `_modal_confirmar_pedido.html` y `_modal_cancelar_pedido.html`. Pruebas en `apps/pedidos/tests/test_vistas_crear_pedido.py`, con el recorrido completo de CU-101 (CP-1891, también en `Casos_recorrido_por_CU.md`). |
| D-1016 | **La ventana de un pedido** (CU-105, CO-121; respuestas del autor 593 a 598, 20/11/2026). El botón &quot;Ver&quot; de cada fila (columna &quot;Contenido pedido&quot;) abre la ventana, como &quot;Ver consulta&quot; de proveedores: el título &quot;Pedido PED-00000001&quot;; &quot;Proveedor: Distribuidora Pérez S.R.L.&quot;; &quot;Creado el 19/11/2026 a las 09:00 por Gabriela Gómez&quot; (o &quot;(automático)&quot;); &quot;Estado: Pendiente&quot;; en uno recibido, &quot;Recibido el 19/11/2026 a las 15:00&quot;; en uno rechazado, &quot;Rechazado el 19/11/2026 a las 15:00&quot;, &quot;Razón: …&quot; y, si tiene, &quot;Aclaración: …&quot;. Debajo, &quot;Productos del pedido&quot;: una tabla con Producto (&quot;Martillo carpintero (MAR001)&quot;), Cantidad y Precio total (&quot;$ 190.000,00&quot;), en el orden en que se cargaron (el del correo al proveedor), y &quot;Total: $ 238.000,00&quot;. El proveedor está en el pedido; cada producto del pedido guarda solo el producto del inventario, la cantidad y el precio total, así que el código y el nombre del proveedor no se muestran. Un producto dado de baja después se muestra igual. Solo se mira: la X y &quot;Cerrar&quot;, ningún otro botón. |
| D-1017 | **El permiso, los errores, los nombres y las pruebas** (respuestas del autor 599 y 600, 20/11/2026). La ventana pide `pedidos.ver_pedidos`, en el servidor: sin él, &quot;No tiene acceso a los pedidos.&quot;; sin sesión, se pide iniciarla; un pedido que no existe, &quot;El pedido no existe.&quot;, en la ventana de aviso. Es una consulta: no se anuncia. La vista `ver_pedido`, en `apps/pedidos/views/pedidos.py`, con la dirección `pedidos/<id>/`; la plantilla `partials/_modal_pedido.html`; las pruebas, en `apps/pedidos/tests/test_vistas_ver_pedido.py`, con el recorrido completo de CU-105 (CP-1901, también en `Casos_recorrido_por_CU.md`). |
| D-1018 | **La confirmación de la llegada** (CU-103 pasos 1 a 3 y secuencia alternativa 3, CO-117; respuestas del autor 618 y 621, 20/11/2026). &quot;Confirmar llegada&quot;, en los pedidos pendientes de la tabla (con el permiso `pedidos.confirmar_pedido`, D-1002), abre la ventana &quot;Confirmar llegada&quot;: &quot;¿Confirma la llegada del pedido PED-00000001 de Distribuidora Pérez S.R.L.?&quot; y una tabla con Producto (&quot;Martillo carpintero (MAR001)&quot;) y Cantidad, en el orden del pedido, para que el usuario sepa a qué productos se les suman unidades y cuántas (sin precios); &quot;Confirmar&quot; y &quot;Cancelar&quot;. &quot;Cancelar&quot; y la X cierran sin cambiar nada: el pedido sigue pendiente. |
| D-1019 | **Al confirmar** (CU-103 pasos 4 a 6, CO-118; respuesta del autor 619, 20/11/2026). El pedido se recibe (`Pedido.recibir`, D-995): pasa a Recibido con la fecha y hora, y la cantidad de cada producto se suma a su stock, que recalcula su estado. La pantalla de pedidos se recarga con &quot;Llegada del pedido PED-00000001 confirmada con éxito.&quot; y se anuncia &quot;Llegada de pedido&quot; (&quot;PED-00000001 de Distribuidora Pérez S.R.L.: 2 productos&quot;), con quien confirmó como usuario. A quién le llega el anuncio (el autor: al usuario que confirmó y al gerente; todo cambio, al gerente) queda para el módulo de notificaciones (respuesta 624). |
| D-1020 | **Los lotes de los productos que vencen** (CU-103 postcondición, CU-91, DEP-07b; respuestas del autor 529 y 620, 20/11/2026). Si el pedido tiene productos que vencen, al confirmar se abre sola la ventana de carga de lotes del primero (la automática de inventario, sin la X ni &quot;Cancelar&quot;); al confirmarla, la del siguiente, en el orden del pedido; después de la última, la pantalla de pedidos con el mensaje. Sin el permiso `inventario.cargar_lotes` no se abren: el pedido queda recibido y, por cada producto, el mensaje &quot;Las unidades de Pintura látex interior 4 L quedan por cargar en lotes: puede cargarlas desde la pantalla de inventario.&quot;. CP-112 de inventario deja de estar omitido. |
| D-1021 | **Los errores, los nombres y las pruebas** (respuestas del autor 622 y 623, 20/11/2026). En la ventana de aviso (D-1017): sin el permiso, &quot;No tiene acceso para confirmar pedidos.&quot;; un pedido que no existe, &quot;El pedido no existe.&quot;; uno que ya no está pendiente (otro lo confirmó o lo rechazó), &quot;El pedido ya no está pendiente.&quot;, al abrir la confirmación o al confirmar. Una falla inesperada no cambia nada: la pantalla se recarga con &quot;No se pudo confirmar la llegada del pedido.&quot; y se anuncia como falla. Vistas `confirmar_llegada` y `aplicar_llegada` en `apps/pedidos/views/llegada.py`, direcciones `pedidos/&lt;id&gt;/llegada/` y `pedidos/&lt;id&gt;/llegada/aplicar/`, plantilla `partials/_modal_confirmar_llegada.html`; pruebas en `apps/pedidos/tests/test_vistas_llegada.py`, con el recorrido completo de CU-103 (CP-1910, también en `Casos_recorrido_por_CU.md`). |
| D-1022 | **La ventana &quot;Rechazar pedido&quot;** (CU-104 pasos 1 a 3 y secuencia alternativa 3, CO-119; respuestas del autor 626 y 631, 20/11/2026). &quot;Rechazar pedido&quot;, en los pedidos pendientes de la tabla (con el permiso `pedidos.confirmar_pedido`, D-1002), abre la ventana &quot;Rechazar pedido&quot;: &quot;¿Confirma el rechazo del pedido PED-00000001 de Distribuidora Pérez S.R.L.?&quot;; la tabla del pedido con Producto (&quot;Martillo carpintero (MAR001)&quot;) y Cantidad, como en la llegada; &quot;Razón del rechazo&quot;, un desplegable que empieza en &quot;Seleccione la razón...&quot; con las cuatro razones (RF-22); &quot;Aclaración (opcional)&quot;, un cuadro de texto de hasta 200 caracteres con su contador, como el mensaje de la consulta; &quot;Confirmar&quot; y &quot;Cancelar&quot;. &quot;Cancelar&quot; y la X cierran sin cambiar nada, sin preguntar aunque se haya escrito una aclaración. |
| D-1023 | **Lo que se controla** (CU-104 pasos 3 y 4 y excepción 4; respuesta del autor 627, 20/11/2026). `RechazoPedidoForm`: la razón es obligatoria y una de las cuatro (&quot;Seleccione la razón del rechazo.&quot;, el mensaje del modelo); la aclaración es opcional, también con &quot;Otro&quot;, se toma sin los espacios de los extremos y tiene hasta 200 caracteres (&quot;La aclaración no puede superar los 200 caracteres.&quot;). Con un error, vuelve la ventana con el error y con la razón y la aclaración que se habían elegido y escrito. |
| D-1024 | **Al confirmar** (CU-104 pasos 5 y 6, CO-120; respuesta del autor 628, 20/11/2026). El pedido se rechaza (`pedido.rechazar`, D-996): pasa a Rechazado con la fecha y hora, la razón y la aclaración; el stock no cambia. La pantalla de pedidos se recarga con &quot;Pedido PED-00000001 rechazado con éxito.&quot; y se anuncia &quot;Rechazo de pedido&quot; (&quot;PED-00000001 de Distribuidora Pérez S.R.L.: La mercancía estaba en mal estado&quot;), con quien rechazó como usuario; a quién le llega queda para el módulo de notificaciones (respuesta 624). |
| D-1025 | **La reposición no concretada** (CU-104 excepción 6; respuestas del autor 629, 633 y 634, 20/11/2026). Después del rechazo, si productos del pedido siguen activos y por debajo de su umbral mínimo (stock menor que el umbral, el criterio de la reposición), se avisa solo al gerente (`solo_gerente`) con un anuncio &quot;Reposición no concretada&quot;: &quot;El pedido PED-00000001 fue rechazado: Martillo carpintero (MAR001) sigue por debajo de su umbral mínimo. Realice otro pedido.&quot; (con varios, separados por comas y &quot;siguen&quot;), y en el momento, sin tarea en segundo plano, un correo al gerente activo (hay uno solo) con el asunto &quot;Reposición no concretada: PED-00000001&quot;, el mismo texto y la firma &quot;-Gama&quot;. Sin un gerente activo no sale el correo. Si el correo falla, el rechazo queda hecho y la pantalla agrega &quot;No se pudo enviar el correo al gerente: Martillo carpintero (MAR001) sigue por debajo de su umbral mínimo.&quot;. No se inicia la reposición automática: el CU sugiere hacer otro pedido. **Nota (D-1266, 23/11/2026):** el dato `solo_gerente` ya no existe; a quién le llega cada notificación lo decide la tabla de destinatarios del módulo de notificaciones (D-1255). |
| D-1026 | **Los errores, los nombres y las pruebas** (respuestas del autor 630 y 632, 20/11/2026). En la ventana de aviso (D-1017): sin el permiso, &quot;No tiene acceso para confirmar pedidos.&quot;; un pedido que no existe, &quot;El pedido no existe.&quot;; uno que ya no está pendiente, &quot;El pedido ya no está pendiente.&quot;, al abrir la ventana o al confirmar. Una falla inesperada no cambia nada: la pantalla se recarga con &quot;No se pudo rechazar el pedido.&quot; y se anuncia como falla. `RechazoPedidoForm` en `forms.py`; vistas `confirmar_rechazo` y `aplicar_rechazo` en `apps/pedidos/views/rechazo.py`, direcciones `pedidos/&lt;id&gt;/rechazo/` y `pedidos/&lt;id&gt;/rechazo/aplicar/`, plantilla `partials/_modal_rechazar_pedido.html`; pruebas en `apps/pedidos/tests/test_vistas_rechazo.py`, con el recorrido completo de CU-104 (CP-1921, también en `Casos_recorrido_por_CU.md`). |
| D-1027 | **Los pedidos en los pendientes del proveedor** (CU-37 pasos 3 y 4; respuestas del autor 636 a 639, 20/11/2026; cambia D-985 en los pedidos). En la ventana &quot;Pendientes de Distribuidora Pérez S.R.L.&quot;, la parte &quot;Pedidos pendientes&quot; pasa de la lista de códigos a una tabla, como la de las consultas, con las columnas, en este orden: Código, &quot;Fecha y hora de creación&quot; (&quot;18/11/2026 10:30&quot;), Estado (la etiqueta &quot;Pendiente&quot;, la de la pantalla de pedidos) y un botón &quot;Ver&quot; (con el ícono del ojo) que abre la ventana del pedido (D-1016). Ordenados por código. Sin ninguno, sigue &quot;No hay pedidos pendientes.&quot;. &quot;Ver&quot; se muestra siempre: la ventana del pedido controla su permiso en el servidor y, sin `pedidos.ver_pedidos`, abre la ventana de aviso &quot;No tiene acceso a los pedidos.&quot; (D-1017; respuesta 638 b). &quot;Confirmar llegada&quot; y &quot;Rechazar pedido&quot; no están en esta ventana: se hacen desde la pantalla de pedidos (respuesta 639). |
| D-1028 | **El punto de contacto devuelve los pedidos** (respuesta del autor 640 a, 20/11/2026; cambia D-775 y D-998). `pedidos_pendientes_del_proveedor(proveedor)` devuelve los pedidos Pendiente del proveedor, ordenados por código, y ya no solo sus códigos: la ventana de los pendientes los necesita para la fecha y el botón &quot;Ver&quot;. La baja del proveedor arma su mensaje con los códigos de esos pedidos; el mensaje no cambia (&quot;El proveedor tiene pedidos o consultas de disponibilidad pendientes: PED-00000007, CON-00000004.&quot;). |
| D-1029 | **Cómo se prueba** (respuesta del autor 641, 20/11/2026). Sin simular el punto de contacto: los pedidos se guardan en la base, como en el paso 1. Cambian CP-1851 (el punto de contacto devuelve los pedidos); en proveedores, los casos de la ventana, CP-1814 a CP-1818 (ya no simulan; CP-1815 pasa a pedidos reales, con las columnas y el botón &quot;Ver&quot;) y el recorrido de CU-37, CP-1823 (suma un pedido pendiente y su &quot;Ver&quot;); y los de la baja que simulaban pedidos con sus códigos, CP-1405 y CP-1407 (el modelo) y CP-1478 (la ventana de la baja), que pasan a pedidos reales. Los que simulan el punto de contacto sin pedidos siguen igual hasta el paso que corrige las pruebas que simulan pedidos. Nuevo: CP-1922 (&quot;Ver&quot; sin el permiso de ver pedidos), en el documento de pantallas de proveedores (sección 51), con sus pruebas en `apps/proveedores/tests/test_vistas_proveedores.py`. |
| D-1032 | **El botón del análisis y el pedido de la consulta** (CU-34 secuencia alternativa 3, CU-41; respuestas del autor 601 a, 604 y 607, 20/11/2026). En la ventana &quot;Respuestas de la consulta CON-00000001&quot; de una consulta Respondida, cada fila de oferta tiene el botón &quot;Realizar pedido&quot;, solo con `pedidos.realizar_pedido`; tocarlo no despliega el detalle de la fila. Abre la ventana &quot;Realizar pedido&quot; (D-1033) con la respuesta de ese proveedor. Los que no tienen oferta no tienen botón. Si de la consulta salió un pedido, la ventana del análisis y &quot;Ver consulta&quot; (D-986, debajo del estado) muestran &quot;Pedido realizado: PED-00000001&quot;; una finalizada sin pedido no muestra esa línea. |
| D-1033 | **La ventana &quot;Realizar pedido&quot;** (respuestas del autor 603 b, 642, 643, 644, 646, 647 a 649, 20/11/2026). Una versión aparte de &quot;Agregar productos&quot; (D-1012): el título &quot;Realizar pedido&quot;, &quot;Proveedor seleccionado: Distribuidora Pérez S.R.L.&quot; y &quot;Desde la consulta CON-00000001&quot;, el buscador y la tabla con las columnas de D-1012. En la tabla, de entrada, los productos que el proveedor ofreció en la consulta (los disponibles), en el orden de la consulta, con el precio unitario que respondió en Precio C. y la cantidad consultada fija: se muestra como texto, sin campo, y la fila no tiene el botón para quitarla. El buscador ofrece, como en D-1012, las filas del catálogo de ese proveedor que se pueden pedir; la elegida se agrega con el precio del catálogo y la cantidad en 1, editable y con su botón para quitarla; si su producto ya está en la tabla (también uno de la consulta), &quot;El producto ya está en la lista.&quot;; si no es de ese catálogo o no se puede pedir, &quot;El producto no existe.&quot;. &quot;N productos seleccionados&quot; cuenta todas las filas. Aceptar controla las cantidades de los agregados con los mensajes de D-1012; con errores, la ventana conserva todo. Como los de la consulta no se quitan, siempre hay al menos un producto. |
| D-1034 | **La confirmación, el registro y cancelar** (respuestas del autor 608 y 645, 20/11/2026). Como D-1013 a D-1015: &quot;¿Está seguro de que quiere realizar el pedido a Distribuidora Pérez S.R.L.?&quot;, cada producto como &quot;Martillo carpintero (MAR001): 20 × $ 1.400,00 = $ 28.000,00&quot; (primero los de la consulta) y el total; &quot;Cancelar&quot; vuelve a la ventana con todo lo cargado. &quot;Confirmar&quot; realiza el pedido (D-1030) y lleva a la pantalla de pedidos con &quot;Pedido PED-00000001 realizado con éxito.&quot;; se anuncia &quot;Pedido de mercancía&quot; (&quot;PED-00000001 a Distribuidora Pérez S.R.L.: 3 productos (consulta CON-00000001)&quot;). Si la consulta ya no está respondida, la ventana de aviso con &quot;Ya no se puede realizar un pedido de esta consulta: su estado ya no es respondida.&quot;. Si el catálogo cambió, vuelve a la ventana con los de la consulta, los agregados que siguen pudiéndose pedir (con su precio actual) y &quot;El catálogo del proveedor cambió: revise el pedido.&quot;. Si el correo no sale, la pantalla se recarga con &quot;No se pudo enviar el correo al proveedor. Intente nuevamente.&quot;, no queda el pedido, la consulta sigue Respondida y se anuncia como falla (&quot;a Distribuidora Pérez S.R.L.: 3 productos (consulta CON-00000001)&quot;). Cancelar en la ventana (y su X) pregunta &quot;¿Está seguro de que quiere cancelar el pedido? Se perderán los productos cargados.&quot;: Aceptar cierra todo sin registrar nada; Cancelar vuelve con todo lo cargado. |
| D-1035 | **Los errores, los nombres y las pruebas** (respuestas del autor 609, 653 a 657, 659 y 660, 20/11/2026). Todas las ventanas del paso piden `pedidos.realizar_pedido`, en el servidor: sin él, &quot;No tiene acceso para realizar pedidos.&quot;; sin sesión, se pide iniciarla. En la ventana de aviso (D-1017): una respuesta que no existe, &quot;La consulta no existe.&quot;; la de un proveedor sin oferta, &quot;Ese proveedor no tiene productos disponibles en esta consulta.&quot;; la de una consulta que ya no está respondida, &quot;Ya no se puede realizar un pedido de esta consulta: su estado ya no es respondida.&quot;. Formularios `ProductosPedidoConsultaForm` (hereda de `ProductosPedidoForm`, con la respuesta) y `AgregarProductoPedidoConsultaForm` (hereda de `AgregarProductoPedidoForm`); `BusquedaProductoPedidoForm`, el mismo. Vistas, en `apps/pedidos/views/desde_consulta.py`, y direcciones, bajo `pedidos/consulta/&lt;id de la respuesta&gt;/`: `pedido_desde_consulta` (la base), `buscar_producto_pedido_consulta` (`buscar/`), `agregar_producto_pedido_consulta` (`agregar/`), `confirmar_pedido_consulta` (`confirmar/`), `volver_pedido_consulta` (`volver/`), `cancelar_pedido_consulta` (`cancelar/`) y `aplicar_pedido_consulta` (`aplicar/`). Plantillas `_modal_productos_pedido_consulta.html`, `_lista_productos_pedido_consulta.html`, `_sugerencias_pedido_consulta.html`, `_modal_confirmar_pedido_consulta.html` y `_modal_cancelar_pedido_consulta.html`; el botón y la línea del pedido, en `_modal_respuestas_consulta.html` y `_modal_consulta.html` (proveedores). Pruebas en `apps/pedidos/tests/test_vistas_pedido_desde_consulta.py`, también las del botón y la línea del pedido (CP-1930 y CP-1940), con los datos de los catálogos y de las consultas de este paso. CP-1941 recorre la secuencia alternativa completa, pero no va a `Casos_recorrido_por_CU.md`: ahí hay un solo caso por CU, el de su flujo típico (respuesta 657). |

---

## 3. Casos de prueba

### 1. El acceso y el botón del menú (D-1001, D-1005)

#### CP-1855 — Sin sesión o sin el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1855)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión o sin el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pantalla pida la sesión y el permiso de ver pedidos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1001</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Gabriela Gómez, gerente@gama.com) y una del empleado; un rol &quot;Consultor de pedidos&quot; con solo el permiso de ver pedidos y un rol &quot;Cajero&quot; sin él, cada uno con su usuario. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;; el empaquetado MAR001 &quot;Martillo carpintero&quot;. Los pedidos de la gerente, con 20 MAR001 cada uno: PED-00000001 a Pérez, creado el 05/11/2026 a las 09:00, Rechazado el 06/11/2026 a las 10:00 (&quot;Otro&quot;); PED-00000002 a López, creado el 10/11/2026 a las 11:00, Recibido el 13/11/2026 a las 16:00; PED-00000003 a López, creado el 16/11/2026 a las 09:30, Pendiente; PED-00000004 a Pérez, creado el 18/11/2026 a las 08:00, Pendiente.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión, pedir la pantalla.</td></tr><tr><td>2</td><td>El cajero pide la pantalla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide iniciar sesión. Paso 2: la página de que no tiene acceso, sin ningún pedido.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1856 — El botón del menú

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1856)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón del menú</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el botón &quot;Pedidos&quot; del menú según el permiso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1001, D-1005; respuesta 551</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Gabriela Gómez, gerente@gama.com) y una del empleado; un rol &quot;Consultor de pedidos&quot; con solo el permiso de ver pedidos y un rol &quot;Cajero&quot; sin él, cada uno con su usuario. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;; el empaquetado MAR001 &quot;Martillo carpintero&quot;. Los pedidos de la gerente, con 20 MAR001 cada uno: PED-00000001 a Pérez, creado el 05/11/2026 a las 09:00, Rechazado el 06/11/2026 a las 10:00 (&quot;Otro&quot;); PED-00000002 a López, creado el 10/11/2026 a las 11:00, Recibido el 13/11/2026 a las 16:00; PED-00000003 a López, creado el 16/11/2026 a las 09:30, Pendiente; PED-00000004 a Pérez, creado el 18/11/2026 a las 08:00, Pendiente.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado pide la pantalla y mira el menú.</td></tr><tr><td>2</td><td>El cajero pide la pantalla de inventario y mira el menú.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el botón &quot;Pedidos&quot; lleva a la pantalla de pedidos y está marcado. Paso 2: no está el botón.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. La pantalla (D-1001, D-1002)

#### CP-1857 — El encabezado, la barra y las columnas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1857)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El encabezado, la barra y las columnas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el encabezado, la barra con sus rótulos y las columnas, como en la imagen del autor.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Imagen del autor; D-1001; respuestas 553, 556, 558 y 559</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Gabriela Gómez, gerente@gama.com) y una del empleado; un rol &quot;Consultor de pedidos&quot; con solo el permiso de ver pedidos y un rol &quot;Cajero&quot; sin él, cada uno con su usuario. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;; el empaquetado MAR001 &quot;Martillo carpintero&quot;. Los pedidos de la gerente, con 20 MAR001 cada uno: PED-00000001 a Pérez, creado el 05/11/2026 a las 09:00, Rechazado el 06/11/2026 a las 10:00 (&quot;Otro&quot;); PED-00000002 a López, creado el 10/11/2026 a las 11:00, Recibido el 13/11/2026 a las 16:00; PED-00000003 a López, creado el 16/11/2026 a las 09:30, Pendiente; PED-00000004 a Pérez, creado el 18/11/2026 a las 08:00, Pendiente.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado pide la pantalla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Pedidos&quot; y &quot;4 pedidos&quot;; la barra con &quot;Buscar&quot; (la caja &quot;Buscar pedido&quot;), &quot;Fecha creación/finalización&quot; (un campo de fecha), &quot;Limpiar filtros&quot; y &quot;Crear pedido&quot;, y debajo los botones de opción del estado: &quot;Todos&quot; (marcado), &quot;Pendientes&quot;, &quot;Recibidos&quot; y &quot;Rechazados&quot;, en ese orden; las columnas Código, Fecha de creación, Fecha de finalización, Proveedor, Estado, Contenido pedido y Acciones, en ese orden.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1858 — La lista

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1858)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La lista</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el orden y los datos de cada fila.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-106 paso 5; D-1001; respuesta 554</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Gabriela Gómez, gerente@gama.com) y una del empleado; un rol &quot;Consultor de pedidos&quot; con solo el permiso de ver pedidos y un rol &quot;Cajero&quot; sin él, cada uno con su usuario. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;; el empaquetado MAR001 &quot;Martillo carpintero&quot;. Los pedidos de la gerente, con 20 MAR001 cada uno: PED-00000001 a Pérez, creado el 05/11/2026 a las 09:00, Rechazado el 06/11/2026 a las 10:00 (&quot;Otro&quot;); PED-00000002 a López, creado el 10/11/2026 a las 11:00, Recibido el 13/11/2026 a las 16:00; PED-00000003 a López, creado el 16/11/2026 a las 09:30, Pendiente; PED-00000004 a Pérez, creado el 18/11/2026 a las 08:00, Pendiente.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado pide la pantalla.</td></tr><tr><td>2</td><td>Mira la fila de PED-00000004.</td></tr><tr><td>3</td><td>La de PED-00000002.</td></tr><tr><td>4</td><td>La de PED-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: PED-00000004, PED-00000003, PED-00000002 y PED-00000001, en ese orden. Paso 2: PED-00000004, 18/11/2026, &quot;—&quot;, Distribuidora Pérez S.R.L., Pendiente, &quot;Ver&quot;, &quot;Confirmar llegada&quot; y &quot;Rechazar pedido&quot;. Paso 3: PED-00000002, 10/11/2026, 13/11/2026, López Herramientas, Recibido, &quot;Ver&quot; y &quot;—&quot;. Paso 4: PED-00000001, 05/11/2026, 06/11/2026, Distribuidora Pérez S.R.L., Rechazado, &quot;Ver&quot; y &quot;—&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1859 — Los botones según los permisos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1859)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los botones según los permisos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Crear pedido&quot;, &quot;Confirmar llegada&quot; y &quot;Rechazar pedido&quot; dependan de sus permisos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1002; respuesta 555</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Gabriela Gómez, gerente@gama.com) y una del empleado; un rol &quot;Consultor de pedidos&quot; con solo el permiso de ver pedidos y un rol &quot;Cajero&quot; sin él, cada uno con su usuario. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;; el empaquetado MAR001 &quot;Martillo carpintero&quot;. Los pedidos de la gerente, con 20 MAR001 cada uno: PED-00000001 a Pérez, creado el 05/11/2026 a las 09:00, Rechazado el 06/11/2026 a las 10:00 (&quot;Otro&quot;); PED-00000002 a López, creado el 10/11/2026 a las 11:00, Recibido el 13/11/2026 a las 16:00; PED-00000003 a López, creado el 16/11/2026 a las 09:30, Pendiente; PED-00000004 a Pérez, creado el 18/11/2026 a las 08:00, Pendiente.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado pide la pantalla.</td></tr><tr><td>2</td><td>El consultor de pedidos pide la pantalla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Crear pedido&quot;; en PED-00000004 y PED-00000003, &quot;Confirmar llegada&quot; y &quot;Rechazar pedido&quot;. Paso 2: ni &quot;Crear pedido&quot; ni &quot;Confirmar llegada&quot; ni &quot;Rechazar pedido&quot;; &quot;Ver&quot; sí, en los cuatro.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1860 — La paginación y el total

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1860)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La paginación y el total</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica 15 por página y el total, en plural y en singular.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1001</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Gabriela Gómez, gerente@gama.com) y una del empleado; un rol &quot;Consultor de pedidos&quot; con solo el permiso de ver pedidos y un rol &quot;Cajero&quot; sin él, cada uno con su usuario. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los proveedores y MAR001 de los demás casos y 16 pedidos pendientes, PED-00000001 a PED-00000016, creados una hora después del anterior.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado pide la pantalla y la página 2.</td></tr><tr><td>2</td><td>Busca &quot;00000016&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: 15 en la primera (PED-00000016 a PED-00000002) y PED-00000001 en la segunda; &quot;16 pedidos&quot;. Paso 2: &quot;1 pedido&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1861 — Sin pedidos y sin resultados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1861)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin pedidos y sin resultados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los dos avisos de la lista vacía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1001</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Gabriela Gómez, gerente@gama.com) y una del empleado; un rol &quot;Consultor de pedidos&quot; con solo el permiso de ver pedidos y un rol &quot;Cajero&quot; sin él, cada uno con su usuario. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;; el empaquetado MAR001 &quot;Martillo carpintero&quot;. Los pedidos de la gerente, con 20 MAR001 cada uno: PED-00000001 a Pérez, creado el 05/11/2026 a las 09:00, Rechazado el 06/11/2026 a las 10:00 (&quot;Otro&quot;); PED-00000002 a López, creado el 10/11/2026 a las 11:00, Recibido el 13/11/2026 a las 16:00; PED-00000003 a López, creado el 16/11/2026 a las 09:30, Pendiente; PED-00000004 a Pérez, creado el 18/11/2026 a las 08:00, Pendiente.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En una base sin pedidos, el empleado pide la pantalla.</td></tr><tr><td>2</td><td>Con los cuatro pedidos, busca &quot;999&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;No hay pedidos registrados.&quot;. Paso 2: &quot;No se encontraron pedidos que coincidan con la búsqueda.&quot;; &quot;0 pedidos&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. La búsqueda y los filtros (D-1003)

#### CP-1862 — Buscar por código

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1862)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar por código</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la búsqueda por el código.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-108; D-1003</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Gabriela Gómez, gerente@gama.com) y una del empleado; un rol &quot;Consultor de pedidos&quot; con solo el permiso de ver pedidos y un rol &quot;Cajero&quot; sin él, cada uno con su usuario. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;; el empaquetado MAR001 &quot;Martillo carpintero&quot;. Los pedidos de la gerente, con 20 MAR001 cada uno: PED-00000001 a Pérez, creado el 05/11/2026 a las 09:00, Rechazado el 06/11/2026 a las 10:00 (&quot;Otro&quot;); PED-00000002 a López, creado el 10/11/2026 a las 11:00, Recibido el 13/11/2026 a las 16:00; PED-00000003 a López, creado el 16/11/2026 a las 09:30, Pendiente; PED-00000004 a Pérez, creado el 18/11/2026 a las 08:00, Pendiente.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;00000002&quot;.</td></tr><tr><td>2</td><td>Buscar &quot;ped-00000002&quot;.</td></tr><tr><td>3</td><td>Buscar &quot;  PED-0000000  &quot;.</td></tr><tr><td>4</td><td>Buscar sin texto.</td></tr><tr><td>5</td><td>Buscar &quot;Pérez&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: PED-00000002. Pasos 3 y 4: PED-00000004, PED-00000003, PED-00000002 y PED-00000001. Paso 5: ninguno (solo se busca por el código).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1863 — Filtrar por estado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1863)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por estado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el filtro por estado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-106; D-1003</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Gabriela Gómez, gerente@gama.com) y una del empleado; un rol &quot;Consultor de pedidos&quot; con solo el permiso de ver pedidos y un rol &quot;Cajero&quot; sin él, cada uno con su usuario. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;; el empaquetado MAR001 &quot;Martillo carpintero&quot;. Los pedidos de la gerente, con 20 MAR001 cada uno: PED-00000001 a Pérez, creado el 05/11/2026 a las 09:00, Rechazado el 06/11/2026 a las 10:00 (&quot;Otro&quot;); PED-00000002 a López, creado el 10/11/2026 a las 11:00, Recibido el 13/11/2026 a las 16:00; PED-00000003 a López, creado el 16/11/2026 a las 09:30, Pendiente; PED-00000004 a Pérez, creado el 18/11/2026 a las 08:00, Pendiente.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Marcar &quot;Pendientes&quot;.</td></tr><tr><td>2</td><td>&quot;Recibidos&quot;.</td></tr><tr><td>3</td><td>&quot;Rechazados&quot;.</td></tr><tr><td>4</td><td>&quot;Todos&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: PED-00000004 y PED-00000003. Paso 2: PED-00000002. Paso 3: PED-00000001. Paso 4: PED-00000004, PED-00000003, PED-00000002 y PED-00000001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1864 — Filtrar por fecha

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1864)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por fecha</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la fecha encuentre los pedidos creados o finalizados ese día.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-107; D-1003; respuesta 553</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Gabriela Gómez, gerente@gama.com) y una del empleado; un rol &quot;Consultor de pedidos&quot; con solo el permiso de ver pedidos y un rol &quot;Cajero&quot; sin él, cada uno con su usuario. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;; el empaquetado MAR001 &quot;Martillo carpintero&quot;. Los pedidos de la gerente, con 20 MAR001 cada uno: PED-00000001 a Pérez, creado el 05/11/2026 a las 09:00, Rechazado el 06/11/2026 a las 10:00 (&quot;Otro&quot;); PED-00000002 a López, creado el 10/11/2026 a las 11:00, Recibido el 13/11/2026 a las 16:00; PED-00000003 a López, creado el 16/11/2026 a las 09:30, Pendiente; PED-00000004 a Pérez, creado el 18/11/2026 a las 08:00, Pendiente.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por el 13/11/2026.</td></tr><tr><td>2</td><td>Por el 16/11/2026.</td></tr><tr><td>3</td><td>Por el 06/11/2026.</td></tr><tr><td>4</td><td>Por el 05/11/2026.</td></tr><tr><td>5</td><td>Por el 20/11/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: PED-00000002 (finalizado ese día). Paso 2: PED-00000003 (creado ese día). Paso 3: PED-00000001 (finalizado). Paso 4: PED-00000001 (creado). Paso 5: ninguno.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1865 — Combinar, solo la tabla y las páginas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1865)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Combinar, solo la tabla y las páginas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los filtros se combinen, que al buscar se devuelva solo la tabla y que las páginas lleven lo validado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-106 a CU-108 (conservan los filtros aplicados); D-1003</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Gabriela Gómez, gerente@gama.com) y una del empleado; un rol &quot;Consultor de pedidos&quot; con solo el permiso de ver pedidos y un rol &quot;Cajero&quot; sin él, cada uno con su usuario. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;; el empaquetado MAR001 &quot;Martillo carpintero&quot;. Los pedidos de la gerente, con 20 MAR001 cada uno: PED-00000001 a Pérez, creado el 05/11/2026 a las 09:00, Rechazado el 06/11/2026 a las 10:00 (&quot;Otro&quot;); PED-00000002 a López, creado el 10/11/2026 a las 11:00, Recibido el 13/11/2026 a las 16:00; PED-00000003 a López, creado el 16/11/2026 a las 09:30, Pendiente; PED-00000004 a Pérez, creado el 18/11/2026 a las 08:00, Pendiente.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Marcar &quot;Pendientes&quot; y filtrar por el 16/11/2026.</td></tr><tr><td>2</td><td>Buscar &quot;00000003&quot; con &quot;Recibidos&quot;.</td></tr><tr><td>3</td><td>Buscar &quot;00000002&quot; desde la pantalla.</td></tr><tr><td>4</td><td>Con 16 pedidos pendientes, buscar &quot;  ped  &quot; con &quot;Pendientes&quot; y mirar los enlaces de las páginas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: PED-00000003. Paso 2: ninguno. Paso 3: se devuelve solo la tabla, con el total del encabezado marcado para reemplazar al de la pantalla (&quot;1 pedido&quot;). Paso 4: los enlaces llevan &quot;q=ped&quot; y &quot;estado=Pendiente&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1866 — Valores que no se pueden validar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1866)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Valores que no se pueden validar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un valor inválido no restrinja ni dé error.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1003</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Gabriela Gómez, gerente@gama.com) y una del empleado; un rol &quot;Consultor de pedidos&quot; con solo el permiso de ver pedidos y un rol &quot;Cajero&quot; sin él, cada uno con su usuario. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;; el empaquetado MAR001 &quot;Martillo carpintero&quot;. Los pedidos de la gerente, con 20 MAR001 cada uno: PED-00000001 a Pérez, creado el 05/11/2026 a las 09:00, Rechazado el 06/11/2026 a las 10:00 (&quot;Otro&quot;); PED-00000002 a López, creado el 10/11/2026 a las 11:00, Recibido el 13/11/2026 a las 16:00; PED-00000003 a López, creado el 16/11/2026 a las 09:30, Pendiente; PED-00000004 a Pérez, creado el 18/11/2026 a las 08:00, Pendiente.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar un código con un carácter nulo.</td></tr><tr><td>2</td><td>Pedir el estado &quot;Cancelado&quot; en la dirección.</td></tr><tr><td>3</td><td>Filtrar por la fecha &quot;31/02/2026&quot; y por &quot;hoy&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En todos: PED-00000004, PED-00000003, PED-00000002 y PED-00000001, sin error.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1867 — Ver y buscar no se anuncian

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1867)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ver y buscar no se anuncian</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que ver la pantalla y buscar no se anuncien.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1001</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Gabriela Gómez, gerente@gama.com) y una del empleado; un rol &quot;Consultor de pedidos&quot; con solo el permiso de ver pedidos y un rol &quot;Cajero&quot; sin él, cada uno con su usuario. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los proveedores &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;; el empaquetado MAR001 &quot;Martillo carpintero&quot;. Los pedidos de la gerente, con 20 MAR001 cada uno: PED-00000001 a Pérez, creado el 05/11/2026 a las 09:00, Rechazado el 06/11/2026 a las 10:00 (&quot;Otro&quot;); PED-00000002 a López, creado el 10/11/2026 a las 11:00, Recibido el 13/11/2026 a las 16:00; PED-00000003 a López, creado el 16/11/2026 a las 09:30, Pendiente; PED-00000004 a Pérez, creado el 18/11/2026 a las 08:00, Pendiente.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado pide la pantalla.</td></tr><tr><td>2</td><td>Busca &quot;00000002&quot; con &quot;Recibidos&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. Lo que se controla en todas las ventanas (D-1011)

#### CP-1875 — Sin sesión o sin el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1875)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión o sin el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que todas las ventanas controlen la sesión y el permiso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1011; respuesta 569</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos) y una del &quot;Cajero&quot;, un rol con los permisos del empleado menos el de realizar pedidos. Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión, pedir cada ventana del paso.</td></tr><tr><td>2</td><td>El cajero pide cada ventana del paso.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide iniciar sesión. Paso 2: &quot;No tiene acceso para realizar pedidos.&quot; en todas; no se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1876 — "Crear pedido" no cambia la dirección

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1876)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Crear pedido&quot; no cambia la dirección</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón de la barra abra la ventana sin cambiar la dirección.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1011; como CP-1535</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos) y una del &quot;Cajero&quot;, un rol con los permisos del empleado menos el de realizar pedidos. Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado pide la pantalla de pedidos y mira el botón &quot;Crear pedido&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El botón pide la ventana &quot;Crear pedido&quot; (`nuevo/`) a la ventana de la pantalla, sin cambiar la dirección (hx-push-url=&quot;false&quot;); todo lo que pide algo dentro del formulario de búsqueda tampoco la cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 5. La ventana "Crear pedido" (D-1011)

#### CP-1877 — La ventana "Crear pedido"

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1877)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana &quot;Crear pedido&quot;</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana y los proveedores que ofrece.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-101 pasos 1 y 2; CO-114; imagen del autor; D-1011; respuesta 564</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos) y una del &quot;Cajero&quot;, un rol con los permisos del empleado menos el de realizar pedidos. Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez. Además, creado al final, Bulonera Norte, activo, con BN-1 &quot;Martillo carpintero&quot; (MAR001, 9700,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado toca &quot;Crear pedido&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Crear pedido&quot;, &quot;Seleccione el proveedor&quot;, el desplegable con &quot;Elegí un proveedor...&quot;, Bulonera Norte, Distribuidora Pérez S.R.L. y López Herramientas, en ese orden (por nombre, no por el orden del alta) (no Aguirre, sin catálogo; ni Sosa, sin filas para pedir; ni Ferretera Gómez, dada de baja), Aceptar y Cancelar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1878 — Sin proveedores para pedir

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1878)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin proveedores para pedir</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el aviso cuando no hay ningún proveedor que ofrecer.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1011</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos) y una del &quot;Cajero&quot;, un rol con los permisos del empleado menos el de realizar pedidos. Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Solo Aguirre Hnos. (sin catálogo) y Sosa Herramientas (sin filas para pedir).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado toca &quot;Crear pedido&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;No hay proveedores con productos para pedir.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1879 — Aceptar sin proveedor o con uno que ya no sirve

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1879)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar sin proveedor o con uno que ya no sirve</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los errores al aceptar el proveedor.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-101 excepción 4; D-1011</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos) y una del &quot;Cajero&quot;, un rol con los permisos del empleado menos el de realizar pedidos. Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar sin elegir.</td></tr><tr><td>2</td><td>Aceptar con Ferretera Gómez (dado de baja), enviado a mano.</td></tr><tr><td>3</td><td>Aceptar con Aguirre Hnos. (sin catálogo), enviado a mano.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Debe seleccionar un proveedor.&quot;, en la misma ventana. Pasos 2 y 3: &quot;El proveedor no existe.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 6. La ventana "Agregar productos" (D-1012)

#### CP-1880 — La ventana "Agregar productos"

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1880)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana &quot;Agregar productos&quot;</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana al elegir el proveedor.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-101 paso 4; imagen del autor; D-1012; respuestas 572 y 576</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos) y una del &quot;Cajero&quot;, un rol con los permisos del empleado menos el de realizar pedidos. Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado elige a Pérez y acepta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Agregar productos&quot;, &quot;Proveedor seleccionado: Distribuidora Pérez S.R.L.&quot;, el buscador, la tabla con las columnas Nombre, Código prod., Marca, Modelo, Tamaño, Precio C., Cantidad a pedir y una sin título, con &quot;Todavía no se agregó ningún producto.&quot;, &quot;0 productos seleccionados&quot;, Aceptar y Cancelar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1881 — Las sugerencias del buscador

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1881)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las sugerencias del buscador</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el buscador sugiera solo las filas de ese proveedor que se pueden pedir.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-101 paso 4; D-1012; respuesta 571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos) y una del &quot;Cajero&quot;, un rol con los permisos del empleado menos el de realizar pedidos. Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="9" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con Pérez elegido, escribir &quot;mar&quot;.</td></tr><tr><td>2</td><td>Escribir &quot;clv001&quot;.</td></tr><tr><td>3</td><td>Escribir &quot;pin&quot;.</td></tr><tr><td>4</td><td>Escribir &quot;pincel&quot;.</td></tr><tr><td>5</td><td>Escribir &quot;tornillos&quot;.</td></tr><tr><td>6</td><td>Dejarlo vacío.</td></tr><tr><td>7</td><td>Escribir &quot;xyz&quot;.</td></tr><tr><td>8</td><td>Con 12 filas más en el catálogo de Pérez, de &quot;Tornillo 01&quot; (TRN001) a &quot;Tornillo 12&quot; (TRN012), a 50,00, cargadas de la última a la primera, escribir &quot;tornillo&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Martillo carpintero – MAR001&quot;. Paso 2: &quot;Caja de clavos 2 pulgadas – CLV001&quot;. Paso 3: &quot;Martillo carpintero – MAR001&quot; (&quot;pin&quot; también está en &quot;carpintero&quot;; no PIN001, porque LT-03 tiene precio 0). Pasos 4 y 5: ninguna (LT-04 no está vinculada y LT-05 es de un producto dado de baja): &quot;No se encontraron productos que coincidan con la búsqueda.&quot;. Paso 6: &quot;Escriba el nombre o el código del producto.&quot;. Paso 7: &quot;No se encontraron productos que coincidan con la búsqueda.&quot;. Paso 8: solo 10, por nombre: de &quot;Tornillo 01 – TRN001&quot; a &quot;Tornillo 10 – TRN010&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1882 — Agregar a la tabla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1882)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Agregar a la tabla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica cómo se agrega una sugerencia a la tabla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-101 paso 5; CO-115; D-1012</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos) y una del &quot;Cajero&quot;, un rol con los permisos del empleado menos el de realizar pedidos. Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con Pérez elegido, tocar &quot;Martillo carpintero – MAR001&quot;.</td></tr><tr><td>2</td><td>Tocar &quot;Caja de clavos 2 pulgadas – CLV001&quot;, con la cantidad del martillo en 20.</td></tr><tr><td>3</td><td>Tocar otra vez el martillo.</td></tr><tr><td>4</td><td>Enviar a mano LH-9 (de López) y LT-04 (sin vincular).</td></tr><tr><td>5</td><td>Con la cantidad del martillo vacía, tocar los clavos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la fila Martillo carpintero, MAR001, Stanley, STHT, Mediano, $ 9.500,00, cantidad 1 y el botón &quot;Quitar Martillo carpintero de la lista&quot;; &quot;1 producto seleccionado&quot;; ningún mensaje de error. Paso 2: las dos filas, la del martillo con 20; &quot;2 productos seleccionados&quot;; ningún mensaje de error. Paso 3: &quot;El producto ya está en la lista.&quot;, sin cambios. Paso 4: &quot;El producto no existe.&quot;, sin cambios. Paso 5: las dos filas, la del martillo con la cantidad vacía, sin ningún mensaje de error (las cantidades se controlan recién al aceptar).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1883 — Los errores al aceptar los productos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1883)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los errores al aceptar los productos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los errores de Aceptar en &quot;Agregar productos&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-101 excepción 6; D-1012; respuesta 565</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos) y una del &quot;Cajero&quot;, un rol con los permisos del empleado menos el de realizar pedidos. Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con Pérez elegido y la tabla vacía, Aceptar.</td></tr><tr><td>2</td><td>Con el martillo y los clavos, cantidades &quot;&quot; y &quot;2,5&quot;.</td></tr><tr><td>3</td><td>Cantidades 0 y 100001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Debe ingresar la cantidad de al menos un producto.&quot;. Paso 2: &quot;La cantidad es obligatoria.&quot; y &quot;La cantidad debe ser un número entero.&quot;, cada uno en su fila. Paso 3: &quot;La cantidad debe ser al menos 1.&quot; y &quot;La cantidad no puede superar 100.000.&quot;. En todos, la ventana conserva el proveedor, las filas y lo escrito, y no se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 7. La confirmación y cancelar (D-1013, D-1015)

#### CP-1884 — La confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1884)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la confirmación y lo que lleva oculto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-101 paso 5; D-1013; respuestas 566 y 577</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos) y una del &quot;Cajero&quot;, un rol con los permisos del empleado menos el de realizar pedidos. Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con Pérez, el martillo (20) y los clavos (20), Aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;¿Está seguro de que quiere realizar el pedido a Distribuidora Pérez S.R.L.?&quot;, &quot;Martillo carpintero (MAR001): 20 × $ 9.500,00 = $ 190.000,00&quot;, &quot;Caja de clavos 2 pulgadas (CLV001): 20 × $ 1.200,00 = $ 24.000,00&quot;, &quot;Total: $ 214.000,00&quot;, Confirmar y Cancelar; ocultos, el proveedor, las dos filas, las cantidades y los precios mostrados. No se registró nada ni salió ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1885 — Cancelar en la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1885)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar en la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Cancelar vuelva con todo lo cargado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1013</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos) y una del &quot;Cajero&quot;, un rol con los permisos del empleado menos el de realizar pedidos. Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la confirmación del caso anterior, Cancelar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Vuelve &quot;Agregar productos&quot; de Pérez con las dos filas y sus cantidades (20 y 20); no se registró nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1886 — Cancelar el pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1886)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar el pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la pregunta de Cancelar en &quot;Agregar productos&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-101 secuencia alternativa 3; D-1015; respuesta 573</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos) y una del &quot;Cajero&quot;, un rol con los permisos del empleado menos el de realizar pedidos. Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con Pérez y el martillo (20), Cancelar.</td></tr><tr><td>2</td><td>En la pregunta, Cancelar.</td></tr><tr><td>3</td><td>Otra vez Cancelar y, en la pregunta, Aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;¿Está seguro de que quiere cancelar el pedido? Se perderán los productos cargados.&quot;, con Aceptar y Cancelar. Paso 2: vuelve &quot;Agregar productos&quot; con el martillo y 20. Paso 3: la ventana se cierra; no se registró nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 8. El registro (D-1014)

#### CP-1887 — Confirmar registra el pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1887)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar registra el pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el registro, el mensaje, el anuncio y el correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-101 pasos 7 a 9; RF-22, RF-23; D-1008, D-1014</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos) y una del &quot;Cajero&quot;, un rol con los permisos del empleado menos el de realizar pedidos. Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la confirmación de CP-1884, Confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla se recarga con &quot;Pedido PED-00000001 realizado con éxito.&quot; y PED-00000001 Pendiente en la lista; se anuncia &quot;Pedido de mercancía&quot; con &quot;PED-00000001 a Distribuidora Pérez S.R.L.: 2 productos&quot;; sale el correo a ventas@perez.com.ar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1888 — El catálogo cambió antes de confirmar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1888)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El catálogo cambió antes de confirmar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el catálogo cambió, no se registre y se vuelva a los productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1008, D-1014; respuesta 577</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos) y una del &quot;Cajero&quot;, un rol con los permisos del empleado menos el de realizar pedidos. Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la confirmación de CP-1884, el gerente cambia el precio de LT-01 a 9900,00 y el empleado confirma.</td></tr><tr><td>2</td><td>En otra confirmación igual, se desvincula LT-02 y el empleado confirma.</td></tr><tr><td>3</td><td>En otra confirmación igual, el catálogo cambia justo después del control de lo enviado, mientras se registra (se simula que el registro lo rechaza por eso).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: vuelve &quot;Agregar productos&quot; con &quot;El catálogo del proveedor cambió: revise el pedido.&quot;, las dos filas (el martillo, ahora a $ 9.900,00) y sus cantidades. Paso 2: el mismo aviso, solo con el martillo. Paso 3: el mismo aviso, con las dos filas y sus cantidades. En los tres, no se registró nada ni salió ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1889 — Si el correo falla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1889)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si el correo falla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el mensaje y el anuncio cuando el correo no sale.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-101 excepción 8; D-1014; respuesta 526</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos) y una del &quot;Cajero&quot;, un rol con los permisos del empleado menos el de realizar pedidos. Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el servidor de correo sin responder para ventas@perez.com.ar, confirmar el pedido de CP-1884.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla se recarga con &quot;No se pudo enviar el correo al proveedor. Intente nuevamente.&quot;; no queda ningún pedido; se anuncia &quot;Pedido de mercancía&quot; como falla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1890 — Datos alterados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1890)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos alterados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el servidor controle lo que llega al aceptar los productos y en la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1008, D-1013; respuesta 577</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos) y una del &quot;Cajero&quot;, un rol con los permisos del empleado menos el de realizar pedidos. Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar a mano un pedido a Pérez con LH-9 (de López).</td></tr><tr><td>2</td><td>Con LT-01 y el precio mostrado 1,00.</td></tr><tr><td>3</td><td>Con el proveedor Ferretera Gómez (dado de baja).</td></tr><tr><td>4</td><td>Aceptar a mano los productos de Pérez con LH-9 (de López).</td></tr><tr><td>5</td><td>Aceptar los productos de Pérez con LT-01 dos veces, con 20 y 7.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: &quot;El catálogo del proveedor cambió: revise el pedido.&quot;. Paso 3: &quot;El proveedor no existe.&quot;. Paso 4: &quot;El catálogo del proveedor cambió: revise el pedido.&quot;, sin la confirmación. Paso 5: la confirmación muestra el martillo una sola vez, con 20, y lleva una sola fila oculta. En todos, no se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 9. El recorrido completo de CU-101

#### CP-1891 — Recorrido completo de la creación de un pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1891)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de la creación de un pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica CU-101 de principio a fin por las ventanas reales: del botón a la lista con el pedido nuevo y el correo al proveedor.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-101; CO-113 a CO-116; RF-22, RF-23; D-1008 a D-1015</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos) y una del &quot;Cajero&quot;, un rol con los permisos del empleado menos el de realizar pedidos. Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot; (Stanley, STHT, Mediano), CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;, y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00), LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00) y LT-05 &quot;Caja de tornillos 4x30&quot; (TOR009, 800,00). López Herramientas, activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Aguirre Hnos., activo, sin catálogo; Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular); Ferretera Gómez, dado de baja, con catálogo. La gerente Gabriela Gómez.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado toca &quot;Crear pedido&quot;, elige a Pérez y acepta.</td></tr><tr><td>2</td><td>Busca &quot;martillo&quot;, toca la sugerencia, pone 20; busca &quot;clv&quot;, toca la sugerencia, pone 20; acepta.</td></tr><tr><td>3</td><td>Confirma.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Agregar productos&quot; de Pérez. Paso 2: la confirmación con el total $ 214.000,00. Paso 3: PED-00000001 Pendiente en la lista, con el mensaje de éxito, el anuncio y el correo al proveedor.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 10. Consultar un pedido (D-1016, D-1017)

#### CP-1893 — La ventana de un pedido pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1893)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana de un pedido pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los datos del pedido y sus productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-105 paso 2; CO-121; RF-24; D-1016; respuestas 593 a 596</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos), una del &quot;Consultor de pedidos&quot; (solo el de ver) y una del &quot;Cajero&quot; (los permisos del empleado menos el de ver pedidos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;. Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00: primero 4 PIN001 (48.000,00) y después 20 MAR001 (190.000,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado toca &quot;Ver&quot; en PED-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Pedido PED-00000001&quot;, &quot;Proveedor: Distribuidora Pérez S.R.L.&quot;, &quot;Creado el 19/11/2026 a las 09:00 por Gabriela Gómez&quot;, &quot;Estado: Pendiente&quot; (sin fecha de finalización ni razón), &quot;Productos del pedido&quot; con las columnas Producto, Cantidad y Precio total: &quot;Pintura látex interior 4 L (PIN001)&quot;, 4, $ 48.000,00 y después &quot;Martillo carpintero (MAR001)&quot;, 20, $ 190.000,00 (en el orden en que se cargaron), y &quot;Total: $ 238.000,00&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1894 — Un pedido recibido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1894)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un pedido recibido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la fecha de la llegada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-105 paso 2; D-1016</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos), una del &quot;Consultor de pedidos&quot; (solo el de ver) y una del &quot;Cajero&quot; (los permisos del empleado menos el de ver pedidos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;. Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00: primero 4 PIN001 (48.000,00) y después 20 MAR001 (190.000,00). El pedido está Recibido el 19/11/2026 a las 15:00.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado toca &quot;Ver&quot; en PED-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Estado: Recibido&quot; y &quot;Recibido el 19/11/2026 a las 15:00&quot;; sin razón.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1895 — Un pedido rechazado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1895)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un pedido rechazado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la fecha, la razón y la aclaración del rechazo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-105 paso 2; RF-22; D-1016; respuesta 594</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos), una del &quot;Consultor de pedidos&quot; (solo el de ver) y una del &quot;Cajero&quot; (los permisos del empleado menos el de ver pedidos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;. Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00: primero 4 PIN001 (48.000,00) y después 20 MAR001 (190.000,00). Además, PED-00000002 a Pérez, con 20 MAR001 (190.000,00), Rechazado el 19/11/2026 a las 15:00 con la razón &quot;La mercancía estaba en mal estado&quot; y la aclaración &quot;Llegaron golpeados&quot;; y PED-00000003, igual, con la razón &quot;Otro&quot; y sin aclaración.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado toca &quot;Ver&quot; en PED-00000002.</td></tr><tr><td>2</td><td>Toca &quot;Ver&quot; en PED-00000003.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Estado: Rechazado&quot;, &quot;Rechazado el 19/11/2026 a las 15:00&quot;, &quot;Razón: La mercancía estaba en mal estado&quot; y &quot;Aclaración: Llegaron golpeados&quot;. Paso 2: &quot;Razón: Otro&quot;, sin &quot;Aclaración&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1896 — Un pedido automático

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1896)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un pedido automático</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el pedido automático no muestre usuario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-105 paso 2; CU-102; D-1016</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos), una del &quot;Consultor de pedidos&quot; (solo el de ver) y una del &quot;Cajero&quot; (los permisos del empleado menos el de ver pedidos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;. Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00: primero 4 PIN001 (48.000,00) y después 20 MAR001 (190.000,00). Además, PED-00000002, automático (sin usuario), a Pérez, con 20 MAR001 (190.000,00), creado el 19/11/2026 a las 09:00.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado toca &quot;Ver&quot; en PED-00000002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Creado el 19/11/2026 a las 09:00 (automático)&quot;, sin el nombre de ningún usuario.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1897 — Un producto dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1897)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un producto dado de baja después se muestre igual.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1016; respuesta 598</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos), una del &quot;Consultor de pedidos&quot; (solo el de ver) y una del &quot;Cajero&quot; (los permisos del empleado menos el de ver pedidos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;. Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00: primero 4 PIN001 (48.000,00) y después 20 MAR001 (190.000,00). El pedido está Recibido; después, PIN001 se dio de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado toca &quot;Ver&quot; en PED-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Pintura látex interior 4 L (PIN001)&quot;, 4, $ 48.000,00, como antes, sin ninguna marca.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1898 — Solo se mira

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1898)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo se mira</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana no tenga otros botones que los de cerrar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1016; respuesta 597</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos), una del &quot;Consultor de pedidos&quot; (solo el de ver) y una del &quot;Cajero&quot; (los permisos del empleado menos el de ver pedidos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;. Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00: primero 4 PIN001 (48.000,00) y después 20 MAR001 (190.000,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado toca &quot;Ver&quot; en PED-00000001 (pendiente).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La X y &quot;Cerrar&quot;, que cierran la ventana; ni &quot;Confirmar llegada&quot; ni &quot;Rechazar pedido&quot; ni ningún otro botón ni formulario. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1899 — El botón "Ver" de cada fila

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1899)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón &quot;Ver&quot; de cada fila</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada fila pida la ventana de su pedido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-105 paso 1; D-1002, D-1016</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos), una del &quot;Consultor de pedidos&quot; (solo el de ver) y una del &quot;Cajero&quot; (los permisos del empleado menos el de ver pedidos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;. Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00: primero 4 PIN001 (48.000,00) y después 20 MAR001 (190.000,00). Además, PED-00000002 a Pérez, con 20 MAR001 (190.000,00), Recibido.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado pide la pantalla de pedidos.</td></tr><tr><td>2</td><td>El consultor la pide y toca &quot;Ver&quot; en PED-00000002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el &quot;Ver&quot; de cada fila pide la ventana de su pedido (`pedidos/&lt;id&gt;/`) a la ventana de la pantalla. Paso 2: el consultor (solo con el permiso de ver) ve la ventana de PED-00000002.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1900 — Sin sesión, sin el permiso o un pedido que no existe

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1900)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión, sin el permiso o un pedido que no existe</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana controle la sesión, el permiso y el pedido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1017; respuesta 599</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos), una del &quot;Consultor de pedidos&quot; (solo el de ver) y una del &quot;Cajero&quot; (los permisos del empleado menos el de ver pedidos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;. Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00: primero 4 PIN001 (48.000,00) y después 20 MAR001 (190.000,00).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión, pedir la ventana de PED-00000001.</td></tr><tr><td>2</td><td>El cajero la pide.</td></tr><tr><td>3</td><td>El empleado pide la de un pedido que no existe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide iniciar sesión. Paso 2: &quot;No tiene acceso a los pedidos.&quot;, sin los datos del pedido. Paso 3: &quot;El pedido no existe.&quot;, en la ventana de aviso. En ninguno se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1901 — Recorrido completo de la consulta de un pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1901)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de la consulta de un pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica CU-105 de principio a fin por las ventanas reales: de la pantalla de pedidos a la ventana del pedido y su cierre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-105; CO-121; RF-22, RF-24; D-1016, D-1017</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los tres permisos de pedidos), una del &quot;Consultor de pedidos&quot; (solo el de ver) y una del &quot;Cajero&quot; (los permisos del empleado menos el de ver pedidos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; y PIN001 &quot;Pintura látex interior 4 L&quot;. Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las 09:00: primero 4 PIN001 (48.000,00) y después 20 MAR001 (190.000,00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado pide la pantalla de pedidos y toca &quot;Ver&quot; en PED-00000001.</td></tr><tr><td>2</td><td>Da por terminada la consulta con &quot;Cerrar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana del pedido con sus datos, sus dos productos con sus cantidades y precios totales, el total y el estado. Paso 2: &quot;Cerrar&quot; cierra la ventana; no se registró ni anunció nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 11. Confirmar la llegada (D-1018 a D-1021)

#### CP-1902 — La ventana "Confirmar llegada"

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1902)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana &quot;Confirmar llegada&quot;</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana y que todavía no cambie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-103 pasos 1 y 2; CO-117; D-1018; respuesta 618</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y el de cargar lotes), una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos) y una del &quot;Repositor&quot; (los del empleado menos el de cargar lotes). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10: Stock bajo), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30) y, que vencen, PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0) y SEL001 &quot;Sellador acrílico 1 L&quot; (stock 0). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002 a Pérez, Pendiente: 4 PIN001, 20 MAR001 y 6 SEL001, en ese orden.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado toca &quot;Confirmar llegada&quot; en PED-00000002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Confirmar llegada&quot;, &quot;¿Confirma la llegada del pedido PED-00000002 de Distribuidora Pérez S.R.L.?&quot;, la tabla con Producto y Cantidad: &quot;Pintura látex interior 4 L (PIN001)&quot;, 4; &quot;Martillo carpintero (MAR001)&quot;, 20; &quot;Sellador acrílico 1 L (SEL001)&quot;, 6, en ese orden y sin precios; &quot;Confirmar&quot; y &quot;Cancelar&quot;. El pedido sigue pendiente, los stocks no cambian y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1903 — El botón de la tabla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1903)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón de la tabla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Confirmar llegada&quot; pida la ventana de su pedido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-103 paso 1; D-1002, D-1018</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y el de cargar lotes), una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos) y una del &quot;Repositor&quot; (los del empleado menos el de cargar lotes). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10: Stock bajo), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30) y, que vencen, PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0) y SEL001 &quot;Sellador acrílico 1 L&quot; (stock 0). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002 a Pérez, Pendiente: 4 PIN001, 20 MAR001 y 6 SEL001, en ese orden.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado pide la pantalla de pedidos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El &quot;Confirmar llegada&quot; de cada pedido pendiente pide la ventana de su pedido (`pedidos/&lt;id&gt;/llegada/`) a la ventana de la pantalla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1904 — Confirmar la llegada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1904)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar la llegada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el pedido, los stocks, el mensaje y el anuncio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-103 pasos 3 a 6; CO-118; RF-22; D-1019; respuesta 619</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y el de cargar lotes), una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos) y una del &quot;Repositor&quot; (los del empleado menos el de cargar lotes). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10: Stock bajo), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30) y, que vencen, PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0) y SEL001 &quot;Sellador acrílico 1 L&quot; (stock 0). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002 a Pérez, Pendiente: 4 PIN001, 20 MAR001 y 6 SEL001, en ese orden.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la ventana de PED-00000001, el empleado toca &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">PED-00000001 queda Recibido, finalizado el 20/11/2026 a las 10:00; MAR001 pasa de 5 a 25 (Stock ideal) y CLV001 de 30 a 40; la pantalla se recarga con &quot;Llegada del pedido PED-00000001 confirmada con éxito.&quot;; se anuncia &quot;Llegada de pedido&quot; con &quot;PED-00000001 de Distribuidora Pérez S.R.L.: 2 productos&quot; y el empleado como usuario. No se abre ninguna carga de lotes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1905 — Los lotes de los productos que vencen

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1905)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los lotes de los productos que vencen</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las cargas de lotes se abran solas y en cadena, en el orden del pedido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-103 postcondición; CU-91; DEP-07b; D-1020; respuestas 529 y 620</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y el de cargar lotes), una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos) y una del &quot;Repositor&quot; (los del empleado menos el de cargar lotes). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10: Stock bajo), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30) y, que vencen, PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0) y SEL001 &quot;Sellador acrílico 1 L&quot; (stock 0). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002 a Pérez, Pendiente: 4 PIN001, 20 MAR001 y 6 SEL001, en ese orden.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la ventana de PED-00000002, el empleado toca &quot;Confirmar&quot;.</td></tr><tr><td>2</td><td>En la carga de lotes de PIN001, carga 4 unidades que vencen el 20/05/2027 y confirma.</td></tr><tr><td>3</td><td>En la de SEL001, carga 6 que vencen el 20/06/2027 y confirma.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: PED-00000002 queda Recibido; PIN001 pasa a 4, MAR001 a 25 y SEL001 a 6; se abre la carga de lotes de PIN001, sin la X ni &quot;Cancelar&quot;. Paso 2: se abre la de SEL001. Paso 3: la pantalla de pedidos se recarga con &quot;Llegada del pedido PED-00000002 confirmada con éxito.&quot;; los lotes quedan cargados.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1906 — Sin el permiso de cargar lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1906)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de cargar lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso, el pedido se reciba y se avise qué queda por cargar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1020; respuesta 620</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y el de cargar lotes), una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos) y una del &quot;Repositor&quot; (los del empleado menos el de cargar lotes). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10: Stock bajo), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30) y, que vencen, PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0) y SEL001 &quot;Sellador acrílico 1 L&quot; (stock 0). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002 a Pérez, Pendiente: 4 PIN001, 20 MAR001 y 6 SEL001, en ese orden.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El repositor confirma la llegada de PED-00000002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">PED-00000002 queda Recibido y los stocks aumentan; no se abre ninguna carga de lotes: la pantalla se recarga con &quot;Llegada del pedido PED-00000002 confirmada con éxito.&quot;, &quot;Las unidades de Pintura látex interior 4 L quedan por cargar en lotes: puede cargarlas desde la pantalla de inventario.&quot; y el mismo aviso de Sellador acrílico 1 L.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1907 — Cancelar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1907)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Cancelar y la X cierren sin cambiar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-103 secuencia alternativa 3; D-1018; respuesta 621</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y el de cargar lotes), una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos) y una del &quot;Repositor&quot; (los del empleado menos el de cargar lotes). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10: Stock bajo), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30) y, que vencen, PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0) y SEL001 &quot;Sellador acrílico 1 L&quot; (stock 0). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002 a Pérez, Pendiente: 4 PIN001, 20 MAR001 y 6 SEL001, en ese orden.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado abre &quot;Confirmar llegada&quot; de PED-00000001 y mira &quot;Cancelar&quot; y la X.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos cierran la ventana sin pedirle nada al sistema; el pedido sigue pendiente y los stocks no cambian.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1908 — Lo que no se puede confirmar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1908)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que no se puede confirmar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la sesión, el permiso, el pedido que no existe y el que ya no está pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1021; respuesta 622</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y el de cargar lotes), una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos) y una del &quot;Repositor&quot; (los del empleado menos el de cargar lotes). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10: Stock bajo), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30) y, que vencen, PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0) y SEL001 &quot;Sellador acrílico 1 L&quot; (stock 0). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002 a Pérez, Pendiente: 4 PIN001, 20 MAR001 y 6 SEL001, en ese orden. PED-00000003 a Pérez, Recibido; PED-00000004, Rechazado.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión, pedir la confirmación y confirmar PED-00000001.</td></tr><tr><td>2</td><td>El cajero pide la confirmación y confirma PED-00000001.</td></tr><tr><td>3</td><td>El empleado pide la de un pedido que no existe y confirma uno que no existe.</td></tr><tr><td>4</td><td>Pide la confirmación de PED-00000003 y de PED-00000004.</td></tr><tr><td>5</td><td>Confirma PED-00000003 y PED-00000004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide iniciar sesión. Paso 2: &quot;No tiene acceso para confirmar pedidos.&quot;. Paso 3: &quot;El pedido no existe.&quot;. Pasos 4 y 5: &quot;El pedido ya no está pendiente.&quot;. Todos en la ventana de aviso; en ninguno cambia un pedido ni un stock, ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1909 — Una falla inesperada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1909)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una falla inesperada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una falla al recibir no cambie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1021</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y el de cargar lotes), una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos) y una del &quot;Repositor&quot; (los del empleado menos el de cargar lotes). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10: Stock bajo), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30) y, que vencen, PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0) y SEL001 &quot;Sellador acrílico 1 L&quot; (stock 0). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002 a Pérez, Pendiente: 4 PIN001, 20 MAR001 y 6 SEL001, en ese orden.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la base sin responder al recibir el pedido, el empleado confirma PED-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla se recarga con &quot;No se pudo confirmar la llegada del pedido.&quot;; PED-00000001 sigue pendiente, los stocks no cambian y se anuncia &quot;Llegada de pedido&quot; como falla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1910 — Recorrido completo de la confirmación de la llegada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1910)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de la confirmación de la llegada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica CU-103 de principio a fin por las ventanas reales: de la pantalla de pedidos a la carga de lotes y de vuelta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-103; CO-117, CO-118; RF-22; CU-91; D-1018 a D-1021</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y el de cargar lotes), una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos) y una del &quot;Repositor&quot; (los del empleado menos el de cargar lotes). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10: Stock bajo), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30) y, que vencen, PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0) y SEL001 &quot;Sellador acrílico 1 L&quot; (stock 0). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002 a Pérez, Pendiente: 4 PIN001, 20 MAR001 y 6 SEL001, en ese orden.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado pide la pantalla de pedidos y toca &quot;Confirmar llegada&quot; en PED-00000002.</td></tr><tr><td>2</td><td>Toca &quot;Confirmar&quot;.</td></tr><tr><td>3</td><td>Carga los lotes de PIN001 y confirma.</td></tr><tr><td>4</td><td>Carga los de SEL001 y confirma.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana con los tres productos y sus cantidades. Paso 2: el pedido queda Recibido, los stocks aumentan y se abre la carga de lotes de PIN001. Paso 3: la de SEL001. Paso 4: la pantalla de pedidos, con el mensaje de éxito y PED-00000002 Recibido en la lista.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 12. Confirmar el rechazo (D-1022 a D-1026)

#### CP-1911 — La ventana "Rechazar pedido"

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1911)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana &quot;Rechazar pedido&quot;</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana y que todavía no cambie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-104 pasos 1 y 2; CO-119; RF-22; D-1022; respuesta 626</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos) y una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10) y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez (gerente@gama.com), activa. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002, Pendiente: 10 CLV001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado toca &quot;Rechazar pedido&quot; en PED-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Rechazar pedido&quot;, &quot;¿Confirma el rechazo del pedido PED-00000001 de Distribuidora Pérez S.R.L.?&quot;, la tabla con &quot;Martillo carpintero (MAR001)&quot;, 20 y &quot;Caja de clavos 2 pulgadas (CLV001)&quot;, 10; el desplegable &quot;Razón del rechazo&quot; con &quot;Seleccione la razón...&quot;, &quot;El proveedor rechazó el pedido&quot;, &quot;Cancelamos el pedido&quot;, &quot;La mercancía estaba en mal estado&quot; y &quot;Otro&quot;, en ese orden, con &quot;Seleccione la razón...&quot; elegido; &quot;Aclaración (opcional)&quot; vacía, de hasta 200 caracteres, con el contador; &quot;Confirmar&quot; y &quot;Cancelar&quot;. El pedido sigue pendiente y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1912 — El botón de la tabla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1912)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón de la tabla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Rechazar pedido&quot; pida la ventana de su pedido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-104 paso 1; D-1002, D-1022</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos) y una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10) y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez (gerente@gama.com), activa. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002, Pendiente: 10 CLV001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado pide la pantalla de pedidos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El &quot;Rechazar pedido&quot; de cada pedido pendiente pide la ventana de su pedido (`pedidos/&lt;id&gt;/rechazo/`) a la ventana de la pantalla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1913 — Lo que se controla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1913)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que se controla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los errores de la razón y de la aclaración.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-104 excepción 4; D-1023; respuesta 627</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos) y una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10) y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez (gerente@gama.com), activa. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002, Pendiente: 10 CLV001.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar el rechazo de PED-00000001 sin razón, con la aclaración &quot;Llegaron golpeados&quot;.</td></tr><tr><td>2</td><td>Con la razón &quot;Llegó tarde&quot;, enviada a mano.</td></tr><tr><td>3</td><td>Con &quot;Otro&quot; y una aclaración de 201 caracteres.</td></tr><tr><td>4</td><td>Con &quot;Otro&quot; y una aclaración de 200 caracteres con dos espacios a cada lado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Seleccione la razón del rechazo.&quot;, en la misma ventana, que conserva &quot;Llegaron golpeados&quot;. Paso 2: &quot;Seleccione la razón del rechazo.&quot;. Paso 3: &quot;La aclaración no puede superar los 200 caracteres.&quot;, con &quot;Otro&quot; elegido. En los pasos 1 a 3, el pedido sigue pendiente y no se anuncia nada. Paso 4: se acepta (los espacios de los extremos no cuentan): el pedido queda Rechazado con la aclaración de 200 caracteres, sin los espacios.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1914 — Rechazar un pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1914)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Rechazar un pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el pedido, el stock, el mensaje y el anuncio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-104 pasos 3 a 6; CO-120; RF-22; D-1023, D-1024; respuesta 628</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos) y una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10) y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez (gerente@gama.com), activa. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002, Pendiente: 10 CLV001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado rechaza PED-00000002 con &quot;La mercancía estaba en mal estado&quot; y la aclaración &quot;  Llegaron golpeados  &quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">PED-00000002 queda Rechazado, finalizado el 20/11/2026 a las 10:00, con esa razón y &quot;Llegaron golpeados&quot;; CLV001 sigue en 30; la pantalla se recarga con &quot;Pedido PED-00000002 rechazado con éxito.&quot;; se anuncia &quot;Rechazo de pedido&quot; con &quot;PED-00000002 de Distribuidora Pérez S.R.L.: La mercancía estaba en mal estado&quot; y el empleado como usuario. CLV001 no está bajo su umbral: no hay aviso de reposición ni correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1915 — La reposición no concretada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1915)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La reposición no concretada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el aviso y el correo al gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-104 excepción 6; D-1025; respuestas 629 y 633</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos) y una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10) y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez (gerente@gama.com), activa. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002, Pendiente: 10 CLV001. Además, PED-00000003, Pendiente: 20 MAR001 y 4 PIN001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado rechaza PED-00000001 con &quot;Cancelamos el pedido&quot;.</td></tr><tr><td>2</td><td>Rechaza PED-00000003 con &quot;Otro&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: PED-00000001 queda Rechazado; se anuncia, solo para el gerente, &quot;Reposición no concretada&quot; con &quot;El pedido PED-00000001 fue rechazado: Martillo carpintero (MAR001) sigue por debajo de su umbral mínimo. Realice otro pedido.&quot; (CLV001 no está bajo su umbral); sale un correo a gerente@gama.com con el asunto &quot;Reposición no concretada: PED-00000001&quot;, ese texto y &quot;-Gama&quot;. Paso 2: &quot;El pedido PED-00000003 fue rechazado: Martillo carpintero (MAR001), Pintura látex interior 4 L (PIN001) siguen por debajo de su umbral mínimo. Realice otro pedido.&quot;. En los dos no se inicia ninguna consulta de disponibilidad.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1916 — Si el correo al gerente falla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1916)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si el correo al gerente falla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el rechazo quede hecho y se avise en pantalla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1025; respuesta 634</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos) y una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10) y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez (gerente@gama.com), activa. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002, Pendiente: 10 CLV001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el servidor de correo sin responder para gerente@gama.com, el empleado rechaza PED-00000001 con &quot;Cancelamos el pedido&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">PED-00000001 queda Rechazado; el anuncio &quot;Reposición no concretada&quot; se hace igual; la pantalla se recarga con &quot;Pedido PED-00000001 rechazado con éxito.&quot; y &quot;No se pudo enviar el correo al gerente: Martillo carpintero (MAR001) sigue por debajo de su umbral mínimo.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1917 — Sin un gerente activo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1917)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin un gerente activo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin gerente activo, no salga el correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1025</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos) y una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10) y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez (gerente@gama.com), activa. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002, Pendiente: 10 CLV001. La gerente está dada de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado rechaza PED-00000001 con &quot;Cancelamos el pedido&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">PED-00000001 queda Rechazado; se anuncia &quot;Reposición no concretada&quot;; no sale ningún correo ni aparece el aviso de la falla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1918 — Cancelar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1918)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Cancelar y la X cierren sin cambiar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-104 secuencia alternativa 3; D-1022; respuesta 631</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos) y una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10) y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez (gerente@gama.com), activa. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002, Pendiente: 10 CLV001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado abre &quot;Rechazar pedido&quot; de PED-00000001 y mira &quot;Cancelar&quot; y la X.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos cierran la ventana sin pedirle nada al sistema; el pedido sigue pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1919 — Lo que no se puede rechazar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1919)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que no se puede rechazar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la sesión, el permiso, el pedido que no existe y el que ya no está pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1026; respuesta 630</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos) y una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10) y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez (gerente@gama.com), activa. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002, Pendiente: 10 CLV001. PED-00000004 a Pérez, Recibido; PED-00000005, Rechazado.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión, pedir la ventana y rechazar PED-00000001.</td></tr><tr><td>2</td><td>El cajero pide la ventana y rechaza PED-00000001.</td></tr><tr><td>3</td><td>El empleado pide la ventana de un pedido que no existe y rechaza uno que no existe.</td></tr><tr><td>4</td><td>Pide la ventana de PED-00000004 y de PED-00000005, y los rechaza con &quot;Otro&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide iniciar sesión. Paso 2: &quot;No tiene acceso para confirmar pedidos.&quot;. Paso 3: &quot;El pedido no existe.&quot;. Paso 4: &quot;El pedido ya no está pendiente.&quot;. Todos en la ventana de aviso; en ninguno cambia un pedido ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1920 — Una falla inesperada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1920)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una falla inesperada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una falla al rechazar no cambie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos de pedidos e inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1026</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos) y una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10) y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez (gerente@gama.com), activa. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002, Pendiente: 10 CLV001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la base sin responder al rechazar, el empleado rechaza PED-00000001 con &quot;Otro&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla se recarga con &quot;No se pudo rechazar el pedido.&quot;; PED-00000001 sigue pendiente; se anuncia &quot;Rechazo de pedido&quot; como falla; no hay aviso de reposición ni correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1921 — Recorrido completo del rechazo de un pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1921)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo del rechazo de un pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica CU-104 de principio a fin por las ventanas reales: de la pantalla de pedidos al rechazo, con el aviso al gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-104; CO-119, CO-120; RF-22; D-1022 a D-1026</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos) y una del &quot;Cajero&quot; (los permisos del empleado menos el de confirmar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los empaquetados MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10), CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 30, umbral 10) y PIN001 &quot;Pintura látex interior 4 L&quot; (stock 0, umbral 5). Distribuidora Pérez S.R.L. La gerente Gabriela Gómez (gerente@gama.com), activa. PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002, Pendiente: 10 CLV001.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado pide la pantalla de pedidos y toca &quot;Rechazar pedido&quot; en PED-00000001.</td></tr><tr><td>2</td><td>Confirma sin elegir la razón.</td></tr><tr><td>3</td><td>Elige &quot;El proveedor rechazó el pedido&quot;, escribe &quot;Sin stock en el proveedor&quot; y confirma.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana con los dos productos y el desplegable. Paso 2: &quot;Seleccione la razón del rechazo.&quot;. Paso 3: el pedido queda Rechazado con esa razón y esa aclaración, la pantalla muestra el mensaje de éxito y PED-00000001 Rechazado en la lista, y el gerente recibe el aviso y el correo de la reposición no concretada (MAR001).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 13. Realizar un pedido desde una consulta (D-1032 a D-1035)

#### CP-1930 — El botón "Realizar pedido" del análisis

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1930)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón "Realizar pedido" del análisis</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el botón de cada oferta y quién lo ve.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-34 secuencia alternativa 3; D-1032, D-1035</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y de proveedores) y una del &quot;Cajero&quot; (los permisos del empleado menos el de realizar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado abre el análisis de CON-00000001 (&quot;Ver&quot; de su respuesta en la pestaña de las consultas).</td></tr><tr><td>2</td><td>El cajero abre el mismo análisis.</td></tr><tr><td>3</td><td>El empleado abre el análisis de CON-00000002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: las ofertas de Pérez (primera, &quot;Mejor oferta&quot;) y de López, cada una con &quot;Realizar pedido&quot;, que abre la ventana de su respuesta en la ventana de la pantalla; Sosa Herramientas, sin oferta, sin botón. Paso 2: las mismas ofertas, sin ningún &quot;Realizar pedido&quot;. Paso 3: la oferta de Pérez sin &quot;Realizar pedido&quot; (la consulta está finalizada) y sin &quot;Pedido realizado&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1931 — La ventana "Realizar pedido"

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1931)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana "Realizar pedido"</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana con los productos de la consulta fijos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-34 secuencia alternativa 3; CU-101 pasos 4 y 5; D-1033</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y de proveedores) y una del &quot;Cajero&quot; (los permisos del empleado menos el de realizar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado toca &quot;Realizar pedido&quot; en la oferta de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Realizar pedido&quot;, &quot;Proveedor seleccionado: Distribuidora Pérez S.R.L.&quot;, &quot;Desde la consulta CON-00000001&quot; y el buscador. En la tabla, en este orden: Martillo carpintero, MAR001, Stanley, STHT, Mediano, $ 1.400,00, 20; Pintura látex interior 4 L, PIN001, Stanley, STHT, Mediano, $ 2.000,00, 3. Las cantidades, como texto (sin campo) y sin el botón para quitar. No está CLV001. &quot;2 productos seleccionados&quot;, Aceptar y Cancelar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1932 — Buscar y agregar productos del catálogo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1932)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar y agregar productos del catálogo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el buscador de la ventana y lo que no se puede agregar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1012, D-1033</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y de proveedores) y una del &quot;Cajero&quot; (los permisos del empleado menos el de realizar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la ventana de la oferta de Pérez, escribir &quot;clav&quot; en el buscador.</td></tr><tr><td>2</td><td>Tocar &quot;Caja de clavos 2 pulgadas – CLV001&quot;.</td></tr><tr><td>3</td><td>Agregar LT-01 (Martillo carpintero, de la consulta).</td></tr><tr><td>4</td><td>Agregar LH-9 (del catálogo de López).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Caja de clavos 2 pulgadas – CLV001&quot;, que agrega con la dirección de esta ventana (la de la respuesta de Pérez) y con lo que ya tiene su formulario (agregado por la mutación 8, respuesta del autor 667). Paso 2: debajo de las dos de la consulta, la fila Caja de clavos 2 pulgadas, CLV001, $ 1.200,00, con la cantidad en 1 en un campo y el botón &quot;Quitar Caja de clavos 2 pulgadas de la lista&quot;; &quot;3 productos seleccionados&quot;. Paso 3: &quot;El producto ya está en la lista.&quot;, sin cambios. Paso 4: &quot;El producto no existe.&quot;, sin cambios.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1933 — Los errores al aceptar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1933)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los errores al aceptar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las cantidades de los agregados se controlen y que la ventana conserve todo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1012, D-1033</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y de proveedores) y una del &quot;Cajero&quot; (los permisos del empleado menos el de realizar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la ventana de la oferta de Pérez, con LT-02 agregado, aceptar con su cantidad vacía.</td></tr><tr><td>2</td><td>Aceptar con &quot;abc&quot;.</td></tr><tr><td>3</td><td>Aceptar con 0.</td></tr><tr><td>4</td><td>Aceptar con 100001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;La cantidad es obligatoria.&quot;. Paso 2: &quot;La cantidad debe ser un número entero.&quot;. Paso 3: &quot;La cantidad debe ser al menos 1.&quot;. Paso 4: &quot;La cantidad no puede superar 100.000.&quot;. Cada uno en la fila de LT-02; en todos, la ventana conserva las dos filas de la consulta con 20 y 3, LT-02 y lo escrito, y no se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1934 — La confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1934)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la confirmación con los productos de la consulta y los agregados, y volver.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-101 paso 5; D-1034</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y de proveedores) y una del &quot;Cajero&quot; (los permisos del empleado menos el de realizar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la ventana de la oferta de Pérez, agregar LT-02 con 10 y aceptar.</td></tr><tr><td>2</td><td>Tocar &quot;Cancelar&quot; en la confirmación.</td></tr><tr><td>3</td><td>Aceptar sin agregar nada (agregado por la mutación 8, respuesta del autor 666).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;¿Está seguro de que quiere realizar el pedido a Distribuidora Pérez S.R.L.?&quot;, &quot;Martillo carpintero (MAR001): 20 × $ 1.400,00 = $ 28.000,00&quot;, &quot;Pintura látex interior 4 L (PIN001): 3 × $ 2.000,00 = $ 6.000,00&quot;, &quot;Caja de clavos 2 pulgadas (CLV001): 10 × $ 1.200,00 = $ 12.000,00&quot;, en ese orden, y &quot;Total: $ 46.000,00&quot;; todavía no hay pedido. Paso 2: la ventana &quot;Realizar pedido&quot; con las dos de la consulta y LT-02 con 10. Paso 3: la confirmación con &quot;Martillo carpintero (MAR001): 20 × $ 1.400,00 = $ 28.000,00&quot;, &quot;Pintura látex interior 4 L (PIN001): 3 × $ 2.000,00 = $ 6.000,00&quot; y &quot;Total: $ 34.000,00&quot;, sin errores; todavía no hay pedido.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1935 — El registro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1935)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El registro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que confirmar realice el pedido, lleve a la pantalla de pedidos y lo anuncie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-34 secuencia alternativa 3; CU-101 pasos 7 a 9; D-1030, D-1034</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y de proveedores) y una del &quot;Cajero&quot; (los permisos del empleado menos el de realizar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la confirmación de la oferta de Pérez, con LT-02 con 10, tocar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se va a la pantalla de pedidos con &quot;Pedido PED-00000001 realizado con éxito.&quot;. PED-00000001, vinculado a CON-00000001, con 20 MAR001, 3 PIN001 y 10 CLV001; CON-00000001 Finalizada; sale el correo a ventas@perez.com.ar; se anunció &quot;Pedido de mercancía&quot;, &quot;PED-00000001 a Distribuidora Pérez S.R.L.: 3 productos (consulta CON-00000001)&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1936 — Cancelar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1936)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cancelar pregunte y que no registre nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1034</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y de proveedores) y una del &quot;Cajero&quot; (los permisos del empleado menos el de realizar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la ventana de la oferta de Pérez, con LT-02 con 10, tocar &quot;Cancelar&quot;.</td></tr><tr><td>2</td><td>Tocar &quot;Cancelar&quot; en la pregunta.</td></tr><tr><td>3</td><td>Volver a tocar &quot;Cancelar&quot; y, en la pregunta, &quot;Aceptar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;¿Está seguro de que quiere cancelar el pedido? Se perderán los productos cargados.&quot;. Paso 2: la ventana &quot;Realizar pedido&quot; con las dos de la consulta y LT-02 con 10. Paso 3: la ventana se cierra; no hay pedidos y CON-00000001 sigue Respondida.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1937 — Lo que cambió antes de confirmar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1937)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que cambió antes de confirmar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica lo que pasa si la consulta o el catálogo cambian entre la confirmación y el registro.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1030, D-1034</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y de proveedores) y una del &quot;Cajero&quot; (los permisos del empleado menos el de realizar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la confirmación de la oferta de Pérez abierta (con LT-02 con 10), otro usuario realiza el pedido desde la oferta de López; tocar &quot;Confirmar&quot;.</td></tr><tr><td>2</td><td>Con CON-00000001 Respondida y la confirmación abierta, LT-02 pasa a 1300,00; tocar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana de aviso con &quot;Ya no se puede realizar un pedido de esta consulta: su estado ya no es respondida.&quot;; el único pedido es el de López. Paso 2: la ventana &quot;Realizar pedido&quot; con las dos de la consulta, LT-02 con 10 y $ 1.300,00, y &quot;El catálogo del proveedor cambió: revise el pedido.&quot;; no se registra ningún pedido.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1938 — El correo no sale

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1938)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El correo no sale</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el correo falla, no quede el pedido, se avise y se anuncie la falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-101 excepción 8; D-1034</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y de proveedores) y una del &quot;Cajero&quot; (los permisos del empleado menos el de realizar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el servidor de correo sin responder para ventas@perez.com.ar, confirmar el pedido de la oferta de Pérez con LT-02 con 10.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla se recarga con &quot;No se pudo enviar el correo al proveedor. Intente nuevamente.&quot;; no hay pedidos y CON-00000001 sigue Respondida; se anunció &quot;Pedido de mercancía&quot; como falla, &quot;a Distribuidora Pérez S.R.L.: 3 productos (consulta CON-00000001)&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1939 — Lo que no se puede abrir

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1939)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que no se puede abrir</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el servidor controle las ventanas del paso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1035; respuestas del autor 605, 659 y 660</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y de proveedores) y una del &quot;Cajero&quot; (los permisos del empleado menos el de realizar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El cajero pide la ventana de la oferta de Pérez y, después, confirma su pedido.</td></tr><tr><td>2</td><td>Sin sesión, pide la ventana de la oferta de Pérez.</td></tr><tr><td>3</td><td>El empleado pide la ventana de una respuesta que no existe.</td></tr><tr><td>4</td><td>Pide la de la respuesta de Sosa Herramientas.</td></tr><tr><td>5</td><td>Pide la de la respuesta de Pérez a CON-00000002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;No tiene acceso para realizar pedidos.&quot;, las dos veces, y no se registra nada. Paso 2: se pide iniciar sesión. Paso 3: &quot;La consulta no existe.&quot;. Paso 4: &quot;Ese proveedor no tiene productos disponibles en esta consulta.&quot;. Paso 5: &quot;Ya no se puede realizar un pedido de esta consulta: su estado ya no es respondida.&quot;. Todos en la ventana de aviso.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1940 — El pedido en el análisis y en "Ver consulta"

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1940)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pedido en el análisis y en "Ver consulta"</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la consulta muestre el pedido que salió de ella.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-41; D-1032</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y de proveedores) y una del &quot;Cajero&quot; (los permisos del empleado menos el de realizar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00. PED-00000001, realizado desde la respuesta de Pérez a CON-00000001 (que quedó Finalizada).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado abre el análisis de CON-00000001.</td></tr><tr><td>2</td><td>Toca &quot;Ver consulta&quot; de CON-00000001.</td></tr><tr><td>3</td><td>Abre el análisis y &quot;Ver consulta&quot; de CON-00000002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Pedido realizado: PED-00000001&quot;, debajo de la fecha y de cuántos respondieron; ningún &quot;Realizar pedido&quot; ni &quot;Finalizar consulta&quot;. Paso 2: &quot;Estado: Finalizada&quot; y, debajo, &quot;Pedido realizado: PED-00000001&quot;. Paso 3: en ninguna de las dos aparece &quot;Pedido realizado&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1941 — El pedido desde una consulta de principio a fin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1941)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pedido desde una consulta de principio a fin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la secuencia alternativa 3 de CU-34 por las ventanas reales, del análisis a la pantalla de pedidos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido de la secuencia alternativa: vistas, formularios, plantillas, modelos y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-34 secuencia alternativa 3; CU-101; RF-22, RF-23; D-1030 a D-1035</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos y de proveedores) y una del &quot;Cajero&quot; (los permisos del empleado menos el de realizar pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y se puede simular que el servidor de correo no responde para una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, los empaquetados activos MAR001 &quot;Martillo carpintero&quot;, CLV001 &quot;Caja de clavos 2 pulgadas&quot; y PIN001 &quot;Pintura látex interior 4 L&quot; (Stanley, STHT, Mediano). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo: LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00), LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00), LT-03 &quot;Pintura látex&quot; (PIN001, 0,00) y LT-04 &quot;Pincel 2 pulgadas&quot; (sin vincular, 300,00). López Herramientas (contacto@lopez.com), activo, con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). Sosa Herramientas, activo, con un catálogo solo con LT-04 (sin vincular). La gerente Gabriela Gómez (gerente@gama.com). CON-00000001, de la gerente, Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001: Pérez respondió MAR001 a 1400,00 (28.000,00), CLV001 no disponible y PIN001 a 2000,00 (6.000,00); López, MAR001 a 1500,00 (30.000,00), CLV001 a 1300,00 (6.500,00) y PIN001 no disponible; Sosa, nada disponible. CON-00000002, de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001, que Pérez respondió a 1450,00.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado abre la pestaña de las consultas y toca &quot;Ver&quot; de la respuesta de CON-00000001.</td></tr><tr><td>2</td><td>Toca &quot;Realizar pedido&quot; en la oferta de Pérez.</td></tr><tr><td>3</td><td>Busca &quot;clav&quot;, agrega CLV001 y escribe 10.</td></tr><tr><td>4</td><td>Acepta y toca &quot;Confirmar&quot;.</td></tr><tr><td>5</td><td>Abre el pedido PED-00000001 en la pantalla de pedidos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el análisis con &quot;Realizar pedido&quot; en Pérez y en López. Paso 2: la ventana con 20 MAR001 y 3 PIN001 fijos. Paso 3: &quot;3 productos seleccionados&quot;. Paso 4: la pantalla de pedidos con &quot;Pedido PED-00000001 realizado con éxito.&quot; y PED-00000001 Pendiente en la lista; el correo a Pérez con las tres líneas y &quot;Según su respuesta a la consulta CON-00000001.&quot;; CON-00000001 Finalizada. Paso 5: la ventana del pedido, con los tres productos y el total $ 46.000,00.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 14. El recorrido del pedido automático (D-1040)

#### CP-1954 — Recorrido completo del pedido automático

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1954)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo del pedido automático</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica CU-102 de principio a fin: los proveedores responden la consulta automática por sus enlaces, el sistema le pide a la mejor oferta y el pedido aparece en la pantalla de pedidos como automático.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos, tareas y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-102; CU-34 secuencia alternativa 2; RF-22, RF-23; D-1040</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene los permisos de pedidos). Son las 10:00 del 20/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, el empaquetado activo MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10, reposición 50). Distribuidora Pérez S.R.L. (ventas@perez.com.ar), con LT-01 &quot;Martillo carpintero&quot; (MAR001, 9500,00) en su catálogo; López Herramientas (contacto@lopez.com), con LH-9 &quot;Martillo carpintero&quot; (MAR001, 9800,00). La gerente Gabriela Gómez (gerente@gama.com), activa. La reposición automática de MAR001 ya se inició: CON-00000001, automática, Pendiente, a Pérez y López, con 50 MAR001, con los correos enviados.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>López responde por el enlace de su correo: MAR001 disponible a 1500,00.</td></tr><tr><td>2</td><td>Pérez responde por el enlace de su correo: MAR001 disponible a 1400,00.</td></tr><tr><td>3</td><td>El empleado abre la pantalla de pedidos y toca &quot;Ver&quot; de PED-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: CON-00000001 sigue Pendiente; no hay pedidos. Paso 2: CON-00000001 queda Finalizada; sale el correo del pedido PED-00000001 a Pérez (&quot;LT-01 Martillo carpintero: 50 unidades a $ 1.400,00 = $ 70.000,00&quot;); se anunció &quot;Pedido de reposición automática&quot;: &quot;PED-00000001 a Distribuidora Pérez S.R.L.: Martillo carpintero (MAR001), 50 unidades (consulta CON-00000001)&quot;. Paso 3: PED-00000001 Pendiente en la lista; su ventana dice &quot;(automático)&quot;, con 50 Martillo carpintero (MAR001) y el total $ 70.000,00.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 15. El rendimiento del alta (D-1297)

#### CP-2273 — La creación de un pedido en menos de 5 segundos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2273)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La creación de un pedido en menos de 5 segundos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con la base cargada, la creación de un pedido responda en menos de 5 segundos (RNF-12).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Rendimiento (integración: vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-12; CU-101; D-1297 (en docs/general/pruebas/PRUEBAS_general.md)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El volumen de D-1297, cargado con las operaciones del sistema antes de medir: 1000 productos empaquetados (REN0001 a REN1000, &quot;Caja de tornillos 6x40 n.º 1&quot; a &quot;n.º 1000&quot;, precio de compra 100,00 más su número, stock 1000), 500 ventas en los dos meses terminados, 200 clientes, 100 proveedores (Distribuidora Pérez S.R.L., ventas@perez.com.ar, con un catálogo de los 1000 productos a 90,00), 1000 logs (el alta de cada producto) y 100 usuarios activos (la gerente Gabriela Gómez y 99 empleados), más la cuenta pendiente de María Gómez. Una sesión de la gerente. Los correos quedan en memoria; las tareas se ejecutan en el momento; los archivos van a una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">A Distribuidora Pérez S.R.L., 20 REN0001 y 20 REN0002, a 90,00 cada uno.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En &quot;Crear pedido&quot;, elegir a Pérez, cargar los dos productos con sus cantidades y tocar &quot;Aceptar&quot;: la confirmación, con el total $ 3.600,00.</td></tr><tr><td>2</td><td>Tocar &quot;Confirmar&quot; y medir el tiempo hasta la respuesta, con lo que dispara (correos, anuncios y tareas).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: menos de 5 segundos. El pedido queda Pendiente, sale el correo a ventas@perez.com.ar y se pasa a la pantalla de pedidos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| Imagen de la pantalla aportada por el autor | CP-1857 a CP-1859 |
| CU-106 (filtrar por estado), RF-24 | CP-1858, CP-1863, CP-1865 |
| CU-107 (filtrar por fecha), RF-24 | CP-1864, CP-1865 |
| CU-108 (buscar por código), RF-24 | CP-1862, CP-1865 |
| RF-20, RF-21 (permisos y roles) | CP-1855, CP-1856, CP-1859; en roles, CP-1868 |
| CU-101 (crear pedido), CO-113 a CO-116, RF-22, RF-23, imágenes del autor (D-1011 a D-1015) | CP-1875 a CP-1891 |
| CU-105 (consultar pedido), CO-121, RF-22, RF-24 (D-1016, D-1017) | CP-1893 a CP-1901 |
| CU-103 (confirmar llegada), CO-117, CO-118, RF-22, CU-91 (D-1018 a D-1021) | CP-1902 a CP-1910; en inventario, CP-112 |
| CU-104 (confirmar rechazo), CO-119, CO-120, RF-22 (D-1022 a D-1026) | CP-1911 a CP-1921 |
| CU-34 secuencia alternativa 3 (pedido desde una consulta), CU-101, CU-41, RF-22, RF-23 (D-1032 a D-1035) | CP-1930 a CP-1941; la operación y el correo, CP-1923 a CP-1929 |
| CU-102 (pedido automático), RF-22, RF-23 (D-1040): el recorrido | CP-1954; lo demás, en el documento del modelo |
| CU-37 (los pedidos pendientes del proveedor), RF-09, RF-10 (D-1027 a D-1029) | En proveedores, CP-1814 a CP-1818, CP-1922 y el recorrido CP-1823; la baja, CP-1405, CP-1407 y CP-1478; en el modelo de pedidos, CP-1851 |
| La pantalla de inicio y el menú (D-1005) | En usuarios, CP-1146, CP-1148 y CP-1149 |
| CU-101 (crear pedido), RNF-12: el rendimiento del alta (D-1297 (en docs/general/pruebas/PRUEBAS_general.md)) | CP-2273 |

---

## 5. Cambios a realizar en la documentación del TF

Anotados también en `Extras/Cambios_pendientes_documentacion3.md` (sección 1.11).

| Dónde | Cambio | Decisión |
|---|---|---|
| RF-20 (permisos) | Agregar `pedidos.ver_pedidos`, `pedidos.realizar_pedido` y `pedidos.confirmar_pedido` (por defecto, Gerente y Empleado), con sus descripciones. | D-1004 |
| CU-107 (paso 2) | La fecha se ingresa en un campo de fecha, con el rótulo &quot;Fecha creación/finalización&quot;; como dice el CU, encuentra los pedidos creados o finalizados ese día. | D-1003 |
| CU-106 a CU-108 | La pantalla de pedidos: la lista de todos los pedidos (del más nuevo al más viejo, 15 por página, con el total), con la búsqueda por código y los filtros por estado y por fecha combinados. | D-1001, D-1003 |
| CU-101 (pasos 2, 4 y 5) | Se ofrecen solo los proveedores activos con un catálogo con productos para pedir; los productos se agregan con un buscador (como en la consulta) y la confirmación muestra los productos con sus precios y el total antes de registrar; cancelar pide confirmación. | D-1011 a D-1013, D-1015 |
| CU-101 (excepción 8) | Como dice el CU, si el correo falla no queda el pedido; se agrega que, si el catálogo del proveedor cambió entre la confirmación y el registro, no se registra y se vuelve a los productos. | D-1008, D-1014 |
| CU-105 (paso 2) | Además de los productos, las cantidades, los precios totales y el estado, la consulta muestra el proveedor, quién lo creó y cuándo (o si es automático), la fecha de finalización, la razón y la aclaración del rechazo, y el total del pedido. | D-1016 |
| CU-103 (pasos 2 y 6, postcondición) | La confirmación muestra los productos con sus cantidades, sin precios. Si el pedido tiene productos que vencen, al confirmar se abren solas las cargas de sus lotes, en cadena; sin el permiso de cargar lotes, se avisa que quedan por cargar. A quién le llega el anuncio queda para el módulo de notificaciones. | D-1018 a D-1020 |
| CU-104 (paso 2 y excepción 6) | La razón se elige en un desplegable y la aclaración opcional se escribe en la misma ventana. Si un producto sigue por debajo del umbral, el aviso al gerente es una notificación solo para él y un correo en el momento; si el correo falla, el rechazo queda hecho y se avisa en pantalla. No se inicia la reposición automática. | D-1022, D-1025 |
| CU-37 (pasos 3 y 4) | Los pedidos pendientes se muestran en una tabla con el código, la fecha y hora de creación y el estado; desde cada uno se abre la ventana del pedido (CU-105). | D-1027 |
| CU-34 (secuencia alternativa 3) y CU-101 | El pedido desde una consulta abre una versión de la ventana de productos con los que el proveedor ofreció (cantidad consultada fija, precio respondido, no se quitan) y permite agregar otros de su catálogo; la consulta queda finalizada y vinculada al pedido, que se muestra en el análisis y en la consulta (CU-41). El correo al proveedor usa sus códigos y nombres del catálogo (nunca el código del inventario) y cita la consulta. | D-1030 a D-1033 |
