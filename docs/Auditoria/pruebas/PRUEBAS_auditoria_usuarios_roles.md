# Pruebas — Los logs de usuarios y de roles

| | |
|---|---|
| **Módulo** | Auditoría (los logs de usuarios y de roles) |
| **Alcance de esta versión** | Paso 2d del plan del módulo (respuestas 953 a 961): qué guarda cada operación de usuarios y de roles (D-1159), la solicitud de registro y la confirmación del correo (D-1160), el vencimiento de los registros (D-1161), las fallas del log en el registro (D-1162), la baja de un rol (D-1163), el rechazo de un registro (D-1164), cómo se prueba (D-1165) y las acciones del admin (D-1166). Los inicios y cierres de sesión, en el paso 3. RNF-01, RNF-03. |
| **Código de pruebas** | `apps/usuarios/tests/test_auditoria.py` y `apps/roles/tests/test_auditoria.py` |
| **Documentos relacionados** | [PRUEBAS_auditoria_registro.md](PRUEBAS_auditoria_registro.md) (el mecanismo, D-1136 a D-1144), [PRUEBAS_auditoria_inventario_descuentos.md](PRUEBAS_auditoria_inventario_descuentos.md) y [PRUEBAS_auditoria_ventas_clientes.md](PRUEBAS_auditoria_ventas_clientes.md) (D-1145 a D-1158), [PRUEBAS_auditoria_modelos.md](PRUEBAS_auditoria_modelos.md) (la lista de las operaciones) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2098 y D-1159 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Cada operación de usuarios y de roles deja su log con el tipo, la operación, el módulo, el usuario y las instancias de la sección 5 (D-1159), por su pantalla o por su tarea; la solicitud y la confirmación del correo se registran cada una en su momento (D-1160); cada registro que vence deja su log, en los tres lugares donde vence (D-1161); si el log falla, la operación no se realiza, con el mensaje que corresponde (D-1162); la baja de un rol muestra a los usuarios que lo perdieron (D-1163); y el rechazo de un registro deja solo la instancia anterior (D-1164).
- **Cómo.** Como en los pasos 2b y 2c (D-1165): las pantallas con el cliente de pruebas de Django, la tarea llamándola, el reloj fijo, las fallas del log simuladas y Google con su respuesta simulada, como en las pruebas de usuarios.
- **Datos.** La gerente Gabriela Gómez; el solicitante Juan Pérez; la solicitante con Google Lucía Fernández; el empleado Martín Sosa; los roles Cajero y Repositor.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1159 | **Qué guarda cada operación de usuarios y de roles** (RNF-01; respuestas del autor 953 y 954, 22/11/2026; con D-1137 y D-1138). La tabla de la sección 5. Los nombres de las partes de cada instancia: &quot;registro&quot;, &quot;usuario&quot; (también los afectados de la baja de un rol: &quot;usuario 2&quot;, &quot;usuario 3&quot;…) y &quot;rol&quot;; los roles del usuario y los permisos del rol, como renglones, por su nombre. En las instancias de un usuario no figuran la fecha y hora del último inicio de sesión (la actualiza Django en cada ingreso, y los ingresos tienen su log en el paso 3) ni el tema elegido; cambiar el tema no es una operación con log. |
| D-1160 | **La solicitud de registro y la confirmación del correo** (respuesta del autor 955 a, 22/11/2026). &quot;Solicitud de registro&quot; se registra al enviar el formulario, cuando se guarda el registro sin confirmar; &quot;Confirmación de correo&quot;, al abrir el enlace, cuando el registro pasa a &quot;Confirmado&quot; y se crea la cuenta pendiente: los tres cambios y el log, juntos. El registro con Google no tiene correo que confirmar: deja solo &quot;Solicitud de registro&quot;, que ya crea la cuenta pendiente. Las dos son del sistema. El anuncio al gerente sigue al confirmar el correo (o al registrarse con Google), cuando hay una cuenta para aprobar. |
| D-1161 | **El vencimiento de los registros** (respuesta del autor 956, 22/11/2026; con D-1140). Cada registro que vence deja su log de &quot;Vencimiento de registro&quot;, del sistema, junto con el cambio: los que pasan su hora (en la tarea de cada hora y al enviar un registro nuevo), el del enlace que se abre fuera de plazo o cuando mientras tanto se creó otra cuenta con su DNI o su correo, y el registro sin confirmar con el mismo correo de un registro con Google. Para eso, los registros vencidos se pasan a &quot;Vencido&quot; de a uno. |
| D-1162 | **Si el log falla en el registro** (respuesta del autor 957 a, 22/11/2026). En la solicitud, el registro no se guarda ni sale el correo, y la pantalla muestra &quot;Hubo un problema y su solicitud de registro no pudo procesarse. Intente nuevamente.&quot;; si lo que falla es el correo, sigue el mensaje de siempre. En la confirmación del correo, el registro sigue sin confirmar, no se crea la cuenta y la página muestra &quot;No se pudo confirmar el correo. Intente nuevamente.&quot;. En la tarea de los vencimientos, ese registro queda como estaba, la falla queda en el registro del servidor y la tarea sigue con los demás. |
| D-1163 | **La baja de un rol** (respuesta del autor 958, 22/11/2026). Cada usuario que tenía el rol figura como afectado, identificado por su nombre, su apellido y su correo, con sus roles antes y después. |
| D-1164 | **El rechazo de un registro** (respuesta del autor 959, 22/11/2026). El rechazo borra la cuenta pendiente: el log tiene solo la instancia anterior (la cuenta completa, con sus roles) y ninguna posterior, con el tipo Baja, a nombre del gerente. El log no se borra con la cuenta (D-1130). |
| D-1165 | **Cómo se prueba** (respuesta del autor 960, 22/11/2026). Como en los pasos 2b y 2c: `apps/usuarios/tests/test_auditoria.py` y `apps/roles/tests/test_auditoria.py`; cada operación por su pantalla (o por su tarea), verificando su log. Las instancias las arman `apps/usuarios/auditoria.py` y `apps/roles/auditoria.py`. |
| D-1166 | **Las acciones del admin** (respuesta del autor 961, 22/11/2026). Las acciones del admin de Django llaman directamente a los métodos de los modelos y no dejan log, en todos los módulos; se resuelven juntas en el paso 8 del plan (admin y limpieza). Resuelto en el paso 8 (D-1234, respuesta 1072 a): el admin queda como está y lo que se hace desde él no deja log, como una limitación conocida. |

---

## 3. Casos de prueba

### 1. El registro (D-1159 a D-1162, D-1164)

#### CP-2098 — La solicitud de registro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2098)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La solicitud de registro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la solicitud de registro con el formulario: el registro sin confirmar, con la contraseña protegida.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla pública, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1159, D-1160; D-1139</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Sin sesión; el reloj marca el 22/11/2026 a las 10:00. El correo es el de prueba de Django.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Juan Pérez, DNI 30123456, correo juan@gama.com, teléfono 3874123456, dirección Av. Belgrano 1250, Salta, con una contraseña válida.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Completar el formulario de registro y aceptarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Solicitud de registro&quot;: Alta, Usuarios, del sistema, sin instancia anterior; en la posterior, el registro &quot;Sin confirmar&quot; con sus datos y la contraseña como dato protegido. Sale el correo con el enlace. No hay log de &quot;Confirmación de correo&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2099 — Si falla el log de la solicitud

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2099)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el log de la solicitud</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el log de la solicitud no se puede guardar, no quede el registro, no salga el correo y la pantalla lo avise.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla pública, modelos y función de auditoría), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1162</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Sin sesión; el reloj marca el 22/11/2026 a las 10:00. Guardar el log falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos de Juan Pérez de CP-2098.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Completar el formulario de registro y aceptarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No hay registro, ni log, ni correo; la pantalla muestra &quot;Hubo un problema y su solicitud de registro no pudo procesarse. Intente nuevamente.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2100 — La confirmación del correo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2100)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación del correo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la confirmación del correo: el registro confirmado y la cuenta pendiente creada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla pública, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1159, D-1160</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Sin sesión; el reloj marca el 22/11/2026 a las 10:20.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El registro sin confirmar de Juan Pérez de CP-2098, hecho a las 10:00.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace del correo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Confirmación de correo&quot;: Modificación, Usuarios, del sistema; el registro &quot;Sin confirmar&quot; antes; el registro &quot;Confirmado&quot; y la cuenta de Juan Pérez &quot;Pendiente&quot;, con el rol Empleado, después. La contraseña figura como dato protegido; la cuenta no muestra la fecha del último inicio de sesión ni el tema.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2101 — Si falla el log de la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2101)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el log de la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el log de la confirmación no se puede guardar, el registro siga sin confirmar, no se cree la cuenta y la página lo avise.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla pública, modelos y función de auditoría), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1162</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Sin sesión; el reloj marca el 22/11/2026 a las 10:20. Guardar el log falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El registro sin confirmar de Juan Pérez de CP-2100.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir el enlace del correo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El registro sigue &quot;Sin confirmar&quot;; no hay cuenta ni log; la página muestra &quot;No se pudo confirmar el correo. Intente nuevamente.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2102 — La solicitud de registro con Google

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2102)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La solicitud de registro con Google</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del registro con Google, que crea la cuenta pendiente, y el vencimiento del registro sin confirmar con el mismo correo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla pública, respuesta de Google simulada, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1159 a D-1161</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Sin sesión; el reloj marca el 22/11/2026 a las 10:00. Google responde con la cuenta de Lucía Fernández.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La cuenta de Google de Lucía Fernández, lucia@gmail.com, con el identificador 112233445566. Un registro sin confirmar de Lucía Fernández con el correo lucia@gmail.com, hecho a las 9:30.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrarse con Google, completar los datos (DNI 33444555, teléfono 3874555666, dirección Mitre 450, Salta) y aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Solicitud de registro&quot;: Alta, Usuarios, del sistema, sin instancia anterior; en la posterior, la cuenta &quot;Pendiente&quot; de Lucía Fernández con el rol Empleado y el identificador de Google como dato protegido. Un log de &quot;Vencimiento de registro&quot;, del sistema, para el registro de las 9:30: &quot;Sin confirmar&quot; antes, &quot;Vencido&quot; después. No hay log de &quot;Confirmación de correo&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2114 — Si falla el log de la solicitud con Google

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2114)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el log de la solicitud con Google</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el log de la solicitud con Google no se puede guardar, no se cree la cuenta, no venza el registro con el mismo correo y la pantalla lo avise.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla pública, respuesta de Google simulada, modelos y función de auditoría), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1162</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Sin sesión; el reloj marca el 22/11/2026 a las 10:00. Google responde con la cuenta de Lucía Fernández. Guardar el log falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La cuenta de Google de Lucía Fernández y su registro sin confirmar de las 9:30, de CP-2102.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrarse con Google, completar los datos de CP-2102 y aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No hay cuenta de Lucía Fernández; el registro de las 9:30 sigue &quot;Sin confirmar&quot;; no hay ningún log; la pantalla muestra &quot;Hubo un problema y su solicitud de registro no pudo procesarse. Intente nuevamente.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2103 — El vencimiento de los registros

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2103)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El vencimiento de los registros</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica un log de vencimiento por cada registro que vence: desde la tarea y al abrir un enlace fuera de plazo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, pantalla pública, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1161; D-1140</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 22/11/2026 a las 12:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Tres registros sin confirmar: el de Juan Pérez, hecho a las 10:00; el de Lucía Fernández, hecho a las 10:30; y el de Martín Sosa, hecho a las 11:30.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Corre la tarea que vence los registros.</td></tr><tr><td>2</td><td>A las 12:45, Martín Sosa abre el enlace de su registro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: dos logs de &quot;Vencimiento de registro&quot;: Modificación, Usuarios, del sistema, uno para el registro de Juan Pérez y otro para el de Lucía Fernández, &quot;Sin confirmar&quot; antes y &quot;Vencido&quot; después; el de Martín Sosa sigue sin confirmar y sin log. Paso 2: el registro de Martín Sosa vence, con su log; no hay log de &quot;Confirmación de correo&quot; ni cuenta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2104 — Si el log de un vencimiento falla, la tarea sigue

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2104)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si el log de un vencimiento falla, la tarea sigue</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el log de un registro no se puede guardar, ese registro quede como estaba y la tarea siga con los demás.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, modelos y función de auditoría), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1162</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 22/11/2026 a las 12:00. Guardar el log del registro de Juan Pérez falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los registros de Juan Pérez (10:00) y de Lucía Fernández (10:30) de CP-2103.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Corre la tarea que vence los registros.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El registro de Juan Pérez sigue &quot;Sin confirmar&quot;, sin log; el de Lucía Fernández queda &quot;Vencido&quot;, con su log; la falla queda en el registro del servidor.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Los usuarios (D-1159, D-1164)

#### CP-2105 — El alta de un usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2105)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta de un usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la aprobación de una cuenta pendiente por el gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1159</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La cuenta pendiente de Juan Pérez, con el rol Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la solicitud de Juan Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Alta de usuario&quot;: Alta, Usuarios, de la gerente; la cuenta &quot;Pendiente&quot; antes y &quot;Activo&quot; después, con el rol Empleado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2106 — El rechazo de un registro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2106)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El rechazo de un registro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el rechazo, que borra la cuenta pendiente, deje un log con solo la instancia anterior.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1164; D-1130</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La cuenta pendiente de Juan Pérez de CP-2105.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Rechazar la solicitud de Juan Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La cuenta ya no existe. Un log de &quot;Rechazo de registro&quot;: Baja, Usuarios, de la gerente; en la anterior, la cuenta completa de Juan Pérez (&quot;Pendiente&quot;, con el rol Empleado y la contraseña como dato protegido); sin instancia posterior.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2107 — La modificación de un usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2107)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación de un usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la modificación de los datos propios desde &quot;Mi cuenta&quot;, sin la fecha del último inicio de sesión ni el tema.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1159</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Martín Sosa inició sesión el 22/11/2026 a las 9:00; el reloj marca las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El empleado Martín Sosa, con el teléfono 3874111222, el rol Cajero y el tema oscuro.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En &quot;Mi cuenta&quot;, cambiar el teléfono a 3874999888 y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Modificación de usuario&quot;: Modificación, Usuarios, de Martín Sosa; el teléfono 3874111222 antes y 3874999888 después, con sus roles; ninguna de las dos instancias tiene la fecha del último inicio de sesión ni el tema.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2108 — La modificación de los roles de un usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2108)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación de los roles de un usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la modificación de los roles, con los roles como renglones.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1159; D-1138</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El empleado Martín Sosa, con los roles Empleado y Cajero. El rol activo Repositor.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar los roles de Martín Sosa a Empleado y Repositor y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Modificación de roles&quot;: Modificación, Usuarios, de la gerente; Martín Sosa con los roles Cajero y Empleado antes, y Empleado y Repositor después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2109 — La baja y la reactivación de un usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2109)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La baja y la reactivación de un usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los logs de la baja y de la reactivación de un usuario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1159</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El empleado Martín Sosa, activo.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja a Martín Sosa y confirmar.</td></tr><tr><td>2</td><td>Reactivarlo y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: un log de &quot;Baja de usuario&quot;: Baja, Usuarios, de la gerente; &quot;Activo&quot; y sin baja antes, &quot;Inactivo&quot; y dado de baja después. Paso 2: un log de &quot;Reactivación de usuario&quot;: Modificación, Usuarios, de la gerente; al revés.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2110 — La vinculación con Google

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2110)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La vinculación con Google</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la vinculación de una cuenta con Google, con el identificador protegido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, respuesta de Google simulada, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1159; D-1139</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Martín Sosa tiene la sesión iniciada; el reloj marca el 22/11/2026 a las 10:00. Google responde con su cuenta.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El empleado Martín Sosa, sin cuenta de Google. La cuenta de Google martin.sosa@gmail.com, con el identificador 998877665544.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde &quot;Mi cuenta&quot;, vincular la cuenta de Google y aceptar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Vinculación con Google&quot;: Modificación, Usuarios, de Martín Sosa; el identificador de Google vacío antes y &quot;(dato cambiado)&quot; después; el identificador 998877665544 no figura en el log.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. Los roles (D-1159, D-1163)

#### CP-2111 — El alta de un rol

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2111)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta de un rol</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del alta de un rol, con sus permisos como renglones.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1159; D-1138</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El rol Cajero, &quot;Registra y cobra ventas.&quot;, con los permisos ventas.ver_ventas y ventas.registrar_venta.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta el rol desde la pantalla y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Alta de rol&quot;: Alta, Roles, de la gerente, sin instancia anterior; en la posterior, el rol con su nombre, su descripción, sin baja, y sus dos permisos como renglones.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2112 — La modificación de un rol

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2112)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación de un rol</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la modificación de un rol y de sus permisos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1159</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El rol Cajero de CP-2111.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Agregarle el permiso ventas.anular_venta y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Modificación de rol&quot;: Modificación, Roles, de la gerente; el rol con sus dos permisos antes y con los tres después.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2113 — La baja de un rol

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2113)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La baja de un rol</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la baja de un rol, con los usuarios que lo tenían como afectados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, modelos y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1159, D-1163</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión de la gerente Gabriela Gómez; el reloj marca el 22/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El rol Cajero de CP-2111. Los empleados Martín Sosa y Ana Ruiz, cada uno con los roles Empleado y Cajero; el empleado Pablo Díaz, solo con Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja el rol Cajero y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Baja de rol&quot;: Baja, Roles, de la gerente; el rol sin baja antes y dado de baja después; y Martín Sosa y Ana Ruiz como afectados (&quot;usuario&quot; y &quot;usuario 2&quot;), cada uno con su nombre, su apellido y su correo, con los roles Cajero y Empleado antes y solo Empleado después. Pablo Díaz no figura.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

| Documentación | Casos |
|---|---|
| La solicitud de registro y la confirmación del correo (D-1160) | CP-2098, CP-2100, CP-2102 |
| El vencimiento de los registros (D-1161) | CP-2102, CP-2103, CP-2104 |
| Si el log falla en el registro (D-1162) | CP-2099, CP-2101, CP-2104, CP-2114 |
| RNF-01, RNF-03: las operaciones de los usuarios (D-1159) | CP-2105, CP-2107 a CP-2110 |
| El rechazo de un registro (D-1164) | CP-2106 |
| RNF-01, RNF-03: las operaciones de los roles (D-1159, D-1163) | CP-2111 a CP-2113 |

---

## 5. Qué guarda cada operación (D-1159)

| Operación | Antes | Después |
|---|---|---|
| Solicitud de registro (sistema), con el formulario | — | el registro &quot;Sin confirmar&quot; (la contraseña, protegida) |
| Solicitud de registro (sistema), con Google | — | la cuenta pendiente, con sus roles (el identificador de Google, protegido) |
| Confirmación de correo (sistema) | el registro | el registro &quot;Confirmado&quot; y la cuenta pendiente creada, con sus roles |
| Vencimiento de registro (sistema, uno por registro) | el registro | el registro &quot;Vencido&quot; |
| Alta de usuario | la cuenta | la cuenta, &quot;Activo&quot; |
| Rechazo de registro | la cuenta pendiente, con sus roles | — (se borra, D-1164) |
| Modificación de usuario / Baja de usuario / Reactivación de usuario | el usuario | el usuario, con lo que cambió |
| Modificación de roles | el usuario, con sus roles | el usuario, con sus roles nuevos |
| Vinculación con Google | el usuario | el usuario; el identificador de Google, &quot;(dato cambiado)&quot; |
| Alta de rol | — | el rol, con sus permisos |
| Modificación de rol | el rol, con sus permisos | el rol, con lo que cambió |
| Baja de rol | el rol | el rol dado de baja; **afectados:** los usuarios que lo tenían, con sus roles (D-1163) |

En todas las instancias de un usuario, sus roles como renglones, sin la fecha del último inicio de sesión ni el tema.

---

## 6. Cambios a realizar en la documentación del TF

| Dónde | Cambio | Decisión |
|---|---|---|
| RNF-01 (condición de verificación) | El registro de una cuenta deja dos entradas en el log: la solicitud, al enviar el formulario, y la confirmación del correo, al abrir el enlace (con Google, solo la solicitud); cada registro que vence deja la suya. El rechazo de un registro conserva en el log la cuenta rechazada, aunque se borre. Los cambios de tema y la fecha del último ingreso no se registran. | D-1159 a D-1161, D-1164 |
