# Pruebas — Pantallas del módulo de Usuarios

| | |
|---|---|
| **Módulo** | Gestión de usuarios (pantallas) |
| **Alcance de esta versión** | Paso 3 del plan del módulo (D-559): el inicio y el cierre de sesión (CU-49, CU-50; D-583 a D-593). Paso 4: el registro (CU-47; D-594 a D-602). Paso 5: la pantalla de usuarios (CU-51, CU-52, CU-53; D-603 a D-613), junto con la pantalla de roles (en el documento de roles). Paso 6: confirmar o rechazar un registro (CU-42; D-643 a D-649). Paso 7: modificar los roles de un usuario (CU-46; D-650 a D-657). Paso 8: dar de baja un usuario (CU-44; D-658 a D-665). Paso 9: Mi cuenta (CU-45 y CU-43; D-666 a D-674). Los avisos del inicio de sesión, con un formulario (D-676). La contraseña no vuelve en la confirmación del registro (D-677). La confirmación del correo del registro (D-685 a D-689). Paso 10: el ingreso con Google (CU-48, CU-49; D-693 a D-697). El diseño de Mi cuenta (D-698). El recorrido completo del registro con Google (D-905). El recorrido completo de cada caso de uso (D-948). El rendimiento del alta (D-1297, en PRUEBAS_general.md; RNF-12). |
| **Código de pruebas** | `apps/usuarios/tests/test_sesion.py` (paso 3) `apps/usuarios/tests/test_registro.py` (paso 4) `apps/usuarios/tests/test_usuarios.py` (paso 5) `apps/usuarios/tests/test_confirmar_registro.py` (paso 6) `apps/usuarios/tests/test_modificar_roles.py` (paso 7) `apps/usuarios/tests/test_baja_usuario.py` (paso 8) y `apps/usuarios/tests/test_mi_cuenta.py` (paso 9); los avisos del inicio de sesión (D-676), en `test_sesion.py`; la contraseña en la confirmación del registro (D-677), en `test_registro.py`; el ingreso con Google (paso 10), en `test_google.py`; el recorrido completo del registro con Google (D-905), en `test_google.py`, sección 18; el recorrido completo de CU-42 y CU-48 (D-948), en `test_confirmar_registro.py` y `test_google.py`, sección 20 |
| **Documentos relacionados** | [PRUEBAS_usuarios_modelos.md](PRUEBAS_usuarios_modelos.md) (el usuario y los permisos, D-559 a D-581); [PRUEBAS_general.md](../../general/pruebas/PRUEBAS_general.md) (la sesión, D-245 a D-247) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-1141 y D-583 en adelante). El estado se completa después de ejecutar la prueba.

---

## 1. Estrategia

- **Qué se prueba.** El inicio de sesión y sus mensajes (D-584, D-585), adónde se va (D-586), la pantalla sin pantallas (D-587), el bloqueo (D-588), el cierre con confirmación (D-589), los avisos (D-590), la sesión vencida (D-591) y que las pantallas no se guarden en el navegador (D-592). El registro: la pantalla (D-595), el control de los datos (D-596), la ventana de confirmación (D-597), Aceptar (D-598), Cancelar (D-599), los avisos al gerente (D-600) y la sesión iniciada (D-601). La pantalla de usuarios: el acceso (D-609), la pantalla (D-604), la lista (D-605), la búsqueda (D-606), el filtro por estado (D-607), la paginación (D-608), los roles del usuario (D-610), las acciones (D-611) y el formulario de la búsqueda (D-612). Confirmar o rechazar un registro: los botones (D-643), la confirmación (D-644), Aceptar (D-645, D-646), los correos (D-647) y los registros que no se pueden confirmar ni rechazar (D-648). Modificar los roles: el botón (D-650), la ventana (D-651), la búsqueda y la caja (D-652), el formulario (D-653), la confirmación (D-654), Aceptar (D-655) y los que no se modifican (D-656). Dar de baja un usuario: el botón (D-658), no darse de baja a sí mismo (D-659), la confirmación (D-660), la contraseña (D-661), Aceptar y el cierre de la sesión (D-662), el correo (D-663) y los que no se dan de baja (D-664). Mi cuenta: los datos que se modifican (D-666), cómo se abre (D-667), la consulta (D-668), el formulario (D-669), la confirmación (D-670), Aceptar (D-671), los mensajes en las pantallas sin pantallas y sin acceso (D-672) y el acceso (D-673). Los avisos del inicio de sesión que llegan en la dirección (D-676). La contraseña, que no vuelve en la confirmación del registro (D-677). La confirmación del correo: Aceptar (D-685), el correo (D-686), el enlace (D-687) y los mensajes (D-688), como dice D-689. El ingreso con Google: los botones (D-693), la ida y la vuelta (D-694), iniciar sesión (D-695) y registrarse (D-696), como dice D-697.
- **Cómo.** Como dicen D-593, D-602, D-613, D-649, D-657, D-665 y D-674.

---

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-583 | **Paso 3 del plan: el inicio y el cierre de sesión** (CU-49, CU-50; D-559). Las pantallas del inicio de sesión, del usuario sin pantallas y de la confirmación del cierre; los mensajes; adónde se va después de iniciar sesión; el bloqueo por intentos fallidos; los avisos al gerente; el aviso de la sesión vencida, y que las pantallas no queden guardadas en el navegador. El ingreso con Google (alternativa del paso 2 de CU-49) es del paso 10. |
| D-584 | **La pantalla y el formulario** (CU-49 pasos 2 y 3; respuestas del autor, 10/11/2026). La dirección `usuarios:login` (la que ya usan las demás pantallas para pedir que se inicie sesión). `LoginForm`, con los campos `correo` y `contrasena` (CU-49: &quot;correo electrónico y contraseña&quot;). Las vistas del inicio y del cierre de sesión y la pantalla sin pantallas van en `apps/usuarios/views/sesion.py` (pauta del autor: las vistas, en una carpeta `views`). |
| D-585 | **Los mensajes del inicio de sesión** (CU-49 pasos 4 y 5, excepciones 4, 5a y 5b; respuestas del autor, 10/11/2026). Sin el correo: El correo es obligatorio. Sin la contraseña: La contraseña es obligatoria. (los dos, si faltan los dos; los mensajes de D-571). Un correo que no corresponde a ninguna cuenta, una contraseña incorrecta o un correo con un formato inválido: Las credenciales son inválidas., sin decir cuál de los dos datos falló. Con la contraseña correcta, una cuenta pendiente: Su registro todavía no fue aprobado por el gerente.; una cuenta dada de baja: Su cuenta ya no está activa. Estos dos se informan solo si la contraseña es correcta (el paso 4 va antes que el 5): así no se puede averiguar el estado de una cuenta ajena. En todos estos casos no se inicia la sesión. |
| D-586 | **Adónde se va después de iniciar sesión** (CU-49 paso 6; respuestas del autor, 10/11/2026; modifica D-247). A la primera pantalla que el usuario puede ver, en el orden del menú lateral: Inventario (`inventario.ver_inventario`), Ventas (`ventas.ver_ventas`), Clientes (`clientes.ver_clientes`) y Descuentos (`descuentos.ver_descuentos`). Si no puede ver ninguna, a la pantalla sin pantallas (D-587). Lo mismo si, con la sesión iniciada, se pide la pantalla del inicio de sesión. Volver a la pantalla donde estaba el usuario sigue pendiente (D-247). |
| D-587 | **La pantalla sin pantallas** (respuestas del autor, 10/11/2026). La dirección `usuarios:sin_rol` (`/sin-rol/`). El menú lateral solo tiene &quot;Cambiar tema&quot; y &quot;Cerrar sesión&quot;, y en el medio de la pantalla un mensaje: sin roles, &quot;Ups, parece que no posee ningún rol asignado por el momento. Comuníquese con el gerente del sistema para que le asigne uno.&quot;; con roles que no le dan ninguna pantalla para ver, &quot;Ups, parece que sus roles no le dan acceso a ninguna pantalla por el momento. Comuníquese con el gerente del sistema para que le asigne uno.&quot;. Un usuario que sí puede ver alguna pantalla y pide esta dirección va a su primera pantalla (D-586); sin sesión, se pide iniciarla. |
| D-588 | **El bloqueo por intentos fallidos** (requisito nuevo del autor, 10/11/2026). Después de 5 intentos fallidos desde un mismo dispositivo, ese dispositivo no puede iniciar sesión de ninguna forma, con ningún correo, durante 5 minutos desde el quinto fallo: cualquier intento informa Demasiados intentos fallidos. Intente nuevamente en 5 minutos., aunque las credenciales sean correctas, sin controlarlas y sin contarlo. A los 5 minutos justos ya se puede. Cuenta como fallido solo un intento con credenciales inválidas (D-585); no cuentan los campos vacíos ni una cuenta pendiente o dada de baja con la contraseña correcta. Iniciar sesión vuelve a cero la cuenta de fallos, y al terminar el bloqueo hay otros 5 intentos. Los demás dispositivos no se afectan (opción a, elegida por el autor: un bloqueo de todo el sistema dejaría que cualquiera deje afuera a todos). El dispositivo se reconoce por su dirección, que se lee en un solo lugar, `direccion_del_dispositivo(request)`; al desplegar detrás de un proxy hay que ajustar ese lugar. Los intentos se cuentan en la caché. (El tiempo del bloqueo cambió a 20 segundos: D-765.) |
| D-589 | **El cierre de sesión con confirmación** (CU-50 pasos 1 a 3 y secuencia alternativa 2; respuestas del autor, 10/11/2026). El botón &quot;Cerrar sesión&quot; del menú abre una ventana (`usuarios:confirmar_cierre`, la ventana de confirmación del sistema) con &quot;¿Está seguro de que quiere cerrar la sesión?&quot; y los botones Aceptar y Cancelar. Cancelar la cierra sin cambiar nada. Aceptar cierra la sesión (`usuarios:logout`, solo por POST, para que una página ajena no pueda cerrarla) y lleva al inicio de sesión; desde entonces, cualquier pantalla pide iniciarla de nuevo. |
| D-590 | **Los avisos al gerente** (CU-49 paso 7, CU-50 paso 4; respuestas del autor, 10/11/2026). Se anuncian solo para el gerente (`solo_gerente`, como D-463): el inicio de sesión (&quot;Inicio de sesión&quot;, &quot;Juan Pérez inició sesión.&quot;); el cierre (&quot;Cierre de sesión&quot;, &quot;Juan Pérez cerró la sesión.&quot;); el bloqueo, una vez, al empezar (&quot;Inicio de sesión bloqueado&quot;, &quot;5 intentos fallidos desde el dispositivo 192.168.100.20, con el correo juan@gama.com.&quot;, con el correo del último intento); y la sesión vencida (D-591). Los intentos rechazados no se anuncian. **Nota (D-1266, 23/11/2026):** el dato `solo_gerente` ya no existe; a quién le llega cada notificación lo decide la tabla de destinatarios del módulo de notificaciones (D-1255). |
| D-591 | **El aviso de la sesión vencida** (CU-50 excepción 1; respuestas del autor, 10/11/2026). Una tarea, `avisar_sesiones_vencidas`, corre cada 5 minutos: por cada sesión vencida de un usuario avisa al gerente (&quot;Sesión vencida&quot;, &quot;Juan Pérez: la sesión venció por inactividad a las 14:32 (última actividad: 12:32).&quot;, con las horas locales: el vencimiento guardado en la sesión, y dos horas antes, D-245) y la borra; una sesión vencida sin usuario se borra sin avisar. Para el usuario no cambia nada: al volver, se le pide iniciar sesión (D-246). |
| D-592 | **Las pantallas no se guardan en el navegador** (CU-50 paso 3; R-10: el equipo del local es compartido; respuestas del autor, 10/11/2026). Todas las respuestas del sistema llevan `Cache-Control: no-store` (un middleware, `SinCacheMiddleware`): así el botón &quot;Atrás&quot; vuelve a pedirle la pantalla al servidor y, sin sesión, lleva al inicio de sesión, en lugar de mostrar los datos que había. Los archivos estáticos (estilos, scripts, imágenes) no lo llevan. |
| D-593 | **Cómo se prueba.** Con el cliente de pruebas de Django, como el navegador. Los usuarios, con el ayudante (D-579) y la contraseña conocida. El dispositivo se distingue por la dirección del pedido (`REMOTE_ADDR`). La hora se fija para el bloqueo y la sesión vencida. Los avisos, con un oyente de prueba en la señal de los anuncios. En la configuración de las pruebas la caché es en memoria (no el Redis del sistema), y se vacía antes de cada prueba. |
| D-594 | **Paso 4 del plan: el registro** (CU-47; RF-18, RF-19; CO-59, CO-60; D-559). La pantalla del registro, su ventana de confirmación y los avisos al gerente. Los datos, sus reglas, sus mensajes, que el DNI y el correo no se repitan y la operación que registra la cuenta ya están decididos y hechos (D-562 a D-566, D-571): la pantalla los usa. El registro con Google (CU-48) es del paso 10. |
| D-595 | **La pantalla** (CU-47 pasos 1 y 2; DSS de CU-47; diseño entregado por el autor, 10/11/2026). Una página propia, sin menú lateral: `usuarios:registro`. Se llega desde el enlace de registro de la pantalla del inicio de sesión (su texto no cambia). Tiene el título &quot;Registrarse&quot;; los campos, en este orden y con estos textos de ayuda: Nombre (&quot;Ingrese su nombre&quot;), Apellido (&quot;Ingrese su apellido&quot;), DNI (&quot;Sin puntos&quot;), Teléfono (&quot;Ingrese su teléfono&quot;), Dirección (&quot;Calle, número y localidad&quot;), Correo electrónico (&quot;nombre@correo.com&quot;), Contraseña (&quot;Ingrese una contraseña&quot;) y Confirmar contraseña (&quot;Repita la contraseña&quot;); en cada contraseña, un botón para mostrarla (&quot;Mostrar contraseña&quot;); los botones Registrar y Cancelar, y &quot;Cambiar tema&quot; arriba a la derecha. `RegistroForm`, con los campos `nombre_usuario`, `apellido_usuario`, `dni_usuario`, `telefono_usuario`, `direccion_usuario`, `correo_usuario`, `contrasena_usuario` y `confirmacion_contrasena` (los nombres del modelo relacional, como en los contratos). La vista va en `apps/usuarios/views/registro.py`. |
| D-596 | **Registrar controla los datos** (CU-47 pasos 3 y 4, excepciones 4a, 4b y 5; respuestas del autor, 10/11/2026). El botón Registrar controla todos los datos con las reglas y los mensajes del usuario (D-562 a D-564, D-571) y, además, la confirmación de la contraseña: vacía, &quot;Debe repetir la contraseña.&quot;; distinta, &quot;Las contraseñas no coinciden.&quot;. Con errores, se informan todos juntos, cada uno debajo de su campo; no se abre la ventana, no se guarda nada y el formulario conserva lo escrito, menos las dos contraseñas, que se vuelven a escribir. |
| D-597 | **La ventana de confirmación** (CU-47 paso 3; respuestas del autor, 10/11/2026). Sin errores, Registrar abre una ventana con la pregunta &quot;¿Está seguro de que quiere registrarse con estos datos?&quot;, los datos para revisarlos (nombre, apellido, DNI, teléfono, dirección y correo; la contraseña no se muestra) y los botones Aceptar y Cancelar. Como en las demás confirmaciones del sistema, la ventana lleva una copia oculta de los datos, y Aceptar envía esa copia. Cancelar cierra la ventana y el formulario queda como estaba, con todo lo escrito. La copia no lleva las contraseñas: ver D-677. |
| D-598 | **Aceptar registra la cuenta** (CU-47 pasos 5 a 8; CO-60; respuestas del autor, 10/11/2026). Los datos se controlan otra vez, con las reglas del usuario: si algo cambió mientras tanto (por ejemplo, otra persona se registró con el mismo DNI) o la copia no es válida, se informa en el formulario y no se registra nada. Si están bien, se registra la cuenta pendiente, con el rol Empleado (D-566), y se lleva al solicitante a la pantalla del inicio de sesión con el mensaje &quot;Su registro quedó pendiente de confirmación. Le avisaremos por correo cuando el gerente lo apruebe.&quot; Hasta que el gerente la confirme, la cuenta no puede iniciar sesión (D-585). |
| D-599 | **Cancelar** (CU-47, secuencia alternativa 3; diseño del autor). El botón Cancelar de la pantalla vuelve al inicio de sesión y descarta lo escrito, sin guardar nada. |
| D-600 | **Los avisos al gerente** (CU-47 paso 7, RF-19; respuestas del autor, 10/11/2026). Los dos, solo para el gerente (el usuario gerente activo, D-575), después de que la cuenta quedó registrada. La notificación del sistema (`solo_gerente`): &quot;Solicitud de registro&quot;, &quot;Juan Pérez (juan@gama.com) solicitó registrarse.&quot;. El correo, con el asunto &quot;Nueva solicitud de registro: Juan Pérez&quot; y el texto &quot;Hola Ricardo:<br><br>Juan Pérez solicitó registrarse en el sistema con estos datos:<br>- DNI: 30123456<br>- Correo: juan@gama.com<br>- Teléfono: 3874123456<br>- Dirección: Av. Belgrano 1250, Salta<br><br>Podés confirmar o rechazar la solicitud desde la pantalla de usuarios.<br><br>-Gama&quot; (nunca la contraseña). El correo sale aparte: el solicitante no espera a que se envíe. Si no se puede enviar, el registro queda hecho igual y la notificación llega igual. **Nota (D-1266, 23/11/2026):** el dato `solo_gerente` ya no existe; a quién le llega cada notificación lo decide la tabla de destinatarios del módulo de notificaciones (D-1255). |
| D-601 | **Con la sesión iniciada** (respuesta del autor, 10/11/2026; como D-586). Pedir la pantalla del registro, o enviar cualquiera de sus pasos, lleva a la primera pantalla que el usuario puede ver, sin registrar nada. |
| D-602 | **Cómo se prueba el registro.** Con el cliente de pruebas de Django, como el navegador; la ventana y Aceptar, como los pide HTMX. Los correos quedan en memoria; el correo que falla se simula con un envío que falla. Las tareas de Celery corren en el momento, y lo que sale después de guardar se ejecuta con el capturador de Django de esos pasos. Los avisos, con un oyente de prueba en la señal de los anuncios. El gerente es el usuario gerente &quot;Ricardo Lovera&quot;, creado con el ayudante (D-579). |
| D-603 | **Paso 5 del plan: la pantalla de usuarios** (CU-51, CU-52, CU-53; RF-18; D-559; respuestas del autor, 10/11/2026). La lista de usuarios con la búsqueda, el filtro por estado, la fila que se despliega y la ventana de los roles del usuario, con las pestañas Usuarios y Roles. La pantalla de roles se hace en este mismo paso: es el paso 2 del plan de roles, con su borrador revisado (D-550 a D-558, en el documento de roles). Confirmar o cancelar un registro, modificar y dar de baja tienen sus pasos (6, 7 y 8). |
| D-604 | **La pantalla** (captura aportada por el autor, 10/11/2026). Arriba, las pestañas &quot;Usuarios&quot; (activa) y &quot;Roles&quot;, que lleva a la pantalla de roles. El título de la barra superior es &quot;Usuarios&quot;, con el contador (&quot;N usuarios&quot;), como en roles (D-551). Debajo, la barra &quot;Buscar usuario&quot;, el selector Nombre / DNI y el selector del estado. Las columnas, en este orden: Nombre y apellido, DNI, Teléfono, Roles, Estado y Acciones. La flecha al lado del nombre despliega una fila con la dirección y el correo, como en ventas e inventario (se abre y se cierra en el navegador; los datos ya vienen en la página). |
| D-605 | **La lista** (CU-51 y CU-52, secuencia alternativa; D-561; respuestas del autor, 10/11/2026). Muestra **todos** los usuarios: pendientes, activos y dados de baja, con o sin búsqueda (el paso 2 de CU-51 y CU-52 dice &quot;usuarios activos&quot;; se corrige en el TF). Ordenados por apellido y después por nombre. Cada fila: el nombre y el apellido (&quot;Juan Pérez&quot;), el DNI con puntos (&quot;30.123.456&quot;), el teléfono tal como se guardó (solo los dígitos, como en clientes) y el estado: &quot;Pendiente&quot; (amarillo), &quot;Activo&quot; (verde) o &quot;Inactivo&quot; (gris). |
| D-606 | **La búsqueda** (CU-51, CU-52; como en clientes, D-435; respuestas del autor, 10/11/2026). Busca a medida que se escribe, sin botón; la búsqueda se usa sin los espacios de los extremos, y sin texto no restringe. **Por nombre:** los usuarios cuyo nombre, apellido o nombre completo (&quot;Juan Pérez&quot;) contiene el texto, sin distinguir mayúsculas; las tildes sí se distinguen. **Por DNI:** los usuarios cuyo DNI contiene el texto, sin contar los puntos escritos (&quot;30.123&quot; encuentra 30123456). |
| D-607 | **El filtro por estado** (captura del autor; respuestas del autor, 10/11/2026). El selector tiene &quot;Estado: todos&quot; (por defecto), &quot;Pendiente&quot;, &quot;Activo&quot; e &quot;Inactivo&quot;. Se combina con la búsqueda (por ejemplo, &quot;Juan&quot; entre los pendientes) y se aplica al cambiarlo, sin botón. |
| D-608 | **Paginación y total** (CU-51 y CU-52 paso 3; como en las otras listas). 15 usuarios por página. El total de resultados (de todas las páginas) se muestra en el encabezado: &quot;N usuarios&quot; o &quot;1 usuario&quot;. Sin resultados: No se encontraron usuarios. |
| D-609 | **Solo el gerente** (RF-18; precondición de CU-51, CU-52 y CU-53; respuestas del autor, 10/11/2026). Se controla con `es_gerente` (D-575): no es un permiso que se le pueda dar a otro rol, así que un rol con todos los permisos no da acceso. Sin sesión, se pide iniciarla. Un usuario que no es el gerente ve la pantalla común de que no tiene acceso (&quot;No tiene acceso a los usuarios.&quot;), también si busca o pide la ventana de los roles. El botón &quot;Usuarios&quot; del menú lateral (en el grupo Administración, que solo ve el gerente) lleva a esta pantalla, y se marca como activo en las pantallas de usuarios y de roles. |
| D-610 | **Los roles del usuario** (CU-53, CO-64; respuestas del autor, 10/11/2026). El botón &quot;Ver&quot; de la columna Roles abre una ventana con los roles asignados al usuario: el nombre y la descripción de cada uno, ordenados por nombre, y un botón Cerrar. Sin roles: &quot;El usuario no tiene roles asignados.&quot; Si el usuario ya no existe (por ejemplo, se canceló su registro mientras tanto), la ventana de aviso común informa &quot;El usuario no existe.&quot; Es una consulta: no se anuncia. |
| D-611 | **Las acciones** (captura del autor; respuestas del autor, 10/11/2026). La columna Acciones aparece desde este paso. Un usuario activo tiene los botones de modificar (&quot;Modificar usuario&quot;) y de dar de baja (&quot;Dar de baja usuario&quot;), que todavía no hacen nada: se implementan en los pasos 7 y 8. El usuario gerente tiene solo el de modificar, porque nunca se da de baja (RF-21, D-566). Un usuario pendiente no tiene botones por ahora: en el paso 6 tendrá &quot;Confirmar registro&quot; y &quot;Cancelar registro&quot; (revisado el 11/11/2026: el segundo se llama &quot;Rechazar registro&quot;, D-643). Revisado el 11/11/2026: el botón de modificar pasa a ser &quot;Modificar roles&quot; y el usuario gerente no lo tiene (D-650). Un usuario inactivo no tiene botones. |
| D-612 | **Lo enviado se controla con un formulario** (pautas del autor; como D-439). `FiltroUsuariosForm` controla la búsqueda (`q`), el campo (`campo`: &quot;nombre&quot; o &quot;dni&quot;) y el estado (`estado`): un dato que no se puede validar toma su valor por defecto (sin texto, &quot;nombre&quot; o todos los estados), sin error. Los enlaces de las páginas llevan solo lo validado. Las consultas (mostrar, buscar, filtrar y ver los roles) no se anuncian. |
| D-613 | **Nombres y cómo se prueba.** Las vistas van en `apps/usuarios/views/usuarios.py`. Las direcciones: `usuarios:usuarios` (`/usuarios/`) y `usuarios:roles_usuario` (`/usuarios/<id>/roles/`, la ventana). Los parámetros `q`, `campo`, `estado` y `page`; los datos que la pantalla entrega a la plantilla: la página de usuarios (`usuarios`) y el total (`total_resultados`). Al buscar o filtrar desde la pantalla (un pedido de HTMX) se devuelve solo la tabla con el total, marcado para reemplazar al del encabezado, como en clientes. Lo demás se verifica sobre la página que recibe el usuario, con el cliente de pruebas de Django; los usuarios, con el ayudante (D-579); los anuncios, con un oyente de prueba. |
| D-643 | **Paso 6: confirmar o rechazar un registro** (CU-42; CO-48, CO-49; RF-18, RF-19; D-559). Las operaciones ya están decididas y hechas: `usuario.confirmar_registro()` activa la cuenta y `usuario.rechazar_registro()` la borra, para que su DNI y su correo se puedan volver a usar; las dos, solo con un registro pendiente (D-566). Un usuario pendiente tiene en la columna Acciones dos botones de ícono, como los demás de la columna: &quot;Confirmar registro&quot; (una tilde) y &quot;Rechazar registro&quot; (una cruz), con su nombre al pasar el mouse (respuestas del autor, 11/11/2026: el segundo se llamaba &quot;Cancelar registro&quot; en D-611; se usa &quot;rechazar&quot;, como en la secuencia alternativa de CU-42). Los usuarios activos e inactivos no los tienen. |
| D-644 | **La confirmación** (CU-42 pasos 1 a 3; DSS de CU-42; respuestas del autor, 11/11/2026). Cada botón abre la ventana de confirmación común, con la pregunta &quot;¿Está seguro de que quiere confirmar el registro de María Gómez (35.987.654)?&quot; o &quot;¿Está seguro de que quiere rechazar el registro de María Gómez (35.987.654)? Sus datos se descartarán.&quot; y, debajo, los datos del solicitante para revisarlos, como en la confirmación del registro (D-597): &quot;Nombre: María&quot;, &quot;Apellido: Gómez&quot;, &quot;DNI: 35.987.654&quot;, &quot;Teléfono: 3758456677&quot;, &quot;Dirección: Belgrano 1234&quot; y &quot;Correo: maria.gomez@correo.com&quot;. Los botones son Aceptar y Cancelar; Cancelar cierra la ventana sin cambiar nada. |
| D-645 | **Aceptar al confirmar** (CU-42 pasos 4 a 6; CO-49; respuestas del autor, 11/11/2026). Se activa la cuenta con `confirmar_registro()`, que vuelve a controlar que siga pendiente; conserva el rol Empleado que recibió al registrarse (D-565). Se le envía el correo de la cuenta activa (D-647), la pantalla de usuarios se recarga y muestra &quot;Usuario &quot;María Gómez&quot; dado de alta con éxito.&quot;, y se anuncia &quot;Alta de usuario&quot; con el nombre y el apellido. Si falla de forma inesperada: &quot;No se pudo dar de alta al usuario.&quot;, se anuncia la falla y no se envía el correo. |
| D-646 | **Aceptar al rechazar** (CU-42, secuencia alternativa 3; respuestas del autor, 11/11/2026). Se borra la cuenta con `rechazar_registro()`, que vuelve a controlar que siga pendiente; su DNI y su correo se pueden volver a usar. Se le envía el correo del rechazo (D-647), la pantalla se recarga y muestra &quot;Registro de &quot;María Gómez&quot; rechazado.&quot;, y se anuncia &quot;Rechazo de registro&quot; con el nombre y el apellido. Si falla de forma inesperada: &quot;No se pudo rechazar el registro.&quot;, se anuncia la falla y no se envía el correo. |
| D-647 | **Los correos al solicitante** (CU-42 paso 5 y secuencia alternativa 3; textos aprobados por el autor, 11/11/2026; como D-446, opción elegida por el autor). Se envían al correo del solicitante justo después de guardar la operación, en el momento (no en una tarea aparte), con un tiempo máximo de espera de 10 segundos. **Confirmación:** asunto &quot;Tu cuenta en Gama está activa&quot;; texto &quot;Hola María:<br><br>El gerente aprobó tu registro: ya podés iniciar sesión en el sistema con tu correo y tu contraseña.<br><br>[la dirección de la pantalla del inicio de sesión]<br><br>-Gama&quot;. **Rechazo:** asunto &quot;Rechazo de solicitud en Gama&quot;; texto &quot;Hola María:<br><br>Tu solicitud de registro en el sistema no fue aprobada.<br><br>-Gama&quot;. Si el correo no se puede enviar, la operación queda hecha igual y la pantalla agrega &quot;No se pudo enviar el correo al usuario: debe ser notificado por otro medio.&quot; (como D-445). |
| D-648 | **Los registros que no se pueden confirmar ni rechazar** (CO-48 precondición; D-571; respuestas del autor, 11/11/2026). En los dos pasos (la confirmación y Aceptar), la ventana de aviso informa: si el usuario ya no está pendiente (por ejemplo, otro lo confirmó o lo rechazó mientras tanto), &quot;El registro no está pendiente de confirmación.&quot;; si ya no existe, &quot;El usuario no existe.&quot;; y si quien lo pide no es el gerente, &quot;No tiene acceso a los usuarios.&quot; (D-609). No cambia nada, no se envía ningún correo y no se anuncia nada. |
| D-649 | **Nombres y cómo se prueba.** Las vistas, en `apps/usuarios/views/usuarios.py`. Las direcciones, con el id del usuario: `usuarios:confirmar_solicitud` y `usuarios:aplicar_confirmar_solicitud` (la confirmación y su Aceptar), `usuarios:rechazar_solicitud` y `usuarios:aplicar_rechazar_solicitud` (respuesta del autor, 11/11/2026: `usuarios:confirmar_registro` ya es la confirmación del registro del solicitante, D-597; CU-42 habla de la solicitud de registro). Las pruebas, en `apps/usuarios/tests/test_confirmar_registro.py`: con el cliente de pruebas de Django, como lo pide HTMX; los correos quedan en memoria y la falla del correo se simula con un envío que falla; la falla inesperada, con una operación que falla; los anuncios, con un oyente de prueba; los usuarios, con el ayudante (D-579). |
| D-650 | **Paso 7: asignar o revocar los roles de un usuario** (CU-46; CO-56 a CO-58; RF-18, RF-20; D-559; cambio de la documentación pedido por el autor, 11/11/2026). La información de un usuario la modifica **solo el propio usuario**, desde &quot;Mi cuenta&quot; (paso 9, que absorbe la modificación de CU-43): el gerente ya no modifica los datos de otros. El botón de la columna Acciones que abría la modificación de un usuario (D-611) ahora solo asigna o revoca sus roles: se llama &quot;Modificar roles&quot; (con el mismo ícono del lápiz) y lo tienen solo los usuarios activos que no son el usuario gerente, porque sus roles no se modifican (CU-46 excepción 3a; D-565). La operación ya está decidida y hecha: `usuario.modificar_roles(roles)` deja al usuario con exactamente esos roles (D-565). |
| D-651 | **La ventana** (imagen aportada por el autor, 11/11/2026). El título &quot;Modificar roles de Pedro Ruiz&quot; (el nombre y el apellido, para no confundir a dos usuarios con el mismo nombre; la imagen muestra solo el nombre). Debajo, la barra &quot;Buscar rol&quot; y la tabla con las columnas &quot;Nombre rol&quot; y &quot;Descripción&quot; y una casilla por rol: los roles activos, salvo el de gerente (que no se asigna), ordenados por nombre, con los del usuario marcados. Debajo de la tabla, en una caja aparte, &quot;Roles seleccionados&quot;: solo el nombre de cada rol marcado, ordenados por nombre (pedido del autor, para que el gerente sepa qué roles ya asignó); sin ninguno, &quot;Ningún rol seleccionado.&quot;. Los botones Aceptar y Cancelar; Cancelar cierra la ventana sin cambiar nada (CU-46, secuencia alternativa 3). |
| D-652 | **La búsqueda y la caja de los seleccionados** (respuestas del autor, 11/11/2026: en el servidor, como las demás búsquedas del sistema, porque los roles pueden ser muchos). Al escribir en &quot;Buscar rol&quot;, la ventana le pide al servidor la tabla y la caja: la tabla muestra solo los roles cuyo nombre contiene el texto, sin distinguir mayúsculas (las tildes sí se distinguen) y sin los espacios de los extremos, como la búsqueda de roles (D-554); sin resultados, &quot;No se encontraron roles.&quot;. Al marcar o desmarcar una casilla se hace el mismo pedido: la caja se actualiza (el rol se agrega o se quita). Cada pedido envía los roles seleccionados hasta ese momento: los que están a la vista, con su casilla, y los que la búsqueda dejó fuera, ocultos dentro de la ventana; así, marcar un rol, buscar otro y marcarlo conserva los dos, y Aceptar los envía todos. |
| D-653 | **El formulario** (pautas del autor: lo que envía el usuario se controla con un formulario, D-612). `RolesUsuarioForm`, en `apps/usuarios/forms.py`, con la búsqueda (`q`, opcional) y los roles seleccionados (`roles`, que puede quedar vacío: el usuario puede quedar sin roles, D-565). Controla, con los mensajes del usuario (D-571): un rol que no existe, &quot;El rol seleccionado no existe.&quot;; el rol de gerente, &quot;El rol de gerente no se puede asignar.&quot;; un rol dado de baja, &quot;No se puede asignar el rol Repositor: está dado de baja.&quot;. Con un error, la ventana lo muestra debajo de la caja y no se pide la confirmación. Las vistas trabajan con lo validado. |
| D-654 | **La confirmación** (CU-46 paso 3; respuesta del autor, 11/11/2026: con confirmación, como las demás operaciones). Aceptar abre la confirmación común: &quot;¿Está seguro de que quiere modificar los roles de Pedro Ruiz?&quot;, con la lista de los roles que va a tener (&quot;Cajero&quot;, &quot;Empleado&quot;, …, ordenados por nombre) o, si no queda ninguno, &quot;El usuario quedará sin roles.&quot;. Aceptar y Cancelar; Cancelar vuelve a la ventana con la selección que tenía. |
| D-655 | **Aceptar en la confirmación modifica los roles** (CU-46 pasos 4 a 6; respuestas del autor, 11/11/2026). Se controla otra vez con el formulario y se modifica con `modificar_roles`, que vuelve a controlar todo. Si se modifica, la pantalla de usuarios se recarga y muestra &quot;Roles de &quot;Pedro Ruiz&quot; modificados con éxito.&quot;, y se anuncia &quot;Modificación de roles&quot; con el nombre y el apellido. Los permisos cambian en el momento (D-574). Si falla de forma inesperada: &quot;No se pudieron modificar los roles.&quot;, y se anuncia la falla. |
| D-656 | **Los usuarios cuyos roles no se modifican y el acceso** (CU-46 excepción 3a; D-565, D-571, D-609; respuestas del autor, 11/11/2026). En cualquiera de los pasos, la ventana de aviso informa: para el usuario gerente, &quot;Los roles del usuario gerente no se pueden modificar.&quot;; para uno pendiente o dado de baja, &quot;No se pueden modificar los roles: el usuario no está activo.&quot;; para uno que no existe, &quot;El usuario no existe.&quot;; y si quien lo pide no es el gerente, &quot;No tiene acceso a los usuarios.&quot;. Si mientras tanto se dio de baja un rol seleccionado, al aceptar vuelve la ventana con el error del formulario (D-653). No se modifica nada. |
| D-657 | **Nombres y cómo se prueba.** Las vistas, en `apps/usuarios/views/usuarios.py`. Las direcciones, con el id del usuario: `usuarios:editar_roles` (la ventana), `usuarios:buscar_roles` (la búsqueda y el marcar o desmarcar: devuelve la tabla y la caja), `usuarios:confirmar_roles` (Aceptar), `usuarios:volver_roles` (Cancelar de la confirmación) y `usuarios:aplicar_roles` (Aceptar de la confirmación). Las pruebas, en `apps/usuarios/tests/test_modificar_roles.py`, como las del paso 6 (D-649). El filtrado en sí y la caja se prueban con lo que devuelve el servidor; lo que hace el navegador (pedir al escribir y al marcar) se verifica en la página. |
| D-658 | **Paso 8: dar de baja un usuario** (CU-44; CO-52, CO-53; RF-18; D-559). La operación ya está decidida y hecha: `usuario.dar_baja()` lo da de baja de forma lógica, conservando sus datos y sus roles, solo si está activo y nunca al usuario gerente (D-566). El botón &quot;Dar de baja usuario&quot; de los usuarios activos que no son el gerente (D-611), que hasta ahora no hacía nada, pide la confirmación. |
| D-659 | **No darse de baja a sí mismo** (CU-44 paso 2 y su excepción; respuesta del autor, 11/11/2026). Solo el gerente entra a la pantalla de usuarios (D-609) y el usuario gerente no tiene el botón, pero alguien podría escribir la dirección con su propio id: en los dos pasos, la ventana de aviso informa &quot;No puede darse de baja a sí mismo.&quot; (el mensaje del caso de uso), y no se da de baja nada. |
| D-660 | **La confirmación** (CU-44 paso 3; DSS de CU-44; respuestas del autor, 11/11/2026). La ventana de confirmación común, con la contraseña, como la de la fórmula de inventario (D-120): la pregunta &quot;¿Está seguro de que quiere dar de baja a Juan Pérez (30.123.456)?&quot;, debajo &quot;El usuario perderá el acceso al sistema de forma inmediata.&quot;, el campo &quot;Confirmar contraseña&quot; (con el botón para mostrarla) y los botones Aceptar y Cancelar. Cancelar cierra la ventana y la cuenta sigue activa (CU-44, secuencia alternativa 4). |
| D-661 | **La contraseña** (CU-44 pasos 3 y 4 y excepción 4; CO-53; respuestas del autor, 11/11/2026: como D-122). Es la del gerente que hace la operación, y la controla un formulario. Si es incorrecta, vuelve la misma confirmación con &quot;La contraseña es incorrecta.&quot;; si falta, con &quot;La contraseña es obligatoria.&quot;. En los dos casos no se da de baja nada. No hay límite de intentos, y un intento fallido no se anuncia. |
| D-662 | **Aceptar da de baja la cuenta** (CU-44 pasos 5 a 8; CO-53; respuestas del autor, 11/11/2026). Con la contraseña correcta, se da de baja con `dar_baja()`, que vuelve a controlar todo y conserva los datos y los roles. Se cierran todas las sesiones abiertas de ese usuario: la próxima pantalla que pida lo lleva al inicio de sesión, y si intenta entrar se le informa &quot;Su cuenta ya no está activa.&quot; (D-585). Se le envía el correo (D-663), la pantalla de usuarios se recarga y muestra &quot;Usuario &quot;Juan Pérez&quot; dado de baja con éxito.&quot;, y se anuncia &quot;Baja de usuario&quot; con el nombre y el apellido. Si falla de forma inesperada: &quot;No se pudo dar de baja al usuario.&quot;, se anuncia la falla y no se envía el correo. |
| D-663 | **El correo al usuario** (CU-44 paso 7; textos aprobados por el autor, 11/11/2026; como D-647). Se envía en el momento, justo después de la baja, con el tiempo máximo de espera de 10 segundos. Asunto &quot;Desactivación de tu cuenta en Gama&quot;; texto &quot;Hola Juan:<br><br>Tu cuenta en el sistema fue dada de baja: ya no podés ingresar al sistema.<br><br>-Gama&quot;. Si no se puede enviar, la baja queda hecha igual y la pantalla agrega &quot;No se pudo enviar el correo al usuario: debe ser notificado por otro medio.&quot;. |
| D-664 | **Los usuarios que no se dan de baja y el acceso** (CO-52 precondición; D-571, D-609; respuestas del autor, 11/11/2026). En los dos pasos, la ventana de aviso informa: para un usuario pendiente o ya dado de baja (también si se dio de baja mientras tanto), &quot;No se puede dar de baja: el usuario no está activo.&quot;; para uno que no existe, &quot;El usuario no existe.&quot;; y si quien lo pide no es el gerente, &quot;No tiene acceso a los usuarios.&quot;. No se da de baja nada, no se envía ningún correo y no se anuncia nada. |
| D-665 | **Nombres y cómo se prueba.** Las vistas, en `apps/usuarios/views/usuarios.py`. Las direcciones, con el id del usuario, como en la baja de clientes: `usuarios:baja_usuario` (la confirmación) y `usuarios:aplicar_baja_usuario` (Aceptar, con la contraseña en `password`, como en la fórmula). Las pruebas, en `apps/usuarios/tests/test_baja_usuario.py`, como las del paso 6 (D-649); el cierre de la sesión, con un segundo navegador de prueba con la sesión del usuario. |
| D-666 | **Paso 9: Mi cuenta** (CU-45; CU-43; CO-51, CO-54; DSS de CU-43 y CU-45; DSD de CO-54; RF-18; D-559, D-650; respuestas del autor, 11/11/2026). Cada usuario consulta su propia cuenta y modifica sus propios datos desde ahí: nadie consulta ni modifica la cuenta de otro (D-650). La cuenta es siempre la de la sesión iniciada (el DSD de CO-54 la obtiene de la sesión actual): las direcciones no llevan el id de ningún usuario. **Todos los usuarios, el gerente y los demás, modifican solo el nombre, el apellido, el teléfono y la dirección**; el DNI, el correo y la contraseña no se modifican (respuesta del autor: aunque cambie el nombre y el apellido, la persona se sigue identificando por su DNI). Esto reemplaza lo de CU-43 paso 2, donde el empleado solo modificaba el teléfono y la dirección. La operación ya está decidida y hecha: `usuario.modificar(nombre, apellido, telefono, direccion)` (D-566). Cambiar la contraseña no está en ningún caso de uso y no se hace en este paso. |
| D-667 | **Cómo se abre** (CU-45 paso 1; respuesta del autor, 11/11/2026). Haciendo clic sobre el nombre del usuario, abajo a la izquierda en el menú lateral: el bloque con la inicial, el nombre y los roles pasa a ser un botón, con el texto de ayuda &quot;Mi cuenta&quot;, que abre la ventana sobre la pantalla en la que está el usuario. Está en todas las pantallas con menú lateral, también en la pantalla sin pantallas (D-587) y en la de sin acceso: CU-45 solo pide la sesión iniciada, sin ningún permiso. Se ve igual que ahora y, al pasar el mouse, toma el borde de color de los botones del pie (como &quot;Cambiar tema&quot;), con reglas nuevas en `static/css/sidebar.css` (aprobadas por el autor). |
| D-668 | **La consulta** (CU-45 pasos 2 y 4; respuestas del autor, 11/11/2026). La ventana &quot;Mi cuenta&quot; muestra toda la información de la cuenta, sin la contraseña: &quot;Nombre:&quot;, &quot;Apellido:&quot;, &quot;DNI:&quot; (con puntos), &quot;Correo:&quot;, &quot;Teléfono:&quot;, &quot;Dirección:&quot; y &quot;Roles:&quot; (separados por coma, ordenados por nombre; sin ninguno, &quot;Sin roles asignados.&quot;). Los botones &quot;Modificar datos&quot;, que muestra el formulario (CU-45 paso 3), y &quot;Cerrar&quot;, que cierra la ventana. Cómo se muestra, desde D-698. |
| D-669 | **El formulario** (CU-43 pasos 3 a 5 y excepciones 5a y 5b; CO-51; D-562, D-571; respuestas del autor, 11/11/2026). En la ventana, &quot;Modificar mis datos&quot;, con los campos Nombre, Apellido, Teléfono y Dirección completos con los datos actuales, con las ayudas del registro (D-595: &quot;Ingrese su nombre&quot;, &quot;Ingrese su apellido&quot;, &quot;Ingrese su teléfono&quot;, &quot;Calle, número y localidad&quot;), y los botones &quot;Confirmar&quot; y &quot;Cancelar&quot;. Cancelar vuelve a la consulta sin cambiar nada (CU-43 secuencia alternativa 4; respuesta del autor). `DatosPropiosForm`, en `apps/usuarios/forms.py`, tiene solo esos cuatro datos (`nombre_usuario`, `apellido_usuario`, `telefono_usuario` y `direccion_usuario`): cualquier otro dato que se envíe (el DNI, el correo, la contraseña, los roles, el estado) se ignora. Controla con las reglas y los mensajes del usuario (D-562, D-571): los obligatorios, nombre y apellido solo con letras y espacios, el teléfono de 10 a 15 dígitos y los largos, sin los espacios de los extremos. Los errores se informan todos juntos, cada uno debajo de su dato, y no se modifica nada. |
| D-670 | **La confirmación** (CU-43 paso 4; respuestas del autor, 11/11/2026; como la modificación de clientes). Confirmar, con los datos válidos, abre la confirmación común: &quot;¿Está seguro de que quiere modificar sus datos?&quot;, con la lista de los datos nuevos (&quot;Nombre: Juan Carlos&quot;, &quot;Apellido: Pérez&quot;, &quot;Teléfono: …&quot;, &quot;Dirección: …&quot;), y los botones Aceptar y Cancelar. Los datos validados viajan ocultos; Cancelar vuelve al formulario con los datos escritos, y Cancelar y Aceptar los vuelven a controlar con el formulario, porque pudieron cambiar en el camino: si ya no son válidos, vuelve el formulario con los errores y no se modifica nada. |
| D-671 | **Aceptar modifica los datos** (CU-43 pasos 6 y 7; respuestas del autor, 11/11/2026). Se modifica con `modificar`, que vuelve a controlar todo. La pantalla en la que estaba el usuario se recarga y muestra &quot;Datos de la cuenta modificados con éxito.&quot;; el menú lateral muestra el nombre nuevo. Se anuncia &quot;Modificación de usuario&quot; con el nombre y el apellido nuevos. No se envía ningún correo (CU-43 no lo pide). Si falla de forma inesperada: &quot;No se pudieron modificar los datos de la cuenta.&quot;, y se anuncia la falla. |
| D-672 | **Los mensajes en la pantalla sin pantallas y en la de sin acceso** (respuesta del autor, 11/11/2026: opción a). Como Mi cuenta se abre también desde esas dos pantallas, que hasta ahora no mostraban mensajes, se les agrega el mismo bloque de mensajes que tienen las demás (la caja verde de éxito o la roja de error, arriba del aviso): así el mensaje se ve en la pantalla donde está el usuario y no queda guardado para otra pantalla. No cambia ninguna vista ni se agrega CSS. |
| D-673 | **La cuenta que ya no está activa y el acceso** (CU-45 y CU-43 precondición; D-566, D-585). Sin la sesión iniciada, cualquiera de los pasos lleva al inicio de sesión. Una cuenta dada de baja pierde su sesión en el momento (D-662): su próximo pedido lo lleva al inicio de sesión, sin modificar nada. Si la cuenta deja de estar activa justo mientras se acepta, el modelo lo rechaza y la ventana de aviso informa &quot;No se puede modificar: el usuario no está activo.&quot; (el mensaje del modelo). |
| D-674 | **Nombres y cómo se prueba** (aprobados por el autor, 11/11/2026). Las vistas, en `apps/usuarios/views/cuenta.py` (importadas en `views/__init__.py`, como las demás). Las direcciones, sin id: `usuarios:mi_cuenta` (la consulta), `usuarios:editar_mi_cuenta` (el formulario), `usuarios:confirmar_mi_cuenta` (Confirmar), `usuarios:volver_mi_cuenta` (Cancelar de la confirmación) y `usuarios:aplicar_mi_cuenta` (Aceptar). Las plantillas `usuarios/partials/_modal_mi_cuenta.html` (la consulta) y `usuarios/partials/_modal_editar_mi_cuenta.html` (el formulario); la confirmación es la común. Las pruebas, en `apps/usuarios/tests/test_mi_cuenta.py`, como las del paso 6 (D-649). |
| D-676 | **Los avisos del inicio de sesión, con un formulario** (aprobado por el autor, 12/11/2026; corrige lo que decidía la vista con lo que llegaba en la dirección, revisión del 11/11/2026). Las dos marcas que el sistema agrega a la dirección del inicio de sesión se controlan con el formulario `AvisosLoginForm` (en `apps/usuarios/forms.py`), con dos campos de texto opcionales: `sesion_vencida` (la agrega el sistema cuando un pedido llega sin sesión, D-246) y `registro` (la agrega el registro, D-598). Cada aviso se muestra solo con el valor exacto que pone el sistema: `sesion_vencida=1` muestra &quot;Su sesión venció. Inicie sesión nuevamente.&quot; y `registro=pendiente` muestra &quot;Su registro quedó pendiente de confirmación. Le avisaremos por correo cuando el gerente lo apruebe.&quot;. Como la dirección puede escribirse a mano, ningún valor da error: sin la marca, vacía o con otro valor, no se muestra el aviso; y si algo no se puede validar (por ejemplo, un carácter nulo), no se muestra ningún aviso. No cambia lo demás: los avisos se miran solo al mostrar la pantalla (no al enviar el formulario), pueden salir los dos a la vez y, con la sesión iniciada, se va a la primera pantalla (D-586). Las pruebas, en `apps/usuarios/tests/test_sesion.py`, con las del inicio de sesión. |
| D-677 | **La contraseña no vuelve en la confirmación del registro** (aprobado por el autor, 12/11/2026; corrige D-597, revisión del 11/11/2026). La copia oculta que lleva la ventana de confirmación tiene los datos sin la contraseña ni su confirmación: el servidor nunca escribe la contraseña en una página. Aceptar envía esa copia y, además, los dos campos de la contraseña del formulario de la pantalla, que sigue detrás de la ventana con lo escrito (`hx-include` de `#id_contrasena_usuario` y `#id_confirmacion_contrasena`). Aceptar controla todo otra vez, como dice D-598: si la contraseña o su confirmación llegan vacías o distintas, vuelve el formulario con el mensaje de D-596 o D-571 y no se registra nada. Las pruebas que simulan Aceptar envían la copia más las dos contraseñas, como el navegador. |
| D-685 | **Aceptar guarda el registro y envía el correo de confirmación** (pedido del autor, 12/11/2026; modifica D-598 y D-600). Registrar (D-596) y Aceptar controlan los datos con los del registro (D-681, en el documento del modelo): además de las reglas y las cuentas existentes, un registro sin confirmar con el mismo DNI o correo se informa en su dato (&quot;Ya existe una cuenta pendiente de confirmación con ese DNI.&quot; o con ese correo). Si los datos están bien, Aceptar guarda el registro sin confirmar y envía en el momento el correo de confirmación a la dirección ingresada, las dos cosas juntas: si el correo no se puede enviar, no queda nada guardado y vuelve el formulario con &quot;No se pudo enviar el correo de confirmación. Intente nuevamente.&quot; arriba de los datos (como D-596, sin las dos contraseñas). Si sale, lleva al inicio de sesión con el mensaje &quot;Le enviamos un correo a juan@gama.com. Diríjase a su correo y siga las instrucciones para completar el registro.&quot; (con el correo ingresado). Todavía no se da de alta la cuenta ni se avisa al gerente: eso pasa al abrir el enlace (D-687). |
| D-686 | **El correo de confirmación** (textos aprobados por el autor, 12/11/2026). Asunto: &quot;Confirmá tu correo en Gama&quot;. Texto: &quot;Hola Juan:<br><br>Para completar tu registro en Gama, confirmá tu correo con este enlace:<br>&lt;enlace&gt;<br><br>El enlace vence en 1 hora. Si no te registraste, ignorá este correo.<br><br>-Gama&quot;. El enlace es la dirección completa del sistema (como D-647) con el código del registro (D-682); nunca lleva la contraseña. |
| D-687 | **La página del enlace** (respuestas del autor, 12/11/2026). El enlace del correo abre una página propia, sin sesión y sin el menú lateral, como la del enlace de reserva (D-466): un solo panel con un mensaje, sin botones. Si el enlace vale, se da de alta la cuenta pendiente (D-682), se avisa al gerente como dice D-600 (la notificación y, aparte, el correo, después de guardar) y la página muestra &quot;Su correo fue confirmado.&quot; y, debajo, &quot;Su cuenta quedó pendiente de confirmación del gerente. Le avisaremos por correo cuando la apruebe.&quot;. Si no vale (alterado, vencido, ya usado o de un registro que no existe), muestra &quot;El enlace de confirmación no es válido o venció. Regístrese nuevamente.&quot;, sin dar de alta nada ni avisar a nadie. Funciona igual con una sesión iniciada en el navegador: el enlace prueba por sí solo que el solicitante es dueño del correo. |
| D-688 | **El mensaje después de Aceptar** (respuestas del autor, 12/11/2026). Llega al inicio de sesión con los mensajes de Django (lleva el correo, que así no viaja en la dirección): la pantalla del inicio de sesión muestra los mensajes, como la de sin pantallas (D-672). |
| D-689 | **Nombres y cómo se prueba** (aprobados por el autor, 12/11/2026). El modelo `Registro` y sus operaciones, en el documento del modelo (D-680 a D-684); `RegistroForm` controla con `Registro.validar_registro`. La vista `confirmar_correo(request, codigo)`, en `apps/usuarios/views/registro.py`, con la dirección `registro/correo/&lt;codigo&gt;/` (`usuarios:confirmar_correo`); responde a GET, porque es el enlace de un correo. La página, `usuarios/confirmacion_correo.html`, con sus estilos en un archivo propio, copiados de los de la página de reserva. Las pruebas, en `apps/usuarios/tests/test_registro.py`, como D-602: el enlace se toma del correo enviado, como lo haría el solicitante, y la hora se fija con la herramienta que congela el reloj. Cambian, por este pedido, CP-1169 (ahora Aceptar envía el correo), CP-1170 y CP-1278 (no se guarda ningún registro), CP-1171 y CP-1172 (el correo al gerente sale al abrir el enlace) y CP-1175 (la cuenta se confirma con el enlace). |
| D-693 | **Paso 10 del plan: el ingreso con Google** (CU-48; CU-49 secuencia alternativa 2; D-559; respuestas del autor, 12/11/2026). En la pantalla del inicio de sesión, el botón de Google que ya estaba (debajo de &quot;O continuar con&quot;, sin función hasta ahora) inicia sesión con Google, y el pie dice &quot;¿No tenés una cuenta? Registrate o registrate con Google.&quot;: &quot;Registrate&quot; lleva al registro de siempre y &quot;registrate con Google&quot; al registro con Google. La cuenta vinculada y su registro están en el documento del modelo (D-690 a D-692). Por ahora se usa en el entorno local, abriendo el sistema como http://localhost:8000 (Google no acepta la dirección IP de la red); en el despliegue se agrega la dirección del dominio en Google, sin cambiar el código. |
| D-694 | **La ida y la vuelta de Google** (CU-48 pasos 2 y 3, secuencia alternativa 2 y excepción 3; CO-61, CO-62). Iniciar sesión y registrarse guardan en la sesión del servidor un código al azar (`state`) y lo que se quería hacer, y llevan a la página de Google (con el identificador del sistema en Google, la dirección de vuelta, los permisos de ver el nombre, el apellido y el correo, y el código), donde la persona elige su cuenta. Google vuelve a una sola dirección de vuelta, armada con la dirección por la que se entró al sistema. Ahí se controla que el código coincida con el guardado (si no, o si la persona canceló en Google, o si Google dice que el correo no está verificado: &quot;No se pudo completar el ingreso con Google.&quot;) y se le piden a Google, por internet, el identificador, el nombre, el apellido y el correo de la persona; si Google no responde: &quot;El ingreso con Google no está disponible en este momento.&quot;. Los mensajes se muestran en el inicio de sesión. El identificador y el secreto del sistema en Google van en el `.env` (`GOOGLE_CLIENT_ID` y `GOOGLE_CLIENT_SECRET`), nunca en el código. |
| D-695 | **Iniciar sesión con Google** (CU-49 secuencia alternativa 2 y excepción 5a; D-585, D-586, D-590). Con la cuenta de Google vinculada a una cuenta activa, se inicia la sesión, se avisa al gerente como en D-590 y se lleva a la primera pantalla que puede ver (D-586). Si la cuenta está pendiente: &quot;Su registro todavía no fue aprobado por el gerente.&quot;; si está dada de baja: &quot;Su cuenta ya no está activa.&quot;; si ninguna cuenta está vinculada a esa cuenta de Google: &quot;No hay una cuenta registrada con esa cuenta de Google. Regístrese con Google.&quot;. En esos casos no se inicia la sesión y el mensaje se muestra en el inicio de sesión. Una cuenta registrada con Google no entra con el formulario de correo y contraseña: &quot;Las credenciales son inválidas.&quot; (D-690). |
| D-696 | **Registrarse con Google** (CU-48 pasos 3 a 9, secuencia alternativa 5 y excepción 6; CO-63; D-598, D-600; respuestas del autor, 12/11/2026). A la vuelta, si esa cuenta de Google ya está registrada: &quot;Esa cuenta de Google ya está registrada. Inicie sesión con Google.&quot;; si su correo ya tiene una cuenta: &quot;Ya existe una cuenta con ese correo. Inicie sesión con su contraseña y vincule Google desde Mi cuenta.&quot; (en el inicio de sesión, sin seguir). Si no, los datos de Google quedan en la sesión del servidor (nunca en el formulario, para que el correo y el identificador no se puedan alterar) y se muestra la pantalla &quot;Registrarse con Google&quot;, como la del registro: el nombre y el apellido vienen completos y se pueden corregir; el correo se muestra y no se puede cambiar; se piden el DNI, el teléfono y la dirección (con los textos de ayuda de D-595); no hay contraseña. Registrar controla los datos (D-691) y abre la ventana de confirmación con los datos, como D-597; su Cancelar la cierra. Aceptar controla otra vez y da de alta la cuenta pendiente, avisa al gerente como en D-600 y lleva al inicio de sesión con &quot;Su registro quedó pendiente de confirmación. Le avisaremos por correo cuando el gerente lo apruebe.&quot;; los datos de Google se borran de la sesión. El botón Cancelar de la pantalla lleva al inicio de sesión y descarta los datos de Google. Sin los datos de Google en la sesión, la pantalla y sus pasos llevan a registrarse con Google. Con la sesión iniciada, todo lleva a la primera pantalla (D-601). |
| D-697 | **Nombres y cómo se prueba** (aprobados por el autor, 12/11/2026). La conexión con Google, en `apps/usuarios/google.py`: `url_de_google(request, state)` (la dirección de la página de Google) y `datos_de_google(request, codigo)` (los datos de la persona, o un error si Google no responde o no los da). Las vistas, en `apps/usuarios/views/google.py`: `iniciar_sesion_con_google` (`google/iniciar-sesion/`), `registrarse_con_google` (`google/registrarse/`), `vuelta_de_google` (`google/vuelta/`), `registro_con_google` (`google/registro/`), `confirmar_registro_con_google` (`google/registro/confirmar/`), `aplicar_registro_con_google` (`google/registro/aplicar/`) y `cancelar_registro_con_google` (`google/registro/cancelar/`, por POST: borra los datos de Google de la sesión). Los formularios `RegistroConGoogleForm` y `VueltaDeGoogleForm` (lo que Google manda en la dirección de vuelta: `code`, `state` y `error`, controlado como las marcas del inicio de sesión). Las plantillas `usuarios/registro_con_google.html` y `usuarios/partials/_modal_confirmar_registro_con_google.html`. Las pruebas, en `apps/usuarios/tests/test_google.py`, como D-602: Google no participa; las dos funciones de `google.py` se reemplazan donde se usan, como los módulos externos (D-40). |
| D-698 | **El diseño de Mi cuenta** (imagen del diseño y respuestas del autor, 12/11/2026; modifica D-668 en cómo se muestra). La ventana es más ancha, con el título &quot;Mi cuenta&quot; y una X arriba a la derecha que la cierra (no hay botón &quot;Cerrar&quot;). A la izquierda, dos pestañas: &quot;Mi cuenta&quot; (abierta al empezar) y &quot;Configuración&quot; (por ahora, vacía); se cambian sin ir al servidor. En la pestaña &quot;Mi cuenta&quot;: arriba, un círculo con el ícono de una persona, el nombre y el apellido juntos (&quot;Juan Pérez&quot;) y el botón &quot;Vincular cuenta de Google&quot;, que por ahora no hace nada (la vinculación es un paso posterior), con una línea dorada debajo; en dos columnas, cada dato con su etiqueta encima y su valor en un recuadro: DNI (con puntos) y Dirección, Teléfono (tal cual se guarda) y Correo; debajo, &quot;Roles&quot;, con un rol por fila, ordenados por nombre (sin ninguno, &quot;Sin roles asignados.&quot;); abajo a la derecha, &quot;Modificar datos&quot;, que muestra el formulario de siempre (D-669, sin cambios). En pantallas chicas, los datos van en una columna. Los nombres: la función `mostrarPestanaMiCuenta(boton)` en la plantilla, y en `static/css/modales.css` (que se carga en todas las pantallas, porque Mi cuenta se abre desde el menú en cualquiera de ellas; corregido el 12/11/2026: estaban en `usuarios.css`, que solo cargan las pantallas de usuarios y de roles) las reglas `.mi-cuenta-cuerpo`, `.mi-cuenta-pestanas`, `.mi-cuenta-pestana` (con `.activa`), `.mi-cuenta-panel`, `.mi-cuenta-cabecera`, `.mi-cuenta-avatar`, `.mi-cuenta-nombre`, `.mi-cuenta-google`, `.mi-cuenta-datos`, `.mi-cuenta-dato`, `.mi-cuenta-valor` y `.mi-cuenta-roles`; el encabezado con la X y la caja ancha reusan las reglas comunes de las ventanas. |
| D-750 | **Reactivar un usuario** (CU-128; CO-138, CO-139; respuestas del autor, 13/11/2026; como la baja, D-658 a D-664; modifica D-611: un usuario inactivo ya no queda sin botones). Un usuario inactivo tiene, donde están los botones de acción, el botón &quot;Reactivar&quot; (D-747 del documento de pantallas de clientes). Solo el gerente entra a la pantalla de usuarios (D-609). Abre la confirmación común con la contraseña del gerente, como la baja (D-660, D-661; decisión del autor, que hay que agregar a CU-128): ¿Está seguro de que quiere reactivar a Ana López (32.456.789)?, con el aviso El usuario volverá a tener acceso al sistema con sus roles., el campo de la contraseña, Aceptar y Cancelar. Con la contraseña incorrecta o vacía, vuelve la confirmación con el error (D-661). Con la correcta, reactiva con `reactivar()` (D-749 del documento del modelo), anuncia &quot;Reactivación de usuario&quot; con el nombre y el apellido, le envía el correo (asunto &quot;Reactivación de tu cuenta en Gama&quot;; cuerpo &quot;Hola Ana: / / Tu cuenta en el sistema fue reactivada: ya podés volver a ingresar al sistema. / / -Gama&quot;) y recarga la pantalla, que muestra Usuario &quot;Ana López&quot; reactivado con éxito. Si el correo falla: No se pudo enviar el correo al usuario: debe ser notificado por otro medio. Ante una falla inesperada: No se pudo reactivar al usuario., se anuncia la falla y no se envía el correo. En los dos pasos, la ventana de aviso informa: si no es el gerente, No tiene acceso a los usuarios.; un usuario que no existe, El usuario no existe.; uno pendiente o activo (también si lo reactivaron mientras tanto), El usuario no está dado de baja. |
| D-751 | **Nombres y cómo se prueba.** Las vistas, en `apps/usuarios/views/usuarios.py`; las direcciones, con el id del usuario, como en la baja: `usuarios:reactivar_usuario` (la confirmación, solo GET) y `usuarios:aplicar_reactivar_usuario` (Aceptar, solo POST). Las pruebas, en un archivo nuevo, `apps/usuarios/tests/test_reactivar_usuario.py`. |
| D-754 | **Vincular la cuenta de Google** (CU-129; CO-140 a CO-142; respuestas del autor, 13/11/2026; modifica D-698: el botón ya funciona). En Mi cuenta, si la cuenta no está vinculada, &quot;Vincular cuenta de Google&quot; es un enlace (no un pedido de HTMX: hay que salir del sistema hacia Google) que lleva a la ida a Google, con el mismo estilo; si ya está vinculada (como las cuentas registradas con Google), en su lugar dice &quot;Cuenta de Google vinculada&quot;, sin enlace. La ida guarda en la sesión el código `state` y la acción &quot;vincular&quot;, como el ingreso con Google (D-694), y lleva a Google. La vuelta es la misma dirección que la del ingreso con Google (`usuarios:vuelta_de_google`, la única registrada en el cliente de Google Cloud Console: respuesta del autor), que con la acción &quot;vincular&quot; pide la sesión iniciada. Con los datos de Google, si no hay rechazos (D-755), los guarda en la sesión (nunca en el formulario) y lleva a la página &quot;Vincular cuenta de Google&quot;, con el estilo de la del registro con Google: ¿Está seguro de que quiere vincular la cuenta de Google juan.personal@gmail.com a su cuenta?, Aceptar y Cancelar. Aceptar vincula con `vincular_google` (D-753 del documento del modelo), que vuelve a controlar todo, anuncia &quot;Vinculación con Google&quot; con el nombre y el apellido, borra los datos de la sesión y lleva a la primera pantalla del usuario con Su cuenta de Google se vinculó con éxito. Cancelar borra los datos de la sesión y lleva a la primera pantalla, sin mensaje (como Cancelar del registro con Google). Sin los datos de Google en la sesión, la página y sus botones llevan a la primera pantalla. Sin la sesión iniciada, todo lleva al inicio de sesión. No hay desvinculación. |
| D-755 | **Los rechazos** (CU-129 excepciones 3a y 3b; CO-141; respuestas del autor, 13/11/2026). Se informan en la primera pantalla del usuario, a la vuelta o al aceptar: los del modelo (D-753: la cuenta ya vinculada, la cuenta de Google de otra cuenta, el correo de otra cuenta); No se pudo completar la vinculación con Google., si la vuelta no es válida (el `state` no coincide, falta el código o la persona canceló en Google) o Google no verificó el correo; La vinculación con Google no está disponible en este momento., si Google no responde. En ningún caso se vincula nada ni se anuncia. Ante una falla inesperada al aceptar (por ejemplo, la base no responde): No se pudo vincular la cuenta de Google., se anuncia la falla y no se vincula nada (aprobado por el autor, 13/11/2026, como en las demás operaciones). |
| D-756 | **Nombres y cómo se prueba** (aprobados por el autor, 13/11/2026). La ida, `usuarios:vincular_con_google`; la página, `usuarios:vincular_google`, con `usuarios:aplicar_vincular_google` y `usuarios:cancelar_vincular_google` (solo POST); la plantilla, `usuarios/vincular_google.html`; las vistas, en `apps/usuarios/views/google.py`. Las pruebas, en un archivo nuevo, `apps/usuarios/tests/test_vincular_google.py`, con Google simulado como en las del ingreso con Google (D-697). Cambia lo esperado de CP-1265: el botón de Mi cuenta pasa a ser un enlace a la ida a Google. |
| D-765 | **El tiempo del bloqueo** (decisión del autor, 14/11/2026; cambia D-588). El bloqueo por intentos fallidos dura 20 segundos desde el quinto fallo, en lugar de 5 minutos: a los 20 segundos justos ya se puede. El mensaje pasa a ser Demasiados intentos fallidos. Intente nuevamente en 20 segundos. Lo demás de D-588 no cambia. El autor lo eligió sabiendo que reduce la protección contra quien prueba contraseñas desde afuera (hasta 900 intentos por hora desde una dirección, en lugar de 60), a cambio de que el error de un empleado deje afuera a los que comparten su conexión solo 20 segundos (ver D-762, en PRUEBAS_general.md). |
| D-905 | **El recorrido completo del registro con Google** (pedido del autor, 16/11/2026: cada función con un caso de su flujo completo, como si se hubiera escrito en la fase roja del módulo; respuestas 198, 199 y 202). Un caso recorre, por las pantallas reales y en orden: la persona se registra con Google, completa sus datos y acepta (CU-48), y su cuenta queda pendiente, con el aviso al gerente; mientras no la autorizan, el ingreso con Google no le inicia la sesión; el gerente ve la solicitud en la pantalla de usuarios y la confirma (CU-42), y a la persona le sale el correo; la persona inicia sesión con Google (CU-49 secuencia alternativa 2) y llega a su primera pantalla. Se preparan el gerente y su sesión; Google se simula como en D-697. Solo se preparan de antemano los datos que no pertenecen al recorrido. Verifica solo el funcionamiento (lo que queda registrado, a quién sale cada correo y lo que se ve), no los textos, que ya prueban los casos de cada etapa (respuesta 198). La prueba va en `test_google.py`, sección 18. |
| D-923 | **La limpieza de los casos** (respuestas 270 y 271 del autor, 17/11/2026; como D-909, D-913, D-917 y D-920). Se quita, con su prueba, CP-1191 (los botones de cada usuario), que ya cubren CP-1242 (Modificar roles) y CP-1254 (Dar de baja usuario). Pasan a ser pasos del caso que queda: CP-1145 a CP-1144, CP-1159 a CP-1158, CP-1183 a CP-1182 y CP-1266 a CP-1265. Quedan separados CP-1133 y CP-1178, CP-1179 y CP-1303, la misma situación en operaciones distintas (solo el gerente, el correo que no sale, la falla inesperada) y la misma regla en el modelo y en la pantalla. Se quita además, con su prueba, CP-1189 (las consultas no se anuncian: no es suficientemente significativo, como CP-861 de clientes y CP-1081 de roles; respuesta 284). |
| D-948 | **El recorrido completo de cada caso de uso** (pedido del autor, 17/11/2026; respuestas 359 a 367; como D-905 y D-906). Un caso por CU (CU-42 y CU-48) que recorre su secuencia típica entera por las pantallas reales, desde donde empieza hasta el final, y verifica lo que muestra cada paso, la postcondición en la base, el mensaje de éxito, el anuncio y los correos. No compara los textos palabra por palabra (respuesta 366): eso lo cubren los demás casos. Las excepciones y las secuencias alternativas quedan afuera. Verifican el funcionamiento actual: donde el TF todavía no tiene aplicadas las correcciones pendientes, siguen lo decidido al implementar cada CU (esas decisiones están en sus referencias). Las pruebas están en los archivos existentes del módulo (`test_confirmar_registro.py` y `test_google.py`, sección 20). |
| D-1007 | **El filtro de estado de la pantalla de usuarios, con botones** (pedido del autor, respuestas 561 y 562, 19/11/2026; cambia D-607). En lugar del desplegable, botones de opción como en ventas y en pedidos, debajo de la fila de la búsqueda (que conserva &quot;Buscar por&quot;): &quot;Todos&quot; (marcado de entrada), &quot;Pendientes&quot;, &quot;Activos&quot; e &quot;Inactivos&quot;. En esa fila, el botón &quot;Limpiar filtros&quot;: vacía la búsqueda, vuelve &quot;Buscar por&quot; a Nombre, deja marcado &quot;Todos&quot; y vuelve a pedir la lista. En la dirección el estado viaja igual que antes (`estado=Pendiente`): CP-1186 no cambia. Los botones, en CP-1870. |
| D-1300 | **Mi cuenta sin la pestaña &quot;Configuración&quot;** (respuestas 1256 a 1258 del autor, 27/11/2026; modifica D-698). Se quitan la pestaña &quot;Configuración&quot; y su panel vacío. La columna de pestañas se mantiene con la pestaña &quot;Mi cuenta&quot; sola, abierta al empezar, para que en el futuro agregar una pestaña sea solo sumar su botón y su panel: por eso siguen la función `mostrarPestanaMiCuenta(boton)` y las reglas de las pestañas. Tocar &quot;Mi cuenta&quot; la deja marcada y muestra su panel, con los datos de la cuenta, sin ir al servidor. En CP-1303. |

---

## 3. Casos de prueba

### 1. Inicio de sesión

#### CP-1141 — Iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1141)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que con credenciales correctas se inicie la sesión, se vaya a la primera pantalla y se avise al gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-49 pasos 1 a 7; D-584, D-586, D-590</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar sesión con juan@gama.com y &quot;Ferre#2026&quot;.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: lleva a la pantalla del inventario y se anuncia, solo para el gerente, &quot;Inicio de sesión&quot; con &quot;Juan Pérez inició sesión.&quot; Paso 2: se muestra (la sesión quedó iniciada).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1142 — Datos obligatorios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1142)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos obligatorios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los mensajes de los campos vacíos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-49 paso 3; D-585</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar sin el correo.</td></tr><tr><td>2</td><td>Sin la contraseña.</td></tr><tr><td>3</td><td>Sin los dos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: El correo es obligatorio. Paso 2: La contraseña es obligatoria. Paso 3: los dos. En ningún caso se informa Las credenciales son inválidas., se inicia la sesión ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1143 — Credenciales inválidas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1143)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Credenciales inválidas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un correo inexistente, una contraseña incorrecta o un correo con formato inválido informen lo mismo, sin decir qué falló.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-49 excepción 4; D-585</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar sesión con otro@gama.com y &quot;Ferre#2026&quot;.</td></tr><tr><td>2</td><td>Con juan@gama.com y &quot;Otra#2026&quot;.</td></tr><tr><td>3</td><td>Con &quot;juan&quot; y &quot;Ferre#2026&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los tres: Las credenciales son inválidas. No se inicia la sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1144 — Una cuenta pendiente o dada de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1144)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una cuenta pendiente o dada de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una cuenta pendiente informe que el registro no fue aprobado, y una dada de baja que ya no está activa, solo con la contraseña correcta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-49 excepciones 5a y 5b; D-585</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario pendiente &quot;López, María&quot; (maria@gama.com, contraseña &quot;Ferre#2026&quot;). Para los pasos 3 y 4, en otra situación inicial, el usuario dado de baja &quot;Gómez, Ana&quot; (ana@gama.com, contraseña &quot;Ferre#2026&quot;).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar sesión con maria@gama.com y &quot;Ferre#2026&quot;.</td></tr><tr><td>2</td><td>Con maria@gama.com y &quot;Otra#2026&quot;.</td></tr><tr><td>3</td><td>Iniciar sesión con ana@gama.com y &quot;Ferre#2026&quot;.</td></tr><tr><td>4</td><td>Con ana@gama.com y &quot;Otra#2026&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Su registro todavía no fue aprobado por el gerente. Paso 3: Su cuenta ya no está activa. Pasos 2 y 4: Las credenciales son inválidas. En ninguno se inicia la sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1146 — La primera pantalla que puede ver

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1146)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La primera pantalla que puede ver</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que después de iniciar sesión se vaya a la primera pantalla del menú que el usuario puede ver.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-49 paso 6; D-586; D-1005 (en el documento de pantallas de pedidos, respuesta del autor 550)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales, el gerente y usuarios activos con un rol que solo tiene el permiso de ver las ventas, uno con solo el de ver los clientes, uno con solo el de ver los descuentos, uno con solo el de ver los pedidos, uno con solo el de ver los proveedores y uno con los de ver las ventas y el inventario.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar sesión con cada uno.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El gerente y el de ventas e inventario: el inventario. El de ventas: las ventas. El de clientes: los clientes. El de descuentos: los descuentos. El de pedidos: los pedidos. El de proveedores: los proveedores.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1147 — Con la sesión iniciada, el inicio de sesión lleva a su pantalla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1147)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Con la sesión iniciada, el inicio de sesión lleva a su pantalla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con la sesión iniciada, pedir la pantalla del inicio de sesión lleve a la primera pantalla del usuario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-586</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado. Además, un usuario activo sin roles.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de Pérez, pedir el inicio de sesión.</td></tr><tr><td>2</td><td>Con la sesión del usuario sin roles, pedirlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: lleva al inventario. Paso 2: lleva a la pantalla sin pantallas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. La pantalla sin pantallas

#### CP-1148 — Un usuario sin roles

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1148)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un usuario sin roles</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un usuario sin roles vaya a la pantalla sin pantallas, con su mensaje y el menú solo con Cambiar tema y Cerrar sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-586, D-587; D-1005 (deja de estar omitido)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y un usuario activo sin roles (sin@gama.com, contraseña &quot;Ferre#2026&quot;).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar sesión con sin@gama.com.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Lleva a la pantalla sin pantallas, que muestra &quot;Ups, parece que no posee ningún rol asignado por el momento. Comuníquese con el gerente del sistema para que le asigne uno.&quot;. El menú lateral tiene solo &quot;Cambiar tema&quot; y &quot;Cerrar sesión&quot;: ningún botón de pantalla (Inventario, Ventas, Pedidos, Clientes, Descuentos) ni el grupo Administración.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1149 — Un usuario con roles sin pantallas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1149)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un usuario con roles sin pantallas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el mensaje de un usuario cuyos roles no le dan ninguna pantalla para ver.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-586, D-587; D-1005 (deja de estar omitido)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y un usuario activo con un rol que solo tiene el permiso de dar de alta clientes.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar sesión con ese usuario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Lleva a la pantalla sin pantallas, que muestra &quot;Ups, parece que sus roles no le dan acceso a ninguna pantalla por el momento. Comuníquese con el gerente del sistema para que le asigne uno.&quot;, con el mismo menú que CP-1148.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1150 — La pantalla sin pantallas, pedida por otros

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1150)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pantalla sin pantallas, pedida por otros</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un usuario que puede ver alguna pantalla vaya a la suya, y que sin sesión se pida iniciarla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-587</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de Pérez, pedir la pantalla sin pantallas.</td></tr><tr><td>2</td><td>Sin sesión, pedirla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: lleva al inventario. Paso 2: lleva al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. El bloqueo por intentos fallidos

#### CP-1151 — Cinco intentos fallidos bloquean el dispositivo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1151)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cinco intentos fallidos bloquean el dispositivo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que después de 5 intentos fallidos el dispositivo no pueda iniciar sesión, ni con credenciales correctas, que otro dispositivo sí pueda, y que se avise al gerente una vez.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-588, D-590, D-765</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El 10/11/2026 a las 10:00, desde el dispositivo 192.168.100.20.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Intentar 5 veces con credenciales inválidas, con correos distintos (el último, juan@gama.com).</td></tr><tr><td>2</td><td>Desde el mismo dispositivo, a las 10:00:15, iniciar sesión con las credenciales correctas de Pérez.</td></tr><tr><td>3</td><td>Desde el dispositivo 192.168.100.30, iniciar sesión con las credenciales de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los 5 informan Las credenciales son inválidas. y, al quinto, se anuncia una vez, solo para el gerente, &quot;Inicio de sesión bloqueado&quot; con &quot;5 intentos fallidos desde el dispositivo 192.168.100.20, con el correo juan@gama.com.&quot; Paso 2: Demasiados intentos fallidos. Intente nuevamente en 20 segundos., sin iniciar la sesión ni anunciar nada. Paso 3: inicia la sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1152 — El fin del bloqueo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1152)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El fin del bloqueo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que a los 20 segundos se pueda volver a intentar y que haya otros 5 intentos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-588, D-765</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El dispositivo 192.168.100.20 quedó bloqueado el 10/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:00:19, intentar con las credenciales correctas.</td></tr><tr><td>2</td><td>A las 10:00:20, intentar 4 veces con credenciales inválidas y una quinta con las correctas.</td></tr><tr><td>3</td><td>Cerrar la sesión e intentar 5 veces con credenciales inválidas, y una sexta con las correctas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Demasiados intentos fallidos. Intente nuevamente en 20 segundos. Paso 2: los 4 informan Las credenciales son inválidas. y el quinto inicia la sesión. Paso 3: el sexto informa Demasiados intentos fallidos. Intente nuevamente en 20 segundos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1153 — Iniciar sesión vuelve a cero los intentos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1153)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Iniciar sesión vuelve a cero los intentos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un inicio de sesión correcto reinicie la cuenta de fallos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-588</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde un dispositivo, intentar 4 veces con credenciales inválidas e iniciar sesión.</td></tr><tr><td>2</td><td>Cerrar la sesión, intentar 4 veces más con credenciales inválidas e iniciar sesión.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos el último intento inicia la sesión: no se bloquea.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1154 — Lo que no cuenta como intento fallido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1154)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que no cuenta como intento fallido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los campos vacíos y una cuenta pendiente o dada de baja con la contraseña correcta no cuenten.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-588</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado. Además, el usuario pendiente &quot;López, María&quot; (maria@gama.com) y el dado de baja &quot;Gómez, Ana&quot; (ana@gama.com), los dos con &quot;Ferre#2026&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde un dispositivo, enviar 5 veces sin el correo, 5 veces con la cuenta de López y su contraseña, y 5 veces con la de Gómez y la suya.</td></tr><tr><td>2</td><td>Iniciar sesión con las credenciales de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: cada uno con su mensaje (D-585). Paso 2: inicia la sesión: no se bloqueó.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1161 — Los fallos de cada dispositivo se cuentan aparte

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1161)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los fallos de cada dispositivo se cuentan aparte</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los intentos fallidos de un dispositivo no se sumen a los de otro.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-588</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Intentar 3 veces con credenciales inválidas desde 192.168.100.20 y 2 veces desde 192.168.100.30.</td></tr><tr><td>2</td><td>Iniciar sesión con las credenciales de Pérez desde cada uno, y cerrar la sesión.</td></tr><tr><td>3</td><td>Intentar 4 veces con credenciales inválidas desde 192.168.100.20 y una vez desde 192.168.100.30.</td></tr><tr><td>4</td><td>Iniciar sesión con las credenciales de Pérez desde 192.168.100.20.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: los dos inician la sesión. Paso 4: inicia la sesión: ninguno de los dos dispositivos llegó a 5 fallos seguidos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1162 — Los fallos se cuentan seguidos, sin importar el tiempo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1162)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los fallos se cuentan seguidos, sin importar el tiempo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la cuenta de los intentos fallidos no se reinicie con el paso del tiempo, solo al iniciar sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-588, D-765</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 10/11/2026 a las 10:00, intentar 4 veces con credenciales inválidas desde 192.168.100.20.</td></tr><tr><td>2</td><td>A las 11:00, intentar una vez más con credenciales inválidas.</td></tr><tr><td>3</td><td>Iniciar sesión con las credenciales de Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: Las credenciales son inválidas., y el dispositivo queda bloqueado. Paso 3: Demasiados intentos fallidos. Intente nuevamente en 20 segundos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. El cierre de sesión

#### CP-1155 — La confirmación del cierre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1155)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación del cierre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón Cerrar sesión abra la ventana de confirmación, sin cerrar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-50 pasos 1 y 2, secuencia alternativa 2; D-589</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada de Pérez.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inventario.</td></tr><tr><td>2</td><td>Pedir la ventana de la confirmación del cierre.</td></tr><tr><td>3</td><td>Pedir otra vez la pantalla del inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el botón &quot;Cerrar sesión&quot; del menú abre la ventana de la confirmación. Paso 2: la ventana muestra &quot;¿Está seguro de que quiere cerrar la sesión?&quot;, con Aceptar (que envía el cierre) y Cancelar. Paso 3: se muestra: la sesión sigue iniciada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1156 — Cerrar la sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1156)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cerrar la sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que aceptar cierre la sesión, lleve al inicio de sesión, avise al gerente y que después ninguna pantalla se muestre sin iniciar sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-50 pasos 2 a 4; D-589, D-590</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada de Pérez.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar el cierre de la sesión.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: lleva al inicio de sesión y se anuncia, solo para el gerente, &quot;Cierre de sesión&quot; con &quot;Juan Pérez cerró la sesión.&quot; Paso 2: lleva al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1157 — El cierre solo por POST

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1157)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El cierre solo por POST</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el cierre de sesión no se haga con un pedido común (por ejemplo, una imagen de una página ajena), y que sin sesión no se cierre ni se pida confirmar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-589</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada de Pérez.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el cierre de la sesión con GET.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario.</td></tr><tr><td>3</td><td>Sin sesión, enviar el cierre.</td></tr><tr><td>4</td><td>Sin sesión, pedir la ventana de la confirmación del cierre.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza (no permitido). Paso 2: se muestra: la sesión sigue iniciada. Pasos 3 y 4: llevan al inicio de sesión, sin anunciar nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 5. La sesión vencida

#### CP-1158 — El aviso de la sesión vencida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1158)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El aviso de la sesión vencida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea avise al gerente de cada sesión vencida de un usuario, con las horas, y la borre; que borre sin avisar la de alguien sin usuario, que no toque una vigente, y que esté programada cada 5 minutos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, sesiones y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-50 excepción 1; D-245, D-590, D-591</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Existen una sesión de Pérez que venció el 10/11/2026 a las 14:32, una sesión vencida sin usuario y una sesión vigente de otro usuario. Son las 14:35.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr la tarea de las sesiones vencidas.</td></tr><tr><td>2</td><td>Consultar las tareas programadas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Se anuncia una vez, solo para el gerente, &quot;Sesión vencida&quot; con &quot;Juan Pérez: la sesión venció por inactividad a las 14:32 (última actividad: 12:32).&quot; Las dos sesiones vencidas ya no existen; la vigente sigue. Paso 2: está la tarea de las sesiones vencidas, cada 5 minutos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 6. Las pantallas no se guardan en el navegador

#### CP-1160 — Sin guardar en el navegador

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1160)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin guardar en el navegador</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las pantallas lleven la indicación de no guardarse, con y sin sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-50 paso 3; R-10; D-592</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión, pedir el inicio de sesión.</td></tr><tr><td>2</td><td>Con la sesión de Pérez, pedir la pantalla del inventario y una ventana (la de la confirmación del cierre).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las tres respuestas llevan &quot;Cache-Control: no-store&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 7. El registro

#### CP-1163 — La pantalla del registro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1163)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pantalla del registro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el inicio de sesión lleve a la pantalla del registro y que esta tenga lo del diseño.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 pasos 1 y 2; D-595</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión, pedir el inicio de sesión.</td></tr><tr><td>2</td><td>Pedir la pantalla del registro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: tiene un enlace a la pantalla del registro. Paso 2: muestra &quot;Registrarse&quot;; los campos con sus textos de ayuda (&quot;Ingrese su nombre&quot;, &quot;Ingrese su apellido&quot;, &quot;Sin puntos&quot;, &quot;Ingrese su teléfono&quot;, &quot;Calle, número y localidad&quot;, &quot;nombre@correo.com&quot;, &quot;Ingrese una contraseña&quot;, &quot;Repita la contraseña&quot;); dos botones &quot;Mostrar contraseña&quot;; Registrar, Cancelar y &quot;Cambiar tema&quot;. No tiene el menú lateral.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1164 — Registrar con datos válidos abre la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1164)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Registrar con datos válidos abre la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que con datos válidos se abra la ventana con la pregunta y los datos, sin la contraseña, y sin registrar nada todavía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 paso 3; D-596, D-597</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Completar los datos de Juan Pérez (DNI 30123456, teléfono 3874123456, Av. Belgrano 1250, Salta, juan@gama.com, contraseña y confirmación &quot;Ferre#2026&quot;) y presionar Registrar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se abre la ventana con &quot;¿Está seguro de que quiere registrarse con estos datos?&quot;, los datos (Juan, Pérez, 30123456, 3874123456, Av. Belgrano 1250, Salta, juan@gama.com) y los botones Aceptar y Cancelar; no muestra la contraseña. No existe la cuenta, no se anuncia nada y no sale ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1165 — Datos obligatorios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1165)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos obligatorios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que sin datos se informen todos los obligatorios y no se abra la ventana.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 excepción 4a; D-571, D-596</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Registrar con todos los campos vacíos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informan &quot;El nombre es obligatorio.&quot;, &quot;El apellido es obligatorio.&quot;, &quot;El DNI es obligatorio.&quot;, &quot;El teléfono es obligatorio.&quot;, &quot;La dirección es obligatoria.&quot;, &quot;El correo es obligatorio.&quot;, &quot;La contraseña es obligatoria.&quot; y &quot;Debe repetir la contraseña.&quot;. No se abre la ventana ni se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1166 — Datos inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1166)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los datos con un formato inválido se informen juntos y que el formulario conserve lo escrito, menos las contraseñas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 excepción 4a; D-562, D-571, D-596</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Registrar con el nombre &quot;Juan2&quot;, el DNI &quot;301234&quot;, el teléfono &quot;387-412-3456&quot;, el correo &quot;juan.gama.com&quot; y los demás datos válidos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informan &quot;El nombre solo puede tener letras y espacios.&quot;, &quot;El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios.&quot;, &quot;El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.&quot; y &quot;El correo debe tener el formato nombre@dominio.extensión.&quot;. El formulario conserva lo escrito (por ejemplo, &quot;Juan2&quot; y &quot;Av. Belgrano 1250, Salta&quot;) pero no las contraseñas. No se abre la ventana ni se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1167 — La contraseña y su confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1167)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La contraseña y su confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se informen los requisitos que la contraseña no cumple y que la confirmación coincida.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 excepción 4b; D-564, D-596</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Registrar con la contraseña &quot;abc&quot; y la misma confirmación.</td></tr><tr><td>2</td><td>Con la contraseña &quot;Ferre#2026&quot; y la confirmación &quot;Ferre#2027&quot;.</td></tr><tr><td>3</td><td>Con la contraseña &quot;Ferre#2026&quot; y la confirmación vacía.</td></tr><tr><td>4</td><td>Con la contraseña &quot;Ferre#2026&quot; y la confirmación &quot;ferre#2026&quot; (solo cambia una mayúscula).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;La contraseña debe tener al menos 8 caracteres.&quot;, &quot;La contraseña debe tener al menos una letra mayúscula.&quot;, &quot;La contraseña debe tener al menos un número.&quot; y &quot;La contraseña debe tener al menos un carácter especial.&quot;. Paso 2: &quot;Las contraseñas no coinciden.&quot;. Paso 3: &quot;Debe repetir la contraseña.&quot;. Paso 4: &quot;Las contraseñas no coinciden.&quot;. En ninguno se abre la ventana ni se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1168 — DNI y correo repetidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1168)</th></tr>
<tr><th align="left">Título</th><td colspan="2">DNI y correo repetidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda registrar una cuenta con el DNI o el correo de otra, y que el correo distinga mayúsculas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 paso 5 y excepción 5; D-563, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com). Existe la cuenta pendiente de López, María (DNI 31555666, maria@gama.com).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Registrar con los datos de Juan Pérez, pero el DNI 31555666 y el correo maria@gama.com.</td></tr><tr><td>2</td><td>Con los datos de Juan Pérez y el correo Maria@Gama.com.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Ya existe una cuenta con ese DNI.&quot; y &quot;Ya existe una cuenta con ese correo.&quot;; no se abre la ventana. Paso 2: se abre la ventana (es otro correo).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1169 — Aceptar guarda el registro y envía el correo de confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1169)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar guarda el registro y envía el correo de confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar guarde el registro sin confirmar, envíe el correo de confirmación al correo ingresado y lleve al inicio de sesión con el mensaje, sin dar de alta la cuenta ni avisar al gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 pasos 5 a 8; CO-60; D-598, D-685, D-686, D-688</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la confirmación con los datos de Juan Pérez y presionar Aceptar.</td></tr><tr><td>2</td><td>Ir a la pantalla a la que lleva.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: existe un registro sin confirmar de Juan Pérez y no existe su cuenta. Sale un solo correo, a juan@gama.com, con el asunto &quot;Confirmá tu correo en Gama&quot; y el texto de D-686, con el enlace de confirmación de ese registro y sin la contraseña. No sale ningún correo al gerente y no se anuncia nada. Paso 2: es el inicio de sesión, con &quot;Le enviamos un correo a juan@gama.com. Diríjase a su correo y siga las instrucciones para completar el registro.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1170 — Aceptar vuelve a controlar los datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1170)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar vuelve a controlar los datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que al aceptar se controlen otra vez los datos: un DNI que otra persona registró mientras tanto, o una copia que no es válida.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 paso 5; D-598, D-677</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la confirmación con los datos de Juan Pérez; antes de aceptar, se da de alta otra cuenta con el DNI 30123456; presionar Aceptar.</td></tr><tr><td>2</td><td>Presionar Aceptar con la copia de los datos cambiada: el teléfono &quot;123&quot;.</td></tr><tr><td>3</td><td>Presionar Aceptar con la confirmación de la contraseña de la pantalla cambiada (distinta de la contraseña).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Ya existe una cuenta con ese DNI.&quot; Paso 2: &quot;El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.&quot; Paso 3: &quot;Las contraseñas no coinciden.&quot; En los tres se informa en el formulario, no se guarda ningún registro de Juan Pérez, no se da de alta su cuenta, no se anuncia nada y no sale ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1278 — La contraseña no vuelve en la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1278)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La contraseña no vuelve en la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana de confirmación no lleve la contraseña en ningún lado, que Aceptar tome las dos contraseñas de la pantalla y que, si llegan vacías, no se registre nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 pasos 3 y 5; D-597, D-677</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Completar los datos de Juan Pérez, con la contraseña y la confirmación &quot;Ferre#2026&quot;, y presionar Registrar.</td></tr><tr><td>2</td><td>Presionar Aceptar con la copia de la ventana y las dos contraseñas de la pantalla vacías.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana no contiene &quot;Ferre#2026&quot; en ninguna parte (ni visible ni oculta); su copia oculta tiene solo el nombre, el apellido, el DNI, el teléfono, la dirección y el correo; Aceptar incluye los campos #id_contrasena_usuario y #id_confirmacion_contrasena de la pantalla. Paso 2: vuelve el formulario con &quot;La contraseña es obligatoria.&quot; y &quot;Debe repetir la contraseña.&quot;; no se guarda ningún registro, no se da de alta la cuenta, no se anuncia nada y no sale ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1171 — El correo al gerente no se puede enviar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1171)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El correo al gerente no se puede enviar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si el correo al gerente falla, la cuenta quede dada de alta igual al abrir el enlace y la notificación llegue igual.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-19; D-600, D-687</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada. El envío de correos falla después de enviado el correo de confirmación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com). Juan Pérez se registró y recibió el correo de confirmación.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace del correo de confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Existe la cuenta pendiente de Juan Pérez, la página muestra &quot;Su correo fue confirmado.&quot; y se anuncia, solo para el gerente, &quot;Solicitud de registro&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1172 — El correo al gerente sale después de confirmar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1172)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El correo al gerente sale después de confirmar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el correo al gerente salga después de que la cuenta quedó guardada, sin que el solicitante lo espere.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-600, D-687</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com). Juan Pérez se registró y recibió el correo de confirmación.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace del correo de confirmación, sin ejecutar lo que sale después de guardar.</td></tr><tr><td>2</td><td>Ejecutarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la cuenta existe, el solicitante ya ve la página de la confirmación y todavía no salió ningún correo al gerente. Paso 2: sale el correo al gerente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1173 — Cancelar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1173)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón Cancelar de la pantalla lleve al inicio de sesión sin guardar nada, y que el de la ventana la cierre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 secuencia alternativa 3; D-597, D-599</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del registro.</td></tr><tr><td>2</td><td>Abrir la confirmación con los datos de Juan Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el botón Cancelar lleva al inicio de sesión. Paso 2: el Cancelar de la ventana solo la cierra (no envía nada). No se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1174 — Con la sesión iniciada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1174)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Con la sesión iniciada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que con la sesión iniciada la pantalla del registro y sus pasos lleven a la primera pantalla del usuario, sin registrar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-601</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada. Hay una sesión iniciada del usuario activo Gómez, Martín, con el rol Empleado.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del registro.</td></tr><tr><td>2</td><td>Enviar Registrar con los datos de Juan Pérez.</td></tr><tr><td>3</td><td>Enviar Aceptar con los datos de Juan Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los tres llevan al inventario. No se registra nada ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1175 — La cuenta espera la confirmación del correo y la aprobación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1175)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La cuenta espera la confirmación del correo y la aprobación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda iniciar sesión antes de confirmar el correo, y que la cuenta confirmada tampoco pueda hasta que el gerente la apruebe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 paso 6; D-585, D-598, D-687</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar a Juan Pérez.</td></tr><tr><td>2</td><td>Iniciar sesión con juan@gama.com y &quot;Ferre#2026&quot;.</td></tr><tr><td>3</td><td>Abrir el enlace del correo de confirmación.</td></tr><tr><td>4</td><td>Iniciar sesión otra vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: &quot;Las credenciales son inválidas.&quot; (la cuenta todavía no existe). Paso 4: &quot;Su registro todavía no fue aprobado por el gerente.&quot;. En ninguno se inicia la sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 8. La pantalla de usuarios

#### CP-1176 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1176)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pantalla de usuarios y la ventana de los roles pidan iniciar sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-609</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el usuario Juan Pérez.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de usuarios.</td></tr><tr><td>2</td><td>Pedir la ventana de los roles de Juan Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos se lleva al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1177 — Solo el gerente entra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1177)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo el gerente entra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un usuario que no es el gerente, aunque tenga todos los permisos, vea que no tiene acceso, también al buscar y en la ventana de los roles.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-18; D-609</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente). En lugar del gerente, inicia sesión otro usuario: en el paso 1, Juan Pérez; en el paso 2, uno con un rol que tiene todos los permisos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: Juan Pérez (DNI 30123456, teléfono 3874123456, Av. Belgrano 1250, Salta, juan@gama.com), activo, con los roles Cajero (&quot;Registra y cobra ventas.&quot;) y Encargado de depósito (&quot;Controla el stock.&quot;); María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente; Ana López (DNI 28111222), dada de baja; y Carlos Benítez (DNI 31555666), activo y sin roles.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla, buscar &quot;mar&quot; y pedir la ventana de los roles de Juan Pérez.</td></tr><tr><td>2</td><td>Lo mismo con el usuario que tiene todos los permisos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En todos se muestra &quot;No tiene acceso a los usuarios.&quot; y no aparecen los datos de los usuarios (por ejemplo, &quot;35.987.654&quot;) ni los roles.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1178 — El botón Usuarios del menú

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1178)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón Usuarios del menú</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón Usuarios del menú lleve a la pantalla de usuarios y se marque como activo en las pantallas de usuarios y de roles, y que solo lo vea el gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-609</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: Juan Pérez (DNI 30123456, teléfono 3874123456, Av. Belgrano 1250, Salta, juan@gama.com), activo, con los roles Cajero (&quot;Registra y cobra ventas.&quot;) y Encargado de depósito (&quot;Controla el stock.&quot;); María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente; Ana López (DNI 28111222), dada de baja; y Carlos Benítez (DNI 31555666), activo y sin roles. Existe además un usuario activo con el rol Empleado.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Como gerente, pedir la pantalla de usuarios.</td></tr><tr><td>2</td><td>Como gerente, pedir la pantalla de roles.</td></tr><tr><td>3</td><td>Como el usuario con el rol Empleado, pedir la pantalla del inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: el menú tiene el botón &quot;Usuarios&quot;, que lleva a la pantalla de usuarios y está marcado como activo. Paso 3: el menú no tiene el botón &quot;Usuarios&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1179 — Pestañas y título

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1179)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Pestañas y título</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el título, el contador y las pestañas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-604</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: Juan Pérez (DNI 30123456, teléfono 3874123456, Av. Belgrano 1250, Salta, juan@gama.com), activo, con los roles Cajero (&quot;Registra y cobra ventas.&quot;) y Encargado de depósito (&quot;Controla el stock.&quot;); María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente; Ana López (DNI 28111222), dada de baja; y Carlos Benítez (DNI 31555666), activo y sin roles.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de usuarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El título es &quot;Usuarios&quot;, con el contador &quot;5 usuarios&quot;. Hay dos pestañas: &quot;Usuarios&quot;, activa, y &quot;Roles&quot;, que lleva a la pantalla de roles. Están la barra &quot;Buscar usuario&quot;, el selector Nombre / DNI y el del estado, y las columnas Nombre y apellido, DNI, Teléfono, Roles, Estado y Acciones.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1180 — Todos los usuarios, por apellido y nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1180)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Todos los usuarios, por apellido y nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la lista muestre a todos los usuarios, también los pendientes y los dados de baja, ordenados por apellido y nombre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-51 y CU-52 secuencia alternativa; D-605</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: Juan Pérez (DNI 30123456, teléfono 3874123456, Av. Belgrano 1250, Salta, juan@gama.com), activo, con los roles Cajero (&quot;Registra y cobra ventas.&quot;) y Encargado de depósito (&quot;Controla el stock.&quot;); María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente; Ana López (DNI 28111222), dada de baja; y Carlos Benítez (DNI 31555666), activo y sin roles.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de usuarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestran los cinco, en este orden: Carlos Benítez, María Gómez, Ana López, Ricardo Lovera y Juan Pérez.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1181 — Los datos de cada usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1181)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los datos de cada usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los datos de las filas, el estado de cada uno y la fila que se despliega.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-604, D-605</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: Juan Pérez (DNI 30123456, teléfono 3874123456, Av. Belgrano 1250, Salta, juan@gama.com), activo, con los roles Cajero (&quot;Registra y cobra ventas.&quot;) y Encargado de depósito (&quot;Controla el stock.&quot;); María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente; Ana López (DNI 28111222), dada de baja; y Carlos Benítez (DNI 31555666), activo y sin roles.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de usuarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La fila de Juan Pérez muestra &quot;Juan Pérez&quot;, &quot;30.123.456&quot;, &quot;3874123456&quot; y &quot;Activo&quot;; su fila desplegable, &quot;Av. Belgrano 1250, Salta&quot; y &quot;juan@gama.com&quot;. María Gómez está &quot;Pendiente&quot; y Ana López, &quot;Inactivo&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1182 — Paginación y total

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1182)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Paginación y total</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la paginación de 15 usuarios, el total de todas las páginas, en singular si hay uno solo, y el mensaje sin resultados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-608</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además 15 usuarios activos. Para los pasos 3 y 4, otros datos: Existen además: Juan Pérez (DNI 30123456, teléfono 3874123456, Av. Belgrano 1250, Salta, juan@gama.com), activo, con los roles Cajero (&quot;Registra y cobra ventas.&quot;) y Encargado de depósito (&quot;Controla el stock.&quot;); María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente; Ana López (DNI 28111222), dada de baja; y Carlos Benítez (DNI 31555666), activo y sin roles.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla.</td></tr><tr><td>2</td><td>Pedir la página 2.</td></tr><tr><td>3</td><td>En otra situación inicial, buscar &quot;Pérez&quot;.</td></tr><tr><td>4</td><td>Buscar &quot;xyz&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: Página 1: 15 usuarios; página 2: 1; entre las dos, los 16. El encabezado muestra &quot;16 usuarios&quot;. Paso 3: &quot;1 usuario&quot;. Paso 4: no se muestra ningún usuario, el total es 0 y se informa &quot;No se encontraron usuarios.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1184 — Buscar por nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1184)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar por nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la búsqueda por nombre, apellido o nombre completo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-51; D-606</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: Juan Pérez (DNI 30123456, teléfono 3874123456, Av. Belgrano 1250, Salta, juan@gama.com), activo, con los roles Cajero (&quot;Registra y cobra ventas.&quot;) y Encargado de depósito (&quot;Controla el stock.&quot;); María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente; Ana López (DNI 28111222), dada de baja; y Carlos Benítez (DNI 31555666), activo y sin roles.</td></tr>
<tr><th rowspan="8" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;juan&quot;.</td></tr><tr><td>2</td><td>&quot;GÓMEZ&quot;.</td></tr><tr><td>3</td><td>&quot;Juan Pé&quot;.</td></tr><tr><td>4</td><td>&quot;  López  &quot; (con espacios en los extremos).</td></tr><tr><td>5</td><td>&quot;Lopez&quot; (sin tilde).</td></tr><tr><td>6</td><td>&quot;ar&quot;.</td></tr><tr><td>7</td><td>Sin texto.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Juan Pérez. Paso 2: María Gómez. Paso 3: Juan Pérez. Paso 4: Ana López. Paso 5: ninguno. Paso 6: Carlos Benítez, María Gómez y Ricardo Lovera. Paso 7: los cinco.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1185 — Buscar por DNI

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1185)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar por DNI</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la búsqueda por DNI, también con puntos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-52; D-606</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: Juan Pérez (DNI 30123456, teléfono 3874123456, Av. Belgrano 1250, Salta, juan@gama.com), activo, con los roles Cajero (&quot;Registra y cobra ventas.&quot;) y Encargado de depósito (&quot;Controla el stock.&quot;); María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente; Ana López (DNI 28111222), dada de baja; y Carlos Benítez (DNI 31555666), activo y sin roles.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar por DNI &quot;30123&quot;.</td></tr><tr><td>2</td><td>&quot;30.123&quot;.</td></tr><tr><td>3</td><td>&quot;11222&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Juan Pérez. Paso 2: Juan Pérez. Paso 3: Ana López (28111222) y Ricardo Lovera (11222333).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1186 — Filtrar por estado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1186)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por estado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el filtro por estado, solo y con la búsqueda.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-607</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: Juan Pérez (DNI 30123456, teléfono 3874123456, Av. Belgrano 1250, Salta, juan@gama.com), activo, con los roles Cajero (&quot;Registra y cobra ventas.&quot;) y Encargado de depósito (&quot;Controla el stock.&quot;); María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente; Ana López (DNI 28111222), dada de baja; y Carlos Benítez (DNI 31555666), activo y sin roles.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar los pendientes.</td></tr><tr><td>2</td><td>Los activos.</td></tr><tr><td>3</td><td>Los inactivos.</td></tr><tr><td>4</td><td>Los activos, buscando &quot;juan&quot;.</td></tr><tr><td>5</td><td>Los pendientes, buscando &quot;juan&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: María Gómez. Paso 2: Carlos Benítez, Ricardo Lovera y Juan Pérez. Paso 3: Ana López. Paso 4: Juan Pérez. Paso 5: ninguno.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1187 — Búsqueda sin botón

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1187)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Búsqueda sin botón</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la búsqueda se haga a medida que se escribe: la pantalla no tiene un botón Buscar, y al buscar desde la pantalla se devuelve solo la tabla con el total.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-51 paso 2; D-606, D-613</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: Juan Pérez (DNI 30123456, teléfono 3874123456, Av. Belgrano 1250, Salta, juan@gama.com), activo, con los roles Cajero (&quot;Registra y cobra ventas.&quot;) y Encargado de depósito (&quot;Controla el stock.&quot;); María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente; Ana López (DNI 28111222), dada de baja; y Carlos Benítez (DNI 31555666), activo y sin roles.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla.</td></tr><tr><td>2</td><td>Buscar &quot;juan&quot; desde la pantalla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: tiene la barra de búsqueda y no tiene un botón &quot;Buscar&quot;. Paso 2: la respuesta es solo la tabla (sin el menú lateral), con Juan Pérez, y el contador del encabezado (&quot;1 usuario&quot;), marcado para reemplazar al de la pantalla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1188 — Búsqueda con datos alterados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1188)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Búsqueda con datos alterados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los datos que no se pueden validar tomen su valor por defecto, sin error, y que los enlaces de las páginas lleven solo lo validado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-612</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: Juan Pérez (DNI 30123456, teléfono 3874123456, Av. Belgrano 1250, Salta, juan@gama.com), activo, con los roles Cajero (&quot;Registra y cobra ventas.&quot;) y Encargado de depósito (&quot;Controla el stock.&quot;); María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente; Ana López (DNI 28111222), dada de baja; y Carlos Benítez (DNI 31555666), activo y sin roles. En el paso 4, existen además 16 usuarios activos llamados &quot;Rodolfo&quot;.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;jua&quot; + carácter nulo + &quot;n&quot;.</td></tr><tr><td>2</td><td>Buscar &quot;juan&quot; con el campo &quot;otro&quot;.</td></tr><tr><td>3</td><td>Filtrar el estado &quot;Borrado&quot;.</td></tr><tr><td>4</td><td>Buscar &quot;rodolfo&quot;, con el estado activo y un parámetro desconocido &quot;otro=1&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Ninguno da error. Paso 1: no restringe (los cinco). Paso 2: busca por nombre (Juan Pérez). Paso 3: todos los estados (los cinco). Paso 4: 15 usuarios y un enlace a la página 2 que lleva la búsqueda, el campo y el estado, y no el parámetro &quot;otro&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1190 — Ver los roles del usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1190)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ver los roles del usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de los roles: el nombre y la descripción de cada uno, el usuario sin roles y el usuario que ya no existe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-53; CO-64; D-610</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: Juan Pérez (DNI 30123456, teléfono 3874123456, Av. Belgrano 1250, Salta, juan@gama.com), activo, con los roles Cajero (&quot;Registra y cobra ventas.&quot;) y Encargado de depósito (&quot;Controla el stock.&quot;); María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente; Ana López (DNI 28111222), dada de baja; y Carlos Benítez (DNI 31555666), activo y sin roles.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ver los roles de Juan Pérez.</td></tr><tr><td>2</td><td>Ver los roles de Carlos Benítez.</td></tr><tr><td>3</td><td>Ver los roles de un usuario que ya no existe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana muestra &quot;Cajero&quot; con &quot;Registra y cobra ventas.&quot; y &quot;Encargado de depósito&quot; con &quot;Controla el stock.&quot;, en ese orden, y un botón Cerrar. Paso 2: &quot;El usuario no tiene roles asignados.&quot; Paso 3: &quot;El usuario no existe.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 9. Confirmar o rechazar un registro

#### CP-1233 — Los botones de un usuario pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1233)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los botones de un usuario pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que solo el usuario pendiente tenga los botones de ícono Confirmar registro y Rechazar registro, y que cada uno pida su confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-611, D-643</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente, con el rol Empleado; Juan Pérez (DNI 30123456), activo; y Ana López (DNI 28111222), dada de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de usuarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">María Gómez tiene los botones &quot;Confirmar registro&quot; y &quot;Rechazar registro&quot;, con ícono, que piden la confirmación y el rechazo de su registro. Juan Pérez, Ana López y Ricardo Lovera no los tienen.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1234 — La confirmación del alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1234)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación del alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de Confirmar registro: la pregunta, los datos del solicitante y los botones, sin cambiar nada todavía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-42 pasos 1 a 3; D-644</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente, con el rol Empleado; Juan Pérez (DNI 30123456), activo; y Ana López (DNI 28111222), dada de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación del registro de María Gómez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Muestra &quot;¿Está seguro de que quiere confirmar el registro de María Gómez (35.987.654)?&quot;, los datos &quot;Nombre: María&quot;, &quot;Apellido: Gómez&quot;, &quot;DNI: 35.987.654&quot;, &quot;Teléfono: 3758456677&quot;, &quot;Dirección: Belgrano 1234&quot;, &quot;Correo: maria.gomez@correo.com&quot;, y los botones Aceptar, que pide aceptar la confirmación de su registro, y Cancelar, que solo cierra la ventana. María Gómez sigue pendiente; no se envía ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1235 — La confirmación del rechazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1235)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación del rechazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de Rechazar registro: la pregunta, los datos del solicitante y los botones, sin cambiar nada todavía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-42 secuencia alternativa 3; D-644</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente, con el rol Empleado; Juan Pérez (DNI 30123456), activo; y Ana López (DNI 28111222), dada de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el rechazo del registro de María Gómez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Muestra &quot;¿Está seguro de que quiere rechazar el registro de María Gómez (35.987.654)? Sus datos se descartarán.&quot;, los mismos datos, y los botones Aceptar, que pide aceptar el rechazo de su registro, y Cancelar, que solo cierra la ventana. María Gómez sigue pendiente; no se envía ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1236 — Aceptar confirma el registro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1236)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar confirma el registro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se active la cuenta con el rol Empleado, se envíe el correo, se recargue la pantalla con el mensaje y se anuncie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-42 pasos 4 a 6; CO-49; D-645, D-647</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente, con el rol Empleado; Juan Pérez (DNI 30123456), activo; y Ana López (DNI 28111222), dada de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar la confirmación del registro de María Gómez.</td></tr><tr><td>2</td><td>Pedir la pantalla de usuarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: María Gómez está activa, con el rol Empleado; la respuesta pide recargar la pantalla; se envía a maria.gomez@correo.com el correo &quot;Tu cuenta en Gama está activa&quot;, con el texto aprobado y la dirección de la pantalla del inicio de sesión; se anuncia &quot;Alta de usuario&quot; con &quot;María Gómez&quot;. Paso 2: muestra &quot;Usuario &quot;María Gómez&quot; dado de alta con éxito.&quot; y María Gómez como &quot;Activo&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1237 — Aceptar rechaza el registro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1237)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar rechaza el registro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se borre la cuenta, se envíe el correo, se recargue la pantalla con el mensaje, se anuncie y el DNI y el correo se puedan volver a usar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-42 secuencia alternativa 3; D-646, D-647</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente, con el rol Empleado; Juan Pérez (DNI 30123456), activo; y Ana López (DNI 28111222), dada de baja.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar el rechazo del registro de María Gómez.</td></tr><tr><td>2</td><td>Pedir la pantalla de usuarios.</td></tr><tr><td>3</td><td>Registrar otra cuenta con el DNI 35987654 y el correo maria.gomez@correo.com.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: María Gómez ya no existe; la respuesta pide recargar la pantalla; se envía a maria.gomez@correo.com el correo &quot;Rechazo de solicitud en Gama&quot;, con el texto aprobado; se anuncia &quot;Rechazo de registro&quot; con &quot;María Gómez&quot;. Paso 2: muestra &quot;Registro de &quot;María Gómez&quot; rechazado.&quot; y María Gómez ya no está en la lista. Paso 3: la cuenta se registra.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1238 — El correo que no sale

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1238)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El correo que no sale</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si el correo no se puede enviar la operación quede hecha y la pantalla lo avise.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-647</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente). El envío de correos falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente, con el rol Empleado; Juan Pérez (DNI 30123456), activo; y Ana López (DNI 28111222), dada de baja. Además, Pedro Ruiz (DNI 32444555, pedro.ruiz@correo.com) está pendiente.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar la confirmación del registro de María Gómez y pedir la pantalla.</td></tr><tr><td>2</td><td>Aceptar el rechazo del registro de Pedro Ruiz y pedir la pantalla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: María Gómez está activa; la pantalla muestra &quot;Usuario &quot;María Gómez&quot; dado de alta con éxito.&quot; y &quot;No se pudo enviar el correo al usuario: debe ser notificado por otro medio.&quot;. Paso 2: Pedro Ruiz ya no existe; la pantalla muestra &quot;Registro de &quot;Pedro Ruiz&quot; rechazado.&quot; y el mismo aviso del correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1239 — La falla inesperada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1239)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La falla inesperada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si la confirmación o el rechazo fallan de forma inesperada se informe, se anuncie la falla y no se envíe el correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-645, D-646</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente). Las operaciones fallan (la base no responde).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente, con el rol Empleado; Juan Pérez (DNI 30123456), activo; y Ana López (DNI 28111222), dada de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar la confirmación del registro de María Gómez y pedir la pantalla.</td></tr><tr><td>2</td><td>Aceptar el rechazo del registro de María Gómez y pedir la pantalla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;No se pudo dar de alta al usuario.&quot; y se anuncia &quot;Alta de usuario&quot; como no realizada. Paso 2: &quot;No se pudo rechazar el registro.&quot; y se anuncia &quot;Rechazo de registro&quot; como no realizada. En los dos, María Gómez sigue pendiente y no se envía ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1240 — Los registros que no se pueden confirmar ni rechazar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1240)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los registros que no se pueden confirmar ni rechazar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un usuario que no está pendiente, uno que ya no existe y uno que dejó de estar pendiente mientras tanto no se confirmen ni se rechacen, en ningún paso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-48 precondición; D-648</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente, con el rol Empleado; Juan Pérez (DNI 30123456), activo; y Ana López (DNI 28111222), dada de baja.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación y el rechazo de Juan Pérez, y aceptarlos.</td></tr><tr><td>2</td><td>Lo mismo con Ana López.</td></tr><tr><td>3</td><td>Lo mismo con un usuario que no existe.</td></tr><tr><td>4</td><td>Pedir el rechazo de María Gómez; antes de aceptar, su registro se confirma; aceptar el rechazo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: los cuatro pedidos informan &quot;El registro no está pendiente de confirmación.&quot;. Paso 3: &quot;El usuario no existe.&quot;. Paso 4: &quot;El registro no está pendiente de confirmación.&quot; y María Gómez sigue activa. En ninguno se envía un correo ni se anuncia nada por el pedido rechazado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1241 — Solo el gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1241)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo el gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que alguien que no es el gerente no pueda confirmar ni rechazar un registro.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-42 precondición; D-609, D-648</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez, que no es el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además: María Gómez (DNI 35987654, teléfono 3758456677, Belgrano 1234, maria.gomez@correo.com), pendiente, con el rol Empleado; Juan Pérez (DNI 30123456), activo; y Ana López (DNI 28111222), dada de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la confirmación y el rechazo del registro de María Gómez, y aceptarlos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los cuatro pedidos informan &quot;No tiene acceso a los usuarios.&quot;. María Gómez sigue pendiente; no se envía ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 10. Modificar los roles de un usuario

#### CP-1242 — El botón Modificar roles

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1242)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón Modificar roles</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que solo los usuarios activos que no son el gerente tengan el botón Modificar roles, que pide su ventana, y que ya no exista Modificar usuario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-650</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;), &quot;Encargado de depósito&quot; (&quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot;, dado de baja. Usuarios: Pedro Ruiz, activo, con Cajero y Empleado; Juan Pérez, activo, solo con Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de usuarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pedro Ruiz y Juan Pérez tienen &quot;Modificar roles&quot;, con el ícono del lápiz, que pide su ventana. Ricardo Lovera, María Gómez y Ana López no lo tienen. Ningún usuario tiene &quot;Modificar usuario&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1243 — La ventana

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1243)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el título, la búsqueda, la tabla con los roles que se pueden asignar y los del usuario marcados, la caja de los seleccionados y los botones.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-46 pasos 1 y 2; D-651</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;), &quot;Encargado de depósito&quot; (&quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot;, dado de baja. Usuarios: Pedro Ruiz, activo, con Cajero y Empleado; Juan Pérez, activo, solo con Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de los roles de Pedro Ruiz.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Muestra &quot;Modificar roles de Pedro Ruiz&quot;, la barra &quot;Buscar rol&quot;, las columnas &quot;Nombre rol&quot; y &quot;Descripción&quot; y las filas Cajero, Empleado y Encargado de depósito, en ese orden, con Cajero y Empleado marcados (no aparecen Gerente ni Repositor); la caja &quot;Roles seleccionados&quot; con Cajero y Empleado; Aceptar, que pide la confirmación, y Cancelar, que solo cierra la ventana.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1244 — La búsqueda

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1244)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La búsqueda</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la búsqueda muestre solo los roles cuyo nombre contiene el texto, sin distinguir mayúsculas y sin los espacios de los extremos, sin perder los seleccionados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-652</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;), &quot;Encargado de depósito&quot; (&quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot;, dado de baja. Usuarios: Pedro Ruiz, activo, con Cajero y Empleado; Juan Pérez, activo, solo con Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con Cajero y Empleado seleccionados, buscar &quot;caj&quot;.</td></tr><tr><td>2</td><td>&quot;DEP&quot;.</td></tr><tr><td>3</td><td>&quot;  emp  &quot;.</td></tr><tr><td>4</td><td>&quot;xyz&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: solo Cajero, marcado. Paso 2: solo Encargado de depósito, sin marcar. Paso 3: solo Empleado, marcado. Paso 4: &quot;No se encontraron roles.&quot;. En los cuatro, la caja sigue con Cajero y Empleado, y la respuesta es solo la tabla y la caja: sin el título de la ventana, la barra de búsqueda ni los botones.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1245 — Marcar y desmarcar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1245)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Marcar y desmarcar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la caja se actualice al marcar y al desmarcar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-651, D-652</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;), &quot;Encargado de depósito&quot; (&quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot;, dado de baja. Usuarios: Pedro Ruiz, activo, con Cajero y Empleado; Juan Pérez, activo, solo con Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Marcar Encargado de depósito.</td></tr><tr><td>2</td><td>Desmarcar Cajero.</td></tr><tr><td>3</td><td>Desmarcar Empleado y Encargado de depósito.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la caja tiene Cajero, Empleado y Encargado de depósito. Paso 2: Empleado y Encargado de depósito. Paso 3: &quot;Ningún rol seleccionado.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1246 — Lo seleccionado fuera de la búsqueda

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1246)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo seleccionado fuera de la búsqueda</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los roles seleccionados que la búsqueda deja fuera se conserven y se envíen al aceptar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-652</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;), &quot;Encargado de depósito&quot; (&quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot;, dado de baja. Usuarios: Pedro Ruiz, activo, con Cajero y Empleado; Juan Pérez, activo, solo con Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con Cajero y Empleado seleccionados, buscar &quot;dep&quot; y marcar Encargado de depósito.</td></tr><tr><td>2</td><td>Presionar Aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la tabla muestra solo Encargado de depósito, marcado; la caja, los tres; Cajero y Empleado van ocultos en la ventana. Paso 2: la confirmación lista Cajero, Empleado y Encargado de depósito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1247 — La confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1247)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la pregunta, la lista de los roles y que Cancelar vuelva a la ventana con la selección, sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-46 paso 3; D-654</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;), &quot;Encargado de depósito&quot; (&quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot;, dado de baja. Usuarios: Pedro Ruiz, activo, con Cajero y Empleado; Juan Pérez, activo, solo con Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con Empleado y Encargado de depósito seleccionados, presionar Aceptar.</td></tr><tr><td>2</td><td>Presionar Cancelar en la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;¿Está seguro de que quiere modificar los roles de Pedro Ruiz?&quot;, con Empleado y Encargado de depósito, Aceptar y Cancelar. Paso 2: vuelve la ventana con Empleado y Encargado de depósito marcados y en la caja. Pedro Ruiz sigue con Cajero y Empleado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1248 — Aceptar modifica los roles

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1248)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar modifica los roles</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se modifiquen los roles, se recargue la pantalla con el mensaje y se anuncie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-46 pasos 4 a 6; D-655</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;), &quot;Encargado de depósito&quot; (&quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot;, dado de baja. Usuarios: Pedro Ruiz, activo, con Cajero y Empleado; Juan Pérez, activo, solo con Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar en la confirmación con Empleado y Encargado de depósito.</td></tr><tr><td>2</td><td>Pedir la pantalla de usuarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Pedro Ruiz tiene Empleado y Encargado de depósito; la respuesta pide recargar la pantalla y se anuncia &quot;Modificación de roles&quot; con &quot;Pedro Ruiz&quot;. Paso 2: muestra &quot;Roles de &quot;Pedro Ruiz&quot; modificados con éxito.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1249 — Quitar todos los roles

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1249)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Quitar todos los roles</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se puedan quitar todos los roles, con el aviso en la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-565, D-654, D-655</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;), &quot;Encargado de depósito&quot; (&quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot;, dado de baja. Usuarios: Pedro Ruiz, activo, con Cajero y Empleado; Juan Pérez, activo, solo con Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desmarcar todos y presionar Aceptar.</td></tr><tr><td>2</td><td>Aceptar en la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la confirmación muestra &quot;El usuario quedará sin roles.&quot;. Paso 2: Pedro Ruiz no tiene roles.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1250 — Los roles que no se pueden asignar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1250)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los roles que no se pueden asignar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el formulario rechace un rol que no existe, el de gerente y uno dado de baja, también uno dado de baja mientras tanto, sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-653, D-656</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;), &quot;Encargado de depósito&quot; (&quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot;, dado de baja. Usuarios: Pedro Ruiz, activo, con Cajero y Empleado; Juan Pérez, activo, solo con Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar la búsqueda, Aceptar y Aceptar en la confirmación con un rol que no existe.</td></tr><tr><td>2</td><td>Lo mismo con el rol de gerente.</td></tr><tr><td>3</td><td>Lo mismo con Repositor.</td></tr><tr><td>4</td><td>Pedir la confirmación con Encargado de depósito; antes de aceptar, Encargado de depósito se da de baja; aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los tres informan &quot;El rol seleccionado no existe.&quot;. Paso 2: &quot;El rol de gerente no se puede asignar.&quot;. Paso 3: &quot;No se puede asignar el rol Repositor: está dado de baja.&quot;. Paso 4: vuelve la ventana con &quot;No se puede asignar el rol Encargado de depósito: está dado de baja.&quot;. Pedro Ruiz sigue con Cajero y Empleado y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1251 — La falla inesperada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1251)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La falla inesperada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si la modificación falla de forma inesperada se informe y se anuncie la falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-655</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente). La modificación de los roles falla (la base no responde).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;), &quot;Encargado de depósito&quot; (&quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot;, dado de baja. Usuarios: Pedro Ruiz, activo, con Cajero y Empleado; Juan Pérez, activo, solo con Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar en la confirmación con Empleado y pedir la pantalla de usuarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla muestra &quot;No se pudieron modificar los roles.&quot; y se anuncia &quot;Modificación de roles&quot; como no realizada. Pedro Ruiz sigue con Cajero y Empleado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1252 — Los usuarios cuyos roles no se modifican

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1252)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los usuarios cuyos roles no se modifican</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el usuario gerente, uno pendiente, uno dado de baja y uno que no existe no se modifiquen, en ningún paso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-46 excepción 3a; D-656</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;), &quot;Encargado de depósito&quot; (&quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot;, dado de baja. Usuarios: Pedro Ruiz, activo, con Cajero y Empleado; Juan Pérez, activo, solo con Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana, buscar, presionar Aceptar, pedir volver y aceptar en la confirmación, para Ricardo Lovera.</td></tr><tr><td>2</td><td>Lo mismo para María Gómez.</td></tr><tr><td>3</td><td>Lo mismo para Ana López.</td></tr><tr><td>4</td><td>Lo mismo para un usuario que no existe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los cinco informan &quot;Los roles del usuario gerente no se pueden modificar.&quot;. Pasos 2 y 3: &quot;No se pueden modificar los roles: el usuario no está activo.&quot;. Paso 4: &quot;El usuario no existe.&quot;. No se modifica nada ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1253 — Solo el gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1253)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo el gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que alguien que no es el gerente no pueda modificar los roles de un usuario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-46 precondición; D-656</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez, que no es el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Roles, además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;), &quot;Encargado de depósito&quot; (&quot;Controla el stock.&quot;), activos, y &quot;Repositor&quot;, dado de baja. Usuarios: Pedro Ruiz, activo, con Cajero y Empleado; Juan Pérez, activo, solo con Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de Pedro Ruiz, buscar, presionar Aceptar, pedir volver y aceptar en la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los cinco pedidos informan &quot;No tiene acceso a los usuarios.&quot;. Pedro Ruiz sigue con Cajero y Empleado y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 11. Dar de baja un usuario

#### CP-1254 — El botón Dar de baja usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1254)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón Dar de baja usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón Dar de baja usuario de un usuario activo pida su confirmación, y que el gerente, los pendientes y los dados de baja no lo tengan.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-611, D-658</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente y la contraseña &quot;Ferre#2026&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de usuarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El botón &quot;Dar de baja usuario&quot; de Juan Pérez pide su confirmación. Ricardo Lovera, María Gómez y Ana López no lo tienen.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1255 — La confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1255)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la pregunta, el aviso, el campo de la contraseña y los botones, sin dar de baja nada todavía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, sesiones, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-44 paso 3; D-660</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente y la contraseña &quot;Ferre#2026&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de Juan Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Muestra &quot;¿Está seguro de que quiere dar de baja a Juan Pérez (30.123.456)?&quot;, &quot;El usuario perderá el acceso al sistema de forma inmediata.&quot;, el campo de la contraseña, Aceptar (que envía a la baja de Juan Pérez) y Cancelar (que solo cierra la ventana). Juan Pérez sigue activo; no se envía ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1256 — La contraseña incorrecta o vacía

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1256)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La contraseña incorrecta o vacía</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que con la contraseña incorrecta o sin contraseña vuelva la confirmación con el error, sin dar de baja nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, sesiones, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-44 excepción 4; D-661</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente y la contraseña &quot;Ferre#2026&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con la contraseña &quot;Otra#2026&quot;.</td></tr><tr><td>2</td><td>Aceptar sin contraseña.</td></tr><tr><td>3</td><td>Aceptar con la contraseña de Juan Pérez cuando es distinta de la del gerente.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 3: vuelve la confirmación con &quot;La contraseña es incorrecta.&quot;. Paso 2: con &quot;La contraseña es obligatoria.&quot;. En los tres, Juan Pérez sigue activo, no se envía ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1257 — Aceptar da de baja la cuenta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1257)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar da de baja la cuenta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que con la contraseña correcta se dé de baja la cuenta conservando sus datos y sus roles, se envíe el correo, se recargue la pantalla con el mensaje y se anuncie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, sesiones, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-44 pasos 5, 7 y 8; CO-53; D-662, D-663</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente y la contraseña &quot;Ferre#2026&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con la contraseña &quot;Ferre#2026&quot;.</td></tr><tr><td>2</td><td>Pedir la pantalla de usuarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Juan Pérez está dado de baja (&quot;Inactivo&quot;), con sus datos y su rol Empleado; la respuesta pide recargar la pantalla; se envía a juan@gama.com el correo &quot;Desactivación de tu cuenta en Gama&quot; con el texto aprobado; se anuncia &quot;Baja de usuario&quot; con &quot;Juan Pérez&quot;. Paso 2: muestra &quot;Usuario &quot;Juan Pérez&quot; dado de baja con éxito.&quot; y Juan Pérez como &quot;Inactivo&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1258 — Se cierra la sesión del usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1258)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Se cierra la sesión del usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el usuario dado de baja pierda su sesión abierta en el momento y no pueda volver a entrar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, sesiones, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-44 paso 6; D-585, D-662</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente y la contraseña &quot;Ferre#2026&quot;). Además, Juan Pérez tiene otra sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Juan Pérez pide la pantalla de inventario.</td></tr><tr><td>2</td><td>El gerente da de baja a Juan Pérez.</td></tr><tr><td>3</td><td>Juan Pérez pide la pantalla de inventario.</td></tr><tr><td>4</td><td>Juan Pérez intenta iniciar sesión con su correo y su contraseña.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se muestra la pantalla de inventario. Paso 3: se lo lleva al inicio de sesión. Paso 4: &quot;Su cuenta ya no está activa.&quot; y no se inicia la sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1259 — El correo que no sale

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1259)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El correo que no sale</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si el correo no se puede enviar la baja quede hecha y la pantalla lo avise.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, sesiones, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-663</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente y la contraseña &quot;Ferre#2026&quot;). El envío de correos falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con la contraseña correcta y pedir la pantalla de usuarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Juan Pérez está dado de baja; la pantalla muestra &quot;Usuario &quot;Juan Pérez&quot; dado de baja con éxito.&quot; y &quot;No se pudo enviar el correo al usuario: debe ser notificado por otro medio.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1260 — La falla inesperada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1260)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La falla inesperada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si la baja falla de forma inesperada se informe, se anuncie la falla y no se envíe el correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, sesiones, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-662</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente y la contraseña &quot;Ferre#2026&quot;). La baja falla (la base no responde).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con la contraseña correcta y pedir la pantalla de usuarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla muestra &quot;No se pudo dar de baja al usuario.&quot; y se anuncia &quot;Baja de usuario&quot; como no realizada. Juan Pérez sigue activo y no se envía ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1261 — No darse de baja a sí mismo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1261)</th></tr>
<tr><th align="left">Título</th><td colspan="2">No darse de baja a sí mismo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el gerente no pueda darse de baja a sí mismo escribiendo la dirección, en ninguno de los dos pasos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, sesiones, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-44 paso 2 y excepción 2; D-659</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente y la contraseña &quot;Ferre#2026&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de Ricardo Lovera (el propio gerente).</td></tr><tr><td>2</td><td>Aceptar su baja con la contraseña correcta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos informan &quot;No puede darse de baja a sí mismo.&quot;. Ricardo Lovera sigue activo; no se envía ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1262 — Los usuarios que no se dan de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1262)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los usuarios que no se dan de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un usuario pendiente, uno ya dado de baja, uno que no existe y uno dado de baja mientras tanto no se den de baja, en ninguno de los dos pasos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, sesiones, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-52 precondición; D-664</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente y la contraseña &quot;Ferre#2026&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de María Gómez y aceptarla con la contraseña correcta.</td></tr><tr><td>2</td><td>Lo mismo con Ana López.</td></tr><tr><td>3</td><td>Lo mismo con un usuario que no existe.</td></tr><tr><td>4</td><td>Pedir la baja de Juan Pérez; antes de aceptar, Juan Pérez se da de baja; aceptar con la contraseña correcta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1, 2 y 4: &quot;No se puede dar de baja: el usuario no está activo.&quot;. Paso 3: &quot;El usuario no existe.&quot;. En ninguno se envía un correo ni se anuncia nada por el pedido rechazado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1263 — Solo el gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1263)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo el gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que alguien que no es el gerente no pueda dar de baja a un usuario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, sesiones, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-44 precondición; D-609, D-664</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Carlos Benítez, activo, con el rol Empleado, que no es el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López, dada de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de Juan Pérez.</td></tr><tr><td>2</td><td>Aceptarla con la contraseña de Carlos Benítez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos informan &quot;No tiene acceso a los usuarios.&quot;. Juan Pérez sigue activo; no se envía ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 12. Mi cuenta

#### CP-1264 — El botón Mi cuenta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1264)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón Mi cuenta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el nombre del usuario en el menú lateral sea un botón que abre Mi cuenta, en las pantallas comunes, en la pantalla sin pantallas y en la de sin acceso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-45 paso 1; D-667</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com, teléfono 3874123456, dirección &quot;Av. Belgrano 1250, Salta&quot;, contraseña &quot;Ferre#2026&quot;), activo, con los roles Empleado y Cajero.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe además el gerente, Ricardo Lovera (DNI 11222333). Existe además Carlos Benítez, activo y sin roles, y el rol Vendedor, que no puede ver la pantalla de clientes.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de inventario.</td></tr><tr><td>2</td><td>Con la sesión de Carlos Benítez, pedir la pantalla sin pantallas.</td></tr><tr><td>3</td><td>Con la sesión de Juan Pérez con solo el rol Vendedor, pedir la pantalla de clientes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los tres, el menú muestra el nombre del usuario (&quot;Juan Pérez&quot; o &quot;Carlos Benítez&quot;) dentro de un botón con el texto de ayuda &quot;Mi cuenta&quot; que pide la ventana de Mi cuenta. El paso 3 es la pantalla de sin acceso.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1265 — La consulta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1265)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La consulta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana muestre toda la información de la cuenta en el diseño nuevo, sin la contraseña, y sus botones, y el texto de los roles de un usuario sin roles.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-45 pasos 2 a 4; CO-54; D-668; D-698, D-754</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com, teléfono 3874123456, dirección &quot;Av. Belgrano 1250, Salta&quot;, contraseña &quot;Ferre#2026&quot;), activo, con los roles Empleado y Cajero. En el paso 2, la sesión es de Carlos Benítez (DNI 31555666, carlos@gama.com, teléfono 3874123456, dirección &quot;Av. Belgrano 1250, Salta&quot;, contraseña &quot;Ferre#2026&quot;), activo, sin roles.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe además el gerente, Ricardo Lovera (DNI 11222333).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir Mi cuenta.</td></tr><tr><td>2</td><td>Con la sesión de Carlos Benítez, pedir Mi cuenta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Muestra el título &quot;Mi cuenta&quot; con la X que cierra la ventana; en la cabecera, &quot;Juan Pérez&quot; y el enlace &quot;Vincular cuenta de Google&quot;, que lleva a la ida a Google (D-754); cada dato con su etiqueta en su recuadro: DNI &quot;30.123.456&quot;, Dirección &quot;Av. Belgrano 1250, Salta&quot;, Teléfono &quot;3874123456&quot; y Correo &quot;juan@gama.com&quot;; en Roles, &quot;Cajero&quot; y &quot;Empleado&quot;, cada uno en su fila, en ese orden; no muestra la contraseña. &quot;Modificar datos&quot; pide el formulario; no hay botón &quot;Cerrar&quot; (agregado por el diseño nuevo, aprobado por el autor, 12/11/2026). Paso 2: en Roles, una sola fila: &quot;Sin roles asignados.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1267 — El formulario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1267)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El formulario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el título, los cuatro campos con los datos actuales y sus ayudas, que no tenga el DNI, el correo ni la contraseña, y los botones.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-43 paso 3; D-666, D-669</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com, teléfono 3874123456, dirección &quot;Av. Belgrano 1250, Salta&quot;, contraseña &quot;Ferre#2026&quot;), activo, con los roles Empleado y Cajero.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe además el gerente, Ricardo Lovera (DNI 11222333).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Modificar datos.</td></tr><tr><td>2</td><td>Presionar Cancelar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: muestra &quot;Modificar mis datos&quot; con Nombre (&quot;Juan&quot;, ayuda &quot;Ingrese su nombre&quot;), Apellido (&quot;Pérez&quot;, &quot;Ingrese su apellido&quot;), Teléfono (&quot;3874123456&quot;, &quot;Ingrese su teléfono&quot;) y Dirección (&quot;Av. Belgrano 1250, Salta&quot;, &quot;Calle, número y localidad&quot;); no tiene campos para el DNI, el correo ni la contraseña; &quot;Confirmar&quot; pide la confirmación. Paso 2: vuelve la consulta de Mi cuenta. Nada cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1268 — Los datos inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1268)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los datos inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el formulario informe todos los errores juntos, cada uno en su dato, sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-43 paso 5 y excepciones 5a y 5b; D-562, D-571, D-669</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com, teléfono 3874123456, dirección &quot;Av. Belgrano 1250, Salta&quot;, contraseña &quot;Ferre#2026&quot;), activo, con los roles Empleado y Cajero.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe además el gerente, Ricardo Lovera (DNI 11222333).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar con el nombre &quot;Juan2&quot;, el apellido vacío, el teléfono &quot;387-412&quot; y una dirección de 101 caracteres.</td></tr><tr><td>2</td><td>Confirmar con el nombre de 51 letras y los demás datos válidos.</td></tr><tr><td>3</td><td>Confirmar con un teléfono de 21 dígitos y los demás datos válidos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: vuelve el formulario con &quot;El nombre solo puede tener letras y espacios.&quot;, &quot;El apellido es obligatorio.&quot;, &quot;El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.&quot; y &quot;La dirección no puede superar los 100 caracteres.&quot;, cada uno debajo de su dato. Paso 2: &quot;El nombre no puede superar los 50 caracteres.&quot;. Paso 3: solo &quot;El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.&quot; (agregado por la mutación 13 de usuarios, aprobado por el autor, 11/11/2026). En los tres no se pide la confirmación y Juan Pérez no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1269 — La confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1269)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la pregunta, la lista de los datos nuevos sin los espacios de los extremos y que Cancelar vuelva al formulario con lo escrito, sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-43 paso 4; D-670</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com, teléfono 3874123456, dirección &quot;Av. Belgrano 1250, Salta&quot;, contraseña &quot;Ferre#2026&quot;), activo, con los roles Empleado y Cajero.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe además el gerente, Ricardo Lovera (DNI 11222333).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar con el nombre &quot;  Juan Carlos  &quot;, el apellido &quot;Pérez&quot;, el teléfono &quot;3874999888&quot; y la dirección &quot;San Martín 45&quot;.</td></tr><tr><td>2</td><td>Presionar Cancelar en la confirmación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;¿Está seguro de que quiere modificar sus datos?&quot;, con &quot;Nombre: Juan Carlos&quot;, &quot;Apellido: Pérez&quot;, &quot;Teléfono: 3874999888&quot;, &quot;Dirección: San Martín 45&quot;, Aceptar y Cancelar; los datos ocultos que viajan a Aceptar son los validados (el nombre, &quot;Juan Carlos&quot;, sin los espacios de los extremos; agregado por la mutación 13 de usuarios, aprobado por el autor, 11/11/2026). Paso 2: vuelve el formulario con &quot;Juan Carlos&quot;, &quot;Pérez&quot;, &quot;3874999888&quot; y &quot;San Martín 45&quot;. Juan Pérez no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1270 — Aceptar modifica los datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1270)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar modifica los datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se modifiquen los cuatro datos, se recargue la pantalla con el mensaje, el menú muestre el nombre nuevo y se anuncie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-43 pasos 6 y 7; CO-51; D-671</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com, teléfono 3874123456, dirección &quot;Av. Belgrano 1250, Salta&quot;, contraseña &quot;Ferre#2026&quot;), activo, con los roles Empleado y Cajero.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe además el gerente, Ricardo Lovera (DNI 11222333).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar en la confirmación con los datos de CP-1269.</td></tr><tr><td>2</td><td>Pedir la pantalla de inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Juan Carlos Pérez tiene el teléfono 3874999888 y la dirección &quot;San Martín 45&quot;; el DNI, el correo, la contraseña y los roles no cambian; la respuesta pide recargar la pantalla; se anuncia &quot;Modificación de usuario&quot; con &quot;Juan Carlos Pérez&quot;. Paso 2: muestra &quot;Datos de la cuenta modificados con éxito.&quot; y el menú muestra &quot;Juan Carlos Pérez&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1271 — Los datos que no se modifican

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1271)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los datos que no se modifican</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el DNI, el correo, la contraseña, los roles y el estado enviados junto con los datos se ignoren, también para el gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-666, D-669</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com, teléfono 3874123456, dirección &quot;Av. Belgrano 1250, Salta&quot;, contraseña &quot;Ferre#2026&quot;), activo, con los roles Empleado y Cajero.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe además el gerente, Ricardo Lovera (DNI 11222333).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar, pedir volver y aceptar con los datos de CP-1269 y además el DNI 40111222, el correo &quot;otro@gama.com&quot;, la contraseña &quot;Nueva#2026&quot;, el rol de gerente y el estado Inactivo.</td></tr><tr><td>2</td><td>Con la sesión del gerente, aceptar con el nombre &quot;Ricardo Hernán&quot; y además el DNI 40111222.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la confirmación lista solo los cuatro datos; Juan Carlos Pérez queda con el DNI 30123456, el correo juan@gama.com, la contraseña &quot;Ferre#2026&quot;, los roles Empleado y Cajero y activo. Paso 2: el gerente queda como Ricardo Hernán Lovera, con el DNI 11222333.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1272 — Los datos alterados en el camino

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1272)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los datos alterados en el camino</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si los datos ocultos de la confirmación cambian a inválidos, Cancelar y Aceptar vuelvan al formulario con el error, sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-670</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com, teléfono 3874123456, dirección &quot;Av. Belgrano 1250, Salta&quot;, contraseña &quot;Ferre#2026&quot;), activo, con los roles Empleado y Cajero.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe además el gerente, Ricardo Lovera (DNI 11222333).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir volver con el teléfono &quot;abc&quot;.</td></tr><tr><td>2</td><td>Aceptar con el teléfono &quot;abc&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos devuelven el formulario con &quot;El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.&quot;. Juan Pérez no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1273 — El mensaje en la pantalla sin pantallas y en la de sin acceso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1273)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El mensaje en la pantalla sin pantallas y en la de sin acceso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el mensaje de éxito se muestre en las dos pantallas que antes no mostraban mensajes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-672</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com, teléfono 3874123456, dirección &quot;Av. Belgrano 1250, Salta&quot;, contraseña &quot;Ferre#2026&quot;), activo, con los roles Empleado y Cajero.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe además el gerente, Ricardo Lovera (DNI 11222333). Existe además Carlos Benítez, activo y sin roles, y el rol Vendedor, que no puede ver la pantalla de clientes.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de Carlos Benítez, aceptar la modificación de su teléfono y pedir la pantalla sin pantallas.</td></tr><tr><td>2</td><td>Con la sesión de Juan Pérez con solo el rol Vendedor, aceptar la modificación de su teléfono y pedir la pantalla de clientes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: muestra &quot;Datos de la cuenta modificados con éxito.&quot; arriba del aviso de que no tiene roles. Paso 2: muestra el mismo mensaje arriba del aviso de sin acceso.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1274 — La falla inesperada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1274)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La falla inesperada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si la modificación falla de forma inesperada se informe y se anuncie la falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-671</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com, teléfono 3874123456, dirección &quot;Av. Belgrano 1250, Salta&quot;, contraseña &quot;Ferre#2026&quot;), activo, con los roles Empleado y Cajero. La modificación falla (la base no responde).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe además el gerente, Ricardo Lovera (DNI 11222333).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con los datos de CP-1269 y pedir la pantalla de inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla muestra &quot;No se pudieron modificar los datos de la cuenta.&quot; y se anuncia &quot;Modificación de usuario&quot; como no realizada. Juan Pérez no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1275 — Sin sesión o con la cuenta dada de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1275)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión o con la cuenta dada de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que sin la sesión iniciada, o con la cuenta dada de baja, ningún paso muestre ni modifique nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-45 y CU-43 precondición; D-673</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com, teléfono 3874123456, dirección &quot;Av. Belgrano 1250, Salta&quot;, contraseña &quot;Ferre#2026&quot;), activo, con los roles Empleado y Cajero.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe además el gerente, Ricardo Lovera (DNI 11222333).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión, pedir Mi cuenta, el formulario, Confirmar, volver y Aceptar.</td></tr><tr><td>2</td><td>El gerente da de baja a Juan Pérez; con su sesión, pedir los cinco pasos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos, los cinco pedidos llevan al inicio de sesión. Juan Pérez no cambia y no se anuncia ninguna modificación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1303 — La pestaña de Mi cuenta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1303)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pestaña de Mi cuenta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pestaña Mi cuenta esté abierta al empezar, con su panel y los datos a la vista, y que al tocarla se marque y muestre su panel sin ir al servidor.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-698, D-1300</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com, teléfono 3874123456, dirección &quot;Av. Belgrano 1250, Salta&quot;, contraseña &quot;Ferre#2026&quot;), activo, con los roles Empleado y Cajero.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe además el gerente, Ricardo Lovera (DNI 11222333).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir Mi cuenta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La ventana tiene una pestaña, &quot;Mi cuenta&quot;, marcada como abierta, y su panel, visible, con los datos de la cuenta. Al tocar la pestaña, la función de las pestañas la marca como abierta y muestra su panel, sin ir al servidor.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 13. Los avisos del inicio de sesión

#### CP-1277 — Los avisos del inicio de sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1277)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los avisos del inicio de sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada aviso del inicio de sesión se muestre solo con el valor exacto que pone el sistema en la dirección, que ningún otro valor dé error y que al enviar el formulario no se muestren.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-246, D-598, D-676</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="8" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir /usuarios/login/?sesion_vencida=1.</td></tr><tr><td>2</td><td>Pedir /usuarios/login/?registro=pendiente.</td></tr><tr><td>3</td><td>Pedir /usuarios/login/?sesion_vencida=1&registro=pendiente.</td></tr><tr><td>4</td><td>Pedir /usuarios/login/.</td></tr><tr><td>5</td><td>Pedir /usuarios/login/?sesion_vencida=, /usuarios/login/?sesion_vencida=hola, /usuarios/login/?registro=otro, /usuarios/login/?sesion_vencida=%201 y /usuarios/login/?registro=%20pendiente%20 (con espacios alrededor del valor).</td></tr><tr><td>6</td><td>Pedir /usuarios/login/?sesion_vencida=%00 y /usuarios/login/?sesion_vencida=1&registro=%00 (un carácter nulo).</td></tr><tr><td>7</td><td>Enviar el formulario a /usuarios/login/?sesion_vencida=1&registro=pendiente con ricardo@gama.com y la contraseña &quot;Otra#2026&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: muestra el formulario con &quot;Su sesión venció. Inicie sesión nuevamente.&quot; y sin el mensaje del registro. Paso 2: muestra &quot;Su registro quedó pendiente de confirmación. Le avisaremos por correo cuando el gerente lo apruebe.&quot; y sin el aviso de la sesión vencida. Paso 3: muestra los dos. Pasos 4 y 5: muestra el formulario sin ninguno de los dos (los valores con espacios alrededor, agregados por la mutación 15 de usuarios, aprobado por el autor, 12/11/2026). Paso 6: en los dos pedidos, muestra el formulario sin ninguno de los dos, sin error. Paso 7: muestra &quot;Las credenciales son inválidas.&quot;, sin ninguno de los dos avisos, y no se inicia la sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 14. La confirmación del correo

#### CP-1286 — El correo de confirmación no se puede enviar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1286)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El correo de confirmación no se puede enviar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si el correo de confirmación falla no quede nada guardado y se informe en el formulario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-685</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada. El envío de correos falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la confirmación con los datos de Juan Pérez y presionar Aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Vuelve el formulario con &quot;No se pudo enviar el correo de confirmación. Intente nuevamente.&quot; arriba de los datos, con lo escrito menos las dos contraseñas. No se guarda ningún registro, no existe la cuenta y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1287 — Un registro sin confirmar bloquea el DNI y el correo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1287)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un registro sin confirmar bloquea el DNI y el correo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Registrar informe un registro sin confirmar con el mismo DNI o correo, y que pasada la hora ya no bloquee.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-596, D-681, D-685</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com). Juan Pérez se registró a las 10:00 (sin confirmar).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:30, presionar Registrar con los datos de otra persona y el DNI 30123456.</td></tr><tr><td>2</td><td>A las 10:30, presionar Registrar con los datos de otra persona y el correo juan@gama.com.</td></tr><tr><td>3</td><td>A las 11:01, presionar Registrar con los datos de Juan Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no se abre la ventana; el formulario muestra &quot;Ya existe una cuenta pendiente de confirmación con ese DNI.&quot; debajo del DNI. Paso 2: &quot;Ya existe una cuenta pendiente de confirmación con ese correo.&quot; debajo del correo. Paso 3: se abre la ventana de confirmación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1288 — Abrir el enlace confirma el registro y avisa al gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1288)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Abrir el enlace confirma el registro y avisa al gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el enlace del correo dé de alta la cuenta pendiente, avise al gerente y muestre la página con el mensaje.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 pasos 6 a 8; RF-19; D-598, D-600, D-687</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com). Juan Pérez se registró y recibió el correo de confirmación.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace del correo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: existe la cuenta de Juan Pérez, pendiente, con el rol Empleado, sus datos y la contraseña &quot;Ferre#2026&quot;, y su registro queda confirmado. La página no tiene el menú lateral ni botones y muestra &quot;Su correo fue confirmado.&quot; y, debajo, &quot;Su cuenta quedó pendiente de confirmación del gerente. Le avisaremos por correo cuando la apruebe.&quot;. Se anuncia una vez, solo para el gerente, &quot;Solicitud de registro&quot; con &quot;Juan Pérez (juan@gama.com) solicitó registrarse.&quot;. Sale un correo, solo al gerente, con el asunto y el texto de D-600, sin la contraseña.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1289 — Los enlaces que no valen

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1289)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los enlaces que no valen</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un enlace alterado, vencido o ya usado muestre la página con el aviso, sin dar de alta nada ni avisar a nadie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-682, D-687</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com). Juan Pérez se registró a las 10:00 y recibió el correo de confirmación.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace con el código alterado en un carácter.</td></tr><tr><td>2</td><td>A las 11:01, abrir el enlace.</td></tr><tr><td>3</td><td>María López se registra y abre su enlace; después, abrirlo otra vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los pasos 1 y 2 y en la segunda apertura del paso 3, la página muestra solo &quot;El enlace de confirmación no es válido o venció. Regístrese nuevamente.&quot;, sin botones. No se da de alta la cuenta de Juan, la de María se da de alta una sola vez, y solo se anuncia y sale al gerente lo de la primera apertura de María.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1290 — El enlace con una sesión iniciada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1290)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El enlace con una sesión iniciada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el enlace confirme el registro aunque en el navegador haya una sesión iniciada de otra persona.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-687</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada. En el navegador hay una sesión iniciada del gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com). Juan Pérez se registró y recibió el correo de confirmación.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace del correo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Existe la cuenta pendiente de Juan Pérez; la página muestra &quot;Su correo fue confirmado.&quot; y, debajo, &quot;Su cuenta quedó pendiente de confirmación del gerente. Le avisaremos por correo cuando la apruebe.&quot;; la sesión del gerente sigue iniciada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 15. El ingreso con Google

#### CP-1294 — Los botones del inicio de sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1294)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los botones del inicio de sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón de Google inicie sesión con Google y que el pie ofrezca los dos registros.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-48 paso 1; CU-49 secuencia alternativa 2; D-693</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inicio de sesión.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El botón de Google lleva a iniciar sesión con Google. El pie dice &quot;¿No tenés una cuenta? Registrate o registrate con Google.&quot;, con &quot;Registrate&quot; hacia el registro y &quot;registrate con Google&quot; hacia registrarse con Google.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1295 — La ida a Google

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1295)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ida a Google</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que iniciar sesión y registrarse con Google lleven a la página de Google con un código nuevo guardado en la sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-48 paso 2; D-694</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir iniciar sesión con Google.</td></tr><tr><td>2</td><td>Pedir registrarse con Google.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos, la respuesta lleva a la dirección de la página de Google armada con el código que quedó guardado en la sesión, junto con lo que se quería hacer (entrar o registrarse). Cada pedido guarda un código distinto.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1296 — Iniciar sesión con Google

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1296)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Iniciar sesión con Google</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el inicio de sesión con una cuenta vinculada y los mensajes de las cuentas pendientes, dadas de baja y no vinculadas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-49 secuencia alternativa 2 y excepción 5a; D-586; D-590; D-695</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada. Google responde con la cuenta indicada en cada paso.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com). Existen Juan Pérez, activo, con el rol Empleado y vinculado a la cuenta de Google &quot;google-juan&quot;; María López, pendiente, vinculada a &quot;google-maria&quot;; y Ana Gómez, dada de baja, vinculada a &quot;google-ana&quot;.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar sesión con Google con la cuenta de Juan.</td></tr><tr><td>2</td><td>Con la de María.</td></tr><tr><td>3</td><td>Con la de Ana.</td></tr><tr><td>4</td><td>Con una cuenta de Google que no está vinculada a ninguna cuenta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se inicia la sesión de Juan, lleva al inventario y se anuncia, solo para el gerente, &quot;Inicio de sesión&quot; con &quot;Juan Pérez inició sesión.&quot;. Paso 2: &quot;Su registro todavía no fue aprobado por el gerente.&quot;. Paso 3: &quot;Su cuenta ya no está activa.&quot;. Paso 4: &quot;No hay una cuenta registrada con esa cuenta de Google. Regístrese con Google.&quot;. En los pasos 2 a 4 se vuelve al inicio de sesión con el mensaje y no se inicia la sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1297 — Los errores de la vuelta de Google

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1297)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los errores de la vuelta de Google</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los mensajes de la cancelación, del código que no coincide, del correo no verificado y de Google sin responder.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-48 secuencia alternativa 2 y excepción 3; D-694</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada. Se pidió iniciar sesión con Google (hay un código guardado en la sesión).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="8" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Volver de Google con el aviso de que la persona canceló.</td></tr><tr><td>2</td><td>Volver con otro código.</td></tr><tr><td>3</td><td>Volver sin haber pedido antes ir a Google (sin código en la sesión).</td></tr><tr><td>4</td><td>Volver bien, pero Google dice que el correo no está verificado.</td></tr><tr><td>5</td><td>Volver bien, pero Google no responde.</td></tr><tr><td>6</td><td>Volver sin el código de Google (agregado por la mutación 20 de usuarios, aprobado por el autor, 12/11/2026).</td></tr><tr><td>7</td><td>Volver bien con una cuenta de Google no vinculada y repetir la misma vuelta (agregado por la mutación 20 de usuarios, aprobado por el autor, 12/11/2026).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 4 y 6: se vuelve al inicio de sesión con &quot;No se pudo completar el ingreso con Google.&quot;. Paso 5: con &quot;El ingreso con Google no está disponible en este momento.&quot;. Paso 7: la primera vuelta da &quot;No hay una cuenta registrada con esa cuenta de Google. Regístrese con Google.&quot; y la repetida, &quot;No se pudo completar el ingreso con Google.&quot; (el código de la ida sirve una sola vez). En ninguno se inicia la sesión ni se da de alta nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1298 — La vuelta del registro con Google

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1298)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La vuelta del registro con Google</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los rechazos de una cuenta de Google ya registrada y de un correo con cuenta, y que si no, se muestre el formulario con los datos de Google.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-48 paso 4 y excepción 6; D-696</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com). Existen Juan Pérez, vinculado a &quot;google-juan&quot;, y Carlos Benítez (carlos@gama.com), con contraseña.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrarse con Google con la cuenta &quot;google-juan&quot;.</td></tr><tr><td>2</td><td>Con una cuenta de Google nueva con el correo carlos@gama.com.</td></tr><tr><td>3</td><td>Con la cuenta de Google nueva de María López (maria.lopez@gmail.com).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: lleva al inicio de sesión con &quot;Esa cuenta de Google ya está registrada. Inicie sesión con Google.&quot;. Paso 2: con &quot;Ya existe una cuenta con ese correo. Inicie sesión con su contraseña y vincule Google desde Mi cuenta.&quot;. Paso 3: muestra &quot;Registrarse con Google&quot; con el nombre &quot;María&quot; y el apellido &quot;López&quot; en sus campos, el correo maria.lopez@gmail.com a la vista sin un campo para cambiarlo, los campos del DNI, el teléfono y la dirección, y ningún campo de contraseña.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1299 — Registrar en el registro con Google

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1299)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Registrar en el registro con Google</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los controles de Registrar y la ventana de confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-48 pasos 5 y 6 y excepción 6; D-691; D-696</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada. María López volvió de Google para registrarse.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com). Existe un registro sin confirmar de otra persona con el DNI 31000111.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Registrar con el DNI &quot;30.123.456&quot; y el teléfono vacío.</td></tr><tr><td>2</td><td>Con el DNI 31000111 y los demás datos válidos.</td></tr><tr><td>3</td><td>Con el nombre &quot;María José&quot;, el DNI 35987654, el teléfono 3758456677 y la dirección &quot;Belgrano 1234&quot;.</td></tr><tr><td>4</td><td>Se da de alta otra cuenta con el correo maria.lopez@gmail.com y se presiona Registrar con los datos del paso 3 (agregado por la mutación 20 de usuarios, aprobado por el autor, 12/11/2026).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el formulario muestra el mensaje del formato del DNI y &quot;El teléfono es obligatorio.&quot;, cada uno debajo de su dato. Paso 2: &quot;Ya existe una cuenta pendiente de confirmación con ese DNI.&quot;. Paso 3: se abre la ventana &quot;¿Está seguro de que quiere registrarse con estos datos?&quot; con María José, López, 35987654, 3758456677, Belgrano 1234 y maria.lopez@gmail.com, y los botones Aceptar y Cancelar; su Cancelar solo la cierra. Paso 4: no se abre la ventana y el formulario muestra arriba &quot;Ya existe una cuenta con ese correo. Inicie sesión con su contraseña y vincule Google desde Mi cuenta.&quot;. En ninguno se da de alta la cuenta de María con Google.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1300 — Aceptar da de alta la cuenta y avisa al gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1300)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar da de alta la cuenta y avisa al gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar dé de alta la cuenta pendiente vinculada a Google, avise al gerente y lleve al inicio de sesión con el mensaje, sin que se pueda cambiar el correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-48 pasos 7 a 9; RF-19; D-600; D-691; D-696</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada. María López (&quot;google-maria&quot;, maria.lopez@gmail.com) volvió de Google para registrarse.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com). María López tiene un registro sin confirmar con el correo maria.lopez@gmail.com.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Aceptar con los datos del paso 3 de CP-1299, enviando además el correo &quot;otro@gama.com&quot;.</td></tr><tr><td>2</td><td>Ir a la pantalla a la que lleva.</td></tr><tr><td>3</td><td>Pedir otra vez la pantalla del registro con Google.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: existe la cuenta de María José López, pendiente, con el rol Empleado, el correo maria.lopez@gmail.com (no el enviado), vinculada a &quot;google-maria&quot; y sin contraseña propia; el registro sin confirmar queda &quot;Vencido&quot;. Se anuncia una vez, solo para el gerente, &quot;Solicitud de registro&quot; con &quot;María José López (maria.lopez@gmail.com) solicitó registrarse.&quot;, y sale el correo al gerente de D-600. Paso 2: es el inicio de sesión, con &quot;Su registro quedó pendiente de confirmación. Le avisaremos por correo cuando el gerente lo apruebe.&quot;. Paso 3: lleva a registrarse con Google (los datos de Google ya no están en la sesión).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1301 — Una cuenta de Google no entra con contraseña

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1301)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una cuenta de Google no entra con contraseña</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una cuenta registrada con Google no pueda iniciar sesión con el formulario de correo y contraseña.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-690; D-695</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com). Existe Juan Pérez (juan@gama.com), activo, registrado con Google.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar sesión con juan@gama.com y &quot;Ferre#2026&quot;.</td></tr><tr><td>2</td><td>Iniciar sesión con juan@gama.com y una contraseña vacía.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Las credenciales son inválidas.&quot;. Paso 2: &quot;La contraseña es obligatoria.&quot;. En ninguno se inicia la sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1302 — Sin los datos de Google, Cancelar y con la sesión iniciada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1302)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin los datos de Google, Cancelar y con la sesión iniciada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica adónde llevan los pasos del registro con Google sin los datos de Google, el botón Cancelar de la pantalla y los pedidos con la sesión iniciada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-48 secuencia alternativa 5; D-601; D-696</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin haber vuelto de Google, pedir la pantalla del registro con Google, Registrar y Aceptar.</td></tr><tr><td>2</td><td>Volver de Google para registrarse y presionar el Cancelar de la pantalla; después, pedir la pantalla del registro con Google.</td></tr><tr><td>3</td><td>Con la sesión iniciada de un usuario activo con el rol Empleado, pedir iniciar sesión con Google, registrarse con Google, la vuelta, la pantalla del registro con Google, Registrar y Aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los tres llevan a registrarse con Google. Paso 2: el Cancelar lleva al inicio de sesión, y después la pantalla lleva a registrarse con Google (los datos se descartaron). Paso 3: todos llevan al inventario. En ninguno se da de alta una cuenta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 16. Reactivar un usuario

#### CP-1352 — El botón Reactivar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1352)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón Reactivar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un usuario inactivo tenga el botón Reactivar, con su estilo, y que el gerente, los activos y los pendientes no lo tengan.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-128 paso 1; D-747, D-750</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente y la contraseña &quot;Ferre#2026&quot;). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López (DNI 32456789, ana.lopez@gama.com, contraseña &quot;Ana#Clave99&quot;), dada de baja, con el rol Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de usuarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En la fila de Ana López está el botón &quot;Reactivar&quot; (clase `btn-reactivar`), que pide su reactivación. Ricardo Lovera, Juan Pérez y María Gómez no lo tienen.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1353 — La confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1353)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la pregunta, el aviso, el campo de la contraseña y los botones, sin reactivar nada todavía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-128 pasos 2 y 3; CO-138; DSD CO-138; D-750</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente y la contraseña &quot;Ferre#2026&quot;). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López (DNI 32456789, ana.lopez@gama.com, contraseña &quot;Ana#Clave99&quot;), dada de baja, con el rol Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la reactivación de Ana López.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Muestra &quot;¿Está seguro de que quiere reactivar a Ana López (32.456.789)?&quot;, &quot;El usuario volverá a tener acceso al sistema con sus roles.&quot;, el campo de la contraseña, Aceptar (que envía a la reactivación de Ana López) y Cancelar (que solo cierra la ventana). Ana López sigue dada de baja; no se envía ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1354 — La contraseña incorrecta o vacía

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1354)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La contraseña incorrecta o vacía</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que con la contraseña incorrecta o sin contraseña vuelva la confirmación con el error, sin reactivar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-661, D-750</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente y la contraseña &quot;Ferre#2026&quot;). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López (DNI 32456789, ana.lopez@gama.com, contraseña &quot;Ana#Clave99&quot;), dada de baja, con el rol Empleado.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con la contraseña &quot;Otra#2026&quot;.</td></tr><tr><td>2</td><td>Aceptar sin contraseña.</td></tr><tr><td>3</td><td>Aceptar con la contraseña de Ana López.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 3: vuelve la confirmación con &quot;La contraseña es incorrecta.&quot;. Paso 2: con &quot;La contraseña es obligatoria.&quot;. En los tres, Ana López sigue dada de baja, no se envía ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1355 — Aceptar reactiva la cuenta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1355)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar reactiva la cuenta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que con la contraseña correcta se reactive la cuenta con sus datos y sus roles, se envíe el correo, se recargue la pantalla con el mensaje y se anuncie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-128 pasos 4 y 5; CO-139; DSD CO-139; D-750</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente y la contraseña &quot;Ferre#2026&quot;). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López (DNI 32456789, ana.lopez@gama.com, contraseña &quot;Ana#Clave99&quot;), dada de baja, con el rol Empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con la contraseña &quot;Ferre#2026&quot;.</td></tr><tr><td>2</td><td>Pedir la pantalla de usuarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Ana López está activa, con sus datos y su rol Empleado; la respuesta pide recargar la pantalla; se envía a ana.lopez@gama.com el correo &quot;Reactivación de tu cuenta en Gama&quot; con el cuerpo &quot;Hola Ana: / / Tu cuenta en el sistema fue reactivada: ya podés volver a ingresar al sistema. / / -Gama&quot;; se anuncia &quot;Reactivación de usuario&quot; con &quot;Ana López&quot;. Paso 2: muestra &quot;Usuario &quot;Ana López&quot; reactivado con éxito.&quot;, Ana López como &quot;Activo&quot; y, en su fila, los botones de modificar roles y de dar de baja, sin el de reactivar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1356 — La cuenta reactivada vuelve a entrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1356)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La cuenta reactivada vuelve a entrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el usuario reactivado pueda volver a iniciar sesión con su correo y su contraseña.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-128 postcondición; D-750</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente y la contraseña &quot;Ferre#2026&quot;). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López (DNI 32456789, ana.lopez@gama.com, contraseña &quot;Ana#Clave99&quot;), dada de baja, con el rol Empleado.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ana López intenta iniciar sesión con su correo y su contraseña.</td></tr><tr><td>2</td><td>El gerente reactiva a Ana López.</td></tr><tr><td>3</td><td>Ana López vuelve a intentarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Su cuenta ya no está activa.&quot; y no se inicia la sesión. Paso 3: se inicia la sesión y se la lleva a la primera pantalla que su rol puede ver.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1357 — El correo que no sale

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1357)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El correo que no sale</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si el correo no se puede enviar la reactivación quede hecha y la pantalla lo avise.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-128 secuencia alternativa 4; D-750</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente y la contraseña &quot;Ferre#2026&quot;). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria. El envío de correos falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López (DNI 32456789, ana.lopez@gama.com, contraseña &quot;Ana#Clave99&quot;), dada de baja, con el rol Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con la contraseña correcta y pedir la pantalla de usuarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Ana López está activa; la pantalla muestra &quot;Usuario &quot;Ana López&quot; reactivado con éxito.&quot; y &quot;No se pudo enviar el correo al usuario: debe ser notificado por otro medio.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1358 — La falla inesperada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1358)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La falla inesperada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que si la reactivación falla de forma inesperada se informe, se anuncie la falla y no se envíe el correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-750</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente y la contraseña &quot;Ferre#2026&quot;). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria. Guardar en la base falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López (DNI 32456789, ana.lopez@gama.com, contraseña &quot;Ana#Clave99&quot;), dada de baja, con el rol Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar con la contraseña correcta y pedir la pantalla de usuarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla muestra &quot;No se pudo reactivar al usuario.&quot; y se anuncia &quot;Reactivación de usuario&quot; como no realizada. Ana López sigue dada de baja y no se envía ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1359 — Los usuarios que no se reactivan

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1359)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los usuarios que no se reactivan</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un usuario activo, uno pendiente, uno que no existe y uno reactivado mientras tanto no se reactiven, en ninguno de los dos pasos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-138 precondición; DSD CO-138; D-750</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente y la contraseña &quot;Ferre#2026&quot;). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López (DNI 32456789, ana.lopez@gama.com, contraseña &quot;Ana#Clave99&quot;), dada de baja, con el rol Empleado.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la reactivación de Juan Pérez y aceptarla con la contraseña correcta.</td></tr><tr><td>2</td><td>Lo mismo con María Gómez.</td></tr><tr><td>3</td><td>Lo mismo con un usuario que no existe.</td></tr><tr><td>4</td><td>Pedir la reactivación de Ana López; antes de aceptar, Ana López se reactiva; aceptar con la contraseña correcta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1, 2 y 4: &quot;El usuario no está dado de baja.&quot;. Paso 3: &quot;El usuario no existe.&quot;. En ninguno se envía un correo ni se anuncia nada por el pedido rechazado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1360 — Solo el gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1360)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo el gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que alguien que no es el gerente no pueda reactivar a un usuario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-128 precondición; D-609, D-750</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Carlos Benítez, activo, con el rol Empleado, que no es el gerente. Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Usuarios: Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado; María Gómez, pendiente; y Ana López (DNI 32456789, ana.lopez@gama.com, contraseña &quot;Ana#Clave99&quot;), dada de baja, con el rol Empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la reactivación de Ana López.</td></tr><tr><td>2</td><td>Aceptarla con la contraseña de Carlos Benítez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos informan &quot;No tiene acceso a los usuarios.&quot;. Ana López sigue dada de baja; no se envía ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 17. Vincular la cuenta de Google

#### CP-1365 — El enlace en Mi cuenta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1365)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El enlace en Mi cuenta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Mi cuenta ofrezca vincular la cuenta de Google solo si no está vinculada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-129 paso 1 y precondición; D-698, D-754</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado y sin cuenta de Google vinculada. Google está simulado: su página no se visita y, a la vuelta, devuelve la cuenta &quot;google-juan&quot; con el correo juan.personal@gmail.com, verificado. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen Laura Díaz (laura@gama.com), activa, vinculada a la cuenta de Google &quot;google-laura&quot;, y María Gómez (maria@gama.com), activa, sin cuenta de Google.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir Mi cuenta con la sesión de Juan Pérez.</td></tr><tr><td>2</td><td>Lo mismo, con la sesión de Laura Díaz.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Vincular cuenta de Google&quot; es un enlace a la ida a Google. Paso 2: dice &quot;Cuenta de Google vinculada&quot;, sin enlace a la ida.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1366 — La ida a Google

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1366)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ida a Google</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ida guarde el código y la acción en la sesión y lleve a la página de Google.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-129 paso 2; CO-140; D-694, D-754</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado y sin cuenta de Google vinculada. Google está simulado: su página no se visita y, a la vuelta, devuelve la cuenta &quot;google-juan&quot; con el correo juan.personal@gmail.com, verificado. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen Laura Díaz (laura@gama.com), activa, vinculada a la cuenta de Google &quot;google-laura&quot;, y María Gómez (maria@gama.com), activa, sin cuenta de Google.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ida a Google.</td></tr><tr><td>2</td><td>Pedirla sin la sesión iniciada.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta lleva a la página de Google, con el código `state` que quedó en la sesión y la dirección de vuelta de siempre; en la sesión queda la acción &quot;vincular&quot;. Paso 2: lleva al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1367 — La vuelta muestra la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1367)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La vuelta muestra la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, a la vuelta de Google, se muestre la página que pregunta si quiere vincular la cuenta, sin vincular nada todavía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-129 pasos 3 y 4; CO-141; D-754</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado y sin cuenta de Google vinculada. Google está simulado: su página no se visita y, a la vuelta, devuelve la cuenta &quot;google-juan&quot; con el correo juan.personal@gmail.com, verificado. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen Laura Díaz (laura@gama.com), activa, vinculada a la cuenta de Google &quot;google-laura&quot;, y María Gómez (maria@gama.com), activa, sin cuenta de Google.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ir a Google y volver.</td></tr><tr><td>2</td><td>Pedir la página a la que lleva la vuelta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la vuelta lleva a la página &quot;Vincular cuenta de Google&quot;. Paso 2: muestra ¿Está seguro de que quiere vincular la cuenta de Google juan.personal@gmail.com a su cuenta?, con Aceptar y Cancelar. Juan Pérez sigue sin cuenta de Google y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1368 — Aceptar vincula la cuenta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1368)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar vincula la cuenta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar vincule la cuenta, anuncie la operación, lleve a la primera pantalla con el mensaje, y que después se pueda iniciar sesión con Google.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-129 pasos 5 a 7 y postcondición; CO-142; DSD CO-142; D-754</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado y sin cuenta de Google vinculada. Google está simulado: su página no se visita y, a la vuelta, devuelve la cuenta &quot;google-juan&quot; con el correo juan.personal@gmail.com, verificado. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen Laura Díaz (laura@gama.com), activa, vinculada a la cuenta de Google &quot;google-laura&quot;, y María Gómez (maria@gama.com), activa, sin cuenta de Google.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ir a Google, volver y Aceptar.</td></tr><tr><td>2</td><td>Pedir Mi cuenta.</td></tr><tr><td>3</td><td>Volver a pedir la página &quot;Vincular cuenta de Google&quot;.</td></tr><tr><td>4</td><td>Cerrar la sesión e iniciarla con Google (que devuelve &quot;google-juan&quot;).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Juan Pérez queda vinculado a &quot;google-juan&quot;, con su correo juan@gama.com sin cambios; se anuncia &quot;Vinculación con Google&quot; con &quot;Juan Pérez&quot;; la respuesta lleva a la primera pantalla, que muestra Su cuenta de Google se vinculó con éxito. Paso 2: dice &quot;Cuenta de Google vinculada&quot;. Paso 3: lleva a la primera pantalla (Aceptar borró los datos de Google de la sesión). Paso 4: se inicia la sesión de Juan Pérez.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1369 — Cancelar no vincula

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1369)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar no vincula</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Cancelar no vincule nada y lleve a la primera pantalla, y que después la página ya no tenga los datos de Google.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-129 secuencia alternativa 5; D-754</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado y sin cuenta de Google vinculada. Google está simulado: su página no se visita y, a la vuelta, devuelve la cuenta &quot;google-juan&quot; con el correo juan.personal@gmail.com, verificado. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen Laura Díaz (laura@gama.com), activa, vinculada a la cuenta de Google &quot;google-laura&quot;, y María Gómez (maria@gama.com), activa, sin cuenta de Google.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ir a Google, volver y Cancelar.</td></tr><tr><td>2</td><td>Pedir la página &quot;Vincular cuenta de Google&quot; y enviar Aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta lleva a la primera pantalla; Juan Pérez sigue sin cuenta de Google y no se anuncia nada. Paso 2: los dos llevan a la primera pantalla, sin vincular nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1370 — Los rechazos a la vuelta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1370)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los rechazos a la vuelta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, a la vuelta de Google, se informen la cuenta ya vinculada, la cuenta de Google de otra cuenta y el correo de otra cuenta, sin mostrar la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-140 y CO-141 precondiciones; D-753, D-755</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado y sin cuenta de Google vinculada. Google está simulado: su página no se visita y, a la vuelta, devuelve la cuenta &quot;google-juan&quot; con el correo juan.personal@gmail.com, verificado. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen Laura Díaz (laura@gama.com), activa, vinculada a la cuenta de Google &quot;google-laura&quot;, y María Gómez (maria@gama.com), activa, sin cuenta de Google.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de Laura Díaz, ir a Google y volver.</td></tr><tr><td>2</td><td>Con la de Juan Pérez, ir a Google y volver con la cuenta &quot;google-laura&quot;.</td></tr><tr><td>3</td><td>Con la de Juan Pérez, ir a Google y volver con la cuenta &quot;google-juan&quot; y el correo maria@gama.com.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada vuelta lleva a la primera pantalla, que muestra: paso 1, Su cuenta ya está vinculada a una cuenta de Google.; paso 2, Esa cuenta de Google ya está vinculada a otra cuenta.; paso 3, El correo de esa cuenta de Google pertenece a otra cuenta del sistema. No se vincula nada ni se anuncia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1371 — Lo que cambia antes de aceptar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1371)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que cambia antes de aceptar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar vuelva a controlar todo: si mientras tanto otra cuenta tomó esa cuenta de Google, se informa sin vincular.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-753, D-755</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado y sin cuenta de Google vinculada. Google está simulado: su página no se visita y, a la vuelta, devuelve la cuenta &quot;google-juan&quot; con el correo juan.personal@gmail.com, verificado. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen Laura Díaz (laura@gama.com), activa, vinculada a la cuenta de Google &quot;google-laura&quot;, y María Gómez (maria@gama.com), activa, sin cuenta de Google.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ir a Google y volver; antes de aceptar, &quot;google-juan&quot; se vincula a María Gómez; Aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La respuesta lleva a la primera pantalla, que muestra Esa cuenta de Google ya está vinculada a otra cuenta. Juan Pérez sigue sin cuenta de Google y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1372 — Google no autentica

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1372)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Google no autentica</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la vuelta no es válida o Google no verificó el correo, se informe que no se pudo completar la vinculación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-129 excepción 3a; D-755</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado y sin cuenta de Google vinculada. Google está simulado: su página no se visita y, a la vuelta, devuelve la cuenta &quot;google-juan&quot; con el correo juan.personal@gmail.com, verificado. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen Laura Díaz (laura@gama.com), activa, vinculada a la cuenta de Google &quot;google-laura&quot;, y María Gómez (maria@gama.com), activa, sin cuenta de Google.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Volver de Google con un `state` distinto del guardado.</td></tr><tr><td>2</td><td>Volver sin el código.</td></tr><tr><td>3</td><td>Volver con el error &quot;access_denied&quot; (la persona canceló en Google).</td></tr><tr><td>4</td><td>Volver con el correo sin verificar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso, la vuelta lleva a la primera pantalla, que muestra No se pudo completar la vinculación con Google. No se vincula nada ni se anuncia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1373 — Google no responde

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1373)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Google no responde</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si Google no responde, se informe que la vinculación no está disponible.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-129 excepción 3b; D-755</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado y sin cuenta de Google vinculada. Google está simulado: su página no se visita y, a la vuelta, devuelve la cuenta &quot;google-juan&quot; con el correo juan.personal@gmail.com, verificado. Hay un oyente de prueba en el anuncio de operaciones. El pedido de los datos a Google falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen Laura Díaz (laura@gama.com), activa, vinculada a la cuenta de Google &quot;google-laura&quot;, y María Gómez (maria@gama.com), activa, sin cuenta de Google.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ir a Google y volver.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La vuelta lleva a la primera pantalla, que muestra La vinculación con Google no está disponible en este momento. No se vincula nada ni se anuncia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1374 — Sin la sesión iniciada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1374)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin la sesión iniciada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que sin la sesión iniciada la vinculación no avance.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-129 precondición; D-754</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay ninguna sesión iniciada. Google está simulado: su página no se visita y, a la vuelta, devuelve la cuenta &quot;google-juan&quot; con el correo juan.personal@gmail.com, verificado. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado y sin cuenta de Google vinculada. Existen Laura Díaz (laura@gama.com), activa, vinculada a la cuenta de Google &quot;google-laura&quot;, y María Gómez (maria@gama.com), activa, sin cuenta de Google.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Volver de Google con la acción &quot;vincular&quot; guardada en la sesión (por ejemplo, porque la sesión se cerró en el medio).</td></tr><tr><td>2</td><td>Pedir la página &quot;Vincular cuenta de Google&quot; y enviar Aceptar y Cancelar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En todos los casos se lleva al inicio de sesión; no se vincula nada ni se anuncia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1375 — Falla inesperada al aceptar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1375)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al aceptar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la vinculación falla de forma inesperada al aceptar, no se vincule nada, se informe y se anuncie la falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-755</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con Juan Pérez (DNI 30123456, juan@gama.com), activo, con el rol Empleado y sin cuenta de Google vinculada. Google está simulado y devuelve la cuenta &quot;google-juan&quot; con el correo juan.personal@gmail.com, verificado. Hay un oyente de prueba en el anuncio de operaciones. Guardar en la base falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ir a Google, volver y Aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La respuesta lleva a la primera pantalla, que muestra No se pudo vincular la cuenta de Google. Se anuncia &quot;Vinculación con Google&quot; como no realizada. Juan Pérez sigue sin cuenta de Google.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 18. El recorrido completo del registro con Google

#### CP-1628 — Del registro con Google al inicio de sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1628)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Del registro con Google al inicio de sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las etapas encajen: una persona que se registra con Google queda pendiente, el gerente la autoriza y después inicia sesión con Google.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo: vistas, formularios, plantillas, modelos y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-48, CU-42, CU-49 secuencia alternativa 2; RF-18, RF-19; D-905</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El gerente tiene su sesión iniciada en otro navegador. La persona no tiene sesión. Google está simulado y devuelve la cuenta &quot;google-maria&quot; (maria.lopez@gmail.com, verificado).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>La persona elige registrarse con Google, vuelve de Google, completa sus datos (María José López, DNI 35987654) y acepta la confirmación.</td></tr><tr><td>2</td><td>La persona intenta iniciar sesión con Google.</td></tr><tr><td>3</td><td>El gerente abre la pantalla de usuarios, presiona &quot;Confirmar registro&quot; en la solicitud y acepta.</td></tr><tr><td>4</td><td>La persona inicia sesión con Google y pide la pantalla a la que la lleva.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la cuenta queda pendiente, vinculada a &quot;google-maria&quot;, y sale un correo al gerente. Paso 2: no se inicia la sesión. Paso 3: la pantalla de usuarios tiene el botón de la solicitud; la cuenta queda activa y sale un correo a maria.lopez@gmail.com. Paso 4: se inicia la sesión de esa cuenta y su primera pantalla se muestra.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 19. Caja blanca de las operaciones (D-924)

#### CP-1652 — Al guardar el registro, otra persona registró el mismo DNI

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1652)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al guardar el registro, otra persona registró el mismo DNI</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el registro rechaza los datos que el formulario aceptó (otra persona registró el mismo DNI en ese instante), vuelva el formulario con el error en el DNI, sin guardar el registro ni enviar el correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja blanca (camino 20 del registro)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 paso 5 y excepción 5; D-598, D-681, D-685, D-924</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada. Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com). Datos del registro de Juan Pérez: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot;, correo &quot;juan@gama.com&quot; y contraseña &quot;Ferre#2026&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Registrar con los datos de Juan Pérez.</td></tr><tr><td>2</td><td>Presionar Aceptar, mientras otra persona (Ana Gómez, ana.gomez@gmail.com) registra el DNI 30123456 entre el control del formulario y el guardado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se abre la ventana de confirmación. Paso 2: no se lleva al inicio de sesión; vuelve el formulario con &quot;Ya existe una cuenta pendiente de confirmación con ese DNI.&quot;. El único registro sin confirmar es el de Ana Gómez: el de Juan Pérez no se guarda, no sale ningún correo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1655 — Aceptar el registro con Google con datos que ya no valen

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1655)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aceptar el registro con Google con datos que ya no valen</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que Aceptar vuelva a controlar los datos: si después de Registrar otra cuenta tomó el DNI, se informa en el formulario y no se da de alta nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja blanca (camino 24 del registro con Google)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-48 pasos 6 y 7 y excepción 6; D-696, D-924</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada. María López volvió de Google para registrarse. Google está simulado y devuelve la cuenta &quot;google-maria&quot; (maria.lopez@gmail.com, verificado). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com). Datos del formulario: nombre &quot;María José&quot;, apellido &quot;López&quot;, DNI 35987654, teléfono 3758456677 y dirección &quot;Belgrano 1234&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Registrar con los datos del formulario.</td></tr><tr><td>2</td><td>Se da de alta otra cuenta con el DNI 35987654; presionar Aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se abre la ventana de confirmación. Paso 2: no se lleva al inicio de sesión; vuelve la pantalla del registro con Google con &quot;Ya existe una cuenta con ese DNI.&quot;. No se da de alta la cuenta de María con Google, no se anuncia la solicitud y no sale ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1656 — Al dar de alta la cuenta, esa cuenta de Google ya quedó registrada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1656)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al dar de alta la cuenta, esa cuenta de Google ya quedó registrada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el registro con Google rechaza los datos que el formulario aceptó (la misma cuenta de Google quedó registrada en ese instante), se informe arriba de los datos, sin dar de alta otra cuenta ni avisar al gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla, modelo, correo y anuncios), caja blanca (camino 25 del registro con Google)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-48 paso 7 y excepción 6; D-691, D-696, D-924</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay sesión iniciada. María López volvió de Google para registrarse. Google está simulado y devuelve la cuenta &quot;google-maria&quot; (maria.lopez@gmail.com, verificado). Hay un oyente de prueba en el anuncio de operaciones; los correos enviados quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el usuario gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com). Datos del formulario: nombre &quot;María José&quot;, apellido &quot;López&quot;, DNI 35987654, teléfono 3758456677 y dirección &quot;Belgrano 1234&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Registrar con los datos del formulario.</td></tr><tr><td>2</td><td>Presionar Aceptar, mientras la misma cuenta de Google (google-maria, con el DNI 36000111) queda registrada entre el control del formulario y el alta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se abre la ventana de confirmación. Paso 2: no se lleva al inicio de sesión; vuelve la pantalla con &quot;Esa cuenta de Google ya está registrada. Inicie sesión con Google.&quot; arriba de los datos. La única cuenta vinculada a google-maria es la del DNI 36000111; no se anuncia la solicitud y no sale ningún correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 20. Recorrido completo de los casos de uso (D-948)

#### CP-1701 — Recorrido completo de la confirmación de un registro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1701)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de la confirmación de un registro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la confirmación de un registro de principio a fin: el gerente la pide desde la pantalla de usuarios, revisa los datos y acepta; la cuenta queda activa, se envía el correo y la persona puede iniciar sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-42; RF-18, RF-19; D-643 a D-649, D-948</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El gerente tiene una sesión iniciada. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria. La persona registrada no tiene sesión.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales, el gerente &quot;Lovera, Ricardo&quot; y la cuenta pendiente de María Gómez (DNI 35987654, maria.gomez@correo.com, teléfono 3758456677, Belgrano 1234), que se registró con su correo y la contraseña Ferre#2026 y confirmó su correo; tiene el rol Empleado.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la pantalla de usuarios, tocar &quot;Confirmar registro&quot; en María Gómez.</td></tr><tr><td>2</td><td>Tocar &quot;Aceptar&quot;.</td></tr><tr><td>3</td><td>María Gómez inicia sesión con su correo y su contraseña.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana muestra los datos personales de María Gómez y pregunta si confirma el registro. Paso 2: la cuenta queda &quot;Activo&quot; con el rol Empleado (D-645); sale un correo a maria.gomez@correo.com; la pantalla se recarga con el mensaje de éxito y María Gómez figura activa; se anuncia &quot;Alta de usuario&quot;, realizada. Paso 3: se inicia su sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1702 — Recorrido completo del registro con Google

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1702)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo del registro con Google</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el registro con Google de principio a fin: la ida y la vuelta de Google, el formulario con los datos de Google, la confirmación, la cuenta pendiente vinculada a Google y el aviso al gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-48; RF-18, RF-19; D-562, D-690, D-691, D-693 a D-697, D-948</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La persona no tiene sesión. Google está simulado y devuelve la cuenta &quot;google-maria&quot; (María López, maria.lopez@gmail.com, verificado). Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles y permisos iniciales y el gerente &quot;Lovera, Ricardo&quot; (ricardo@gama.com).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En el inicio de sesión, elegir registrarse con Google; Google autoriza y vuelve al sistema.</td></tr><tr><td>2</td><td>Corregir el nombre a &quot;María José&quot;, completar el DNI 35987654, el teléfono 3758456677 y la dirección Belgrano 1234, y tocar &quot;Aceptar&quot;.</td></tr><tr><td>3</td><td>Tocar &quot;Aceptar&quot; en la confirmación.</td></tr><tr><td>4</td><td>Intentar iniciar sesión con Google.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se abre el formulario con el nombre y el apellido de Google, que se pueden corregir; el correo se muestra y no se puede cambiar; pide el DNI, el teléfono y la dirección, sin contraseña. Paso 2: la confirmación muestra los datos. Paso 3: la cuenta queda &quot;Pendiente&quot; (D-691), vinculada a &quot;google-maria&quot;, sin contraseña propia (D-690) y con el rol Empleado; vuelve al inicio de sesión con el aviso de que el registro quedó pendiente; sale un correo al gerente y se le anuncia la &quot;Solicitud de registro&quot; solo a él. Paso 4: no se inicia la sesión hasta que el gerente confirme el registro.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 21. El filtro de estado con botones (D-1007)

#### CP-1870 — Los botones del filtro de estado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1870)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los botones del filtro de estado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el estado se elija con botones de opción, debajo de la fila de la búsqueda, y que esté &quot;Limpiar filtros&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1007; respuesta 561</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente, Ricardo Lovera (DNI 11222333, activo, con el rol de gerente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen además María Gómez (DNI 35987654), pendiente, y Ana López (DNI 28111222), dada de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Entrar a la pantalla de usuarios.</td></tr><tr><td>2</td><td>Entrar con el estado Pendiente en la dirección.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no hay un desplegable del estado; la fila de la búsqueda tiene &quot;Buscar&quot;, &quot;Buscar por&quot; (Nombre o DNI) y &quot;Limpiar filtros&quot;; debajo, los botones de opción &quot;Todos&quot; (marcado), &quot;Pendientes&quot;, &quot;Activos&quot; e &quot;Inactivos&quot;, en ese orden. Paso 2: &quot;Pendientes&quot; está marcado y se ve solo María Gómez.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 22. El rendimiento del alta (D-1297)

#### CP-2269 — La confirmación de un registro en menos de 5 segundos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2269)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación de un registro en menos de 5 segundos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con la base cargada, la confirmación de un registro responda en menos de 5 segundos (RNF-12).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Rendimiento (integración: vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-12; CU-42; D-1297 (en docs/general/pruebas/PRUEBAS_general.md)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El volumen de D-1297, cargado con las operaciones del sistema antes de medir: 1000 productos empaquetados (REN0001 a REN1000, &quot;Caja de tornillos 6x40 n.º 1&quot; a &quot;n.º 1000&quot;, precio de compra 100,00 más su número, stock 1000), 500 ventas en los dos meses terminados, 200 clientes, 100 proveedores (Distribuidora Pérez S.R.L., ventas@perez.com.ar, con un catálogo de los 1000 productos a 90,00), 1000 logs (el alta de cada producto) y 100 usuarios activos (la gerente Gabriela Gómez y 99 empleados), más la cuenta pendiente de María Gómez. Una sesión de la gerente. Los correos quedan en memoria; las tareas se ejecutan en el momento; los archivos van a una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La cuenta pendiente de María Gómez (maria.gomez@correo.com).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar &quot;Aceptar&quot; y medir el tiempo hasta la respuesta, con lo que dispara (correos, anuncios y tareas).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: menos de 5 segundos. La cuenta de María queda activa, le llega el correo de la confirmación y la pantalla se recarga.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

### 4.1 Casos en orden numérico

| CP | Título | Sección |
|---|---|---|
| CP-1141 | Iniciar sesión | 1 |
| CP-1142 | Datos obligatorios | 1 |
| CP-1143 | Credenciales inválidas | 1 |
| CP-1144 | Una cuenta pendiente o dada de baja | 1 |
| CP-1146 | La primera pantalla que puede ver | 1 |
| CP-1147 | Con la sesión iniciada, el inicio de sesión lleva a su pantalla | 1 |
| CP-1148 | Un usuario sin roles | 2 |
| CP-1149 | Un usuario con roles sin pantallas | 2 |
| CP-1150 | La pantalla sin pantallas, pedida por otros | 2 |
| CP-1151 | Cinco intentos fallidos bloquean el dispositivo | 3 |
| CP-1152 | El fin del bloqueo | 3 |
| CP-1153 | Iniciar sesión vuelve a cero los intentos | 3 |
| CP-1154 | Lo que no cuenta como intento fallido | 3 |
| CP-1161 | Los fallos de cada dispositivo se cuentan aparte | 3 |
| CP-1162 | Los fallos se cuentan seguidos, sin importar el tiempo | 3 |
| CP-1155 | La confirmación del cierre | 4 |
| CP-1156 | Cerrar la sesión | 4 |
| CP-1157 | El cierre solo por POST | 4 |
| CP-1158 | El aviso de la sesión vencida | 5 |
| CP-1160 | Sin guardar en el navegador | 6 |
| CP-1163 | La pantalla del registro | 7 |
| CP-1164 | Registrar con datos válidos abre la confirmación | 7 |
| CP-1165 | Datos obligatorios | 7 |
| CP-1166 | Datos inválidos | 7 |
| CP-1167 | La contraseña y su confirmación | 7 |
| CP-1168 | DNI y correo repetidos | 7 |
| CP-1169 | Aceptar guarda el registro y envía el correo de confirmación | 7 |
| CP-1170 | Aceptar vuelve a controlar los datos | 7 |
| CP-1278 | La contraseña no vuelve en la confirmación | 7 |
| CP-1171 | El correo al gerente no se puede enviar | 7 |
| CP-1172 | El correo al gerente sale después de confirmar | 7 |
| CP-1173 | Cancelar | 7 |
| CP-1174 | Con la sesión iniciada | 7 |
| CP-1175 | La cuenta espera la confirmación del correo y la aprobación | 7 |
| CP-1176 | Sin sesión se pide iniciar sesión | 8 |
| CP-1177 | Solo el gerente entra | 8 |
| CP-1178 | El botón Usuarios del menú | 8 |
| CP-1179 | Pestañas y título | 8 |
| CP-1180 | Todos los usuarios, por apellido y nombre | 8 |
| CP-1181 | Los datos de cada usuario | 8 |
| CP-1182 | Paginación y total | 8 |
| CP-1184 | Buscar por nombre | 8 |
| CP-1185 | Buscar por DNI | 8 |
| CP-1186 | Filtrar por estado | 8 |
| CP-1187 | Búsqueda sin botón | 8 |
| CP-1188 | Búsqueda con datos alterados | 8 |
| CP-1190 | Ver los roles del usuario | 8 |
| CP-1233 | Los botones de un usuario pendiente | 9 |
| CP-1234 | La confirmación del alta | 9 |
| CP-1235 | La confirmación del rechazo | 9 |
| CP-1236 | Aceptar confirma el registro | 9 |
| CP-1237 | Aceptar rechaza el registro | 9 |
| CP-1238 | El correo que no sale | 9 |
| CP-1239 | La falla inesperada | 9 |
| CP-1240 | Los registros que no se pueden confirmar ni rechazar | 9 |
| CP-1241 | Solo el gerente | 9 |
| CP-1242 | El botón Modificar roles | 10 |
| CP-1243 | La ventana | 10 |
| CP-1244 | La búsqueda | 10 |
| CP-1245 | Marcar y desmarcar | 10 |
| CP-1246 | Lo seleccionado fuera de la búsqueda | 10 |
| CP-1247 | La confirmación | 10 |
| CP-1248 | Aceptar modifica los roles | 10 |
| CP-1249 | Quitar todos los roles | 10 |
| CP-1250 | Los roles que no se pueden asignar | 10 |
| CP-1251 | La falla inesperada | 10 |
| CP-1252 | Los usuarios cuyos roles no se modifican | 10 |
| CP-1253 | Solo el gerente | 10 |
| CP-1254 | El botón Dar de baja usuario | 11 |
| CP-1255 | La confirmación | 11 |
| CP-1256 | La contraseña incorrecta o vacía | 11 |
| CP-1257 | Aceptar da de baja la cuenta | 11 |
| CP-1258 | Se cierra la sesión del usuario | 11 |
| CP-1259 | El correo que no sale | 11 |
| CP-1260 | La falla inesperada | 11 |
| CP-1261 | No darse de baja a sí mismo | 11 |
| CP-1262 | Los usuarios que no se dan de baja | 11 |
| CP-1263 | Solo el gerente | 11 |
| CP-1264 | El botón Mi cuenta | 12 |
| CP-1265 | La consulta | 12 |
| CP-1267 | El formulario | 12 |
| CP-1268 | Los datos inválidos | 12 |
| CP-1269 | La confirmación | 12 |
| CP-1270 | Aceptar modifica los datos | 12 |
| CP-1271 | Los datos que no se modifican | 12 |
| CP-1272 | Los datos alterados en el camino | 12 |
| CP-1273 | El mensaje en la pantalla sin pantallas y en la de sin acceso | 12 |
| CP-1274 | La falla inesperada | 12 |
| CP-1275 | Sin sesión o con la cuenta dada de baja | 12 |
| CP-1303 | Las pestañas de Mi cuenta | 12 |
| CP-1277 | Los avisos del inicio de sesión | 13 |
| CP-1286 | El correo de confirmación no se puede enviar | 14 |
| CP-1287 | Un registro sin confirmar bloquea el DNI y el correo | 14 |
| CP-1288 | Abrir el enlace confirma el registro y avisa al gerente | 14 |
| CP-1289 | Los enlaces que no valen | 14 |
| CP-1290 | El enlace con una sesión iniciada | 14 |
| CP-1294 | Los botones del inicio de sesión | 15 |
| CP-1295 | La ida a Google | 15 |
| CP-1296 | Iniciar sesión con Google | 15 |
| CP-1297 | Los errores de la vuelta de Google | 15 |
| CP-1298 | La vuelta del registro con Google | 15 |
| CP-1299 | Registrar en el registro con Google | 15 |
| CP-1300 | Aceptar da de alta la cuenta y avisa al gerente | 15 |
| CP-1301 | Una cuenta de Google no entra con contraseña | 15 |
| CP-1302 | Sin los datos de Google, Cancelar y con la sesión iniciada | 15 |
| CP-1352 | El botón Reactivar | 16 |
| CP-1353 | La confirmación | 16 |
| CP-1354 | La contraseña incorrecta o vacía | 16 |
| CP-1355 | Aceptar reactiva la cuenta | 16 |
| CP-1356 | La cuenta reactivada vuelve a entrar | 16 |
| CP-1357 | El correo que no sale | 16 |
| CP-1358 | La falla inesperada | 16 |
| CP-1359 | Los usuarios que no se reactivan | 16 |
| CP-1360 | Solo el gerente | 16 |
| CP-1365 | El enlace en Mi cuenta | 17 |
| CP-1366 | La ida a Google | 17 |
| CP-1367 | La vuelta muestra la confirmación | 17 |
| CP-1368 | Aceptar vincula la cuenta | 17 |
| CP-1369 | Cancelar no vincula | 17 |
| CP-1370 | Los rechazos a la vuelta | 17 |
| CP-1371 | Lo que cambia antes de aceptar | 17 |
| CP-1372 | Google no autentica | 17 |
| CP-1373 | Google no responde | 17 |
| CP-1374 | Sin la sesión iniciada | 17 |
| CP-1375 | Falla inesperada al aceptar | 17 |
| CP-1628 | Del registro con Google al inicio de sesión | 18 |
| CP-1652 | Al guardar el registro, otra persona registró el mismo DNI | 19 |
| CP-1655 | Aceptar el registro con Google con datos que ya no valen | 19 |
| CP-1656 | Al dar de alta la cuenta, esa cuenta de Google ya quedó registrada | 19 |
| CP-1701 | Recorrido completo de la confirmación de un registro | 20 |
| CP-1702 | Recorrido completo del registro con Google | 20 |
| CP-1870 | Los botones del filtro de estado | 21 |
| CP-2269 | La confirmación de un registro en menos de 5 segundos | 22 |

### 4.2 Sección → casos

| Sección | CP |
|---|---|
| 1. Inicio de sesión | CP-1141, CP-1142, CP-1143, CP-1144, CP-1146, CP-1147 |
| 2. La pantalla sin pantallas | CP-1148, CP-1149, CP-1150 |
| 3. El bloqueo por intentos fallidos | CP-1151, CP-1152, CP-1153, CP-1154, CP-1161, CP-1162 |
| 4. El cierre de sesión | CP-1155, CP-1156, CP-1157 |
| 5. La sesión vencida | CP-1158 |
| 6. Las pantallas no se guardan en el navegador | CP-1160 |
| 7. El registro | CP-1163, CP-1164, CP-1165, CP-1166, CP-1167, CP-1168, CP-1169, CP-1170, CP-1278, CP-1171, CP-1172, CP-1173, CP-1174, CP-1175 |
| 8. La pantalla de usuarios | CP-1176, CP-1177, CP-1178, CP-1179, CP-1180, CP-1181, CP-1182, CP-1184, CP-1185, CP-1186, CP-1187, CP-1188, CP-1190 |
| 9. Confirmar o rechazar un registro | CP-1233, CP-1234, CP-1235, CP-1236, CP-1237, CP-1238, CP-1239, CP-1240, CP-1241 |
| 10. Modificar los roles de un usuario | CP-1242, CP-1243, CP-1244, CP-1245, CP-1246, CP-1247, CP-1248, CP-1249, CP-1250, CP-1251, CP-1252, CP-1253 |
| 11. Dar de baja un usuario | CP-1254, CP-1255, CP-1256, CP-1257, CP-1258, CP-1259, CP-1260, CP-1261, CP-1262, CP-1263 |
| 12. Mi cuenta | CP-1264, CP-1265, CP-1267, CP-1268, CP-1269, CP-1270, CP-1271, CP-1272, CP-1273, CP-1274, CP-1275, CP-1303 |
| 13. Los avisos del inicio de sesión | CP-1277 |
| 14. La confirmación del correo | CP-1286, CP-1287, CP-1288, CP-1289, CP-1290 |
| 15. El ingreso con Google | CP-1294, CP-1295, CP-1296, CP-1297, CP-1298, CP-1299, CP-1300, CP-1301, CP-1302 |
| 16. Reactivar un usuario | CP-1352, CP-1353, CP-1354, CP-1355, CP-1356, CP-1357, CP-1358, CP-1359, CP-1360 |
| 17. Vincular la cuenta de Google | CP-1365, CP-1366, CP-1367, CP-1368, CP-1369, CP-1370, CP-1371, CP-1372, CP-1373, CP-1374, CP-1375 |
| 18. El recorrido completo del registro con Google | CP-1628 |
| 19. Caja blanca de las operaciones | CP-1652, CP-1655, CP-1656 |
| 20. Recorrido completo de los casos de uso | CP-1701, CP-1702 |
| 21. El filtro de estado con botones | CP-1870 |
| 22. El rendimiento del alta | CP-2269 |

### 4.3 Elemento de la documentación → casos

| Elemento | CP |
|---|---|
| CU-42 | CP-1234, CP-1235, CP-1236, CP-1237, CP-1241, CP-1628, CP-1701 |
| CU-43 | CP-1267, CP-1268, CP-1269, CP-1270, CP-1275 |
| CU-44 | CP-1255, CP-1256, CP-1257, CP-1258, CP-1261, CP-1263 |
| CU-45 | CP-1264, CP-1265, CP-1275 |
| CU-46 | CP-1243, CP-1247, CP-1248, CP-1252, CP-1253 |
| CU-47 | CP-1163, CP-1164, CP-1165, CP-1166, CP-1167, CP-1168, CP-1169, CP-1170, CP-1173, CP-1175, CP-1278, CP-1288, CP-1652 |
| CU-48 | CP-1294, CP-1295, CP-1297, CP-1298, CP-1299, CP-1300, CP-1302, CP-1628, CP-1655, CP-1656, CP-1702 |
| CU-49 | CP-1141, CP-1142, CP-1143, CP-1144, CP-1146, CP-1294, CP-1296, CP-1628 |
| CU-50 | CP-1155, CP-1156, CP-1158, CP-1160 |
| CU-51 | CP-1180, CP-1184, CP-1187 |
| CU-52 | CP-1180, CP-1185 |
| CU-53 | CP-1190 |
| CU-128 | CP-1352, CP-1353, CP-1355, CP-1356, CP-1357, CP-1360 |
| CU-129 | CP-1365, CP-1366, CP-1367, CP-1368, CP-1369, CP-1372, CP-1373, CP-1374 |
| CO-48 | CP-1240 |
| CO-49 | CP-1236 |
| CO-51 | CP-1270 |
| CO-52 | CP-1262 |
| CO-53 | CP-1257 |
| CO-54 | CP-1265 |
| CO-60 | CP-1169 |
| CO-64 | CP-1190 |
| CO-138 | CP-1353, CP-1359 |
| CO-139 | CP-1355 |
| CO-140 | CP-1366, CP-1370 |
| CO-141 | CP-1367, CP-1370 |
| CO-142 | CP-1368 |
| RF-18 | CP-1177, CP-1628 |
| RF-19 | CP-1171, CP-1288, CP-1300, CP-1628 |
| RNF-10 | CP-1358, CP-1375 |
| R-10 | CP-1160 |
| DSD | CP-1353, CP-1355, CP-1359, CP-1368 |
| D-245 | CP-1158 |
| D-246 | CP-1277 |
| D-562 | CP-1166, CP-1268 |
| D-563 | CP-1168 |
| D-564 | CP-1167 |
| D-565 | CP-1249 |
| D-571 | CP-1165, CP-1166, CP-1168, CP-1268 |
| D-584 | CP-1141 |
| D-585 | CP-1142, CP-1143, CP-1144, CP-1175, CP-1258 |
| D-586 | CP-1141, CP-1146, CP-1147, CP-1148, CP-1149, CP-1296 |
| D-587 | CP-1148, CP-1149, CP-1150 |
| D-588 | CP-1151, CP-1152, CP-1153, CP-1154, CP-1161, CP-1162 |
| D-589 | CP-1155, CP-1156, CP-1157 |
| D-590 | CP-1141, CP-1151, CP-1156, CP-1158, CP-1296 |
| D-591 | CP-1158 |
| D-592 | CP-1160 |
| D-595 | CP-1163 |
| D-596 | CP-1164, CP-1165, CP-1166, CP-1167, CP-1287 |
| D-597 | CP-1164, CP-1173, CP-1278 |
| D-598 | CP-1169, CP-1170, CP-1175, CP-1277, CP-1288, CP-1652 |
| D-599 | CP-1173 |
| D-600 | CP-1171, CP-1172, CP-1288, CP-1300 |
| D-601 | CP-1174, CP-1302 |
| D-604 | CP-1179, CP-1181 |
| D-605 | CP-1180, CP-1181 |
| D-606 | CP-1184, CP-1185, CP-1187 |
| D-607 | CP-1186 |
| D-1007 | CP-1870 |
| D-608 | CP-1182 |
| D-609 | CP-1176, CP-1177, CP-1178, CP-1241, CP-1263, CP-1360 |
| D-610 | CP-1190 |
| D-611 | CP-1233, CP-1254 |
| D-612 | CP-1188 |
| D-613 | CP-1187 |
| D-643 | CP-1233 |
| D-644 | CP-1234, CP-1235 |
| D-645 | CP-1236, CP-1239 |
| D-646 | CP-1237, CP-1239 |
| D-647 | CP-1236, CP-1237, CP-1238 |
| D-648 | CP-1240, CP-1241 |
| D-650 | CP-1242 |
| D-651 | CP-1243, CP-1245 |
| D-652 | CP-1244, CP-1245, CP-1246 |
| D-653 | CP-1250 |
| D-654 | CP-1247, CP-1249 |
| D-655 | CP-1248, CP-1249, CP-1251 |
| D-656 | CP-1250, CP-1252, CP-1253 |
| D-658 | CP-1254 |
| D-659 | CP-1261 |
| D-660 | CP-1255 |
| D-661 | CP-1256, CP-1354 |
| D-662 | CP-1257, CP-1258, CP-1260 |
| D-663 | CP-1257, CP-1259 |
| D-664 | CP-1262, CP-1263 |
| D-666 | CP-1267, CP-1271 |
| D-667 | CP-1264 |
| D-668 | CP-1265 |
| D-669 | CP-1267, CP-1268, CP-1271 |
| D-670 | CP-1269, CP-1272 |
| D-671 | CP-1270, CP-1274 |
| D-672 | CP-1273 |
| D-673 | CP-1275 |
| D-676 | CP-1277 |
| D-677 | CP-1170, CP-1278 |
| D-681 | CP-1287, CP-1652 |
| D-682 | CP-1289 |
| D-685 | CP-1169, CP-1286, CP-1287, CP-1652 |
| D-686 | CP-1169 |
| D-687 | CP-1171, CP-1172, CP-1175, CP-1288, CP-1289, CP-1290 |
| D-688 | CP-1169 |
| D-690 | CP-1301 |
| D-691 | CP-1299, CP-1300, CP-1656 |
| D-693 | CP-1294 |
| D-694 | CP-1295, CP-1297, CP-1366 |
| D-695 | CP-1296, CP-1301 |
| D-696 | CP-1298, CP-1299, CP-1300, CP-1302, CP-1655, CP-1656 |
| D-698 | CP-1265, CP-1303, CP-1365 |
| D-747 | CP-1352 |
| D-750 | CP-1352, CP-1353, CP-1354, CP-1355, CP-1356, CP-1357, CP-1358, CP-1359, CP-1360 |
| D-753 | CP-1370, CP-1371 |
| D-754 | CP-1265, CP-1365, CP-1366, CP-1367, CP-1368, CP-1369, CP-1374 |
| D-755 | CP-1370, CP-1371, CP-1372, CP-1373, CP-1375 |
| D-765 | CP-1151, CP-1152, CP-1162; CP-1383, CP-1384 (en PRUEBAS_general.md) |
| D-905 | CP-1628 |
| D-924 | CP-1652, CP-1655, CP-1656; CP-1653, CP-1654 (en PRUEBAS_usuarios_modelos.md) |
| D-948 | CP-1701, CP-1702 |
| RNF-12 | CP-2269 |
| D-1297 (en docs/general/pruebas/PRUEBAS_general.md) | CP-2269 |
| D-1300 | CP-1303 |

Decisiones generales, que no prueba un caso en particular y por eso no están en la tabla: el plan del módulo, D-583, D-594 y D-603; cómo se prueba, D-593, D-602, D-649, D-657, D-665, D-674, D-689 y D-697.

---

## 5. Cambios a realizar en la documentación del TF

| Documento | Cambio | Decisión |
|---|---|---|
| RNF (nuevo) | Después de 5 intentos fallidos de inicio de sesión desde un mismo dispositivo, ese dispositivo no puede iniciar sesión durante 20 segundos, y se avisa al gerente. | D-588, D-765 |
| CU-49 (excepciones 4, 5a y 5b) | Los mensajes: los datos obligatorios, &quot;Las credenciales son inválidas.&quot;, &quot;Su registro todavía no fue aprobado por el gerente.&quot; y &quot;Su cuenta ya no está activa.&quot;; los dos últimos, solo con la contraseña correcta. | D-585 |
| CU-49 (paso 6) | Después de iniciar sesión se va a la primera pantalla que el usuario puede ver, en el orden del menú; un usuario sin roles, o cuyos roles no le dan ninguna pantalla, va a una pantalla con un mensaje para que se comunique con el gerente. | D-586, D-587 |
| CU-49 (paso 7), CU-50 (paso 4 y excepción 1) | El inicio y el cierre de sesión, el bloqueo y la sesión vencida se avisan al gerente. | D-590, D-591 |
| CU-50 (paso 2) | El cierre de sesión pide confirmación. | D-589 |
| CU-47 (pasos 2 a 4) | La pantalla pide también la confirmación de la contraseña, y Registrar abre una ventana de confirmación con los datos. | D-595, D-596, D-597 |
| CU-51, CU-52 (paso 2) | Se recuperan todos los usuarios (pendientes, activos y dados de baja), como en la secuencia alternativa, y no solo los activos; se agrega el filtro por estado. | D-605, D-607 |
| CU-42 (pasos 1 a 6 y secuencia alternativa) | Los botones &quot;Confirmar registro&quot; y &quot;Rechazar registro&quot; de cada usuario pendiente; la confirmación con los datos del solicitante; los mensajes, los textos de los correos y el aviso si el correo no sale; rechazar borra la cuenta. | D-643 a D-647 |
| CU-43 (actores, pasos 1 y 2, secuencia alternativa 2), CO-50, CO-51 | La información de una cuenta la modifica solo el propio usuario, desde &quot;Mi cuenta&quot; (paso 9): el gerente ya no modifica los datos de otros usuarios ni asigna roles durante la modificación de una cuenta. | D-650 |
| CU-46 (paso 1) | El gerente asigna o revoca roles con el botón &quot;Modificar roles&quot; de cada usuario activo (no &quot;durante la modificación de una cuenta&quot;); la ventana tiene una búsqueda, la tabla de los roles con casillas y la caja de los roles seleccionados, y Aceptar pide una confirmación. | D-650 a D-654 |
| CU-44 (pasos 3, 7 y 8) | Los textos de la confirmación con la contraseña, del correo (&quot;Desactivación de tu cuenta en Gama&quot;) y de los mensajes; si el correo no sale, la baja queda hecha y la pantalla lo avisa. | D-660 a D-663 |
| CU-43 (actores, paso 2), RF-18 (descripción y condición de verificación) | Todos los usuarios, el gerente y los demás, modifican solo el nombre, el apellido, el teléfono y la dirección de su propia cuenta, desde &quot;Mi cuenta&quot;; el DNI, el correo y la contraseña no se modifican. La modificación tiene una confirmación con los datos nuevos. | D-666, D-669, D-670 |
| CU-45 (pasos 1 a 3) | Mi cuenta se abre haciendo clic sobre el nombre del usuario en el menú lateral, en una ventana con los datos de la cuenta y sus roles, y el botón &quot;Modificar datos&quot;. | D-667, D-668 |
| CU-47 (pasos 5 a 8), CO-60, RF-19 | Al aceptar se envía un correo de confirmación a la dirección ingresada; la cuenta pendiente se da de alta y se avisa al gerente recién cuando el solicitante abre el enlace (vence en 1 hora). Los mensajes y el texto del correo. | D-685 a D-688 |
| Modelo relacional | Tabla nueva Registro y enum estado_registro (ver el documento del modelo). | D-680 |
| CU-48 (pasos 1, 4 y 7, secuencia alternativa 2, excepción 3), CO-61 a CO-63 | Se registra desde el enlace &quot;registrate con Google&quot; del inicio de sesión. El nombre y el apellido de Google se pueden corregir. La cuenta se da de alta pendiente (no inactiva), sin pasar por la confirmación del correo, vinculada por el identificador de Google. Los mensajes de la cuenta de Google ya registrada, del correo con cuenta, de la cancelación y de Google sin responder. | D-693 a D-696 |
| CU-49 (secuencia alternativa 2) | El botón de Google del inicio de sesión; los mensajes de la cuenta de Google no vinculada; una cuenta registrada con Google no entra con contraseña. | D-695 |
| CU-47 (paso 7), RF-19 | El mensaje al solicitante, la notificación y el texto del correo al gerente; si el correo no sale, el registro queda hecho igual. | D-598, D-600 |
