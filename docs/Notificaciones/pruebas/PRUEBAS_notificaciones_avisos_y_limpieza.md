# Pruebas — Los avisos de los casos de uso y la limpieza de las notificaciones

| | |
|---|---|
| **Módulo** | Notificaciones (los avisos de los casos de uso y las notificaciones viejas) |
| **Alcance de esta versión** | Pasos 5 y 6 del plan del módulo, hechos juntos a pedido del autor (respuestas 1149 a 1157): lo que dicen los casos de uso que &quot;notifican&quot; (D-1270), los correos de la consulta que no se enviaron (D-1271), el correo de una cancelación automática que no se envió (D-1272), el borrado de las notificaciones viejas (D-1273), que no deja rastro (D-1274) y cómo se prueba (D-1275). CU-32, CU-35, CU-126; RNF-10. |
| **Código de pruebas** | `apps/notificaciones/tests/test_limpieza.py`, `apps/notificaciones/tests/test_destinatarios.py` y `apps/proveedores/tests/test_vistas_consulta_manual.py` |
| **Documentos relacionados** | [PRUEBAS_notificaciones_destinatarios.md](PRUEBAS_notificaciones_destinatarios.md) (la tabla, D-1255 a D-1261), [PRUEBAS_notificaciones_modelos.md](PRUEBAS_notificaciones_modelos.md) (el borrado, D-1242) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2239 y D-1270 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Los dos cambios de destinatarios (D-1271, D-1272) y que el aviso de los correos de una consulta manual lleve a quien la hizo (D-1271); el borrado de las notificaciones de 30 días o más, en su límite, con sus copias, sin tocar las más nuevas (D-1273); que no deje log ni notificación (D-1274); y que la tarea esté programada (D-1273).
- **Cómo.** La función de los destinatarios y el anuncio de la consulta, como en sus pasos; la tarea de la limpieza, llamada directamente con la hora del sistema fija en el 23/11/2026 a las 00:15 (D-1275).
- **Datos** (los usan todos los casos, salvo que el caso diga otra cosa).
  - La gerente Gabriela Gómez (gerente@gama.com) y los empleados Martín Sosa (martin@gama.com) y Ana Ruiz (ana@gama.com), activos.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1270 | **Lo que dicen los casos de uso que &quot;notifican&quot;** (respuestas del autor 1149 a 1153, 23/11/2026). Se revisaron los 71 casos de uso del TF que mencionan una notificación. Casi todos ya tienen su anuncio, con los destinatarios de la tabla (D-1256). Cambian dos (D-1271, D-1272). No se notifican, y se anota como cambio al TF: el registro de los descuentos en el historial (CU-100, que se guarda dentro de la venta, ya notificada; respuesta 1152); y el correo que no se pudo enviar en la baja de un usuario y la reactivación de un cliente o un usuario (CU-44, CU-127, CU-128), que se sigue informando en la pantalla de quien hizo la operación, no en la notificación (respuesta 1149). Los demás casos de uso que dicen &quot;notifica&quot; y, por decisión del autor, no notifican o notifican a otros, también se anotan (respuesta 1153). |
| D-1271 | **Los correos de la consulta que no se enviaron** (CU-32 y CU-35, excepción del envío; respuesta del autor 1150, 23/11/2026). El aviso &quot;Correos de consulta no enviados&quot; lleva al usuario que hizo la consulta, y su regla pasa a &quot;quien la hizo y el gerente&quot;, como la consulta misma: si el gerente le dio el permiso a un empleado, el empleado se entera de qué proveedores no recibieron su consulta. El de una consulta automática, sin usuario, le llega al gerente (D-1256). |
| D-1272 | **El correo de una cancelación automática que no se envió** (CU-126, excepción del paso 3; respuesta del autor 1151, 23/11/2026). El aviso &quot;Correo no enviado&quot; (contactar al cliente de forma manual) pasa a la regla &quot;todos&quot;: cualquiera que atienda al cliente puede contactarlo. |
| D-1273 | **Las notificaciones viejas se borran a los 30 días** (D-1242; respuestas del autor 1154 y 1155, 23/11/2026). Una tarea automática, todos los días a las 00:15 (después de las de descuentos, lotes e informes), borra las notificaciones que tienen 30 días o más desde que se crearon, leídas o no, con todas sus copias. Las más nuevas no cambian. La tarea se programa en la configuración del sistema, que edita el autor. |
| D-1274 | **La limpieza no deja rastro** (respuesta del autor 1156, 23/11/2026). No deja log de auditoría (las notificaciones no son registros de auditoría, D-1242) ni notificación. Si falla, la falla queda en el registro del servidor. |
| D-1275 | **Cómo se prueba** (respuesta del autor 1157, 23/11/2026). Los cambios de destinatarios, en las pruebas de la tabla (`test_destinatarios.py`); el anuncio de los correos de una consulta manual, en las pruebas de la consulta (`apps/proveedores/tests/test_vistas_consulta_manual.py`); la limpieza, en `apps/notificaciones/tests/test_limpieza.py`, con la hora fija. |

---

## 3. Casos de prueba

### 1. Los avisos (D-1271, D-1272)

#### CP-2239 — Los correos de la consulta que no se enviaron

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2239)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los correos de la consulta que no se enviaron</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el aviso de los correos no enviados de una consulta manual lleve a quien la hizo y le llegue a él y al gerente; y el de una automática, al gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1271; D-1256; CU-32, CU-35</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1. Una consulta manual de la gerente a dos proveedores en la que el correo a uno no sale (la de las pruebas de la consulta manual); &quot;Correos de consulta no enviados&quot; de Ana y del sistema.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar la consulta manual.</td></tr><tr><td>2</td><td>Pedir los destinatarios del aviso de Ana.</td></tr><tr><td>3</td><td>Pedir los del aviso del sistema.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el aviso &quot;Correos de consulta no enviados&quot; lleva a la gerente como usuario (quien hizo la consulta). Paso 2: Ana por &quot;Personal&quot; y la gerente por &quot;Personal&quot; y por &quot;Gestión&quot;. Paso 3: la gerente por &quot;Personal&quot; y por &quot;Gestión&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2240 — El correo de una cancelación automática que no se envió

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2240)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El correo de una cancelación automática que no se envió</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el aviso de que no salió el correo de una cancelación automática les llegue a todos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1272; CU-126</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1. &quot;Correo no enviado&quot;, del sistema, que salió bien.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir los destinatarios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Martín, Ana y la gerente por &quot;Personal&quot;, y la gerente por &quot;Gestión&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Las notificaciones viejas (D-1273, D-1274)

#### CP-2241 — Borrar las notificaciones de 30 días o más

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2241)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Borrar las notificaciones de 30 días o más</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea borre las notificaciones de 30 días o más, leídas o no, con sus copias, y deje las más nuevas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración, caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1273; D-1242</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1 y cuatro notificaciones, cada una con copias para Martín y la gerente: la A, del 24/10/2026 a las 00:15 (justo 30 días), sin leer; la B, del 24/10/2026 a las 00:16 (un minuto menos de 30 días); la C, del 01/10/2026, leída; la D, del 22/11/2026.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr la tarea el 23/11/2026 a las 00:15.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Quedan la B y la D, con sus copias, sin cambios; la A y la C ya no están, ni sus copias. Los usuarios no cambian.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2242 — La limpieza no deja rastro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2242)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La limpieza no deja rastro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea no deje log de auditoría ni notificación, haya o no notificaciones viejas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1274</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1, con la notificación A de CP-2241 y sin ella.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr la tarea con la notificación A.</td></tr><tr><td>2</td><td>Correr la tarea sin notificaciones.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos: ningún log de auditoría nuevo y ninguna notificación nueva. Paso 1: la A ya no está.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2243 — La tarea programada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2243)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La tarea programada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea de la limpieza esté programada todos los días a las 00:15.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1273</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La programación de las tareas del sistema.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar la tarea de la limpieza en la programación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Está, una vez por día, a las 00:15 (hora de Argentina).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>
