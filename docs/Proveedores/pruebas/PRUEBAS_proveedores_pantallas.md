# Pruebas — Pantallas del módulo de Proveedores

| | |
|---|---|
| **Módulo** | Gestión de proveedores (pantallas) |
| **Alcance de esta versión** | Paso 2 del plan del módulo (D-795): la pantalla de proveedores, con sus tres pestañas, la lista, la búsqueda por nombre y los botones de la imagen del autor (CU-31, RF-09); el permiso para verla y el botón del menú. Paso 3: las ventanas de alta, modificación y baja (CU-28 a CU-30), con sus permisos (D-809 a D-824). Paso 4: el campo del catálogo en esas ventanas y su flujo (las decisiones D-825 a D-843 están en [PRUEBAS_proveedores_modelos.md](PRUEBAS_proveedores_modelos.md)). La dirección de la pantalla (D-858). Paso 6: ver y descargar el catálogo (CU-36, D-860 a D-867). Paso 12 (adelantado por el autor): el gráfico de precios y aplicar el precio de compra (CU-38 a CU-40, D-870 a D-880). Paso 7: la consulta de disponibilidad manual: la pestaña de las consultas, las ventanas, el registro y los correos a los proveedores (CU-32, D-885 a D-900; D-897, en el documento del modelo). El botón &quot;Procesar correos&quot; y el estilo de la ventana del proveedor (D-901 a D-904). El recorrido completo de un catálogo, del correo al precio aplicado (D-907). |
| **Código de pruebas** | `apps/proveedores/tests/test_vistas_proveedores.py` (paso 2) `apps/proveedores/tests/test_vistas_abm.py` (paso 3) `apps/proveedores/tests/test_vistas_catalogo.py` (paso 4) y `apps/proveedores/tests/test_vistas_ver_catalogo.py` (paso 6) y `apps/proveedores/tests/test_vistas_grafico.py` (paso 12) y `apps/proveedores/tests/test_vistas_consultas.py` y `apps/proveedores/tests/test_vistas_consulta_manual.py` (paso 7); el botón &quot;Procesar correos&quot;, en `apps/proveedores/tests/test_buzon.py` (sección 26); el recorrido completo de un catálogo, en `apps/proveedores/tests/test_vistas_grafico.py` (sección 27); la migración de los permisos, en `apps/roles/tests/test_models.py` |
| **Documentos relacionados** | [PRUEBAS_proveedores_modelos.md](PRUEBAS_proveedores_modelos.md) (el modelo, paso 1); [PRUEBAS_clientes_pantallas.md](../../Clientes/pruebas/PRUEBAS_clientes_pantallas.md) (la lista de clientes, el mismo patrón) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-1439 y D-798 en adelante). "Resultado obtenido" y "Estado" se completan después de implementar: los del paso 2, desde la fase verde 3 de proveedores; los del paso 3, desde la fase verde 4; los del paso 4, desde la fase verde 5; CP-1535, desde la fase verde 8; los del paso 6, desde la fase verde 9 y la mutación 8; los del paso 12, desde la fase verde 11 y la mutación 10; los del paso 7, desde la fase verde 13 y la mutación 12.

---

## 1. Estrategia

- **Qué se prueba (paso 2).** La pantalla de proveedores: el acceso y el botón del menú (D-806, D-807), las pestañas (D-798, D-799), la barra, las columnas y los botones (D-801, D-803), la lista con sus datos, su orden y su detalle (D-800, D-801), la paginación y el total (D-802), la búsqueda (D-804) y lo enviado alterado (D-805).
- **Cómo.** Pruebas de integración: cada una pide la pantalla con el cliente de pruebas de Django, como el navegador, y verifica la página que recibe el usuario y la lista que muestra, como en la lista de clientes (D-808).
- **Las pestañas de los pasos 7 y 12.** CP-1443 y CP-1444 exigen las pestañas con sus direcciones finales: fallan hasta que existan esas pantallas, como CP-1148 y CP-1149 con el botón Pedidos (D-799).
- **Los botones sin funcionalidad.** Se verifica que estén; lo que hacen se prueba en su paso (D-803).
- **Qué se prueba (paso 3).** El acceso y los botones según los permisos y el estado (D-817, D-818), el alta (D-809), la modificación (D-810) y la baja con los pendientes y la contraseña (D-812, D-813), con sus confirmaciones, mensajes y anuncios (D-814 a D-816), los proveedores que no se operan (D-819) y lo enviado alterado (D-820). Las operaciones las hace el gerente; el empleado, sin los permisos, prueba lo que no puede hacer (D-822).
- **Permisos.** No se simulan: se usan usuarios con distintos roles (el empleado tiene el permiso; &quot;cajero&quot; representa un rol sin él).

---

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-798 | **Tres pestañas, tres pantallas** (pedido del autor, 14/11/2026; como las de Usuarios y Roles). La pantalla de proveedores tiene tres pestañas: &quot;Proveedores&quot; (la principal), &quot;Consultas de disponibilidad&quot; y &quot;Gráfico precios&quot;. Cada una es una pantalla propia, con su dirección y su vista: `proveedores/` (`proveedores:proveedores`), `proveedores/consultas/` (`proveedores:consultas`) y `proveedores/grafico/` (`proveedores:grafico`). La pestaña es un enlace a la otra pantalla; la de la pantalla actual está marcada como activa. No se usa una sola dirección con un dato `pestana`, como en ventas y descuentos: las tres pantallas tienen contenido y funciones distintas (respuesta del autor). |
| D-799 | **Las pestañas de los pasos 7 y 12** (respuesta del autor, 14/11/2026). Las pruebas exigen desde ahora las tres pestañas con sus direcciones finales; las de &quot;Consultas de disponibilidad&quot; y &quot;Gráfico precios&quot; fallan hasta que existan esas pantallas (pasos 7 y 12), como el botón Pedidos (CP-1148, CP-1149). Mientras tanto, las tres pestañas se ven, pero las dos que todavía no tienen pantalla no llevan a ningún lado (respuesta del autor). |
| D-800 | **Lista de proveedores** (CU-31; RF-09; imagen del autor; respuestas del autor, 14/11/2026). Muestra todos los proveedores, los activos y los dados de baja, ordenados por nombre. Una columna &quot;Estado&quot;, a la izquierda de &quot;Acciones&quot;, dice &quot;Activo&quot; o &quot;Inactivo&quot; según la baja. CU-31 dice que se recuperan solo los activos: se cambia en el TF (sección 5). |
| D-801 | **Columnas y detalle** (imagen del autor; respuestas del autor, 14/11/2026). Las columnas: Nombre, Correo, Catálogo, Pedido pendiente, Estado y Acciones. Una flecha en cada fila despliega el detalle: Dirección y Teléfono, tal como se guardaron (el teléfono, solo los dígitos, como en clientes); si un dato está vacío, se muestra &quot;—&quot;. |
| D-802 | **Paginación y total** (CU-31 paso 3; respuesta del autor, 14/11/2026; como D-436). 15 proveedores por página. El total de resultados (de todas las páginas) en el encabezado: &quot;N proveedores&quot; o &quot;1 proveedor&quot;. Sin resultados: No se encontraron proveedores. |
| D-803 | **Los botones de la imagen, desde ahora** (pedido del autor, 14/11/2026). Se ven en la pantalla aunque todavía no hagan nada: &quot;Agregar proveedor&quot; y &quot;Consulta de disponibilidad&quot; en la barra; en cada fila, &quot;Ver catálogo&quot; (columna Catálogo), &quot;Ver pedidos pendientes&quot; (columna Pedido pendiente) y los de modificar y dar de baja (columna Acciones, con los rótulos accesibles &quot;Modificar a &lt;nombre&gt;&quot; y &quot;Dar de baja a &lt;nombre&gt;&quot;, como en clientes). Lo que hace cada uno, y si se muestra según un permiso o según el estado del proveedor, se define y se prueba en su paso: 3 (agregar, modificar, dar de baja), 6 (ver catálogo), 7 (consulta de disponibilidad) y 11 (pedidos pendientes). |
| D-804 | **Búsqueda** (CU-31; RF-09; respuesta del autor, 14/11/2026: igual que en los otros módulos). Una barra &quot;Buscar proveedor&quot;. Busca a medida que se escribe, sin botón: los proveedores cuyo nombre contiene el texto, sin distinguir mayúsculas; las tildes sí se distinguen. El texto se usa sin los espacios de los extremos, y sin texto no restringe. Encuentra también a los dados de baja. Al buscar se devuelve solo la tabla y el total del encabezado (que se reemplaza en la pantalla). |
| D-805 | **Lo enviado se controla con un formulario** (pautas del autor; como D-439). `FiltroProveedoresForm` controla la búsqueda (`q`): un dato que no se puede validar (por ejemplo, con un carácter nulo) queda sin texto, sin error. Los enlaces de las páginas llevan solo lo validado. |
| D-806 | **Permiso para ver los proveedores** (CU-31, CU-32, CU-36, CU-37; RF-20; respuesta del autor, 14/11/2026). `proveedores.ver_proveedores`, con la descripción &quot;Permite ingresar a la lista de proveedores, ver los proveedores y su información, realizar búsquedas mediante texto, ver y descargar el catálogo de precios de un proveedor, ver sus pedidos y consultas pendientes, y acceder a la pestaña de consultas de disponibilidad.&quot; (respuesta del autor). Lo tienen por defecto los roles Gerente y Empleado (CU-31 dice gerente, pero en esta pantalla también están el catálogo, los pendientes y la consulta de disponibilidad, de gerente y empleado). Sin él, el botón del menú no aparece y, si se pide la pantalla igual, se muestra que no tiene acceso. Se crea con una migración de datos de roles, como `clientes.reactivar_cliente`. Los pasos 6, 11 y 7 usan este mismo permiso para ver y descargar el catálogo, ver los pendientes y entrar a la pestaña de las consultas (el autor dio permiso para aplicarla en la fase verde, con respaldo). |
| D-807 | **El botón del menú** (respuestas del autor, 14/11/2026). &quot;Proveedores&quot; pasa de la sección &quot;Administración&quot; (que solo ve el gerente) a la sección &quot;Operación&quot;, y aparece según el permiso (D-806), no según el rol. Va después de &quot;Pedidos&quot; (respuesta del autor). Lleva a la pantalla y se marca como activo en ella. |
| D-808 | **Nombres y cómo se verifica** (como D-440). La dirección `proveedores/`, con el nombre `proveedores:proveedores`; los parámetros `q` y `page`; los datos que la pantalla entrega a la plantilla: la página de proveedores (`proveedores`) y el total (`total_resultados`). El contador del encabezado tiene el identificador `contador-proveedores`. Lo demás se verifica sobre la página que recibe el usuario. |
| D-809 | **Flujo del alta** (CU-28; respuestas del autor, 14/11/2026; como D-441). El botón &quot;Agregar proveedor&quot; abre la ventana &quot;Agregar proveedor&quot; con los campos &quot;Nombre:&quot;, &quot;Correo electrónico:&quot;, &quot;Dirección (opcional):&quot; y &quot;Teléfono (opcional):&quot; y los botones Aceptar y Cancelar. Aceptar valida: con un error, lo muestra en su campo; si todo está bien, pide la confirmación (la ventana común de inventario): su Cancelar vuelve al formulario con los datos y su Aceptar registra. Después, la pantalla se recarga y el mensaje aparece arriba de la lista. |
| D-810 | **Flujo de la modificación** (CU-29; respuesta del autor, 14/11/2026; como D-442). Igual al alta: la ventana &quot;Modificar proveedor&quot; con Nombre, Dirección y Teléfono precargados. El correo no se modifica (CU-29 paso 3) ni se muestra. |
| D-811 | **El catálogo, en el paso 4** (respuesta del autor, 14/11/2026). El campo para subir el archivo del catálogo y lo que hace se agregan al alta y a la modificación en el paso 4. |
| D-812 | **La baja controla primero los pendientes** (CU-30 paso 2 y secuencia alternativa 2; DSD de CO-35; respuesta del autor, 14/11/2026). El botón de dar de baja controla antes los pedidos y las consultas pendientes (D-774): si hay alguno, la ventana de aviso muestra el mensaje del modelo (&quot;El proveedor tiene pedidos o consultas de disponibilidad pendientes: …&quot;) y no pide la confirmación. |
| D-813 | **La confirmación de la baja, con la contraseña** (CU-30 pasos 3 y 4, excepción 4; CO-36; respuestas del autor, 14/11/2026; como D-660 y D-661). La ventana común con la pregunta, el aviso &quot;El proveedor dejará de estar disponible para consultas de disponibilidad y pedidos, y sus catálogos dejarán de procesarse.&quot; (la postcondición de CU-30), el campo &quot;Confirmar contraseña&quot; y los botones Aceptar y Cancelar (Cancelar solo la cierra). La contraseña es la del usuario que hace la baja y la controla un formulario: incorrecta, La contraseña es incorrecta.; vacía, La contraseña es obligatoria.; en los dos casos vuelve la confirmación y no se da de baja nada. Sin límite de intentos; un intento fallido no se anuncia. Al aceptar, el modelo vuelve a controlar los pendientes: uno creado mientras tanto se informa en la ventana, sin dar de baja. |
| D-814 | **Textos de las confirmaciones** (respuesta del autor, 14/11/2026; como D-444). ¿Está seguro de que quiere dar de alta / modificar / dar de baja al proveedor Distribuidora Pérez S.R.L. (ventas@perez.com.ar)? El correo identifica al proveedor, como el DNI al cliente. En la modificación se lo nombra con su nombre actual. |
| D-815 | **Mensajes después de aceptar** (respuesta del autor, 14/11/2026; como D-445). Éxito: Proveedor &quot;Distribuidora Pérez S.R.L.&quot; registrado con éxito. / modificado con éxito. (con el nombre nuevo) / dado de baja con éxito. Falla inesperada: No se pudo registrar el proveedor. / No se pudo modificar el proveedor. / No se pudo dar de baja el proveedor. |
| D-816 | **Anuncio de las operaciones** (RNF-10; respuesta del autor, 14/11/2026; como D-447). &quot;Alta de proveedor&quot;, &quot;Modificación de proveedor&quot; y &quot;Baja de proveedor&quot;, con el nombre del proveedor como detalle (en la modificación, el nuevo). Una falla inesperada también se anuncia, como falla. |
| D-817 | **Permisos de las operaciones** (CU-28 a CU-30; RF-20; respuestas del autor, 14/11/2026). `proveedores.alta_proveedor` (&quot;Permite registrar un proveedor en el sistema.&quot;), `proveedores.modificar_proveedor` (&quot;Permite modificar los datos de un proveedor.&quot;) y `proveedores.baja_proveedor` (&quot;Permite dar de baja un proveedor.&quot;). Por defecto los tiene solo el rol Gerente (los actores de los CU), no el Empleado. Cada botón se muestra solo con su permiso, y un pedido sin el permiso informa que no tiene acceso, sin hacer nada. Se crean con una migración de datos de roles (`0006_permisos_de_proveedores`; el autor dio permiso para aplicarla en la fase verde, con respaldo). Cambian las pruebas de roles y usuarios que fijan los permisos (son 36; el Empleado sigue con 32): se actualiza lo esperado de CP-1032, CP-1033, CP-1061, CP-1067 y CP-1126, y CP-1484 prueba la migración. |
| D-818 | **Un proveedor inactivo no se opera** (respuesta del autor, 14/11/2026; como D-452). Un proveedor dado de baja no tiene los botones de modificar ni de dar de baja; no hay un caso de uso para reactivarlo. |
| D-819 | **El proveedor se identifica por su id** (respuesta del autor, 14/11/2026; como D-449). Uno que no existe se informa con El proveedor no existe.; uno dado de baja, con el mensaje del modelo, El proveedor ya está dado de baja. Se controla al abrir cada ventana y en cada paso. |
| D-820 | **Formularios y nombres** (pautas del autor; como D-450 y D-451). Los formularios del alta y de la modificación aplican las reglas del modelo, con sus mensajes. Los datos que viajan ocultos hasta Aceptar son los validados; Cancelar y Aceptar vuelven a validar, y los datos que el formulario no tiene se ignoran (el correo en la modificación, la baja). Los datos se envían con los nombres del modelo relacional: `nombre_proveedor`, `correo_proveedor`, `direccion_proveedor` y `telefono_proveedor`; la contraseña de la baja, en `password`. Direcciones: `proveedores:agregar_proveedor`, `confirmar_agregar_proveedor`, `volver_agregar_proveedor` y `aplicar_agregar_proveedor`; `editar_proveedor`, `confirmar_editar_proveedor`, `volver_editar_proveedor` y `aplicar_editar_proveedor` (con el id); `baja_proveedor` y `aplicar_baja_proveedor` (con el id). Al formulario se lo entrega a la plantilla como `form`. |
| D-821 | **Sin correos al proveedor** (CU-28 a CU-30; respuesta del autor, 14/11/2026). Ninguna de las tres operaciones le envía un correo al proveedor. |
| D-822 | **Cómo se prueba** (como D-453 y D-665). Las operaciones las hace el gerente; el empleado (sin los tres permisos) prueba lo que no puede hacer. Los pedidos pendientes son del módulo de pedidos: se simula su punto de contacto (D-775). La falla inesperada se simula haciendo fallar el guardado en la base. |
| D-823 | **Los botones del paso 2 pasan a depender de sus permisos** (D-803, D-817). &quot;Agregar proveedor&quot;, modificar y dar de baja ya no se verifican en CP-1445 y CP-1446 (que entran como empleado): se verifican en CP-1458, según los permisos y el estado. &quot;Consulta de disponibilidad&quot;, &quot;Ver catálogo&quot; y &quot;Ver pedidos pendientes&quot; siguen en CP-1445 y CP-1446, hasta sus pasos. |
| D-824 | **El rechazo del modelo al aceptar el alta, sin prueba de pantalla** (cierre de la mutación 3; respuesta del autor, 14/11/2026). Si `Proveedor.crear` rechaza el alta al guardar (dos altas simultáneas del mismo correo, que pasan las dos el formulario), la ventana vuelve al formulario con el error. Desde la pantalla ese rechazo no se puede provocar sin simular una pieza propia del módulo: la carrera está probada en el modelo (CP-1398) y lo que hace la ventana queda sin prueba de pantalla (mutante A23), como el mismo camino del alta de clientes. |
| D-858 | **Los botones de la búsqueda no cambian la dirección** (problema encontrado por el autor al probar el alta, 14/11/2026; opción a). El formulario de la búsqueda lleva la búsqueda a la dirección (`hx-push-url=&quot;true&quot;`), y lo que está adentro lo hereda: al abrir la ventana del alta, la dirección pasaba a /proveedores/agregar/ y la recarga después de confirmar mostraba la ventana como página suelta, sin estilos (el proveedor se registraba igual). El botón &quot;Agregar proveedor&quot; lleva `hx-push-url=&quot;false&quot;`, como los de alta de descuentos (D-859 del documento de pantallas de descuentos). Regla para los botones que se agreguen en el formulario (el primero, &quot;Consulta de disponibilidad&quot;, en el paso 7): todo elemento que hace un pedido dentro del formulario lleva `hx-push-url=&quot;false&quot;`; CP-1535 lo verifica. |
| D-860 | **La ventana del catálogo** (CU-36; CO-42 y su DSD; RF-10; respuestas del autor, 14/11/2026). El botón &quot;Ver catálogo&quot; de cada fila abre una ventana, como &quot;Ver productos&quot; de ventas, con el nombre del proveedor; el archivo más reciente con su fecha y hora (&quot;Catálogo: lista_perez.xlsx, subido el 10/11/2026 a las 09:00&quot;); la cantidad de productos (&quot;3 productos&quot;, &quot;1 producto&quot;); la lista con el código, el nombre (&quot;—&quot; si no tiene) y el precio de compra con el formato del sistema ($ 1.234,56), ordenada por código; y los botones &quot;Descargar&quot; y &quot;Cerrar&quot;. Abrirla no cambia la dirección (D-858). Direcciones: `proveedores:ver_catalogo` (/proveedores/&lt;id&gt;/catalogo/) y `proveedores:descargar_catalogo` (/proveedores/&lt;id&gt;/catalogo/descargar/). |
| D-861 | **Un proveedor sin catálogo** (CU-36 precondición; respuesta del autor, 14/11/2026, opción a). El botón se ve siempre; la ventana dice &quot;El proveedor todavía no tiene un catálogo.&quot;, sin la lista ni &quot;Descargar&quot;, solo con &quot;Cerrar&quot;. |
| D-862 | **Un proveedor dado de baja** (respuesta del autor, 14/11/2026). Su catálogo se puede ver y descargar igual: es una consulta, y la baja conserva sus datos. |
| D-863 | **El proveedor que no existe y el permiso** (DSD de CO-42; D-806; respuestas del autor, 14/11/2026). La ventana informa &quot;El proveedor no existe.&quot; o, sin el permiso de ver los proveedores, &quot;No tiene acceso a los proveedores.&quot;. Sin sesión, se pide iniciarla. |
| D-864 | **La descarga** (RF-10; respuesta del autor, 14/11/2026). &quot;Descargar&quot; baja el archivo más reciente con su nombre original; el sistema controla el permiso antes de entregarlo (los archivos no son públicos), y sin el permiso muestra la página de que no tiene acceso. Los archivos anteriores no se descargan: quedan para la trazabilidad. Sin catálogo, con un proveedor que no existe o si el archivo ya no está en el disco, la página de &quot;no existe&quot; del sistema. |
| D-865 | **Catálogos grandes** (RNF-12; respuesta del autor, 14/11/2026). La lista va completa en la ventana, con barra de desplazamiento, sin páginas ni buscador. Un catálogo de 1000 productos se muestra en menos de 5 segundos (RNF-12, operaciones básicas). |
| D-866 | **Sin marcar el inventario** (respuesta del autor, 14/11/2026). La lista no marca si cada código existe en el inventario: CU-36 no lo pide; esa relación la usa el gráfico de precios (paso 12). |
| D-867 | **No se anuncian** (respuesta del autor, 14/11/2026). Ver y descargar el catálogo son consultas: no se anuncian, como &quot;Ver productos&quot; de ventas. |
| D-868 | **Las pruebas agregadas por la mutación 8** (respuestas del autor, 14/11/2026). La mutación del paso 6 dejó 3 mutantes sin detectar; se ajustan tres casos: CP-1539 carga un producto nuevo con un código anterior a uno que ya estaba (la lista va por código, no por el orden en que se guardó), CP-1544 paso 2 pide la descarga de López con Pérez y su catálogo (no se entrega el archivo de otro proveedor) y CP-1543 paso 3 carga otro archivo con el mismo nombre (se descarga con el nombre original, no con el que se guardó). |
| D-870 | **La pestaña del gráfico y su acceso** (CU-38 paso 1; RF-11; respuestas del autor, 15/11/2026). &quot;Gráfico precios&quot; es una pantalla propia, /proveedores/grafico/ (`proveedores:grafico`), con el encabezado y las pestañas del módulo (las tres pestañas, compartidas por las pantallas). Se entra con el permiso de ver los proveedores (Gerente y Empleado); su descripción agrega &quot;y a la pestaña del gráfico de precios&quot; (migración `roles.0007`; cambio a RF-20). Sin el permiso, la página de que no tiene acceso; sin sesión, se pide iniciarla. Con este paso, la pestaña lleva a su pantalla (CP-1444 pasa). |
| D-871 | **La búsqueda** (CU-38 pasos 2 y 3; CO-44; respuestas del autor, 15/11/2026). La caja &quot;Buscar producto&quot; y el criterio Nombre / Código (Nombre, de entrada). A medida que se escribe, hasta 10 recomendaciones: productos empaquetados activos (los fraccionados no tienen precio de compra) cuyo nombre o código, según el criterio, contenga el texto, sin distinguir mayúsculas, ordenados por ese dato; cada una con su nombre y su código (&quot;Martillo carpintero · MAR001&quot;). Sin texto, nada; sin coincidencias, &quot;No se encontraron productos.&quot;. (La presentación cambia con D-883.) Un criterio que no se puede validar es el nombre. Elegir una recomendación muestra su gráfico y deja el producto en la dirección. |
| D-872 | **El gráfico** (CU-39 pasos 2 a 5; RF-11; imagen del autor; respuestas del autor, 15/11/2026). Arriba, &quot;Viendo: Martillo carpintero · MAR001&quot;, la mejor oferta (&quot;Mejor oferta: Proveedor 3 · $ 705,31&quot;) y la peor (&quot;Peor oferta: Proveedor 2 · $ 2.900,00&quot;); si empatan, la primera por el nombre del proveedor. Una fila por oferta (el producto, por su código exacto, en el catálogo de cada proveedor activo), ordenadas por el nombre del proveedor: el proveedor, el nombre del producto en su catálogo, la barra (el precio más alto es el 100 %), el precio y el botón &quot;Aplicar precio&quot;. |
| D-873 | **Los casos especiales del gráfico** (CU-39 secuencia alternativa 5; respuestas del autor, 15/11/2026). Con una sola oferta, solo &quot;Única oferta: …&quot;. Las ofertas con precio 0 no se muestran. Sin ofertas: &quot;El producto no está en el catálogo de ningún proveedor activo.&quot;. Un producto que no se puede comparar (no existe, es un fraccionado o está dado de baja): &quot;El producto no existe.&quot;. |
| D-874 | **La confirmación** (CU-40 pasos 1 y 2; CO-45; respuestas del autor, 15/11/2026). &quot;Aplicar precio&quot; abre la confirmación: &quot;¿Está seguro de que quiere aplicar el precio de compra de Proveedor 3 a Martillo carpintero (MAR001)?&quot;, el precio de compra actual y el nuevo, el precio de venta nuevo (con la fórmula vigente) y, si tiene fraccionado, el suyo; y la casilla, desmarcada, &quot;Modificar también el nombre del producto&quot;, con el nombre actual y el del catálogo. &quot;Cancelar&quot; cierra sin cambiar nada (secuencia alternativa 3). |
| D-875 | **Los avisos en lugar de la casilla** (respuestas del autor, 15/11/2026). Si el nombre del catálogo es igual al del producto: &quot;El nombre del producto ya es igual al del catálogo&quot;; si está vacío (o tiene solo espacios): &quot;El nombre del producto en el catálogo está vacío&quot;; si supera los 89 caracteres (el máximo del nombre de un empaquetado, para que el de su fraccionado no pase de 100): &quot;El nombre del producto en el catálogo supera los 89 caracteres.&quot;. Una casilla marcada a mano en esos casos se ignora: se aplica solo el precio. |
| D-876 | **Qué viaja en la confirmación** (pautas de seguridad; respuesta del autor, 15/11/2026). Viajan ocultos solo la oferta (el item del catálogo), el producto y el precio que se le mostró al usuario, para comparar; el precio y el nombre que se aplican los lee el servidor del catálogo. Si al confirmar o al aceptar la oferta ya no sirve (es de otro producto, el proveedor está dado de baja, está a 0, ya no está en el catálogo o cambió de precio): &quot;La oferta cambió: vuelva a consultar el gráfico.&quot;; si el producto no existe: &quot;El producto no existe.&quot;; si se dio de baja: &quot;El producto está dado de baja.&quot;. En esos casos no se aplica nada. |
| D-877 | **Aplicar** (CU-40 pasos 3 a 5; CO-46; respuestas del autor, 15/11/2026). Al aceptar se aplica el precio (y el nombre, si se marcó la casilla), se anuncia &quot;Aplicación de precio de compra&quot; con el detalle &quot;Martillo carpintero (MAR001): $ 1.000,00 → $ 705,31, de Proveedor 3&quot; (con el nombre: &quot;…; el nombre pasa a …&quot;) y se recarga el gráfico del mismo producto, con &quot;Precio de compra de Martillo carpintero actualizado con éxito.&quot; (con el nombre: &quot;Precio de compra y nombre de … actualizados con éxito.&quot;). Si el precio de venta superara el máximo, se informa el error del inventario sin aplicar nada; una falla inesperada se anuncia como no realizada y la pantalla muestra &quot;No se pudo aplicar el precio de compra.&quot;. |
| D-878 | **El permiso para aplicar** (CU-40 actores; respuesta del autor, 15/11/2026, opción a). Aplicar un precio pide el permiso de modificar productos (`inventario.modificar_producto`, del Gerente y del Empleado). Sin él se usa el gráfico, pero el botón &quot;Aplicar precio&quot; no aparece, y la confirmación y aplicar informan &quot;No tiene acceso para modificar productos.&quot;. |
| D-880 | **Las pruebas y los cambios al TF** (respuestas del autor, 15/11/2026). El método de inventario (D-879) se prueba en el documento del modelo de inventario (CP-1548 a CP-1552); la migración de la descripción, en el de roles (CP-1553, y CP-1032 con la descripción nueva); la pantalla, en este documento (CP-1554 a CP-1578). Los cambios al TF (RF-20, CU-38, CU-39, CU-40, CO-44 a CO-46 y su DSD) están en `Cambios_pendientes_documentacion3.md`, sección 1.7. |
| D-881 | **Las pruebas agregadas por la mutación 10** (respuestas del autor, 15/11/2026). La mutación del paso 12 dejó 2 mutantes sin detectar; se agregan dos pasos: CP-1555 paso 4 (con el permiso de modificar productos pero sin el de ver los proveedores, la confirmación y aplicar informan &quot;No tiene acceso a los proveedores.&quot;) y CP-1576 paso 2 (la confirmación de un producto dado de baja informa &quot;El producto está dado de baja.&quot;: al aceptar, el inventario también lo rechaza, pero en la confirmación lo controla solo el formulario). |
| D-883 | **Las recomendaciones, como lista desplegable** (pedido del autor, 15/11/2026; cambia la presentación de D-871). La búsqueda se ve y funciona como el buscador de productos del alta de descuentos por plazo: las recomendaciones aparecen en una lista desplegable debajo del buscador, cada una como &quot;Martillo carpintero – MAR001&quot;; con el buscador vacío (o solo con espacios), &quot;Escriba el nombre o el código del producto.&quot;; sin coincidencias, &quot;No se encontraron productos que coincidan con la búsqueda.&quot;. La lista se cierra al elegir un producto o al hacer clic fuera. Se mantiene el criterio (Nombre / Código, CU-38) y hasta 10 recomendaciones (D-871). |
| D-884 | **El recuadro del gráfico** (pedido del autor, 15/11/2026). El gráfico va dentro de un recuadro, como el panel de la búsqueda: adentro, &quot;Viendo: …&quot;, la mejor y la peor oferta y las filas, o los avisos. El recuadro se ve aunque no se haya elegido un producto, y entonces dice &quot;Seleccione un producto para empezar a comparar precios&quot;. |
| D-885 | **La pestaña de las consultas** (CU-32; imagen del autor; respuestas del autor 143 y 148, 15/11/2026). &quot;Consultas de disponibilidad&quot; es una pantalla propia, /proveedores/consultas/ (`proveedores:consultas`), con el encabezado y las pestañas del módulo; con este paso, la pestaña lleva a su pantalla (CP-1443 pasa). Se entra con el permiso de ver los proveedores (D-806); sin él, la página de que no tiene acceso; sin sesión, se pide iniciarla. La tabla, como en la imagen: Código, Fecha y hora (la de creación, dd/mm/aaaa hh:mm), Proveedores (el botón &quot;Ver proveedores&quot;), Estado (Pendiente, Finalizada o Errónea) y Respuesta (&quot;Ver&quot; si está finalizada; &quot;—&quot; si está pendiente o errónea). Todas las consultas, manuales y automáticas, de la más nueva a la más vieja; 15 por página. El total de resultados (de todas las páginas) en el encabezado, como en las otras pantallas (respuesta del autor): &quot;N consultas&quot; o &quot;1 consulta&quot;; al buscar o filtrar se reemplaza junto con la tabla. Sin consultas: &quot;No hay consultas registradas.&quot;; sin resultados: &quot;No se encontraron consultas que coincidan con la búsqueda.&quot;. Los botones &quot;Ver proveedores&quot; y &quot;Ver&quot; se ven, pero todavía no hacen nada: son del paso 11 (CU-37). Ver y buscar no se anuncian. |
| D-886 | **La búsqueda y el filtro** (respuestas del autor 148 y 168, 15/11/2026). La caja &quot;Buscar consulta&quot; busca solo por el código de la consulta: las que lo contienen, sin distinguir mayúsculas, sin los espacios de los extremos; sin texto, no restringe. El filtro &quot;Estado: todos&quot;, Pendiente, Finalizada y Errónea. Los dos se combinan, llegan en la dirección (`q` y `estado`) y los controla `FiltroConsultasForm`: un valor que no se puede validar (por ejemplo, con un carácter nulo) o un estado desconocido no restringen, sin error. Al buscar o filtrar se devuelve solo la tabla; los enlaces de las páginas llevan lo validado. |
| D-887 | **Los nombres** (respuestas del autor 156 y 157, 15/11/2026). Las vistas, en `views/consultas.py`. Los formularios: `FiltroConsultasForm` (la lista), `ProveedoresConsultaForm` (los proveedores elegidos), `AgregarProductoConsultaForm` (agregar un producto desde las sugerencias) y `ConsultaForm` (los proveedores, los productos con sus cantidades y el mensaje). Las plantillas: `consultas.html` y, en `partials/`, `_tabla_consultas.html`, `_modal_proveedores_consulta.html`, `_modal_productos_consulta.html`, `_lista_productos_consulta.html`, `_sugerencias_consulta.html` y `_modal_confirmar_consulta.html`. Las direcciones: `consultas/` (`consultas`), `consultas/nueva/` (`nueva_consulta`), `consultas/nueva/productos/` (`productos_consulta`), `consultas/nueva/buscar/` (`buscar_producto_consulta`), `consultas/nueva/agregar/` (`agregar_producto_consulta`), `consultas/nueva/confirmar/` (`confirmar_consulta`), `consultas/nueva/volver/` (`volver_consulta`) y `consultas/nueva/aplicar/` (`aplicar_consulta`). Los datos que envían las ventanas: `proveedores` (uno por proveedor elegido), `productos` y `cantidades` (uno por fila, en el orden de la lista), `mensaje`, `busqueda` (las sugerencias) y `cod_producto` (el producto elegido). La pantalla entrega a la plantilla la página de consultas (`consultas`) y el total (`total_resultados`); el contador del encabezado tiene el identificador `contador-consultas`. La operación es `Consulta.consultar(usuario, proveedores, productos, mensaje)` (D-894); la tarea, `enviar_correos_de_consulta(id_consulta)`, y el aviso, `avisar_correos_no_enviados(consulta, proveedores)`, en `tasks.py` (D-895, D-896). |
| D-888 | **El permiso de realizar consultas** (CU-32 actores; RF-20; respuestas del autor 142 y 151, 15/11/2026, opción b). `proveedores.realizar_consulta`, con la descripción &quot;Permite realizar consultas de disponibilidad a los proveedores.&quot;; por defecto, solo el Gerente (migración de datos `roles.0008`, como `proveedores.alta_proveedor`). El botón &quot;Consulta de disponibilidad&quot; está solo en la pestaña de proveedores y aparece solo con el permiso; abre la ventana en el contenedor de las ventanas sin cambiar la dirección (`hx-push-url=&quot;false&quot;`, D-858). Cada vista del flujo lo controla en el servidor: sin él, &quot;No tiene acceso para realizar consultas de disponibilidad.&quot; y no se registra nada. Con el permiso nuevo cambian lo esperado de CP-1032, CP-1033, CP-1061, CP-1067 y CP-1126 (37 permisos; el Empleado no lo tiene) y de CP-1445 (el botón depende del permiso). |
| D-889 | **La ventana de los proveedores** (CU-32 pasos 1 a 4; CO-37 a CO-39; imagen del autor; respuestas del autor 134 y 167, 15/11/2026). &quot;Consulta de disponibilidad – Seleccione los proveedores a consultar&quot;. A la izquierda, &quot;Proveedores&quot;: una casilla por proveedor activo, con su nombre, ordenados por nombre; a la derecha, &quot;Seleccionados&quot;: al marcar una casilla el proveedor aparece ahí y al desmarcarla sale (en el navegador; la flecha es solo visual). Sin proveedores activos: &quot;No hay proveedores activos.&quot;. &quot;Aceptar&quot; valida (`ProveedoresConsultaForm`): sin ninguno, &quot;Debe seleccionar al menos un proveedor.&quot;; un proveedor que no existe o está dado de baja, &quot;El proveedor no existe.&quot;; en los dos casos, la misma ventana con el error arriba y lo que sirve, marcado. Si está bien, abre la ventana de los productos, con los proveedores ocultos, ordenados por nombre. &quot;Cancelar&quot; cierra sin registrar nada (CU-32 secuencia alternativa 5). |
| D-890 | **El buscador y la lista de productos** (CU-32 paso 6; CO-40; imagen del autor; respuestas del autor 135, 136, 160 y 161, 15/11/2026). &quot;Seleccione los productos de la consulta y sus cantidades&quot;. El buscador funciona como el del alta de descuentos por plazo, en sus propios archivos: a medida que se escribe, una lista desplegable con hasta 10 productos empaquetados activos (no fraccionados, no dados de baja) cuyo nombre o código contiene el texto, sin distinguir mayúsculas, ordenados por nombre, cada uno como &quot;Martillo carpintero – MAR001&quot;; con el buscador vacío, &quot;Escriba el nombre o el código del producto.&quot;; sin coincidencias, &quot;No se encontraron productos que coincidan con la búsqueda.&quot;. Al elegir uno, se agrega al final de la lista (una tabla: Nombre, Código, Cant. y el botón para quitarlo, &quot;Quitar &lt;nombre&gt; de la lista&quot;), con la cantidad en 1, y las cantidades ya escritas se conservan; si ya estaba, &quot;El producto ya está en la lista.&quot;; si no existe, está dado de baja o es un fraccionado, &quot;El producto no existe.&quot;; en esos casos la lista queda como estaba. Sin productos: &quot;Todavía no se agregó ningún producto.&quot;. Quitar un producto es solo de la pantalla. Ninguna fila se resalta. El campo de la cantidad es numérico, de 1 a 100.000, de a 1. |
| D-891 | **Los datos de la consulta** (CU-32 pasos 5 y 6; DSD de CO-40 y CO-41; respuestas del autor 131, 136, 152 y 162, 15/11/2026). &quot;Aceptar&quot; valida (`ConsultaForm`). Sin productos: &quot;Debe seleccionar al menos un producto.&quot;. Cada cantidad, en su fila: vacía, &quot;La cantidad es obligatoria.&quot;; menor que 1, &quot;La cantidad debe ser al menos 1.&quot;; con decimales o que no es un número, &quot;La cantidad debe ser un número entero.&quot;; más de 100.000, &quot;La cantidad no puede superar 100.000.&quot; (1 y 100.000 se aceptan). El mensaje, debajo de la tabla, hasta 200 caracteres, con su contador: sin los espacios de los extremos; vacío o solo con espacios, &quot;El mensaje es obligatorio.&quot;; más largo, &quot;El mensaje no puede superar los 200 caracteres.&quot;. Con errores, la misma ventana conserva los proveedores, la lista, las cantidades escritas y el mensaje. &quot;Cancelar&quot; cierra todo sin registrar nada (secuencia alternativa 5). |
| D-892 | **La confirmación** (respuestas del autor 132, 133 y 145, 15/11/2026). Con los datos válidos, &quot;¿Está seguro de que quiere realizar la consulta de disponibilidad?&quot;, con los proveedores (por nombre), los productos (&quot;Martillo carpintero – MAR001: 20&quot;, en el orden de la lista) y el mensaje. Viajan ocultos los proveedores, los productos, las cantidades y el mensaje, validados. &quot;Confirmar&quot; registra la consulta (D-894); &quot;Cancelar&quot; vuelve a la ventana de los productos con todo lo cargado. Confirmar todavía no registra ni anuncia nada. |
| D-893 | **Proveedores y productos que dejan de servir** (pautas de seguridad; respuestas del autor 147 y 163, 15/11/2026). Lo que viaja oculto se vuelve a validar en cada paso. Si un proveedor elegido ya no existe o se dio de baja, agregar un producto, aceptar, volver y confirmar muestran la ventana de aviso &quot;El proveedor no existe.&quot;, que solo se cierra (al agregar, el aviso reemplaza la ventana, no la lista); no se registra nada. Si un producto de la lista se dio de baja, no existe o es un fraccionado, se vuelve a la ventana de los productos con &quot;El producto no existe.&quot; arriba y sin esa fila (al agregar, el producto elegido se agrega igual); no se registra nada. |
| D-894 | **El registro de la consulta** (CU-32 paso 7; CO-37 a CO-41; respuestas del autor 146, 147, 149, 153, 158, 164, 165, 170, 177 y 178, 15/11/2026). `Consulta.consultar(usuario, proveedores, productos, mensaje)` registra todo en una transacción corta: bloquea los productos (las ventas y la baja de un producto esperan; y la consulta espera a una baja en curso) y vuelve a verificar que los proveedores estén activos y los productos sean empaquetados activos (si no, &quot;El proveedor no existe.&quot; o &quot;El producto no existe.&quot;, sin registrar nada). Crea la consulta con el código siguiente al más alto (CON-00000001), el usuario, manual, la fecha y hora actual, el vencimiento a las 48 horas, el mensaje y el estado Pendiente; una respuesta por proveedor, pendiente, sin precio ni fecha, no enviada, con la huella de un código al azar que nunca se envía (D-895); y en cada respuesta, un item por producto con su cantidad, sin precios ni disponibilidad. Al terminar de guardar, lanza la tarea de los correos. La vista lo ejecuta con `ejecutar_operacion`: se anuncia &quot;Consulta de disponibilidad&quot; con el detalle &quot;CON-00000001 a 2 proveedores, 2 productos&quot; (&quot;1 proveedor&quot;, &quot;1 producto&quot;), y lleva a la pantalla de consultas con &quot;Consulta CON-00000001 realizada con éxito. Los correos a los proveedores se están enviando.&quot;. Una falla inesperada se anuncia como no realizada, no registra nada y lleva a la pantalla de consultas con &quot;No se pudo realizar la consulta de disponibilidad.&quot;. Reemplaza la respuesta 140 (no registrar si fallan todos los correos): ver D-896. |
| D-895 | **Los correos a los proveedores, en segundo plano** (CU-32 paso 7; respuestas del autor 138, 150, 154, 170, 175 y 176, 15/11/2026). La tarea `enviar_correos_de_consulta` manda un correo a cada proveedor de la consulta, por una sola conexión al servidor de correo. Para cada uno genera el código del enlace (al azar, `secrets.token_urlsafe(32)`), guarda su huella en la respuesta (reemplaza la del registro) y manda el correo; si sale, marca la respuesta como enviada. El código no pasa por Redis ni aparece en la página, en los anuncios ni en el registro del servidor. El correo: asunto &quot;Consulta de disponibilidad CON-00000001&quot;; &quot;Hola &lt;proveedor&gt;:&quot;, el mensaje, &quot;Productos consultados:&quot; con una línea por producto (&quot;- Martillo carpintero (MAR001): 20&quot;, en el orden de la lista), &quot;Podés responder la consulta desde este enlace, de uso único y válido hasta el 17/11/2026 a las 10:30:&quot;, el enlace (la dirección del sistema + /proveedores/responder/&lt;código&gt;/, como el de la reserva de clientes) y &quot;-Gama&quot;. La página del enlace es del paso 8. |
| D-896 | **Los correos que fallan** (CU-32 excepción 7; D-785; respuestas del autor 170 a 172 y 176, 15/11/2026). Si el correo a un proveedor falla, su respuesta queda como no enviada (no cuenta como pendiente de respuesta, D-785) y la consulta sigue pendiente; al terminar, `avisar_correos_no_enviados` avisa al gerente con una notificación del sistema solo para él (&quot;Correos de consulta no enviados&quot;, &quot;No se pudo enviar el correo de la consulta CON-00000001 a: López Herramientas.&quot;) y un correo (asunto &quot;Correos no enviados: CON-00000001&quot;, el mismo texto y &quot;-Gama&quot;). Si no sale ninguno (también si no se puede conectar al servidor de correo), la consulta pasa a Errónea y el aviso dice &quot;No se pudo enviar el correo a ningún proveedor: la consulta CON-00000001 pasó a errónea.&quot;. No se reintenta. Si el correo al gerente también falla, o no hay un gerente activo, la tarea termina igual (queda la notificación). El usuario ya vio el mensaje de éxito: los fallos los ve el gerente. |
| D-898 | **La consulta pendiente y la baja de un producto** (DEP-02; CU-03 paso 4; respuestas del autor 144 y 166, 15/11/2026). `producto_en_consulta_pendiente` deja de ser provisoria: un producto empaquetado está en una consulta pendiente si es un item de alguna consulta con estado Pendiente (una vencida cuenta hasta que el paso 9 la pase a Finalizada). Una consulta finalizada o errónea no impide la baja. Con esto se quita la omisión de CP-107 (inventario), que arma su consulta con `Consulta.consultar`; CP-110 y CP-232 siguen omitidas hasta el paso 10. |
| D-900 | **Un producto repetido en lo enviado** (mutación 12; respuesta del autor 188, 15/11/2026). Si la lista enviada trae el mismo producto más de una vez (solo con datos alterados: la ventana no deja agregar un repetido), se cuenta una vez, con la primera cantidad: la confirmación lo muestra una vez y la consulta se registra con un solo item del producto en cada respuesta. Lo prueba CP-1622, agregado porque la mutación 12 dejó vivo el mutante que lo contaba dos veces. |
| D-899 | **Las pruebas y los cambios al TF** (respuesta del autor 169, 15/11/2026). La pantalla, en `test_vistas_consultas.py` (CP-1580 a CP-1589); el flujo, el registro, los correos y DEP-02, en `test_vistas_consulta_manual.py` (CP-1590 a CP-1620 y CP-1622, D-900); la migración del permiso, en el documento de roles (CP-1621); el estado y la cantidad máxima, en el del modelo (CP-1418, CP-1428); CP-107, en el de inventario. Los cambios al TF están en la sección 5 y en `Cambios_pendientes_documentacion3.md`, sección 1.7. |
| D-901 | **El botón &quot;Procesar correos&quot;** (pedido del autor para las exposiciones, 15/11/2026; respuestas 190, 193 y 194). En la pestaña de proveedores, debajo de &quot;Consulta de disponibilidad&quot;, con el mismo ancho y el estilo secundario. Aparece solo con el permiso de modificar proveedores (`proveedores.modificar_proveedor`, del Gerente), porque cargar un catálogo es modificar al proveedor. Revisa la casilla de los catálogos en el momento, como el comando `revisar_catalogos` (D-856): solo procesa los correos recibidos, por si un proveedor mandó un catálogo, sin esperar a la tarea programada de cada 5 minutos. Sin confirmación; mientras trabaja se ve la pantalla de carga. Es un POST a `proveedores/catalogos/procesar/` (`proveedores:procesar_correos`), con `hx-push-url=&quot;false&quot;` (D-858); la vista va en `views/proveedores.py`. |
| D-902 | **El resultado** (respuestas 191 y 192, 15/11/2026). La pantalla se recarga con un mensaje: si se revisó la casilla, en verde, como una operación realizada, &quot;Se revisaron 2 correos.&quot; (&quot;Se revisó 1 correo.&quot;, &quot;Se revisaron 0 correos.&quot;); si no (no está configurada, hay otra revisión en curso o no se pudo conectar), con el estilo de error, &quot;No se revisó la casilla: no está configurada, hay otra revisión en curso o no se pudo conectar.&quot;. El botón no se anuncia (tampoco la revisión programada); los catálogos procesados y los rechazados se anuncian y se le avisan al gerente como siempre (D-849 a D-853). Sin el permiso, &quot;No tiene acceso para modificar proveedores.&quot;, sin revisar nada. En el servidor usa la misma configuración de la casilla (`CATALOGOS_IMAP_*`) y el mismo bloqueo, que está en Redis: si justo corre la revisión programada, informa que hay otra en curso y no procesa nada dos veces (respuesta 195). |
| D-903 | **El estilo de la ventana de alta y modificación** (imagen del autor, 15/11/2026; respuesta 189: solo cómo se ve, sin cambiar los textos). La ventana es más ancha; las etiquetas, en una columna de ancho fijo, con cada campo al lado ocupando el resto; el catálogo, con la etiqueta arriba y el recuadro debajo, a todo el ancho; debajo, la línea del catálogo actual, con un ícono de archivo y el nombre resaltado. Es solo de estilos (CSS y la estructura de la plantilla): no tiene pruebas automáticas; los textos siguen siendo los de CP-1505. Lo verifica el autor en el navegador. |
| D-904 | **Las pruebas** (15/11/2026). El botón se prueba en `test_buzon.py` (sección 26), que tiene la casilla simulada de los catálogos por correo: CP-1623 a CP-1627. |
| D-907 | **El recorrido completo de un catálogo** (pedido del autor, 16/11/2026: cada función con un caso de su flujo completo, como si se hubiera escrito en la fase roja del módulo; respuestas 199, 201 y 202). Un caso recorre, por las pantallas reales y en orden: el gerente da de alta a dos proveedores sin catálogo (CU-28); los dos mandan su catálogo por correo a la casilla de los catálogos; la revisión programada se ejecuta como la ejecuta Celery (la tarea `revisar_catalogos_por_correo`, no el botón &quot;Procesar correos&quot;) y procesa los dos catálogos (CU-27); en la pestaña del gráfico se busca el producto, se ve la oferta de cada proveedor (CU-38, CU-39) y se aplica el precio de la mejor, con su confirmación (CU-40); el inventario queda con ese precio de compra. Solo se preparan de antemano el gerente y el producto del inventario; la casilla es un servicio externo y se simula como en la sección 16 (D-855). Verifica solo el funcionamiento (lo que queda registrado y lo que se ve), no los textos, que ya prueban los casos de cada etapa (respuesta 198). La prueba va en `test_vistas_grafico.py`, sección 27. |

---

## 3. Casos de prueba

### 1. Acceso y botón del menú

#### CP-1439 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1439)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pantalla pida iniciar sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-31 precondición</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Sin sesión iniciada.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de proveedores.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se redirige al inicio de sesión.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 3 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1440 — Sin el permiso de ver los proveedores

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1440)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de ver los proveedores</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un rol sin el permiso no vea la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20, RF-21; D-806</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión de un rol con los permisos del Empleado menos el de ver los proveedores. Los cuatro proveedores de prueba.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de proveedores.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla dice que no tiene acceso y no muestra ningún proveedor.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 3 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1441 — El botón del menú

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1441)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón del menú</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón Proveedores aparezca según el permiso, lleve a la pantalla, esté marcado como activo y esté en la sección Operación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-806, D-807</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por un empleado (rol Empleado, con el permiso de ver los proveedores). Otra sesión sin el permiso, y otra del gerente.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el empleado, pedir la pantalla y mirar el menú.</td></tr><tr><td>2</td><td>Con la sesión sin el permiso, mirar el menú.</td></tr><tr><td>3</td><td>Con el gerente, mirar en qué sección del menú está el botón.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el botón está, lleva a la pantalla de proveedores y está marcado como activo. Paso 2: no está. Paso 3: está en la sección Operación, antes de la sección Administración.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 3 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 2. Pestañas, barra y botones

#### CP-1442 — La pestaña Proveedores

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1442)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pestaña Proveedores</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pestaña de la pantalla esté y esté activa.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Imagen del autor; D-798</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por un empleado (rol Empleado, con el permiso de ver los proveedores). Proveedores: &quot;Bulonera Norte&quot; (bulonera@norte.com, sin dirección ni teléfono, activo), &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, 3874123456, activo), &quot;Ferretera Gómez&quot; (pedidos@gomez.com, Rivadavia 88, 3758498877, dado de baja) y &quot;Pinturas del Litoral&quot; (info@litoral.com, Belgrano 50, 543758421100123, activo).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla y mirar las pestañas (fuera del menú).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Está la pestaña &quot;Proveedores&quot;, con la dirección de la pantalla, marcada como activa.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 3 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1443 — La pestaña Consultas de disponibilidad

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1443)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pestaña Consultas de disponibilidad</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la pestaña de las consultas de disponibilidad. Falla hasta el paso 7 (D-799).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Imagen del autor; D-798, D-799</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por un empleado (rol Empleado, con el permiso de ver los proveedores). Proveedores: &quot;Bulonera Norte&quot; (bulonera@norte.com, sin dirección ni teléfono, activo), &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, 3874123456, activo), &quot;Ferretera Gómez&quot; (pedidos@gomez.com, Rivadavia 88, 3758498877, dado de baja) y &quot;Pinturas del Litoral&quot; (info@litoral.com, Belgrano 50, 543758421100123, activo).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla y mirar las pestañas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Está la pestaña &quot;Consultas de disponibilidad&quot;, con la dirección de su pantalla (`proveedores:consultas`), no activa.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 de proveedores, 15/11/2026): con el paso 7, la pestaña lleva a su pantalla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1444 — La pestaña Gráfico precios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1444)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pestaña Gráfico precios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la pestaña del gráfico de precios. Falla hasta el paso 12 (D-799).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Imagen del autor; D-798, D-799</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por un empleado (rol Empleado, con el permiso de ver los proveedores). Proveedores: &quot;Bulonera Norte&quot; (bulonera@norte.com, sin dirección ni teléfono, activo), &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, 3874123456, activo), &quot;Ferretera Gómez&quot; (pedidos@gomez.com, Rivadavia 88, 3758498877, dado de baja) y &quot;Pinturas del Litoral&quot; (info@litoral.com, Belgrano 50, 543758421100123, activo).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla y mirar las pestañas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Está la pestaña &quot;Gráfico precios&quot;, con la dirección de su pantalla (`proveedores:grafico`), no activa.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 de proveedores, 15/11/2026): con el paso 12, la pestaña lleva a su pantalla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1445 — Barra y columnas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1445)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Barra y columnas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la barra de búsqueda, las columnas y el total. (&quot;Agregar proveedor&quot; depende del permiso: CP-1458, D-823; &quot;Consulta de disponibilidad&quot;, también: CP-1589, D-888.)</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Imagen del autor; CU-31 paso 3; D-801, D-802, D-803, D-823, D-888</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por un empleado (rol Empleado, con el permiso de ver los proveedores). Proveedores: &quot;Bulonera Norte&quot; (bulonera@norte.com, sin dirección ni teléfono, activo), &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, 3874123456, activo), &quot;Ferretera Gómez&quot; (pedidos@gomez.com, Rivadavia 88, 3758498877, dado de baja) y &quot;Pinturas del Litoral&quot; (info@litoral.com, Belgrano 50, 543758421100123, activo).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La barra &quot;Buscar proveedor&quot;; las columnas Nombre, Correo, Catálogo, Pedido pendiente, Estado y Acciones, en ese orden; el total &quot;4 proveedores&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 de proveedores, 15/11/2026): el botón depende del permiso (D-888).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1446 — Los botones de cada proveedor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1446)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los botones de cada proveedor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada proveedor activo tenga los botones de su catálogo y de sus pendientes. (Modificar y dar de baja dependen del permiso: CP-1458, D-823.)</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Imagen del autor; D-803, D-823</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por un empleado (rol Empleado, con el permiso de ver los proveedores). Proveedores: &quot;Bulonera Norte&quot; (bulonera@norte.com, sin dirección ni teléfono, activo), &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, 3874123456, activo), &quot;Ferretera Gómez&quot; (pedidos@gomez.com, Rivadavia 88, 3758498877, dado de baja) y &quot;Pinturas del Litoral&quot; (info@litoral.com, Belgrano 50, 543758421100123, activo).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla y mirar la fila de cada proveedor activo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada fila tiene &quot;Ver catálogo&quot; y &quot;Ver pedidos pendientes&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 3 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 3. Lista de proveedores

#### CP-1447 — Todos, ordenados por nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1447)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Todos, ordenados por nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la lista muestre activos y dados de baja, ordenados por nombre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-31, RF-09; D-800</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por un empleado (rol Empleado, con el permiso de ver los proveedores). Proveedores: &quot;Bulonera Norte&quot; (bulonera@norte.com, sin dirección ni teléfono, activo), &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, 3874123456, activo), &quot;Ferretera Gómez&quot; (pedidos@gomez.com, Rivadavia 88, 3758498877, dado de baja) y &quot;Pinturas del Litoral&quot; (info@litoral.com, Belgrano 50, 543758421100123, activo).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Bulonera Norte, Distribuidora Pérez S.R.L., Ferretera Gómez y Pinturas del Litoral, en ese orden.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 3 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1448 — Los datos de cada proveedor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1448)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los datos de cada proveedor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los datos de cada fila, el estado y el detalle que se despliega.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-31 paso 3; D-800, D-801</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por un empleado (rol Empleado, con el permiso de ver los proveedores). Proveedores: &quot;Bulonera Norte&quot; (bulonera@norte.com, sin dirección ni teléfono, activo), &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, 3874123456, activo), &quot;Ferretera Gómez&quot; (pedidos@gomez.com, Rivadavia 88, 3758498877, dado de baja) y &quot;Pinturas del Litoral&quot; (info@litoral.com, Belgrano 50, 543758421100123, activo). En el paso 2, solo &quot;Bulonera Norte&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla y mirar las filas de Pérez y de Gómez y el detalle de cada uno.</td></tr><tr><td>2</td><td>Con solo Bulonera Norte, mirar su detalle.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la fila de Pérez empieza con su nombre y su correo y dice &quot;Activo&quot;; la de Gómez, con los suyos, y dice &quot;Inactivo&quot;. Los detalles muestran la dirección y el teléfono tal como se guardaron (Av. San Martín 1234 y 3874123456; Rivadavia 88 y 3758498877; Belgrano 50 y 543758421100123). Paso 2: el detalle muestra &quot;—&quot; en la dirección y en el teléfono.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 3 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1449 — Paginación y total

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1449)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Paginación y total</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica 15 proveedores por página y el total de todas las páginas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-31 paso 3; D-802</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por un empleado (rol Empleado, con el permiso de ver los proveedores). 16 proveedores (&quot;Proveedor A&quot; a &quot;Proveedor P&quot;).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla.</td></tr><tr><td>2</td><td>Pedir la página 2.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La primera página tiene 15 y la segunda 1, entre las dos los 16. El total es 16 y el encabezado dice &quot;16 proveedores&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 3 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1450 — Total en singular

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1450)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Total en singular</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el total con un solo resultado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-802</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por un empleado (rol Empleado, con el permiso de ver los proveedores). Proveedores: &quot;Bulonera Norte&quot; (bulonera@norte.com, sin dirección ni teléfono, activo), &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, 3874123456, activo), &quot;Ferretera Gómez&quot; (pedidos@gomez.com, Rivadavia 88, 3758498877, dado de baja) y &quot;Pinturas del Litoral&quot; (info@litoral.com, Belgrano 50, 543758421100123, activo).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;bulonera&quot; desde la pantalla.</td></tr><tr><td>2</td><td>Pedir la pantalla completa con esa búsqueda.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos: &quot;1 proveedor&quot;, no &quot;1 proveedores&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 3 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1451 — Sin resultados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1451)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin resultados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el mensaje cuando no hay resultados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-802</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por un empleado (rol Empleado, con el permiso de ver los proveedores). Proveedores: &quot;Bulonera Norte&quot; (bulonera@norte.com, sin dirección ni teléfono, activo), &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, 3874123456, activo), &quot;Ferretera Gómez&quot; (pedidos@gomez.com, Rivadavia 88, 3758498877, dado de baja) y &quot;Pinturas del Litoral&quot; (info@litoral.com, Belgrano 50, 543758421100123, activo).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;xyz&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Ningún proveedor; total 0; &quot;No se encontraron proveedores.&quot;</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 3 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 4. Búsqueda por nombre

#### CP-1452 — Buscar por nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1452)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar por nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la búsqueda por nombre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-31 pasos 1 y 2, secuencia alternativa 1; RF-09; D-804</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por un empleado (rol Empleado, con el permiso de ver los proveedores). Proveedores: &quot;Bulonera Norte&quot; (bulonera@norte.com, sin dirección ni teléfono, activo), &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, 3874123456, activo), &quot;Ferretera Gómez&quot; (pedidos@gomez.com, Rivadavia 88, 3758498877, dado de baja) y &quot;Pinturas del Litoral&quot; (info@litoral.com, Belgrano 50, 543758421100123, activo).</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;pérez&quot;.</td></tr><tr><td>2</td><td>Buscar &quot;PÉREZ&quot;.</td></tr><tr><td>3</td><td>Buscar &quot;era&quot;.</td></tr><tr><td>4</td><td>Buscar &quot;perez&quot;.</td></tr><tr><td>5</td><td>Buscar &quot;  pinturas  &quot;.</td></tr><tr><td>6</td><td>Buscar sin texto.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">1 y 2: Distribuidora Pérez S.R.L. 3: Bulonera Norte y Ferretera Gómez (contiene el texto; también el dado de baja). 4: ninguno (las tildes se distinguen). 5: Pinturas del Litoral. 6: los cuatro.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 3 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1453 — Búsqueda sin botón

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1453)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Búsqueda sin botón</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se busque al escribir, sin botón, y que la respuesta traiga solo la tabla y el total.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-31 paso 2; D-804, D-808</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por un empleado (rol Empleado, con el permiso de ver los proveedores). Proveedores: &quot;Bulonera Norte&quot; (bulonera@norte.com, sin dirección ni teléfono, activo), &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, 3874123456, activo), &quot;Ferretera Gómez&quot; (pedidos@gomez.com, Rivadavia 88, 3758498877, dado de baja) y &quot;Pinturas del Litoral&quot; (info@litoral.com, Belgrano 50, 543758421100123, activo).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla.</td></tr><tr><td>2</td><td>Buscar &quot;bulonera&quot; desde la pantalla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: está la barra de búsqueda y no hay un botón &quot;Buscar&quot;. Paso 2: la respuesta no trae el menú; trae el contador del encabezado marcado para reemplazar al de la pantalla, con &quot;1 proveedor&quot;, y la lista con Bulonera Norte.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 3 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1454 — Las consultas no se anuncian

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1454)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las consultas no se anuncian</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que ver la lista y buscar no generen notificaciones.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-804</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por un empleado (rol Empleado, con el permiso de ver los proveedores). Proveedores: &quot;Bulonera Norte&quot; (bulonera@norte.com, sin dirección ni teléfono, activo), &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, 3874123456, activo), &quot;Ferretera Gómez&quot; (pedidos@gomez.com, Rivadavia 88, 3758498877, dado de baja) y &quot;Pinturas del Litoral&quot; (info@litoral.com, Belgrano 50, 543758421100123, activo).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla.</td></tr><tr><td>2</td><td>Buscar &quot;pérez&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se anuncia ninguna operación.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 3 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 5. Datos enviados controlados con formularios

#### CP-1455 — Una búsqueda que no se puede validar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1455)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una búsqueda que no se puede validar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una búsqueda alterada no dé error y que los enlaces de las páginas lleven lo validado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-805</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por un empleado (rol Empleado, con el permiso de ver los proveedores). Proveedores: &quot;Bulonera Norte&quot; (bulonera@norte.com, sin dirección ni teléfono, activo), &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, 3874123456, activo), &quot;Ferretera Gómez&quot; (pedidos@gomez.com, Rivadavia 88, 3758498877, dado de baja) y &quot;Pinturas del Litoral&quot; (info@litoral.com, Belgrano 50, 543758421100123, activo). En el paso 2, 16 proveedores &quot;Gómez 00&quot; a &quot;Gómez 15&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;bulo&quot; + un carácter nulo + &quot;nera&quot;.</td></tr><tr><td>2</td><td>Buscar &quot;  gómez  &quot; y mirar los enlaces a la página 2.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: responde sin error y muestra los cuatro (la búsqueda no restringe). Paso 2: 15 en la página; los enlaces llevan &quot;q=gómez&quot; sin los espacios.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 3 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 6. Acceso y botones de las operaciones

#### CP-1457 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1457)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que todas las ventanas de las operaciones pidan iniciar sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 a CU-30 (precondición); D-820</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Sin sesión iniciada. El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir cada una de las diez direcciones de las operaciones, con datos válidos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada una redirige al inicio de sesión. No se registra, modifica ni da de baja nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1458 — Los botones según los permisos y el estado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1458)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los botones según los permisos y el estado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los botones de las operaciones aparezcan solo con su permiso y solo en los proveedores activos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-817, D-818, D-823</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456). El proveedor &quot;Ferretera Gómez&quot; (pedidos@gomez.com), dado de baja. Otra sesión de un empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el gerente, mirar la barra y las filas de Pérez y de Gómez.</td></tr><tr><td>2</td><td>Con el empleado, mirar la barra y la fila de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Agregar proveedor&quot; abre el alta; la fila de Pérez tiene &quot;Modificar a Distribuidora Pérez S.R.L.&quot; y &quot;Dar de baja a Distribuidora Pérez S.R.L.&quot;, que abren sus ventanas; la de Gómez no tiene ninguno de los dos. Paso 2: no hay &quot;Agregar proveedor&quot; ni los botones de modificar y dar de baja.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1459 — Sin el permiso se informa que no tiene acceso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1459)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso se informa que no tiene acceso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un pedido sin el permiso no haga nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-817</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión de un empleado. El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot;. El punto de contacto con pedidos, simulado, no devuelve pedidos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir cada una de las diez direcciones de las operaciones, con datos válidos (en la baja, con la contraseña correcta).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada una informa que no tiene acceso, sin recargar. No se registra, modifica ni da de baja nada, y no se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 7. Alta de proveedor

#### CP-1460 — El formulario del alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1460)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El formulario del alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana del alta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 2; D-809, D-820</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana del alta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Agregar proveedor&quot;, con &quot;Nombre:&quot;, &quot;Correo electrónico:&quot;, &quot;Dirección (opcional):&quot; y &quot;Teléfono (opcional):&quot;, vacíos, y Aceptar y Cancelar. El formulario tiene esos cuatro datos, en ese orden.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1461 — Aceptar pide la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1461)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar pide la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar, con datos válidos, pida la confirmación sin registrar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 3; D-809, D-814</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). Datos válidos: Distribuidora Pérez S.R.L., ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con los datos válidos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La confirmación: ¿Está seguro de que quiere dar de alta al proveedor Distribuidora Pérez S.R.L. (ventas@perez.com.ar)?, con Aceptar y Cancelar. No se registra ni se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1462 — La confirmación lleva los datos validados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1462)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación lleva los datos validados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la confirmación reenvíe solo los datos validados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-820</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con el nombre y el teléfono rodeados de espacios y un dato de más (baja).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los datos ocultos de la confirmación son los cuatro validados, sin los espacios, y no el dato de más.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1463 — Alta sin teléfono ni dirección

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1463)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta sin teléfono ni dirección</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el teléfono y la dirección sean opcionales en la ventana.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 2; D-767, D-809</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con la dirección vacía y el teléfono con solo espacios.</td></tr><tr><td>2</td><td>Aceptar en la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: pide la confirmación. Paso 2: se registra con la dirección y el teléfono vacíos.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1464 — Cancelar de la confirmación valida los datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1464)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar de la confirmación valida los datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Cancelar vuelva al formulario con los datos, validándolos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 secuencia alternativa 3; D-809, D-820</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cancelar en la confirmación con datos válidos (nombre con espacios).</td></tr><tr><td>2</td><td>Cancelar con un correo alterado (&quot;x@&quot;).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el formulario, sin errores, con el nombre sin los espacios. Paso 2: el formulario con el error en el correo. En ninguno se registra ni se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1465 — Aceptar registra y anuncia

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1465)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar registra y anuncia</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar en la confirmación registre, anuncie y muestre el mensaje.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 pasos 5 y 6; CO-32; D-815, D-816, D-821</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). Datos válidos: Distribuidora Pérez S.R.L., ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar en la confirmación.</td></tr><tr><td>2</td><td>Mirar la pantalla recargada.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide recargar; el proveedor queda registrado con esos datos, activo; no se envía ningún correo; se anuncia &quot;Alta de proveedor&quot; con &quot;Distribuidora Pérez S.R.L.&quot;, con éxito. Paso 2: Proveedor &quot;Distribuidora Pérez S.R.L.&quot; registrado con éxito.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1466 — Un dato inválido se informa en su campo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1466)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un dato inválido se informa en su campo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los errores del alta en la ventana.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 excepciones 4b y 5; D-776, D-809</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor &quot;Ferretera Gómez&quot; (pedidos@gomez.com), dado de baja.</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con el nombre vacío.</td></tr><tr><td>2</td><td>Con el correo vacío.</td></tr><tr><td>3</td><td>Con ventas@localhost.</td></tr><tr><td>4</td><td>Con el teléfono 387-4123456.</td></tr><tr><td>5</td><td>Con una dirección de 81 caracteres.</td></tr><tr><td>6</td><td>Con el correo PEDIDOS@gomez.com.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada uno, con el mensaje del modelo solo en su campo (el último: Ya existe un proveedor con ese correo: &quot;Ferretera Gómez&quot; (dado de baja).), sin la confirmación. No se registra ni se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1467 — Al aceptar, los datos ya no son válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1467)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al aceptar, los datos ya no son válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar en la confirmación vuelva a validar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 5; D-820</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). Datos válidos: Distribuidora Pérez S.R.L., ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con los datos válidos.</td></tr><tr><td>2</td><td>Mientras tanto, otro registra &quot;Otro Pérez&quot; con Ventas@Perez.com.ar.</td></tr><tr><td>3</td><td>Aceptar en la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se recarga: el formulario con Ya existe un proveedor con ese correo: &quot;Otro Pérez&quot;. en el correo. Solo queda Otro Pérez; no se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1468 — Falla inesperada al registrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1468)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al registrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la falla inesperada del alta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-815, D-816, D-822</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). Datos válidos: Distribuidora Pérez S.R.L., ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456. El guardado en la base falla.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar en la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se recarga sin registrar nada, se anuncia la falla (&quot;Alta de proveedor&quot;, sin éxito, con el error) y la pantalla muestra No se pudo registrar el proveedor.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 8. Modificación de proveedor

#### CP-1469 — El formulario con los datos actuales

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1469)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El formulario con los datos actuales</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de la modificación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-29 pasos 2 y 3; CO-33; D-810, D-820</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de la modificación de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Modificar proveedor&quot;, con Nombre, Dirección (opcional) y Teléfono (opcional) con los datos actuales, sin el correo, y Aceptar y Cancelar.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1470 — Proveedor inexistente o dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1470)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Proveedor inexistente o dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se opere sobre un proveedor que no existe o está dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-29, CU-30 precondición; D-819</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor &quot;Ferretera Gómez&quot; (pedidos@gomez.com), dado de baja. El punto de contacto con pedidos, simulado, no devuelve pedidos.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el id 999999, pedir cada paso de la modificación y de la baja.</td></tr><tr><td>2</td><td>Con Gómez, lo mismo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: cada uno informa El proveedor no existe. Paso 2: El proveedor ya está dado de baja. Ninguno recarga, nada cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1471 — Aceptar pide la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1471)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar pide la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la confirmación de la modificación y los datos que reenvía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-29 paso 3; D-814, D-820</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con el nombre &quot;  Pérez Mayorista  &quot; y un correo de más.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">¿Está seguro de que quiere modificar al proveedor Distribuidora Pérez S.R.L. (ventas@perez.com.ar)?; los datos ocultos son el nombre sin espacios, la dirección y el teléfono, sin el correo. Nada cambia.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1472 — Cancelar de la confirmación valida los datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1472)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar de la confirmación valida los datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Cancelar vuelva al formulario validando.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-29 secuencia alternativa 3; D-820</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cancelar con el nombre con espacios.</td></tr><tr><td>2</td><td>Cancelar con el teléfono &quot;abc&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el formulario sin errores, con el nombre sin espacios. Paso 2: con el error en el teléfono. Nada cambia.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1473 — Aceptar modifica y anuncia

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1473)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar modifica y anuncia</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar modifique, anuncie y muestre el mensaje.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-29 pasos 5 y 6; CO-34; D-815, D-816, D-821</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar en la confirmación con el nombre &quot;Pérez Mayorista&quot;, sin dirección y con el teléfono 3885999888.</td></tr><tr><td>2</td><td>Mirar la pantalla recargada.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide recargar; Pérez queda con esos datos y el mismo correo; no se envía ningún correo; se anuncia &quot;Modificación de proveedor&quot; con &quot;Pérez Mayorista&quot;. Paso 2: Proveedor &quot;Pérez Mayorista&quot; modificado con éxito.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1474 — Un dato inválido se informa en su campo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1474)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un dato inválido se informa en su campo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los errores de la modificación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-29 excepción 4b; D-776</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con el nombre con solo espacios.</td></tr><tr><td>2</td><td>Con un nombre de 51 caracteres.</td></tr><tr><td>3</td><td>Con el teléfono 387412345.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada uno, con el mensaje del modelo en su campo, sin la confirmación. Nada cambia.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1475 — Al aceptar, el proveedor ya fue dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1475)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al aceptar, el proveedor ya fue dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar vea la baja hecha mientras tanto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-773, D-819</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con un nombre nuevo.</td></tr><tr><td>2</td><td>Mientras tanto, se da de baja a Pérez.</td></tr><tr><td>3</td><td>Aceptar en la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se recarga: El proveedor ya está dado de baja. El nombre no cambia; no se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1476 — Falla inesperada al modificar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1476)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al modificar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la falla inesperada de la modificación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-815, D-816, D-822</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456). El guardado en la base falla.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar en la confirmación con el nombre &quot;Pérez Mayorista&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se recarga sin modificar nada, se anuncia la falla y la pantalla muestra No se pudo modificar el proveedor.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 9. Baja de proveedor

#### CP-1477 — La confirmación con la contraseña

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1477)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación con la contraseña</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de la baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-30 paso 3; CO-35; D-813, D-814</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456). El punto de contacto con pedidos, simulado, no devuelve pedidos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">¿Está seguro de que quiere dar de baja al proveedor Distribuidora Pérez S.R.L. (ventas@perez.com.ar)?, el aviso de la postcondición, &quot;Confirmar contraseña&quot; (un campo de contraseña llamado password), el formulario que envía a la aceptación y un Cancelar que solo cierra la ventana. Nada cambia.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1478 — Con pendientes se avisa sin pedir la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1478)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Con pendientes se avisa sin pedir la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la baja de un proveedor con pendientes se informe antes de la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-30 paso 2 y secuencia alternativa 2; D-812</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456). La consulta CON-00000004 pendiente, a Pérez. El punto de contacto con pedidos devuelve PED-00000007.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El aviso: El proveedor tiene pedidos o consultas de disponibilidad pendientes: PED-00000007, CON-00000004., sin la pregunta ni el campo de la contraseña. Nada cambia.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1479 — La contraseña incorrecta o vacía

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1479)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La contraseña incorrecta o vacía</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que sin la contraseña correcta no se dé de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-30 excepción 4; D-813</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456). El punto de contacto con pedidos, simulado, no devuelve pedidos.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con la contraseña Otra#2026.</td></tr><tr><td>2</td><td>Sin la contraseña.</td></tr><tr><td>3</td><td>Con la contraseña vacía.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: La contraseña es incorrecta. Pasos 2 y 3: La contraseña es obligatoria. Cada vez vuelve la confirmación, sin recargar; Pérez sigue activo y no se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1480 — Aceptar da de baja y anuncia

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1480)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar da de baja y anuncia</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar con la contraseña correcta dé de baja, anuncie y muestre el mensaje.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-30 pasos 4 a 6; CO-36; D-813, D-815, D-816, D-818, D-821</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456). La consulta CON-00000002 finalizada, a Pérez. El punto de contacto con pedidos, simulado, no devuelve pedidos.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con la contraseña del gerente.</td></tr><tr><td>2</td><td>Mirar la pantalla recargada.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide recargar; Pérez queda dado de baja con sus datos; no se envía ningún correo; se anuncia &quot;Baja de proveedor&quot; con &quot;Distribuidora Pérez S.R.L.&quot;. Paso 2: Proveedor &quot;Distribuidora Pérez S.R.L.&quot; dado de baja con éxito.; la fila de Pérez dice Inactivo y no tiene los botones de modificar ni de dar de baja.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1481 — Lo que impide la baja se informa al aceptar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1481)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que impide la baja se informa al aceptar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar vuelva a controlar los pendientes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-30 paso 2; CO-36; D-813</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456). El punto de contacto con pedidos, simulado, no devuelve pedidos.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja (sin pendientes).</td></tr><tr><td>2</td><td>Mientras tanto, se registra la consulta pendiente CON-00000005 a Pérez.</td></tr><tr><td>3</td><td>Aceptar con la contraseña correcta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se recarga: El proveedor tiene pedidos o consultas de disponibilidad pendientes: CON-00000005. Pérez sigue activo; no se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1482 — Falla inesperada al dar de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1482)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al dar de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la falla inesperada de la baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-815, D-816, D-822</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456). El punto de contacto con pedidos, simulado, no devuelve pedidos. El guardado en la base falla.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con la contraseña correcta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se recarga sin dar de baja, se anuncia la falla y la pantalla muestra No se pudo dar de baja el proveedor.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 10. Datos alterados al aceptar

#### CP-1483 — Aceptar con datos alterados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1483)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar con datos alterados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar ignore lo que el formulario no tiene y vuelva a validar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-820</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar el alta con el correo x@localhost.</td></tr><tr><td>2</td><td>Aceptar el alta de nuevo@proveedor.com con un dato de más (baja).</td></tr><tr><td>3</td><td>Aceptar la modificación de Pérez con otro correo y baja.</td></tr><tr><td>4</td><td>Aceptar la modificación con el teléfono &quot;abc&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: error en el correo, sin registrar. Paso 2: se registra, activo. Paso 3: se modifica, con el mismo correo y activo. Paso 4: error en el teléfono, sin cambios.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 4 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 11. El campo del catálogo

#### CP-1504 — El campo en el alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1504)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El campo en el alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el campo del catálogo en la ventana del alta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 2; D-838</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana del alta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Catálogo del proveedor (opcional)&quot;, &quot;Arrastre el archivo aquí o haga clic para seleccionarlo&quot; y &quot;Solo .xlsx o .csv · máximo 5 MB&quot;; un campo de archivo llamado archivo_excel que acepta .xlsx y .csv, sin aceptar varios, y ningún otro campo con ese nombre; la referencia catalogo_temporal no está; el formulario envía archivos.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1505 — El catálogo actual en la modificación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1505)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El catálogo actual en la modificación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación muestre el catálogo actual.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-29; D-838</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Pérez con su primer catálogo, lista_perez.xlsx, cargado el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00). &quot;López Herramientas&quot;, sin catálogo.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la modificación de Pérez.</td></tr><tr><td>2</td><td>Pedir la de López.</td></tr><tr><td>3</td><td>Cargarle a Pérez lista_noviembre.xlsx el 12/11/2026 a las 9:00 y pedir su modificación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el campo y &quot;Catálogo actual: lista_perez.xlsx, subido el 10/11/2026 a las 09:00&quot;. Paso 2: &quot;Sin catálogo&quot;. Paso 3: el más reciente, &quot;Catálogo actual: lista_noviembre.xlsx, subido el 12/11/2026 a las 09:00&quot; (D-845).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 12. El alta con el catálogo

#### CP-1506 — Aceptar guarda el temporal y muestra el resumen

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1506)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar guarda el temporal y muestra el resumen</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el primer Aceptar con un catálogo válido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 3; D-836, D-839</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Datos válidos de Pérez y Un .xlsx (lista_perez.xlsx) con los títulos Código, Nombre y Precio y los productos TOR001, TOR002 y CEM001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar.</td></tr><tr><td>2</td><td>Aceptar con un catálogo de un solo producto.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la confirmación, con Catálogo lista_perez.xlsx: 3 productos (3 nuevos).; un archivo en temporales/; la referencia oculta catalogo_temporal. No se registra ni se anuncia nada. Paso 2: Catálogo lista_perez.xlsx: 1 producto (1 nuevo). (D-845).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1507 — Aceptar la confirmación registra con el catálogo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1507)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar la confirmación registra con el catálogo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta registre al proveedor con su catálogo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-27, CU-28 pasos 5 y 6; D-832, D-835, D-836</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Datos válidos de Pérez y Un .xlsx (lista_perez.xlsx) con los títulos Código, Nombre y Precio y los productos TOR001, TOR002 y CEM001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar.</td></tr><tr><td>2</td><td>Aceptar la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se recarga; Pérez queda con los tres productos y lista_perez.xlsx guardado en catalogos/; no queda el temporal; se anuncian, del gerente, &quot;Actualización de catálogo&quot; (Distribuidora Pérez S.R.L.: 3 nuevos (CEM001, TOR001, TOR002)) y &quot;Alta de proveedor&quot;; el mensaje de éxito.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1508 — Un catálogo rechazado en el alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1508)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un catálogo rechazado en el alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que en el alta un catálogo rechazado se informe solo en la ventana.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 excepción 4a; D-828, D-829, D-842</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Datos válidos de Pérez.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con un .xlsx sin la columna del precio (título Costo).</td></tr><tr><td>2</td><td>Aceptar con lista.docx.</td></tr><tr><td>3</td><td>Aceptar con un .xlsx dañado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada uno, con el error en el catálogo (El catálogo tiene 1 problema: / Falta la columna del precio.; El archivo debe ser .xlsx o .csv.; No se pudo leer el archivo.), sin la confirmación ni el temporal, sin registrar nada, sin anuncio y sin correo.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1509 — Solo un archivo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1509)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo un archivo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se acepte más de un archivo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-838</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Datos válidos de Pérez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con dos archivos en el campo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Solo se puede subir un archivo., sin temporal, sin anuncio y sin correo.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1510 — Otro dato inválido con un catálogo válido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1510)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Otro dato inválido con un catálogo válido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que con otro error no se guarde el archivo ni se avise.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-836</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar sin nombre y con Un .xlsx (lista_perez.xlsx) con los títulos Código, Nombre y Precio y los productos TOR001, TOR002 y CEM001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El error en el nombre; ningún temporal; sin anuncio ni correo.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1511 — Cancelar borra el temporal

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1511)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar borra el temporal</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica Cancelar en la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 secuencia alternativa 3; D-836</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Datos válidos de Pérez y Un .xlsx (lista_perez.xlsx) con los títulos Código, Nombre y Precio y los productos TOR001, TOR002 y CEM001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar y cancelar en la confirmación.</td></tr><tr><td>2</td><td>Aceptar y cancelar con la referencia alterada.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se borra el temporal; vuelve el formulario sin errores, con los datos; no se registra nada. Paso 2: vuelve el formulario sin errores, con los datos (el archivo hay que elegirlo de nuevo igual; D-845).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1512 — Una referencia alterada, vencida o sin el archivo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1512)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una referencia alterada, vencida o sin el archivo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar controle la referencia del archivo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-836</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Datos válidos de Pérez y Un .xlsx (lista_perez.xlsx) con los títulos Código, Nombre y Precio y los productos TOR001, TOR002 y CEM001. El primer Aceptar, a las 10:00 (UTC) del 14/11/2026.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar la confirmación con la referencia alterada (14:59).</td></tr><tr><td>2</td><td>Aceptar con la referencia correcta a las 15:01 (más de 5 horas).</td></tr><tr><td>3</td><td>Borrar el temporal y aceptar a las 14:59.</td></tr><tr><td>4</td><td>En otra prueba, aceptar a las 14:59 con todo bien.</td></tr><tr><td>5</td><td>En otra prueba, aceptar con una referencia bien firmada que apunta a ../catalogos/lista_perez.xlsx, un archivo que existe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 3: El archivo del catálogo ya no está disponible: vuelva a elegirlo., sin recargar, sin registrar y sin anunciar. Paso 4: se registra con el catálogo. Paso 5: el mismo mensaje de los pasos 1 a 3; el archivo de catalogos/ no se toca (D-845).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1513 — Falla inesperada al registrar con el catálogo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1513)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al registrar con el catálogo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una falla al guardar el catálogo no deje nada registrado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-832</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Datos válidos de Pérez y Un .xlsx (lista_perez.xlsx) con los títulos Código, Nombre y Precio y los productos TOR001, TOR002 y CEM001. Guardar el archivo en la base falla.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar.</td></tr><tr><td>2</td><td>Aceptar la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se recarga; no queda ni el proveedor ni el catálogo; se anuncia solo la falla del alta; No se pudo registrar el proveedor.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 13. La modificación con el catálogo

#### CP-1514 — Un catálogo nuevo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1514)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un catálogo nuevo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la modificación con un catálogo que cambia productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-27, CU-29; D-830, D-835, D-839</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Pérez con su primer catálogo, lista_perez.xlsx, cargado el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00). Un catálogo nuevo (lista_diciembre.xlsx): TOR001 a 990 (cambia el precio), CEM001 con otro nombre, TOR003 y TOR004 (nuevos); TOR002 ya no está.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con el catálogo nuevo.</td></tr><tr><td>2</td><td>Aceptar la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Catálogo lista_diciembre.xlsx: 4 productos (2 nuevos, 1 con el precio cambiado, 1 que ya no está). Paso 2: se recarga; el catálogo queda con CEM001, TOR001, TOR003 y TOR004; no queda el temporal; se anuncian la actualización del catálogo y la modificación, las dos del gerente; el mensaje de éxito, sin &quot;El catálogo no tiene cambios.&quot; (D-845).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1515 — El mismo catálogo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1515)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El mismo catálogo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la modificación con un catálogo sin cambios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-831, D-839</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Pérez con su primer catálogo, lista_perez.xlsx, cargado el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con el nombre Pérez Mayorista y el mismo contenido (otra_copia.xlsx).</td></tr><tr><td>2</td><td>Aceptar la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Catálogo otra_copia.xlsx: no tiene cambios. Paso 2: se modifica el nombre; sigue habiendo un solo archivo; se anuncia solo la modificación; el mensaje de éxito y El catálogo no tiene cambios.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1517 — Un catálogo rechazado en la modificación se avisa al gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1517)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un catálogo rechazado en la modificación se avisa al gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el rechazo en la modificación y el aviso al gerente, con el nombre actual del proveedor.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-27 excepción 2; CU-29 excepción 4a; RF-08; D-828, D-829, D-842, D-845</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Pérez con su primer catálogo, lista_perez.xlsx, cargado el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00). Un empleado activo (empleado@gama.com), registrado antes que el gerente.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con el nombre Pérez Mayorista y un .xlsx sin la columna del precio.</td></tr><tr><td>2</td><td>Aceptar con lista.docx.</td></tr><tr><td>3</td><td>Aceptar con un .xlsx dañado.</td></tr><tr><td>4</td><td>Correr la tarea del correo sin un gerente activo (solo el empleado).</td></tr><tr><td>5</td><td>Correrla con el gerente, con un envío de correos que falla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el error en el catálogo, sin la confirmación ni el temporal; el catálogo no cambia; se anuncia, del gerente y solo para el gerente, &quot;Catálogo rechazado&quot; con Distribuidora Pérez S.R.L. (lista_perez.xlsx): El catálogo tiene 1 problema: Falta la columna del precio. (el nombre actual, no el escrito); un correo al gerente con el asunto Catálogo rechazado: Distribuidora Pérez S.R.L. y el cuerpo de D-842. Pasos 2 y 3: El archivo debe ser .xlsx o .csv. / No se pudo leer el archivo., con el anuncio y el correo. Paso 4: no se envía ningún correo (tampoco al empleado), sin error y sin registrar un error en el log. Paso 5: la tarea termina sin error.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1516 — Sin archivo, el catálogo no cambia

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1516)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin archivo, el catálogo no cambia</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la modificación sin catálogo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (ventana), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-29; D-832</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Pérez con su primer catálogo, lista_perez.xlsx, cargado el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con el nombre Pérez Mayorista, sin archivo.</td></tr><tr><td>2</td><td>Aceptar la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La confirmación no lleva la referencia; se modifica y el catálogo y los archivos no cambian.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 6. La dirección de la pantalla

#### CP-1535 — Los botones de la búsqueda no cambian la dirección

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1535)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los botones de la búsqueda no cambian la dirección</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los elementos que hacen un pedido dentro del formulario de la búsqueda no cambien la dirección de la pantalla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 (el alta desde la pantalla); D-858</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (con el permiso del alta).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de proveedores.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Dentro del formulario de la búsqueda está el botón &quot;Agregar proveedor&quot;, y todo elemento que hace un pedido (hx-get o hx-post) tiene hx-push-url=&quot;false&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 8 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 7. Ver y descargar el catálogo

#### CP-1537 — La ventana del catálogo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1537)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana del catálogo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana con el catálogo del proveedor.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-36; CO-42; RF-10; D-860, D-867</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene el permiso de ver los proveedores). &quot;Distribuidora Pérez S.R.L.&quot; con su catálogo lista_perez.xlsx, subido el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar &quot;Ver catálogo&quot; de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El nombre del proveedor; Catálogo: lista_perez.xlsx, subido el 10/11/2026 a las 09:00; 3 productos; la lista, por código: CEM001, Bolsa de cemento 25 kg, $ 8.200,00; TOR001, Caja de tornillos 6x40, $ 950,00; TOR002, Caja de tornillos 8x60, $ 1.200,50; el enlace &quot;Descargar&quot; a la descarga de Pérez y el botón &quot;Cerrar&quot;. No se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 9 y mutación 8 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1538 — Un producto, sin nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1538)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto, sin nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la cantidad en singular y un producto sin nombre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-860</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene el permiso de ver los proveedores). &quot;López Herramientas&quot;, sin catálogo. Se le carga un catálogo con TOR001 sin nombre, a 950.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar &quot;Ver catálogo&quot; de López.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">1 producto (no &quot;1 productos&quot;); la fila TOR001, —, $ 950,00.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 9 y mutación 8 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1539 — El catálogo más reciente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1539)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El catálogo más reciente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se muestre el último catálogo recibido, ordenado por código.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-10; D-860, D-868</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene el permiso de ver los proveedores). &quot;Distribuidora Pérez S.R.L.&quot; con su catálogo lista_perez.xlsx, subido el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00). El 12/11/2026 a las 12:30 se le carga lista_nueva.xlsx, con TOR001 (sigue) y ABC001 (Abrazadera, a 10; nuevo, se guarda después).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar &quot;Ver catálogo&quot; de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Catálogo: lista_nueva.xlsx, subido el 12/11/2026 a las 12:30; la lista, por código: ABC001, Abrazadera, $ 10,00; TOR001, Caja de tornillos 6x40, $ 950,00 (D-868).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 9 y mutación 8 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1540 — Un proveedor sin catálogo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1540)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un proveedor sin catálogo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de un proveedor sin catálogo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-36 precondición; D-861</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene el permiso de ver los proveedores). &quot;López Herramientas&quot;, sin catálogo.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar &quot;Ver catálogo&quot; de López.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El nombre del proveedor y &quot;El proveedor todavía no tiene un catálogo.&quot;; sin lista ni &quot;Descargar&quot;; el botón &quot;Cerrar&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 9 y mutación 8 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1541 — Un proveedor dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1541)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un proveedor dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el catálogo de un dado de baja se pueda ver y descargar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-862</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene el permiso de ver los proveedores). &quot;Distribuidora Pérez S.R.L.&quot; con su catálogo lista_perez.xlsx, subido el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00). Pérez se da de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar &quot;Ver catálogo&quot; de Pérez.</td></tr><tr><td>2</td><td>Presionar &quot;Descargar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la lista con sus 3 productos. Paso 2: se descarga el archivo.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 9 y mutación 8 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1542 — Un catálogo de 1000 productos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1542)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un catálogo de 1000 productos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un catálogo grande se muestre completo y a tiempo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (rendimiento)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-12; D-865</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene el permiso de ver los proveedores). &quot;López Herramientas&quot;, sin catálogo. Se le carga un catálogo de 1000 productos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar &quot;Ver catálogo&quot; de López y medir el tiempo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">1000 productos, con las 1000 filas en la lista, en menos de 5 segundos.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 9 y mutación 8 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1543 — La descarga

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1543)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La descarga</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se descargue el archivo más reciente con su nombre original.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-10; D-864, D-867, D-868</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene el permiso de ver los proveedores). &quot;Distribuidora Pérez S.R.L.&quot; con su catálogo lista_perez.xlsx, subido el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar &quot;Descargar&quot; de Pérez.</td></tr><tr><td>2</td><td>Cargarle lista_nueva.xlsx y volver a descargar.</td></tr><tr><td>3</td><td>En otra prueba, cargarle otro lista_perez.xlsx (con otro contenido) y descargar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se descarga lista_perez.xlsx (como adjunto, con ese nombre), con el mismo contenido que el archivo guardado. Paso 2: se descarga lista_nueva.xlsx, con su contenido. Las descargas no se anuncian. Paso 3: se descarga con el nombre original, lista_perez.xlsx (aunque se guardó con otro para no pisar el anterior), con el contenido nuevo (D-868).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 9 y mutación 8 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1544 — Una descarga que no existe

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1544)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una descarga que no existe</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la descarga sin el archivo, y que no se entregue el de otro proveedor.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-864, D-868</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene el permiso de ver los proveedores). &quot;Distribuidora Pérez S.R.L.&quot; con su catálogo lista_perez.xlsx, subido el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00). &quot;López Herramientas&quot;, sin catálogo.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Borrar del disco el archivo de Pérez y presionar &quot;Descargar&quot;.</td></tr><tr><td>2</td><td>En otra prueba, con Pérez y su catálogo, pedir la descarga de López.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos, la página de &quot;no existe&quot; del sistema (404): a López no se le entrega el archivo de Pérez.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 9 y mutación 8 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1545 — Un proveedor que no existe

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1545)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un proveedor que no existe</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana y la descarga de un proveedor que no existe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">DSD de CO-42; D-863, D-864</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene el permiso de ver los proveedores).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana del catálogo de un proveedor que no existe.</td></tr><tr><td>2</td><td>Pedir su descarga.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;El proveedor no existe.&quot;. Paso 2: la página de &quot;no existe&quot; (404).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 9 y mutación 8 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1546 — Sin el permiso o sin sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1546)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso o sin sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el control del permiso y de la sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-806; D-863, D-864</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un usuario con un rol sin el permiso de ver los proveedores. &quot;Distribuidora Pérez S.R.L.&quot; con su catálogo lista_perez.xlsx, subido el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana del catálogo de Pérez.</td></tr><tr><td>2</td><td>Pedir su descarga.</td></tr><tr><td>3</td><td>Sin sesión, pedir las dos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;No tiene acceso a los proveedores.&quot;. Paso 2: la página de que no tiene acceso, sin el archivo. Paso 3: se pide iniciar sesión.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 9 y mutación 8 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1547 — El botón de la tabla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1547)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón de la tabla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Ver catálogo&quot; abra la ventana.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-36 paso 1; D-858, D-860</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene el permiso de ver los proveedores). &quot;Distribuidora Pérez S.R.L.&quot; con su catálogo lista_perez.xlsx, subido el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de proveedores.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El botón &quot;Ver catálogo&quot; de Pérez pide su ventana, la abre en el contenedor de las ventanas y no cambia la dirección.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 9 y mutación 8 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 8. La pestaña del gráfico de precios

#### CP-1554 — La pantalla del gráfico

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1554)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pantalla del gráfico</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la pestaña del gráfico.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-38 paso 1; RF-11; D-870, D-871, D-883, D-884</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Entrar a la pestaña &quot;Gráfico precios&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pestaña del gráfico, seleccionada; la de proveedores, no; la caja &quot;Buscar producto&quot;, con su lista desplegable de recomendaciones, y el criterio con Nombre (elegido) y Código; el recuadro del gráfico, con &quot;Seleccione un producto para empezar a comparar precios&quot;, todavía sin gráfico (D-883, D-884).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1555 — Sin el permiso o sin sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1555)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso o sin sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el control del permiso y de la sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-870, D-878, D-881</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un usuario con un rol sin el permiso de ver los proveedores. En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Catálogos: Proveedor 1 (MAR001 &quot;Martillo carpintero 27 mm&quot; a 1.050,32 y CLV001 &quot;Caja de clavos de 2 pulgadas&quot; a 950), Proveedor 2 (MAR001 &quot;Martillo de carpintero FatMax&quot; a 2.900), Proveedor 3 (MAR001 &quot;Martillo carpintero mango madera&quot; a 705,31), Proveedor 4 dado de baja (MAR001 a 500) y Proveedor 5 (MAR001 a 0 y MAR0011 a 100).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Entrar a la pestaña.</td></tr><tr><td>2</td><td>Pedir recomendaciones.</td></tr><tr><td>3</td><td>Sin sesión, pedir las dos.</td></tr><tr><td>4</td><td>En otra prueba, con el permiso de modificar productos pero sin el de ver los proveedores, pedir la confirmación de una oferta y aceptarla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la página de que no tiene acceso. Paso 2: &quot;No tiene acceso a los proveedores.&quot;. Paso 3: se pide iniciar sesión. Paso 4: en los dos, &quot;No tiene acceso a los proveedores.&quot;; el precio no cambia (D-881).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 9. La búsqueda del producto

#### CP-1556 — Por nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1556)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Por nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las recomendaciones por nombre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-38 pasos 2 y 3; CO-44; D-871, D-883</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). &quot;Martillo de goma&quot; (MAR002), dado de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Escribir &quot;MARTILLO&quot;.</td></tr><tr><td>2</td><td>Escribir &quot;clavos&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: solo &quot;Martillo carpintero – MAR001&quot;, que pide su gráfico (sin distinguir mayúsculas; el dado de baja no aparece). Paso 2: solo el paquete, &quot;Caja de clavos 2 pulgadas – CLV001&quot; (el fraccionado no aparece).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1557 — Por código

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1557)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Por código</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las recomendaciones por código.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-38 paso 2; D-871, D-883</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el criterio Código, escribir &quot;clv&quot;.</td></tr><tr><td>2</td><td>Con el criterio Código, escribir &quot;carpintero&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: solo &quot;Caja de clavos 2 pulgadas – CLV001&quot;. Paso 2: ninguna (busca en el código, no en el nombre).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1558 — Hasta diez recomendaciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1558)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Hasta diez recomendaciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el máximo y el orden.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-871, D-883</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). Doce productos, &quot;Tornillo 01&quot; a &quot;Tornillo 12&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Escribir &quot;tornillo&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las diez primeras por nombre: Tornillo 01 a Tornillo 10.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1559 — Sin texto o sin coincidencias

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1559)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin texto o sin coincidencias</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la búsqueda vacía y sin resultados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-871, D-883</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Escribir solo espacios.</td></tr><tr><td>2</td><td>Borrar el texto.</td></tr><tr><td>3</td><td>Escribir &quot;zzz&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: ninguna recomendación; &quot;Escriba el nombre o el código del producto.&quot;. Paso 3: &quot;No se encontraron productos que coincidan con la búsqueda.&quot; (D-883).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1560 — Un criterio que no se puede validar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1560)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un criterio que no se puede validar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la búsqueda con un criterio alterado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-871, D-883</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir las recomendaciones de &quot;martillo&quot; con el criterio &quot;otro&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se busca por nombre: &quot;Martillo carpintero – MAR001&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 10. El gráfico

#### CP-1561 — El gráfico de la imagen

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1561)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El gráfico de la imagen</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el gráfico de un producto con varias ofertas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-39 pasos 2 a 5; RF-11; D-872</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Catálogos: Proveedor 1 (MAR001 &quot;Martillo carpintero 27 mm&quot; a 1.050,32 y CLV001 &quot;Caja de clavos de 2 pulgadas&quot; a 950), Proveedor 2 (MAR001 &quot;Martillo de carpintero FatMax&quot; a 2.900), Proveedor 3 (MAR001 &quot;Martillo carpintero mango madera&quot; a 705,31), Proveedor 4 dado de baja (MAR001 a 500) y Proveedor 5 (MAR001 a 0 y MAR0011 a 100).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Elegir &quot;Martillo carpintero&quot;.</td></tr><tr><td>2</td><td>Entrar a la pestaña con el producto en la dirección.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Viendo: Martillo carpintero · MAR001; Mejor oferta: Proveedor 3 · $ 705,31; Peor oferta: Proveedor 2 · $ 2.900,00; las filas, por proveedor: Proveedor 1, Martillo carpintero 27 mm, barra de 36,22 %, $ 1.050,32; Proveedor 2, Martillo de carpintero FatMax, 100 %, $ 2.900,00; Proveedor 3, Martillo carpintero mango madera, 24,32 %, $ 705,31. Paso 2: las mismas tres filas.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1562 — Lo que no entra en el gráfico

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1562)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que no entra en el gráfico</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no entren los dados de baja, los de precio 0 ni otros códigos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-39 paso 2; D-872, D-873</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Catálogos: Proveedor 1 (MAR001 &quot;Martillo carpintero 27 mm&quot; a 1.050,32 y CLV001 &quot;Caja de clavos de 2 pulgadas&quot; a 950), Proveedor 2 (MAR001 &quot;Martillo de carpintero FatMax&quot; a 2.900), Proveedor 3 (MAR001 &quot;Martillo carpintero mango madera&quot; a 705,31), Proveedor 4 dado de baja (MAR001 a 500) y Proveedor 5 (MAR001 a 0 y MAR0011 a 100).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Elegir &quot;Martillo carpintero&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No aparecen Proveedor 4 (dado de baja) ni Proveedor 5 (MAR001 a 0; MAR0011 es otro código).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1563 — Una única oferta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1563)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una única oferta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el gráfico con una sola oferta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-873</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Catálogos: Proveedor 1 (MAR001 &quot;Martillo carpintero 27 mm&quot; a 1.050,32 y CLV001 &quot;Caja de clavos de 2 pulgadas&quot; a 950), Proveedor 2 (MAR001 &quot;Martillo de carpintero FatMax&quot; a 2.900), Proveedor 3 (MAR001 &quot;Martillo carpintero mango madera&quot; a 705,31), Proveedor 4 dado de baja (MAR001 a 500) y Proveedor 5 (MAR001 a 0 y MAR0011 a 100).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Elegir &quot;Caja de clavos 2 pulgadas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Única oferta: Proveedor 1 · $ 950,00, sin mejor ni peor oferta.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1564 — Empates

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1564)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Empates</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la mejor y la peor oferta cuando empatan.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-872</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Catálogos: Proveedor 1 (MAR001 &quot;Martillo carpintero 27 mm&quot; a 1.050,32 y CLV001 &quot;Caja de clavos de 2 pulgadas&quot; a 950), Proveedor 2 (MAR001 &quot;Martillo de carpintero FatMax&quot; a 2.900), Proveedor 3 (MAR001 &quot;Martillo carpintero mango madera&quot; a 705,31), Proveedor 4 dado de baja (MAR001 a 500) y Proveedor 5 (MAR001 a 0 y MAR0011 a 100). Proveedor 6 (MAR001 a 705,31) y Proveedor 7 (MAR001 a 2.900).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Elegir &quot;Martillo carpintero&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Mejor oferta: Proveedor 3 · $ 705,31; Peor oferta: Proveedor 2 · $ 2.900,00 (los primeros por nombre).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1565 — Sin ofertas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1565)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin ofertas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica un producto que no está en ningún catálogo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-39 secuencia alternativa 5; D-873</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Catálogos: Proveedor 1 (MAR001 &quot;Martillo carpintero 27 mm&quot; a 1.050,32 y CLV001 &quot;Caja de clavos de 2 pulgadas&quot; a 950), Proveedor 2 (MAR001 &quot;Martillo de carpintero FatMax&quot; a 2.900), Proveedor 3 (MAR001 &quot;Martillo carpintero mango madera&quot; a 705,31), Proveedor 4 dado de baja (MAR001 a 500) y Proveedor 5 (MAR001 a 0 y MAR0011 a 100). &quot;Pinza universal&quot; (PIN001).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Elegir &quot;Pinza universal&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Viendo: Pinza universal · PIN001 y &quot;El producto no está en el catálogo de ningún proveedor activo.&quot;, sin filas.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1566 — Un producto que no se puede comparar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1566)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto que no se puede comparar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el gráfico de un producto que no sirve.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-873</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Catálogos: Proveedor 1 (MAR001 &quot;Martillo carpintero 27 mm&quot; a 1.050,32 y CLV001 &quot;Caja de clavos de 2 pulgadas&quot; a 950), Proveedor 2 (MAR001 &quot;Martillo de carpintero FatMax&quot; a 2.900), Proveedor 3 (MAR001 &quot;Martillo carpintero mango madera&quot; a 705,31), Proveedor 4 dado de baja (MAR001 a 500) y Proveedor 5 (MAR001 a 0 y MAR0011 a 100). El martillo, dado de baja.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el gráfico del martillo.</td></tr><tr><td>2</td><td>Del fraccionado CLV001F.</td></tr><tr><td>3</td><td>De un producto que no existe.</td></tr><tr><td>4</td><td>Con un dato que no es un número.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En todos, &quot;El producto no existe.&quot;, sin filas.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1567 — Los botones según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1567)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los botones según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el botón &quot;Aplicar precio&quot; y el control del permiso de modificar productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-40; D-872, D-878</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Catálogos: Proveedor 1 (MAR001 &quot;Martillo carpintero 27 mm&quot; a 1.050,32 y CLV001 &quot;Caja de clavos de 2 pulgadas&quot; a 950), Proveedor 2 (MAR001 &quot;Martillo de carpintero FatMax&quot; a 2.900), Proveedor 3 (MAR001 &quot;Martillo carpintero mango madera&quot; a 705,31), Proveedor 4 dado de baja (MAR001 a 500) y Proveedor 5 (MAR001 a 0 y MAR0011 a 100). Un usuario sin el permiso de modificar productos.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Como el empleado, elegir el martillo.</td></tr><tr><td>2</td><td>Como el otro usuario, elegir el martillo.</td></tr><tr><td>3</td><td>Como el otro usuario, pedir la confirmación y aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: cada fila tiene &quot;Aplicar precio&quot;, que abre la confirmación de su oferta en el contenedor de las ventanas, sin cambiar la dirección. Paso 2: las tres filas, sin el botón. Paso 3: &quot;No tiene acceso para modificar productos.&quot;; el precio no cambia.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 11. La confirmación

#### CP-1568 — La ventana de confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1568)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana de confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la confirmación de aplicar un precio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-40 pasos 1 y 2; CO-45; D-874, D-876</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Catálogos: Proveedor 1 (MAR001 &quot;Martillo carpintero 27 mm&quot; a 1.050,32 y CLV001 &quot;Caja de clavos de 2 pulgadas&quot; a 950), Proveedor 2 (MAR001 &quot;Martillo de carpintero FatMax&quot; a 2.900), Proveedor 3 (MAR001 &quot;Martillo carpintero mango madera&quot; a 705,31), Proveedor 4 dado de baja (MAR001 a 500) y Proveedor 5 (MAR001 a 0 y MAR0011 a 100).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar &quot;Aplicar precio&quot; de Proveedor 3 en el gráfico del martillo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">¿Está seguro de que quiere aplicar el precio de compra de Proveedor 3 a Martillo carpintero (MAR001)?; Precio de compra actual: $ 1.000,00; nuevo: $ 705,31; Precio de venta nuevo: $ 1.579,89; sin fraccionado; la casilla desmarcada &quot;Modificar también el nombre del producto&quot;, con Nombre actual: Martillo carpintero y Nombre en el catálogo: Martillo carpintero mango madera. Viajan ocultos solo la oferta, el producto y el precio 705.31. No se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1569 — Con un fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1569)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Con un fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los precios nuevos con un fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-46; D-874</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Catálogos: Proveedor 1 (MAR001 &quot;Martillo carpintero 27 mm&quot; a 1.050,32 y CLV001 &quot;Caja de clavos de 2 pulgadas&quot; a 950), Proveedor 2 (MAR001 &quot;Martillo de carpintero FatMax&quot; a 2.900), Proveedor 3 (MAR001 &quot;Martillo carpintero mango madera&quot; a 705,31), Proveedor 4 dado de baja (MAR001 a 500) y Proveedor 5 (MAR001 a 0 y MAR0011 a 100).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar &quot;Aplicar precio&quot; de Proveedor 1 en el gráfico de los clavos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Precio de venta nuevo: $ 2.128,00; del fraccionado: $ 21,28.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1570 — Los avisos en lugar de la casilla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1570)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los avisos en lugar de la casilla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los avisos del nombre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-875</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Proveedor 8 con MAR001 a 800.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el nombre &quot;Martillo carpintero&quot; en el catálogo, presionar &quot;Aplicar precio&quot;.</td></tr><tr><td>2</td><td>Sin nombre en el catálogo.</td></tr><tr><td>3</td><td>Con un nombre de 90 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En lugar de la casilla: &quot;El nombre del producto ya es igual al del catálogo&quot; / &quot;El nombre del producto en el catálogo está vacío&quot; / &quot;El nombre del producto en el catálogo supera los 89 caracteres.&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1571 — Una oferta o un producto que no sirven

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1571)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una oferta o un producto que no sirven</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la confirmación con datos que no sirven.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-876</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Catálogos: Proveedor 1 (MAR001 &quot;Martillo carpintero 27 mm&quot; a 1.050,32 y CLV001 &quot;Caja de clavos de 2 pulgadas&quot; a 950), Proveedor 2 (MAR001 &quot;Martillo de carpintero FatMax&quot; a 2.900), Proveedor 3 (MAR001 &quot;Martillo carpintero mango madera&quot; a 705,31), Proveedor 4 dado de baja (MAR001 a 500) y Proveedor 5 (MAR001 a 0 y MAR0011 a 100).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación del martillo con la oferta de clavos de Proveedor 1, con la de Proveedor 4 (dado de baja), con la de Proveedor 5 (a 0) y con una que no existe.</td></tr><tr><td>2</td><td>Pedirla para el fraccionado CLV001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;La oferta cambió: vuelva a consultar el gráfico.&quot;. Paso 2: &quot;El producto no existe.&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 12. Aplicar el precio

#### CP-1572 — Solo el precio

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1572)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo el precio</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se aplique el precio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-40 pasos 3 a 5; CO-46; D-877</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Catálogos: Proveedor 1 (MAR001 &quot;Martillo carpintero 27 mm&quot; a 1.050,32 y CLV001 &quot;Caja de clavos de 2 pulgadas&quot; a 950), Proveedor 2 (MAR001 &quot;Martillo de carpintero FatMax&quot; a 2.900), Proveedor 3 (MAR001 &quot;Martillo carpintero mango madera&quot; a 705,31), Proveedor 4 dado de baja (MAR001 a 500) y Proveedor 5 (MAR001 a 0 y MAR0011 a 100).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar la confirmación de Proveedor 3 para el martillo, sin marcar la casilla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se recarga; el martillo queda a 705,31, con precio de venta 1.579,89 y el mismo nombre; se anuncia, del empleado, &quot;Aplicación de precio de compra&quot;: Martillo carpintero (MAR001): $ 1.000,00 → $ 705,31, de Proveedor 3; el gráfico muestra &quot;Precio de compra de Martillo carpintero actualizado con éxito.&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1573 — Con el nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1573)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Con el nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se apliquen el precio y el nombre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-40; CO-46; D-877</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Catálogos: Proveedor 1 (MAR001 &quot;Martillo carpintero 27 mm&quot; a 1.050,32 y CLV001 &quot;Caja de clavos de 2 pulgadas&quot; a 950), Proveedor 2 (MAR001 &quot;Martillo de carpintero FatMax&quot; a 2.900), Proveedor 3 (MAR001 &quot;Martillo carpintero mango madera&quot; a 705,31), Proveedor 4 dado de baja (MAR001 a 500) y Proveedor 5 (MAR001 a 0 y MAR0011 a 100).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar la confirmación de Proveedor 1 para los clavos, con la casilla marcada.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los clavos quedan &quot;Caja de clavos de 2 pulgadas&quot; a 950,00; el fraccionado, &quot;Caja de clavos de 2 pulgadas - a granel&quot; a 21,28; el anuncio: Caja de clavos 2 pulgadas (CLV001): $ 1.000,00 → $ 950,00, de Proveedor 1; el nombre pasa a Caja de clavos de 2 pulgadas; el mensaje: &quot;Precio de compra y nombre de Caja de clavos 2 pulgadas actualizados con éxito.&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1574 — La casilla sin un nombre que se pueda usar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1574)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La casilla sin un nombre que se pueda usar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una casilla marcada a mano se ignore.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-875</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Proveedor 8 con MAR001 a 800.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el nombre igual, aceptar con la casilla marcada.</td></tr><tr><td>2</td><td>Sin nombre en el catálogo.</td></tr><tr><td>3</td><td>Con un nombre de 90 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los tres, el martillo queda a 800,00 con su nombre.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1575 — La oferta cambió al aceptar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1575)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La oferta cambió al aceptar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se aplique una oferta que cambió.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-876</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Catálogos: Proveedor 1 (MAR001 &quot;Martillo carpintero 27 mm&quot; a 1.050,32 y CLV001 &quot;Caja de clavos de 2 pulgadas&quot; a 950), Proveedor 2 (MAR001 &quot;Martillo de carpintero FatMax&quot; a 2.900), Proveedor 3 (MAR001 &quot;Martillo carpintero mango madera&quot; a 705,31), Proveedor 4 dado de baja (MAR001 a 500) y Proveedor 5 (MAR001 a 0 y MAR0011 a 100).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con el precio confirmado alterado.</td></tr><tr><td>2</td><td>Aceptar después de que Proveedor 3 mandó MAR001 a 690.</td></tr><tr><td>3</td><td>Aceptar la oferta de Proveedor 2 después de su baja.</td></tr><tr><td>4</td><td>Aceptar la oferta de Proveedor 1 después de que mandó un catálogo sin MAR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En todos, &quot;La oferta cambió: vuelva a consultar el gráfico.&quot;; el martillo sigue a 1.000,00; no se anuncia la aplicación.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1576 — El producto se dio de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1576)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El producto se dio de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se confirme ni se aplique un precio a un producto dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-876, D-881</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Catálogos: Proveedor 1 (MAR001 &quot;Martillo carpintero 27 mm&quot; a 1.050,32 y CLV001 &quot;Caja de clavos de 2 pulgadas&quot; a 950), Proveedor 2 (MAR001 &quot;Martillo de carpintero FatMax&quot; a 2.900), Proveedor 3 (MAR001 &quot;Martillo carpintero mango madera&quot; a 705,31), Proveedor 4 dado de baja (MAR001 a 500) y Proveedor 5 (MAR001 a 0 y MAR0011 a 100).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la confirmación abierta, el martillo se da de baja; aceptar.</td></tr><tr><td>2</td><td>En otra prueba, con el martillo dado de baja, pedir la confirmación de una oferta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;El producto está dado de baja.&quot;, sin recargar; el precio no cambia. Paso 2: &quot;El producto está dado de baja.&quot;, sin la confirmación (D-881).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1577 — El precio de venta superaría el máximo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1577)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El precio de venta superaría el máximo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el error del inventario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-877</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Catálogos: Proveedor 1 (MAR001 &quot;Martillo carpintero 27 mm&quot; a 1.050,32 y CLV001 &quot;Caja de clavos de 2 pulgadas&quot; a 950), Proveedor 2 (MAR001 &quot;Martillo de carpintero FatMax&quot; a 2.900), Proveedor 3 (MAR001 &quot;Martillo carpintero mango madera&quot; a 705,31), Proveedor 4 dado de baja (MAR001 a 500) y Proveedor 5 (MAR001 a 0 y MAR0011 a 100). Una ganancia de 2.147.483.647 %.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar la oferta de Proveedor 3 para el martillo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Con la fórmula vigente, el precio de venta superaría el máximo permitido (9.999.999.999,99).&quot;, sin recargar; el precio no cambia; no se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1578 — Una falla inesperada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1578)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una falla inesperada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica una falla al guardar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-877</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores y modifica productos). En el inventario, &quot;Martillo carpintero&quot; (MAR001) y &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F de 100 unidades), los dos a 1.000,00 (fórmula de 2,24). Catálogos: Proveedor 1 (MAR001 &quot;Martillo carpintero 27 mm&quot; a 1.050,32 y CLV001 &quot;Caja de clavos de 2 pulgadas&quot; a 950), Proveedor 2 (MAR001 &quot;Martillo de carpintero FatMax&quot; a 2.900), Proveedor 3 (MAR001 &quot;Martillo carpintero mango madera&quot; a 705,31), Proveedor 4 dado de baja (MAR001 a 500) y Proveedor 5 (MAR001 a 0 y MAR0011 a 100). Guardar el producto falla (la base no responde).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar la oferta de Proveedor 3 para el martillo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se recarga con &quot;No se pudo aplicar el precio de compra.&quot;; el precio no cambia; se anuncia la aplicación como no realizada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 11 y mutación 10 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 13. La pestaña de las consultas

#### CP-1580 — Sin sesión o sin el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1580)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión o sin el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el acceso a la pantalla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-806, D-885</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores; no realiza consultas). Las consultas de la imagen del autor: CON-00000001 (06/11/2026 09:12, finalizada), CON-00000002 (11/11/2026 10:05, finalizada) y CON-00000003 (13/11/2026 16:20, pendiente); y una automática, CON-00000004 (14/11/2026 08:00, errónea). Un usuario con un rol sin el permiso de ver los proveedores.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión, pedir la pantalla.</td></tr><tr><td>2</td><td>Con el otro usuario, pedirla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide iniciar sesión. Paso 2: la página de que no tiene acceso, sin consultas.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1581 — La pantalla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1581)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pantalla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las pestañas, la barra y las columnas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Imagen del autor; D-798, D-885, D-886, D-888</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores; no realiza consultas). Las consultas de la imagen del autor: CON-00000001 (06/11/2026 09:12, finalizada), CON-00000002 (11/11/2026 10:05, finalizada) y CON-00000003 (13/11/2026 16:20, pendiente); y una automática, CON-00000004 (14/11/2026 08:00, errónea). Una sesión del gerente.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Entrar a la pestaña y mirar las pestañas.</td></tr><tr><td>2</td><td>Mirar la barra y las columnas.</td></tr><tr><td>3</td><td>Con el gerente, buscar el botón de la consulta nueva.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la pestaña &quot;Consultas de disponibilidad&quot;, seleccionada; &quot;Proveedores&quot; y &quot;Gráfico precios&quot;, no. Paso 2: la caja &quot;Buscar consulta&quot;; el filtro con &quot;Estado: todos&quot;, Pendiente, Finalizada y Errónea; las columnas Código, Fecha y hora, Proveedores, Estado y Respuesta. Paso 3: no está (solo en la pestaña de proveedores).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1582 — La lista

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1582)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La lista</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el orden y los datos de cada fila.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Imagen del autor; D-885</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores; no realiza consultas). Las consultas de la imagen del autor: CON-00000001 (06/11/2026 09:12, finalizada), CON-00000002 (11/11/2026 10:05, finalizada) y CON-00000003 (13/11/2026 16:20, pendiente); y una automática, CON-00000004 (14/11/2026 08:00, errónea).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Entrar a la pestaña.</td></tr><tr><td>2</td><td>Mirar la fila de CON-00000003.</td></tr><tr><td>3</td><td>La de CON-00000002.</td></tr><tr><td>4</td><td>La de CON-00000004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: CON-00000004, 3, 2 y 1, en ese orden (también la automática). Paso 2: CON-00000003, 13/11/2026 16:20, el botón &quot;Ver proveedores&quot;, Pendiente y &quot;—&quot;. Paso 3: CON-00000002, 11/11/2026 10:05, &quot;Ver proveedores&quot;, Finalizada y el botón &quot;Ver&quot;. Paso 4: CON-00000004, 14/11/2026 08:00, &quot;Ver proveedores&quot;, Errónea y &quot;—&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1583 — Paginación y total

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1583)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Paginación y total</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica 15 consultas por página y el total de todas las páginas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-885</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores; no realiza consultas). 16 consultas, CON-00000001 a CON-00000016, creadas en ese orden. En el paso 3, las consultas de la imagen.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Entrar a la pestaña.</td></tr><tr><td>2</td><td>Pedir la página 2.</td></tr><tr><td>3</td><td>Buscar &quot;00000002&quot;, desde la pantalla y con la pantalla completa.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: CON-00000016 a CON-00000002; el total es 16 y el encabezado dice &quot;16 consultas&quot;. Paso 2: CON-00000001. Paso 3: en los dos, &quot;1 consulta&quot;, no &quot;1 consultas&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1584 — Sin consultas o sin resultados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1584)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin consultas o sin resultados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los mensajes de la lista vacía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-885</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores; no realiza consultas). En el paso 2, las consultas de la imagen.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin consultas, entrar a la pestaña.</td></tr><tr><td>2</td><td>Buscar &quot;999&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;No hay consultas registradas.&quot;. Paso 2: ninguna, total 0; &quot;No se encontraron consultas que coincidan con la búsqueda.&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 14. La búsqueda y el filtro

#### CP-1585 — Buscar por código

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1585)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar por código</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la búsqueda por el código.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-886</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores; no realiza consultas). Las consultas de la imagen del autor: CON-00000001 (06/11/2026 09:12, finalizada), CON-00000002 (11/11/2026 10:05, finalizada) y CON-00000003 (13/11/2026 16:20, pendiente); y una automática, CON-00000004 (14/11/2026 08:00, errónea).</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;00000002&quot;.</td></tr><tr><td>2</td><td>Buscar &quot;con-00000002&quot;.</td></tr><tr><td>3</td><td>Buscar &quot;  CON-0000000  &quot;.</td></tr><tr><td>4</td><td>Buscar sin texto.</td></tr><tr><td>5</td><td>Buscar &quot;reponer&quot; (está en el mensaje).</td></tr><tr><td>6</td><td>Mirar qué devuelve la búsqueda.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: CON-00000002. Pasos 3 y 4: las cuatro. Paso 5: ninguna (solo busca en el código). Paso 6: solo la tabla, sin el menú ni las pestañas, y el contador del encabezado marcado para reemplazar al de la pantalla, con &quot;1 consulta&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1586 — Filtrar por estado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1586)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por estado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el filtro y que se combine con la búsqueda.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-886</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores; no realiza consultas). Las consultas de la imagen del autor: CON-00000001 (06/11/2026 09:12, finalizada), CON-00000002 (11/11/2026 10:05, finalizada) y CON-00000003 (13/11/2026 16:20, pendiente); y una automática, CON-00000004 (14/11/2026 08:00, errónea). En el paso 6, 16 consultas finalizadas.</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar Pendiente.</td></tr><tr><td>2</td><td>Finalizada.</td></tr><tr><td>3</td><td>Errónea.</td></tr><tr><td>4</td><td>Estado: todos.</td></tr><tr><td>5</td><td>Buscar &quot;00000002&quot; con Finalizada y con Pendiente.</td></tr><tr><td>6</td><td>Buscar &quot;  con  &quot; con Finalizada y mirar los enlaces a la página 2.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: CON-00000003. Paso 2: CON-00000002 y CON-00000001. Paso 3: CON-00000004. Paso 4: las cuatro. Paso 5: CON-00000002 / ninguna. Paso 6: los enlaces llevan q=con y estado=Finalizada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1587 — Valores que no se pueden validar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1587)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Valores que no se pueden validar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la búsqueda y el filtro alterados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-886</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores; no realiza consultas). Las consultas de la imagen del autor: CON-00000001 (06/11/2026 09:12, finalizada), CON-00000002 (11/11/2026 10:05, finalizada) y CON-00000003 (13/11/2026 16:20, pendiente); y una automática, CON-00000004 (14/11/2026 08:00, errónea).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar con un carácter nulo.</td></tr><tr><td>2</td><td>Filtrar el estado &quot;Cancelada&quot;.</td></tr><tr><td>3</td><td>Filtrar un estado con un carácter nulo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En todos, sin error, las cuatro.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1588 — Ver y buscar no se anuncian

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1588)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ver y buscar no se anuncian</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se generen notificaciones.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-885</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores; no realiza consultas). Las consultas de la imagen del autor: CON-00000001 (06/11/2026 09:12, finalizada), CON-00000002 (11/11/2026 10:05, finalizada) y CON-00000003 (13/11/2026 16:20, pendiente); y una automática, CON-00000004 (14/11/2026 08:00, errónea).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Entrar a la pestaña.</td></tr><tr><td>2</td><td>Buscar y filtrar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 15. El botón de la consulta en la pestaña de proveedores

#### CP-1589 — El botón según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1589)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el botón &quot;Consulta de disponibilidad&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-858, D-888</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores; no realiza consultas). Una sesión del gerente.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el gerente, entrar a la pestaña de proveedores.</td></tr><tr><td>2</td><td>Con el empleado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el botón pide la ventana de los proveedores (`proveedores:nueva_consulta`) para el contenedor de las ventanas, sin cambiar la dirección. Paso 2: no está.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 16. El acceso a la consulta

#### CP-1590 — Sin el permiso o sin sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1590)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso o sin sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el control del permiso en cada paso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-888</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Elegidos: Pérez y López; en la lista, 20 martillos y 5 cajas de clavos, en ese orden; el mensaje &quot;Necesitamos reponer stock.&quot;. Una sesión del empleado.</td></tr>
<tr><th rowspan="9" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el empleado, abrir la ventana de los proveedores.</td></tr><tr><td>2</td><td>Aceptar los proveedores.</td></tr><tr><td>3</td><td>Pedir sugerencias.</td></tr><tr><td>4</td><td>Agregar un producto.</td></tr><tr><td>5</td><td>Aceptar los productos.</td></tr><tr><td>6</td><td>Cancelar la confirmación.</td></tr><tr><td>7</td><td>Confirmar.</td></tr><tr><td>8</td><td>Sin sesión, pedir cada uno.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 7: &quot;No tiene acceso para realizar consultas de disponibilidad.&quot;; no se registra, no se anuncia ni se manda nada. Paso 8: se pide iniciar sesión.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 17. La ventana de los proveedores

#### CP-1591 — La ventana

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1591)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de los proveedores.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32 pasos 1 a 3; CO-37; imagen del autor; D-889</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar &quot;Consulta de disponibilidad&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Consulta de disponibilidad&quot;, &quot;Seleccione los proveedores a consultar&quot;, &quot;Proveedores&quot; y &quot;Seleccionados&quot;; una casilla por Pérez y por López, en ese orden (Gómez no aparece); &quot;Aceptar&quot;, que pide la ventana de los productos, y &quot;Cancelar&quot;, que la cierra. No se registra nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1592 — Sin proveedores activos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1592)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin proveedores activos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana sin proveedores para elegir.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-889</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Solo Ferretera Gómez, dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar &quot;Consulta de disponibilidad&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;No hay proveedores activos.&quot;, sin casillas.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1593 — Sin elegir ninguno

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1593)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin elegir ninguno</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se pida al menos un proveedor.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32 paso 4; CO-39; D-889</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar sin marcar ninguno.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Debe seleccionar al menos un proveedor.&quot;, en la ventana de los proveedores. No se registra nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1594 — Un proveedor que no sirve

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1594)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un proveedor que no sirve</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica un proveedor elegido que no se puede consultar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-889, D-893</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar Pérez y Gómez.</td></tr><tr><td>2</td><td>Pérez y uno que no existe.</td></tr><tr><td>3</td><td>Pérez y un dato que no es un número.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En todos, &quot;El proveedor no existe.&quot;, en la ventana de los proveedores, con Pérez marcado.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1595 — Aceptar abre los productos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1595)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar abre los productos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de los productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32 paso 5; CO-39; imagen del autor; D-889, D-890, D-891</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar López y Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Seleccione los productos de la consulta y sus cantidades&quot;; el buscador &quot;Buscar producto&quot;; la tabla con Nombre, Código y Cant.; &quot;Todavía no se agregó ningún producto.&quot;; el mensaje, de hasta 200 caracteres; Pérez y López ocultos, en ese orden; &quot;Aceptar&quot;, que pide la confirmación, y &quot;Cancelar&quot;, que cierra. No se registra nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 18. El buscador y la lista de productos

#### CP-1596 — Las sugerencias

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1596)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las sugerencias</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el buscador de productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32 paso 6; D-890</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. En el paso 5, doce productos &quot;Tornillo 01&quot; a &quot;Tornillo 12&quot;.</td></tr>
<tr><th rowspan="9" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Escribir &quot;MARTILLO&quot;.</td></tr><tr><td>2</td><td>Escribir &quot;clv&quot;.</td></tr><tr><td>3</td><td>Escribir &quot;  mar0  &quot;.</td></tr><tr><td>4</td><td>Mirar la sugerencia del martillo.</td></tr><tr><td>5</td><td>Escribir &quot;tornillo&quot;.</td></tr><tr><td>6</td><td>Escribir solo espacios.</td></tr><tr><td>7</td><td>Borrar el texto.</td></tr><tr><td>8</td><td>Escribir &quot;zzz&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Martillo carpintero – MAR001&quot; (no el de goma, dado de baja). Paso 2: &quot;Caja de clavos 2 pulgadas – CLV001&quot; (no el fraccionado). Paso 3: el martillo. Paso 4: al elegirla, agrega MAR001. Paso 5: Tornillo 01 a Tornillo 10. Pasos 6 y 7: &quot;Escriba el nombre o el código del producto.&quot;. Paso 8: &quot;No se encontraron productos que coincidan con la búsqueda.&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1597 — Agregar productos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1597)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Agregar productos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el producto elegido se agregue a la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32 paso 6; CO-40; D-890</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con Pérez elegido, elegir el martillo.</td></tr><tr><td>2</td><td>Con el martillo en 25, elegir los clavos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la fila Martillo carpintero, MAR001, cantidad 1 (un número de 1 a 100.000, de a 1), con el botón &quot;Quitar Martillo carpintero de la lista&quot;. Paso 2: el martillo con 25 y los clavos con 1, en ese orden. No se registra nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1598 — Un producto repetido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1598)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto repetido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un producto no se agregue dos veces.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-890</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el martillo en 25, elegirlo otra vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;El producto ya está en la lista.&quot;; la lista queda con el martillo en 25.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1599 — Un producto que no sirve

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1599)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto que no sirve</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se agregue un producto que no se puede consultar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-890</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el martillo en 25, agregar MAR002 (dado de baja).</td></tr><tr><td>2</td><td>CLV001F (fraccionado).</td></tr><tr><td>3</td><td>Un código que no existe.</td></tr><tr><td>4</td><td>Sin código.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En todos, &quot;El producto no existe.&quot;; la lista queda con el martillo en 25.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 19. Los datos de la consulta

#### CP-1600 — Sin productos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1600)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin productos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se pida al menos un producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32 paso 6; D-891</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con Pérez y la lista vacía.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Debe seleccionar al menos un producto.&quot;, en la ventana de los productos. No se registra nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1601 — Las cantidades

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1601)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las cantidades</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las cantidades.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32 paso 6; DSD de CO-40; D-891, D-897</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. El martillo en 20.</td></tr>
<tr><th rowspan="9" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con los clavos sin cantidad.</td></tr><tr><td>2</td><td>Con 0.</td></tr><tr><td>3</td><td>Con -3.</td></tr><tr><td>4</td><td>Con 2,5.</td></tr><tr><td>5</td><td>Con &quot;diez&quot;.</td></tr><tr><td>6</td><td>Con 100.001.</td></tr><tr><td>7</td><td>Con solo el martillo en 1.</td></tr><tr><td>8</td><td>En 100.000.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;La cantidad es obligatoria.&quot;. Pasos 2 y 3: &quot;La cantidad debe ser al menos 1.&quot;. Pasos 4 y 5: &quot;La cantidad debe ser un número entero.&quot;. Paso 6: &quot;La cantidad no puede superar 100.000.&quot;. En los pasos 1 a 6, el error está en la fila de los clavos y no en la del martillo, sin confirmación. Pasos 7 y 8: la confirmación.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1602 — El mensaje

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1602)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El mensaje</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el mensaje.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32 paso 5; DSD de CO-41; D-891</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. El martillo en 20.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar sin mensaje.</td></tr><tr><td>2</td><td>Con solo espacios.</td></tr><tr><td>3</td><td>Con 201 caracteres.</td></tr><tr><td>4</td><td>Con 200 caracteres entre espacios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: &quot;El mensaje es obligatorio.&quot;. Paso 3: &quot;El mensaje no puede superar los 200 caracteres.&quot;. Paso 4: la confirmación, con el mensaje sin los espacios.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1603 — Con errores se conserva todo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1603)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Con errores se conserva todo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un error no borre lo cargado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-891</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Elegidos: Pérez y López; en la lista, 20 martillos y 5 cajas de clavos, en ese orden; el mensaje &quot;Necesitamos reponer stock.&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con los clavos en 0.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La ventana de los productos con el martillo en 20 y los clavos en 0, el mensaje y Pérez y López ocultos. No se registra nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 20. La confirmación

#### CP-1604 — La ventana de confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1604)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana de confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la confirmación de la consulta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32 paso 7; D-892</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Elegidos: Pérez y López; en la lista, 20 martillos y 5 cajas de clavos, en ese orden; el mensaje &quot;Necesitamos reponer stock.&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">¿Está seguro de que quiere realizar la consulta de disponibilidad?; Distribuidora Pérez S.R.L. y López Herramientas; Martillo carpintero – MAR001: 20 y Caja de clavos 2 pulgadas – CLV001: 5, en ese orden; el mensaje. Ocultos: los dos proveedores, los dos productos, las cantidades 20 y 5 y el mensaje. &quot;Confirmar&quot; y &quot;Cancelar&quot;. No se registra, no se anuncia ni se manda nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1605 — Cancelar vuelve con todo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1605)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar vuelve con todo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Cancelar vuelva a los productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-892</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Elegidos: Pérez y López; en la lista, 20 martillos y 5 cajas de clavos, en ese orden; el mensaje &quot;Necesitamos reponer stock.&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la confirmación, presionar &quot;Cancelar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La ventana de los productos con el martillo en 20, los clavos en 5, el mensaje y los proveedores ocultos, sin la confirmación. No se registra nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 21. Proveedores y productos que dejan de servir

#### CP-1606 — Un proveedor que deja de servir

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1606)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un proveedor que deja de servir</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica un proveedor dado de baja después de elegirlo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-893</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Elegidos: Pérez y López; en la lista, 20 martillos y 5 cajas de clavos, en ese orden; el mensaje &quot;Necesitamos reponer stock.&quot;.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>López se da de baja; agregar un producto.</td></tr><tr><td>2</td><td>Aceptar los productos.</td></tr><tr><td>3</td><td>Cancelar la confirmación.</td></tr><tr><td>4</td><td>Confirmar.</td></tr><tr><td>5</td><td>Con un proveedor que no existe, aceptar, cancelar y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En todos, la ventana de aviso &quot;El proveedor no existe.&quot;, que solo se cierra (al agregar, en el contenedor de las ventanas). No se registra ni se manda nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1607 — Un producto que deja de servir

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1607)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto que deja de servir</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica un producto de la lista que ya no se puede consultar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-893</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Elegidos: Pérez y López; en la lista, 20 martillos y 5 cajas de clavos, en ese orden; el mensaje &quot;Necesitamos reponer stock.&quot;. &quot;Pinza universal&quot; (PIN001).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Los clavos se dan de baja; agregar la pinza.</td></tr><tr><td>2</td><td>Aceptar.</td></tr><tr><td>3</td><td>Confirmar.</td></tr><tr><td>4</td><td>Con un producto que no existe (o un dato que no es un número), aceptar.</td></tr><tr><td>5</td><td>Con el fraccionado CLV001F en lugar de los clavos, aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En todos, &quot;El producto no existe.&quot; en la ventana de los productos, sin esa fila: queda el martillo (y, en el paso 1, la pinza, con 1). No se registra, no se anuncia ni se manda nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1622 — Un producto repetido en lo enviado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1622)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto repetido en lo enviado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un producto repetido en lo enviado se cuente una vez.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-893, D-900</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Elegidos: Pérez y López; en la lista, 20 martillos y 5 cajas de clavos, en ese orden; el mensaje &quot;Necesitamos reponer stock.&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar enviando el martillo dos veces (con 20 y con 7) y los clavos con 5.</td></tr><tr><td>2</td><td>Confirmar con esos datos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la confirmación muestra Martillo carpintero – MAR001: 20 una sola vez; ocultos, el martillo y los clavos, con 20 y 5. Paso 2: cada respuesta tiene un item del martillo (20) y otro de los clavos (5).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 22. El registro de la consulta

#### CP-1608 — Confirmar registra la consulta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1608)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar registra la consulta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica lo que queda registrado, la pantalla y el anuncio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32 paso 7; CO-37 a CO-41; D-894</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Elegidos: Pérez y López; en la lista, 20 martillos y 5 cajas de clavos, en ese orden; el mensaje &quot;Necesitamos reponer stock.&quot;. El mensaje, entre espacios. Se confirma el 15/11/2026 a las 10:30.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar, sin ejecutar todavía la tarea de los correos.</td></tr><tr><td>2</td><td>Confirmar y ejecutarla; mirar la pantalla de consultas.</td></tr><tr><td>3</td><td>Mirar los anuncios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la consulta CON-00000001, del gerente, manual, creada el 15/11/2026 a las 10:30, vence el 17/11/2026 a las 10:30, con el mensaje sin espacios, pendiente; una respuesta de Pérez y otra de López, pendientes, sin precio ni fecha, no enviadas, con una huella de 64 caracteres; en cada una, el martillo (20) y los clavos (5), sin precios ni disponibilidad; ningún correo todavía. Paso 2: lleva a la pantalla de consultas, que muestra &quot;Consulta CON-00000001 realizada con éxito. Los correos a los proveedores se están enviando.&quot; y la consulta. Paso 3: del gerente, &quot;Consulta de disponibilidad&quot;: CON-00000001 a 2 proveedores, 2 productos.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1609 — En singular

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1609)</th></tr>
<tr><th align="left">Título</th><td colspan="2">En singular</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el detalle con un proveedor y un producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-894</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar con Pérez y 1 martillo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El anuncio dice &quot;CON-00000001 a 1 proveedor, 1 producto&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1610 — El código siguiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1610)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El código siguiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el código de cada consulta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-778, D-894</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Elegidos: Pérez y López; en la lista, 20 martillos y 5 cajas de clavos, en ese orden; el mensaje &quot;Necesitamos reponer stock.&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar.</td></tr><tr><td>2</td><td>Confirmar otra con López y 2 cajas de clavos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">CON-00000001 y CON-00000002.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1611 — Una falla inesperada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1611)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una falla inesperada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica una falla al guardar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-894</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Elegidos: Pérez y López; en la lista, 20 martillos y 5 cajas de clavos, en ese orden; el mensaje &quot;Necesitamos reponer stock.&quot;. Guardar la consulta falla (la base no responde).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Lleva a la pantalla de consultas con &quot;No se pudo realizar la consulta de disponibilidad.&quot;; no se registra ni se manda nada; se anuncia &quot;Consulta de disponibilidad&quot; como no realizada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1612 — La operación vuelve a controlar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1612)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La operación vuelve a controlar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la operación controle lo que recibe, también mientras otra lo cambia.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo), caja negra; con dos conexiones a la base</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-894</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>López se da de baja; realizar la consulta con Pérez y López.</td></tr><tr><td>2</td><td>El martillo se da de baja; realizarla con el martillo.</td></tr><tr><td>3</td><td>Mientras otra operación tiene el martillo bloqueado y lo da de baja, realizarla con el martillo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;El proveedor no existe.&quot;. Paso 2: &quot;El producto no existe.&quot;. Paso 3: la consulta espera a que termine la otra operación y después da &quot;El producto no existe.&quot;. No se registra nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 23. Los correos a los proveedores

#### CP-1613 — Un correo por proveedor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1613)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un correo por proveedor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los correos y los enlaces.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, modelo y tarea de Celery), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32 paso 7; D-895</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Elegidos: Pérez y López; en la lista, 20 martillos y 5 cajas de clavos, en ese orden; el mensaje &quot;Necesitamos reponer stock.&quot;. La consulta se confirma el 15/11/2026 a las 10:30 y se ejecuta la tarea de los correos. La dirección del sistema es http://gama.prueba.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Mirar el correo a Pérez.</td></tr><tr><td>2</td><td>Mirar las respuestas y los enlaces.</td></tr><tr><td>3</td><td>Comparar las huellas antes y después de la tarea.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: un correo a cada proveedor; a Pérez: asunto &quot;Consulta de disponibilidad CON-00000001&quot; y el texto &quot;Hola Distribuidora Pérez S.R.L.: / Necesitamos reponer stock. / Productos consultados: / - Martillo carpintero (MAR001): 20 / - Caja de clavos 2 pulgadas (CLV001): 5 / Podés responder la consulta desde este enlace, de uso único y válido hasta el 17/11/2026 a las 10:30: / http://gama.prueba/proveedores/responder/&lt;código&gt;/ / -Gama&quot;. Paso 2: cada respuesta, enviada, con la huella del código de su correo; los códigos son distintos y largos. Paso 3: la tarea reemplaza la huella de cada respuesta por la del código que mandó.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1614 — Una sola conexión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1614)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una sola conexión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los correos salgan por una conexión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, modelo y tarea de Celery), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-895</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Un tercer proveedor, Bulonera Norte.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar una consulta a los tres y ejecutar la tarea.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Tres correos, por una sola conexión al servidor de correo.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1615 — El código no queda a la vista

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1615)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El código no queda a la vista</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el código del enlace solo esté en el correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, modelo y tarea de Celery), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-895; pautas de seguridad</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Elegidos: Pérez y López; en la lista, 20 martillos y 5 cajas de clavos, en ese orden; el mensaje &quot;Necesitamos reponer stock.&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar y ejecutar la tarea; mirar la respuesta, la pantalla de consultas, los anuncios y el registro del servidor.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Ningún código aparece en ninguno de ellos.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 24. Los correos que fallan

#### CP-1616 — Falla uno

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1616)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla uno</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica un correo que no sale.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, modelo y tarea de Celery), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32 excepción 7; D-785, D-896</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Elegidos: Pérez y López; en la lista, 20 martillos y 5 cajas de clavos, en ese orden; el mensaje &quot;Necesitamos reponer stock.&quot;. El correo a López falla. El gerente es gerente@gama.com.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar y ejecutar la tarea.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La consulta sigue pendiente; la respuesta de Pérez, enviada; la de López, no. Al gerente: la notificación &quot;Correos de consulta no enviados&quot;, &quot;No se pudo enviar el correo de la consulta CON-00000001 a: López Herramientas.&quot; (solo para él, del sistema), y un correo &quot;Correos no enviados: CON-00000001&quot; con ese texto y &quot;-Gama&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1617 — Fallan todos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1617)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fallan todos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la consulta sin ningún correo enviado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, modelo y tarea de Celery), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-896, D-897</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Elegidos: Pérez y López; en la lista, 20 martillos y 5 cajas de clavos, en ese orden; el mensaje &quot;Necesitamos reponer stock.&quot;. Fallan los correos a los dos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar y ejecutar la tarea.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La consulta pasa a Errónea; ninguna respuesta enviada; al gerente, la notificación y el correo &quot;No se pudo enviar el correo a ningún proveedor: la consulta CON-00000001 pasó a errónea.&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1618 — El servidor de correo no responde

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1618)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El servidor de correo no responde</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea termine sin servidor de correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, modelo y tarea de Celery), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-896</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Elegidos: Pérez y López; en la lista, 20 martillos y 5 cajas de clavos, en ese orden; el mensaje &quot;Necesitamos reponer stock.&quot;. No se puede conectar al servidor de correo.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar y ejecutar la tarea.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Lleva igual a la pantalla de consultas; la consulta pasa a Errónea; se anuncian la consulta y los correos no enviados.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1619 — Sin gerente activo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1619)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin gerente activo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el aviso sin un gerente a quien escribirle.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, modelo y tarea de Celery), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-896</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Elegidos: Pérez y López; en la lista, 20 martillos y 5 cajas de clavos, en ese orden; el mensaje &quot;Necesitamos reponer stock.&quot;. El correo a López falla; el gerente queda inactivo antes de la tarea.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar y ejecutar la tarea.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No sale ningún correo al gerente; la notificación de los correos no enviados se hace igual.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 25. La consulta pendiente y la baja de un producto

#### CP-1620 — Producto en una consulta pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1620)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Producto en una consulta pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el punto de contacto con inventario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">DEP-02; CU-03 paso 4; D-898</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (realiza consultas). Proveedores: &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), activos; &quot;Ferretera Gómez&quot;, dado de baja. Productos: &quot;Martillo carpintero&quot; (MAR001), &quot;Caja de clavos 2 pulgadas&quot; (CLV001, fraccionable en CLV001F) y &quot;Martillo de goma&quot; (MAR002), dado de baja. Elegidos: Pérez y López; en la lista, 20 martillos y 5 cajas de clavos, en ese orden; el mensaje &quot;Necesitamos reponer stock.&quot;. La consulta se confirma el 15/11/2026 a las 10:30 y se ejecuta la tarea de los correos. La dirección del sistema es http://gama.prueba. &quot;Pinza universal&quot; (PIN001), fuera de la consulta.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Preguntar por el martillo y los clavos.</td></tr><tr><td>2</td><td>Por la pinza.</td></tr><tr><td>3</td><td>Con la consulta finalizada, por el martillo.</td></tr><tr><td>4</td><td>Con la consulta errónea.</td></tr><tr><td>5</td><td>Con la consulta pendiente, dar de baja el martillo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: sí. Paso 2: no. Pasos 3 y 4: no. Paso 5: &quot;No se puede dar de baja: el producto está en una consulta de disponibilidad pendiente.&quot;; el martillo sigue activo.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 26. El botón &quot;Procesar correos&quot;

#### CP-1623 — El botón según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1623)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el botón y quién lo ve.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y revisión de la casilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-858, D-901</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (modifica proveedores). La casilla de los catálogos, configurada y simulada (como en la sección 16). Distribuidora Pérez S.R.L., con su catálogo lista_perez.xlsx. Una sesión del empleado (no modifica proveedores).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el gerente, entrar a la pestaña de proveedores.</td></tr><tr><td>2</td><td>Con el empleado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el botón &quot;Procesar correos&quot;, después de &quot;Consulta de disponibilidad&quot;, pide revisar la casilla (`proveedores:procesar_correos`) sin cambiar la dirección. Paso 2: no está.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 14 y mutación 13 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1624 — Procesa los correos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1624)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Procesa los correos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón procese el catálogo recibido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y revisión de la casilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-27; D-901, D-902</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (modifica proveedores). La casilla de los catálogos, configurada y simulada (como en la sección 16). Distribuidora Pérez S.R.L., con su catálogo lista_perez.xlsx. En la casilla, un correo de Pérez con un catálogo.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar &quot;Procesar correos&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se recarga la pantalla; el correo queda leído y el catálogo de Pérez, actualizado; se anuncia &quot;Actualización de catálogo&quot; (el botón no se anuncia); el mensaje, en verde: &quot;Se revisó 1 correo.&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 14 y mutación 13 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1625 — La cantidad de correos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1625)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La cantidad de correos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el mensaje según cuántos correos se revisaron.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y revisión de la casilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-902</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (modifica proveedores). La casilla de los catálogos, configurada y simulada (como en la sección 16). Distribuidora Pérez S.R.L., con su catálogo lista_perez.xlsx.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin correos nuevos, presionar el botón.</td></tr><tr><td>2</td><td>Con dos correos sin catálogo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Se revisaron 0 correos.&quot;. Paso 2: &quot;Se revisaron 2 correos.&quot;. En verde.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 14 y mutación 13 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1626 — Cuando no se puede revisar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1626)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cuando no se puede revisar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el mensaje si la casilla no se revisó.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y revisión de la casilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-902</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (modifica proveedores). La casilla de los catálogos, configurada y simulada (como en la sección 16). Distribuidora Pérez S.R.L., con su catálogo lista_perez.xlsx. En el paso 2, un correo de Pérez con un catálogo.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin la casilla configurada, presionar el botón.</td></tr><tr><td>2</td><td>Con otra revisión en curso.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos, con el estilo de error: &quot;No se revisó la casilla: no está configurada, hay otra revisión en curso o no se pudo conectar.&quot;, sin mensaje verde. Paso 2: el correo sigue sin leer y el catálogo de Pérez no cambia.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 14 y mutación 13 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1627 — Sin el permiso o sin sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1627)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso o sin sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el control del permiso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y revisión de la casilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-902</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (modifica proveedores). La casilla de los catálogos, configurada y simulada (como en la sección 16). Distribuidora Pérez S.R.L., con su catálogo lista_perez.xlsx. En la casilla, un correo de Pérez con un catálogo. Una sesión del empleado.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el empleado, pedir el procesamiento.</td></tr><tr><td>2</td><td>Con el empleado, pedirlo con GET.</td></tr><tr><td>3</td><td>Sin sesión.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;No tiene acceso para modificar proveedores.&quot;. Paso 2: no se permite (405). Paso 3: se pide iniciar sesión. En ninguno se revisa la casilla: el correo sigue sin leer.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 14 y mutación 13 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 27. El recorrido completo de un catálogo

#### CP-1630 — Del catálogo por correo al precio de compra aplicado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1630)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Del catálogo por correo al precio de compra aplicado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las etapas encajen: un catálogo que llega por correo se procesa, aparece en el gráfico y su precio se aplica al inventario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo: vistas, formularios, plantillas, modelos, tarea programada y casilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-27, CU-28, CU-38, CU-39, CU-40; RF-08, RF-11; D-907</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente. El producto MAR001 &quot;Martillo carpintero&quot;, con precio de compra 1000,00. Ningún proveedor. La casilla de los catálogos, configurada y simulada.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta a &quot;Distribuidora Pérez&quot; (ventas@perez.com.ar) y a &quot;López Herramientas&quot; (contacto@lopez.com), sin catálogo: Aceptar y confirmar.</td></tr><tr><td>2</td><td>Pérez manda a la casilla un catálogo con MAR001 a 1050,32; López, uno con MAR001 a 705,31.</td></tr><tr><td>3</td><td>Se ejecuta la revisión programada de la casilla.</td></tr><tr><td>4</td><td>En la pestaña del gráfico, buscar &quot;martillo&quot; y elegir MAR001.</td></tr><tr><td>5</td><td>En la fila de López Herramientas, &quot;Aplicar precio&quot; y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los dos proveedores quedan activos. Paso 3: los dos correos quedan leídos. Paso 4: la sugerencia lleva al gráfico de MAR001, que muestra a Distribuidora Pérez con $ 1.050,32 y a López Herramientas con $ 705,31. Paso 5: la pantalla se recarga y MAR001 queda con precio de compra 705,31.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (ejecución de los recorridos completos, 16/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| CU-31 (buscar proveedor por nombre) | CP-1439, CP-1447 a CP-1453 |
| RF-09 (consulta de la lista de proveedores y búsqueda por nombre) | CP-1447, CP-1448, CP-1452 |
| RF-20, RF-21 (permisos y roles) | CP-1440, CP-1441 |
| Imagen de la pantalla aportada por el autor | CP-1442 a CP-1446, CP-1448 |
| CU-28 (alta de proveedor), CO-32 y su DSD | CP-1457, CP-1458, CP-1460 a CP-1468, CP-1483 |
| CU-29 (modificación de proveedor), CO-33, CO-34 y sus DSD | CP-1457, CP-1458, CP-1469 a CP-1476, CP-1483 |
| CU-30 (baja de proveedor), CO-35, CO-36 y sus DSD | CP-1457, CP-1458, CP-1470, CP-1477 a CP-1482 |
| RNF-10 (notificaciones) | CP-1465, CP-1468, CP-1473, CP-1476, CP-1480, CP-1482 |
| CU-27, CU-28 (paso 2, excepción 4a), CU-29 con el catálogo; RF-08, RF-09 | CP-1504 a CP-1517 |
| La dirección de la pantalla (D-858) | CP-1535 |
| CU-36 (consultar catálogo), CO-42 y su DSD, RF-10, RNF-12 | CP-1537 a CP-1547 |
| CU-38 a CU-40 (el gráfico de precios y aplicar el precio), CO-44 a CO-46 y sus DSD, RF-11, RF-20 | CP-1444, CP-1554 a CP-1578; en otros documentos, CP-1548 a CP-1552 (inventario) y CP-1553 (roles) |
| CU-32 (consulta de disponibilidad manual), CO-37 a CO-41 y sus DSD, RF-07 | CP-1581, CP-1589 a CP-1619, CP-1622 |
| La pantalla de las consultas (imagen del autor) | CP-1443, CP-1580 a CP-1588 |
| RF-20 (el permiso de realizar consultas) | CP-1589, CP-1590; en el documento de roles, CP-1621 |
| DEP-02 (consulta pendiente y baja de un producto) | CP-1620; en el documento de inventario, CP-107 |
| CU-27 (catálogos por correo), el botón &quot;Procesar correos&quot; (pedido del autor) | CP-1623 a CP-1627 |
| El recorrido completo de un catálogo: CU-27, CU-28, CU-38 a CU-40 (D-907) | CP-1630 |

---

## 5. Cambios a realizar en la documentación del TF

Anotados también en `Cambios_pendiente_documentacion2.md` (sección 1.7).

| Dónde | Cambio | Decisión |
|---|---|---|
| CU-31 (paso 2 y secuencia alternativa 1) y RF-09 | La lista muestra todos los proveedores, activos y dados de baja, con una columna de estado (&quot;Activo&quot; o &quot;Inactivo&quot;); la búsqueda también encuentra a los dados de baja. | D-800, D-804 |
| CU-31 (actores y precondición) | El acceso es por el permiso de ver los proveedores (`proveedores.ver_proveedores`), que tienen por defecto Gerente y Empleado, no solo el rol de gerente. | D-806 |
| RF-20 (permisos) | Agregar el permiso `proveedores.ver_proveedores`. | D-806 |
| RF-20 (permisos) | Agregar `proveedores.alta_proveedor`, `proveedores.modificar_proveedor` y `proveedores.baja_proveedor` (por defecto, solo el Gerente). | D-817 |
| CU-28 a CU-30 (actores y precondición) | El acceso es por los permisos de cada operación, no por el rol de gerente. | D-817 |
| CU-30 (pasos 3 y 4) | La contraseña es la del usuario que hace la baja (el que tiene el permiso). | D-813 |
| CU-32 (actores y precondición), RF-20 | Se hace con el permiso `proveedores.realizar_consulta` (por defecto, solo el Gerente). | D-888 |
| CU-32 (pasos 4 a 7) | Los productos se eligen con un buscador (hasta 10 sugerencias) y se cargan en una lista con su cantidad (entera, de 1 a 100.000); antes de registrar, una confirmación con los proveedores, los productos y el mensaje. | D-890, D-891, D-892 |
| CO-37 a CO-41 y sus DSD | La consulta, las respuestas y los items se crean juntos al confirmar, no al iniciar ni al elegir cada proveedor o producto; si un proveedor o un producto dejó de servir, no se registra nada. | D-893, D-894 |
| CU-32 (paso 7 y excepción 7), DSD de CO-41 | Los correos salen en segundo plano, después de registrar la consulta. Si alguno falla, se avisa al gerente (correo y notificación) en lugar de al usuario; si no sale ninguno, la consulta pasa a &quot;Errónea&quot;. | D-895, D-896 |
| Modelo relacional (enum `estado_consulta`, `item_consulta.cant_solicitada`) | Se agrega el estado &quot;Errónea&quot;; la cantidad solicitada no puede superar 100.000. | D-897 |
| CU-37 o una sección nueva | La pestaña de las consultas de disponibilidad: la lista de todas las consultas, con la búsqueda por código y el filtro por estado. | D-885, D-886 |
| CU-27 (catálogos por correo) | Además de la revisión programada cada 5 minutos, el gerente (con el permiso de modificar proveedores) puede revisar la casilla en el momento con el botón &quot;Procesar correos&quot; de la pantalla de proveedores. | D-901, D-902 |
