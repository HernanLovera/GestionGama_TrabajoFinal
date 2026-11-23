# Pruebas — Los logs de los inicios y cierres de sesión

| | |
|---|---|
| **Módulo** | Auditoría (los logs de las sesiones) |
| **Alcance de esta versión** | Paso 3 del plan del módulo (respuestas 991 a 996): qué guarda cada log de sesión (D-1182), quién figura en el bloqueo y en la sesión vencida (D-1183), las fallas del log en el inicio (D-1184), en el bloqueo y el cierre (D-1185) y en la sesión vencida (D-1186), y cómo se prueba (D-1187). RNF-01, RNF-03. |
| **Código de pruebas** | `apps/usuarios/tests/test_auditoria_sesiones.py`; la tabla de `apps/auditoria/tests/test_cobertura.py` (CP-2138) |
| **Documentos relacionados** | [PRUEBAS_auditoria_registro.md](PRUEBAS_auditoria_registro.md) (el mecanismo, D-1136 a D-1144), [PRUEBAS_auditoria_usuarios_roles.md](PRUEBAS_auditoria_usuarios_roles.md) (D-1159 a D-1166), [PRUEBAS_auditoria_informes.md](PRUEBAS_auditoria_informes.md) (la prueba de cierre del paso 2, D-1180) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2139 y D-1182 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Cada inicio de sesión (con correo y contraseña o con Google), cada bloqueo, cada cierre y cada sesión vencida deja su log, con lo que la sección 4 indica (D-1182, D-1183); si el log del inicio falla, la sesión no se inicia (D-1184); si falla el del bloqueo o el del cierre, se bloquea o se cierra igual y se anuncia la falla (D-1185); si falla el de una sesión vencida, la sesión queda para la corrida siguiente, sin servir para entrar (D-1186).
- **Cómo.** Como en el paso 2 (D-1187): la pantalla del inicio de sesión y el cierre con el cliente de pruebas de Django, Google con su respuesta simulada, la tarea de las sesiones vencidas llamándola, el reloj fijo y las fallas del log simuladas.
- **Datos.** El empleado Martín Sosa (martin@gama.com) y el dispositivo 192.168.100.20.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1182 | **Qué guarda cada log de sesión** (RNF-01; respuesta del autor 991, 23/11/2026). Ninguno tiene instancia anterior. &quot;Inicio de sesión&quot;, en la posterior, la sesión: el método (&quot;Correo y contraseña&quot; o &quot;Google&quot;) y el dispositivo (su dirección IP). &quot;Inicio de sesión bloqueado&quot;, el bloqueo: el dispositivo, el correo con el que se intentó, los 5 intentos y hasta qué hora dura. &quot;Cierre de sesión&quot;, ninguna instancia: el log ya dice quién y cuándo. &quot;Sesión vencida&quot;, la sesión: de qué usuario era, su última actividad y la hora en que venció. |
| D-1183 | **El bloqueo y la sesión vencida, del sistema** (respuesta del autor 992 a, 23/11/2026; con D-1130). Como en la lista de las operaciones: el usuario de un log es quien hizo la operación, y ninguno las hace; la persona afectada figura en la instancia. En el paso 4, el filtro por usuario de la pantalla de logs (CU-66) tendrá la opción &quot;Sistema&quot;, para traer las operaciones automáticas. |
| D-1184 | **Si falla el log de un inicio de sesión** (respuesta del autor 993, 23/11/2026; con D-1136). La sesión no se inicia y la pantalla muestra &quot;No se pudo iniciar sesión. Intente nuevamente.&quot;: ningún ingreso sin su log. |
| D-1185 | **Si falla el log del bloqueo o del cierre** (respuesta del autor 994, 23/11/2026; con D-1174). Por seguridad, el dispositivo se bloquea igual y la sesión se cierra igual; la falla queda en el registro del servidor y se anuncia como fallida. |
| D-1186 | **Si falla el log de una sesión vencida** (respuesta del autor 995, 23/11/2026; con D-1174). La tarea no borra esa sesión, para que la corrida siguiente (5 minutos después) registre su log; la falla queda en el registro del servidor, se anuncia como fallida y la tarea sigue con las demás. La sesión no sirve para entrar: Django no carga las sesiones vencidas, y se pide volver a iniciar sesión. |
| D-1187 | **Cómo se prueba** (respuesta del autor 996, 23/11/2026). `apps/usuarios/tests/test_auditoria_sesiones.py`; las instancias, en `apps/usuarios/auditoria.py`; las cuatro operaciones, con su caso en la tabla de CP-2138. |

---

## 3. Casos de prueba

#### CP-2139 — El inicio de sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2139)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El inicio de sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del inicio de sesión con correo y contraseña y con Google.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, respuesta de Google simulada y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1182</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 23/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El empleado activo Martín Sosa (martin@gama.com), con su contraseña y su cuenta de Google vinculada. El dispositivo 192.168.100.20.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde el dispositivo, Martín inicia sesión con su correo y su contraseña.</td></tr><tr><td>2</td><td>Desde otro navegador, inicia sesión con Google.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Dos logs de &quot;Inicio de sesión&quot;: Inicio de sesión, Usuarios, de Martín Sosa, sin instancia anterior. En la posterior del primero, el método &quot;Correo y contraseña&quot; y el dispositivo 192.168.100.20; en la del segundo, el método &quot;Google&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2140 — Si falla el log del inicio de sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2140)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el log del inicio de sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el log del inicio no se puede guardar, la sesión no se inicie y la pantalla lo avise.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla y función de auditoría), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1184</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 23/11/2026 a las 10:00. Guardar el log falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Martín Sosa y el dispositivo de CP-2139.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Martín inicia sesión con su correo y su contraseña.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No queda una sesión iniciada ni un log; la pantalla del inicio de sesión muestra &quot;No se pudo iniciar sesión. Intente nuevamente.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2141 — El bloqueo por intentos fallidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2141)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El bloqueo por intentos fallidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del bloqueo de un dispositivo, del sistema, con el correo que se intentó usar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1182, D-1183</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 23/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Martín Sosa y el dispositivo de CP-2139.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde el dispositivo, se intenta 5 veces iniciar sesión con el correo martin@gama.com y una contraseña equivocada.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un solo log de &quot;Inicio de sesión bloqueado&quot;: Inicio de sesión, Usuarios, del sistema, sin instancia anterior; en la posterior, el bloqueo: el dispositivo 192.168.100.20, el correo martin@gama.com, 5 intentos y que dura hasta las 10:00:20. Los 4 intentos anteriores no dejan log.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2142 — Si falla el log del bloqueo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2142)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el log del bloqueo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el log del bloqueo no se puede guardar, el dispositivo quede bloqueado igual y la falla se anuncie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla y función de auditoría), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1185</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 23/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones. Guardar el log falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Martín Sosa y el dispositivo de CP-2139.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde el dispositivo, se intenta 5 veces iniciar sesión con una contraseña equivocada.</td></tr><tr><td>2</td><td>Enseguida, se intenta con la contraseña correcta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no hay log; se anuncia &quot;Inicio de sesión bloqueado&quot; como fallido. Paso 2: el dispositivo está bloqueado: la pantalla muestra &quot;Demasiados intentos fallidos. Intente nuevamente en 20 segundos.&quot; y no se inicia la sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2143 — El cierre de sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2143)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El cierre de sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log del cierre de sesión, sin instancias, y que si falla la sesión se cierre igual.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla y función de auditoría), caja negra (con una falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1182, D-1185</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El reloj marca el 23/11/2026 a las 10:00. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Martín Sosa, con la sesión iniciada.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Martín cierra la sesión y acepta.</td></tr><tr><td>2</td><td>Vuelve a iniciar sesión y, con el log fallando, la cierra de nuevo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: un log de &quot;Cierre de sesión&quot;: Cierre de sesión, Usuarios, de Martín Sosa, sin instancia anterior ni posterior; la sesión queda cerrada. Paso 2: la sesión queda cerrada igual, sin un nuevo log de cierre, y se anuncia &quot;Cierre de sesión&quot; como fallido.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2144 — La sesión vencida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2144)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La sesión vencida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la sesión que venció por inactividad, del sistema, con la persona y los horarios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea y función de auditoría), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1182, D-1183</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Martín inició sesión el 23/11/2026 a las 10:00 y no volvió a usarla; el reloj marca las 12:05.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Martín Sosa y su sesión, que venció a las 12:00.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Corre la tarea de las sesiones vencidas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log de &quot;Sesión vencida&quot;: Cierre de sesión, Usuarios, del sistema, sin instancia anterior; en la posterior, la sesión de Martín Sosa, con la última actividad a las 10:00 y el vencimiento a las 12:00. La sesión se borra.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2145 — Si falla el log de la sesión vencida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2145)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el log de la sesión vencida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el log de una sesión vencida no se puede guardar, la sesión quede para la corrida siguiente, sin servir para entrar, y la falla se anuncie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea, pantalla y función de auditoría), caja negra (falla simulada)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1186</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones. Guardar el log falla en la primera corrida.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Martín Sosa y su sesión vencida de CP-2144.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 12:05 corre la tarea, con el log fallando.</td></tr><tr><td>2</td><td>Martín intenta usar el sistema con esa sesión.</td></tr><tr><td>3</td><td>A las 12:10 corre la tarea de nuevo, sin fallas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la sesión sigue guardada, sin log; se anuncia &quot;Sesión vencida&quot; como fallido. Paso 2: el sistema lo lleva al inicio de sesión. Paso 3: queda el log de &quot;Sesión vencida&quot; de Martín y la sesión se borra.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Qué guarda cada log de sesión (D-1182)

| Operación | Usuario del log | Antes | Después |
|---|---|---|---|
| Inicio de sesión | quien inició sesión | — | la sesión: el método y el dispositivo |
| Inicio de sesión bloqueado | Sistema | — | el bloqueo: el dispositivo, el correo con que se intentó, los 5 intentos y hasta qué hora dura |
| Cierre de sesión | quien la cerró | — | — |
| Sesión vencida | Sistema | — | la sesión: de qué usuario era, su última actividad y la hora en que venció |

---

## 5. Trazabilidad

| Documentación | Casos |
|---|---|
| RNF-01, RNF-03: el inicio de sesión (D-1182, D-1184) | CP-2139, CP-2140 |
| RNF-01: el bloqueo (D-1182, D-1183, D-1185) | CP-2141, CP-2142 |
| RNF-01: el cierre (D-1182, D-1185) | CP-2143 |
| RNF-01: la sesión vencida (D-1182, D-1183, D-1186) | CP-2144, CP-2145 |
| Cada operación tiene su log verificado (D-1180) | CP-2138, con las cuatro operaciones de sesión en su tabla |

---

## 6. Cambios a realizar en la documentación del TF

| Dónde | Cambio | Decisión |
|---|---|---|
| RNF-01 (condición de verificación) | Cada inicio de sesión registra el método (correo y contraseña o Google) y el dispositivo; cada bloqueo por intentos fallidos, el dispositivo y el correo que se intentó usar; el bloqueo y la sesión vencida figuran como operaciones del sistema. Sin log, no se inicia una sesión; el bloqueo y el cierre se hacen igual aunque su log falle. | D-1182 a D-1186 |
