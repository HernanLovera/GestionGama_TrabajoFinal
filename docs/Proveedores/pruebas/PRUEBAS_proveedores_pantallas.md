# Pruebas — Pantallas del módulo de Proveedores

| | |
|---|---|
| **Módulo** | Gestión de proveedores (pantallas) |
| **Alcance de esta versión** | Paso 2 del plan del módulo (D-795): la pantalla de proveedores, con sus tres pestañas, la lista, la búsqueda por nombre y los botones de la imagen del autor (CU-31, RF-09); el permiso para verla y el botón del menú. Paso 3: las ventanas de alta, modificación y baja (CU-28 a CU-30), con sus permisos (D-809 a D-824). Paso 4: el campo del catálogo en esas ventanas y su flujo (las decisiones D-825 a D-843 están en [PRUEBAS_proveedores_modelos.md](PRUEBAS_proveedores_modelos.md)). La dirección de la pantalla (D-858). Paso 6: ver y descargar el catálogo (CU-36, D-860 a D-867). Paso 12 (adelantado por el autor): el gráfico de precios y aplicar el precio de compra (CU-38 a CU-40, D-870 a D-880). Paso 7: la consulta de disponibilidad manual: la pestaña de las consultas, las ventanas, el registro y los correos a los proveedores (CU-32, D-885 a D-900; D-897, en el documento del modelo). El botón &quot;Procesar correos&quot; y el estilo de la ventana del proveedor (D-901 a D-904). El recorrido completo de un catálogo, del correo al precio aplicado (D-907). Paso 8: la página de la respuesta del proveedor (CU-33, D-956 a D-962). Elegir las columnas del catálogo y las observaciones en la confirmación (D-964 a D-967). La edición manual del catálogo (D-971 a D-974). Paso 9: la pestaña, el análisis y finalizar la consulta (CU-34, D-981 a D-984). Paso 11: los pendientes del proveedor y la ventana de la consulta (CU-37 y CU-41, D-985 a D-987). Los recorridos completos de CU-27, CU-28 y CU-32 (D-1298). El rendimiento del alta (D-1297, en PRUEBAS_general.md; RNF-12). |
| **Código de pruebas** | `apps/proveedores/tests/test_vistas_proveedores.py` (paso 2) `apps/proveedores/tests/test_vistas_abm.py` (paso 3) `apps/proveedores/tests/test_vistas_catalogo.py` (paso 4) y `apps/proveedores/tests/test_vistas_ver_catalogo.py` (paso 6) y `apps/proveedores/tests/test_vistas_grafico.py` (paso 12) y `apps/proveedores/tests/test_vistas_consultas.py` y `apps/proveedores/tests/test_vistas_consulta_manual.py` (paso 7); el botón &quot;Procesar correos&quot;, en `apps/proveedores/tests/test_buzon.py` (sección 26); el recorrido completo de un catálogo, en `apps/proveedores/tests/test_vistas_grafico.py` (sección 27); la respuesta del proveedor y sus recorridos, en `apps/proveedores/tests/test_vistas_respuesta.py` (paso 8); los pendientes del proveedor, en `apps/proveedores/tests/test_vistas_proveedores.py`, y la ventana de la consulta, en `apps/proveedores/tests/test_vistas_consultas.py` (paso 11); la migración de los permisos, en `apps/roles/tests/test_models.py` |
| **Documentos relacionados** | [PRUEBAS_proveedores_modelos.md](PRUEBAS_proveedores_modelos.md) (el modelo, paso 1); [PRUEBAS_clientes_pantallas.md](../../Clientes/pruebas/PRUEBAS_clientes_pantallas.md) (la lista de clientes, el mismo patrón) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-1439 y D-798 en adelante). "Resultado obtenido" y "Estado" se completan después de implementar: los del paso 2, desde la fase verde 3 de proveedores; los del paso 3, desde la fase verde 4; los del paso 4, desde la fase verde 5; CP-1535, desde la fase verde 8; los del paso 6, desde la fase verde 9 y la mutación 8; los del paso 12, desde la fase verde 11 y la mutación 10; los del paso 7, desde la fase verde 13 y la mutación 12; los del paso 8, desde la fase verde 16 y la mutación 15; los de las columnas y las observaciones (CP-1754 a CP-1768), desde la fase verde 17 y la mutación 16; los de la edición manual (CP-1782 a CP-1793), desde la fase verde 18 y la mutación 17; los del paso 9 (CP-1805 a CP-1813), desde la fase verde 19 y la mutación 18; los del paso 11 (CP-1814 a CP-1824), desde la fase verde 20 y la mutación 19.

---

## 1. Estrategia

- **Qué se prueba (paso 2).** La pantalla de proveedores: el acceso y el botón del menú (D-806, D-807), las pestañas (D-798, D-799), la barra, las columnas y los botones (D-801, D-803), la lista con sus datos, su orden y su detalle (D-800, D-801), la paginación y el total (D-802), la búsqueda (D-804) y lo enviado alterado (D-805).
- **Cómo.** Pruebas de integración: cada una pide la pantalla con el cliente de pruebas de Django, como el navegador, y verifica la página que recibe el usuario y la lista que muestra, como en la lista de clientes (D-808).
- **Las pestañas de los pasos 7 y 12.** CP-1443 y CP-1444 exigen las pestañas con sus direcciones finales: fallan hasta que existan esas pantallas, como CP-1148 y CP-1149 con el botón Pedidos (D-799).
- **Los botones sin funcionalidad.** Se verifica que estén; lo que hacen se prueba en su paso (D-803).
- **Qué se prueba (paso 3).** El acceso y los botones según los permisos y el estado (D-817, D-818), el alta (D-809), la modificación (D-810) y la baja con los pendientes y la contraseña (D-812, D-813), con sus confirmaciones, mensajes y anuncios (D-814 a D-816), los proveedores que no se operan (D-819) y lo enviado alterado (D-820). Las operaciones las hace el gerente; el empleado, sin los permisos, prueba lo que no puede hacer (D-822).
- **Permisos.** No se simulan: se usan usuarios con distintos roles (el empleado tiene el permiso; &quot;cajero&quot; representa un rol sin él).
- **Qué se prueba (paso 8).** La página pública de la respuesta del proveedor (CU-33): la página y la tabla (D-956, D-957), los errores (D-958), la confirmación y Cancelar (D-959), el registro, la falla y el anuncio (D-960), el token de seguridad y los dos recorridos completos (D-962). Sin sesión, como el proveedor.
- **Qué se prueba (las columnas y las observaciones).** La ventana para elegir las columnas del catálogo en el alta y la modificación (D-964), su Aceptar y su Cancelar (D-965), las observaciones en la confirmación (D-966) y un recorrido completo (D-967), en `test_vistas_catalogo.py` (secciones 36 a 40).
- **Qué se prueba (la edición manual del catálogo).** El botón y los permisos (D-971), el modo edición y la confirmación (D-972), los errores y el catálogo que cambia (D-973), el registro y un recorrido completo (D-974), en `test_vistas_ver_catalogo.py` (secciones 41 a 46).
- **Qué se prueba (paso 9).** La pestaña con el estado nuevo (D-981), la ventana del análisis (D-982), finalizar (D-983), lo que no corresponde y el recorrido completo de CU-34 (D-984), en `test_vistas_consultas.py` (secciones 47 a 50).
- **Qué se prueba (paso 11).** La ventana de los pendientes del proveedor (D-985) y la de la consulta (D-986), con lo que no se puede ver (D-987) y un recorrido completo de cada CU: los pendientes, en `test_vistas_proveedores.py` (secciones 51 y 53); la consulta, en `test_vistas_consultas.py` (secciones 52 y 53).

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
| D-875 | **Los avisos en lugar de la casilla** (respuestas del autor, 15/11/2026). Si el nombre del catálogo es igual al del producto: &quot;El nombre del producto ya es igual al del catálogo&quot;; si supera los 89 caracteres (el máximo del nombre de un empaquetado, para que el de su fraccionado no pase de 100): &quot;El nombre del producto en el catálogo supera los 89 caracteres.&quot;. Una casilla marcada a mano en esos casos se ignora: se aplica solo el precio. El aviso del nombre vacío se quitó: con D-968 una fila del catálogo no puede quedar sin nombre (respuesta 473, 18/11/2026). |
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
| D-953 | **La ventana del catálogo con los dos códigos** (respuestas 373 y 379, 17/11/2026; modifica D-860 a D-862). La tabla de "Ver catálogo" muestra el código del proveedor, el código del sistema ("—" si está vacío), el nombre y el precio, ordenada por nombre (D-952). La descarga no cambia. **Las pruebas del gráfico** se adaptaron (pedido del autor): cada catálogo de ejemplo se carga primero con los nombres del inventario, que vincula sus filas, y después con los nombres del proveedor (una fila vinculada conserva su código, D-952); así el gráfico muestra los mismos datos de la imagen del autor. El paso 4 de CP-1575 (un catálogo sin el producto) se quitó: la fila ahora se conserva. En las pruebas del alta y la modificación con el catálogo, el inventario tiene los productos de los catálogos de ejemplo. |
| D-956 | **La página del enlace** (CU-33 pasos 1 a 3; respuestas del autor 407, 414, 417, 421, 424 y 426, 18/11/2026; como la página de reserva de clientes, D-465). El enlace del correo, `/proveedores/responder/&lt;código&gt;/`, abre una página que no pide sesión ni tiene la barra lateral del sistema; el título de la pestaña es &quot;Respuesta - Gama&quot;. Muestra un solo panel: arriba, &quot;Responder consulta CON-00000001&quot;, el nombre del proveedor, el mensaje de la consulta y &quot;Podés responder hasta el 20/11/2026 a las 10:30&quot; (su vencimiento); debajo, la tabla con una fila por producto, en el orden de la consulta, con las columnas Producto (&quot;Martillo carpintero (MAR001)&quot;, como en el correo), Cantidad solicitada, ¿Disponible?, Precio unitario y Precio total; debajo de la tabla, &quot;Total de la respuesta: $ 0,00&quot;; y los botones &quot;Enviar respuesta&quot; y &quot;Cancelar&quot;. Abrirla no registra ni gasta nada. Si el enlace no se puede usar, la página muestra solo el mensaje (D-954). Registrada la respuesta, muestra &quot;¡Listo, Distribuidora Pérez S.R.L.! Tu respuesta a la consulta CON-00000001 quedó registrada. Gracias.&quot; (con el nombre resaltado) y &quot;Ya podés cerrar esta pestaña&quot;. |
| D-957 | **La disponibilidad y los totales en la página** (CU-33 pasos 3 y 5; respuestas del autor 407, 408, 409, 421 y 424, 18/11/2026). Cada fila tiene dos botones, &quot;Sí&quot; y &quot;No&quot;: al marcar uno se desmarca el otro, y al abrir la página los dos están desmarcados, para que el proveedor elija uno en cada producto. El precio unitario está bloqueado hasta marcar &quot;Sí&quot;. El precio total no se puede escribir: la página lo calcula mientras se escribe el unitario (unitario por cantidad solicitada), como los totales de la reserva; muestra &quot;—&quot; si la fila no tiene &quot;Sí&quot; o el precio no es válido. &quot;Total de la respuesta&quot; es la suma de los productos disponibles, también en el momento; sin ninguno, &quot;$ 0,00&quot;. El servidor no recibe los totales: los calcula él (D-955). |
| D-958 | **Los errores de la página** (CU-33 paso 5 y excepción 5; respuestas del autor 408, 410, 419 y 420, 18/11/2026). Al tocar &quot;Enviar respuesta&quot;, el formulario controla cada fila y muestra los errores en ella, sin perder lo cargado: sin elegir Sí o No, &quot;Indicá si tenés disponible el producto.&quot;; con &quot;Sí&quot;: sin precio, &quot;El precio unitario es obligatorio.&quot;; un texto que no es un número, &quot;El precio unitario debe ser un número.&quot;; 0 o menos, &quot;El precio debe ser mayor a 0.&quot;; más de dos decimales, &quot;El precio admite hasta dos decimales.&quot;; mayor que 99.999.999,99, &quot;El precio no puede superar 99.999.999,99.&quot;; un total mayor que ese máximo, &quot;El precio total no puede superar 99.999.999,99.&quot;. Si la suma lo supera, arriba de la tabla: &quot;El total de la respuesta no puede superar 99.999.999,99.&quot;. Un precio que llega con &quot;No&quot; se ignora (D-789). |
| D-959 | **La confirmación y Cancelar** (CU-33 paso 4; respuestas del autor 411 y 425, 18/11/2026; como la reserva). Si todo está bien, &quot;Enviar respuesta&quot; abre una ventana sobre la página: &quot;¿Estás seguro de que querés enviar la respuesta? Después no se puede modificar.&quot;, con el detalle &quot;1 de 2 productos disponibles — Total: $ 30.000,00&quot; (o &quot;Sin productos disponibles&quot;), y los botones &quot;Aceptar&quot; y &quot;Cancelar&quot;. Todavía no registra nada. El botón &quot;Cancelar&quot; de la página no registra nada ni gasta el enlace, y muestra &quot;No se envió ninguna respuesta. Podés volver a usar el enlace hasta el 20/11/2026 a las 10:30.&quot; y &quot;Ya podés cerrar esta pestaña&quot;. |
| D-960 | **El registro y el anuncio** (CU-33 paso 6, CO-130, RNF-10; respuestas del autor 413, 415, 416 y 427, 18/11/2026). &quot;Aceptar&quot; vuelve a validar los datos y registra la respuesta (D-955). Si el enlace dejó de valer mientras tanto (respondido desde otra pestaña, vencido), muestra solo su mensaje; si los datos ya no son válidos, vuelve a la tabla con los errores; no se registra nada. Una falla inesperada no registra nada ni gasta el enlace: &quot;No se pudo registrar la respuesta. Intentá nuevamente.&quot; en la tabla. Se anuncia la operación &quot;Respuesta de consulta&quot;, sin usuario, con el detalle &quot;CON-00000001 de Distribuidora Pérez S.R.L.&quot;, como realizada o como falla. La consulta sigue &quot;Pendiente&quot; (paso 9). |
| D-961 | **Los nombres** (respuesta del autor 414, 18/11/2026). Vistas en `views/respuesta.py`: `responder_consulta` (`proveedores:responder_consulta`, `responder/&lt;codigo&gt;/`), `confirmar_respuesta` (`responder/&lt;codigo&gt;/confirmar/`), `aplicar_respuesta` (`responder/&lt;codigo&gt;/aplicar/`) y `cancelar_respuesta` (`responder/&lt;codigo&gt;/cancelar/`), cada una con el nombre de URL igual al de la vista. Formulario `RespuestaConsultaForm`. Plantillas `responder.html`, `partials/_tabla_respuesta.html` y `partials/_mensaje_respuesta.html`; `static/css/responder.css` y `static/js/responder.js`. |
| D-962 | **Las pruebas del paso 8** (respuestas del autor 418, 422 y 428, 18/11/2026). La página se prueba en `test_vistas_respuesta.py`, sin sesión, como el cliente: CP-1734 a CP-1748; la apertura y el registro, en el documento del modelo (CP-1722 a CP-1733). Como en la reserva: el envío sin el token de seguridad (CP-929) y dos respuestas simultáneas (CP-933, en el modelo). Dos recorridos completos, en el mismo archivo: el de la función, de la consulta manual a la respuesta guardada (CP-1749), y el de CU-33 (CP-1750, también en `Casos_recorrido_por_CU.md`). |
| D-964 | **La ventana para elegir las columnas** (CU-27 excepción 2, CU-28 y CU-29 excepción 4a; pedido del autor con una imagen, 18/11/2026; respuestas 431 a 434, 437 y 447). En el alta y en la modificación, si el catálogo elegido no tiene alguna de las tres columnas reconocibles por su título, &quot;Aceptar&quot; no rechaza el archivo: abre la ventana para elegirlas. Muestra &quot;No se han podido encontrar todas las columnas necesarias para procesar el catálogo. Por favor, selecciónelas manualmente.&quot;; la tabla con cada columna del archivo, numerada desde 1, con su título (&quot;Columna 4&quot; si no tiene) y las primeras 3 filas tal como vienen (&quot;—&quot; en las celdas vacías); y tres desplegables, Código, Nombre y Precio, con &quot;—&quot; y una opción por columna (&quot;3 - Cód. proveedor&quot;, &quot;4 - Columna 4&quot;), con las columnas encontradas por su título ya elegidas; y los botones &quot;Aceptar&quot; y &quot;Cancelar&quot;. Lleva ocultos los datos del proveedor y la referencia firmada al archivo temporal. Errores: sin elegir, &quot;Seleccione la columna del código.&quot; (del nombre, del precio); un número que no es una columna del archivo, el mismo mensaje; dos datos en la misma columna, &quot;Cada dato debe estar en una columna distinta.&quot;. Todos los errores de la ventana se muestran juntos, arriba de la tabla (pedido del autor, 18/11/2026). No abren la ventana: un archivo sin filas (&quot;El catálogo no tiene productos.&quot;) y uno de menos de tres columnas (&quot;El catálogo debe tener al menos tres columnas: código, nombre y precio.&quot;), que se rechazan como cualquier catálogo. Formulario `ColumnasCatalogoForm` (`columna_codigo`, `columna_nombre`, `columna_precio`); plantilla `partials/_modal_columnas_catalogo.html`. |
| D-965 | **Aceptar y Cancelar en la ventana de las columnas** (respuestas 435, 436, 438, 439 y 448, 18/11/2026). &quot;Aceptar&quot; lee el archivo con las columnas elegidas (D-963). Si se puede usar, abre la confirmación de siempre, con el resumen del catálogo; las columnas viajan dentro de la referencia firmada al temporal (5 horas), así no se pueden cambiar hasta el final, y el registro usa esas columnas. Si hay problemas en las filas, se rechaza como siempre: en el alta, el error en la ventana del proveedor, sin alta y sin aviso; en la modificación, el error, sin modificar nada, y el aviso al gerente (Catálogo rechazado) con el correo. &quot;Cancelar&quot; vuelve al formulario con los datos cargados y borra el temporal; hay que elegir el archivo de nuevo (las direcciones de volver de siempre). Que falten columnas ya no es un rechazo: no se avisa al gerente, tampoco si se cancela. Las columnas elegidas no se guardan: cada carga con títulos que no se reconocen las vuelve a pedir. Direcciones: `agregar/columnas/` (`columnas_agregar_proveedor`) y `&lt;pk&gt;/editar/columnas/` (`columnas_editar_proveedor`). |
| D-966 | **Las observaciones en la confirmación** (pendiente de D-952, respuesta 398; respuestas 440 y 442 a 445, 18/11/2026). La confirmación del alta y de la modificación con un catálogo muestra, debajo del renglón del resumen, &quot;Observaciones:&quot; y una línea por cada fila no cargada o sin código del sistema, con el texto del aviso al gerente (ST-1027 &quot;Destornillador Phillips Aislado 1000V PH1&quot;: sin código del sistema, ningún producto activo con ese nombre.). Todas, en la lista de la confirmación, que se desplaza dentro de la ventana con los botones a la vista. Sin observaciones, la confirmación no cambia. Al aceptar, el aviso al gerente (notificación y correo) sigue como siempre, con las observaciones de ese momento, que pueden ser otras si el inventario cambió. Queda para otro momento: vincular a mano una fila sin código del sistema y cambiar un dato de una fila. |
| D-967 | **Las pruebas de las columnas y de las observaciones** (respuesta 449, 18/11/2026). La ventana, sus dos flujos y las observaciones, en `test_vistas_catalogo.py` (secciones 36 a 40), con un recorrido completo (CP-1768). Los casos que usaban una columna faltante como ejemplo de un catálogo rechazado (CP-1508 paso 1 y CP-1517 paso 1) pasan a usar un precio negativo, que se sigue rechazando. |
| D-971 | **El botón &quot;Modificar catálogo manualmente&quot;** (pedido del autor, 18/11/2026; respuestas 451 y 452). En la ventana &quot;Ver catálogo&quot;, abajo a la izquierda (del lado contrario a &quot;Descargar&quot; y &quot;Cerrar&quot;). Aparece solo con el permiso de modificar proveedores (`proveedores.modificar_proveedor`, del Gerente), si el proveedor está activo y tiene catálogo. El servidor lo controla igual en cada paso: sin el permiso, &quot;No tiene acceso para modificar proveedores.&quot;; con el proveedor dado de baja, &quot;El proveedor ya está dado de baja.&quot;; sin el proveedor, &quot;El proveedor no existe.&quot;. |
| D-972 | **El modo edición y la confirmación** (respuestas 453, 454, 461, 463, 466, 468 y 469, 18/11/2026). El botón cambia la ventana al modo edición: la misma tabla, con el código del proveedor fijo y el código del sistema, el nombre y el precio como campos, con sus valores actuales; &quot;Aceptar&quot; y &quot;Cancelar&quot; (vuelve a &quot;Ver catálogo&quot;, sin cambiar nada). La página envía solo las filas cambiadas, en listas paralelas (`fila`, `cod_producto`, `nombre`, `precio` y lo que mostraba, `antes_cod_producto`, `antes_nombre`, `antes_precio`); lo arma un script dentro de la plantilla de la ventana. &quot;Aceptar&quot; abre la confirmación: &quot;¿Está seguro de que quiere modificar el catálogo de Distribuidora Pérez S.R.L.?&quot;, con una línea por fila cambiada (&quot;LT-01: precio 950,00 → 990,00&quot;; &quot;LT-04: código del sistema — → PIN002&quot;; un nombre, &#x27;nombre &quot;Pincel 2 pulgadas&quot; → &quot;Pincel de cerda 2 pulgadas&quot;&#x27;; varios cambios de una fila, separados por &quot;; &quot;). Su &quot;Cancelar&quot; vuelve al modo edición con todo lo cargado. Sin cambios, el modo edición muestra &quot;No se modificó ninguna fila.&quot;. Con más de 1000 datos, el límite de Django (`DATA_UPLOAD_MAX_NUMBER_FIELDS`, que el autor subió a 10.000 en `config/settings/base.py`) permite cambiar unas 1400 filas de una vez. |
| D-973 | **Los errores y el catálogo que cambia** (respuestas 455, 456, 467 y 471, 18/11/2026). Los errores de cada fila (D-970) se muestran en ella, en el modo edición, con todo lo cargado, y no se guarda nada. Si el catálogo cambió mientras se editaba, o lo enviado está alterado (una fila que no es del catálogo, listas desparejas), el modo edición muestra &quot;El catálogo cambió mientras lo editaba: revise los datos y vuelva a confirmar.&quot; con los datos actuales. |
| D-974 | **El registro, los nombres y las pruebas** (respuestas 457, 458, 465 y 470, 18/11/2026). &quot;Aceptar&quot; de la confirmación registra (D-970) y recarga la pantalla de proveedores con el mensaje &quot;Catálogo de &quot;Distribuidora Pérez S.R.L.&quot; modificado con éxito.&quot;; una falla inesperada, con &quot;No se pudo modificar el catálogo.&quot; y el anuncio como falla. Vistas y direcciones: `editar_catalogo` (`&lt;pk&gt;/catalogo/editar/`), `confirmar_catalogo` (`&lt;pk&gt;/catalogo/confirmar/`), `volver_catalogo` (`&lt;pk&gt;/catalogo/volver/`) y `aplicar_catalogo` (`&lt;pk&gt;/catalogo/aplicar/`); formulario `EdicionCatalogoForm`; plantilla `partials/_modal_editar_catalogo.html`. Pruebas en `test_vistas_ver_catalogo.py` (secciones 41 a 46), con un recorrido completo (CP-1793). Los casos que suponían un nombre vacío o la carga que actualiza el nombre se adaptaron (CP-1485 paso 3, CP-1432 pasos 8 y 9, CP-1538, CP-1713 y CP-1518); al implementar aparecieron otros que también lo suponían y se adaptaron igual: CP-1495 (CEM001 conserva su nombre), CP-1721 (el nombre de LT-01 se cambia a mano), la preparación de los casos del gráfico (los nombres del proveedor se ponen directamente en la base) y CP-1570 y CP-1574, sin su paso del nombre vacío (respuesta 473). |
| D-981 | **La pestaña de las consultas con el estado nuevo** (respuestas del autor 475 y 487, 19/11/2026; cambia D-885 y D-886). El filtro de estado tiene &quot;Estado: todos&quot;, Pendiente, Respondida, Finalizada y Errónea. &quot;Ver&quot; de la columna Respuesta aparece en las respondidas y las finalizadas y abre el análisis; las pendientes y las erróneas muestran &quot;—&quot;. Al abrirse, la pestaña cierra las consultas vencidas (D-977). Las pruebas de la pestaña fijan la hora el 14/11/2026 a las 10:00, para que sus consultas pendientes no venzan y se cierren al abrirla (adaptado; antes no fijaban la hora). |
| D-982 | **La ventana del análisis** (CU-34 paso 2 y secuencia alternativa 1; respuestas del autor 478, 479, 491 y 494, 19/11/2026). Con el permiso de ver proveedores. &quot;Respuestas de la consulta CON-00000001&quot;; &quot;Creada el 18/11/2026 a las 10:30 · Respondieron 4 de 5 proveedores&quot;; la tabla de las ofertas (D-978), con Proveedor, Productos disponibles (&quot;2 de 2&quot;) y Precio total, la primera marcada &quot;Mejor oferta&quot;, y su detalle desplegable (&quot;Martillo carpintero (MAR001): 20 × $ 1.400,00 = $ 28.000,00&quot;; &quot;Caja de clavos 2 pulgadas (CLV001): no disponible&quot;); &quot;Sin oferta: …&quot;, &quot;No respondieron: …&quot; y &quot;No se les pudo enviar el correo: …&quot; (respuesta 495), cada una si hay; sin ofertas, &quot;No hay ofertas para esta consulta.&quot;. Los botones: &quot;Finalizar consulta&quot; (solo Respondida y con el permiso de realizar consultas) y &quot;Cerrar&quot;. Una finalizada se ve igual, sin &quot;Finalizar consulta&quot;. Al abrirse, cierra las vencidas (D-977). |
| D-983 | **Finalizar desde la pantalla** (CU-34 pasos 3 y 4; respuestas del autor 483 y 484, 19/11/2026). Con el permiso `proveedores.realizar_consulta` (del Gerente; sin él, &quot;No tiene acceso para realizar consultas de disponibilidad.&quot;). &quot;Finalizar consulta&quot; pide la confirmación &quot;¿Está seguro de que quiere finalizar la consulta CON-00000001? No se va a realizar ningún pedido.&quot;; &quot;Aceptar&quot; finaliza (D-979) y recarga la pantalla con &quot;Consulta &quot;CON-00000001&quot; finalizada con éxito.&quot;. Una falla inesperada no cambia nada: &quot;No se pudo finalizar la consulta.&quot; y el anuncio como falla (respuesta 496). |
| D-984 | **Los pedidos que no corresponden, los nombres y las pruebas** (respuestas del autor 480, 489 y 492, 19/11/2026). Una consulta que no existe: &quot;La consulta no existe.&quot;; el análisis de una pendiente o errónea: &quot;La consulta todavía no tiene respuestas para analizar.&quot;; finalizar una que no está Respondida: &quot;La consulta ya no se puede finalizar: no está respondida.&quot;. Vistas y direcciones: `respuestas_consulta` (`consultas/&lt;pk&gt;/respuestas/`), `finalizar_consulta` (`consultas/&lt;pk&gt;/finalizar/`) y `aplicar_finalizar_consulta` (`consultas/&lt;pk&gt;/finalizar/aplicar/`); plantilla `partials/_modal_respuestas_consulta.html`. &quot;Realizar pedido&quot; (CU-101) no está: va con el módulo de pedidos. Pruebas en `test_vistas_consultas.py` (secciones 47 a 50), con el recorrido completo de CU-34 (CP-1812, también en `Casos_recorrido_por_CU.md`). |
| D-985 | **Los pendientes del proveedor** (CU-37; respuestas del autor 497, 498, 499, 502, 504, 505 y 507, 19/11/2026; cambia D-801 y D-803). En la pantalla de proveedores, la columna Pedido pendiente pasa a llamarse &quot;Pedidos/Consultas pendientes&quot; y su botón, &quot;Ver pendientes&quot;, que abre la ventana &quot;Pendientes de Distribuidora Pérez S.R.L.&quot;. Con el permiso de ver proveedores (Gerente y Empleado), también para un proveedor dado de baja (que no tiene pendientes). Dos partes: &quot;Consultas de disponibilidad pendientes&quot;, las consultas Pendiente o Respondida en las que participa el proveedor (D-975), ordenadas por código, con las columnas Código, Fecha (la de creación, &quot;18/11/2026 10:30&quot;), Estado (la etiqueta de la pestaña), Su respuesta (&quot;Respondió el 19/11/2026 a las 09:00&quot;, &quot;Sin responder&quot; o &quot;No se le pudo enviar el correo&quot;) y un botón &quot;Ver&quot; que abre la ventana de esa consulta (D-986); sin ninguna, &quot;No hay consultas de disponibilidad pendientes.&quot; (secuencia alternativa 2). &quot;Pedidos pendientes&quot;: los códigos que devuelve el punto de contacto con pedidos; sin ninguno, &quot;No hay pedidos pendientes.&quot; (secuencia alternativa 3). Los pedidos, cambiados por D-1027 (documento de pantallas de pedidos): una tabla con el código, la fecha y hora de creación, el estado y &quot;Ver&quot;. La X y &quot;Cerrar&quot;. Al abrirse, cierra las consultas vencidas (como la pestaña y el análisis, D-977). Es una consulta: no se anuncia. |
| D-986 | **La ventana de la consulta** (CU-41; respuestas del autor 500, 501, 504, 505 y 506, 19/11/2026; cambia D-885). En la pestaña de las consultas, la columna Proveedores pasa a llamarse &quot;Datos de consulta&quot; y su botón, &quot;Ver consulta&quot;, que abre la ventana &quot;Consulta CON-00000001&quot;. Con el permiso de ver proveedores. Los datos: &quot;Creada el 18/11/2026 a las 10:30 por Gabriela Gómez&quot; (una automática: &quot;Creada el 18/11/2026 a las 10:30 (automática)&quot;), &quot;Estado: Pendiente&quot;, &quot;Vencimiento: 20/11/2026 10:30&quot; y, solo en las manuales, &quot;Mensaje: …&quot;. &quot;Productos consultados&quot;, con Producto (&quot;Martillo carpintero (MAR001)&quot;) y Cantidad, ordenados por el nombre del producto. &quot;Proveedores consultados&quot;, con Proveedor y Respuesta (los tres textos de D-985), ordenados por nombre. Solo la X y &quot;Cerrar&quot;: ningún otro botón (tampoco el del análisis ni el de finalizar). Al abrirse, cierra las consultas vencidas (D-977). Es una consulta: no se anuncia. |
| D-987 | **Lo que no corresponde, los nombres y las pruebas** (respuesta del autor 503, 19/11/2026). Sin el permiso de ver proveedores, &quot;No tiene acceso a los proveedores.&quot;; sin sesión, se pide iniciarla; un proveedor que no existe, &quot;El proveedor no existe.&quot;; una consulta que no existe, &quot;La consulta no existe.&quot; (los avisos que ya usa el módulo). Vistas y direcciones: `pendientes_proveedor` (`&lt;pk&gt;/pendientes/`) y `ver_consulta` (`consultas/&lt;pk&gt;/`); plantillas `partials/_modal_pendientes_proveedor.html` y `partials/_modal_consulta.html`. Sin métodos nuevos en el modelo: se usan `consultas_pendientes` y el punto de contacto de pedidos. Pruebas: los pendientes, en `test_vistas_proveedores.py` (secciones 51 y 53); la consulta, en `test_vistas_consultas.py` (secciones 52 y 53); un recorrido completo de cada CU (CP-1823 y CP-1824, también en `Casos_recorrido_por_CU.md`). Se adaptan CP-1445, CP-1446, CP-1581 y CP-1582 (los rótulos nuevos y lo que abren los botones). |
| D-1006 | **El filtro de estado de la pestaña de las consultas, con botones** (pedido del autor, respuestas 560 y 562, 19/11/2026; cambia D-886 y D-981). En lugar del desplegable, botones de opción como en ventas y en pedidos, debajo de la búsqueda: &quot;Todas&quot; (marcado de entrada), &quot;Pendientes&quot;, &quot;Respondidas&quot;, &quot;Finalizadas&quot; y &quot;Erróneas&quot;. Al lado de la búsqueda, el botón &quot;Limpiar filtros&quot;: vacía la búsqueda, deja marcado &quot;Todas&quot; y vuelve a pedir la lista. En la dirección el estado viaja igual que antes (`estado=Respondida`). Cambian CP-1581 paso 2 y CP-1586 paso 4; los botones, en CP-1869. |
| D-1298 | **Los recorridos completos de CU-27, CU-28 y CU-32** (pedido del autor y respuesta 1225, 24/11/2026; como D-947 y D-962). Un caso por CU que recorre su secuencia típica entera, por las pantallas y las tareas reales: CU-27 desde que el catálogo llega por correo y lo toma la revisión programada de la casilla (el disparador principal del CU); CU-28 sin catálogo (lo que pasa con el catálogo es CU-27); CU-32 hasta los correos a los proveedores. Los casos que ya recorrían estos CU junto con otros (CP-1630, CP-1749 y CP-1768) se mantienen: prueban que las etapas encajen. Cada caso está también en `Extras/Casos_recorrido_por_CU.md`. |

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
<tr><th align="left">Referencias</th><td colspan="2">Imagen del autor; CU-31 paso 3; D-801, D-802, D-803, D-823, D-888, D-985</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por un empleado (rol Empleado, con el permiso de ver los proveedores). Proveedores: &quot;Bulonera Norte&quot; (bulonera@norte.com, sin dirección ni teléfono, activo), &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, 3874123456, activo), &quot;Ferretera Gómez&quot; (pedidos@gomez.com, Rivadavia 88, 3758498877, dado de baja) y &quot;Pinturas del Litoral&quot; (info@litoral.com, Belgrano 50, 543758421100123, activo).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La barra &quot;Buscar proveedor&quot;; las columnas Nombre, Correo, Catálogo, Pedidos/Consultas pendientes, Estado y Acciones, en ese orden (D-985); el total &quot;4 proveedores&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 de proveedores, 15/11/2026): el botón depende del permiso (D-888).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1446 — Los botones de cada proveedor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1446)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los botones de cada proveedor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada proveedor activo tenga los botones de su catálogo y de sus pendientes. (Modificar y dar de baja dependen del permiso: CP-1458, D-823.)</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Imagen del autor; D-803, D-823, D-985</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por un empleado (rol Empleado, con el permiso de ver los proveedores). Proveedores: &quot;Bulonera Norte&quot; (bulonera@norte.com, sin dirección ni teléfono, activo), &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, 3874123456, activo), &quot;Ferretera Gómez&quot; (pedidos@gomez.com, Rivadavia 88, 3758498877, dado de baja) y &quot;Pinturas del Litoral&quot; (info@litoral.com, Belgrano 50, 543758421100123, activo).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla y mirar la fila de cada proveedor activo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada fila tiene &quot;Ver catálogo&quot; y &quot;Ver pendientes&quot;, que abre la ventana de los pendientes de ese proveedor (D-985).</td></tr>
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
<tr><th align="left">Precondición</th><td colspan="2">Una sesión de un empleado. El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot;. No hay pedidos.</td></tr>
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
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor &quot;Ferretera Gómez&quot; (pedidos@gomez.com), dado de baja. No hay pedidos.</td></tr>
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
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456). No hay pedidos.</td></tr>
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
<tr><th align="left">Referencias</th><td colspan="2">CU-30 paso 2 y secuencia alternativa 2; D-812, D-1028, D-1029</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456). La consulta CON-00000004 pendiente, a Pérez. En el inventario, MAR001 &quot;Martillo carpintero&quot;. El pedido PED-00000007 del gerente a Pérez, Pendiente, con 20 MAR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El aviso: El proveedor tiene pedidos o consultas de disponibilidad pendientes: PED-00000007, CON-00000004., sin la pregunta ni el campo de la contraseña. Nada cambia.</td></tr>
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
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456). La consulta CON-00000002 finalizada, a Pérez. No hay pedidos.</td></tr>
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
<tr><th align="left">Precondición</th><td colspan="2">Una sesión iniciada por el gerente (rol Gerente, con los permisos de alta, modificación y baja de proveedores). El proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456). No hay pedidos.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja (sin pendientes).</td></tr><tr><td>2</td><td>Mientras tanto, se registra la consulta pendiente CON-00000005 a Pérez.</td></tr><tr><td>3</td><td>Aceptar con la contraseña correcta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se recarga: El proveedor tiene pedidos o consultas de disponibilidad pendientes: CON-00000005. Pérez sigue activo; no se anuncia nada.</td></tr>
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
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con un .xlsx con el precio de TOR002 en -5 (D-967; antes, sin la columna del precio).</td></tr><tr><td>2</td><td>Aceptar con lista.docx.</td></tr><tr><td>3</td><td>Aceptar con un .xlsx dañado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada uno, con el error en el catálogo (El catálogo tiene 1 problema: / Fila 3: el precio no puede ser negativo.; El archivo debe ser .xlsx o .csv.; No se pudo leer el archivo.), sin la confirmación ni el temporal, sin registrar nada, sin anuncio y sin correo.</td></tr>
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
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Catálogo lista_diciembre.xlsx: 4 productos (2 nuevos, 1 con el precio cambiado). Paso 2: se recarga; el catálogo queda con CEM001, TOR001, TOR002 (se conserva, D-952), TOR003 y TOR004; no queda el temporal; se anuncian la actualización del catálogo y la modificación, las dos del gerente; el mensaje de éxito, sin &quot;El catálogo no tiene cambios.&quot; (D-845).</td></tr>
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
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con el nombre Pérez Mayorista y un .xlsx con el precio de TOR002 en -5 (D-967; antes, sin la columna del precio).</td></tr><tr><td>2</td><td>Aceptar con lista.docx.</td></tr><tr><td>3</td><td>Aceptar con un .xlsx dañado.</td></tr><tr><td>4</td><td>Correr la tarea del correo sin un gerente activo (solo el empleado).</td></tr><tr><td>5</td><td>Correrla con el gerente, con un envío de correos que falla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el error en el catálogo, sin la confirmación ni el temporal; el catálogo no cambia; se anuncia, del gerente y solo para el gerente, &quot;Catálogo rechazado&quot; con Distribuidora Pérez S.R.L. (lista_perez.xlsx): El catálogo tiene 1 problema: Fila 3: el precio no puede ser negativo. (el nombre actual, no el escrito); un correo al gerente con el asunto Catálogo rechazado: Distribuidora Pérez S.R.L. y el cuerpo de D-842. Pasos 2 y 3: El archivo debe ser .xlsx o .csv. / No se pudo leer el archivo., con el anuncio y el correo. Paso 4: no se envía ningún correo (tampoco al empleado), sin error y sin registrar un error en el log. Paso 5: la tarea termina sin error.</td></tr>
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
<tr><th align="left">Resultado esperado</th><td colspan="2">El nombre del proveedor; Catálogo: lista_perez.xlsx, subido el 10/11/2026 a las 09:00; 3 productos; la lista, por nombre, con el código del proveedor, el código del sistema, el nombre y el precio (D-953): CEM001, —, Bolsa de cemento 25 kg, $ 8.200,00; TOR001, —, Caja de tornillos 6x40, $ 950,00; TOR002, —, Caja de tornillos 8x60, $ 1.200,50 (no hay productos en el inventario); el enlace &quot;Descargar&quot; a la descarga de Pérez y el botón &quot;Cerrar&quot;. No se anuncia nada.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 9 y mutación 8 de proveedores, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1538 — Un producto, sin código del sistema

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1538)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto, sin código del sistema</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la cantidad en singular y un producto sin código del sistema (D-968: ya no hay productos sin nombre).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-860</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (tiene el permiso de ver los proveedores). &quot;López Herramientas&quot;, sin catálogo. Se le carga un catálogo con LP-01, &quot;Pincel 2 pulgadas&quot; (que no está en el inventario), a 950.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar &quot;Ver catálogo&quot; de López.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">1 producto (no &quot;1 productos&quot;); la fila LP-01, —, Pincel 2 pulgadas, $ 950,00 (sin código del sistema, D-953).</td></tr>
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
<tr><th align="left">Resultado esperado</th><td colspan="2">Catálogo: lista_nueva.xlsx, subido el 12/11/2026 a las 12:30; la lista, por nombre (D-953): ABC001, —, Abrazadera, $ 10,00; CEM001, —, Bolsa de cemento 25 kg, $ 8.200,00; TOR001, —, Caja de tornillos 6x40, $ 950,00; TOR002, —, Caja de tornillos 8x60, $ 1.200,50 (CEM001 y TOR002 no vinieron y se conservan, D-952; D-868).</td></tr>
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
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el nombre &quot;Martillo carpintero&quot; en el catálogo, presionar &quot;Aplicar precio&quot;.</td></tr><tr><td>2</td><td>Con un nombre de 90 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En lugar de la casilla: &quot;El nombre del producto ya es igual al del catálogo&quot; / &quot;El nombre del producto en el catálogo supera los 89 caracteres.&quot;. (El paso sin nombre se quitó: D-968, respuesta 473.)</td></tr>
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
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el nombre igual, aceptar con la casilla marcada.</td></tr><tr><td>2</td><td>Con un nombre de 90 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos, el martillo queda a 800,00 con su nombre. (El paso sin nombre se quitó: D-968, respuesta 473.)</td></tr>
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
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con el precio confirmado alterado.</td></tr><tr><td>2</td><td>Aceptar después de que Proveedor 3 mandó MAR001 a 690.</td></tr><tr><td>3</td><td>Aceptar la oferta de Proveedor 2 después de su baja.</td></tr>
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
<tr><th align="left">Referencias</th><td colspan="2">Imagen del autor; D-798, D-885, D-886, D-888, D-986</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores; no realiza consultas). Las consultas de la imagen del autor: CON-00000001 (06/11/2026 09:12, finalizada), CON-00000002 (11/11/2026 10:05, finalizada) y CON-00000003 (13/11/2026 16:20, pendiente); y una automática, CON-00000004 (14/11/2026 08:00, errónea). Una sesión del gerente.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Entrar a la pestaña y mirar las pestañas.</td></tr><tr><td>2</td><td>Mirar la barra y las columnas.</td></tr><tr><td>3</td><td>Con el gerente, buscar el botón de la consulta nueva.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la pestaña &quot;Consultas de disponibilidad&quot;, seleccionada; &quot;Proveedores&quot; y &quot;Gráfico precios&quot;, no. Paso 2: la caja &quot;Buscar consulta&quot;; los botones del estado (D-981; con botones desde D-1006, verificados en CP-1869); las columnas Código, Fecha y hora, Datos de consulta, Estado y Respuesta (D-986). Paso 3: no está (solo en la pestaña de proveedores).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 13 y mutación 12 de proveedores, 15/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1582 — La lista

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1582)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La lista</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el orden y los datos de cada fila.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Imagen del autor; D-885, D-986</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores; no realiza consultas). Las consultas de la imagen del autor: CON-00000001 (06/11/2026 09:12, finalizada), CON-00000002 (11/11/2026 10:05, finalizada) y CON-00000003 (13/11/2026 16:20, pendiente); y una automática, CON-00000004 (14/11/2026 08:00, errónea).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Entrar a la pestaña.</td></tr><tr><td>2</td><td>Mirar la fila de CON-00000003.</td></tr><tr><td>3</td><td>La de CON-00000002.</td></tr><tr><td>4</td><td>La de CON-00000004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: CON-00000004, 3, 2 y 1, en ese orden (también la automática). Paso 2: CON-00000003, 13/11/2026 16:20, el botón &quot;Ver consulta&quot;, que abre la ventana de esa consulta (D-986), Pendiente y &quot;—&quot;. Paso 3: CON-00000002, 11/11/2026 10:05, &quot;Ver consulta&quot;, Finalizada y el botón &quot;Ver&quot;. Paso 4: CON-00000004, 14/11/2026 08:00, &quot;Ver consulta&quot;, Errónea y &quot;—&quot;.</td></tr>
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
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar Pendiente.</td></tr><tr><td>2</td><td>Finalizada.</td></tr><tr><td>3</td><td>Errónea.</td></tr><tr><td>4</td><td>Todas (D-1006).</td></tr><tr><td>5</td><td>Buscar &quot;00000002&quot; con Finalizada y con Pendiente.</td></tr><tr><td>6</td><td>Buscar &quot;  con  &quot; con Finalizada y mirar los enlaces a la página 2.</td></tr>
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
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta a &quot;Distribuidora Pérez&quot; (ventas@perez.com.ar) y a &quot;López Herramientas&quot; (contacto@lopez.com), sin catálogo: Aceptar y confirmar.</td></tr><tr><td>2</td><td>Pérez manda a la casilla un catálogo con MAR001 a 1050,32; López, uno con su código LP-27 y el nombre "MARTILLO  Carpintero" (el del inventario, con otras mayúsculas y espacios: se vincula a MAR001, D-952) a 705,31.</td></tr><tr><td>3</td><td>Se ejecuta la revisión programada de la casilla.</td></tr><tr><td>4</td><td>En la pestaña del gráfico, buscar &quot;martillo&quot; y elegir MAR001.</td></tr><tr><td>5</td><td>En la fila de López Herramientas, &quot;Aplicar precio&quot; y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los dos proveedores quedan activos. Paso 3: los dos correos quedan leídos. Paso 4: la sugerencia lleva al gráfico de MAR001, que muestra a Distribuidora Pérez con $ 1.050,32 y a López Herramientas con $ 705,31. Paso 5: la pantalla se recarga y MAR001 queda con precio de compra 705,31.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (ejecución de los recorridos completos, 16/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 28. La ventana del catálogo con los dos códigos (D-953)

#### CP-1720 — La ventana del catálogo con los dos códigos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1720)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana del catálogo con los dos códigos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana del catálogo muestre el código del proveedor, el código del sistema, el nombre y el precio, ordenada por nombre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-36; RF-10; D-953</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Distribuidora Pérez S.R.L. tiene el catálogo: LT-02 (Bolsa de cemento 25 kg, CEM001, 8200,00), LT-01 (Caja de tornillos 6x40, TOR001, 950,00) y LT-04 (Pincel 2 pulgadas, sin código del sistema, 300,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir &quot;Ver catálogo&quot; de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La tabla tiene las columnas del código del proveedor, el código del sistema, el nombre y el precio, y las filas en orden por nombre: Bolsa de cemento 25 kg (LT-02, CEM001), Caja de tornillos 6x40 (LT-01, TOR001), Pincel 2 pulgadas (LT-04, &quot;—&quot;).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 29. La página del enlace

#### CP-1734 — La página

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1734)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La página</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la página que abre el enlace del correo, sin sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-33 pasos 1 a 3; CO-128; D-956</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 19/11/2026 09:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), y los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Existe la consulta manual pendiente CON-00000001 del gerente, con el mensaje &quot;Necesitamos reponer stock.&quot;, creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, en ese orden; las respuestas de los dos proveedores están pendientes y enviadas, y la prueba conoce el código del enlace de Pérez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La página tiene el título &quot;Respuesta - Gama&quot; y no tiene la barra lateral. Muestra &quot;Responder consulta CON-00000001&quot;, &quot;Distribuidora Pérez S.R.L.&quot;, &quot;Necesitamos reponer stock.&quot; y &quot;Podés responder hasta el 20/11/2026 a las 10:30&quot;; la tabla con las columnas Producto, Cantidad solicitada, ¿Disponible?, Precio unitario y Precio total, y las filas &quot;Martillo carpintero (MAR001)&quot; con 20 y &quot;Caja de clavos 2 pulgadas (CLV001)&quot; con 5, en ese orden; &quot;Total de la respuesta: $ 0,00&quot;; y los botones &quot;Enviar respuesta&quot; y &quot;Cancelar&quot;. La respuesta sigue pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1735 — La tabla y el script

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1735)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La tabla y el script</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los valores iniciales de cada fila y lo que necesita el script.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-33 paso 3; D-957</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 19/11/2026 09:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), y los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Existe la consulta manual pendiente CON-00000001 del gerente, con el mensaje &quot;Necesitamos reponer stock.&quot;, creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, en ese orden; las respuestas de los dos proveedores están pendientes y enviadas, y la prueba conoce el código del enlace de Pérez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada fila tiene los botones &quot;Sí&quot; y &quot;No&quot; del mismo grupo, los dos sin marcar; el precio unitario, bloqueado; el precio total, &quot;—&quot;, sin un campo para escribirlo; y la cantidad solicitada, para el cálculo del script. La página carga `js/responder.js`.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1736 — Un enlace que no se puede usar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1736)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un enlace que no se puede usar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la página muestre solo el mensaje cuando el enlace no se puede usar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-33 precondición; CO-128; D-954, D-956</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 19/11/2026 09:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), y los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Existe la consulta manual pendiente CON-00000001 del gerente, con el mensaje &quot;Necesitamos reponer stock.&quot;, creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, en ese orden; las respuestas de los dos proveedores están pendientes y enviadas, y la prueba conoce el código del enlace de Pérez.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir un enlace con un código que no existe.</td></tr><tr><td>2</td><td>Pérez responde; abrir su enlace.</td></tr><tr><td>3</td><td>Abrir el enlace de López el 20/11/2026 a las 10:31.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;El enlace no es válido.&quot;. Paso 2: &quot;El enlace ya fue utilizado para responder la consulta.&quot;. Paso 3: &quot;El enlace venció: pasaron más de 48 horas desde la consulta.&quot;. En los tres, solo el mensaje, sin la tabla ni los botones.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 30. Los errores de la página

#### CP-1737 — Sin marcar la disponibilidad

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1737)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin marcar la disponibilidad</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada producto exija Sí o No y que se conserve lo cargado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-33 paso 5, excepción 5; D-958</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 19/11/2026 09:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), y los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Existe la consulta manual pendiente CON-00000001 del gerente, con el mensaje &quot;Necesitamos reponer stock.&quot;, creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, en ese orden; las respuestas de los dos proveedores están pendientes y enviadas, y la prueba conoce el código del enlace de Pérez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Marcar &quot;Sí&quot; en MAR001 con 1500,00, dejar CLV001 sin marcar y tocar &quot;Enviar respuesta&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Vuelve la tabla, con &quot;Indicá si tenés disponible el producto.&quot; en CLV001; MAR001 conserva &quot;Sí&quot; y 1500,00. No se pide la confirmación ni se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1738 — Los errores del precio unitario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1738)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los errores del precio unitario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los mensajes de cada precio unitario que no se acepta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-33 paso 5, excepción 5; D-958</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 19/11/2026 09:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), y los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Existe la consulta manual pendiente CON-00000001 del gerente, con el mensaje &quot;Necesitamos reponer stock.&quot;, creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, en ese orden; las respuestas de los dos proveedores están pendientes y enviadas, y la prueba conoce el código del enlace de Pérez.</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Marcar &quot;Sí&quot; en MAR001 sin precio, &quot;No&quot; en CLV001, y &quot;Enviar respuesta&quot;.</td></tr><tr><td>2</td><td>MAR001 con &quot;mil&quot;.</td></tr><tr><td>3</td><td>MAR001 con 0.</td></tr><tr><td>4</td><td>MAR001 con -5.</td></tr><tr><td>5</td><td>MAR001 con 10,555.</td></tr><tr><td>6</td><td>MAR001 con 100000000.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En la fila de MAR001: paso 1, &quot;El precio unitario es obligatorio.&quot;; paso 2, &quot;El precio unitario debe ser un número.&quot;; pasos 3 y 4, &quot;El precio debe ser mayor a 0.&quot;; paso 5, &quot;El precio admite hasta dos decimales.&quot;; paso 6, &quot;El precio no puede superar 99.999.999,99.&quot;. En todos, vuelve la tabla con lo cargado y no se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1739 — Los totales demasiado grandes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1739)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los totales demasiado grandes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el error del total de un producto y el de la suma de la respuesta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-33 paso 5; D-958</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 19/11/2026 09:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el proveedor activo &quot;Distribuidora Pérez S.R.L.&quot; y los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Existe la consulta manual pendiente CON-00000002, creada el 18/11/2026 a las 10:30, con 100.000 MAR001 y 1 CLV001; la respuesta de Pérez está pendiente y enviada, y la prueba conoce el código de su enlace.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Marcar &quot;Sí&quot; en MAR001 con 1000, &quot;No&quot; en CLV001, y &quot;Enviar respuesta&quot;.</td></tr><tr><td>2</td><td>&quot;Sí&quot; en MAR001 con 999,99 y &quot;Sí&quot; en CLV001 con 1000, y &quot;Enviar respuesta&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: en la fila de MAR001, &quot;El precio total no puede superar 99.999.999,99.&quot;. Paso 2: arriba de la tabla, &quot;El total de la respuesta no puede superar 99.999.999,99.&quot;. En los dos, no se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1740 — Lo que el servidor no recibe

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1740)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que el servidor no recibe</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el total enviado por el navegador y el precio de un producto no disponible no se usen.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-33 pasos 3 y 5; D-789, D-957, D-958</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 19/11/2026 09:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), y los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Existe la consulta manual pendiente CON-00000001 del gerente, con el mensaje &quot;Necesitamos reponer stock.&quot;, creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, en ese orden; las respuestas de los dos proveedores están pendientes y enviadas, y la prueba conoce el código del enlace de Pérez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Sí&quot; en MAR001 con 1500,00 y un total de 1,00, y &quot;No&quot; en CLV001 con 900,50, y &quot;Enviar respuesta&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La confirmación muestra &quot;1 de 2 productos disponibles — Total: $ 30.000,00&quot;: el total lo calcula el servidor y el precio de CLV001 no se tiene en cuenta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 31. La confirmación

#### CP-1741 — Enviar respuesta pide la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1741)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Enviar respuesta pide la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de confirmación con el detalle de la respuesta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-33 paso 4; D-959</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 19/11/2026 09:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), y los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Existe la consulta manual pendiente CON-00000001 del gerente, con el mensaje &quot;Necesitamos reponer stock.&quot;, creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, en ese orden; las respuestas de los dos proveedores están pendientes y enviadas, y la prueba conoce el código del enlace de Pérez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Marcar &quot;Sí&quot; en MAR001 con 1500,00 y &quot;No&quot; en CLV001, y tocar &quot;Enviar respuesta&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se abre la ventana, sobre la página, con &quot;¿Estás seguro de que querés enviar la respuesta? Después no se puede modificar.&quot;, &quot;1 de 2 productos disponibles — Total: $ 30.000,00&quot; y los botones &quot;Aceptar&quot; y &quot;Cancelar&quot;. La respuesta sigue pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1742 — Sin productos disponibles

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1742)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin productos disponibles</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el detalle de la confirmación cuando no hay nada disponible.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-33 paso 4; D-959</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 19/11/2026 09:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), y los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Existe la consulta manual pendiente CON-00000001 del gerente, con el mensaje &quot;Necesitamos reponer stock.&quot;, creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, en ese orden; las respuestas de los dos proveedores están pendientes y enviadas, y la prueba conoce el código del enlace de Pérez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Marcar &quot;No&quot; en los dos y tocar &quot;Enviar respuesta&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La ventana muestra &quot;Sin productos disponibles&quot;. La respuesta sigue pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 32. El registro de la respuesta

#### CP-1743 — Aceptar registra y anuncia

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1743)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar registra y anuncia</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el registro, el mensaje final, el anuncio y que el enlace deje de valer.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-33 pasos 4 a 6; CO-129, CO-130; RNF-10; D-955, D-956, D-960</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 19/11/2026 09:00. No hay sesión iniciada. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), y los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Existe la consulta manual pendiente CON-00000001 del gerente, con el mensaje &quot;Necesitamos reponer stock.&quot;, creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, en ese orden; las respuestas de los dos proveedores están pendientes y enviadas, y la prueba conoce el código del enlace de Pérez.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Marcar &quot;Sí&quot; en MAR001 con 1500,00 y &quot;Sí&quot; en CLV001 con 900,50, &quot;Enviar respuesta&quot; y &quot;Aceptar&quot;.</td></tr><tr><td>2</td><td>Volver a abrir el enlace.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la página muestra &quot;¡Listo, Distribuidora Pérez S.R.L.! Tu respuesta a la consulta CON-00000001 quedó registrada. Gracias.&quot; y &quot;Ya podés cerrar esta pestaña&quot;. La respuesta de Pérez queda Respondida, con fecha y hora 19/11/2026 09:00 y total 34502,50 (MAR001: 1500,00 y 30000,00; CLV001: 900,50 y 4502,50). Se anuncia &quot;Respuesta de consulta&quot;, realizada, sin usuario, con el detalle &quot;CON-00000001 de Distribuidora Pérez S.R.L.&quot;. La consulta sigue Pendiente. Paso 2: &quot;El enlace ya fue utilizado para responder la consulta.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1744 — El enlace deja de valer entre los pasos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1744)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El enlace deja de valer entre los pasos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar controle de nuevo el enlace.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-33; CO-128; D-954, D-960</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 19/11/2026 09:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), y los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Existe la consulta manual pendiente CON-00000001 del gerente, con el mensaje &quot;Necesitamos reponer stock.&quot;, creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, en ese orden; las respuestas de los dos proveedores están pendientes y enviadas, y la prueba conoce el código del enlace de Pérez. La prueba también conoce el código del enlace de López.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación con &quot;No&quot; en los dos; desde otra pestaña, responder con el mismo enlace; tocar &quot;Aceptar&quot;.</td></tr><tr><td>2</td><td>Pedir la confirmación con el enlace de López el 20/11/2026 a las 10:29 y tocar &quot;Aceptar&quot; a las 10:31.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;El enlace ya fue utilizado para responder la consulta.&quot;; la respuesta conserva lo de la otra pestaña. Paso 2: &quot;El enlace venció: pasaron más de 48 horas desde la consulta.&quot;; la respuesta de López sigue pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1745 — Aceptar con datos alterados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1745)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar con datos alterados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar vuelva a validar lo que recibe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-33 paso 5; D-958, D-960</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 19/11/2026 09:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), y los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Existe la consulta manual pendiente CON-00000001 del gerente, con el mensaje &quot;Necesitamos reponer stock.&quot;, creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, en ese orden; las respuestas de los dos proveedores están pendientes y enviadas, y la prueba conoce el código del enlace de Pérez.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación con &quot;Sí&quot; en MAR001 a 1500,00 y &quot;No&quot; en CLV001, y enviar &quot;Aceptar&quot; con CLV001 sin la disponibilidad.</td></tr><tr><td>2</td><td>Enviar &quot;Aceptar&quot; con MAR001 a 0.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: vuelve la tabla con &quot;Indicá si tenés disponible el producto.&quot; en CLV001. Paso 2: vuelve la tabla con &quot;El precio debe ser mayor a 0.&quot; en MAR001. En los dos, la respuesta sigue pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1746 — Falla inesperada al registrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1746)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al registrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una falla no registre nada, no gaste el enlace y se anuncie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-33; RNF-10; D-960</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 19/11/2026 09:00. No hay sesión iniciada. Hay un oyente de prueba en el anuncio de operaciones. El guardado de la respuesta falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), y los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Existe la consulta manual pendiente CON-00000001 del gerente, con el mensaje &quot;Necesitamos reponer stock.&quot;, creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, en ese orden; las respuestas de los dos proveedores están pendientes y enviadas, y la prueba conoce el código del enlace de Pérez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Marcar &quot;Sí&quot; en MAR001 con 1500,00 y &quot;No&quot; en CLV001, pedir la confirmación y tocar &quot;Aceptar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La página muestra la tabla con &quot;No se pudo registrar la respuesta. Intentá nuevamente.&quot;. La respuesta sigue pendiente y el enlace se puede volver a usar. Se anuncia &quot;Respuesta de consulta&quot; como falla, sin usuario, con el detalle &quot;CON-00000001 de Distribuidora Pérez S.R.L.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 33. Cancelar

#### CP-1747 — Cancelar no gasta el enlace

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1747)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar no gasta el enlace</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Cancelar no registre nada e informe hasta cuándo vale el enlace.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-33; D-959</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 19/11/2026 09:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), y los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Existe la consulta manual pendiente CON-00000001 del gerente, con el mensaje &quot;Necesitamos reponer stock.&quot;, creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, en ese orden; las respuestas de los dos proveedores están pendientes y enviadas, y la prueba conoce el código del enlace de Pérez.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar &quot;Cancelar&quot; en la página.</td></tr><tr><td>2</td><td>Volver a abrir el enlace.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;No se envió ninguna respuesta. Podés volver a usar el enlace hasta el 20/11/2026 a las 10:30.&quot; y &quot;Ya podés cerrar esta pestaña&quot;. La respuesta sigue pendiente. Paso 2: se muestra la tabla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 34. Seguridad de la página

#### CP-1748 — Sin el token de seguridad se rechaza

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1748)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el token de seguridad se rechaza</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la página rechace los envíos sin el token de seguridad, como la de la reserva.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-962; como CP-929 (D-477)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 19/11/2026 09:00. No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com), y los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Existe la consulta manual pendiente CON-00000001 del gerente, con el mensaje &quot;Necesitamos reponer stock.&quot;, creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, en ese orden; las respuestas de los dos proveedores están pendientes y enviadas, y la prueba conoce el código del enlace de Pérez.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Enviar respuesta&quot; con &quot;No&quot; en los dos, sin el token.</td></tr><tr><td>2</td><td>Enviar &quot;Aceptar&quot; con &quot;No&quot; en los dos, sin el token.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos envíos se rechazan (acceso prohibido). La respuesta sigue pendiente y el enlace sin usar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 35. Los recorridos completos

#### CP-1749 — De la consulta manual a la respuesta guardada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1749)</th></tr>
<tr><th align="left">Título</th><td colspan="2">De la consulta manual a la respuesta guardada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las etapas encajen: la consulta hecha por la pantalla manda el correo, y el enlace de ese correo abre la página donde el proveedor responde.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo: vistas, formularios, plantillas, modelos, tarea de Celery y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32, CU-33; RF-07; D-885 a D-900, D-955 a D-960, D-962</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 18/11/2026 10:30. Los correos quedan guardados en memoria; las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el gerente, los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com) y los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. No hay consultas.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El gerente, con su sesión, toca &quot;Consulta de disponibilidad&quot;, elige a Pérez y a López, agrega 20 MAR001 y 5 CLV001, escribe &quot;Necesitamos reponer stock.&quot;, confirma y acepta.</td></tr><tr><td>2</td><td>Pérez, sin sesión, abre el enlace del correo que recibió.</td></tr><tr><td>3</td><td>Marca &quot;Sí&quot; en MAR001 con 1500,00 y &quot;No&quot; en CLV001, &quot;Enviar respuesta&quot; y &quot;Aceptar&quot;.</td></tr><tr><td>4</td><td>El gerente abre la pestaña de las consultas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: queda la consulta CON-00000001 y sale un correo a cada proveedor. Paso 2: la página muestra CON-00000001 con los dos productos. Paso 3: la respuesta de Pérez queda Respondida, con total 30000,00; la de López sigue pendiente. Paso 4: CON-00000001 sigue Pendiente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1750 — Recorrido completo de la respuesta de una consulta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1750)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de la respuesta de una consulta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la respuesta del proveedor de principio a fin: recibe el correo, abre el enlace, marca la disponibilidad y los precios, confirma y el enlace deja de valer.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos, tarea de Celery y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-33; CO-128 a CO-130; D-954 a D-960, D-962</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 18/11/2026 10:30. Pérez no tiene sesión. Los correos quedan guardados en memoria. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; (ventas@perez.com.ar) y &quot;López Herramientas&quot; (contacto@lopez.com) y los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Existe la consulta manual pendiente CON-00000001 del gerente, con 20 MAR001 y 5 CLV001, a los dos proveedores, con los correos sin enviar.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Se mandan los correos de la consulta; Pérez abre el enlace de su correo.</td></tr><tr><td>2</td><td>Marcar &quot;Sí&quot; en MAR001 con 1500,00 y &quot;Sí&quot; en CLV001 con 900,50, y tocar &quot;Enviar respuesta&quot;.</td></tr><tr><td>3</td><td>Tocar &quot;Aceptar&quot;.</td></tr><tr><td>4</td><td>Volver a abrir el enlace.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la página muestra la consulta con sus dos productos y sus cantidades. Paso 2: se pide la confirmación con el total; no se registra nada. Paso 3: la respuesta queda Respondida con los precios y los totales calculados (total 34502,50); la página muestra el mensaje de la respuesta registrada y se anuncia. Paso 4: la página informa que el enlace ya fue utilizado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 36. La ventana para elegir las columnas (D-964)

#### CP-1754 — La ventana en el alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1754)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana en el alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un catálogo con columnas que no se reconocen abra la ventana, con lo que muestra la imagen del autor.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 paso 2; CU-27 excepción 2; D-964</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Los archivos temporales, en una carpeta de prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos de Distribuidora Pérez S.R.L. (ventas@perez.com.ar); el catálogo, lista_perez.xlsx con los títulos &quot;Marca&quot;, &quot;Nombre&quot;, &quot;Cód. proveedor&quot;, (vacío) y &quot;Precio&quot; en la fila 1 (las columnas de la imagen del autor), y los productos Bahco / Destornillador Phillips Mango ergonómico PH3 / BH-2025 / (vacío) / 3450; Stanley / Destornillador Phillips Aislado 1000V PH1 / ST-1027 / (vacío) / 4110; Bahco / Llave combinada Acabado espejo 10mm / BH-4072 / (vacío) / 4410 (artículos del catálogo de ferretería de poblar_inventario, con códigos del proveedor). Cód. proveedor no es un título que el sistema reconozca; Nombre y Precio, sí.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Elegir el archivo y tocar &quot;Aceptar&quot; en la ventana del alta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se abre la ventana (no la confirmación) con &quot;No se han podido encontrar todas las columnas necesarias para procesar el catálogo. Por favor, selecciónelas manualmente.&quot;; la tabla con las columnas 1 Marca, 2 Nombre, 3 Cód. proveedor, 4 Columna 4 y 5 Precio, y las tres filas tal como vienen, con &quot;—&quot; en la columna 4; los desplegables con &quot;—&quot;, &quot;1 - Marca&quot;, &quot;2 - Nombre&quot;, &quot;3 - Cód. proveedor&quot;, &quot;4 - Columna 4&quot; y &quot;5 - Precio&quot;: el del código en &quot;—&quot;, el del nombre en 2 y el del precio en 5; los botones &quot;Aceptar&quot; y &quot;Cancelar&quot;; ocultos, los datos del proveedor y la referencia al temporal, que queda guardado. No se registra nada, no se anuncia y no se manda ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1755 — Solo las tres primeras filas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1755)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo las tres primeras filas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana muestre solo las tres primeras filas del archivo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-963, D-964</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Los archivos temporales, en una carpeta de prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos de Distribuidora Pérez S.R.L. (ventas@perez.com.ar); el catálogo, lista_perez.xlsx con los títulos &quot;Marca&quot;, &quot;Nombre&quot;, &quot;Cód. proveedor&quot;, (vacío) y &quot;Precio&quot; en la fila 1 (las columnas de la imagen del autor), y los productos Bahco / Destornillador Phillips Mango ergonómico PH3 / BH-2025 / (vacío) / 3450; Stanley / Destornillador Phillips Aislado 1000V PH1 / ST-1027 / (vacío) / 4110; Bahco / Llave combinada Acabado espejo 10mm / BH-4072 / (vacío) / 4410 (artículos del catálogo de ferretería de poblar_inventario, con códigos del proveedor). Cód. proveedor no es un título que el sistema reconozca; Nombre y Precio, sí.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Elegir un archivo de cinco productos con los mismos títulos y tocar &quot;Aceptar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La tabla muestra BH-2025, ST-1027 y BH-4072; no muestra BR-2026 ni BH-4073.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1756 — La ventana en la modificación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1756)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana en la modificación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que en la modificación también se abra la ventana, sin avisar al gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-29 excepción 4a; D-964, D-965</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Los archivos temporales, en una carpeta de prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Pérez con su primer catálogo, lista_perez.xlsx, cargado el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00). El archivo de ejemplo.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Elegir el archivo de ejemplo y tocar &quot;Aceptar&quot; en la ventana de la modificación de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se abre la ventana de las columnas, con los mismos datos que en el alta. El catálogo de Pérez no cambia; no se anuncia ningún rechazo ni se manda correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1757 — Archivos que no abren la ventana

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1757)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Archivos que no abren la ventana</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un archivo sin filas o de menos de tres columnas se rechace sin abrir la ventana.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-964</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Los archivos temporales, en una carpeta de prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Pérez con su primer catálogo, lista_perez.xlsx, cargado el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00). Datos válidos de un proveedor nuevo para el alta.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En el alta, elegir un .xlsx vacío y tocar &quot;Aceptar&quot;.</td></tr><tr><td>2</td><td>Elegir un .xlsx con solo dos columnas (Artículo, Valor) y un producto, y tocar &quot;Aceptar&quot;.</td></tr><tr><td>3</td><td>En la modificación de Pérez, elegir el de dos columnas y tocar &quot;Aceptar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el error en el catálogo, &quot;El catálogo tiene 1 problema:&quot; y &quot;El catálogo no tiene productos.&quot;, sin la ventana. Paso 2: &quot;El catálogo tiene 1 problema:&quot; y &quot;El catálogo debe tener al menos tres columnas: código, nombre y precio.&quot;, sin la ventana. Paso 3: el mismo error, el catálogo no cambia y se avisa al gerente (Catálogo rechazado y correo).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 37. Los errores de la ventana (D-964)

#### CP-1758 — Columnas sin elegir o repetidas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1758)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Columnas sin elegir o repetidas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los errores de los desplegables y que la ventana conserve lo elegido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-964</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Los archivos temporales, en una carpeta de prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos de Distribuidora Pérez S.R.L. (ventas@perez.com.ar); el catálogo, lista_perez.xlsx con los títulos &quot;Marca&quot;, &quot;Nombre&quot;, &quot;Cód. proveedor&quot;, (vacío) y &quot;Precio&quot; en la fila 1 (las columnas de la imagen del autor), y los productos Bahco / Destornillador Phillips Mango ergonómico PH3 / BH-2025 / (vacío) / 3450; Stanley / Destornillador Phillips Aislado 1000V PH1 / ST-1027 / (vacío) / 4110; Bahco / Llave combinada Acabado espejo 10mm / BH-4072 / (vacío) / 4410 (artículos del catálogo de ferretería de poblar_inventario, con códigos del proveedor). Cód. proveedor no es un título que el sistema reconozca; Nombre y Precio, sí.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la ventana, dejar el código en &quot;—&quot; y tocar &quot;Aceptar&quot;.</td></tr><tr><td>2</td><td>Dejar los tres en &quot;—&quot;.</td></tr><tr><td>3</td><td>Código 2, nombre 2 y precio 5.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Seleccione la columna del código.&quot;; el nombre sigue en 2 y el precio en 5. Paso 2: &quot;Seleccione la columna del código.&quot;, &quot;Seleccione la columna del nombre.&quot; y &quot;Seleccione la columna del precio.&quot;. Paso 3: &quot;Cada dato debe estar en una columna distinta.&quot;. En todos vuelve la ventana, con la tabla, y no se registra nada; los errores, arriba de la tabla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1759 — Un número que no es una columna del archivo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1759)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un número que no es una columna del archivo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un número de columna alterado se rechace.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-964; estándares de capas (datos que el usuario no debe elegir)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Los archivos temporales, en una carpeta de prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos de Distribuidora Pérez S.R.L. (ventas@perez.com.ar); el catálogo, lista_perez.xlsx con los títulos &quot;Marca&quot;, &quot;Nombre&quot;, &quot;Cód. proveedor&quot;, (vacío) y &quot;Precio&quot; en la fila 1 (las columnas de la imagen del autor), y los productos Bahco / Destornillador Phillips Mango ergonómico PH3 / BH-2025 / (vacío) / 3450; Stanley / Destornillador Phillips Aislado 1000V PH1 / ST-1027 / (vacío) / 4110; Bahco / Llave combinada Acabado espejo 10mm / BH-4072 / (vacío) / 4410 (artículos del catálogo de ferretería de poblar_inventario, con códigos del proveedor). Cód. proveedor no es un título que el sistema reconozca; Nombre y Precio, sí.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Aceptar&quot; de la ventana con el código en 9 (el archivo tiene 5 columnas).</td></tr><tr><td>2</td><td>Enviarlo con el código en &quot;tres&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos: &quot;Seleccione la columna del código.&quot;; vuelve la ventana y no se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 38. Aceptar y Cancelar en la ventana (D-965)

#### CP-1760 — Aceptar en el alta abre la confirmación y registra con esas columnas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1760)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar en el alta abre la confirmación y registra con esas columnas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con las columnas elegidas, se siga a la confirmación y se registre el catálogo leído con ellas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28; D-963, D-965</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Los archivos temporales, en una carpeta de prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos de Distribuidora Pérez S.R.L. (ventas@perez.com.ar); el catálogo, lista_perez.xlsx con los títulos &quot;Marca&quot;, &quot;Nombre&quot;, &quot;Cód. proveedor&quot;, (vacío) y &quot;Precio&quot; en la fila 1 (las columnas de la imagen del autor), y los productos Bahco / Destornillador Phillips Mango ergonómico PH3 / BH-2025 / (vacío) / 3450; Stanley / Destornillador Phillips Aislado 1000V PH1 / ST-1027 / (vacío) / 4110; Bahco / Llave combinada Acabado espejo 10mm / BH-4072 / (vacío) / 4410 (artículos del catálogo de ferretería de poblar_inventario, con códigos del proveedor). Cód. proveedor no es un título que el sistema reconozca; Nombre y Precio, sí.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la ventana, elegir código 3 (nombre 2 y precio 5 ya elegidos) y tocar &quot;Aceptar&quot;.</td></tr><tr><td>2</td><td>Tocar &quot;Aceptar&quot; en la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la confirmación del alta, con &quot;Catálogo lista_perez.xlsx: 3 productos (3 nuevos).&quot;; no se registra nada. Paso 2: queda Pérez con su catálogo BH-2025 (Destornillador Phillips Mango ergonómico PH3, 3450,00), ST-1027 (Destornillador Phillips Aislado 1000V PH1, 4110,00) y BH-4072 (Llave combinada Acabado espejo 10mm, 4410,00); el archivo guardado y el temporal borrado; se anuncian el alta y la actualización del catálogo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1761 — Aceptar en la modificación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1761)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar en la modificación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la modificación con las columnas elegidas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-29; D-963, D-965</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Los archivos temporales, en una carpeta de prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Pérez con su primer catálogo, lista_perez.xlsx, cargado el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00). El archivo de ejemplo.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la modificación de Pérez, elegir el archivo de ejemplo, elegir código 3 y aceptar la ventana.</td></tr><tr><td>2</td><td>Tocar &quot;Aceptar&quot; en la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la confirmación de la modificación, con el resumen del catálogo (3 productos, 3 nuevos). Paso 2: el catálogo de Pérez queda con BH-2025, ST-1027 y BH-4072, además de los que ya tenía (D-952); se anuncia la modificación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1762 — Problemas en las filas después de elegir las columnas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1762)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Problemas en las filas después de elegir las columnas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el archivo tiene problemas con las columnas elegidas, se rechace como cualquier catálogo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 y CU-29 excepción 4a; D-965</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Los archivos temporales, en una carpeta de prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Pérez con su primer catálogo, lista_perez.xlsx, cargado el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00). El archivo de ejemplo, con el precio de ST-1027 en -5; datos válidos de un proveedor nuevo para el alta.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En el alta, con el precio de ST-1027 en -5, elegir código 3 y aceptar la ventana.</td></tr><tr><td>2</td><td>En la modificación de Pérez, lo mismo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana del alta, con los datos cargados y el error en el catálogo (&quot;El catálogo tiene 1 problema:&quot;, &quot;Fila 3: el precio no puede ser negativo.&quot;); sin alta, sin temporal, sin anuncio ni correo. Paso 2: la ventana de la modificación con el mismo error; el proveedor y su catálogo no cambian; se anuncia, solo para el gerente, Catálogo rechazado, y se le manda el correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1763 — Cancelar vuelve al formulario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1763)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar vuelve al formulario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Cancelar de la ventana vuelva al formulario con los datos y borre el temporal.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-965</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Los archivos temporales, en una carpeta de prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Pérez con su primer catálogo, lista_perez.xlsx, cargado el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00). El archivo de ejemplo; datos válidos de un proveedor nuevo para el alta.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En el alta, en la ventana de las columnas, tocar &quot;Cancelar&quot;.</td></tr><tr><td>2</td><td>En la modificación de Pérez, con el nombre &quot;Pérez Mayorista&quot;, tocar &quot;Cancelar&quot; en la ventana.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el formulario del alta con los datos de Pérez y sin archivo; el temporal borrado; nada registrado ni anunciado. Paso 2: el formulario de la modificación con &quot;Pérez Mayorista&quot;; el proveedor y su catálogo no cambian; sin aviso al gerente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1764 — Una referencia alterada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1764)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una referencia alterada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la referencia al temporal de la ventana no se pueda alterar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-965; estándares de capas</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Los archivos temporales, en una carpeta de prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos de Distribuidora Pérez S.R.L. (ventas@perez.com.ar); el catálogo, lista_perez.xlsx con los títulos &quot;Marca&quot;, &quot;Nombre&quot;, &quot;Cód. proveedor&quot;, (vacío) y &quot;Precio&quot; en la fila 1 (las columnas de la imagen del autor), y los productos Bahco / Destornillador Phillips Mango ergonómico PH3 / BH-2025 / (vacío) / 3450; Stanley / Destornillador Phillips Aislado 1000V PH1 / ST-1027 / (vacío) / 4110; Bahco / Llave combinada Acabado espejo 10mm / BH-4072 / (vacío) / 4410 (artículos del catálogo de ferretería de poblar_inventario, con códigos del proveedor). Cód. proveedor no es un título que el sistema reconozca; Nombre y Precio, sí.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Aceptar&quot; de la ventana con la referencia al temporal cambiada.</td></tr><tr><td>2</td><td>Enviar el &quot;Aceptar&quot; de la confirmación con la referencia de la ventana (sin las columnas elegidas).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos: el error &quot;El archivo del catálogo ya no está disponible: vuelva a elegirlo.&quot;, sin registrar nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 39. Las observaciones en la confirmación (D-966)

#### CP-1765 — Con observaciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1765)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Con observaciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la confirmación muestre las observaciones del catálogo, en el alta y en la modificación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28, CU-29; D-952, D-966</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Los archivos temporales, en una carpeta de prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Pérez con su primer catálogo, lista_perez.xlsx, cargado el 10/11/2026 a las 9:00: TOR001 (Caja de tornillos 6x40, 950,00), TOR002 (Caja de tornillos 8x60, 1200,50) y CEM001 (Bolsa de cemento 25 kg, 8200,00). Los productos de los catálogos de ejemplo en el inventario (Caja de tornillos 6x40, etc.); no hay ningún martillo, destornillador ni llave.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En el alta, elegir el archivo de ejemplo, elegir código 3 y aceptar la ventana.</td></tr><tr><td>2</td><td>En la modificación de Pérez, elegir un .xlsx con los títulos conocidos y las filas TOR001 / Caja de tornillos 6x40 / 950; TOR009 / Martillo carpintero 16 oz / 9800, y tocar &quot;Aceptar&quot;.</td></tr><tr><td>3</td><td>Aceptar la confirmación de la modificación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: debajo del resumen, &quot;Observaciones:&quot; y las tres líneas BH-2025 &quot;Destornillador Phillips Mango ergonómico PH3&quot;: sin código del sistema, ningún producto activo con ese nombre. (y las de ST-1027 y BH-4072). Paso 2: &quot;Observaciones:&quot; y TOR009 &quot;Martillo carpintero 16 oz&quot;: sin código del sistema, ningún producto activo con ese nombre. Paso 3: se avisa al gerente (Catálogo con observaciones y correo), como siempre.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1766 — Sin observaciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1766)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin observaciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la confirmación sin observaciones no cambie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-966</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Los archivos temporales, en una carpeta de prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos de Pérez; los productos de los catálogos de ejemplo en el inventario.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En el alta, elegir un catálogo con TOR001, TOR002 y CEM001 (todos en el inventario) y tocar &quot;Aceptar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La confirmación muestra el resumen del catálogo y no muestra &quot;Observaciones:&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1767 — Muchas observaciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1767)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Muchas observaciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se muestren todas las observaciones.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-966</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Los archivos temporales, en una carpeta de prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos de Pérez; un catálogo con los títulos conocidos y 12 productos (P01 a P12) que no están en el inventario.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En el alta, elegir un catálogo de 12 productos que no están en el inventario y tocar &quot;Aceptar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La confirmación muestra las 12 líneas de observaciones, en la lista que se desplaza dentro de la ventana.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 40. El recorrido completo con las columnas elegidas

#### CP-1768 — Del archivo con columnas desconocidas al catálogo cargado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1768)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Del archivo con columnas desconocidas al catálogo cargado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las etapas encajen: el alta con un archivo de títulos desconocidos abre la ventana, se eligen las columnas, la confirmación muestra el resumen y las observaciones, y al aceptar el catálogo queda cargado y se avisa al gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo: vistas, formularios, plantillas, modelos, lectura y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-27, CU-28; D-963 a D-966</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (Ricardo Lovera, gerente@gama.com). Los archivos temporales, en una carpeta de prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Datos válidos de Distribuidora Pérez S.R.L. (ventas@perez.com.ar); el catálogo, lista_perez.xlsx con los títulos &quot;Marca&quot;, &quot;Nombre&quot;, &quot;Cód. proveedor&quot;, (vacío) y &quot;Precio&quot; en la fila 1 (las columnas de la imagen del autor), y los productos Bahco / Destornillador Phillips Mango ergonómico PH3 / BH-2025 / (vacío) / 3450; Stanley / Destornillador Phillips Aislado 1000V PH1 / ST-1027 / (vacío) / 4110; Bahco / Llave combinada Acabado espejo 10mm / BH-4072 / (vacío) / 4410 (artículos del catálogo de ferretería de poblar_inventario, con códigos del proveedor). Cód. proveedor no es un título que el sistema reconozca; Nombre y Precio, sí. Ningún producto del inventario con esos nombres.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar &quot;Agregar proveedor&quot;, cargar los datos de Pérez, elegir el archivo de ejemplo y tocar &quot;Aceptar&quot;.</td></tr><tr><td>2</td><td>En la ventana de las columnas, elegir código 3 y tocar &quot;Aceptar&quot;.</td></tr><tr><td>3</td><td>Tocar &quot;Aceptar&quot; en la confirmación.</td></tr><tr><td>4</td><td>Abrir &quot;Ver catálogo&quot; de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana de las columnas. Paso 2: la confirmación, con el resumen y las observaciones. Paso 3: Pérez queda registrado con su catálogo; se anuncian el alta, la actualización del catálogo y las observaciones (con el correo al gerente). Paso 4: la ventana del catálogo muestra los dos destornilladores y la llave con sus códigos del proveedor y sus precios.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 41. El botón "Modificar catálogo manualmente" (D-971)

#### CP-1782 — El botón según el permiso y el estado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1782)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón según el permiso y el estado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica cuándo aparece el botón y dónde.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-971</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente y del empleado. Fecha y hora de referencia: 18/11/2026 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario: TOR001 &quot;Caja de tornillos 6x40&quot;, TOR002 &quot;Caja de tornillos 8x60&quot;, CEM001 &quot;Bolsa de cemento 25 kg&quot; y PIN002 &quot;Pincel de cerda 2 pulgadas&quot;, empaquetados activos; CLV001 &quot;Caja de clavos 2 pulgadas&quot;, empaquetado activo, con su fraccionado CLV001F; y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Pérez (Distribuidora Pérez S.R.L., activo) tiene el catálogo, cargado de lista_perez.xlsx: LT-01 (Caja de tornillos 6x40, TOR001, 950,00), LT-02 (Bolsa de cemento 25 kg, CEM001, 8200,00) y LT-04 (Pincel 2 pulgadas, sin código del sistema, 300,00). López Herramientas, activo, sin catálogo.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El gerente abre &quot;Ver catálogo&quot; de Pérez.</td></tr><tr><td>2</td><td>El empleado lo abre.</td></tr><tr><td>3</td><td>El gerente abre el de López, sin catálogo.</td></tr><tr><td>4</td><td>Se da de baja a Pérez y el gerente lo abre.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el botón &quot;Modificar catálogo manualmente&quot;, antes de &quot;Descargar&quot; y &quot;Cerrar&quot;. Pasos 2 a 4: sin el botón.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1783 — Sin el permiso, sin sesión, dado de baja o inexistente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1783)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso, sin sesión, dado de baja o inexistente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el servidor controle la modificación aunque el botón no esté.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-971</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente y del empleado. Fecha y hora de referencia: 18/11/2026 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario: TOR001 &quot;Caja de tornillos 6x40&quot;, TOR002 &quot;Caja de tornillos 8x60&quot;, CEM001 &quot;Bolsa de cemento 25 kg&quot; y PIN002 &quot;Pincel de cerda 2 pulgadas&quot;, empaquetados activos; CLV001 &quot;Caja de clavos 2 pulgadas&quot;, empaquetado activo, con su fraccionado CLV001F; y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Pérez (Distribuidora Pérez S.R.L., activo) tiene el catálogo, cargado de lista_perez.xlsx: LT-01 (Caja de tornillos 6x40, TOR001, 950,00), LT-02 (Bolsa de cemento 25 kg, CEM001, 8200,00) y LT-04 (Pincel 2 pulgadas, sin código del sistema, 300,00).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado pide el modo edición, la confirmación, volver y aplicar de Pérez.</td></tr><tr><td>2</td><td>Sin sesión, pide el modo edición.</td></tr><tr><td>3</td><td>El gerente pide el modo edición de Pérez dado de baja.</td></tr><tr><td>4</td><td>El gerente pide el modo edición de un proveedor que no existe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: en todos, &quot;No tiene acceso para modificar proveedores.&quot;; el catálogo no cambia. Paso 2: se pide iniciar sesión. Paso 3: &quot;El proveedor ya está dado de baja.&quot;. Paso 4: &quot;El proveedor no existe.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 42. El modo edición (D-972)

#### CP-1784 — El modo edición

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1784)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El modo edición</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la tabla editable y sus botones.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-972</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (tiene el permiso de modificar proveedores). Fecha y hora de referencia: 18/11/2026 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario: TOR001 &quot;Caja de tornillos 6x40&quot;, TOR002 &quot;Caja de tornillos 8x60&quot;, CEM001 &quot;Bolsa de cemento 25 kg&quot; y PIN002 &quot;Pincel de cerda 2 pulgadas&quot;, empaquetados activos; CLV001 &quot;Caja de clavos 2 pulgadas&quot;, empaquetado activo, con su fraccionado CLV001F; y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Pérez (Distribuidora Pérez S.R.L., activo) tiene el catálogo, cargado de lista_perez.xlsx: LT-01 (Caja de tornillos 6x40, TOR001, 950,00), LT-02 (Bolsa de cemento 25 kg, CEM001, 8200,00) y LT-04 (Pincel 2 pulgadas, sin código del sistema, 300,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar &quot;Modificar catálogo manualmente&quot; en el catálogo de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La tabla, ordenada por nombre (Bolsa de cemento 25 kg, Caja de tornillos 6x40, Pincel 2 pulgadas), con el código del proveedor como texto y los campos del código del sistema (vacío en LT-04), el nombre y el precio (950.00, etc.) con sus valores; los botones &quot;Aceptar&quot; y &quot;Cancelar&quot;, que vuelve a &quot;Ver catálogo&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 43. La confirmación (D-972)

#### CP-1785 — Aceptar pide la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1785)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar pide la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la confirmación con una línea por fila cambiada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-972</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (tiene el permiso de modificar proveedores). Fecha y hora de referencia: 18/11/2026 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario: TOR001 &quot;Caja de tornillos 6x40&quot;, TOR002 &quot;Caja de tornillos 8x60&quot;, CEM001 &quot;Bolsa de cemento 25 kg&quot; y PIN002 &quot;Pincel de cerda 2 pulgadas&quot;, empaquetados activos; CLV001 &quot;Caja de clavos 2 pulgadas&quot;, empaquetado activo, con su fraccionado CLV001F; y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Pérez (Distribuidora Pérez S.R.L., activo) tiene el catálogo, cargado de lista_perez.xlsx: LT-01 (Caja de tornillos 6x40, TOR001, 950,00), LT-02 (Bolsa de cemento 25 kg, CEM001, 8200,00) y LT-04 (Pincel 2 pulgadas, sin código del sistema, 300,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar LT-01 a 990,00 y LT-04 con PIN002 y el nombre &quot;Pincel de cerda 2 pulgadas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;¿Está seguro de que quiere modificar el catálogo de Distribuidora Pérez S.R.L.?&quot;, con &quot;LT-01: precio 950,00 → 990,00&quot; y &quot;LT-04: código del sistema — → PIN002; nombre &quot;Pincel 2 pulgadas&quot; → &quot;Pincel de cerda 2 pulgadas&quot;&quot;; los botones &quot;Aceptar&quot; y &quot;Cancelar&quot;; ocultos, los datos enviados. No se guarda nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1786 — Sin cambios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1786)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin cambios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pida la confirmación sin cambios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-972</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (tiene el permiso de modificar proveedores). Fecha y hora de referencia: 18/11/2026 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario: TOR001 &quot;Caja de tornillos 6x40&quot;, TOR002 &quot;Caja de tornillos 8x60&quot;, CEM001 &quot;Bolsa de cemento 25 kg&quot; y PIN002 &quot;Pincel de cerda 2 pulgadas&quot;, empaquetados activos; CLV001 &quot;Caja de clavos 2 pulgadas&quot;, empaquetado activo, con su fraccionado CLV001F; y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Pérez (Distribuidora Pérez S.R.L., activo) tiene el catálogo, cargado de lista_perez.xlsx: LT-01 (Caja de tornillos 6x40, TOR001, 950,00), LT-02 (Bolsa de cemento 25 kg, CEM001, 8200,00) y LT-04 (Pincel 2 pulgadas, sin código del sistema, 300,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar LT-01 con sus mismos datos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El modo edición con &quot;No se modificó ninguna fila.&quot;; sin la confirmación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1787 — Cancelar de la confirmación vuelve con lo cargado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1787)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar de la confirmación vuelve con lo cargado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Cancelar de la confirmación vuelva al modo edición con los cambios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-972</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (tiene el permiso de modificar proveedores). Fecha y hora de referencia: 18/11/2026 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario: TOR001 &quot;Caja de tornillos 6x40&quot;, TOR002 &quot;Caja de tornillos 8x60&quot;, CEM001 &quot;Bolsa de cemento 25 kg&quot; y PIN002 &quot;Pincel de cerda 2 pulgadas&quot;, empaquetados activos; CLV001 &quot;Caja de clavos 2 pulgadas&quot;, empaquetado activo, con su fraccionado CLV001F; y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Pérez (Distribuidora Pérez S.R.L., activo) tiene el catálogo, cargado de lista_perez.xlsx: LT-01 (Caja de tornillos 6x40, TOR001, 950,00), LT-02 (Bolsa de cemento 25 kg, CEM001, 8200,00) y LT-04 (Pincel 2 pulgadas, sin código del sistema, 300,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación con LT-01 a 990,00 y tocar &quot;Cancelar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El modo edición, con LT-01 a 990.00; el catálogo no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 44. Los errores y el catálogo que cambia (D-973)

#### CP-1788 — Errores en las filas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1788)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Errores en las filas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los errores se muestren en su fila y no se guarde nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-970, D-973</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (tiene el permiso de modificar proveedores). Fecha y hora de referencia: 18/11/2026 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario: TOR001 &quot;Caja de tornillos 6x40&quot;, TOR002 &quot;Caja de tornillos 8x60&quot;, CEM001 &quot;Bolsa de cemento 25 kg&quot; y PIN002 &quot;Pincel de cerda 2 pulgadas&quot;, empaquetados activos; CLV001 &quot;Caja de clavos 2 pulgadas&quot;, empaquetado activo, con su fraccionado CLV001F; y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Pérez (Distribuidora Pérez S.R.L., activo) tiene el catálogo, cargado de lista_perez.xlsx: LT-01 (Caja de tornillos 6x40, TOR001, 950,00), LT-02 (Bolsa de cemento 25 kg, CEM001, 8200,00) y LT-04 (Pincel 2 pulgadas, sin código del sistema, 300,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar LT-04 con el código ZZZ999 y LT-01 con el nombre vacío.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El modo edición, con &quot;El código no existe en el inventario.&quot; en LT-04 y &quot;El nombre es obligatorio.&quot; en LT-01, y lo cargado; el catálogo no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1789 — El catálogo cambió mientras se editaba

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1789)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El catálogo cambió mientras se editaba</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pise un cambio que llegó por otro lado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-973</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (tiene el permiso de modificar proveedores). Fecha y hora de referencia: 18/11/2026 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario: TOR001 &quot;Caja de tornillos 6x40&quot;, TOR002 &quot;Caja de tornillos 8x60&quot;, CEM001 &quot;Bolsa de cemento 25 kg&quot; y PIN002 &quot;Pincel de cerda 2 pulgadas&quot;, empaquetados activos; CLV001 &quot;Caja de clavos 2 pulgadas&quot;, empaquetado activo, con su fraccionado CLV001F; y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Pérez (Distribuidora Pérez S.R.L., activo) tiene el catálogo, cargado de lista_perez.xlsx: LT-01 (Caja de tornillos 6x40, TOR001, 950,00), LT-02 (Bolsa de cemento 25 kg, CEM001, 8200,00) y LT-04 (Pincel 2 pulgadas, sin código del sistema, 300,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el modo edición; cargar a Pérez un catálogo con LT-01 a 1000; enviar LT-01 a 990,00 (lo mostrado, 950,00) y aceptar la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El modo edición con &quot;El catálogo cambió mientras lo editaba: revise los datos y vuelva a confirmar.&quot;, con LT-01 a 1000.00; LT-01 sigue a 1000,00.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1790 — Datos alterados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1790)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos alterados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que lo enviado alterado no se guarde.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-973; estándares de capas</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (tiene el permiso de modificar proveedores). Fecha y hora de referencia: 18/11/2026 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario: TOR001 &quot;Caja de tornillos 6x40&quot;, TOR002 &quot;Caja de tornillos 8x60&quot;, CEM001 &quot;Bolsa de cemento 25 kg&quot; y PIN002 &quot;Pincel de cerda 2 pulgadas&quot;, empaquetados activos; CLV001 &quot;Caja de clavos 2 pulgadas&quot;, empaquetado activo, con su fraccionado CLV001F; y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Pérez (Distribuidora Pérez S.R.L., activo) tiene el catálogo, cargado de lista_perez.xlsx: LT-01 (Caja de tornillos 6x40, TOR001, 950,00), LT-02 (Bolsa de cemento 25 kg, CEM001, 8200,00) y LT-04 (Pincel 2 pulgadas, sin código del sistema, 300,00).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar la fila LT-99, que no es del catálogo.</td></tr><tr><td>2</td><td>Enviar dos filas y solo un precio.</td></tr><tr><td>3</td><td>Enviar dos veces la fila LT-01 (agregado por la mutación 17, aprobado por el autor, respuesta 474).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los tres: el modo edición con &quot;El catálogo cambió mientras lo editaba: revise los datos y vuelva a confirmar.&quot;; el catálogo no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 45. El registro (D-974)

#### CP-1791 — Aceptar registra y anuncia

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1791)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar registra y anuncia</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el registro, el mensaje y el anuncio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-970, D-974</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (tiene el permiso de modificar proveedores). Fecha y hora de referencia: 18/11/2026 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario: TOR001 &quot;Caja de tornillos 6x40&quot;, TOR002 &quot;Caja de tornillos 8x60&quot;, CEM001 &quot;Bolsa de cemento 25 kg&quot; y PIN002 &quot;Pincel de cerda 2 pulgadas&quot;, empaquetados activos; CLV001 &quot;Caja de clavos 2 pulgadas&quot;, empaquetado activo, con su fraccionado CLV001F; y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Pérez (Distribuidora Pérez S.R.L., activo) tiene el catálogo, cargado de lista_perez.xlsx: LT-01 (Caja de tornillos 6x40, TOR001, 950,00), LT-02 (Bolsa de cemento 25 kg, CEM001, 8200,00) y LT-04 (Pincel 2 pulgadas, sin código del sistema, 300,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación con LT-01 a 990,00 y tocar &quot;Aceptar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla se recarga con &quot;Catálogo de &quot;Distribuidora Pérez S.R.L.&quot; modificado con éxito.&quot;; LT-01 queda a 990,00; se anuncia &quot;Modificación manual de catálogo&quot; con &quot;Distribuidora Pérez S.R.L.: 1 fila (LT-01)&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1792 — Falla inesperada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1792)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una falla no guarde nada y se anuncie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-974</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (tiene el permiso de modificar proveedores). Fecha y hora de referencia: 18/11/2026 10:00. Hay un oyente de prueba en el anuncio de operaciones. El guardado de las filas falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario: TOR001 &quot;Caja de tornillos 6x40&quot;, TOR002 &quot;Caja de tornillos 8x60&quot;, CEM001 &quot;Bolsa de cemento 25 kg&quot; y PIN002 &quot;Pincel de cerda 2 pulgadas&quot;, empaquetados activos; CLV001 &quot;Caja de clavos 2 pulgadas&quot;, empaquetado activo, con su fraccionado CLV001F; y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Pérez (Distribuidora Pérez S.R.L., activo) tiene el catálogo, cargado de lista_perez.xlsx: LT-01 (Caja de tornillos 6x40, TOR001, 950,00), LT-02 (Bolsa de cemento 25 kg, CEM001, 8200,00) y LT-04 (Pincel 2 pulgadas, sin código del sistema, 300,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación con LT-01 a 990,00 y tocar &quot;Aceptar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla se recarga con &quot;No se pudo modificar el catálogo.&quot;; LT-01 sigue a 950,00; se anuncia &quot;Modificación manual de catálogo&quot; como falla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 46. El recorrido completo de la edición manual

#### CP-1793 — De la edición manual al gráfico de precios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1793)</th></tr>
<tr><th align="left">Título</th><td colspan="2">De la edición manual al gráfico de precios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las etapas encajen: una fila vinculada a mano aparece en el gráfico de su producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo: vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-36, CU-38, CU-39; D-970 a D-974</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente (tiene el permiso de modificar proveedores). Fecha y hora de referencia: 18/11/2026 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario: TOR001 &quot;Caja de tornillos 6x40&quot;, TOR002 &quot;Caja de tornillos 8x60&quot;, CEM001 &quot;Bolsa de cemento 25 kg&quot; y PIN002 &quot;Pincel de cerda 2 pulgadas&quot;, empaquetados activos; CLV001 &quot;Caja de clavos 2 pulgadas&quot;, empaquetado activo, con su fraccionado CLV001F; y TOR009 &quot;Caja de tornillos 4x30&quot;, dado de baja. Pérez (Distribuidora Pérez S.R.L., activo) tiene el catálogo, cargado de lista_perez.xlsx: LT-01 (Caja de tornillos 6x40, TOR001, 950,00), LT-02 (Bolsa de cemento 25 kg, CEM001, 8200,00) y LT-04 (Pincel 2 pulgadas, sin código del sistema, 300,00).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir &quot;Ver catálogo&quot; de Pérez y tocar &quot;Modificar catálogo manualmente&quot;.</td></tr><tr><td>2</td><td>Poner a LT-04 el código PIN002 y tocar &quot;Aceptar&quot;.</td></tr><tr><td>3</td><td>Tocar &quot;Aceptar&quot; en la confirmación.</td></tr><tr><td>4</td><td>En la pestaña del gráfico, buscar &quot;pincel&quot; y elegir PIN002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: la confirmación con la línea de LT-04. Paso 3: la pantalla se recarga con el mensaje de éxito. Paso 4: el gráfico de PIN002 muestra a Distribuidora Pérez S.R.L. con $ 300,00.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 47. La pestaña con el estado nuevo (D-981)

#### CP-1805 — La pestaña cierra las vencidas al abrirse

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1805)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pestaña cierra las vencidas al abrirse</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pestaña no muestre una consulta vencida como pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-977, D-981</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente y del empleado. Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La consulta manual CON-00000001 del gerente (gerente@gama.com), creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, a los dos, con los correos enviados. Respondió solo Pérez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 20/11/2026 a las 10:31, abrir la pestaña de las consultas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">CON-00000001 se ve Respondida, con &quot;Ver&quot;; se anunció &quot;Respuestas de consulta listas&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1806 — El filtro y Ver con Respondida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1806)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El filtro y Ver con Respondida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el filtro con el estado nuevo y el botón Ver.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-981</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente y del empleado. Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot;, &quot;López Herramientas&quot;, &quot;Aguirre Hnos.&quot;, &quot;Sosa Herramientas&quot; y &quot;Ruiz Materiales&quot;. La consulta manual CON-00000001 del gerente (gerente@gama.com), creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, a los cinco, con los correos enviados. Ya respondieron: López, MAR001 a 1400,00 y CLV001 a 950,00 (total 32.750,00); Pérez, MAR001 a 1500,00 y CLV001 a 900,50 (34.502,50); Aguirre, MAR001 a 1000,00 y CLV001 no disponible (20.000,00); Sosa, nada disponible. Ruiz no respondió. La consulta está Respondida.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por Respondida.</td></tr><tr><td>2</td><td>Mirar la fila de CON-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: solo CON-00000001. Paso 2: &quot;Ver&quot; es un botón que abre el análisis (la dirección de respuestas_consulta).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 48. La ventana del análisis (D-982)

#### CP-1807 — El análisis

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1807)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El análisis</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana del análisis, como la del gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-34 paso 2, secuencia alternativa 1; D-978, D-982</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente y del empleado. Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot;, &quot;López Herramientas&quot;, &quot;Aguirre Hnos.&quot;, &quot;Sosa Herramientas&quot; y &quot;Ruiz Materiales&quot;. La consulta manual CON-00000001 del gerente (gerente@gama.com), creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, a los cinco, con los correos enviados. Ya respondieron: López, MAR001 a 1400,00 y CLV001 a 950,00 (total 32.750,00); Pérez, MAR001 a 1500,00 y CLV001 a 900,50 (34.502,50); Aguirre, MAR001 a 1000,00 y CLV001 no disponible (20.000,00); Sosa, nada disponible. Ruiz no respondió. También se le consultó a Molina Hnos., pero no se le pudo enviar el correo. La consulta está Respondida.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El gerente toca &quot;Ver&quot; de CON-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Respuestas de la consulta CON-00000001&quot;; &quot;Creada el 18/11/2026 a las 10:30 · Respondieron 4 de 5 proveedores&quot;; las filas López Herramientas (2 de 2, $ 32.750,00, &quot;Mejor oferta&quot;), Distribuidora Pérez S.R.L. (2 de 2, $ 34.502,50) y Aguirre Hnos. (1 de 2, $ 20.000,00); en el detalle de López, &quot;Martillo carpintero (MAR001): 20 × $ 1.400,00 = $ 28.000,00&quot; y &quot;Caja de clavos 2 pulgadas (CLV001): 5 × $ 950,00 = $ 4.750,00&quot;; en el de Aguirre, &quot;Caja de clavos 2 pulgadas (CLV001): no disponible&quot;; &quot;Sin oferta: Sosa Herramientas&quot;; &quot;No respondieron: Ruiz Materiales&quot;; &quot;No se les pudo enviar el correo: Molina Hnos.&quot;; los botones &quot;Finalizar consulta&quot; y &quot;Cerrar&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1808 — Sin el botón de finalizar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1808)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el botón de finalizar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica cuándo no aparece &quot;Finalizar consulta&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-982</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente y del empleado. Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot;, &quot;López Herramientas&quot;, &quot;Aguirre Hnos.&quot;, &quot;Sosa Herramientas&quot; y &quot;Ruiz Materiales&quot;. La consulta manual CON-00000001 del gerente (gerente@gama.com), creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, a los cinco, con los correos enviados. Ya respondieron: López, MAR001 a 1400,00 y CLV001 a 950,00 (total 32.750,00); Pérez, MAR001 a 1500,00 y CLV001 a 900,50 (34.502,50); Aguirre, MAR001 a 1000,00 y CLV001 no disponible (20.000,00); Sosa, nada disponible. Ruiz no respondió. La consulta está Respondida; CON-00000002, igual, Finalizada.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado abre el análisis de CON-00000001 (Respondida).</td></tr><tr><td>2</td><td>El gerente abre el de una finalizada.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos, el análisis sin &quot;Finalizar consulta&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1809 — Sin ofertas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1809)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin ofertas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el análisis de una consulta sin ofertas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-982</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente y del empleado. Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La consulta manual CON-00000001 del gerente (gerente@gama.com), creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, a los dos, con los correos enviados. Los dos respondieron sin nada disponible: la consulta se finalizó sola.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el análisis de CON-00000001, finalizada sin ofertas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;No hay ofertas para esta consulta.&quot;, sin la tabla; &quot;Sin oferta: Distribuidora Pérez S.R.L., López Herramientas&quot;; sin &quot;Finalizar consulta&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1810 — Lo que no se puede ver

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1810)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que no se puede ver</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el permiso y las consultas sin análisis.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-982, D-984</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente y del empleado. Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La consulta manual CON-00000001 del gerente (gerente@gama.com), creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, a los dos, con los correos enviados. CON-00000001 pendiente (no vencida) y CON-00000002 errónea.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin el permiso de ver proveedores, pedir el análisis.</td></tr><tr><td>2</td><td>Sin sesión.</td></tr><tr><td>3</td><td>Pedir el de una consulta que no existe.</td></tr><tr><td>4</td><td>Pedir el de una pendiente.</td></tr><tr><td>5</td><td>Pedir el de una errónea.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;No tiene acceso a los proveedores.&quot;. Paso 2: se pide iniciar sesión. Paso 3: &quot;La consulta no existe.&quot;. Pasos 4 y 5: &quot;La consulta todavía no tiene respuestas para analizar.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 49. Finalizar (D-983)

#### CP-1811 — Finalizar la consulta desde la pantalla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1811)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Finalizar la consulta desde la pantalla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la confirmación, la finalización, el mensaje, el anuncio y los controles.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-34 pasos 3 y 4; D-979, D-983, D-984</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente y del empleado. Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot;, &quot;López Herramientas&quot;, &quot;Aguirre Hnos.&quot;, &quot;Sosa Herramientas&quot; y &quot;Ruiz Materiales&quot;. La consulta manual CON-00000001 del gerente (gerente@gama.com), creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con 20 MAR001 y 5 CLV001, a los cinco, con los correos enviados. Ya respondieron: López, MAR001 a 1400,00 y CLV001 a 950,00 (total 32.750,00); Pérez, MAR001 a 1500,00 y CLV001 a 900,50 (34.502,50); Aguirre, MAR001 a 1000,00 y CLV001 no disponible (20.000,00); Sosa, nada disponible. Ruiz no respondió. La consulta está Respondida.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El gerente toca &quot;Finalizar consulta&quot;.</td></tr><tr><td>2</td><td>Toca &quot;Aceptar&quot;.</td></tr><tr><td>3</td><td>Pide de nuevo aplicar la finalización.</td></tr><tr><td>4</td><td>El empleado pide la confirmación y aplicar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;¿Está seguro de que quiere finalizar la consulta CON-00000001? No se va a realizar ningún pedido.&quot;; no cambia nada. Paso 2: la pantalla se recarga con &quot;Consulta &quot;CON-00000001&quot; finalizada con éxito.&quot;; queda Finalizada; se anuncia &quot;Consulta finalizada&quot;. Paso 3: &quot;La consulta ya no se puede finalizar: no está respondida.&quot;. Paso 4: &quot;No tiene acceso para realizar consultas de disponibilidad.&quot;; no cambia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


#### CP-1813 — Una falla inesperada al finalizar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1813)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una falla inesperada al finalizar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una falla al finalizar no cambie nada, se informe y se anuncie como falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-983; respuesta del autor 496</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente. Fecha y hora de referencia: 20/11/2026 10:31. Hay un oyente de prueba en el anuncio de operaciones. El guardado de la consulta falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">CON-00000001 Respondida (la de CP-1807).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar Aceptar en la confirmación de Finalizar consulta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla se recarga con No se pudo finalizar la consulta.; la consulta sigue Respondida; se anuncia Consulta finalizada como falla, con CON-00000001 y el error.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 50. El recorrido completo de CU-34

#### CP-1812 — Recorrido completo de la comparación de respuestas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1812)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de la comparación de respuestas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la comparación de principio a fin: los proveedores responden por sus enlaces, la consulta se cierra y avisa, el análisis muestra la mejor oferta y el gerente la finaliza.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos, tareas y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-34; RF-07; D-975 a D-984</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente y del empleado. Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. No hay consultas.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El gerente hace la consulta por sus ventanas (20 MAR001 y 5 CLV001 a Pérez y a López).</td></tr><tr><td>2</td><td>Pérez y López responden por los enlaces de sus correos.</td></tr><tr><td>3</td><td>El gerente abre la pestaña de las consultas y toca &quot;Ver&quot;.</td></tr><tr><td>4</td><td>Toca &quot;Finalizar consulta&quot; y &quot;Aceptar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: la consulta queda Respondida; se anuncia &quot;Respuestas de consulta listas&quot; y le llega el correo al gerente. Paso 3: CON-00000001 Respondida; el análisis muestra a López Herramientas como mejor oferta. Paso 4: queda Finalizada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 51. Los pendientes del proveedor (D-985)

#### CP-1814 — Los pendientes del proveedor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1814)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los pendientes del proveedor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de los pendientes, con las consultas en los tres casos de respuesta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-37 pasos 1 a 4, secuencia alternativa 3; D-975, D-985, D-1029</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente (Gabriela Gómez, gerente@gama.com) y del empleado. Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. También &quot;Ferretera Gómez&quot;, dado de baja. CON-00000001, manual del gerente, creada el 18/11/2026 a las 10:30, a Pérez y López, con los correos enviados: Pérez respondió el 19/11/2026 a las 08:00; está Pendiente. CON-00000002, manual, creada el 16/11/2026 a las 09:00, a Pérez y López: solo López respondió, con oferta; está Respondida. CON-00000003, automática, creada el 19/11/2026 a las 07:00, a Pérez (no se le pudo enviar el correo) y a López; está Pendiente. CON-00000004, a Pérez, Finalizada. CON-00000005, solo a López, Pendiente. No hay pedidos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado toca &quot;Ver pendientes&quot; de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Pendientes de Distribuidora Pérez S.R.L.&quot;. En &quot;Consultas de disponibilidad pendientes&quot;, las columnas Código, Fecha, Estado y Su respuesta, y las filas, en este orden: CON-00000001, 18/11/2026 10:30, Pendiente, &quot;Respondió el 19/11/2026 a las 08:00&quot;; CON-00000002, 16/11/2026 09:00, Respondida, &quot;Sin responder&quot;; CON-00000003, 19/11/2026 07:00, Pendiente, &quot;No se le pudo enviar el correo&quot;; cada una con un botón &quot;Ver&quot; que abre la ventana de esa consulta. No están CON-00000004 ni CON-00000005. En &quot;Pedidos pendientes&quot;, &quot;No hay pedidos pendientes.&quot;. La X y &quot;Cerrar&quot;. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1815 — Con pedidos pendientes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1815)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Con pedidos pendientes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la tabla de los pedidos pendientes del proveedor, con pedidos reales, y que su botón &quot;Ver&quot; abra la ventana del pedido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-37 pasos 3 y 4, secuencia alternativa 2; CU-105; D-985, D-1027 a D-1029</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente (Gabriela Gómez, gerente@gama.com) y del empleado. Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. No hay consultas. La gerente Gabriela Gómez (gerente@gama.com). Pedidos de la gerente a Pérez: PED-00000003, Pendiente, creado el 19/11/2026 a las 08:15, con 5 CLV001; PED-00000001, Pendiente, creado el 18/11/2026 a las 10:30, con 20 MAR001; PED-00000002, Recibido. A López, PED-00000004, Pendiente.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado toca &quot;Ver pendientes&quot; de Pérez.</td></tr><tr><td>2</td><td>Toca &quot;Ver&quot; de PED-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: en &quot;Pedidos pendientes&quot;, las columnas Código, Fecha y hora de creación y Estado, y las filas, en este orden: PED-00000001, 18/11/2026 10:30, Pendiente; PED-00000003, 19/11/2026 08:15, Pendiente; cada una con un botón &quot;Ver&quot; que abre la ventana de ese pedido. No están PED-00000002 ni PED-00000004, ni &quot;No hay pedidos pendientes.&quot;, ni los botones &quot;Confirmar llegada&quot; y &quot;Rechazar pedido&quot;. En &quot;Consultas de disponibilidad pendientes&quot;, &quot;No hay consultas de disponibilidad pendientes.&quot;. Paso 2: la ventana &quot;Pedido PED-00000001&quot;, con 20 MAR001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1816 — Sin nada pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1816)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin nada pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las dos secuencias alternativas juntas, también con un proveedor dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-37 secuencias alternativas 2 y 3; D-985, D-1029</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente (Gabriela Gómez, gerente@gama.com) y del empleado. Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. También &quot;Ferretera Gómez&quot;, dado de baja. CON-00000001, solo a López, Pendiente. No hay pedidos.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado toca &quot;Ver pendientes&quot; de Pérez.</td></tr><tr><td>2</td><td>Toca &quot;Ver pendientes&quot; de Ferretera Gómez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos: &quot;No hay consultas de disponibilidad pendientes.&quot; y &quot;No hay pedidos pendientes.&quot;; en el paso 2, el título &quot;Pendientes de Ferretera Gómez&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1817 — La ventana cierra las vencidas al abrirse

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1817)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana cierra las vencidas al abrirse</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los pendientes no muestren una consulta vencida como pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-977, D-985</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente (Gabriela Gómez, gerente@gama.com) y del empleado. Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. CON-00000001, manual del gerente, creada el 17/11/2026 a las 08:00 (vence el 19/11/2026 a las 08:00), a Pérez y López, con los correos enviados: Pérez respondió con oferta y López no; sigue Pendiente.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 19/11/2026 a las 09:00, el empleado toca &quot;Ver pendientes&quot; de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La fila de CON-00000001 dice Respondida; se anunció &quot;Respuestas de consulta listas&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1818 — Lo que no se puede ver de los pendientes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1818)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que no se puede ver de los pendientes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el servidor controle la ventana de los pendientes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-985, D-987</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente (Gabriela Gómez, gerente@gama.com) y del empleado, y la de un cajero (un rol sin el permiso de ver proveedores). Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El cajero pide los pendientes de Pérez.</td></tr><tr><td>2</td><td>Sin sesión, los pide.</td></tr><tr><td>3</td><td>El empleado pide los de un proveedor que no existe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;No tiene acceso a los proveedores.&quot;. Paso 2: se pide iniciar sesión. Paso 3: &quot;El proveedor no existe.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1922 — Ver un pedido sin el permiso de ver pedidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1922)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ver un pedido sin el permiso de ver pedidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Ver&quot; de un pedido se muestre siempre y que el servidor controle el permiso de la ventana del pedido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-37 paso 4; D-1017, D-1027, D-1029</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión de un cajero (los permisos del empleado menos el de ver pedidos: tiene el de ver proveedores). Fecha y hora de referencia: 19/11/2026 09:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. La gerente Gabriela Gómez (gerente@gama.com). PED-00000001 de la gerente a Pérez, Pendiente, creado el 18/11/2026 a las 10:30, con 20 MAR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El cajero toca &quot;Ver pendientes&quot; de Pérez.</td></tr><tr><td>2</td><td>Toca &quot;Ver&quot; de PED-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la fila de PED-00000001, con su botón &quot;Ver&quot;. Paso 2: la ventana de aviso &quot;No tiene acceso a los pedidos.&quot;, sin los datos del pedido.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 52. La ventana de la consulta (D-986)

#### CP-1819 — La consulta manual

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1819)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La consulta manual</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de una consulta manual: los datos, los productos y los proveedores.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-41 pasos 1 a 4; D-986</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente (Gabriela Gómez, gerente@gama.com) y del empleado. Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. También &quot;Aguirre Hnos.&quot; y &quot;Molina Hnos.&quot;, activos. CON-00000001, manual del gerente, creada el 18/11/2026 a las 10:30 (vence el 20/11/2026 a las 10:30), con el mensaje &quot;Necesitamos reponer para el fin de semana&quot;, con 20 MAR001 y 5 CLV001 (cargados en ese orden), a Pérez, López, Molina y Aguirre (en ese orden): a Molina no se le pudo enviar el correo; Pérez respondió el 19/11/2026 a las 08:00 y Aguirre a las 08:30; López no respondió. Está Pendiente.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado toca &quot;Ver consulta&quot; de CON-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Consulta CON-00000001&quot;; &quot;Creada el 18/11/2026 a las 10:30 por Gabriela Gómez&quot;; &quot;Estado: Pendiente&quot;; &quot;Vencimiento: 20/11/2026 10:30&quot;; &quot;Mensaje: Necesitamos reponer para el fin de semana&quot;. En &quot;Productos consultados&quot;, las columnas Producto y Cantidad, y las filas &quot;Caja de clavos 2 pulgadas (CLV001)&quot; 5 y &quot;Martillo carpintero (MAR001)&quot; 20, en ese orden. En &quot;Proveedores consultados&quot;, las columnas Proveedor y Respuesta, y las filas, en este orden: Aguirre Hnos., &quot;Respondió el 19/11/2026 a las 08:30&quot;; Distribuidora Pérez S.R.L., &quot;Respondió el 19/11/2026 a las 08:00&quot;; López Herramientas, &quot;Sin responder&quot;; Molina Hnos., &quot;No se le pudo enviar el correo&quot;. Solo la X y &quot;Cerrar&quot;. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1820 — La consulta automática

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1820)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La consulta automática</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los datos de una consulta automática.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-41 pasos 1 a 4; D-986</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente (Gabriela Gómez, gerente@gama.com) y del empleado. Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. CON-00000002, automática, creada el 19/11/2026 a las 07:00 (vence el 21/11/2026 a las 07:00), con 10 CLV001, solo a López, con el correo enviado; está Pendiente.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado toca &quot;Ver consulta&quot; de CON-00000002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Creada el 19/11/2026 a las 07:00 (automática)&quot;; &quot;Estado: Pendiente&quot;; &quot;Vencimiento: 21/11/2026 07:00&quot;; sin &quot;Mensaje:&quot;; el producto &quot;Caja de clavos 2 pulgadas (CLV001)&quot; 10; López Herramientas, &quot;Sin responder&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1821 — La ventana cierra las vencidas al abrirse

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1821)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana cierra las vencidas al abrirse</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana no muestre una consulta vencida como pendiente, y que una respondida tampoco tenga más botones.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-977, D-986</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente (Gabriela Gómez, gerente@gama.com) y del empleado. Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. CON-00000001, manual del gerente, creada el 17/11/2026 a las 08:00 (vence el 19/11/2026 a las 08:00), a Pérez y López, con los correos enviados: Pérez respondió con oferta y López no; sigue Pendiente.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 19/11/2026 a las 09:00, el gerente toca &quot;Ver consulta&quot; de CON-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Estado: Respondida&quot;; se anunció &quot;Respuestas de consulta listas&quot;; solo la X y &quot;Cerrar&quot; (ni el análisis ni &quot;Finalizar consulta&quot;).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1822 — Lo que no se puede ver de la consulta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1822)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que no se puede ver de la consulta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el servidor controle la ventana de la consulta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-986, D-987</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente (Gabriela Gómez, gerente@gama.com) y del empleado, y la de un cajero (un rol sin el permiso de ver proveedores). Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. CON-00000001, manual del gerente, a los dos, Pendiente.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El cajero pide la consulta CON-00000001.</td></tr><tr><td>2</td><td>Sin sesión, la pide.</td></tr><tr><td>3</td><td>El empleado pide una consulta que no existe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;No tiene acceso a los proveedores.&quot;. Paso 2: se pide iniciar sesión. Paso 3: &quot;La consulta no existe.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 53. Los recorridos completos de CU-37 y CU-41

#### CP-1823 — Recorrido completo de los pendientes de un proveedor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1823)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de los pendientes de un proveedor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica CU-37 de principio a fin: el gerente hace una consulta, un proveedor responde y el empleado ve los pendientes del proveedor y, desde ahí, la consulta y el pedido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos, tareas y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-37; RF-09, RF-10; D-985 a D-987, D-1027 a D-1029</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente (Gabriela Gómez, gerente@gama.com) y del empleado. Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. No hay consultas. La gerente tiene PED-00000001 a Pérez, Pendiente, creado el 18/11/2026 a las 11:00, con 20 MAR001.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El gerente hace la consulta por sus ventanas (20 MAR001 a Pérez y a López).</td></tr><tr><td>2</td><td>Pérez responde por el enlace de su correo.</td></tr><tr><td>3</td><td>El empleado abre la pantalla de proveedores y toca &quot;Ver pendientes&quot; de Pérez.</td></tr><tr><td>4</td><td>Toca &quot;Ver&quot; de la consulta.</td></tr><tr><td>5</td><td>Vuelve a tocar &quot;Ver pendientes&quot; de Pérez y toca &quot;Ver&quot; de PED-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 3: CON-00000001, Pendiente, &quot;Respondió el 19/11/2026 a las 09:00&quot;; en &quot;Pedidos pendientes&quot;, PED-00000001, 18/11/2026 11:00, Pendiente. Paso 4: la ventana &quot;Consulta CON-00000001&quot;, con Pérez respondido y López sin responder. Paso 5: la ventana &quot;Pedido PED-00000001&quot;, con 20 MAR001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1824 — Recorrido completo de la consulta de una consulta de disponibilidad

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1824)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de la consulta de una consulta de disponibilidad</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica CU-41 de principio a fin: el gerente hace una consulta, un proveedor responde y el empleado la ve desde la pestaña de las consultas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos, tareas y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-41; RF-09, RF-10; D-986, D-987</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las sesiones del gerente (Gabriela Gómez, gerente@gama.com) y del empleado. Fecha y hora de referencia: 19/11/2026 09:00. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan en memoria y las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el inventario, MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. Los proveedores activos &quot;Distribuidora Pérez S.R.L.&quot; y &quot;López Herramientas&quot;. No hay consultas.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El gerente hace la consulta por sus ventanas (20 MAR001 y 5 CLV001 a Pérez y a López, con un mensaje).</td></tr><tr><td>2</td><td>López responde por el enlace de su correo.</td></tr><tr><td>3</td><td>El empleado abre la pestaña de las consultas y toca &quot;Ver consulta&quot; de CON-00000001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 3: la ventana &quot;Consulta CON-00000001&quot;: creada por Gabriela Gómez, Pendiente, con el mensaje; los dos productos con sus cantidades; López &quot;Respondió el 19/11/2026 a las 09:00&quot; y Pérez &quot;Sin responder&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 54. El filtro de estado con botones (D-1006)

#### CP-1869 — Los botones del filtro de estado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1869)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los botones del filtro de estado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el estado se elija con botones de opción, debajo de la búsqueda, y que esté &quot;Limpiar filtros&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1006; respuesta 560</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del empleado (ve los proveedores; no realiza consultas).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Las consultas de la imagen del autor: CON-00000001 (06/11/2026 09:12, finalizada), CON-00000002 (11/11/2026 10:05, finalizada), CON-00000003 (13/11/2026 16:20, pendiente) y la automática CON-00000004 (14/11/2026 08:00, errónea).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Entrar a la pestaña.</td></tr><tr><td>2</td><td>Entrar con el estado Finalizada en la dirección.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no hay un desplegable del estado; debajo de la caja &quot;Buscar consulta&quot;, los botones de opción &quot;Todas&quot; (marcado), &quot;Pendientes&quot;, &quot;Respondidas&quot;, &quot;Finalizadas&quot; y &quot;Erróneas&quot;, en ese orden; y el botón &quot;Limpiar filtros&quot;. Paso 2: &quot;Finalizadas&quot; está marcado y se ven CON-00000002 y CON-00000001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 55. Los recorridos completos de CU-27, CU-28 y CU-32 (D-1298)

#### CP-2264 — Recorrido completo del análisis de un catálogo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2264)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo del análisis de un catálogo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el análisis y la conversión de un catálogo de principio a fin: llega por correo, el sistema lo lee, actualiza el precio que cambió, agrega el producto nuevo, guarda el archivo como el más reciente y lo anuncia.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: tarea programada, casilla, lectura del archivo, modelos y notificaciones), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-27; RF-08, RF-11; D-847 a D-856, D-952, D-1298</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La casilla de los catálogos, configurada y simulada. Los archivos van a una carpeta temporal. Las notificaciones se registran al terminar.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El gerente. Distribuidora Pérez S.R.L. (ventas@perez.com.ar), activo, con su catálogo lista_perez.xlsx del 10/11/2026: TOR001 &quot;Caja de tornillos 6x40&quot; a 950,00, TOR002 &quot;Caja de tornillos 8x60&quot; a 1200,50 y CEM001 &quot;Bolsa de cemento 25 kg&quot; a 8200,00. En el inventario, los productos con esos nombres y TOR003 &quot;Caja de tornillos 10x80&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pérez manda a la casilla un correo con lista_diciembre.xlsx: TOR001 a 990, TOR002 a 1200,50, CEM001 a 8200 y TOR003 a 1500.</td></tr><tr><td>2</td><td>El 24/11/2026 a las 12:00 se ejecuta la revisión programada de la casilla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: el correo queda leído. El catálogo de Pérez queda con CEM001 a 8200,00, TOR001 a 990,00 (el precio nuevo), TOR002 a 1200,50 y TOR003 a 1500,00 (agregado), cada uno con su nombre. lista_diciembre.xlsx queda guardado con su huella SHA-256 y la fecha del 24/11/2026, como el más reciente; lista_perez.xlsx deja de serlo. Se anuncia &quot;Actualización de catálogo&quot;, hecha por el sistema, y la notificación le llega al gerente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2265 — Recorrido completo del alta de un proveedor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2265)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo del alta de un proveedor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el alta de un proveedor de principio a fin, por la pantalla: la ventana, la confirmación, el registro, el mensaje, el anuncio y que queda disponible para las consultas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas y modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28; CO-32; RF-09; D-809, D-811, D-814 a D-816, D-1298</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Una sesión del gerente. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ningún proveedor. Distribuidora Pérez S.R.L., ventas@perez.com.ar, Av. San Martín 1234, Salta, 3874123456.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la pantalla de proveedores, tocar &quot;Agregar proveedor&quot;.</td></tr><tr><td>2</td><td>Cargar los datos y tocar &quot;Aceptar&quot;.</td></tr><tr><td>3</td><td>Tocar &quot;Aceptar&quot; en la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana &quot;Agregar proveedor&quot;, vacía. Paso 2: la confirmación &quot;¿Está seguro de que quiere dar de alta al proveedor Distribuidora Pérez S.R.L. (ventas@perez.com.ar)?&quot;; no se registra ni se anuncia nada. Paso 3: Pérez queda registrado, activo, con sus datos; la pantalla se recarga con el mensaje de éxito y Pérez en la lista; se anuncia &quot;Alta de proveedor&quot;, hecha por el gerente; Pérez aparece en la ventana de la consulta de disponibilidad.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2266 — Recorrido completo de una consulta de disponibilidad

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2266)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de una consulta de disponibilidad</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la consulta de disponibilidad de principio a fin, por la pantalla: los proveedores, los productos, la confirmación, el registro de la consulta y los correos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos, tarea de Celery y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32; CO-37 a CO-41; RF-07; D-885 a D-899, D-1298</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/11/2026 10:30. Una sesión de la gerente. Los correos quedan en memoria; las tareas se ejecutan en el momento. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los proveedores activos Distribuidora Pérez S.R.L. (ventas@perez.com.ar) y López Herramientas (contacto@lopez.com); Ferretera Gómez, dado de baja. Los empaquetados MAR001 &quot;Martillo carpintero&quot; y CLV001 &quot;Caja de clavos 2 pulgadas&quot;. No hay consultas.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la pantalla de proveedores, tocar &quot;Consulta de disponibilidad&quot;.</td></tr><tr><td>2</td><td>Elegir a Pérez y a López y tocar &quot;Aceptar&quot;.</td></tr><tr><td>3</td><td>Buscar &quot;martillo&quot;, agregar MAR001 y escribir 20; agregar CLV001.</td></tr><tr><td>4</td><td>Escribir 5 en CLV001 y el mensaje &quot;Necesitamos reponer stock.&quot; y tocar &quot;Aceptar&quot;.</td></tr><tr><td>5</td><td>Tocar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana con Pérez y López, sin Gómez. Paso 2: la ventana de los productos. Paso 3: la sugerencia &quot;Martillo carpintero – MAR001&quot;; la lista con MAR001 (20) y CLV001 (1). Paso 4: la confirmación &quot;¿Está seguro de que quiere realizar la consulta de disponibilidad?&quot;; no se registra nada. Paso 5: queda CON-00000001, Pendiente, de la gerente, con el mensaje y el vencimiento el 17/11/2026 a las 10:30; a cada proveedor, su respuesta pendiente con 20 MAR001 y 5 CLV001 y un correo con su enlace propio, válido hasta el 17/11/2026 a las 10:30; la pantalla de consultas muestra el mensaje de éxito; se anuncia &quot;Consulta de disponibilidad&quot;, hecha por la gerente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 56. El rendimiento del alta (D-1297)

#### CP-2268 — El alta de un proveedor en menos de 5 segundos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2268)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta de un proveedor en menos de 5 segundos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con la base cargada, el alta de un proveedor responda en menos de 5 segundos (RNF-12).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Rendimiento (integración: vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-12; CU-28; D-1297 (en docs/general/pruebas/PRUEBAS_general.md)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El volumen de D-1297, cargado con las operaciones del sistema antes de medir: 1000 productos empaquetados (REN0001 a REN1000, &quot;Caja de tornillos 6x40 n.º 1&quot; a &quot;n.º 1000&quot;, precio de compra 100,00 más su número, stock 1000), 500 ventas en los dos meses terminados, 200 clientes, 100 proveedores (Distribuidora Pérez S.R.L., ventas@perez.com.ar, con un catálogo de los 1000 productos a 90,00), 1000 logs (el alta de cada producto) y 100 usuarios activos (la gerente Gabriela Gómez y 99 empleados), más la cuenta pendiente de María Gómez. Una sesión de la gerente. Los correos quedan en memoria; las tareas se ejecutan en el momento; los archivos van a una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">López Herramientas, contacto@lopez.com, Av. Belgrano 456, Salta, 3874555666.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar los datos en &quot;Agregar proveedor&quot; y tocar &quot;Aceptar&quot;: se pide la confirmación.</td></tr><tr><td>2</td><td>Tocar &quot;Aceptar&quot; y medir el tiempo hasta la respuesta, con lo que dispara (correos, anuncios y tareas).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: menos de 5 segundos. López Herramientas queda registrado, activo, y la pantalla se recarga.</td></tr>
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
| CU-30 (baja de proveedor), CO-35, CO-36 y sus DSD | CP-1457, CP-1458, CP-1470, CP-1477, CP-1478, CP-1480, CP-1481 |
| RNF-10 (notificaciones) | CP-1465, CP-1468, CP-1473, CP-1476, CP-1480 |
| CU-27, CU-28 (paso 2, excepción 4a), CU-29 con el catálogo; RF-08, RF-09 | CP-1504 a CP-1517 |
| La dirección de la pantalla (D-858) | CP-1535 |
| CU-36 (consultar catálogo), CO-42 y su DSD, RF-10, RNF-12 | CP-1537 a CP-1547, CP-1720 |
| CU-38 a CU-40 (el gráfico de precios y aplicar el precio), CO-44 a CO-46 y sus DSD, RF-11, RF-20 | CP-1444, CP-1554 a CP-1578; en otros documentos, CP-1548 a CP-1552 (inventario) y CP-1553 (roles) |
| CU-32 (consulta de disponibilidad manual), CO-37 a CO-41 y sus DSD, RF-07 | CP-1581, CP-1589 a CP-1619, CP-1622 |
| La pantalla de las consultas (imagen del autor) | CP-1443, CP-1580 a CP-1588 |
| RF-20 (el permiso de realizar consultas) | CP-1589, CP-1590; en el documento de roles, CP-1621 |
| DEP-02 (consulta pendiente y baja de un producto) | CP-1620; en el documento de inventario, CP-107 |
| CU-27 (catálogos por correo), el botón &quot;Procesar correos&quot; (pedido del autor) | CP-1623 a CP-1627 |
| El recorrido completo de un catálogo: CU-27, CU-28, CU-38 a CU-40 (D-907) | CP-1630 |
| CU-33 (respuesta de consulta), CO-128 a CO-130 y el DSS, RF-07, RNF-10 | CP-1734 a CP-1748; en el documento del modelo, CP-1722 a CP-1733 |
| Los recorridos completos de la respuesta: CU-32 y CU-33 (D-962) | CP-1749, CP-1750 |
| Elegir las columnas del catálogo y las observaciones en la confirmación: CU-27 (excepción 2), CU-28, CU-29 (excepción 4a), RF-08, imagen del autor (D-964 a D-967) | CP-1754 a CP-1768; en el documento del modelo, CP-1751 a CP-1753 |
| La edición manual del catálogo (D-971 a D-974): CU-36, RF-08, RF-20 | CP-1782 a CP-1793; en el documento del modelo, CP-1769 a CP-1781 |
| CU-34 (comparación de respuestas), RF-07: la pestaña, el análisis y finalizar (D-981 a D-984) | CP-1805 a CP-1813; en el documento del modelo, CP-1794 a CP-1804 |
| CU-37 (consultar pedidos y consultas pendientes de proveedor), CO-43, RF-09, RF-10 (D-985, D-987, D-1027 a D-1029) | CP-1446, CP-1814 a CP-1818, CP-1922, CP-1823 |
| CU-41 (consultar consulta de disponibilidad), CO-47, RF-09, RF-10 (D-986, D-987) | CP-1582, CP-1819 a CP-1822, CP-1824 |
| El filtro de estado con botones (pedido del autor, D-1006) | CP-1869, CP-1581, CP-1586 |
| Los recorridos completos de CU-27, CU-28 y CU-32 (D-1298) | CP-2264, CP-2265, CP-2266 |
| CU-28, RNF-12: el rendimiento del alta (D-1297 (en docs/general/pruebas/PRUEBAS_general.md)) | CP-2268 |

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
| CU-33 (pasos 3 y 5, excepción 5), CO-129 y el DSS | El proveedor carga solo el precio unitario de cada producto disponible; el precio total lo calcula el sistema (precio unitario por cantidad solicitada) y no se puede modificar. CO-129 y el mensaje del DSS pasan a ser `responderItem(hay_disponible, precio_unit)`. La disponibilidad se marca con dos botones, Sí y No, sin ninguno elegido al abrir. | D-955, D-957 |
| CU-33 (pasos 1 a 4) | El correo trae un enlace (no un formulario adjunto) a una página del sistema, sin sesión, que muestra la consulta y pide la confirmación antes de registrar la respuesta; la respuesta se puede dejar para más tarde (Cancelar) mientras el enlace esté vigente. | D-956, D-959 |
| CU-27 (excepción 2), CU-28 y CU-29 (excepción 4a) | Al subir el catálogo en el alta o la modificación, si no se encuentran por su título las columnas del código, del nombre o del precio, el sistema no lo rechaza: muestra las columnas del archivo, numeradas, con sus primeras filas, y el usuario elige en desplegables cuál es cada una; el catálogo se lee con esas columnas. Un archivo sin filas o de menos de tres columnas se sigue rechazando. Los catálogos que llegan por correo se siguen rechazando si falta una columna. | D-963 a D-965 |
| CU-28 y CU-29 (confirmación con el catálogo) | La confirmación muestra, además del resumen del catálogo, las observaciones: las filas que no se cargan o quedan sin el código del sistema, con su motivo. | D-966 |
| CU-36 (consultar catálogo) o un caso de uso nuevo | El gerente (permiso de modificar proveedores) puede modificar a mano el código del sistema, el nombre y el precio de las filas del catálogo de un proveedor activo, con una confirmación; el código del sistema tiene que ser de un producto empaquetado activo. | D-970 a D-974 |
| CU-34 (pasos 2 y 3) y el modelo relacional (enum `estado_consulta`) | La consulta se cierra cuando respondieron todos los proveedores a los que les llegó el correo, o a las 48 horas (una tarea cada hora); queda "Respondida" (estado nuevo) hasta que el usuario la finaliza (o hace el pedido, con pedidos), o "Finalizada" directamente si no hay ninguna oferta. Se avisa por el sistema y por correo a quien la hizo. El análisis ordena por la cantidad de productos disponibles, el precio total y el nombre del proveedor. "Respondida" cuenta como pendiente para las bajas. | D-975 a D-980 |
| CU-34 (paso 3), CU-101 | "Realizar pedido" desde el análisis queda para el módulo de pedidos; el paso 2 de la secuencia alternativa (consulta automática, CU-102) también. | D-984 |
| CU-37 (nombre, paso 2 y precondición) | Las consultas pendientes del proveedor son las que están Pendiente o Respondida. La ventana se puede abrir aunque el proveedor no tenga nada pendiente (muestra las dos secuencias alternativas), también para un proveedor dado de baja; la precondición &quot;debe existir al menos un pedido o consulta pendiente&quot; no aplica. Desde cada consulta se abre la ventana de esa consulta (CU-41). | D-985 |
| CU-41 (pasos 2 a 4) | Además de los proveedores (con su respuesta) y los productos con sus cantidades, la ventana muestra los datos de la consulta: la fecha y hora de creación, quién la hizo (o que es automática), el estado, el vencimiento y el mensaje. | D-986 |
| CU-37 y CU-41 | Las dos ventanas cierran las consultas vencidas antes de mostrarlas. | D-985, D-986 |
