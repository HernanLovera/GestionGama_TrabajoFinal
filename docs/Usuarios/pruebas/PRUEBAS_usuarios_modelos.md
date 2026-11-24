# Pruebas — Modelo del módulo de Usuarios

| | |
|---|---|
| **Módulo** | Gestión de usuarios (modelo) |
| **Alcance de esta versión** | Paso 1 del plan del módulo (D-559): el modelo del usuario, con sus datos y sus reglas, el estado, la contraseña, los roles, las operaciones (registrar, confirmar y rechazar el registro, modificar, modificar los roles y dar de baja), el gerente inicial la revocación de un rol, y los permisos desde la base, con la reescritura de las pruebas que usaban el rol provisorio (pasos 1 y 2 del plan, juntos; CU-42 a CU-44, CU-46, CU-47, CU-49 paso 6; CO-49 a CO-53, CO-56 a CO-58, CO-60; RF-18, RF-20, RF-21; RNF-13, RNF-14). El registro sin confirmar (D-680 a D-684). La cuenta vinculada a Google (paso 10, CU-48; D-690 a D-692). |
| **Código de pruebas** | `apps/usuarios/tests/test_models.py`, con `apps/usuarios/tests/conftest.py`; la revocación y los permisos (CP-1111, CP-1126 a CP-1132), en `apps/usuarios/tests/test_servicios.py`; el menú (CP-1133), en `apps/usuarios/tests/test_menu.py`; el historial (CP-1134), en las pruebas de la ventana del historial de inventario; el ayudante, `apps/usuarios/tests/ayudantes.py` |
| **Documentos relacionados** | [PRUEBAS_roles_modelos.md](../../Roles/pruebas/PRUEBAS_roles_modelos.md) (los roles, D-536 a D-549; CP-1058); [PRUEBAS_clientes_modelos.md](../../Clientes/pruebas/PRUEBAS_clientes_modelos.md) (las reglas de los datos de una persona, D-424 a D-428) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-1083 y D-559 en adelante). El estado se completa después de ejecutar la prueba.

---

## 1. Estrategia

- **Qué se prueba.** Los datos y sus reglas (D-560, D-562), el estado (D-561), el DNI y el correo únicos (D-563), la contraseña (D-564), los roles (D-565), las operaciones (D-566) y las operaciones simultáneas (D-567), el gerente inicial (D-568), la revocación de un rol (D-569), el tema (D-570), los mensajes (D-571) el DNI y el teléfono demasiado largos (D-675) y el registro sin confirmar: la tabla Registro (D-680), registrar (D-681), la confirmación (D-682) y el vencimiento (D-683), como dice D-684; la cuenta vinculada a Google (D-690) y su registro (D-691), como dice D-692.
- **Cómo.** Como dice D-572.
- **Valores.** Cada regla se prueba con valores válidos e inválidos, incluidos los límites (50, 80 y 100 caracteres; 7 y 8 dígitos del DNI; 10 y 15 del teléfono; 8 caracteres de la contraseña) y los caracteres que parecen válidos pero no lo son (dígitos de otros sistemas, letras con otras marcas, el espacio como carácter especial).

---

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-559 | **Plan del módulo** (aprobado por el autor, 09/11/2026; el módulo de roles queda en pausa en su paso 2, D-536). Paso 1: el modelo del usuario, con sus datos, sus roles y sus operaciones, y los permisos desde la base (`tiene_permiso` y `es_gerente` leen los roles del usuario; se quita el rol provisorio de texto y se reescriben las pruebas que lo usaban, que definían la respuesta provisoria de D-80). Los pasos 1 y 2 del plan se juntaron (respuesta del autor, 09/11/2026): el modelo nuevo cambia cómo se crean los usuarios en las pruebas de todos los módulos, y así se reescriben una sola vez, con la forma final. Paso 3: el inicio y el cierre de sesión (CU-49, CU-50). Paso 4: el registro (CU-47). Paso 5: la pantalla de usuarios, con la búsqueda (CU-51, CU-52) y las pestañas Usuarios y Roles. Paso 6: confirmar o rechazar un registro (CU-42). Paso 7: modificar un usuario y sus roles (CU-43, CU-46, CU-53). Paso 8: la baja (CU-44). Paso 9: la cuenta propia (CU-45). Paso 10: el registro y el inicio con Google (CU-48), al final. Después siguen los pasos 2 a 6 de roles y CU-74. |
| D-560 | **Los datos del usuario** (modelo relacional; D-05; respuestas del autor, 09/11/2026). Con los nombres del modelo relacional: `nombre_usuario` y `apellido_usuario` (hasta 50 caracteres), `dni_usuario`, `correo_usuario` (hasta 80), `telefono_usuario`, `direccion_usuario` (hasta 100), `estado` y `baja`. Todos obligatorios, también en la base. La contraseña es el atributo `password` (el nombre que espera Django), en la columna `contrasena_usuario`, de 128 caracteres: se guarda cifrada con un algoritmo seguro y no se puede recuperar (RNF-14); el `varchar(50)` del modelo relacional no alcanza para el cifrado. Además, `tema` (RNF-13) y `roles` (D-565). |
| D-561 | **El estado** (modelo relacional, enum `estado_usuario`; respuestas del autor, 09/11/2026). Pendiente: registrado y sin confirmar. Activo: confirmado. Inactivo: dado de baja (es lo que muestra la columna Estado de la lista). La baja pone el estado en Inactivo y `baja` en verdadero, juntos: nunca se contradicen, y la base lo controla. |
| D-562 | **Reglas de los datos** (CU-43 paso 5, CU-47 paso 4; como en clientes, D-424 a D-426; respuestas del autor, 09/11/2026). Nombre y apellido: solo letras (de la A a la Z, con las vocales con tilde, la ñ y la ü, en mayúsculas o minúsculas) y espacios. DNI: 7 u 8 dígitos del 0 al 9, sin empezar con 0. Teléfono: de 10 a 15 dígitos del 0 al 9. Correo: el formato nombre@dominio.extensión, con el validador de correos de Django, sin el dominio localhost ni una dirección IP. Dirección: cualquier carácter. Todos se guardan sin los espacios de los extremos (la contraseña, no: se guarda tal cual); un dato con solo espacios queda vacío. |
| D-563 | **DNI y correo únicos** (CU-47 paso 5 y excepción 5; RF-18; respuestas del autor, 09/11/2026). No puede haber dos cuentas con el mismo DNI ni con el mismo correo, aunque una esté pendiente o dada de baja. El correo **distingue mayúsculas**: Juan@Gmail.com y juan@gmail.com son correos distintos. La base lo impide también ante dos registros simultáneos: el segundo informa el mismo error, y no un error de la base (como D-428). |
| D-564 | **La contraseña** (CU-47 paso 2, paso 4 y excepción 4b; RNF-14; respuestas del autor, 09/11/2026). Las reglas de CU-47: al menos 8 caracteres, una letra mayúscula, un dígito y un carácter especial. Además, los controles de Django que el autor sumó: no puede ser demasiado parecida al nombre, al apellido, al DNI o al correo del usuario, ni una contraseña común (de la lista de Django), ni tener solo números. Se informan todos los requisitos que no cumple, juntos, en `password`. Mayúscula: una letra mayúscula, también con tilde o la Ñ. Carácter especial: cualquiera que no sea una letra, un dígito ni un espacio. Se guarda cifrada (D-560). Los permisos y los grupos propios de Django no se usan en el sistema: solo el superusuario, para entrar al admin. |
| D-565 | **Los roles del usuario** (modelo relacional, `Usuario_Rol`; CU-46, CO-56 a CO-58; RF-18, RF-20, RF-21; respuestas del autor, 09/11/2026). El campo `roles` tiene los roles del usuario. Al registrarse, el usuario recibe el rol Empleado (CU-47 paso 2), que el sistema reconoce por su id (D-573, en el documento de roles): lo recibe aunque se le haya cambiado el nombre. `usuario.modificar_roles(roles)` deja al usuario exactamente con los roles recibidos, en una sola operación (en CU-46 el gerente marca y desmarca todos y después confirma). Rechaza asignar el rol de gerente (excepción 3b) y asignar un rol dado de baja. Al usuario gerente (el que tiene el rol de gerente) no se le modifican los roles: siempre tiene solo ese (excepción 3a). Un usuario puede quedar sin roles (respuesta del autor; qué puede hacer entonces se define después). Solo se modifican los roles de un usuario activo. |
| D-566 | **Las operaciones** (CU-42 a CU-44, CU-47; CO-49 a CO-53, CO-60; respuestas del autor, 09/11/2026). `Usuario.registrar(nombre, apellido, dni, correo, telefono, direccion, contrasena)` registra la cuenta pendiente, con el rol Empleado, y la devuelve. `usuario.confirmar_registro()` la activa (CO-49), solo si está pendiente. `usuario.rechazar_registro()` **borra la cuenta**, porque CU-42 dice que se descartan los datos: su DNI y su correo se pueden volver a usar; solo si está pendiente. `usuario.modificar(nombre, apellido, telefono, direccion)` (CO-51) cambia esos datos y devuelve el usuario; el DNI y el correo no se modifican; solo un usuario activo. `usuario.dar_baja()` lo da de baja de forma lógica, conservando sus datos y sus roles (CU-44 paso 5); solo un usuario activo, y nunca el usuario gerente (RF-21). Qué datos puede modificar cada actor, la contraseña de la baja, no darse de baja a sí mismo y cerrar la sesión del usuario son de los pasos de sus pantallas (7 y 8). Los datos inválidos se informan todos juntos, cada uno en su dato, y no se guarda nada. |
| D-567 | **Estado del usuario y operaciones simultáneas** (como D-430 y D-544). Confirmar, rechazar, modificar, modificar los roles y dar de baja se hacen en una transacción, con el usuario bloqueado y releído: dos operaciones simultáneas sobre el mismo usuario se hacen de a una, y la segunda ve el estado que dejó la primera. |
| D-568 | **El gerente inicial** (RF-20, RF-21; respuestas del autor, 09/11/2026). El gerente de la ferretería se crea con el comando de Django para crear el superusuario, con todos sus datos (D-560): queda activo, con el rol de gerente y con acceso al admin. Hay un solo usuario gerente: si ya existe uno, se rechaza crear otro. |
| D-569 | **Revocar el rol a los usuarios** (CU-72 paso 4, CO-80; D-546). `revocar_rol(rol)`, el punto de contacto que usa la baja de un rol, le quita ese rol a todos los usuarios que lo tienen, sin tocar sus otros roles. Con esto, la prueba de integración de roles que esperaba a este módulo (CP-1058) se completa y tiene que pasar. |
| D-570 | **El tema** (RNF-13; respuestas del autor, 09/11/2026). La elección del modo oscuro se guarda en el usuario (`tema`), para que persista entre sus sesiones. Un usuario nuevo empieza siempre en el tema claro; después lo puede cambiar. El modo para daltónicos se hace más adelante, con su propia columna (`daltonico`). |
| D-571 | **Mensajes** (propuestos para el autor). Obligatorios: El nombre es obligatorio. (lo mismo: El apellido…, El DNI…, El correo…, El teléfono…, La dirección…, La contraseña es obligatoria.) Formatos: El nombre solo puede tener letras y espacios. (lo mismo con el apellido); El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios.; El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.; El correo debe tener el formato nombre@dominio.extensión. Largos: El nombre no puede superar los 50 caracteres. (lo mismo con el apellido); El correo no puede superar los 80 caracteres.; La dirección no puede superar los 100 caracteres. Repetidos: Ya existe una cuenta con ese DNI.; Ya existe una cuenta con ese correo. Contraseña: La contraseña debe tener al menos 8 caracteres.; La contraseña debe tener al menos una letra mayúscula.; La contraseña debe tener al menos un número.; La contraseña debe tener al menos un carácter especial.; La contraseña se parece demasiado a los datos del usuario.; La contraseña es demasiado común.; La contraseña no puede tener solo números. Estado: El registro no está pendiente de confirmación.; No se puede modificar: el usuario no está activo.; No se puede dar de baja: el usuario no está activo.; El usuario gerente no se puede dar de baja. Roles: El rol de gerente no se puede asignar.; Los roles del usuario gerente no se pueden modificar.; No se puede asignar el rol Cajero: está dado de baja.; No se pueden modificar los roles: el usuario no está activo. Gerente inicial: Ya existe el usuario gerente. |
| D-574 | **Permisos desde la base** (RF-20, RF-21, CU-49 paso 6; respuestas del autor, 09/11/2026). `tiene_permiso(usuario, permiso)` es verdadero solo si el usuario está activo (no pendiente ni dado de baja) y alguno de sus roles activos tiene ese permiso (por su nombre, D-80). Con varios roles, suma los permisos de todos. Sin sesión, sin roles o con un permiso que no existe, es falso. Se consulta en cada pedido: un cambio de roles o de permisos se aplica en el momento (RF-21). |
| D-575 | **El gerente** (RF-21; D-540, D-552; respuestas del autor, 09/11/2026). `es_gerente(usuario)` es verdadero solo si el usuario está activo y tiene el rol de gerente (el del id 1). Sin sesión, falso. |
| D-576 | **Se elimina lo provisorio** (respuestas del autor, 09/11/2026). Se quitan el rol de texto del usuario y la lista provisoria de permisos: D-80 queda reemplazada por D-574 y D-575. Donde el sistema usaba al gerente: el grupo &quot;Administración&quot; del menú lateral se muestra con `es_gerente`; el correo al gerente cuando una promoción no se pudo enviar (D-461) va al usuario gerente activo. |
| D-577 | **El historial del producto pide el permiso de ver el inventario** (respuesta del autor, 09/11/2026; modifica D-291). Con roles que crea el gerente, un usuario sin ese permiso no debe poder abrir el historial escribiendo la dirección. Sin el permiso, la ventana de aviso común informa No tiene acceso al inventario. Lo demás de D-291 no cambia. |
| D-578 | **La reescritura de las pruebas de los otros módulos** (respuestas del autor, 09/11/2026). Las pruebas que creaban usuarios con el rol provisorio de texto definían la respuesta provisoria (D-80), no el funcionamiento final: se reescriben. Solo cambia cómo se crean los usuarios; lo que cada caso espera no cambia. Un &quot;gerente&quot; es el usuario gerente (con el rol de gerente); un &quot;empleado&quot;, un usuario activo con el rol Empleado; un usuario &quot;sin el permiso&quot; (antes, el rol de texto &quot;cajero&quot;), un usuario activo con un rol real, &quot;Cajero&quot;, que no tiene ese permiso. Las pruebas que le quitaban un permiso a la lista provisoria usan, en cambio, un usuario con un rol sin ese permiso. Los casos que consultaban los permisos de cada rol (por ejemplo, CP-132, CP-133, CP-153, CP-182, CP-199, CP-234, CP-249 y CP-270) siguen valiendo como están escritos, con ese significado. Cada archivo cambiado se lista en el registro de la implementación. |
| D-579 | **El ayudante de las pruebas** (aprobado por el autor, 09/11/2026). `crear_usuario(roles=..., **datos)`, en `apps/usuarios/tests/ayudantes.py`, crea un usuario activo y válido, con todos sus datos y los roles indicados; arma un DNI y un correo distintos en cada llamada, y deja cambiar cualquier dato que la prueba necesite. Lo usan las pruebas de todos los módulos, en lugar de repetir los datos obligatorios. No es parte del sistema. |
| D-580 | **Un usuario sin roles** (respuestas del autor, 09/11/2026). No tiene ningún permiso (D-574). Qué pasa cuando inicia sesión se define en el paso del inicio de sesión (CU-49). |
| D-581 | **La solicitud que ya no existe** (respuesta del autor, 10/11/2026; agregada por la mutación 1). Rechazar un registro borra la cuenta (D-566). Si mientras tanto otra operación sobre la misma solicitud esperaba (confirmarla o rechazarla otra vez), al seguir encuentra que la cuenta ya no existe: informa La solicitud de registro ya no existe. y no cambia nada, en lugar de terminar en un error del sistema. |
| D-675 | **El DNI y el teléfono demasiado largos** (D-562, D-571; encontrado por la mutación 13 de usuarios; respuestas del autor, 11/11/2026: se corrige en el modelo). El DNI y el teléfono tienen un tope de largo en la base (15 y 20 caracteres) que Django controla con su propio mensaje genérico, y su formato (7 u 8 dígitos; de 10 a 15 dígitos) ya limita el largo. Un valor que supera el tope no cumple el formato: se informa solo el mensaje del formato, no también el del tope. Vale para todo lo que controla el modelo: el registro (`validar_registro` y `registrar`) y la modificación (`modificar`). El modelo extiende el control de los datos de Django (`clean_fields`) para descartar el error del tope cuando el formato ya falló. Clientes tiene el mismo armado: queda pendiente, con su propia decisión. |
| D-680 | **La tabla Registro** (pedido del autor, 12/11/2026; tabla nueva en el modelo relacional). Guarda cada registro de una cuenta hasta que el solicitante confirma su correo, y queda como constancia: no se borra. Atributos: `nombre_registro`, `apellido_registro`, `dni_registro`, `correo_registro`, `telefono_registro` y `direccion_registro` (con los mismos largos que los del usuario); `contrasena_registro`, la contraseña ya cifrada, como la del usuario (RNF-14); `fecha_hora_registro`, cuándo se registró; y `estado` (enum `estado_registro`): &quot;Sin confirmar&quot; (esperando la confirmación del correo), &quot;Confirmado&quot; (ya dio de alta la cuenta pendiente) o &quot;Vencido&quot; (pasó una hora sin confirmar). Mientras está sin confirmar no existe ninguna cuenta: el gerente no lo ve en ninguna pantalla y no se puede iniciar sesión con esos datos. El modelo, `Registro`, en `apps/usuarios/models.py`. |
| D-681 | **Registrar** (respuestas del autor, 12/11/2026; modifica D-566 en lo que hace el registro). `Registro.validar_registro(nombre, apellido, dni, correo, telefono, direccion, contrasena)` controla sin guardar nada, en este orden: primero las reglas y los mensajes del usuario y las cuentas que ya existen (`Usuario.validar_registro`: D-562 a D-564, D-571, D-675; una cuenta con ese DNI o ese correo, aunque esté pendiente o dada de baja, informa &quot;Ya existe una cuenta con ese DNI.&quot; o &quot;Ya existe una cuenta con ese correo.&quot;); después, en el DNI y el correo que no tuvieron error, que no haya un registro sin confirmar con esos datos: &quot;Ya existe una cuenta pendiente de confirmación con ese DNI.&quot; y &quot;Ya existe una cuenta pendiente de confirmación con ese correo.&quot;. Esto último lo revisa un solo método, el `clean()` de `Registro`, con los dos datos. Un registro sin confirmar con más de una hora ya no bloquea: pasa a &quot;Vencido&quot; en ese momento, aunque la tarea todavía no lo haya marcado (D-683). Informa todos los errores juntos, cada uno en su dato. `Registro.registrar(...)`, con los mismos datos, controla igual y guarda el registro &quot;Sin confirmar&quot;, con los datos sin los espacios de los extremos, la contraseña cifrada y la fecha y hora del momento, y lo devuelve. La base permite como máximo un registro sin confirmar por DNI y uno por correo (`registro_dni_sin_confirmar_unico` y `registro_correo_sin_confirmar_unico`; los confirmados y los vencidos pueden repetirse): si dos registros iguales llegan a la vez, el segundo informa el mismo mensaje, no un error de la base (como D-563). El registro de una cuenta se hace solo así: `Usuario.registrar` se elimina (decisión del autor, 12/11/2026), y la cuenta pendiente la da de alta `Registro.confirmar` (D-682). |
| D-682 | **El enlace y la confirmación** (respuestas del autor, 12/11/2026). `registro.codigo()` devuelve el código del enlace del correo: identifica al registro y lo firma el sistema (con la herramienta de firmas de Django), así que no hace falta guardarlo y no se puede inventar ni alterar. `Registro.confirmar(codigo)` confirma el registro si el código es válido, el registro está &quot;Sin confirmar&quot; y no pasó una hora desde `fecha_hora_registro`: da de alta la cuenta pendiente con los mismos datos y la misma contraseña cifrada, con el rol Empleado (D-566), pasa el registro a &quot;Confirmado&quot; y devuelve la cuenta, todo junto (si algo falla, no queda nada a medias; dos confirmaciones del mismo registro a la vez se hacen de a una). Si no vale (un código alterado o que no corresponde a ningún registro, un registro confirmado o vencido, o uno sin confirmar con más de una hora, que pasa a &quot;Vencido&quot;), lo rechaza con &quot;El enlace de confirmación no es válido o venció. Regístrese nuevamente.&quot; y no da de alta nada. Si mientras tanto se creó por otro medio una cuenta con ese DNI o ese correo, también lo rechaza con ese mensaje y el registro pasa a &quot;Vencido&quot;. |
| D-683 | **El vencimiento** (respuestas del autor, 12/11/2026). `Registro.vencer()` pasa a &quot;Vencido&quot; los registros sin confirmar con más de una hora. La tarea `vencer_registros` lo hace cada 5 minutos, como la de las sesiones vencidas (D-591). |
| D-684 | **Cómo se prueba el registro.** Pruebas unitarias del modelo, en `apps/usuarios/tests/test_models.py`, sobre la base de prueba con los roles iniciales. La hora se fija con la herramienta de pruebas que congela el reloj. La tarea se ejecuta directamente. Para la regla de la base, los registros se guardan sin pasar por los controles. Como `Usuario.registrar` se elimina, las pruebas de las reglas del registro (CP-1083 a CP-1097, CP-1100 y CP-1276) registran como lo hace el sistema: `Registro.registrar` y después `Registro.confirmar` con el código; esperan lo mismo que antes. Las cuentas pendientes que otras pruebas usan como preparación se crean con el ayudante de D-579, con el estado &quot;Pendiente&quot;; las de las pruebas de confirmar o rechazar un registro, que además vuelven a registrar los mismos datos, se registran y se confirman como lo hace el sistema. CP-1096 se reescribe: el choque de dos registros iguales es ahora el de dos registros sin confirmar. |
| D-690 | **La cuenta vinculada a Google** (CU-48 paso 7; CU-49 secuencia alternativa 2; respuestas del autor, 12/11/2026; columna nueva en el modelo relacional). El usuario suma `id_google_usuario`: el identificador fijo que Google le da a cada cuenta de Google (no cambia aunque la persona cambie su correo en Google). Es opcional (las cuentas registradas con correo y contraseña no lo tienen) y no se repite, tampoco en la base. Una cuenta registrada con Google no tiene contraseña propia: su contraseña queda inutilizable, así que el inicio de sesión con correo y contraseña la rechaza como credenciales inválidas, y entra solo con Google. Vincular con Google una cuenta que ya existe con contraseña queda para un paso posterior (desde Mi cuenta). |
| D-691 | **Registrar con Google** (CU-48 pasos 4 a 7 y excepción 6; CO-63; respuestas del autor, 12/11/2026). `Usuario.validar_registro_con_google(nombre, apellido, correo, dni, telefono, direccion)` controla sin guardar nada, con las reglas y los mensajes del usuario (D-562, D-563, D-571, D-675), sin la contraseña. El correo es el de Google; si ya existe una cuenta con ese correo, informa &quot;Ya existe una cuenta con ese correo. Inicie sesión con su contraseña y vincule Google desde Mi cuenta.&quot; en el correo. Un registro sin confirmar con el mismo DNI bloquea, con el mensaje de D-681; uno con el mismo correo **no** bloquea, porque Google prueba que la persona es dueña de ese correo. `Usuario.registrar_con_google(id_google, nombre, apellido, correo, dni, telefono, direccion)` controla igual y además que la cuenta de Google no esté registrada (&quot;Esa cuenta de Google ya está registrada. Inicie sesión con Google.&quot;); da de alta la cuenta pendiente, con el rol Empleado, el identificador de Google, los datos sin los espacios de los extremos y la contraseña inutilizable, y pasa a &quot;Vencido&quot; el registro sin confirmar con ese correo, si lo había. No pasa por la tabla Registro ni por la confirmación del correo. Si dos registros con la misma cuenta de Google llegan a la vez, la base rechaza el segundo y se informa el mismo mensaje. Si la cuenta de Google ya está registrada, se informa solo ese mensaje, aunque otro dato también falle (agregado por la mutación 20 de usuarios, aprobado por el autor, 12/11/2026). |
| D-692 | **Cómo se prueba la cuenta vinculada a Google.** Pruebas unitarias del modelo, en `apps/usuarios/tests/test_models.py`, sobre la base de prueba con los roles iniciales. El identificador de Google es un texto de prueba (Google no participa en las pruebas del modelo). |
| D-572 | **Cómo se prueba.** Pruebas unitarias del modelo sobre la base de prueba, que tiene los roles iniciales (D-539). Las operaciones se usan como las usará la pantalla; &quot;guardar sin validar&quot; escribe directamente en la base, para verificar lo que la base impide. La contraseña se verifica con las funciones de Django que la comparan, sin mirar el texto cifrado. El gerente inicial se crea con la función del comando de Django. Las operaciones simultáneas se ejecutan con dos conexiones, como en roles y clientes; esas pruebas crean los roles que usan, porque la base se vacía al terminar (D-549). Los permisos se consultan con usuarios creados con el ayudante (D-579) y los roles iniciales; el menú y el historial, pidiendo las páginas como el navegador. |
| D-707 | **Valores por defecto y columnas de Django** (respuestas del autor, 12/11/2026; como D-704 a D-706). Valores por defecto: en el usuario, `estado` &quot;Pendiente&quot;, `baja` falso y `tema` &quot;claro&quot; (D-570); en el registro, `estado` &quot;Sin confirmar&quot;. Las operaciones cargan esos datos, así que no cambian lo que hace el sistema; el modelo relacional los agrega. Además, el usuario tiene las columnas que agregan las clases de Django en las que se basa (`AbstractBaseUser` y `PermissionsMixin`): `last_login`, `is_superuser` e `is_staff` (el acceso al admin, D-568), y sus tablas intermedias `groups` y `user_permissions`. Django las necesita para el inicio de sesión y el admin; el sistema no las usa como datos del usuario, y no se agregan al modelo relacional. |
| D-749 | **Reactivar un usuario** (CU-128; CO-138, CO-139 y sus DSD; respuestas del autor, 13/11/2026). `usuario.reactivar()` vuelve a dejar activa una cuenta dada de baja: el estado pasa a Activo y la baja a falso, con sus datos, su contraseña, su cuenta de Google vinculada y sus roles sin cambios, y la devuelve. Los roles con los que vuelve son los que todavía tiene: un rol dado de baja ya se le quitó a todos sus usuarios, también a los inactivos (D-569); si no le queda ninguno, entra a la pantalla sin rol hasta que el gerente le asigne uno. Solo se reactiva un usuario en estado Inactivo: si no (pendiente o activo), El usuario no está dado de baja. Se hace en una transacción, con el usuario bloqueado y releído, como la baja. |
| D-753 | **Vincular la cuenta de Google** (CU-129; CO-140 a CO-142 y el DSD de CO-142; respuestas del autor, 13/11/2026). `usuario.vincular_google(id_google, correo)` guarda en `id_google_usuario` el identificador de la cuenta de Google y devuelve el usuario; sus datos, su correo y su contraseña no cambian (el correo de Google puede ser distinto del de la cuenta: respuesta del autor). Controla, en este orden: que la cuenta no esté vinculada (Su cuenta ya está vinculada a una cuenta de Google.); que esa cuenta de Google no esté vinculada a otra cuenta (Esa cuenta de Google ya está vinculada a otra cuenta.); y que el correo de Google no sea el de otra cuenta del sistema (El correo de esa cuenta de Google pertenece a otra cuenta del sistema.; CO-141), comparado como en el registro con Google. Se hace en una transacción, con el usuario bloqueado y releído. No hay desvinculación (respuesta del autor). |
| D-922 | **La limpieza de los casos** (respuestas 270 y 271 del autor, 17/11/2026; como D-908, D-912, D-916 y D-919). Pasan a ser pasos del caso que queda: CP-1101 a CP-1099 (rechazar un registro que no está pendiente), CP-1135 a CP-1102 (el rechazo primero y otra operación al mismo tiempo) y CP-1083 a CP-1283 (el tema claro, la contraseña cifrada y la cuenta devuelta). Quedan separados CP-1106 y CP-1107, los pares de datos válidos e inválidos y la misma regla en el modelo y en la pantalla. |
| D-924 | **Las pruebas de caja blanca** (respuestas 273 a 276 del autor, 17/11/2026; como D-910, D-914, D-918 y D-921). Se analizan tres operaciones: el registro, el registro con Google (con la vuelta de Google entera) y el inicio de sesión (las demás quedan afuera, respuesta 273). Para cada una se listan sus decisiones, de la vista al modelo, se cuentan sus caminos independientes y se verifica, con la cobertura de cada prueba de toda la suite, qué caso recorre cada camino; cada decisión se muta y un camino cuenta como recorrido solo si uno de sus casos falla. Cinco caminos no los recorría ningún caso: se escriben CP-1652 a CP-1656, de caja blanca, con el resultado esperado de la documentación. El control de que haya un código de la ida en la sesión, en la vuelta de Google, es redundante: la comparación con el código de la ida ya rechaza toda vuelta sin él; queda como protección (respuesta 278). El mutante del correo al gerente que falla es equivalente: lo documentado (el registro queda hecho y la notificación llega) se cumple igual. Quedan como protección (respuestas 216 y 276) las líneas de `Registro.registrar` y `Usuario.registrar_con_google` que vuelven a lanzar el error después de que la base rechaza el guardado, y el correo al gerente sin gerente (D-568). Cambiar el tema no tiene caso y queda sin prueba (respuesta 274). El análisis está en la sección 6. |

---

## 3. Casos de prueba

### 1. Registro

#### CP-1084 — Se quitan los espacios de los extremos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1084)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Se quitan los espacios de los extremos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los datos se guarden sin los espacios de los extremos, salvo la contraseña.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-562</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar la cuenta con dos espacios antes y después de cada dato, también de la contraseña.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los datos quedan sin los espacios de los extremos. La contraseña reconocida es &quot;&nbsp;&nbsp;Ferre#2026&nbsp;&nbsp;&quot;, con sus espacios, y no &quot;Ferre#2026&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1085 — Datos obligatorios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1085)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos obligatorios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el registro se rechace si falta algún dato, también si solo tiene espacios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 paso 4 y excepción 4a; D-560, D-562, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar la cuenta sin cada uno de los datos, de a uno (nombre, apellido, DNI, correo, teléfono, dirección y contraseña).</td></tr><tr><td>2</td><td>Registrarla con cada dato, salvo la contraseña, con solo espacios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso, el error del dato que falta (El nombre es obligatorio., El apellido es obligatorio., El DNI es obligatorio., El correo es obligatorio., El teléfono es obligatorio., La dirección es obligatoria., La contraseña es obligatoria.), y no se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1086 — Letras admitidas en el nombre y el apellido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1086)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Letras admitidas en el nombre y el apellido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el nombre y el apellido admitan las letras con tilde, la ñ, la ü, las mayúsculas y los espacios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 paso 4; D-562</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar la cuenta con el nombre &quot;José María&quot; y el apellido &quot;Núñez Agüero&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se registra con ese nombre y ese apellido.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1087 — Caracteres no admitidos en el nombre y el apellido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1087)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Caracteres no admitidos en el nombre y el apellido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechacen los números, los signos y las letras de otros alfabetos o con otras marcas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 excepción 4a; D-562, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar con el nombre &quot;Juan2&quot;.</td></tr><tr><td>2</td><td>Con el nombre &quot;Juan-Carlos&quot;.</td></tr><tr><td>3</td><td>Con el apellido &quot;Pérez.&quot;.</td></tr><tr><td>4</td><td>Con el nombre &quot;Françoise&quot;.</td></tr><tr><td>5</td><td>Con el apellido &quot;Øster&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1, 2 y 4: El nombre solo puede tener letras y espacios. Pasos 3 y 5: El apellido solo puede tener letras y espacios. No se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1088 — Largos máximos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1088)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Largos máximos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los largos del nombre, el apellido, el correo y la dirección, con los valores límite.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional; D-560, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar con un nombre y un apellido de 50 letras, un correo de 80 caracteres y una dirección de 100.</td></tr><tr><td>2</td><td>Con otro DNI y otro correo, registrar con un nombre de 51 letras, un apellido de 51, un correo de 81 caracteres y una dirección de 101.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se registra. Paso 2: El nombre no puede superar los 50 caracteres., El apellido no puede superar los 50 caracteres., El correo no puede superar los 80 caracteres. y La dirección no puede superar los 100 caracteres., cada uno en su dato; no se registra.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1089 — Formato del DNI

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1089)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Formato del DNI</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el DNI tenga 7 u 8 dígitos y no empiece con 0.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 paso 4 y excepción 4a; D-562, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar con el DNI &quot;1234567&quot; (7 dígitos).</td></tr><tr><td>2</td><td>Con otro correo, &quot;30123457&quot; (8).</td></tr><tr><td>3</td><td>Con &quot;123456&quot;, &quot;123456789&quot;, &quot;01234567&quot;, &quot;30.123.456&quot;, &quot;30 123 456&quot;, &quot;3012345a&quot; y &quot;٣٠١٢٣٤٥٦&quot; (dígitos árabes).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: se registran. Paso 3: en cada uno, El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios., y no se registra.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1090 — Formato del teléfono

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1090)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Formato del teléfono</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el teléfono tenga de 10 a 15 dígitos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 paso 4 y excepción 4a; D-562, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar con el teléfono &quot;3874123456&quot; (10 dígitos) y, con otro DNI y otro correo, con &quot;543874123456123&quot; (15).</td></tr><tr><td>2</td><td>Con &quot;387412345&quot; (9), &quot;5438741234561234&quot; (16), &quot;387-4123456&quot;, &quot;387 4123456&quot; y &quot;+543874123456&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se registran. Paso 2: en cada uno, El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones., y no se registra.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1091 — Formato del correo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1091)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Formato del correo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los correos válidos y los inválidos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 paso 4 y excepción 4a; D-562, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar con &quot;juan.perez@gmail.com&quot; y, con otros DNI, con &quot;j_perez+gama@correo.com.ar&quot;.</td></tr><tr><td>2</td><td>Con &quot;juanperez&quot;, &quot;juan@&quot;, &quot;juan@gmail&quot;, &quot;juan@localhost&quot;, &quot;juan@[192.168.0.1]&quot; y &quot;juan perez@gmail.com&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se registran. Paso 2: en cada uno, El correo debe tener el formato nombre@dominio.extensión., y no se registra.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1092 — Reglas de la contraseña

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1092)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Reglas de la contraseña</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las reglas de CU-47 y que se informen todas las que no se cumplen.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 paso 2 y excepción 4b; D-564, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;.</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar con la contraseña &quot;Fe#2026&quot; (7 caracteres).</td></tr><tr><td>2</td><td>Con &quot;ferre#2026&quot; (sin mayúscula).</td></tr><tr><td>3</td><td>Con &quot;Ferre#gama&quot; (sin número).</td></tr><tr><td>4</td><td>Con &quot;Ferre2026&quot; (sin carácter especial).</td></tr><tr><td>5</td><td>Con &quot;ab&quot;.</td></tr><tr><td>6</td><td>Con &quot;Ñandú#2026&quot; y, con otro DNI y otro correo, &quot;Ferre 2026&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: La contraseña debe tener al menos 8 caracteres. Paso 2: La contraseña debe tener al menos una letra mayúscula. Paso 3: La contraseña debe tener al menos un número. Paso 4: La contraseña debe tener al menos un carácter especial. Paso 5: los cuatro mensajes, juntos. En los pasos 1 a 5 no se registra nada. Paso 6: la primera se registra (la Ñ es mayúscula y # es especial); la segunda se rechaza con La contraseña debe tener al menos un carácter especial. (el espacio no cuenta).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1093 — Controles de Django sobre la contraseña

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1093)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Controles de Django sobre la contraseña</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechacen las contraseñas comunes, las demasiado parecidas a los datos del usuario y las que tienen solo números.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-564, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar con la contraseña &quot;Password1!&quot;.</td></tr><tr><td>2</td><td>Con &quot;Juan.Perez@gmail.com1&quot; (casi el correo).</td></tr><tr><td>3</td><td>Con &quot;30123456&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: La contraseña es demasiado común. Paso 2: La contraseña se parece demasiado a los datos del usuario. Paso 3: La contraseña no puede tener solo números., junto con los de mayúscula y carácter especial, y La contraseña se parece demasiado a los datos del usuario. (es el DNI). No se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1094 — Varios errores a la vez

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1094)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Varios errores a la vez</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los datos inválidos se informen todos juntos, cada uno en su dato.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 excepción 4a; D-566</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar con el nombre &quot;Juan2&quot;, sin apellido, con el DNI &quot;123&quot;, el correo &quot;juan@&quot;, el teléfono &quot;123&quot;, sin dirección y con la contraseña &quot;mostrador&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informan los errores de los siete datos, cada uno en el suyo; el de la contraseña con La contraseña debe tener al menos una letra mayúscula., La contraseña debe tener al menos un número. y La contraseña debe tener al menos un carácter especial. No se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1095 — DNI y correo repetidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1095)</th></tr>
<tr><th align="left">Título</th><td colspan="2">DNI y correo repetidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se repitan el DNI ni el correo de otra cuenta, aunque esté pendiente o dada de baja, y que el correo distinga mayúsculas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 paso 5 y excepción 5; D-563, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario activo &quot;Pérez, Juan&quot; (los datos válidos), con el rol Empleado. Existe el usuario pendiente &quot;López, María&quot; (DNI 31555666, correo maria.lopez@gmail.com). Existe el usuario dado de baja &quot;Gómez, Ana&quot; (DNI 28111222, correo ana.gomez@gmail.com).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar otra cuenta con el DNI de Pérez (30123456), de López (31555666) y de Gómez (28111222), cada vez con otro correo.</td></tr><tr><td>2</td><td>Registrar otra con el correo de Pérez, de López y de Gómez, cada vez con otro DNI.</td></tr><tr><td>3</td><td>Registrar otra con el correo &quot;Juan.Perez@gmail.com&quot; y otro DNI.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Ya existe una cuenta con ese DNI. Paso 2: Ya existe una cuenta con ese correo. En los pasos 1 y 2 no se registra nada. Paso 3: se registra (el correo distingue mayúsculas).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1096 — Dos registros simultáneos con el mismo DNI o el mismo correo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1096)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dos registros simultáneos con el mismo DNI o el mismo correo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que dos registros al mismo tiempo con el mismo DNI dejen un solo registro sin confirmar y que el segundo informe el error; lo mismo con el correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y base de datos, dos conexiones), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 paso 5; D-563; D-681</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles Gerente y Empleado. Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar el registro de Pérez, Juan en una conexión, sin terminar su transacción; en otra, registrar a otra persona con el mismo DNI y otro correo; terminar la primera.</td></tr><tr><td>2</td><td>Lo mismo, con otro DNI y el mismo correo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos, el segundo registro espera a que termine el primero y después informa el error en su dato: Ya existe una cuenta pendiente de confirmación con ese DNI. o Ya existe una cuenta pendiente de confirmación con ese correo. Queda un solo registro sin confirmar con cada dato, y ninguna cuenta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1097 — El registro asigna el rol Empleado por su id

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1097)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El registro asigna el rol Empleado por su id</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el registro asigne el rol Empleado aunque se le haya cambiado el nombre, y no otro rol que se llame &quot;Empleado&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 paso 2; D-565, D-573</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Al rol Empleado se le cambió el nombre a &quot;Vendedor&quot;, y existe otro rol activo llamado &quot;Empleado&quot;. Datos válidos: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar la cuenta con los datos válidos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se registra con un solo rol: Vendedor (el que tiene el id 2).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Confirmar o rechazar un registro

#### CP-1098 — Confirmar un registro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1098)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar un registro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que confirmar active la cuenta, sin cambiar sus datos ni sus roles.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-42 pasos 3 y 4; CO-49; D-561, D-566</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario pendiente &quot;López, María&quot; (DNI 31555666, correo maria.lopez@gmail.com). Tiene el rol Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar el registro de López.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">López queda en estado Activo, con los mismos datos y el rol Empleado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1099 — Solo se confirma o se rechaza un registro pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1099)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo se confirma o se rechaza un registro pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se confirme ni se rechace una cuenta activa ni una dada de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-42 precondición; CO-48; D-566, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario activo &quot;Pérez, Juan&quot; (los datos válidos), con el rol Empleado. Existe el usuario dado de baja &quot;Gómez, Ana&quot; (DNI 28111222, correo ana.gomez@gmail.com).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar el registro de Pérez.</td></tr><tr><td>2</td><td>Confirmar el de Gómez.</td></tr><tr><td>3</td><td>Rechazar el registro de Pérez.</td></tr><tr><td>4</td><td>Rechazar el de Gómez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los cuatro: El registro no está pendiente de confirmación. No cambia nada: las cuentas siguen existiendo, sin cambios.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1100 — Rechazar un registro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1100)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Rechazar un registro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que rechazar borre la cuenta y que su DNI y su correo se puedan volver a usar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-42 secuencia alternativa 3; D-566</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario pendiente &quot;López, María&quot; (DNI 31555666, correo maria.lopez@gmail.com).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Rechazar el registro de López.</td></tr><tr><td>2</td><td>Registrar una cuenta nueva con el DNI y el correo de López.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la cuenta de López ya no existe, y los roles no cambian. Paso 2: se registra.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1102 — Confirmar y rechazar al mismo tiempo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1102)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar y rechazar al mismo tiempo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que dos operaciones sobre el mismo registro al mismo tiempo se hagan de a una y que la segunda vea lo que dejó la primera: si lo confirmó, que ya no está pendiente; si lo rechazó, que la solicitud ya no existe, sin terminar en un error del sistema.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y base de datos, dos conexiones), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-42 y su secuencia alternativa 3; D-566, D-567, D-581</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles Gerente y Empleado y el usuario pendiente &quot;López, María&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar la confirmación de López en una conexión, sin terminar; en otra, rechazar su registro; terminar la primera.</td></tr><tr><td>2</td><td>Con López pendiente otra vez: iniciar el rechazo en una conexión, sin terminar; en otra, confirmar su registro; terminar la primera (agregado por la mutación 1).</td></tr><tr><td>3</td><td>Con López pendiente otra vez: lo mismo, rechazándolo también en la otra conexión.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: El rechazo espera a que termine la confirmación y después informa El registro no está pendiente de confirmación. López queda activa. Pasos 2 y 3: la segunda operación espera a que termine el rechazo y después informa La solicitud de registro ya no existe., no un error del sistema; la cuenta de López no existe.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. Modificación

#### CP-1103 — Modificar con datos válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1103)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar con datos válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación cambie el nombre, el apellido, el teléfono y la dirección, sin los espacios de los extremos, y no el DNI ni el correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-43 pasos 4 a 6; CO-51; D-562, D-566</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario activo &quot;Pérez, Juan&quot; (los datos válidos), con el rol Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar a Pérez con el nombre &quot;&nbsp;Juan Carlos&nbsp;&quot;, el apellido &quot;&nbsp;Pérez Gil&nbsp;&quot;, el teléfono &quot;&nbsp;3875999888&nbsp;&quot; y la dirección &quot;&nbsp;Mitre 45, Salta&nbsp;&quot; (con espacios en los extremos; ampliado por la mutación 1).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pérez queda con el nombre &quot;Juan Carlos&quot;, el apellido &quot;Pérez Gil&quot;, el teléfono &quot;3875999888&quot; y la dirección &quot;Mitre 45, Salta&quot;, sin los espacios de los extremos, y el mismo DNI, correo, contraseña, roles y estado. La operación devuelve el usuario.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1104 — Modificar con datos inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1104)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar con datos inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación aplique las mismas reglas que el registro y no cambie nada si hay errores.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-43 excepciones 5a y 5b; D-562, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario activo &quot;Pérez, Juan&quot; (los datos válidos), con el rol Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar a Pérez con el nombre &quot;Juan2&quot;, sin apellido, el teléfono &quot;123&quot; y una dirección de 101 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informan los cuatro errores, cada uno en su dato. Pérez no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1105 — Solo se modifica un usuario activo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1105)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo se modifica un usuario activo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se modifique una cuenta pendiente ni una dada de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-50 precondición; D-566, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario pendiente &quot;López, María&quot; (DNI 31555666, correo maria.lopez@gmail.com). Existe el usuario dado de baja &quot;Gómez, Ana&quot; (DNI 28111222, correo ana.gomez@gmail.com).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar a López con datos válidos.</td></tr><tr><td>2</td><td>Modificar a Gómez con datos válidos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos: No se puede modificar: el usuario no está activo. No cambia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1276 — El DNI y el teléfono demasiado largos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1276)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El DNI y el teléfono demasiado largos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un DNI o un teléfono más largos que su tope en la base informen solo el mensaje de su formato, al registrar y al modificar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-43 excepción 5a; CU-47 excepción 4a; D-562, D-571, D-675</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario activo &quot;Pérez, Juan&quot; (los datos válidos), con el rol Empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Controlar un registro con los datos válidos, salvo el DNI de 16 dígitos y el teléfono de 21 dígitos.</td></tr><tr><td>2</td><td>Modificar a Pérez con el teléfono de 21 dígitos y los demás datos válidos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: en el DNI, solo El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios.; en el teléfono, solo El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones. No se registra nada. Paso 2: en el teléfono, solo El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones. Pérez no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. Roles del usuario

#### CP-1106 — Modificar los roles

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1106)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar los roles</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el usuario quede exactamente con los roles recibidos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-46 pasos 3 a 5; CO-56 a CO-58; D-565</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario activo &quot;Pérez, Juan&quot; (los datos válidos), con el rol Empleado. Existen el rol activo &quot;Cajero&quot; y el rol dado de baja &quot;Repositor&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar los roles de Pérez a Empleado y Cajero.</td></tr><tr><td>2</td><td>Modificarlos a solo Cajero.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Pérez tiene Empleado y Cajero. Paso 2: tiene solo Cajero.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1107 — Un usuario puede quedar sin roles

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1107)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un usuario puede quedar sin roles</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se le puedan quitar todos los roles a un usuario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-565</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario activo &quot;Pérez, Juan&quot; (los datos válidos), con el rol Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar los roles de Pérez a ninguno.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pérez queda sin roles y sigue activo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1108 — Roles que no se pueden asignar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1108)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Roles que no se pueden asignar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se asigne el rol de gerente ni un rol dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-46 excepción 3b; RF-21; D-565, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario activo &quot;Pérez, Juan&quot; (los datos válidos), con el rol Empleado. Existen el rol activo &quot;Cajero&quot; y el rol dado de baja &quot;Repositor&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar los roles de Pérez a Empleado y Gerente.</td></tr><tr><td>2</td><td>Modificarlos a Empleado y Repositor.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: El rol de gerente no se puede asignar. Paso 2: No se puede asignar el rol Repositor: está dado de baja. En los dos, Pérez sigue con solo Empleado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1109 — Los roles del usuario gerente no se modifican

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1109)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los roles del usuario gerente no se modifican</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que al usuario gerente no se le cambien los roles.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-46 excepción 3a; RF-21; D-565, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario gerente &quot;Gómez, Martín&quot; (DNI 25333444, correo martin.gomez@gmail.com), con el rol de gerente. Existen el rol activo &quot;Cajero&quot; y el rol dado de baja &quot;Repositor&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar los roles de Gómez, Martín a Cajero.</td></tr><tr><td>2</td><td>Modificarlos a Gerente y Cajero.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos: Los roles del usuario gerente no se pueden modificar. Sigue con solo el rol de gerente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1110 — Solo se modifican los roles de un usuario activo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1110)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo se modifican los roles de un usuario activo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se modifiquen los roles de una cuenta pendiente ni de una dada de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-565, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario pendiente &quot;López, María&quot; (DNI 31555666, correo maria.lopez@gmail.com). Existe el usuario dado de baja &quot;Gómez, Ana&quot; (DNI 28111222, correo ana.gomez@gmail.com). Existen el rol activo &quot;Cajero&quot; y el rol dado de baja &quot;Repositor&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar los roles de López a Cajero.</td></tr><tr><td>2</td><td>Modificar los de Gómez a Cajero.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos: No se pueden modificar los roles: el usuario no está activo. No cambian.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1111 — Revocar un rol a todos los usuarios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1111)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Revocar un rol a todos los usuarios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el punto de contacto le quite el rol a todos los que lo tienen, sin tocar sus otros roles ni a los demás usuarios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-72 paso 4; CO-80; D-569</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existen el rol activo &quot;Cajero&quot; y el rol dado de baja &quot;Repositor&quot;. Pérez tiene Empleado y Cajero; &quot;Ruiz, Ana&quot; (activa) tiene solo Cajero; &quot;Sosa, Luis&quot; (activo) tiene solo Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revocar el rol Cajero.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pérez queda con Empleado; Ruiz, sin roles; Sosa, con Empleado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 5. Baja

#### CP-1112 — Dar de baja un usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1112)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dar de baja un usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la baja sea lógica: el estado pasa a Inactivo y la baja a verdadero, y se conservan los datos y los roles.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-44 paso 5; CO-53; D-561, D-566</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario activo &quot;Pérez, Juan&quot; (los datos válidos), con el rol Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja a Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pérez queda en estado Inactivo y dado de baja, con sus datos, su contraseña y el rol Empleado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1113 — El usuario gerente no se da de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1113)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El usuario gerente no se da de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la baja del usuario gerente se rechace.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-21; D-566, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario gerente &quot;Gómez, Martín&quot; (DNI 25333444, correo martin.gomez@gmail.com), con el rol de gerente.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja a Gómez, Martín.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa El usuario gerente no se puede dar de baja. Sigue activo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1114 — Solo se da de baja un usuario activo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1114)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo se da de baja un usuario activo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se dé de baja una cuenta pendiente ni una ya dada de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-53; D-566, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario pendiente &quot;López, María&quot; (DNI 31555666, correo maria.lopez@gmail.com). Existe el usuario dado de baja &quot;Gómez, Ana&quot; (DNI 28111222, correo ana.gomez@gmail.com).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja a López.</td></tr><tr><td>2</td><td>Dar de baja a Gómez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos: No se puede dar de baja: el usuario no está activo. No cambia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1115 — Operaciones simultáneas sobre el mismo usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1115)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Operaciones simultáneas sobre el mismo usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la baja y otra operación sobre el mismo usuario al mismo tiempo se hagan de a una, y que la segunda vea la baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y base de datos, dos conexiones), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-43; CU-44; D-567</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles Gerente y Empleado y el usuario activo &quot;Pérez, Juan&quot;, con el rol Empleado.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar la baja de Pérez en una conexión, sin terminar; en otra, darlo de baja; terminar la primera.</td></tr><tr><td>2</td><td>Con Pérez activo otra vez: lo mismo, modificándolo en la otra conexión con el nombre &quot;Juan Carlos&quot;.</td></tr><tr><td>3</td><td>Con Pérez activo otra vez: lo mismo, modificando sus roles a ninguno.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los tres pasos, la segunda operación espera a que termine la primera y después informa que el usuario no está activo (No se puede dar de baja: el usuario no está activo.; No se puede modificar: el usuario no está activo.; No se pueden modificar los roles: el usuario no está activo.). Pérez queda dado de baja, con el nombre Juan y el rol Empleado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 6. El gerente inicial

#### CP-1116 — Crear el gerente inicial

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1116)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Crear el gerente inicial</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el comando de Django para crear el superusuario cree el usuario gerente: activo, con el rol de gerente y acceso al admin.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; RF-21; D-568</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el superusuario con los datos de Gómez, Martín (DNI 25333444, correo martin.gomez@gmail.com, teléfono 3874000111, dirección &quot;España 300, Salta&quot;, contraseña &quot;Gerente#2026&quot;).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Queda el usuario Gómez, Martín, en estado Activo, no dado de baja, con el rol de gerente como único rol, con acceso al admin, y la contraseña reconocida.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1117 — Hay un solo usuario gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1117)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Hay un solo usuario gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se cree un segundo usuario gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-21; D-568, D-571</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario gerente &quot;Gómez, Martín&quot; (DNI 25333444, correo martin.gomez@gmail.com), con el rol de gerente.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear otro superusuario con otros datos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa Ya existe el usuario gerente. No se crea.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 7. Integridad en la base

#### CP-1118 — DNI y correo únicos en la base

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1118)</th></tr>
<tr><th align="left">Título</th><td colspan="2">DNI y correo únicos en la base</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la base rechace dos usuarios con el mismo DNI o el mismo correo aunque se guarden sin validar, y que admita el mismo correo con otras mayúsculas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional; D-563</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existe el usuario activo &quot;Pérez, Juan&quot; (los datos válidos), con el rol Empleado.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar sin validar otro usuario con el DNI 30123456.</td></tr><tr><td>2</td><td>Guardar sin validar otro con el correo juan.perez@gmail.com.</td></tr><tr><td>3</td><td>Guardar sin validar otro con el correo Juan.Perez@gmail.com.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: la base lo rechaza. Paso 3: la base lo acepta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1119 — Estado y baja coherentes en la base

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1119)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Estado y baja coherentes en la base</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la base rechace un usuario dado de baja que no esté Inactivo, y uno Inactivo que no esté dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-561</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar sin validar un usuario dado de baja en estado Activo.</td></tr><tr><td>2</td><td>Guardar sin validar uno en estado Inactivo, no dado de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos, la base lo rechaza.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1120 — Datos obligatorios en la base

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1120)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos obligatorios en la base</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la base rechace un usuario sin alguno de sus datos obligatorios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional; D-560</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar sin validar un usuario sin cada uno de los datos (nombre, apellido, DNI, correo, teléfono, dirección y contraseña), de a uno.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso, la base lo rechaza.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 8. Permisos desde la base

#### CP-1126 — Los permisos del gerente y del empleado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1126)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los permisos del gerente y del empleado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el gerente tenga todos los permisos y el empleado todos menos el de modificar la fórmula.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (servicio), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; RF-21; D-539, D-574, D-1284</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los permisos y los roles iniciales (Gerente, con todos los permisos, y Empleado, con todos menos el de modificar la fórmula). Existen el usuario gerente (activo, con el rol de gerente) y un usuario activo con el rol Empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar cada uno de los 41 permisos para el gerente.</td></tr><tr><td>2</td><td>Consultarlos para el empleado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: todos sí. Paso 2: todos sí, menos `inventario.modificar_formula` y los de alta, modificación y baja de proveedores (D-817) el de realizar consultas de disponibilidad (D-888, en <a href="../../Proveedores/pruebas/PRUEBAS_proveedores_pantallas.md">PRUEBAS_proveedores_pantallas.md</a>) y el de modificar el precio en masa (D-1284, en <a href="../../Inventario/pruebas/PRUEBAS_inventario_precio_en_masa.md">PRUEBAS_inventario_precio_en_masa.md</a>).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1127 — Sin el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1127)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no tengan el permiso un usuario cuyo rol no lo tiene, uno sin roles, nadie con un permiso que no existe, ni alguien sin sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (servicio), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-574, D-580</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los permisos y los roles iniciales (Gerente, con todos los permisos, y Empleado, con todos menos el de modificar la fórmula). Existen un usuario activo con el rol &quot;Cajero&quot;, que solo tiene el permiso `ventas.ver_ventas`, un usuario activo sin roles y el usuario gerente (activo, con el rol de gerente).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar `inventario.alta_marca` para el cajero.</td></tr><tr><td>2</td><td>Consultar `ventas.ver_ventas` para el usuario sin roles.</td></tr><tr><td>3</td><td>Consultar un permiso que no existe para el gerente.</td></tr><tr><td>4</td><td>Consultar `ventas.ver_ventas` sin sesión.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los cuatro resultados son negativos. El cajero sí tiene `ventas.ver_ventas`.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1128 — Solo un usuario activo tiene permisos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1128)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo un usuario activo tiene permisos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una cuenta pendiente o dada de baja no tenga permisos, aunque tenga roles.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (servicio), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-49 paso 5; RF-18; D-574</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los permisos y los roles iniciales (Gerente, con todos los permisos, y Empleado, con todos menos el de modificar la fórmula). Existen un usuario pendiente con el rol Empleado y uno dado de baja con el rol Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar `ventas.ver_ventas` para cada uno.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos resultados son negativos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1129 — Solo cuentan los roles activos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1129)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo cuentan los roles activos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un rol dado de baja no dé permisos, aunque el usuario lo tenga.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (servicio), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-21; D-574</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los permisos y los roles iniciales (Gerente, con todos los permisos, y Empleado, con todos menos el de modificar la fórmula). Existe un usuario activo con el rol &quot;Cajero&quot; (permiso `ventas.ver_ventas`); el rol Cajero se dio de baja directamente en la base, sin revocarlo.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar `ventas.ver_ventas` para el usuario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El resultado es negativo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1130 — Varios roles suman sus permisos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1130)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Varios roles suman sus permisos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un usuario con varios roles tenga los permisos de todos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (servicio), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-574</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los permisos y los roles iniciales (Gerente, con todos los permisos, y Empleado, con todos menos el de modificar la fórmula). Existen los roles &quot;Cajero&quot; (permiso `ventas.ver_ventas`) y &quot;Repositor&quot; (permiso `inventario.ver_inventario`), y un usuario activo con los dos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar `ventas.ver_ventas`, `inventario.ver_inventario` e `inventario.alta_producto` para el usuario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Sí, sí y no.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1131 — Los cambios se aplican en el momento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1131)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los cambios se aplican en el momento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que asignar o revocar un rol, o darlo de baja, cambie los permisos del usuario en la consulta siguiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (servicio), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-21 (condición de verificación); CU-46 postcondición; D-574</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los permisos y los roles iniciales (Gerente, con todos los permisos, y Empleado, con todos menos el de modificar la fórmula). Existen un usuario activo con el rol &quot;Cajero&quot;, que solo tiene el permiso `ventas.ver_ventas` y el rol &quot;Anulador&quot; (permiso `ventas.anular_venta`).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar `ventas.anular_venta` para el cajero.</td></tr><tr><td>2</td><td>Modificar sus roles a Cajero y Anulador, y volver a consultar.</td></tr><tr><td>3</td><td>Dar de baja el rol Anulador, y volver a consultar.</td></tr><tr><td>4</td><td>Modificar sus roles a ninguno, y consultar `ventas.ver_ventas`.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no. Paso 2: sí. Paso 3: no. Paso 4: no.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1132 — Quién es el gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1132)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Quién es el gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que solo el usuario activo con el rol de gerente sea el gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (servicio), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-21; D-575</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los permisos y los roles iniciales (Gerente, con todos los permisos, y Empleado, con todos menos el de modificar la fórmula). Existen el usuario gerente (activo, con el rol de gerente), un usuario activo con el rol Empleado y un usuario activo sin roles. Para el paso 3, un usuario pendiente con el rol de gerente, guardado directamente en la base (por las operaciones no puede existir).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Preguntar si cada uno es el gerente.</td></tr><tr><td>2</td><td>Preguntarlo sin sesión.</td></tr><tr><td>3</td><td>Preguntar si el usuario pendiente con el rol de gerente es el gerente (paso agregado por la mutación 1).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el gerente, sí; el empleado y el usuario sin roles, no. Paso 2: no. Paso 3: no.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 9. Lo que usa al gerente y a los permisos

#### CP-1133 — El grupo Administración del menú, solo para el gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1133)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El grupo Administración del menú, solo para el gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el grupo &quot;Administración&quot; del menú lateral aparezca solo para el gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y servicio), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-21; D-576</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los permisos y los roles iniciales (Gerente, con todos los permisos, y Empleado, con todos menos el de modificar la fórmula). Existen el usuario gerente (activo, con el rol de gerente) y un usuario activo con el rol Empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Como gerente, pedir la pantalla del inventario.</td></tr><tr><td>2</td><td>Como empleado, pedirla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el menú tiene el grupo &quot;Administración&quot;. Paso 2: no lo tiene.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1134 — El historial del producto pide el permiso de ver el inventario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1134)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El historial del producto pide el permiso de ver el inventario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el historial de un producto solo lo vea quien tiene el permiso de ver el inventario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y servicio), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-120; D-291; D-577</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los permisos y los roles iniciales (Gerente, con todos los permisos, y Empleado, con todos menos el de modificar la fórmula). Existen un usuario activo con el rol Empleado y un usuario activo con el rol &quot;Cajero&quot;, que solo tiene el permiso `ventas.ver_ventas`. Existe el producto empaquetado &quot;Tornillo 6x40&quot;, con su historial.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Como empleado, pedir el historial del producto.</td></tr><tr><td>2</td><td>Como cajero, pedirlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se muestra el historial. Paso 2: la ventana de aviso informa No tiene acceso al inventario., sin el historial.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 10. El registro sin confirmar

#### CP-1281 — Registrar guarda un registro sin confirmar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1281)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Registrar guarda un registro sin confirmar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que registrar guarde el registro sin confirmar con los datos, la contraseña cifrada y la fecha y hora, sin dar de alta ninguna cuenta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-680; D-681</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj está fijo en el 12/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los permisos y los roles iniciales (Gerente, con el usuario gerente, y Empleado). Datos del registro de Juan Pérez: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar con los datos de Juan Pérez, con espacios al principio y al final del nombre y de la dirección.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Existe un registro &quot;Sin confirmar&quot; con Juan, Pérez, 30123456, juan.perez@gmail.com, 3874123456 y &quot;Av. Belgrano 1250, Salta&quot; (sin los espacios), la fecha y hora 12/11/2026 10:00 y la contraseña cifrada (no es &quot;Ferre#2026&quot;, pero se puede comprobar con ella). No existe ninguna cuenta de usuario nueva.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1282 — Los controles del registro, en orden

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1282)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los controles del registro, en orden</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que primero se controlen las reglas y las cuentas existentes y después los registros sin confirmar, y que un registro vencido no bloquee.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-563; D-681</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj está fijo en el 12/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los permisos y los roles iniciales (Gerente, con el usuario gerente, y Empleado). Datos del registro de Juan Pérez: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;. Existe además la cuenta dada de baja de Ana López (DNI 28111222, ana@gama.com).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar con el DNI &quot;30.123.456&quot; y la contraseña &quot;corta&quot;.</td></tr><tr><td>2</td><td>Registrar a Juan Pérez. Después, registrar a otra persona con el DNI 30123456 y el correo otro@gmail.com, y a otra con el DNI 31000111 y el correo juan.perez@gmail.com.</td></tr><tr><td>3</td><td>Registrar a otra persona con el DNI 28111222 (el de Ana) y el correo juan.perez@gmail.com.</td></tr><tr><td>4</td><td>A las 11:01 (pasada la hora, sin que corra la tarea), registrar otra vez a Juan Pérez.</td></tr><tr><td>5</td><td>Con el registro sin confirmar de Juan Pérez de las 11:01, dar de alta por otro medio una cuenta con el DNI 30123456 y registrar a otra persona con ese DNI (agregado por la mutación 18 de usuarios, aprobado por el autor, 12/11/2026).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza con el mensaje del formato del DNI y los de la contraseña, cada uno en su dato, y no se guarda nada. Paso 2: el primero queda guardado; el segundo se rechaza con &quot;Ya existe una cuenta pendiente de confirmación con ese DNI.&quot; en el DNI y el tercero con &quot;Ya existe una cuenta pendiente de confirmación con ese correo.&quot; en el correo. Paso 3: el DNI informa &quot;Ya existe una cuenta con ese DNI.&quot; (la cuenta existente se controla primero) y el correo, &quot;Ya existe una cuenta pendiente de confirmación con ese correo.&quot;. Paso 4: se acepta: el registro de las 10:00 queda &quot;Vencido&quot; y el nuevo, &quot;Sin confirmar&quot;. Paso 5: el DNI informa &quot;Ya existe una cuenta con ese DNI.&quot;, no el de pendiente de confirmación (la cuenta existente se controla primero). En los rechazos no se guarda ningún registro nuevo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1283 — Registrar y confirmar el registro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1283)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Registrar y confirmar el registro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un código válido dé de alta la cuenta pendiente con los datos del registro, el rol Empleado, la contraseña cifrada y el tema claro, y la devuelva; y que un código que no vale no dé de alta nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-47 pasos 2 a 6; CO-60; RF-18; RNF-13; RNF-14; D-560, D-561, D-564, D-565, D-566, D-570, D-680, D-682</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj está fijo en el 12/11/2026 a las 10:00 (pasos 1 a 5).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los permisos y los roles iniciales (Gerente, con el usuario gerente, y Empleado). Datos del registro de Juan Pérez: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;. Juan Pérez se registró a las 10:00.</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:59, confirmar con el código del registro.</td></tr><tr><td>2</td><td>Confirmar otra vez con el mismo código.</td></tr><tr><td>3</td><td>Registrar a María López a las 10:00 y confirmar su código a las 11:01.</td></tr><tr><td>4</td><td>Confirmar con el código de Juan alterado en un carácter, y con un texto cualquiera.</td></tr><tr><td>5</td><td>Registrar a Carlos Benítez; antes de confirmar, darle al registro el estado &quot;Vencido&quot; y confirmar con su código.</td></tr><tr><td>6</td><td>En otra situación inicial, sin registros y sin el reloj fijo: registrar a Juan Pérez con los datos del registro y confirmar con el código.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: existe la cuenta de Juan Pérez, &quot;Pendiente&quot;, con los datos del registro, el rol Empleado y la contraseña &quot;Ferre#2026&quot;; el registro queda &quot;Confirmado&quot;. Pasos 2 a 5: se rechaza con &quot;El enlace de confirmación no es válido o venció. Regístrese nuevamente.&quot; y no se da de alta ninguna cuenta más; en el paso 3, el registro de María queda &quot;Vencido&quot;. En el paso 2, el registro de Juan sigue &quot;Confirmado&quot; (agregado por la mutación 18 de usuarios, aprobado por el autor, 12/11/2026). Paso 6: la confirmación devuelve la cuenta registrada, que es la única cuenta: &quot;Pendiente&quot;, no dada de baja, con los datos del registro, el rol Empleado como único rol y el tema claro; la contraseña guardada no es el texto &quot;Ferre#2026&quot;, pero se reconoce como correcta, y &quot;otra&quot; no.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1284 — El vencimiento de los registros

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1284)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El vencimiento de los registros</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se venzan solo los registros sin confirmar con más de una hora, y que la tarea corra cada 5 minutos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-683</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj está fijo en el 12/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los permisos y los roles iniciales (Gerente, con el usuario gerente, y Empleado). Datos del registro de Juan Pérez: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;. Hay registros sin confirmar de las 9:30 y de las 8:59, uno confirmado de las 8:00 y uno vencido de las 7:00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Vencer los registros a las 10:00.</td></tr><tr><td>2</td><td>Revisar las tareas programadas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: solo el de las 8:59 pasa a &quot;Vencido&quot;; los demás no cambian. Paso 2: la tarea de vencer los registros está programada una sola vez, cada 5 minutos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1285 — La base admite un solo registro sin confirmar por DNI y por correo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1285)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La base admite un solo registro sin confirmar por DNI y por correo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la base rechace un segundo registro sin confirmar con el mismo DNI o el mismo correo, aunque no pase por los controles, y que admita repetidos confirmados y vencidos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-681</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj está fijo en el 12/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los permisos y los roles iniciales (Gerente, con el usuario gerente, y Empleado). Datos del registro de Juan Pérez: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan@gama.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar, sin los controles, dos registros sin confirmar con el DNI 30123456 (y distinto correo).</td></tr><tr><td>2</td><td>Guardar, sin los controles, dos registros sin confirmar con el correo juan@gama.com (y distinto DNI).</td></tr><tr><td>3</td><td>Guardar, sin los controles, un registro vencido, uno confirmado y uno sin confirmar con el DNI 30123456 y el correo juan@gama.com.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: la base rechaza el segundo. Paso 3: la base acepta los tres.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 11. La cuenta vinculada a Google

#### CP-1291 — Registrar con Google da de alta la cuenta pendiente vinculada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1291)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Registrar con Google da de alta la cuenta pendiente vinculada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que registrar con Google dé de alta la cuenta pendiente con el rol Empleado, el identificador de Google y sin contraseña propia.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-48 paso 7; CO-63; D-690; D-691</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los permisos y los roles iniciales. Datos de Google: identificador &quot;google-123&quot;, nombre &quot;Juan&quot;, apellido &quot;Pérez&quot; y correo &quot;juan.perez@gmail.com&quot;. Datos que completa: DNI &quot;30123456&quot;, teléfono &quot;3874123456&quot; y dirección &quot;Av. Belgrano 1250, Salta&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar con Google con esos datos, con espacios al principio y al final del nombre y de la dirección.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Existe la cuenta de Juan Pérez, &quot;Pendiente&quot;, no dada de baja, con el rol Empleado, el identificador &quot;google-123&quot;, los datos sin los espacios y una contraseña inutilizable (ninguna contraseña la valida). No se guarda ningún registro en la tabla Registro.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1292 — Los controles del registro con Google

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1292)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los controles del registro con Google</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las reglas de los datos, las cuentas existentes, la cuenta de Google ya registrada y los registros sin confirmar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-48 excepción 6; D-563; D-681; D-691</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los permisos y los roles iniciales. Datos de Google: identificador &quot;google-123&quot;, nombre &quot;Juan&quot;, apellido &quot;Pérez&quot; y correo &quot;juan.perez@gmail.com&quot;. Datos que completa: DNI &quot;30123456&quot;, teléfono &quot;3874123456&quot; y dirección &quot;Av. Belgrano 1250, Salta&quot;.</td></tr>
<tr><th rowspan="8" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar con Google con el DNI &quot;30.123.456&quot; y el teléfono &quot;123&quot;.</td></tr><tr><td>2</td><td>Con una cuenta existente (con contraseña) con el correo juan.perez@gmail.com, registrar con Google.</td></tr><tr><td>3</td><td>Con una cuenta existente con el DNI 30123456 y otro correo, registrar con Google.</td></tr><tr><td>4</td><td>Con un registro sin confirmar de otra persona con el DNI 30123456, registrar con Google.</td></tr><tr><td>5</td><td>Con un registro sin confirmar con el correo juan.perez@gmail.com y otro DNI, registrar con Google.</td></tr><tr><td>6</td><td>Registrar con Google otra vez con el identificador &quot;google-123&quot; (otro correo y otro DNI).</td></tr><tr><td>7</td><td>Registrar con Google otra vez con el identificador &quot;google-123&quot;, otro correo y el DNI 30123456 (el de la cuenta ya registrada) (agregado por la mutación 20 de usuarios, aprobado por el autor, 12/11/2026).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza con el mensaje del formato del DNI y el del teléfono, cada uno en su dato. Paso 2: &quot;Ya existe una cuenta con ese correo. Inicie sesión con su contraseña y vincule Google desde Mi cuenta.&quot; en el correo. Paso 3: &quot;Ya existe una cuenta con ese DNI.&quot; Paso 4: &quot;Ya existe una cuenta pendiente de confirmación con ese DNI.&quot; Paso 5: se acepta, y ese registro sin confirmar queda &quot;Vencido&quot;. Pasos 6 y 7: solo &quot;Esa cuenta de Google ya está registrada. Inicie sesión con Google.&quot; En los rechazos no se da de alta ninguna cuenta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1293 — La base no repite la cuenta de Google

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1293)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La base no repite la cuenta de Google</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la base rechace dos cuentas con el mismo identificador de Google, aunque no pasen por los controles, y admita varias sin identificador.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-690</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los permisos y los roles iniciales. Datos de Google: identificador &quot;google-123&quot;, nombre &quot;Juan&quot;, apellido &quot;Pérez&quot; y correo &quot;juan.perez@gmail.com&quot;. Datos que completa: DNI &quot;30123456&quot;, teléfono &quot;3874123456&quot; y dirección &quot;Av. Belgrano 1250, Salta&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar, sin los controles, dos cuentas con el identificador &quot;google-123&quot; (distinto DNI y correo).</td></tr><tr><td>2</td><td>Guardar, sin los controles, dos cuentas sin identificador de Google.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la base rechaza la segunda. Paso 2: la base acepta las dos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 12. Reactivación

#### CP-1348 — Reactivar un usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1348)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Reactivar un usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la reactivación deje la cuenta activa, con sus datos, su contraseña y sus roles.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-128 paso 4 y postcondición; CO-139; DSD CO-139; D-749</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado) y el rol &quot;Cajero&quot;. Existen el usuario activo &quot;Pérez, Juan&quot; (los datos válidos), con el rol Empleado; el usuario &quot;López, María&quot;, pendiente; y el usuario &quot;Gómez, Ana&quot;, dado de baja (estado Inactivo), con los roles Empleado y Cajero.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Reactivar a Gómez, Ana.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Gómez, Ana queda en estado Activo y sin la baja, con sus datos, su contraseña y los roles Empleado y Cajero.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1349 — Solo se reactiva un usuario dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1349)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo se reactiva un usuario dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se reactive una cuenta pendiente ni una activa.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-138 precondición; DSD CO-138; D-749</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado) y el rol &quot;Cajero&quot;. Existen el usuario activo &quot;Pérez, Juan&quot; (los datos válidos), con el rol Empleado; el usuario &quot;López, María&quot;, pendiente; y el usuario &quot;Gómez, Ana&quot;, dado de baja (estado Inactivo), con los roles Empleado y Cajero.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Reactivar a López, María.</td></tr><tr><td>2</td><td>Reactivar a Pérez, Juan.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos: El usuario no está dado de baja. No cambia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1350 — Un rol dado de baja no vuelve

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1350)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un rol dado de baja no vuelve</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el usuario vuelva solo con los roles que todavía tiene: un rol dado de baja mientras estaba inactivo no vuelve.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-749</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado) y el rol &quot;Cajero&quot;. Existen el usuario activo &quot;Pérez, Juan&quot; (los datos válidos), con el rol Empleado; el usuario &quot;López, María&quot;, pendiente; y el usuario &quot;Gómez, Ana&quot;, dado de baja (estado Inactivo), con los roles Empleado y Cajero.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja el rol Cajero.</td></tr><tr><td>2</td><td>Reactivar a Gómez, Ana.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Gómez, Ana queda activa, solo con el rol Empleado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1351 — La reactivación relee el usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1351)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La reactivación relee el usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la reactivación controle el estado actual del usuario, no el que se leyó antes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-749</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado) y el rol &quot;Cajero&quot;. Existen el usuario activo &quot;Pérez, Juan&quot; (los datos válidos), con el rol Empleado; el usuario &quot;López, María&quot;, pendiente; y el usuario &quot;Gómez, Ana&quot;, dado de baja (estado Inactivo), con los roles Empleado y Cajero.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer a Gómez, Ana; mientras tanto, otro usuario la reactiva; reactivar el usuario leído.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa El usuario no está dado de baja. Gómez, Ana queda activa.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 13. La vinculación con Google

#### CP-1362 — Vincular la cuenta de Google

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1362)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Vincular la cuenta de Google</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la vinculación guarde la cuenta de Google sin cambiar los demás datos, aunque el correo de Google sea otro.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-129 paso 6 y postcondición; CO-142; DSD CO-142; D-753</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existen el usuario activo &quot;Pérez, Juan&quot; (los datos válidos, correo juan.perez@gmail.com), con el rol Empleado y sin cuenta de Google vinculada, y el usuario activo &quot;Díaz, Laura&quot; (correo laura.diaz@gmail.com), vinculado a la cuenta de Google &quot;google-laura&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Vincular a Pérez, Juan la cuenta de Google &quot;google-juan&quot;, con el correo juan.personal@gmail.com.</td></tr><tr><td>2</td><td>Con otra base igual, vincularle &quot;google-juan&quot; con su propio correo, juan.perez@gmail.com.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos: Pérez, Juan queda vinculado a &quot;google-juan&quot;, con sus datos, su correo juan.perez@gmail.com, su contraseña y su rol sin cambios.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1363 — Lo que impide la vinculación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1363)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que impide la vinculación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se vincule una cuenta ya vinculada, una cuenta de Google de otra cuenta ni un correo de Google de otra cuenta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-140 y CO-141 precondiciones; D-753</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existen el usuario activo &quot;Pérez, Juan&quot; (los datos válidos, correo juan.perez@gmail.com), con el rol Empleado y sin cuenta de Google vinculada, y el usuario activo &quot;Díaz, Laura&quot; (correo laura.diaz@gmail.com), vinculado a la cuenta de Google &quot;google-laura&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Vincular a Díaz, Laura la cuenta de Google &quot;google-otra&quot;, con el correo otra@gmail.com.</td></tr><tr><td>2</td><td>Vincular a Pérez, Juan &quot;google-laura&quot;, con el correo otra@gmail.com.</td></tr><tr><td>3</td><td>Vincular a Pérez, Juan &quot;google-juan&quot;, con el correo laura.diaz@gmail.com.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Su cuenta ya está vinculada a una cuenta de Google. Paso 2: Esa cuenta de Google ya está vinculada a otra cuenta. Paso 3: El correo de esa cuenta de Google pertenece a otra cuenta del sistema. En ninguno cambia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1364 — La vinculación relee el usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1364)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La vinculación relee el usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la vinculación controle el estado actual del usuario, no el que se leyó antes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-753</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Existen el usuario activo &quot;Pérez, Juan&quot; (los datos válidos, correo juan.perez@gmail.com), con el rol Empleado y sin cuenta de Google vinculada, y el usuario activo &quot;Díaz, Laura&quot; (correo laura.diaz@gmail.com), vinculado a la cuenta de Google &quot;google-laura&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer a Pérez, Juan; mientras tanto, se le vincula &quot;google-juan&quot;; vincular al usuario leído &quot;google-otra&quot;, con el correo otra@gmail.com.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa Su cuenta ya está vinculada a una cuenta de Google. Pérez, Juan sigue vinculado a &quot;google-juan&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 14. Caja blanca de las operaciones (D-924)

#### CP-1653 — Al confirmar, ya existe una cuenta con el DNI o el correo del registro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1653)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar, ya existe una cuenta con el DNI o el correo del registro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si mientras tanto se creó por otro medio una cuenta con el DNI o el correo del registro, la confirmación se rechace, el registro pase a Vencido y no se dé de alta ninguna cuenta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja blanca (camino 25 del registro)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-563, D-682, D-924</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj está fijo en el 12/11/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los roles iniciales (Gerente y Empleado). Datos del registro de Juan Pérez: nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot; y contraseña &quot;Ferre#2026&quot;. Juan Pérez se registró a las 10:00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Se crea por otro medio una cuenta activa con el DNI 30123456 (y otro correo); a las 10:30, confirmar con el código del registro de Juan.</td></tr><tr><td>2</td><td>En otra situación inicial, lo mismo, con una cuenta con el correo juan.perez@gmail.com (y otro DNI).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos se rechaza con &quot;El enlace de confirmación no es válido o venció. Regístrese nuevamente.&quot;, el registro de Juan pasa a &quot;Vencido&quot; y la única cuenta es la creada por otro medio.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1654 — Dos registros con Google al mismo tiempo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1654)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dos registros con Google al mismo tiempo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si dos registros con Google llegan a la vez con la misma cuenta de Google o con el mismo DNI, la base rechace el segundo y se informe el mismo error que sin la carrera, no un error de la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y base de datos, dos conexiones), caja blanca (caminos 22 y 23 del registro con Google)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-48 excepción 6; D-563, D-691, D-924</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles Gerente y Empleado. Datos del registro con Google de Juan Pérez: cuenta de Google &quot;google-123&quot;, nombre &quot;Juan&quot;, apellido &quot;Pérez&quot;, DNI &quot;30123456&quot;, correo &quot;juan.perez@gmail.com&quot;, teléfono &quot;3874123456&quot;, dirección &quot;Av. Belgrano 1250, Salta&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar el registro con Google de Juan Pérez en una conexión, sin terminar su transacción; en otra, registrar con la misma cuenta de Google, otro DNI (32000000) y otro correo (otro@gmail.com); terminar la primera.</td></tr><tr><td>2</td><td>En otra situación inicial, lo mismo, con otra cuenta de Google (google-456), el mismo DNI y otro correo (otro@gmail.com).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos, el segundo registro espera a que termine el primero y después informa: en el paso 1, &quot;Esa cuenta de Google ya está registrada. Inicie sesión con Google.&quot;; en el paso 2, &quot;Ya existe una cuenta con ese DNI.&quot;. Queda una sola cuenta, la de Juan Pérez.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

### 4.1 Casos en orden numérico

| CP | Título | Sección |
|---|---|---|
| CP-1084 | Se quitan los espacios de los extremos | 1 |
| CP-1085 | Datos obligatorios | 1 |
| CP-1086 | Letras admitidas en el nombre y el apellido | 1 |
| CP-1087 | Caracteres no admitidos en el nombre y el apellido | 1 |
| CP-1088 | Largos máximos | 1 |
| CP-1089 | Formato del DNI | 1 |
| CP-1090 | Formato del teléfono | 1 |
| CP-1091 | Formato del correo | 1 |
| CP-1092 | Reglas de la contraseña | 1 |
| CP-1093 | Controles de Django sobre la contraseña | 1 |
| CP-1094 | Varios errores a la vez | 1 |
| CP-1095 | DNI y correo repetidos | 1 |
| CP-1096 | Dos registros simultáneos con el mismo DNI o el mismo correo | 1 |
| CP-1097 | El registro asigna el rol Empleado por su id | 1 |
| CP-1098 | Confirmar un registro | 2 |
| CP-1099 | Solo se confirma o se rechaza un registro pendiente | 2 |
| CP-1100 | Rechazar un registro | 2 |
| CP-1102 | Confirmar y rechazar al mismo tiempo | 2 |
| CP-1276 | El DNI y el teléfono demasiado largos | 3 |
| CP-1103 | Modificar con datos válidos | 3 |
| CP-1104 | Modificar con datos inválidos | 3 |
| CP-1105 | Solo se modifica un usuario activo | 3 |
| CP-1106 | Modificar los roles | 4 |
| CP-1107 | Un usuario puede quedar sin roles | 4 |
| CP-1108 | Roles que no se pueden asignar | 4 |
| CP-1109 | Los roles del usuario gerente no se modifican | 4 |
| CP-1110 | Solo se modifican los roles de un usuario activo | 4 |
| CP-1111 | Revocar un rol a todos los usuarios | 4 |
| CP-1112 | Dar de baja un usuario | 5 |
| CP-1113 | El usuario gerente no se da de baja | 5 |
| CP-1114 | Solo se da de baja un usuario activo | 5 |
| CP-1115 | Operaciones simultáneas sobre el mismo usuario | 5 |
| CP-1116 | Crear el gerente inicial | 6 |
| CP-1117 | Hay un solo usuario gerente | 6 |
| CP-1118 | DNI y correo únicos en la base | 7 |
| CP-1119 | Estado y baja coherentes en la base | 7 |
| CP-1120 | Datos obligatorios en la base | 7 |
| CP-1126 | Los permisos del gerente y del empleado | 8 |
| CP-1127 | Sin el permiso | 8 |
| CP-1128 | Solo un usuario activo tiene permisos | 8 |
| CP-1129 | Solo cuentan los roles activos | 8 |
| CP-1130 | Varios roles suman sus permisos | 8 |
| CP-1131 | Los cambios se aplican en el momento | 8 |
| CP-1132 | Quién es el gerente | 8 |
| CP-1133 | El grupo Administración del menú, solo para el gerente | 9 |
| CP-1134 | El historial del producto pide el permiso de ver el inventario | 9 |
| CP-1281 | Registrar guarda un registro sin confirmar | 10 |
| CP-1282 | Los controles del registro, en orden | 10 |
| CP-1283 | Registrar y confirmar el registro | 10 |
| CP-1284 | El vencimiento de los registros | 10 |
| CP-1285 | La base admite un solo registro sin confirmar por DNI y por correo | 10 |
| CP-1291 | Registrar con Google da de alta la cuenta pendiente vinculada | 11 |
| CP-1292 | Los controles del registro con Google | 11 |
| CP-1293 | La base no repite la cuenta de Google | 11 |
| CP-1348 | Reactivar un usuario | 12 |
| CP-1349 | Solo se reactiva un usuario dado de baja | 12 |
| CP-1350 | Un rol dado de baja no vuelve | 12 |
| CP-1351 | La reactivación relee el usuario | 12 |
| CP-1362 | Vincular la cuenta de Google | 13 |
| CP-1363 | Lo que impide la vinculación | 13 |
| CP-1364 | La vinculación relee el usuario | 13 |
| CP-1653 | Al confirmar, ya existe una cuenta con el DNI o el correo del registro | 14 |
| CP-1654 | Dos registros con Google al mismo tiempo | 14 |

### 4.2 Sección → casos

| Sección | CP |
|---|---|
| 1. Registro | CP-1084, CP-1085, CP-1086, CP-1087, CP-1088, CP-1089, CP-1090, CP-1091, CP-1092, CP-1093, CP-1094, CP-1095, CP-1096, CP-1097 |
| 2. Confirmar o rechazar un registro | CP-1098, CP-1099, CP-1100, CP-1102 |
| 3. Modificación | CP-1103, CP-1104, CP-1105, CP-1276 |
| 4. Roles del usuario | CP-1106, CP-1107, CP-1108, CP-1109, CP-1110, CP-1111 |
| 5. Baja | CP-1112, CP-1113, CP-1114, CP-1115 |
| 6. El gerente inicial | CP-1116, CP-1117 |
| 7. Integridad en la base | CP-1118, CP-1119, CP-1120 |
| 8. Permisos desde la base | CP-1126, CP-1127, CP-1128, CP-1129, CP-1130, CP-1131, CP-1132 |
| 9. Lo que usa al gerente y a los permisos | CP-1133, CP-1134 |
| 10. El registro sin confirmar | CP-1281, CP-1282, CP-1283, CP-1284, CP-1285 |
| 11. La cuenta vinculada a Google | CP-1291, CP-1292, CP-1293 |
| 12. Reactivación | CP-1348, CP-1349, CP-1350, CP-1351 |
| 13. La vinculación con Google | CP-1362, CP-1363, CP-1364 |
| 14. Caja blanca de las operaciones | CP-1653, CP-1654 |

### 4.3 Elemento de la documentación → casos

| Elemento | CP |
|---|---|
| CU-42 | CP-1098, CP-1099, CP-1100, CP-1102 |
| CU-43 | CP-1103, CP-1104, CP-1115, CP-1276 |
| CU-44 | CP-1112, CP-1115 |
| CU-46 | CP-1106, CP-1108, CP-1109, CP-1131 |
| CU-47 | CP-1085, CP-1086, CP-1087, CP-1089, CP-1090, CP-1091, CP-1092, CP-1094, CP-1095, CP-1096, CP-1097, CP-1276, CP-1283 |
| CU-48 | CP-1291, CP-1292, CP-1654 |
| CU-49 | CP-1128 |
| CU-72 | CP-1111 |
| CU-120 | CP-1134 |
| CU-128 | CP-1348 |
| CU-129 | CP-1362 |
| CO-48 | CP-1099 |
| CO-49 | CP-1098 |
| CO-50 | CP-1105 |
| CO-51 | CP-1103 |
| CO-53 | CP-1112, CP-1114 |
| CO-56 | CP-1106 |
| CO-58 | CP-1106 |
| CO-60 | CP-1283 |
| CO-63 | CP-1291 |
| CO-80 | CP-1111 |
| CO-138 | CP-1349 |
| CO-139 | CP-1348 |
| CO-140 | CP-1363 |
| CO-141 | CP-1363 |
| CO-142 | CP-1362 |
| RF-18 | CP-1128, CP-1283 |
| RF-20 | CP-1116, CP-1126, CP-1127, CP-1130 |
| RF-21 | CP-1108, CP-1109, CP-1113, CP-1116, CP-1117, CP-1126, CP-1129, CP-1131, CP-1132, CP-1133 |
| RNF-13 | CP-1283 |
| RNF-14 | CP-1283 |
| MR | CP-1088, CP-1118, CP-1120 |
| DSD | CP-1348, CP-1349, CP-1362 |
| D-291 | CP-1134 |
| D-539 | CP-1126 |
| D-1284 (en PRUEBAS_inventario_precio_en_masa.md) | CP-1126 |
| D-560 | CP-1085, CP-1088, CP-1120, CP-1283 |
| D-561 | CP-1098, CP-1112, CP-1119, CP-1283 |
| D-562 | CP-1084, CP-1085, CP-1086, CP-1087, CP-1089, CP-1090, CP-1091, CP-1103, CP-1104, CP-1276 |
| D-563 | CP-1095, CP-1096, CP-1118, CP-1282, CP-1292, CP-1653, CP-1654 |
| D-564 | CP-1092, CP-1093, CP-1283 |
| D-565 | CP-1097, CP-1106, CP-1107, CP-1108, CP-1109, CP-1110, CP-1283 |
| D-566 | CP-1094, CP-1098, CP-1099, CP-1100, CP-1102, CP-1103, CP-1105, CP-1112, CP-1113, CP-1114, CP-1283 |
| D-567 | CP-1102, CP-1115 |
| D-568 | CP-1116, CP-1117 |
| D-569 | CP-1111 |
| D-570 | CP-1283 |
| D-571 | CP-1085, CP-1087, CP-1088, CP-1089, CP-1090, CP-1091, CP-1092, CP-1093, CP-1095, CP-1099, CP-1104, CP-1105, CP-1108, CP-1109, CP-1110, CP-1113, CP-1114, CP-1117, CP-1276 |
| D-573 | CP-1097 |
| D-574 | CP-1126, CP-1127, CP-1128, CP-1129, CP-1130, CP-1131 |
| D-575 | CP-1132 |
| D-576 | CP-1133 |
| D-577 | CP-1134 |
| D-580 | CP-1127 |
| D-581 | CP-1102 |
| D-675 | CP-1276 |
| D-680 | CP-1281, CP-1283 |
| D-681 | CP-1096, CP-1281, CP-1282, CP-1285, CP-1292 |
| D-682 | CP-1283, CP-1653 |
| D-683 | CP-1284 |
| D-690 | CP-1291, CP-1293 |
| D-691 | CP-1291, CP-1292, CP-1654 |
| D-749 | CP-1348, CP-1349, CP-1350, CP-1351 |
| D-753 | CP-1362, CP-1363, CP-1364 |
| D-924 | CP-1653, CP-1654; CP-1652, CP-1655, CP-1656 (en PRUEBAS_usuarios_pantallas.md) |

Decisiones generales, que no prueba un caso en particular y por eso no están en la tabla: el plan del módulo, D-559; cómo se prueba, D-572, D-578, D-579, D-684 y D-692.

---

## 5. Cambios a realizar en la documentación del TF

| Documento | Cambio | Decisión |
|---|---|---|
| Modelo relacional, Usuario | `contrasena_usuario` pasa de varchar(50) a varchar(128): guarda la contraseña cifrada (RNF-14). | D-560 |
| Modelo relacional, Usuario | Agregar las columnas `tema` (el tema de la interfaz: claro u oscuro) y `daltonico` (el modo para daltónicos), que persisten entre las sesiones del usuario (RNF-13). | D-570 |
| CU-47 (paso 2 y excepción 4b), CO-60 | Además de los requisitos de la contraseña, la contraseña no puede ser demasiado parecida a los datos del usuario, ni una contraseña común, ni tener solo números. | D-564 |
| CU-47 (paso 4) | El nombre y el apellido admiten también la ü; el DNI no puede empezar con 0; el correo con formato nombre@dominio.extensión no admite el dominio localhost ni una dirección IP (como en clientes). | D-562 |
| CU-42 (secuencia alternativa 3) | Rechazar el registro borra la cuenta: su DNI y su correo se pueden volver a usar. | D-566 |
| Lista de casos de uso, CU-51 y CU-52 | Dicen &quot;devuelve todos los proveedores&quot;: son los usuarios. | — |
| CO-57 (precondición) | Dice &quot;más de dos instancias de Rol&quot;: un usuario puede quedar sin roles. | D-565 |
| Modelo relacional | Tabla nueva `Registro` (`id_registro`, `nombre_registro`, `apellido_registro`, `dni_registro`, `correo_registro`, `telefono_registro`, `direccion_registro`, `contrasena_registro`, `fecha_hora_registro`, `estado`) y enum nuevo `estado_registro` (Sin confirmar, Confirmado, Vencido): guarda los registros hasta que se confirma el correo. | D-680 |
| CU-47 (pasos 5 a 8), CO-60 | Al aceptar, el sistema guarda el registro sin confirmar y envía un correo con un enlace a la dirección ingresada; la cuenta pendiente se da de alta (y se avisa al gerente) recién cuando el solicitante abre el enlace, dentro de una hora. | D-681, D-682 |
| Modelo relacional, Usuario | Agregar la columna `id_google_usuario` (opcional, única): el identificador de la cuenta de Google con la que se registró el usuario, que entra con Google y sin contraseña propia. | D-690 |
| Modelo relacional, Usuario | `correo_usuario` pasa a ser único. | D-563 |
| Modelo relacional, Usuario y Registro | Agregar los valores por defecto: en Usuario, `estado` 'Pendiente', `baja` false y `tema` 'claro'; en Registro, `estado` 'Sin confirmar'. | D-707 |

---

## 6. Análisis de caja blanca (D-924)

Hecho el 17/11/2026, con la cobertura de cada prueba de toda la suite (`--cov-branch --cov-context=test`; 3288 pruebas): 1195 de 1236 sentencias y 308 de 310 decisiones de usuarios. En cada operación, las decisiones van de la vista al modelo; los caminos independientes son el camino exitoso más uno por cada decisión con el otro resultado (V(G) = decisiones + 1). La columna &quot;Lo recorre&quot; nombra los casos que fuerzan cada resultado y verifican lo que produce; los casos nuevos van en negrita. Los casos de pantallas están en [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md); CP-1377 a CP-1383, en [PRUEBAS_general.md](../../general/pruebas/PRUEBAS_general.md).

**Verificación con mutantes.** Cada decisión que es un `if`, un `except` o una parte de una condición del código de usuarios se mutó y se corrieron solo los casos citados para ella: de los 83 mutantes, 81 se detectan; el del correo al gerente que falla es equivalente, y el del control del código de la ida en la sesión sobrevive porque ese control es redundante. Los 6 mutantes de los caminos nuevos se detectan con CP-1652 a CP-1656 ([Pruebas_Mutacion_Usuarios_24.md](Pruebas_Mutacion_Usuarios_24.md)).

### 6.1 El registro

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Hay una sesión iniciada? (la pantalla, Registrar y Aceptar) | CP-1174 |
| 2 | ¿La contraseña repetida no coincide? | CP-1167, CP-1170 |
| 3 | ¿Los datos no cumplen las reglas del usuario (obligatorios, formatos, largos, una cuenta con ese DNI o ese correo)? | CP-1085, CP-1087 a CP-1091, CP-1095, CP-1165, CP-1166, CP-1168 |
| 4 | DNI y teléfono: ¿el error es de formato, y no solo del largo? | CP-1276 |
| 5 | ¿Falta la contraseña? | CP-1085, CP-1165, CP-1278 |
| 6 | ¿Tiene menos de 8 caracteres? | CP-1092, CP-1167 |
| 7 | ¿No tiene una mayúscula? | CP-1092, CP-1167 |
| 8 | ¿No tiene un número? | CP-1092, CP-1167 |
| 9 | ¿No tiene un carácter especial? | CP-1092, CP-1167 |
| 10 | ¿Falla un control de Django (parecida a los datos, común, solo números)? | CP-1093, CP-1167 |
| 11 | ¿Hay errores en los datos del usuario? | CP-1085, CP-1283 |
| 12 | ¿Hay un registro sin confirmar con ese DNI? | CP-1282, CP-1287 |
| 13 | ¿Hay un registro sin confirmar con ese correo? | CP-1282, CP-1287 |
| 14 | ¿Ese dato ya tenía un error de las reglas? | CP-1282 |
| 15 | ¿Hay errores en total? | CP-1085, CP-1282 |
| 16 | Registrar: ¿los datos son válidos? | CP-1164, CP-1165, CP-1166 |
| 17 | ¿El dato es una de las contraseñas, que no van en la copia? | CP-1164, CP-1278 |
| 18 | Aceptar: ¿los datos siguen siendo válidos? | CP-1169, CP-1170, CP-1278 |
| 19 | ¿La base rechaza el guardado? (dos registros a la vez) | CP-1096 |
| 20 | Aceptar: ¿el registro rechaza los datos después de que el formulario los aceptó? | **CP-1652** |
| 21 | ¿Falla el correo de confirmación? | CP-1286 |
| 22 | El enlace: ¿el código no es válido? | CP-1283, CP-1289 |
| 23 | ¿El registro no está sin confirmar? | CP-1283, CP-1289 |
| 24 | ¿Está dentro de su hora? | CP-1283, CP-1289 |
| 25 | ¿Mientras tanto se creó una cuenta con su DNI o su correo? | **CP-1653** |
| 26 | ¿Se rechaza la confirmación? | CP-1283, CP-1289 |
| 27 | La página del enlace: ¿el enlace no vale? | CP-1289 |
| 28 | ¿Falla el correo al gerente? | CP-1171 (mutante equivalente) |
| 29 | ¿Hay un gerente? | — (protección, D-568) |

29 decisiones: **30 caminos.** Sin recorrer antes del análisis: el 20 y el 25. El 29 no se puede recorrer, porque siempre hay un gerente; tampoco la línea de `Registro.registrar` que vuelve a lanzar el error después de que la base rechaza el guardado (el control que corre antes ya informa el dato repetido). Quedan como protección (respuestas 216 y 276). En el 28, el mutante (el error del correo no se atrapa) no cambia nada de lo documentado: el registro queda hecho y la notificación llega igual; es equivalente.

### 6.2 El registro con Google (con la vuelta de Google entera)

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Hay una sesión iniciada? (ir a Google, registrarse, la vuelta, la pantalla, Registrar, Aceptar y Cancelar) | CP-1294, CP-1295, CP-1302 |
| 2 | ¿La vuelta es para vincular la cuenta? | CP-1296, CP-1298 |
| 3 | ¿Google avisa un error (la persona canceló)? | CP-1297 |
| 4 | ¿Falta el código de Google? | CP-1297 |
| 5 | ¿No hay código de la ida en la sesión? | — (redundante: la cubre la 6) |
| 6 | ¿El código de la ida no coincide? | CP-1297 |
| 7 | ¿Google no responde? | CP-1297 |
| 8 | ¿Google no verificó el correo? | CP-1297 |
| 9 | ¿Se quería iniciar sesión? | CP-1296, CP-1298 |
| 10 | Iniciar sesión: ¿ninguna cuenta está vinculada? | CP-1296 |
| 11 | ¿La cuenta está pendiente? | CP-1296 |
| 12 | ¿La cuenta no está activa? | CP-1296 |
| 13 | Registrarse: ¿la cuenta de Google ya está registrada? | CP-1298 |
| 14 | ¿Su correo ya tiene una cuenta? | CP-1298 |
| 15 | ¿Faltan los datos de Google en la sesión? (la pantalla, Registrar y Aceptar) | CP-1302 |
| 16 | Registrar: ¿los datos son válidos? | CP-1299 |
| 17 | Modelo: ¿los datos no cumplen las reglas? | CP-1292, CP-1299 |
| 18 | ¿El error del correo es el de una cuenta existente? | CP-1292 |
| 19 | ¿El DNI ya tenía un error? | CP-1292, CP-1299 |
| 20 | ¿Hay un registro sin confirmar con ese DNI? | CP-1292, CP-1299 |
| 21 | ¿La cuenta de Google ya está registrada? (modelo) | CP-1292 |
| 22 | ¿La base rechaza el alta? (dos registros a la vez) | **CP-1654** |
| 23 | ¿Por la cuenta de Google? | **CP-1654** |
| 24 | Aceptar: ¿los datos siguen siendo válidos? | CP-1300, **CP-1655** |
| 25 | Aceptar: ¿el registro rechaza los datos después de que el formulario los aceptó? | **CP-1656** |

25 decisiones: **26 caminos.** Sin recorrer antes del análisis: el 22, el 23, el 24 con los datos que ya no valen y el 25. El 5 es redundante: el código de la ida que llega en la vuelta es siempre un texto (vacío si no llega), y sin código en la sesión no coincide nunca, así que el 6 ya rechaza la vuelta; queda como protección (respuesta 278). La línea de `Usuario.registrar_con_google` que vuelve a lanzar el error después de volver a controlar no se puede recorrer: el control ya informa el dato repetido. Queda como protección (respuestas 216 y 276). El pedido real de los datos a Google (`google.py`) se simula siempre (D-697); se prueba contra el servidor.

### 6.3 El inicio de sesión

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Hay una sesión iniciada? | CP-1147 |
| 2 | ¿El sistema está detrás de un proxy? (la dirección del dispositivo) | CP-1377, CP-1379, CP-1380, CP-1381, CP-1383 |
| 3 | ¿Se envió el formulario? | CP-1141, CP-1143 |
| 4 | ¿El dispositivo está bloqueado? | CP-1151, CP-1152 |
| 5 | ¿Falta el correo o la contraseña? | CP-1142, CP-1154 |
| 6 | ¿No existe una cuenta con ese correo? | CP-1143 |
| 7 | ¿La contraseña es incorrecta? | CP-1143, CP-1144 |
| 8 | ¿Es el quinto fallo? | CP-1151, CP-1162 |
| 9 | ¿La cuenta está pendiente? | CP-1144 |
| 10 | ¿La cuenta no está activa? | CP-1144, CP-1258 |
| 11 | ¿El formulario es válido? | CP-1141, CP-1143 |
| 12 | ¿Las marcas de la dirección son válidas? | CP-1277 |
| 13 | ¿La sesión venció? (el valor exacto) | CP-1277 |
| 14 | ¿El registro quedó pendiente? (el valor exacto) | CP-1277, CP-1300 |
| 15 | ¿Tiene el permiso de la pantalla? (la primera que puede ver) | CP-1146, CP-1148 |

15 decisiones: **16 caminos, todos recorridos.**

### 6.4 Lo que la cobertura no ejecuta y queda afuera

- **Cambiar el tema** (`views/tema.py`): ninguna prueba lo ejecuta; queda sin prueba por decisión del autor (respuesta 274).
- **Las operaciones del gerente** (confirmar o rechazar un registro, modificar los roles, dar de baja, reactivar) y **Mi cuenta**: sus vistas tienen el mismo camino que el 20 del registro (la operación rechaza al usuario después del control de la vista, porque otro lo cambió en ese momento). No se analizan: el autor eligió solo las tres operaciones (respuesta 273).
