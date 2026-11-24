# Pruebas — Pantallas del módulo de Roles

| | |
|---|---|
| **Módulo** | Gestión de roles (pantallas) |
| **Alcance de esta versión** | Paso 2 del plan del módulo (D-536): la pantalla de roles, con la lista y la búsqueda por nombre (CU-75; D-550 a D-558). Se hizo junto con el paso 5 de usuarios (D-603); el borrador del 09/11/2026 se revisó el 10/11/2026 para quitar lo provisorio (el rol de texto, la pestaña Usuarios deshabilitada y el botón del menú que abría roles). Paso 3: el alta de un rol (CU-70; D-614 a D-621). Paso 4: la modificación de un rol (CU-71; D-623 a D-629; en el modelo, D-622). Paso 5: la baja de un rol (CU-72; D-630 a D-636). Paso 6: consultar los permisos y los usuarios de un rol (CU-73, CU-74; D-637 a D-642). El rendimiento del alta (D-1297, en PRUEBAS_general.md; RNF-12). |
| **Código de pruebas** | `apps/roles/tests/test_vistas_roles.py` (paso 2) `apps/roles/tests/test_alta_rol.py` (paso 3) `apps/roles/tests/test_modificar_rol.py` (paso 4) `apps/roles/tests/test_baja_rol.py` (paso 5) y `apps/roles/tests/test_consultas_rol.py` (paso 6) |
| **Documentos relacionados** | [PRUEBAS_roles_modelos.md](PRUEBAS_roles_modelos.md) (el modelo, D-536 a D-549); [PRUEBAS_usuarios_pantallas.md](../../Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md) (la pantalla de usuarios, D-603 a D-613); [PRUEBAS_clientes_pantallas.md](../../Clientes/pruebas/PRUEBAS_clientes_pantallas.md) (las reglas de la lista de clientes, D-434 a D-440) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-1069 y D-550 en adelante). Los resultados del paso 2 son los de la fase verde 6 de usuarios (se implementó junto con el paso 5 de usuarios); los del paso 3, los de la fase verde 3 de roles; los del paso 4, los de la fase verde 4 de roles; los del paso 5, los de la fase verde 5 de roles; los del paso 6, los de la fase verde 6 de roles.

---

## 1. Estrategia

- **Qué se prueba.** El acceso (D-552), el menú, las pestañas y el título (D-551), la lista (D-553), la búsqueda (D-554), la paginación y el total (D-555), y el formulario de la búsqueda y los anuncios (D-556).
- **Cómo.** Como dice D-557: se piden las páginas con el cliente de pruebas de Django, como lo haría el navegador, y se verifica la página que recibe el usuario. Los roles de prueba se crean con la operación del modelo; el dado de baja, directamente en la base.
- **Valores.** La búsqueda se prueba con mayúsculas, tildes, espacios en los extremos, roles dados de baja y datos alterados; la paginación, con 16 roles (una página llena y una más).

---

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-550 | **Paso 2: la pantalla de roles** (imagen de la pantalla aportada por el autor; respuestas del autor, 09/11/2026). La lista de roles con la búsqueda por nombre (CU-75). Las columnas son, en este orden, Nombre, Descripción, Permisos, Usuarios y Acciones (la imagen tenía la descripción al final: indicación del autor). Las columnas y los botones aparecen desde este paso, todavía sin funcionar (revisado el 10/11/2026, respuesta del autor: como en la pantalla de usuarios, D-611): arriba, el botón &quot;Agregar rol&quot; (la imagen dice &quot;Agregar permiso&quot; por error), que se implementa en el paso 3; en la columna Permisos, el botón &quot;Ver permisos&quot; (paso 6); en la columna Usuarios, el botón &quot;Ver usuarios&quot; (CU-74, después de los pasos de roles); en Acciones, &quot;Modificar rol&quot; (paso 4) y &quot;Dar de baja rol&quot; (paso 5). El rol de gerente no tiene los botones de modificar ni de dar de baja; el rol Empleado tiene el de modificar y no el de dar de baja (D-573). En este paso funcionan el nombre y la descripción completa (en varias líneas si es larga). |
| D-551 | **Pestañas y título** (respuestas del autor, 09/11/2026). Arriba, las pestañas &quot;Usuarios&quot; y &quot;Roles&quot;, con el aspecto de las pestañas de las otras pantallas (no el de la imagen). La pestaña &quot;Usuarios&quot; lleva a la pantalla de usuarios, y la pestaña &quot;Roles&quot; está activa (revisado el 10/11/2026: la pantalla de usuarios se hace en este mismo paso, D-603; ya no hay una pestaña deshabilitada). El título de la barra superior es &quot;Roles&quot;, con el contador (&quot;N roles&quot;), como en ventas (opción a; la imagen dice &quot;Usuarios&quot; por error). El botón &quot;Usuarios&quot; del menú lateral lleva a la pantalla de usuarios y se marca como activo también en la de roles (D-609). |
| D-552 | **Solo el gerente** (RF-21; CU-75 precondición; respuestas del autor, 09/11/2026). La gestión de roles no es un permiso que se le pueda dar a otro rol: se controla que el usuario sea el gerente, con `es_gerente` (D-575: el usuario activo con el rol de gerente; revisado el 10/11/2026, ya no hay un rol provisorio). Un rol con todos los permisos no da acceso. Sin sesión, se pide iniciarla. Un usuario que no es el gerente ve la pantalla común de que no tiene acceso (&quot;No tiene acceso a los roles.&quot;), también si pide la pantalla escribiendo la dirección o busca. El grupo &quot;Administración&quot; del menú lateral ya se muestra solo al gerente. |
| D-553 | **La lista** (imagen del autor; respuestas del autor, 09/11/2026). Muestra solo los roles activos, incluido el de gerente: uno dado de baja ya no existe para el usuario. Ordenados por nombre. Cada fila: el nombre y la descripción completa. |
| D-554 | **Búsqueda** (CU-75; respuestas del autor, 09/11/2026). Una barra de búsqueda, como en la imagen. Busca a medida que se escribe, sin botón; la búsqueda se usa sin los espacios de los extremos, y sin texto no restringe. Devuelve los roles activos cuyo nombre contiene el texto, sin distinguir mayúsculas; las tildes sí se distinguen (&quot;deposito&quot; no encuentra &quot;depósito&quot;), como en clientes (D-435). |
| D-555 | **Paginación y total** (CU-75 paso 3; como en las otras listas). 15 roles por página. El total de resultados (de todas las páginas) se muestra en el encabezado: &quot;N roles&quot; o &quot;1 rol&quot;. Sin resultados: No se encontraron roles. |
| D-556 | **Lo enviado se controla con un formulario** (pautas del autor; como D-439). `FiltroRolesForm` controla la búsqueda (`q`): un dato que no se puede validar (por ejemplo, con un carácter nulo) toma su valor por defecto (sin texto), sin error. Los enlaces de las páginas llevan solo lo validado. Las consultas (mostrar y buscar) no se anuncian, como en las otras listas. |
| D-557 | **Nombres y cómo se verifica.** La vista va en `apps/roles/views/roles.py` (pauta del autor: las vistas, en una carpeta `views`). La dirección `roles/`, con el nombre `roles:roles`; los parámetros `q` y `page`; los datos que la pantalla entrega a la plantilla: la página de roles (`roles`) y el total (`total_resultados`). Al buscar desde la pantalla (un pedido de HTMX) se devuelve solo la tabla con el total, marcado para reemplazar al del encabezado, como en clientes. Lo demás se verifica sobre la página que recibe el usuario. Los usuarios de las pruebas se crean con el ayudante (D-579): el gerente, con el rol de gerente; un empleado, con el rol Empleado; y uno con un rol que tiene todos los permisos. |
| D-558 | **Corrección del TF** (respuesta del autor, 09/11/2026). En la lista de casos de uso, CU-75 dice &quot;El gerente busca un rol por su nombre/apellido&quot;: es &quot;por su nombre&quot;, como en el caso de uso extendido. |
| D-614 | **Paso 3: el alta de un rol** (CU-70; CO-74 a CO-76; RF-20, RF-21; D-536). La ventana del alta, su confirmación y el registro. Los datos del rol, sus reglas, sus mensajes, que el nombre no se repita y la operación que lo registra ya están decididos y hechos (D-541 a D-543, D-547): la ventana los usa. El botón &quot;Agregar rol&quot; de la pantalla, que hasta ahora no hacía nada (D-550), abre esta ventana. |
| D-615 | **La ventana** (imagen aportada por el autor, 10/11/2026). El título &quot;Crear rol&quot;; los campos &quot;Nombre del rol&quot; y &quot;Descripción&quot; (en varias líneas); debajo, &quot;Permisos&quot;: una tabla con la descripción de cada permiso y su casilla (sin el nombre técnico: respuesta del autor), y los botones Aceptar y Cancelar. La tabla tiene una altura máxima y se desplaza dentro de la ventana, para que los botones queden siempre a la vista (son 36 permisos, y cada módulo nuevo agrega los suyos). |
| D-616 | **Los permisos, agrupados por módulo** (CU-70 paso 2; respuestas del autor, 10/11/2026). Se muestran todos los permisos del sistema (D-538). El módulo de cada permiso es la parte de su nombre técnico antes del punto: todos se llaman &quot;módulo.acción&quot; (D-80, D-538), por ejemplo &quot;inventario.alta_marca&quot;. Cada módulo tiene una fila de título, con esa parte en mayúscula inicial (&quot;Clientes&quot;, &quot;Descuentos&quot;, &quot;Inventario&quot;, &quot;Ventas&quot;), y debajo sus permisos. Los módulos y, dentro de cada uno, los permisos (por su descripción, que es lo que se ve) van en orden alfabético. |
| D-617 | **Aceptar controla los datos** (CU-70 pasos 3 a 5, excepciones 4 y 5; respuestas del autor, 10/11/2026). Aceptar controla todo con las reglas y los mensajes del rol (D-541, D-542, D-547): el nombre y la descripción obligatorios, sus largos, el nombre repetido y &quot;El rol debe tener al menos un permiso.&quot;. Con errores, se informan todos juntos, cada uno debajo de su campo (el de los permisos, debajo de la tabla), y la ventana conserva lo cargado, también los permisos marcados. Sin errores, se pide la confirmación, como en el alta de clientes: &quot;¿Está seguro de que quiere dar de alta el rol &quot;Cajero&quot;?&quot;, con Aceptar y Cancelar (la ventana de confirmación común del sistema); Cancelar vuelve a la ventana con lo cargado. Todavía no se registra nada. |
| D-618 | **Aceptar en la confirmación registra el rol** (CU-70 pasos 6 y 7; CO-76; respuestas del autor, 10/11/2026). Los datos se controlan otra vez (si mientras tanto se registró otro rol con el mismo nombre, se vuelve a la ventana con el error). Si están bien, se registra el rol activo con los permisos marcados (`Rol.crear`), la pantalla de roles se recarga con la búsqueda que tenía y muestra arriba de la lista &quot;Rol &quot;Cajero&quot; registrado con éxito.&quot;, y la operación se anuncia como en los demás módulos: &quot;Alta de rol&quot;, con el nombre del rol. Si falla de forma inesperada (por ejemplo, la base no responde), se muestra &quot;No se pudo registrar el rol.&quot; y se anuncia la falla. |
| D-619 | **Cancelar** (CU-70, secuencia alternativa 3). El Cancelar de la ventana la cierra y descarta lo cargado, sin registrar nada. |
| D-620 | **Solo el gerente** (CU-70 precondición; RF-21; D-552). Si alguien que no es el gerente pide la ventana o envía alguno de sus pasos, la ventana de aviso común informa &quot;No tiene acceso a los roles.&quot; y no se registra nada. |
| D-621 | **Nombres y cómo se prueba.** Las vistas, en `apps/roles/views/roles.py`. Las direcciones, una por paso, como en el alta de clientes: `roles:agregar_rol` (la ventana), `roles:confirmar_agregar_rol` (Aceptar), `roles:volver_agregar_rol` (Cancelar de la confirmación) y `roles:aplicar_agregar_rol` (Aceptar de la confirmación). `RolAltaForm`, en `apps/roles/forms.py`, con los campos `nombre_rol`, `descripcion` y `permisos` (los nombres del modelo relacional y de CO-76). Se prueba con el cliente de pruebas de Django, como lo pide HTMX; los anuncios, con un oyente de prueba; la falla inesperada, con una operación que falla. |
| D-623 | **Paso 4: la modificación de un rol** (CU-71; CO-77, CO-78; RF-21; D-536). La ventana de la modificación, su confirmación y la modificación. El modelo cambia en este paso: la modificación también cambia los permisos (D-622, en el documento del modelo). El botón &quot;Modificar rol&quot; de la lista, que hasta ahora no hacía nada (D-550), abre esta ventana. |
| D-624 | **La ventana** (respuesta del autor, 11/11/2026). La misma ventana del alta (D-615, D-616), con el título &quot;Modificar rol&quot;, los datos actuales cargados en sus campos y los permisos que tiene el rol ya marcados. |
| D-625 | **Aceptar controla los datos** (CU-71 pasos 3 a 5; respuestas del autor, 11/11/2026). Como en el alta (D-617), con las mismas reglas y mensajes; su propio nombre no cuenta como repetido. Sin errores, se pide la confirmación, nombrando el rol con su nombre actual: &quot;¿Está seguro de que quiere modificar el rol &quot;Cajero&quot;?&quot;, con Aceptar y Cancelar; Cancelar vuelve a la ventana con lo cargado. Aunque no se haya cambiado nada, se pide la confirmación y se guarda, como en clientes. |
| D-626 | **Aceptar en la confirmación modifica el rol** (CU-71 pasos 5 y 6; respuestas del autor, 11/11/2026; como D-445 y D-447). Se modifica con `rol.modificar` (D-622), que vuelve a controlar todo con el rol bloqueado y releído. Si los datos ya no son válidos (por ejemplo, otro rol tomó el nombre mientras tanto), se vuelve a la ventana con el error; si el rol se dio de baja mientras tanto, la ventana de aviso lo informa (&quot;No se puede modificar: el rol está dado de baja.&quot;). Si se modifica, la pantalla de roles se recarga y muestra arriba de la lista &quot;Rol &quot;Vendedor&quot; modificado con éxito.&quot; (con el nombre nuevo), y se anuncia &quot;Modificación de rol&quot; con el nombre nuevo. Si falla de forma inesperada: &quot;No se pudo modificar el rol.&quot;, y se anuncia la falla. |
| D-627 | **Los roles que no se modifican** (CU-71 excepción 2; D-545, D-547; respuestas del autor, 11/11/2026). No tienen el botón (D-550), pero alguien podría escribir la dirección: en cualquiera de los pasos, la ventana de aviso informa, para el rol de gerente, &quot;El rol de gerente no se puede modificar.&quot;; para uno dado de baja, &quot;No se puede modificar: el rol está dado de baja.&quot;; y para uno que no existe, &quot;El rol no existe.&quot;. No se modifica nada. El rol Empleado sí se modifica, también sus permisos (D-573). |
| D-628 | **Solo el gerente** (CU-71 precondición; D-552, D-620). A los demás, la ventana de aviso informa &quot;No tiene acceso a los roles.&quot; en cualquiera de los pasos, y no se modifica nada. |
| D-629 | **Nombres y cómo se prueba.** Las vistas, en `apps/roles/views/roles.py`. Las direcciones, una por paso y con el id del rol, como en la modificación de clientes: `roles:editar_rol` (la ventana), `roles:confirmar_editar_rol` (Aceptar), `roles:volver_editar_rol` (Cancelar de la confirmación) y `roles:aplicar_editar_rol` (Aceptar de la confirmación). El formulario es el del alta (`RolAltaForm`), sobre el rol que se modifica: los mismos campos y las mismas reglas. Se prueba como el alta (D-621). |
| D-630 | **Paso 5: la baja de un rol** (CU-72; CO-79, CO-80; RF-21; D-536). La confirmación de la baja, con los usuarios que tienen el rol, y la baja. La operación ya está decidida y hecha: `rol.dar_baja()` da de baja el rol de forma lógica, conservando sus datos y sus permisos, y se lo quita a todos los usuarios que lo tienen, sin tocar sus otros roles (D-543, D-544, D-546, D-569). El botón &quot;Dar de baja rol&quot; de la lista, que hasta ahora no hacía nada (D-550), abre la confirmación. El rol de gerente y el rol Empleado no tienen el botón (D-550, D-573). |
| D-631 | **La confirmación** (CU-72 paso 2; respuestas del autor, 11/11/2026). La ventana de confirmación común del sistema (como D-617), con la pregunta &quot;¿Está seguro de que quiere dar de baja el rol &quot;Cajero&quot;?&quot; y, debajo, &quot;Se les quitará este rol a los siguientes usuarios:&quot; y la lista de los usuarios que tienen el rol, ordenados por apellido y después por nombre, como en la pantalla de usuarios (D-605). Cada usuario se muestra con su nombre, su apellido y su DNI con puntos: &quot;Juan Pérez (30.123.456)&quot;. Son los usuarios activos y los dados de baja (que conservan sus roles, D-566); un usuario pendiente nunca aparece, porque solo tiene el rol Empleado (D-565), que no se da de baja. Al lado de un usuario que tiene solo este rol se agrega &quot; — quedará sin roles&quot; (pedido del autor: es información útil para el gerente). Si ningún usuario tiene el rol: &quot;Ningún usuario tiene este rol.&quot;. Si la lista es larga, se desplaza dentro de la ventana, como la tabla de permisos (D-615). Los botones son Aceptar y Cancelar. |
| D-632 | **Aceptar en la confirmación da de baja el rol** (CU-72 pasos 3 a 5; CO-80; respuestas del autor, 11/11/2026; como D-626). Se da de baja con `rol.dar_baja()`, que vuelve a controlar todo con el rol bloqueado y releído, y le quita el rol a los usuarios que lo tienen en ese momento: si a alguien se le asignó mientras tanto, también se le quita. Si el rol se dio de baja mientras tanto, la ventana de aviso informa &quot;El rol ya está dado de baja.&quot;. Si se da de baja, la pantalla de roles se recarga y muestra arriba de la lista &quot;Rol &quot;Cajero&quot; dado de baja con éxito.&quot;; el rol ya no aparece en la lista (D-553). Se anuncia &quot;Baja de rol&quot; con el nombre del rol. Si falla de forma inesperada: &quot;No se pudo dar de baja el rol.&quot;, y se anuncia la falla. Un usuario que se queda sin roles no tiene ningún permiso desde ese momento (D-574, D-580): con la sesión iniciada, cada pantalla le informa que no tiene acceso, y al iniciar sesión o pedir la pantalla del inicio de sesión va a la pantalla sin pantallas, con el mensaje de sin roles (D-586, D-587). |
| D-633 | **Cancelar** (CU-72, secuencia alternativa 3). El Cancelar de la confirmación la cierra, sin dar de baja nada: el rol sigue activo y los usuarios conservan sus roles. |
| D-634 | **Los roles que no se dan de baja** (CU-72 excepción 2; D-545, D-547, D-573; respuestas del autor, 11/11/2026). No tienen el botón (D-550), pero alguien podría escribir la dirección: en los dos pasos, la ventana de aviso informa, para el rol de gerente, &quot;El rol de gerente no se puede dar de baja.&quot;; para el rol Empleado, &quot;El rol de empleado no se puede dar de baja.&quot;; para uno dado de baja, &quot;El rol ya está dado de baja.&quot;; y para uno que no existe, &quot;El rol no existe.&quot;. No se da de baja nada. |
| D-635 | **Solo el gerente** (CU-72 precondición; D-552, D-628). A los demás, la ventana de aviso informa &quot;No tiene acceso a los roles.&quot; en los dos pasos, y no se da de baja nada. |
| D-636 | **Nombres y cómo se prueba.** Las vistas, en `apps/roles/views/roles.py`. Dos direcciones con el id del rol, como en la baja de clientes: `roles:baja_rol` (la confirmación) y `roles:aplicar_baja_rol` (Aceptar de la confirmación); el Cancelar solo cierra la ventana. Las pruebas, en `apps/roles/tests/test_baja_rol.py`, como las del alta (D-621); los usuarios, con el ayudante (D-579), y el dado de baja, con su operación. |
| D-637 | **Paso 6: consultar los permisos y los usuarios de un rol** (CU-73, CU-74; CO-81, CO-82; RF-20, RF-21; D-536; respuesta del autor, 11/11/2026: las dos consultas en un mismo paso, porque son acciones parecidas que muestran elementos distintos). Los botones &quot;Ver permisos&quot; (columna Permisos) y &quot;Ver usuarios&quot; (columna Usuarios) de cada rol, que hasta ahora no hacían nada (D-550), abren cada uno su ventana. Los botones muestran solo el texto &quot;Ver permisos&quot; y &quot;Ver usuarios&quot;, sin el ícono del ojo y sin la cantidad (respuesta del autor, 11/11/2026; modifica el aspecto de D-550, que tenía el ícono y el texto &quot;Ver&quot;). |
| D-638 | **Las ventanas** (respuesta del autor, 11/11/2026: como la consulta de un descuento por plazo, D-211). Arriba, el nombre del rol como título y, debajo, su descripción; a la derecha, el botón para cerrar. Debajo, la tabla, sin paginación: si es larga, se desplaza dentro de la ventana. Son solo de consulta: no tienen otros botones. |
| D-639 | **La ventana de los permisos** (CU-73 paso 2; respuesta del autor, 11/11/2026). Muestra solo los permisos que tiene el rol, con su descripción, agrupados por módulo como en la ventana del alta (D-616): una fila de título por módulo y, dentro de cada uno, los permisos, todo en orden alfabético. Sin casillas. |
| D-640 | **La ventana de los usuarios** (CU-74 paso 2; respuestas del autor, 11/11/2026). Muestra todos los usuarios que tienen el rol: activos, pendientes (los que tienen el rol Empleado al registrarse, D-565) y dados de baja (que conservan sus roles, D-566); el estado los distingue, sin tachar ninguno. Las columnas: Nombre (el nombre y el apellido, &quot;Juan Pérez&quot;), DNI (con puntos, &quot;30.123.456&quot;) y Estado (&quot;Activo&quot; en verde, &quot;Pendiente&quot; en amarillo e &quot;Inactivo&quot; en gris), como en la pantalla de usuarios (D-605). Ordenados por apellido y después por nombre. Si ningún usuario tiene el rol: &quot;Ningún usuario tiene este rol.&quot;. |
| D-641 | **Los roles que no se consultan y el acceso** (CU-73 y CU-74 precondiciones; D-552, D-553; respuestas del autor, 11/11/2026; como D-211). Un rol dado de baja ya no existe para el usuario: para él y para uno que no existe, la ventana de aviso informa &quot;El rol no existe.&quot;. Solo el gerente las consulta: a los demás, &quot;No tiene acceso a los roles.&quot;. Las consultas no se anuncian (D-556). |
| D-642 | **Nombres y cómo se prueba.** Las vistas, en `apps/roles/views/roles.py`. Las direcciones, con el id del rol: `roles:ver_permisos` y `roles:ver_usuarios`. Las pruebas, en `apps/roles/tests/test_consultas_rol.py`, como las de la baja (D-636). |
| D-709 | **Marcar los permisos de un módulo** (pedido del autor, 12/11/2026; completa D-616 y D-624). En la ventana del alta y en la de la modificación, la fila de título de cada módulo tiene, a la derecha y en la misma columna que las de los permisos, una casilla con el nombre del módulo como etiqueta (un clic en el nombre también la marca o la desmarca). Marcarla marca todos los permisos del módulo y desmarcarla los desmarca todos. Al marcar a mano todos los permisos de un módulo, su casilla se marca; al desmarcar uno, se desmarca aunque los demás sigan marcados. Al abrirse la ventana (también al volver de la confirmación o con un error), la casilla aparece marcada si todos los permisos de su módulo lo están. La casilla no se envía: el servidor recibe solo los permisos marcados, como hasta ahora, y lo que pasa al hacer clic lo resuelve la pantalla, con las funciones `marcarModulo(casilla)` y `actualizarModulo(modulo)` de la ventana; por eso el servidor la entrega sin marcar. Nombres: la casilla tiene la clase `casilla-modulo` y el id `modulo-` más el módulo en minúscula (`modulo-clientes`); ella y las casillas de los permisos del módulo llevan `data-modulo` con el nombre del módulo (`Clientes`). Cómo se prueba: CP-1313 controla lo que entrega el servidor; lo que pasa al hacer clic no se puede probar con pytest (las pruebas no ejecutan el navegador) y lo verifica el autor en el navegador. |
| D-926 | **La limpieza de los casos** (respuesta 283 del autor, 17/11/2026; como D-909, D-913, D-917, D-920 y D-923). Se quitan, con su prueba, CP-1071 (la pestaña Usuarios: la cubre CP-1073) y CP-1081 (las consultas no se anuncian: no es suficientemente significativo). Pasan a ser pasos del caso que queda: CP-1077 y CP-1078 a CP-1076, CP-1219 a CP-1218, CP-1229 y CP-1230 a CP-1228 y CP-1227 a CP-1226. Quedan separados CP-1072 y CP-1178 (en el documento de pantallas de usuarios), CP-1206 y CP-1217, CP-1073 y CP-1313, CP-1192 y la misma situación en operaciones distintas (solo el gerente, la falla inesperada). |

---

## 3. Casos de prueba

### 1. Acceso

#### CP-1069 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1069)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pantalla de roles pida iniciar sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-75 precondición; D-552</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de roles.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se redirige al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1070 — Solo el gerente entra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1070)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo el gerente entra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un usuario que no es el gerente, aunque tenga todos los permisos, vea que no tiene acceso, también al buscar, y no vea los roles.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-21; CU-75 precondición; D-552</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">En el paso 1, hay una sesión iniciada con un empleado (rol Empleado); en el paso 2, con un usuario con un rol que tiene todos los permisos. Ninguno es el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles de prueba, además de Gerente y Empleado (los de la migración): &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;) y &quot;Encargado de depósito&quot; (descripción &quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot; (descripción &quot;Repone la mercadería.&quot;), dado de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Como el empleado, pedir la pantalla de roles y buscar &quot;caj&quot; desde la pantalla.</td></tr><tr><td>2</td><td>Lo mismo con el usuario que tiene todos los permisos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En todos se muestra &quot;No tiene acceso a los roles.&quot;; no aparecen &quot;Cajero&quot; ni &quot;Encargado de depósito&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1072 — El botón Usuarios del menú

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1072)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón Usuarios del menú</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que en la pantalla de roles el botón &quot;Usuarios&quot; del menú lateral lleve a la pantalla de usuarios y se marque como activo, y que solo lo vea el gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-551, D-552</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el gerente (con el rol de gerente) y un empleado (con el rol Empleado).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Como gerente, pedir la pantalla de roles.</td></tr><tr><td>2</td><td>Como empleado, pedir la pantalla de clientes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el menú tiene el botón &quot;Usuarios&quot;, que lleva a la pantalla de usuarios y está marcado como activo. Paso 2: el menú no tiene el botón &quot;Usuarios&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. La pantalla

#### CP-1073 — Pestañas y título

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1073)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Pestañas y título</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el título, el contador y las pestañas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-551</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles de prueba, además de Gerente y Empleado (los de la migración): &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;) y &quot;Encargado de depósito&quot; (descripción &quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot; (descripción &quot;Repone la mercadería.&quot;), dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de roles.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El título es &quot;Roles&quot;, con el contador &quot;4 roles&quot;. Hay dos pestañas: &quot;Usuarios&quot;, con el enlace a la pantalla de usuarios, y &quot;Roles&quot;, activa.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1074 — Muestra solo los roles activos, ordenados por nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1074)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Muestra solo los roles activos, ordenados por nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la lista muestre los roles activos, incluido el de gerente, ordenados por nombre, y no los dados de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-75; D-553</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles de prueba, además de Gerente y Empleado (los de la migración): &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;) y &quot;Encargado de depósito&quot; (descripción &quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot; (descripción &quot;Repone la mercadería.&quot;), dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de roles.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestran cuatro, en este orden: Cajero, Empleado, Encargado de depósito y Gerente. No aparece Repositor.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1075 — Datos de cada rol

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1075)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos de cada rol</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada fila muestre el nombre y la descripción completa, también una de 500 caracteres.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-550, D-553</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles de prueba, además de Gerente y Empleado (los de la migración): &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;) y &quot;Encargado de depósito&quot; (descripción &quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot; (descripción &quot;Repone la mercadería.&quot;), dado de baja. Además, el rol activo &quot;Supervisor&quot; tiene una descripción de 500 caracteres.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de roles.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La fila de Cajero muestra &quot;Cajero&quot; y &quot;Registra y cobra ventas.&quot;; la de Gerente, &quot;Gerente&quot; y &quot;Acceso total al sistema.&quot;; la de Supervisor, su descripción completa, sin cortar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1192 — Los botones de cada rol

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1192)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los botones de cada rol</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las columnas y los botones de la pantalla de roles, según el rol.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-550</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles de prueba, además de Gerente y Empleado (los de la migración): &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;) y &quot;Encargado de depósito&quot; (descripción &quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot; (descripción &quot;Repone la mercadería.&quot;), dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de roles.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Están el botón &quot;Agregar rol&quot; y las columnas Nombre, Descripción, Permisos, Usuarios y Acciones. Cada rol tiene &quot;Ver permisos&quot; y &quot;Ver usuarios&quot;. Cajero y Encargado de depósito tienen &quot;Modificar rol&quot; y &quot;Dar de baja rol&quot;; Empleado, solo &quot;Modificar rol&quot;; Gerente, ninguno de los dos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. Paginación y total

#### CP-1076 — Paginación y total

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1076)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Paginación y total</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se muestren 15 roles por página y el total de resultados de todas las páginas, en el encabezado, en singular si hay uno solo, y el mensaje sin resultados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-75 paso 3; D-555</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Además de Gerente y Empleado, existen 14 roles activos, &quot;Rol A&quot; a &quot;Rol N&quot;. Para los pasos 3 a 5, otros datos: Roles de prueba, además de Gerente y Empleado (los de la migración): &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;) y &quot;Encargado de depósito&quot; (descripción &quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot; (descripción &quot;Repone la mercadería.&quot;), dado de baja.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla.</td></tr><tr><td>2</td><td>Pedir la página 2.</td></tr><tr><td>3</td><td>En otra situación inicial, buscar &quot;geren&quot; desde la pantalla.</td></tr><tr><td>4</td><td>Pedir la pantalla completa con la búsqueda &quot;geren&quot; (por ejemplo, desde una dirección guardada).</td></tr><tr><td>5</td><td>Buscar &quot;xyz&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: Página 1: 15 roles; página 2: 1; entre las dos, los 16. El total es 16 y el encabezado muestra &quot;16 roles&quot;. Pasos 3 y 4: el encabezado muestra &quot;1 rol&quot;. Paso 5: no se muestra ningún rol, el total es 0 y se informa &quot;No se encontraron roles.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. Búsqueda

#### CP-1079 — Buscar por nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1079)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar por nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la búsqueda devuelva los roles activos cuyo nombre contiene el texto, sin distinguir mayúsculas pero sí las tildes, y que sin texto no restrinja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-75 pasos 1 a 3; D-554</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles de prueba, además de Gerente y Empleado (los de la migración): &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;) y &quot;Encargado de depósito&quot; (descripción &quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot; (descripción &quot;Repone la mercadería.&quot;), dado de baja.</td></tr>
<tr><th rowspan="9" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;caj&quot;.</td></tr><tr><td>2</td><td>&quot;ENCARGADO&quot;.</td></tr><tr><td>3</td><td>&quot;ado&quot;.</td></tr><tr><td>4</td><td>&quot;&nbsp;&nbsp;geren&nbsp;&nbsp;&quot; (con espacios en los extremos).</td></tr><tr><td>5</td><td>&quot;deposito&quot; (sin tilde).</td></tr><tr><td>6</td><td>&quot;depó&quot;.</td></tr><tr><td>7</td><td>&quot;repo&quot;.</td></tr><tr><td>8</td><td>Sin texto.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Cajero. Paso 2: Encargado de depósito. Paso 3: Empleado y Encargado de depósito. Paso 4: Gerente. Paso 5: ninguno. Paso 6: Encargado de depósito. Paso 7: ninguno (Repositor está dado de baja). Paso 8: los cuatro activos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1080 — Búsqueda sin botón

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1080)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Búsqueda sin botón</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la búsqueda se haga a medida que se escribe: la pantalla tiene la barra, sin un botón Buscar, y al buscar se devuelve solo la tabla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-75 paso 2; D-554, D-557</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles de prueba, además de Gerente y Empleado (los de la migración): &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;) y &quot;Encargado de depósito&quot; (descripción &quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot; (descripción &quot;Repone la mercadería.&quot;), dado de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla.</td></tr><tr><td>2</td><td>Buscar &quot;caj&quot; desde la pantalla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: tiene la barra de búsqueda y no tiene un botón &quot;Buscar&quot;. Paso 2: la respuesta es solo la tabla (sin el menú lateral), con Cajero, y el contador del encabezado (&quot;1 rol&quot;), marcado para reemplazar al de la pantalla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1082 — Búsqueda con datos alterados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1082)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Búsqueda con datos alterados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un valor que no se puede validar tome su valor por defecto, sin error, y que los enlaces de las páginas lleven solo lo validado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-556</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En el paso 1, los roles de prueba de los otros casos; en el paso 2, además de Gerente y Empleado, 16 roles activos, &quot;Rol A&quot; a &quot;Rol P&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;caj&quot; + carácter nulo + &quot;ero&quot;.</td></tr><tr><td>2</td><td>Buscar &quot;rol&quot;, agregando un parámetro desconocido &quot;otro=1&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Ninguno da error. Paso 1: la búsqueda no restringe: se muestran los cuatro activos. Paso 2: se muestran 15 roles y hay un enlace a la página 2, que lleva la búsqueda &quot;rol&quot; y no el parámetro &quot;otro&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 5. El alta de un rol

#### CP-1193 — La ventana del alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1193)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana del alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Agregar rol abra la ventana con sus campos y los permisos agrupados por módulo, en orden alfabético.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-70 paso 2 y secuencia alternativa 3; D-614, D-615, D-616, D-619</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de roles.</td></tr><tr><td>2</td><td>Pedir la ventana del alta (el botón &quot;Agregar rol&quot;).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el botón &quot;Agregar rol&quot; pide la ventana del alta. Paso 2: muestra &quot;Crear rol&quot;, &quot;Nombre del rol&quot;, &quot;Descripción&quot;, &quot;Permisos&quot;, Aceptar y Cancelar, y los 40 permisos, cada uno con su descripción y su casilla, sin el nombre técnico. Los títulos de los módulos están en este orden: Clientes, Descuentos, Inventario, Pedidos, Proveedores y Ventas (Pedidos, desde D-1004); dentro de cada módulo, los permisos están ordenados por su descripción (por ejemplo, en Clientes: &quot;Permite dar de baja un cliente.&quot;, &quot;Permite modificar los valores de un cliente.&quot;, &quot;Permite registrar un cliente en el sistema.&quot; y la de ver los clientes, en orden alfabético). El Cancelar de la ventana solo la cierra: no envía nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1194 — Aceptar con datos válidos pide la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1194)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar con datos válidos pide la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que con datos válidos se pida la confirmación, sin registrar nada todavía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-70 paso 3; D-617</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Completar &quot;Supervisor&quot;, &quot;Controla el local.&quot; y dos permisos, y presionar Aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra &quot;¿Está seguro de que quiere dar de alta el rol &quot;Supervisor&quot;?&quot;, con Aceptar y Cancelar. El rol no existe y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1195 — Datos obligatorios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1195)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos obligatorios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que sin datos se informen los tres errores y no se pida la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-70 excepciones 4 y 5; D-547, D-617</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Aceptar sin nombre, sin descripción y sin permisos.</td></tr><tr><td>2</td><td>Presionar Aceptar con el nombre y la descripción con solo espacios y un permiso.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;El nombre es obligatorio.&quot;, &quot;La descripción es obligatoria.&quot; y &quot;El rol debe tener al menos un permiso.&quot;. Paso 2: los dos primeros. En ninguno se pide la confirmación ni se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1196 — Los largos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1196)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los largos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los largos máximos del nombre y de la descripción.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-70 paso 4; D-541, D-547</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Aceptar con un nombre de 51 caracteres y una descripción de 501.</td></tr><tr><td>2</td><td>Con un nombre de 50 y una descripción de 500.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;El nombre no puede superar los 50 caracteres.&quot; y &quot;La descripción no puede superar los 500 caracteres.&quot;. Paso 2: se pide la confirmación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1197 — El nombre repetido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1197)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El nombre repetido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda dar de alta un rol con el nombre de otro activo, sin distinguir mayúsculas, y sí con el de uno dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-70 excepción 4; D-542, D-547</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Aceptar con el nombre &quot;cajero&quot;.</td></tr><tr><td>2</td><td>Con &quot; GERENTE &quot;.</td></tr><tr><td>3</td><td>Con &quot;Repositor&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: &quot;Ya existe un rol con ese nombre.&quot;. Paso 3: se pide la confirmación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1198 — Lo cargado se conserva

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1198)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo cargado se conserva</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que con un error la ventana conserve el nombre, la descripción y los permisos marcados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-617</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Aceptar con &quot;Cajero&quot; (repetido), &quot;Controla el local.&quot; y dos permisos marcados.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa el error y la ventana muestra &quot;Cajero&quot;, &quot;Controla el local.&quot; y los dos permisos marcados; los demás, sin marcar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1199 — Cancelar de la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1199)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar de la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Cancelar en la confirmación vuelva a la ventana con lo cargado, sin registrar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-617</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación de &quot;Supervisor&quot; con dos permisos y presionar Cancelar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El Cancelar de la confirmación pide volver a la ventana; vuelve la ventana con &quot;Supervisor&quot;, su descripción y los dos permisos marcados. El rol no existe.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1200 — Aceptar en la confirmación registra el rol

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1200)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar en la confirmación registra el rol</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar en la confirmación registre el rol con sus permisos, recargue la pantalla con el mensaje y anuncie la operación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-70 pasos 6 y 7; CO-76; D-618</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar en la confirmación del alta de &quot;  Supervisor  &quot; (con espacios en los extremos), &quot;Controla el local.&quot; y dos permisos.</td></tr><tr><td>2</td><td>Pedir la pantalla de roles.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: existe el rol activo &quot;Supervisor&quot;, sin los espacios, con esa descripción y exactamente esos dos permisos; la respuesta pide recargar la pantalla y se anuncia &quot;Alta de rol&quot; con &quot;Supervisor&quot;. Paso 2: muestra &quot;Rol &quot;Supervisor&quot; registrado con éxito.&quot; y el rol en la lista.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1201 — Aceptar en la confirmación vuelve a controlar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1201)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar en la confirmación vuelve a controlar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar en la confirmación controle otra vez los datos: un nombre que se registró mientras tanto o una copia que no es válida.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-70 paso 4; D-618</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación de &quot;Supervisor&quot;; antes de confirmar, se registra otro rol &quot;Supervisor&quot;; aceptar.</td></tr><tr><td>2</td><td>Aceptar en la confirmación con la copia de los datos cambiada: sin permisos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: vuelve la ventana con &quot;Ya existe un rol con ese nombre.&quot;. Paso 2: con &quot;El rol debe tener al menos un permiso.&quot;. En los dos no se registra el rol y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1202 — La falla inesperada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1202)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La falla inesperada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si el registro falla de forma inesperada se informe y se anuncie la falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-618</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente. El registro del rol falla (la base no responde).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar en la confirmación del alta de &quot;Supervisor&quot; y pedir la pantalla de roles.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla muestra &quot;No se pudo registrar el rol.&quot; y se anuncia &quot;Alta de rol&quot; como no realizada. El rol no existe.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1203 — Solo el gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1203)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo el gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que alguien que no es el gerente no pueda pedir la ventana ni registrar un rol.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-70 precondición; D-620</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado (rol Empleado).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana del alta.</td></tr><tr><td>2</td><td>Presionar Aceptar con datos válidos.</td></tr><tr><td>3</td><td>Pedir volver a la ventana.</td></tr><tr><td>4</td><td>Aceptar en la confirmación con datos válidos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los cuatro informan &quot;No tiene acceso a los roles.&quot;. No se registra nada ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 6. La modificación de un rol

#### CP-1207 — La ventana de la modificación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1207)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana de la modificación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón Modificar rol abra la ventana con los datos actuales y los permisos del rol marcados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-71 pasos 1 y 2; D-623, D-624</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;, activo, con los permisos de ver y de registrar ventas) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de roles.</td></tr><tr><td>2</td><td>Pedir la ventana de la modificación de Cajero (su botón &quot;Modificar rol&quot;).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el botón &quot;Modificar rol&quot; de Cajero pide su ventana. Paso 2: muestra &quot;Modificar rol&quot;, con el Aceptar que pide la confirmación de la modificación de Cajero, el nombre &quot;Cajero&quot;, la descripción &quot;Registra y cobra ventas.&quot; y los permisos agrupados como en el alta, con solo los dos de Cajero marcados.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1208 — Aceptar pide la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1208)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar pide la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que con datos válidos se pida la confirmación con el nombre actual, también sin cambios, sin modificar nada todavía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-71 paso 3; D-625</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;, activo, con los permisos de ver y de registrar ventas) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Aceptar con el nombre &quot;Vendedor&quot;, otra descripción y un permiso más.</td></tr><tr><td>2</td><td>Presionar Aceptar sin cambiar nada.</td></tr><tr><td>3</td><td>Presionar Aceptar con el nombre &quot;CAJERO&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los tres: &quot;¿Está seguro de que quiere modificar el rol &quot;Cajero&quot;?&quot;, con Aceptar y Cancelar (su propio nombre no cuenta como repetido). Cajero no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1209 — Los datos inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1209)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los datos inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los errores de la modificación, cada uno en su campo, conservando lo cargado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-71 excepción 5; D-547, D-625</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;, activo, con los permisos de ver y de registrar ventas) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Aceptar sin nombre, sin descripción y sin permisos.</td></tr><tr><td>2</td><td>Con el nombre &quot;empleado&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;El nombre es obligatorio.&quot;, &quot;La descripción es obligatoria.&quot; y &quot;El rol debe tener al menos un permiso.&quot;. Paso 2: &quot;Ya existe un rol con ese nombre.&quot;, con &quot;empleado&quot;, la descripción y los permisos que estaban cargados. En ninguno se pide la confirmación ni cambia Cajero.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1210 — Cancelar de la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1210)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar de la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el Cancelar de la confirmación vuelva a la ventana con lo cargado, sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-625</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;, activo, con los permisos de ver y de registrar ventas) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación de &quot;Vendedor&quot; con otra descripción y un permiso más, y presionar su Cancelar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El Cancelar de la confirmación pide volver a la ventana; vuelve &quot;Modificar rol&quot; con &quot;Vendedor&quot;, la descripción nueva y los tres permisos marcados. Cajero no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1211 — Aceptar en la confirmación modifica el rol

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1211)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar en la confirmación modifica el rol</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se modifiquen el nombre, la descripción y los permisos, se recargue la pantalla con el mensaje y se anuncie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-71 pasos 5 y 6; D-622, D-626</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;, activo, con los permisos de ver y de registrar ventas) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar en la confirmación la modificación de Cajero a &quot;Vendedor&quot;, &quot;Atiende el mostrador.&quot; y solo el permiso de ver el inventario.</td></tr><tr><td>2</td><td>Pedir la pantalla de roles.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el rol se llama &quot;Vendedor&quot;, con esa descripción y solo ese permiso, y sigue activo; la respuesta pide recargar la pantalla y se anuncia &quot;Modificación de rol&quot; con &quot;Vendedor&quot;. Paso 2: muestra &quot;Rol &quot;Vendedor&quot; modificado con éxito.&quot; y Vendedor en la lista, en lugar de Cajero.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1212 — Aceptar en la confirmación vuelve a controlar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1212)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar en la confirmación vuelve a controlar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se controle otra vez: un nombre que otro rol tomó mientras tanto, el rol dado de baja mientras tanto o una copia sin permisos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-626</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;, activo, con los permisos de ver y de registrar ventas) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación con el nombre &quot;Vendedor&quot;; antes de aceptar, se registra otro rol &quot;Vendedor&quot;; aceptar.</td></tr><tr><td>2</td><td>Aceptar en la confirmación con la copia de los datos cambiada: sin permisos.</td></tr><tr><td>3</td><td>Pedir la confirmación; antes de aceptar, Cajero se da de baja; aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: vuelve la ventana con &quot;Ya existe un rol con ese nombre.&quot;. Paso 2: con &quot;El rol debe tener al menos un permiso.&quot;. Paso 3: la ventana de aviso informa &quot;No se puede modificar: el rol está dado de baja.&quot;. En ninguno se modifica Cajero ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1213 — La falla inesperada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1213)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La falla inesperada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si la modificación falla de forma inesperada se informe y se anuncie la falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-626</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente. La modificación del rol falla (la base no responde).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;, activo, con los permisos de ver y de registrar ventas) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar en la confirmación la modificación de Cajero a &quot;Vendedor&quot; y pedir la pantalla de roles.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla muestra &quot;No se pudo modificar el rol.&quot; y se anuncia &quot;Modificación de rol&quot; como no realizada. Cajero no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1214 — Los roles que no se modifican

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1214)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los roles que no se modifican</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el rol de gerente, uno dado de baja y uno que no existe no se modifiquen, en ningún paso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-71 excepción 2; D-627</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;, activo, con los permisos de ver y de registrar ventas) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana, presionar Aceptar, pedir volver y aceptar en la confirmación, para el rol de gerente.</td></tr><tr><td>2</td><td>Lo mismo para Repositor.</td></tr><tr><td>3</td><td>Lo mismo para un rol que no existe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los cuatro informan &quot;El rol de gerente no se puede modificar.&quot;. Paso 2: &quot;No se puede modificar: el rol está dado de baja.&quot;. Paso 3: &quot;El rol no existe.&quot;. No se modifica nada ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1215 — Solo el gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1215)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo el gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que alguien que no es el gerente no pueda pedir la ventana ni modificar un rol.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-71 precondición; D-628</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado (rol Empleado).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;, activo, con los permisos de ver y de registrar ventas) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de Cajero.</td></tr><tr><td>2</td><td>Presionar Aceptar con datos válidos.</td></tr><tr><td>3</td><td>Pedir volver.</td></tr><tr><td>4</td><td>Aceptar en la confirmación con datos válidos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los cuatro informan &quot;No tiene acceso a los roles.&quot;. Cajero no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1216 — El rol Empleado se modifica

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1216)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El rol Empleado se modifica</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el rol Empleado se pueda modificar, también sus permisos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-573, D-627</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;, activo, con los permisos de ver y de registrar ventas) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar en la confirmación la modificación de Empleado a &quot;Vendedor&quot; con solo el permiso de ver las ventas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Empleado (el mismo rol, con su id) se llama &quot;Vendedor&quot; y tiene solo ese permiso.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1217 — Quitar un permiso corta una operación en curso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1217)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Quitar un permiso corta una operación en curso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si el gerente le quita un permiso a un rol mientras un usuario con ese rol está haciendo esa operación, el siguiente paso del usuario se rechace.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantallas de roles e inventario, modelo y servicio de usuarios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-21 condición de verificación; D-574, D-622, D-626</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente. Además, un empleado (rol Empleado) tiene otra sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;, activo, con los permisos de ver y de registrar ventas) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El empleado abre la ventana del alta de un producto y la completa con datos válidos.</td></tr><tr><td>2</td><td>El gerente modifica el rol Empleado desde su ventana y le quita &quot;Permite ingresar un nuevo producto al inventario.&quot;.</td></tr><tr><td>3</td><td>El empleado presiona Aceptar en la ventana del alta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana del alta se muestra. Paso 3: la ventana informa que no tiene acceso y el producto no se crea.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 7. La baja de un rol

#### CP-1218 — La confirmación de la baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1218)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación de la baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón Dar de baja rol pida la confirmación con los usuarios que tienen el rol, en orden, con su DNI y la marca de los que quedarán sin roles, sin dar de baja nada todavía, y la confirmación de un rol que ningún usuario tiene.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-72 pasos 1 y 2, secuencia alternativa 3; D-630, D-631, D-633</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo, con el permiso de ver las ventas), &quot;Encargado de depósito&quot; (activo, sin usuarios) y &quot;Repositor&quot; (dado de baja). Usuarios: Ana Gómez (DNI 28456789, activa, con Cajero y Empleado), Juan Pérez (30123456, activo, solo con Cajero), Luis Acosta (25111222, dado de baja, solo con Cajero), Marta Díaz (activa, solo con Empleado) y Sofía Ruiz (pendiente, con Empleado).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de roles.</td></tr><tr><td>2</td><td>Pedir la confirmación de la baja de Cajero (su botón &quot;Dar de baja rol&quot;).</td></tr><tr><td>3</td><td>Pedir la confirmación de la baja de Encargado de depósito.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el botón &quot;Dar de baja rol&quot; de Cajero pide su confirmación. Paso 2: muestra &quot;¿Está seguro de que quiere dar de baja el rol &quot;Cajero&quot;?&quot;, &quot;Se les quitará este rol a los siguientes usuarios:&quot; y, en este orden, &quot;Luis Acosta (25.111.222) — quedará sin roles&quot;, &quot;Ana Gómez (28.456.789)&quot; y &quot;Juan Pérez (30.123.456) — quedará sin roles&quot;; no aparecen Marta Díaz ni Sofía Ruiz. El Aceptar pide la baja de Cajero; el Cancelar solo cierra la ventana: no envía nada. Cajero sigue activo, nadie pierde roles y no se anuncia nada. Paso 3: muestra &quot;¿Está seguro de que quiere dar de baja el rol &quot;Encargado de depósito&quot;?&quot; y &quot;Ningún usuario tiene este rol.&quot;, sin &quot;Se les quitará este rol a los siguientes usuarios:&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1220 — Aceptar en la confirmación da de baja el rol

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1220)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar en la confirmación da de baja el rol</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se dé de baja el rol, se les quite a sus usuarios sin tocar sus otros roles, se recargue la pantalla con el mensaje y se anuncie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-72 pasos 3 a 5; CO-80; D-632</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo, con el permiso de ver las ventas), &quot;Encargado de depósito&quot; (activo, sin usuarios) y &quot;Repositor&quot; (dado de baja). Usuarios: Ana Gómez (DNI 28456789, activa, con Cajero y Empleado), Juan Pérez (30123456, activo, solo con Cajero), Luis Acosta (25111222, dado de baja, solo con Cajero), Marta Díaz (activa, solo con Empleado) y Sofía Ruiz (pendiente, con Empleado).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar en la confirmación de la baja de Cajero.</td></tr><tr><td>2</td><td>Pedir la pantalla de roles.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Cajero está dado de baja, con su nombre, su descripción y su permiso; Ana Gómez tiene solo Empleado; Juan Pérez y Luis Acosta no tienen roles; Marta Díaz y Sofía Ruiz siguen con Empleado. La respuesta pide recargar la pantalla y se anuncia &quot;Baja de rol&quot; con &quot;Cajero&quot;. Paso 2: muestra &quot;Rol &quot;Cajero&quot; dado de baja con éxito.&quot; y Cajero ya no está en la lista.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1221 — Aceptar en la confirmación vuelve a controlar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1221)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar en la confirmación vuelve a controlar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la baja se haga con lo que hay en ese momento: un usuario que recibió el rol mientras tanto también lo pierde, y un rol dado de baja mientras tanto se informa.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-632</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo, con el permiso de ver las ventas), &quot;Encargado de depósito&quot; (activo, sin usuarios) y &quot;Repositor&quot; (dado de baja). Usuarios: Ana Gómez (DNI 28456789, activa, con Cajero y Empleado), Juan Pérez (30123456, activo, solo con Cajero), Luis Acosta (25111222, dado de baja, solo con Cajero), Marta Díaz (activa, solo con Empleado) y Sofía Ruiz (pendiente, con Empleado).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación de la baja de Cajero; antes de aceptar, se le asigna Cajero a Marta Díaz; aceptar.</td></tr><tr><td>2</td><td>Pedir la confirmación de la baja de Encargado de depósito; antes de aceptar, Encargado de depósito se da de baja; aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Cajero está dado de baja y Marta Díaz tiene solo Empleado. Paso 2: la ventana de aviso informa &quot;El rol ya está dado de baja.&quot; y no se anuncia su baja otra vez.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1222 — La falla inesperada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1222)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La falla inesperada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si la baja falla de forma inesperada se informe y se anuncie la falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-632</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente. La baja del rol falla (la base no responde).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo, con el permiso de ver las ventas), &quot;Encargado de depósito&quot; (activo, sin usuarios) y &quot;Repositor&quot; (dado de baja). Usuarios: Ana Gómez (DNI 28456789, activa, con Cajero y Empleado), Juan Pérez (30123456, activo, solo con Cajero), Luis Acosta (25111222, dado de baja, solo con Cajero), Marta Díaz (activa, solo con Empleado) y Sofía Ruiz (pendiente, con Empleado).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar en la confirmación de la baja de Cajero y pedir la pantalla de roles.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla muestra &quot;No se pudo dar de baja el rol.&quot; y se anuncia &quot;Baja de rol&quot; como no realizada. Cajero sigue activo y los usuarios conservan sus roles.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1223 — Los roles que no se dan de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1223)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los roles que no se dan de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el rol de gerente, el rol Empleado, uno dado de baja y uno que no existe no se den de baja, en ninguno de los dos pasos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-72 excepción 2; D-634</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo, con el permiso de ver las ventas), &quot;Encargado de depósito&quot; (activo, sin usuarios) y &quot;Repositor&quot; (dado de baja). Usuarios: Ana Gómez (DNI 28456789, activa, con Cajero y Empleado), Juan Pérez (30123456, activo, solo con Cajero), Luis Acosta (25111222, dado de baja, solo con Cajero), Marta Díaz (activa, solo con Empleado) y Sofía Ruiz (pendiente, con Empleado).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación y aceptar en ella, para el rol de gerente.</td></tr><tr><td>2</td><td>Lo mismo para el rol Empleado.</td></tr><tr><td>3</td><td>Lo mismo para Repositor.</td></tr><tr><td>4</td><td>Lo mismo para un rol que no existe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los dos informan &quot;El rol de gerente no se puede dar de baja.&quot;. Paso 2: &quot;El rol de empleado no se puede dar de baja.&quot;. Paso 3: &quot;El rol ya está dado de baja.&quot;. Paso 4: &quot;El rol no existe.&quot;. No se da de baja nada, nadie pierde roles y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1224 — Solo el gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1224)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo el gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que alguien que no es el gerente no pueda pedir la confirmación ni dar de baja un rol.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-72 precondición; D-635</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado (Marta Díaz).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo, con el permiso de ver las ventas), &quot;Encargado de depósito&quot; (activo, sin usuarios) y &quot;Repositor&quot; (dado de baja). Usuarios: Ana Gómez (DNI 28456789, activa, con Cajero y Empleado), Juan Pérez (30123456, activo, solo con Cajero), Luis Acosta (25111222, dado de baja, solo con Cajero), Marta Díaz (activa, solo con Empleado) y Sofía Ruiz (pendiente, con Empleado).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación de la baja de Cajero.</td></tr><tr><td>2</td><td>Aceptar en la confirmación de la baja de Cajero.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos informan &quot;No tiene acceso a los roles.&quot;. Cajero sigue activo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1225 — El usuario que se queda sin roles

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1225)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El usuario que se queda sin roles</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un usuario que se queda sin roles por la baja pierda el acceso en el momento y, al pedir el inicio de sesión, vaya a la pantalla sin pantallas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantallas de roles, ventas y usuarios, modelo y servicio de usuarios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-21; D-574, D-586, D-587, D-632</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente. Además, Juan Pérez tiene otra sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo, con el permiso de ver las ventas), &quot;Encargado de depósito&quot; (activo, sin usuarios) y &quot;Repositor&quot; (dado de baja). Usuarios: Ana Gómez (DNI 28456789, activa, con Cajero y Empleado), Juan Pérez (30123456, activo, solo con Cajero), Luis Acosta (25111222, dado de baja, solo con Cajero), Marta Díaz (activa, solo con Empleado) y Sofía Ruiz (pendiente, con Empleado).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Juan Pérez pide la pantalla de ventas.</td></tr><tr><td>2</td><td>El gerente acepta en la confirmación de la baja de Cajero.</td></tr><tr><td>3</td><td>Juan Pérez pide la pantalla de ventas.</td></tr><tr><td>4</td><td>Juan Pérez pide la pantalla del inicio de sesión.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se muestra la pantalla de ventas. Paso 3: informa que no tiene acceso. Paso 4: va a la pantalla sin pantallas, con &quot;Ups, parece que no posee ningún rol asignado por el momento. Comuníquese con el gerente del sistema para que le asigne uno.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 8. Consultar los permisos y los usuarios de un rol

#### CP-1226 — La ventana de los permisos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1226)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana de los permisos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón Ver permisos abra la ventana con el nombre y la descripción del rol y solo sus permisos, agrupados por módulo y en orden alfabético, sin anunciar nada, y que la del rol de gerente muestre todos los permisos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-73 pasos 1 y 2; D-637, D-638, D-639</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;, activo, con los permisos de ver las ventas, de registrar una venta y de ver el inventario), &quot;Encargado de depósito&quot; (activo, sin usuarios) y &quot;Repositor&quot; (dado de baja). Usuarios: Ana Gómez (DNI 28456789, activa, con Cajero y Empleado), Juan Pérez (30123456, activo, solo con Cajero), Luis Acosta (25111222, dado de baja, solo con Cajero), Marta Díaz (27333444, activa, solo con Empleado) y Sofía Ruiz (35555666, pendiente, con Empleado).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de roles.</td></tr><tr><td>2</td><td>Pedir la ventana de los permisos de Cajero (su botón &quot;Ver permisos&quot;).</td></tr><tr><td>3</td><td>Pedir la ventana de los permisos del rol de gerente.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el botón de Cajero dice &quot;Ver permisos&quot; (sin ícono ni cantidad) y pide su ventana. Paso 2: muestra &quot;Cajero&quot;, &quot;Registra y cobra ventas.&quot; y el botón para cerrar; los títulos &quot;Inventario&quot; y &quot;Ventas&quot;, en ese orden; debajo de Inventario, la descripción del permiso de ver el inventario, y debajo de Ventas, las de ver las ventas y de registrar una venta, en orden alfabético. No aparecen otros permisos ni casillas. No se anuncia nada. Paso 3: muestra &quot;Gerente&quot;, los títulos Clientes, Descuentos, Inventario, Proveedores y Ventas, en ese orden, y todos los permisos del sistema.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1228 — La ventana de los usuarios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1228)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana de los usuarios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón Ver usuarios abra la ventana con el nombre y la descripción del rol y sus usuarios, activos, dados de baja y pendientes, ordenados, con el DNI y el estado, sin anunciar nada, y la ventana de un rol que ningún usuario tiene.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-74 pasos 1 y 2; D-637, D-638, D-640</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;, activo, con los permisos de ver las ventas, de registrar una venta y de ver el inventario), &quot;Encargado de depósito&quot; (activo, sin usuarios) y &quot;Repositor&quot; (dado de baja). Usuarios: Ana Gómez (DNI 28456789, activa, con Cajero y Empleado), Juan Pérez (30123456, activo, solo con Cajero), Luis Acosta (25111222, dado de baja, solo con Cajero), Marta Díaz (27333444, activa, solo con Empleado) y Sofía Ruiz (35555666, pendiente, con Empleado).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de roles.</td></tr><tr><td>2</td><td>Pedir la ventana de los usuarios de Cajero (su botón &quot;Ver usuarios&quot;).</td></tr><tr><td>3</td><td>Pedir la ventana de los usuarios del rol Empleado.</td></tr><tr><td>4</td><td>Pedir la ventana de los usuarios de Encargado de depósito.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el botón de Cajero dice &quot;Ver usuarios&quot; (sin ícono ni cantidad) y pide su ventana. Paso 2: muestra &quot;Cajero&quot;, &quot;Registra y cobra ventas.&quot;, el botón para cerrar y las columnas Nombre, DNI y Estado; las filas, en este orden: Luis Acosta, 25.111.222, Inactivo (gris); Ana Gómez, 28.456.789, Activo (verde); Juan Pérez, 30.123.456, Activo (verde). No aparecen Marta Díaz ni Sofía Ruiz. No se anuncia nada. Paso 3: las filas, en este orden: Marta Díaz, 27.333.444, Activo; Ana Gómez, 28.456.789, Activo; Sofía Ruiz, 35.555.666, Pendiente (amarillo). No aparecen Juan Pérez ni Luis Acosta. Paso 4: muestra &quot;Encargado de depósito&quot; y &quot;Ningún usuario tiene este rol.&quot;, sin filas de usuarios.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1231 — Los roles que no se consultan

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1231)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los roles que no se consultan</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un rol dado de baja y uno que no existe no se consulten.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-641</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;, activo, con los permisos de ver las ventas, de registrar una venta y de ver el inventario), &quot;Encargado de depósito&quot; (activo, sin usuarios) y &quot;Repositor&quot; (dado de baja). Usuarios: Ana Gómez (DNI 28456789, activa, con Cajero y Empleado), Juan Pérez (30123456, activo, solo con Cajero), Luis Acosta (25111222, dado de baja, solo con Cajero), Marta Díaz (27333444, activa, solo con Empleado) y Sofía Ruiz (35555666, pendiente, con Empleado).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir las dos ventanas de Repositor.</td></tr><tr><td>2</td><td>Pedir las dos ventanas de un rol que no existe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las cuatro informan &quot;El rol no existe.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1232 — Solo el gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1232)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo el gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que alguien que no es el gerente no pueda consultar los permisos ni los usuarios de un rol.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-73 y CU-74 precondiciones; D-641</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado (Marta Díaz).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;, activo, con los permisos de ver las ventas, de registrar una venta y de ver el inventario), &quot;Encargado de depósito&quot; (activo, sin usuarios) y &quot;Repositor&quot; (dado de baja). Usuarios: Ana Gómez (DNI 28456789, activa, con Cajero y Empleado), Juan Pérez (30123456, activo, solo con Cajero), Luis Acosta (25111222, dado de baja, solo con Cajero), Marta Díaz (27333444, activa, solo con Empleado) y Sofía Ruiz (35555666, pendiente, con Empleado).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de los permisos de Cajero.</td></tr><tr><td>2</td><td>Pedir la ventana de los usuarios de Cajero.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las dos informan &quot;No tiene acceso a los roles.&quot;, sin los permisos ni los usuarios de Cajero.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 9. Marcar los permisos de un módulo

#### CP-1313 — La casilla de cada módulo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1313)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La casilla de cada módulo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, en la ventana del alta y en la de la modificación, la fila de cada módulo tenga su casilla a la derecha, sin enviarse, con el nombre del módulo como etiqueta, y que ella y las casillas de los permisos del módulo estén unidas por el módulo y llamen a las funciones de la pantalla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-70 paso 2; CU-71 paso 2; D-616, D-624, D-709</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;, activo, con los permisos de ver y de registrar ventas).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana del alta.</td></tr><tr><td>2</td><td>Pedir la ventana de la modificación de Cajero.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En las dos ventanas, cada módulo (Clientes, Descuentos, Inventario, Pedidos, Proveedores y Ventas; Pedidos, desde D-1004) tiene en su fila de título, después del nombre, una casilla con la clase `casilla-modulo`, el id `modulo-` y el módulo en minúscula, `data-modulo` con el nombre del módulo y `onchange=&quot;marcarModulo(this)&quot;`, sin `name` y sin marcar; el nombre del módulo es su etiqueta. Cada casilla de un permiso tiene `data-modulo` con el nombre de su módulo y `onchange=&quot;actualizarModulo('…')&quot;` con ese nombre. La ventana tiene las funciones `marcarModulo` y `actualizarModulo`. Las casillas de los permisos siguen como antes: una por permiso, y en la modificación, solo las dos de Cajero marcadas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 10. Caja blanca de las operaciones (D-927)

#### CP-1657 — Al registrar el alta, otro registró un rol con el mismo nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1657)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al registrar el alta, otro registró un rol con el mismo nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el alta rechaza los datos que el formulario aceptó (otro registró un rol con el mismo nombre en ese instante), vuelva la ventana con el error en el nombre, sin registrar el rol ni anunciar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja blanca (camino 10 del alta)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-70 paso 4 y excepción 4; D-542, D-618, D-927</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo) y &quot;Repositor&quot; (dado de baja). Datos del alta: nombre &quot;Supervisor&quot;, descripción &quot;Controla el local.&quot; y dos permisos.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Aceptar en la ventana con los datos del alta.</td></tr><tr><td>2</td><td>Presionar Aceptar en la confirmación, mientras otro registra un rol &quot;Supervisor&quot; entre el control del formulario y el alta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide la confirmación. Paso 2: no se recarga la pantalla; vuelve la ventana con &quot;Ya existe un rol con ese nombre.&quot;. Queda un solo rol &quot;Supervisor&quot;, el del otro, y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1658 — Al modificar el rol, otro tomó el nombre o lo dio de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1658)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al modificar el rol, otro tomó el nombre o lo dio de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la modificación rechaza los datos que el formulario aceptó (en ese instante otro rol tomó el nombre, o el rol se dio de baja), se vuelva a la ventana con el error o se informe en la ventana de aviso, sin modificar nada ni anunciar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja blanca (caminos 14 y 15 de la modificación)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-71 excepción 5; D-544, D-626, D-927</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;, activo, con los permisos de ver y de registrar ventas) y &quot;Repositor&quot; (dado de baja). Datos de la modificación: nombre &quot;Vendedor&quot;, descripción &quot;Atiende el mostrador.&quot; y los permisos de Cajero.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación de la modificación de Cajero con los datos de la modificación y presionar Aceptar, mientras otro rol toma el nombre &quot;Vendedor&quot; entre el control del formulario y la modificación.</td></tr><tr><td>2</td><td>En otra situación inicial, lo mismo con el nombre &quot;Encargado&quot;, mientras Cajero se da de baja en ese instante.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no se recarga la pantalla; vuelve la ventana con &quot;Ya existe un rol con ese nombre.&quot;. Paso 2: la ventana de aviso informa &quot;No se puede modificar: el rol está dado de baja.&quot;. En ninguno cambian el nombre, la descripción ni los permisos de Cajero, y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1659 — Al dar de baja el rol, otro ya lo había dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1659)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al dar de baja el rol, otro ya lo había dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la baja se rechaza después del control de la vista (otro dio de baja el rol en ese instante), la ventana de aviso lo informe, sin anunciar otra baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja blanca (camino 12 de la baja)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-72; D-544, D-632, D-927</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (activo, con el permiso de ver las ventas), &quot;Encargado de depósito&quot; (activo, sin usuarios) y &quot;Repositor&quot; (dado de baja).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación de la baja de Cajero.</td></tr><tr><td>2</td><td>Presionar Aceptar, mientras otro da de baja Cajero entre el control de la vista y la baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide la confirmación. Paso 2: no se recarga la pantalla; la ventana de aviso informa &quot;El rol ya está dado de baja.&quot;. Cajero queda dado de baja (por el otro) y no se anuncia ninguna baja.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 11. El rendimiento del alta (D-1297)

#### CP-2270 — El alta de un rol en menos de 5 segundos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2270)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta de un rol en menos de 5 segundos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con la base cargada, el alta de un rol responda en menos de 5 segundos (RNF-12).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Rendimiento (integración: vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-12; el alta de rol; D-1297 (en docs/general/pruebas/PRUEBAS_general.md)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El volumen de D-1297, cargado con las operaciones del sistema antes de medir: 1000 productos empaquetados (REN0001 a REN1000, &quot;Caja de tornillos 6x40 n.º 1&quot; a &quot;n.º 1000&quot;, precio de compra 100,00 más su número, stock 1000), 500 ventas en los dos meses terminados, 200 clientes, 100 proveedores (Distribuidora Pérez S.R.L., ventas@perez.com.ar, con un catálogo de los 1000 productos a 90,00), 1000 logs (el alta de cada producto) y 100 usuarios activos (la gerente Gabriela Gómez y 99 empleados), más la cuenta pendiente de María Gómez. Una sesión de la gerente. Los correos quedan en memoria; las tareas se ejecutan en el momento; los archivos van a una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El rol &quot;Supervisor&quot;, con la descripción &quot;Controla el local.&quot; y los permisos de ver las ventas y ver el inventario.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar los datos en &quot;Agregar rol&quot; y tocar &quot;Aceptar&quot;: se pide la confirmación.</td></tr><tr><td>2</td><td>Tocar &quot;Aceptar&quot; y medir el tiempo hasta la respuesta, con lo que dispara (correos, anuncios y tareas).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: menos de 5 segundos. Supervisor queda registrado con esos dos permisos y la pantalla se recarga.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

### 4.1 Casos en orden numérico

| CP | Título | Sección |
|---|---|---|
| CP-1069 | Sin sesión se pide iniciar sesión | 1 |
| CP-1070 | Solo el gerente entra | 1 |
| CP-1072 | El botón Usuarios del menú | 1 |
| CP-1073 | Pestañas y título | 2 |
| CP-1074 | Muestra solo los roles activos, ordenados por nombre | 2 |
| CP-1075 | Datos de cada rol | 2 |
| CP-1192 | Los botones de cada rol | 2 |
| CP-1076 | Paginación y total | 3 |
| CP-1079 | Buscar por nombre | 4 |
| CP-1080 | Búsqueda sin botón | 4 |
| CP-1082 | Búsqueda con datos alterados | 4 |
| CP-1193 | La ventana del alta | 5 |
| CP-1194 | Aceptar con datos válidos pide la confirmación | 5 |
| CP-1195 | Datos obligatorios | 5 |
| CP-1196 | Los largos | 5 |
| CP-1197 | El nombre repetido | 5 |
| CP-1198 | Lo cargado se conserva | 5 |
| CP-1199 | Cancelar de la confirmación | 5 |
| CP-1200 | Aceptar en la confirmación registra el rol | 5 |
| CP-1201 | Aceptar en la confirmación vuelve a controlar | 5 |
| CP-1202 | La falla inesperada | 5 |
| CP-1203 | Solo el gerente | 5 |
| CP-1207 | La ventana de la modificación | 6 |
| CP-1208 | Aceptar pide la confirmación | 6 |
| CP-1209 | Los datos inválidos | 6 |
| CP-1210 | Cancelar de la confirmación | 6 |
| CP-1211 | Aceptar en la confirmación modifica el rol | 6 |
| CP-1212 | Aceptar en la confirmación vuelve a controlar | 6 |
| CP-1213 | La falla inesperada | 6 |
| CP-1214 | Los roles que no se modifican | 6 |
| CP-1215 | Solo el gerente | 6 |
| CP-1216 | El rol Empleado se modifica | 6 |
| CP-1217 | Quitar un permiso corta una operación en curso | 6 |
| CP-1218 | La confirmación de la baja | 7 |
| CP-1220 | Aceptar en la confirmación da de baja el rol | 7 |
| CP-1221 | Aceptar en la confirmación vuelve a controlar | 7 |
| CP-1222 | La falla inesperada | 7 |
| CP-1223 | Los roles que no se dan de baja | 7 |
| CP-1224 | Solo el gerente | 7 |
| CP-1225 | El usuario que se queda sin roles | 7 |
| CP-1226 | La ventana de los permisos | 8 |
| CP-1228 | La ventana de los usuarios | 8 |
| CP-1231 | Los roles que no se consultan | 8 |
| CP-1232 | Solo el gerente | 8 |
| CP-1313 | La casilla de cada módulo | 9 |
| CP-1657 | Al registrar el alta, otro registró un rol con el mismo nombre | 10 |
| CP-1658 | Al modificar el rol, otro tomó el nombre o lo dio de baja | 10 |
| CP-1659 | Al dar de baja el rol, otro ya lo había dado de baja | 10 |
| CP-2270 | El alta de un rol en menos de 5 segundos | 11 |

### 4.2 Sección → casos

| Sección | CP |
|---|---|
| 1. Acceso | CP-1069, CP-1070, CP-1072 |
| 2. La pantalla | CP-1073, CP-1074, CP-1075, CP-1192 |
| 3. Paginación y total | CP-1076 |
| 4. Búsqueda | CP-1079, CP-1080, CP-1082 |
| 5. El alta de un rol | CP-1193, CP-1194, CP-1195, CP-1196, CP-1197, CP-1198, CP-1199, CP-1200, CP-1201, CP-1202, CP-1203 |
| 6. La modificación de un rol | CP-1207, CP-1208, CP-1209, CP-1210, CP-1211, CP-1212, CP-1213, CP-1214, CP-1215, CP-1216, CP-1217 |
| 7. La baja de un rol | CP-1218, CP-1220, CP-1221, CP-1222, CP-1223, CP-1224, CP-1225 |
| 8. Consultar los permisos y los usuarios de un rol | CP-1226, CP-1228, CP-1231, CP-1232 |
| 9. Marcar los permisos de un módulo | CP-1313 |
| 10. Caja blanca de las operaciones | CP-1657, CP-1658, CP-1659 |
| 11. El rendimiento del alta | CP-2270 |

### 4.3 Elemento de la documentación → casos

| Elemento | CP |
|---|---|
| CU-70 | CP-1193, CP-1194, CP-1195, CP-1196, CP-1197, CP-1200, CP-1201, CP-1203, CP-1313, CP-1657 |
| CU-71 | CP-1207, CP-1208, CP-1209, CP-1211, CP-1214, CP-1215, CP-1313, CP-1658 |
| CU-72 | CP-1218, CP-1220, CP-1223, CP-1224, CP-1659 |
| CU-73 | CP-1226, CP-1232 |
| CU-74 | CP-1228, CP-1232 |
| CU-75 | CP-1069, CP-1070, CP-1074, CP-1076, CP-1079, CP-1080 |
| CO-76 | CP-1200 |
| CO-80 | CP-1220 |
| RF-21 | CP-1070, CP-1217, CP-1225 |
| D-541 | CP-1196 |
| D-542 | CP-1197, CP-1657 |
| D-544 | CP-1658, CP-1659 |
| D-547 | CP-1195, CP-1196, CP-1197, CP-1209 |
| D-550 | CP-1075, CP-1192 |
| D-551 | CP-1072, CP-1073 |
| D-552 | CP-1069, CP-1070, CP-1072 |
| D-553 | CP-1074, CP-1075 |
| D-554 | CP-1079, CP-1080 |
| D-555 | CP-1076 |
| D-556 | CP-1082 |
| D-557 | CP-1080 |
| D-573 | CP-1216 |
| D-574 | CP-1217, CP-1225 |
| D-586 | CP-1225 |
| D-587 | CP-1225 |
| D-614 | CP-1193 |
| D-615 | CP-1193 |
| D-616 | CP-1193, CP-1313 |
| D-617 | CP-1194, CP-1195, CP-1198, CP-1199 |
| D-618 | CP-1200, CP-1201, CP-1202, CP-1657 |
| D-619 | CP-1193 |
| D-620 | CP-1203 |
| D-622 | CP-1211, CP-1217 |
| D-623 | CP-1207 |
| D-624 | CP-1207, CP-1313 |
| D-625 | CP-1208, CP-1209, CP-1210 |
| D-626 | CP-1211, CP-1212, CP-1213, CP-1217, CP-1658 |
| D-627 | CP-1214, CP-1216 |
| D-628 | CP-1215 |
| D-630 | CP-1218 |
| D-631 | CP-1218 |
| D-632 | CP-1220, CP-1221, CP-1222, CP-1225, CP-1659 |
| D-633 | CP-1218 |
| D-634 | CP-1223 |
| D-635 | CP-1224 |
| D-637 | CP-1226, CP-1228 |
| D-638 | CP-1226, CP-1228 |
| D-639 | CP-1226 |
| D-640 | CP-1228 |
| D-641 | CP-1231, CP-1232 |
| D-709 | CP-1313 |
| D-927 | CP-1657, CP-1658, CP-1659 |
| RNF-12 | CP-2270 |
| D-1297 (en docs/general/pruebas/PRUEBAS_general.md) | CP-2270 |

Decisiones generales, que no prueba un caso en particular y por eso no están en la tabla: la corrección del TF, D-558; cómo se prueba, D-621, D-629, D-636 y D-642.

---

## 5. Cambios a realizar en la documentación del TF

| Documento | Cambio | Decisión |
|---|---|---|
| Lista de casos de uso, CU-75 | &quot;El gerente busca un rol por su nombre/apellido&quot;: es &quot;por su nombre&quot;, como en el caso de uso extendido. | D-558 |
| CU-70 (paso 6) | El rol queda disponible para asignarse &quot;mediante el CU-46&quot; (dice CU-45). | D-614 |
| CU-71 (pasos 2, 3 y 5; postcondición) y CO-78 | La modificación de un rol también cambia sus permisos, en la misma ventana del alta, y Aceptar pide una confirmación antes de modificar. | D-622, D-624, D-625 |
| CU-72 (paso 2) | La confirmación muestra a cada usuario con su DNI y marca a los que quedarán sin roles. | D-631 |
| CU-70 (pasos 2 y 3) | La ventana muestra la descripción de cada permiso, agrupados por módulo en orden alfabético, y Aceptar pide una confirmación antes de registrar. | D-616, D-617 |
| CU-70 (paso 2) y CU-71 (paso 2) | Cada módulo de la lista de permisos tiene una casilla que marca o desmarca todos sus permisos, y se marca sola cuando todos están marcados. | D-709 |
