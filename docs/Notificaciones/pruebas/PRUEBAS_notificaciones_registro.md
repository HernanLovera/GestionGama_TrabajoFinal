# Pruebas — El registro de las notificaciones

| | |
|---|---|
| **Módulo** | Notificaciones (el registro) |
| **Alcance de esta versión** | Paso 4 del plan del módulo (respuestas 1134 a 1141; después de la mutación, 1146 a 1148): dónde se crean las notificaciones (D-1262), su mensaje (D-1263), cuándo (D-1264), en el momento (D-1265), el fin de `solo_gerente` (D-1266), el punto al instante (D-1267), una operación fuera de la tabla (D-1268) y cómo se prueba (D-1269). CU-116, CU-117; RNF-10. |
| **Código de pruebas** | `apps/notificaciones/tests/test_registro.py` |
| **Documentos relacionados** | [PRUEBAS_notificaciones_destinatarios.md](PRUEBAS_notificaciones_destinatarios.md) (la tabla, D-1255 a D-1261), [PRUEBAS_notificaciones_panel.md](PRUEBAS_notificaciones_panel.md) (el punto, D-1251), `docs/Clientes/pruebas/PRUEBAS_clientes_modelos.md` (D-463) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2228 y D-1262 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Que cada anuncio de una operación cree su notificación, con su mensaje y sus datos, y una copia por cada destinatario de la tabla (D-1262, D-1263); que no se cree si la regla es &quot;nadie&quot;, si la operación no está en la tabla o si la operación se deshace (D-1264, D-1268); que una falla al crearla no afecte a la operación (D-1264); dos operaciones reales de punta a punta, una de un usuario y una del sistema; que ningún anuncio lleve ya `solo_gerente` (D-1266); y que el botón del panel consulte el punto después de cada pedido de la página (D-1267).
- **Cómo.** Pruebas del receptor, enviando el anuncio como lo hace el sistema; y pruebas de integración con el cliente de pruebas de Django y la tarea del vencimiento de lotes (D-1269). La hora del sistema se fija en el 23/11/2026 a las 12:00.
- **Datos** (los usan todos los casos, salvo que el caso diga otra cosa).
  - La gerente Gabriela Gómez (gerente@gama.com) y los empleados Martín Sosa (martin@gama.com) y Ana Ruiz (ana@gama.com), activos; la empleada Lucía López (lucia@gama.com), dada de baja.

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1262 | **Dónde se crean** (CU-116, CU-117; respuesta del autor 1134, 23/11/2026). En el módulo de notificaciones, que escucha el anuncio de cada operación (la señal `operacion_realizada`) al arrancar el sistema. Por cada anuncio crea la notificación y, según la tabla de destinatarios (D-1255), una copia por cada destinatario, sin leer. Los demás módulos siguen anunciando como hasta ahora. |
| D-1263 | **El mensaje** (CU-116; respuesta del autor 1135, 23/11/2026). &quot;Operación: detalle&quot; y, si la hizo un usuario, su nombre entre paréntesis: &quot;Alta de producto: Caja de tornillos 6x40 (Martín Sosa).&quot;; del sistema, sin nombre: &quot;Cancelación automática de reserva: RES-00000012 (pasaron 48 horas).&quot;. Si falló, empieza con &quot;No se pudo completar: &quot;. Si el detalle ya termina en punto, el punto no se repite (respuesta del autor 1146). No incluye el error técnico, que queda en el registro del servidor. La notificación guarda además la operación, quién la hizo (su referencia y su nombre, o &quot;Sistema&quot;), si salió bien y la fecha y hora en que se creó (D-1239). |
| D-1264 | **Cuándo se crean** (respuesta del autor 1136, 23/11/2026). Solo si la operación quedó guardada: se crean al confirmarse su transacción, de modo que una operación que se deshace no deja notificación, y mientras la transacción no se confirma todavía no hay notificación (respuesta del autor 1147). Si crear la notificación falla, la operación no se ve afectada: queda hecha y la falla queda en el registro del servidor. |
| D-1265 | **En el momento** (respuesta del autor 1137, 23/11/2026). Se crean en el mismo pedido o en la misma tarea que hizo la operación, no en segundo plano: son pocas filas, y así llegan aunque el proceso de las tareas en segundo plano no esté funcionando. |
| D-1266 | **El fin de `solo_gerente`** (respuesta del autor 1138, 23/11/2026). Ningún anuncio lleva ya el dato `solo_gerente` (D-463): a quién le llega cada notificación lo dice solo la tabla (D-1255). Se quita de los 16 anuncios que lo llevaban, y las pruebas que lo verificaban dejan de verificarlo. Las decisiones que lo nombraban (D-463, D-590, D-600, D-1025) llevan una nota que remite a esta. |
| D-1267 | **El punto al instante** (respuesta del autor 1139, 23/11/2026). El botón &quot;Notificaciones&quot; de la barra lateral vuelve a consultar el punto apenas termina cualquier otro pedido de la página (los que hace HTMX), salvo los suyos, para que la notificación de una operación del propio usuario se vea enseguida. Las operaciones que recargan la página ya lo consultan al cargar. Esta consulta tampoco renueva la sesión (D-1252). |
| D-1268 | **Una operación fuera de la tabla** (respuesta del autor 1140, 23/11/2026). Si llega el anuncio de una operación que no está en la tabla (la prueba de cobertura, D-1260, lo evita), no se crea ninguna notificación y queda el aviso en el registro del servidor, con el nombre de la operación. |
| D-1269 | **Cómo se prueba** (respuesta del autor 1141, 23/11/2026). En `apps/notificaciones/tests/test_registro.py`: el receptor, enviando el anuncio como lo envía el sistema; dos operaciones reales de punta a punta (el alta de una marca desde su pantalla y el vencimiento de lotes de la tarea diaria); los dos resguardos (la operación que se deshace y la falla al crear la notificación); y el botón del panel. |

---

## 3. Casos de prueba

### 1. El receptor (D-1262, D-1263)

#### CP-2228 — La notificación de una operación de un usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2228)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La notificación de una operación de un usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el anuncio de una operación de un usuario que salió bien cree su notificación, con su mensaje y sus datos, y las copias de la tabla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1262, D-1263; D-1239, D-1256; CU-116</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El anuncio de &quot;Alta de producto&quot;, de Martín Sosa, con el detalle &quot;Caja de tornillos 6x40&quot;, que salió bien, el 23/11/2026 a las 12:00.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar el anuncio.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Una notificación con el mensaje &quot;Alta de producto: Caja de tornillos 6x40 (Martín Sosa).&quot;, la operación &quot;Alta de producto&quot;, la referencia a Martín y el nombre &quot;Martín Sosa&quot;, que salió bien, del 23/11/2026 a las 12:00. Sus copias: Martín por &quot;Personal&quot; y la gerente por &quot;Gestión&quot;, sin leer.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2229 — La notificación de una operación del sistema

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2229)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La notificación de una operación del sistema</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el anuncio de una operación del sistema cree su notificación sin nombre en el mensaje, de &quot;Sistema&quot;, para todos los usuarios activos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1262, D-1263; D-1257; CU-117</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El anuncio de &quot;Cancelación automática de reserva&quot;, del sistema, con el detalle &quot;RES-00000012 (pasaron 48 horas)&quot;, que salió bien.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar el anuncio.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Una notificación con el mensaje &quot;Cancelación automática de reserva: RES-00000012 (pasaron 48 horas).&quot;, sin usuario y con el nombre &quot;Sistema&quot;, que salió bien. Sus copias: Martín, Ana y la gerente por &quot;Personal&quot; y la gerente por &quot;Gestión&quot;; Lucía, no.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2230 — La notificación de una falla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2230)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La notificación de una falla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el anuncio de una operación que falló cree su notificación con el mensaje de falla, sin el error técnico, para quien la hizo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1263; D-1258; RNF-10</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El anuncio de &quot;Llegada de pedido&quot;, de Martín Sosa, con el detalle &quot;PED-00000044 de Bulonera Central: 120 unidades&quot;, que falló con el error &quot;la base de datos no responde&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar el anuncio.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Una notificación con el mensaje &quot;No se pudo completar: Llegada de pedido: PED-00000044 de Bulonera Central: 120 unidades (Martín Sosa).&quot;, que no salió bien; el mensaje no dice &quot;la base de datos no responde&quot;. Sus copias: Martín por &quot;Personal&quot; y la gerente por &quot;Gestión&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2231 — Las operaciones sin notificación y fuera de la tabla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2231)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las operaciones sin notificación y fuera de la tabla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se cree ninguna notificación para una operación de &quot;nadie&quot; que salió bien, ni para una que no está en la tabla, que queda en el registro del servidor.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1259, D-1268</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los anuncios de &quot;Inicio de sesión&quot;, de Martín Sosa, que salió bien; y de &quot;Alta de herramienta&quot; (una operación que no está en la tabla), de Martín, que salió bien.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar el anuncio del inicio de sesión.</td></tr><tr><td>2</td><td>Enviar el anuncio de &quot;Alta de herramienta&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: ninguna notificación. Paso 2: ninguna notificación; el registro del servidor tiene un aviso que nombra &quot;Alta de herramienta&quot; y ningún error (respuesta 1148).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2238 — Un detalle que ya termina en punto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2238)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un detalle que ya termina en punto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el mensaje no repita el punto cuando el detalle de la operación ya termina en punto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1263 (respuesta 1146)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El anuncio de &quot;Inicio de sesión bloqueado&quot;, del sistema, con el detalle &quot;5 intentos fallidos desde el dispositivo 192.168.100.20, con el correo juan@gama.com.&quot;, que salió bien.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar el anuncio.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Una notificación con el mensaje &quot;Inicio de sesión bloqueado: 5 intentos fallidos desde el dispositivo 192.168.100.20, con el correo juan@gama.com.&quot;, con un solo punto al final.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Los resguardos (D-1264)

#### CP-2232 — Las notificaciones y la transacción de la operación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2232)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las notificaciones y la transacción de la operación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una operación que se anuncia y después se deshace no deje notificación, y que la de una operación que se confirma aparezca recién al confirmarse su transacción.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1264</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El anuncio de &quot;Alta de producto&quot; de Martín Sosa, enviado dentro de una transacción que después se deshace por un error; y el mismo anuncio, dentro de una transacción que se confirma.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la transacción, enviar el anuncio y provocar el error.</td></tr><tr><td>2</td><td>Abrir otra transacción, enviar el anuncio y, antes de confirmarla, buscar la notificación.</td></tr><tr><td>3</td><td>Confirmar la transacción.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: ninguna notificación ni copia. Paso 2: todavía ninguna. Paso 3: la notificación del alta de producto, con sus copias.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2233 — Una falla al crear la notificación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2233)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una falla al crear la notificación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si crear la notificación falla, la operación quede hecha igual y la falla quede en el registro del servidor.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1264</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Guardar una notificación falla (simulado).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Martín Sosa da de alta la marca &quot;Bahco&quot; desde el inventario.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta la marca.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La marca &quot;Bahco&quot; queda dada de alta, con su log, y la pantalla responde como siempre; no queda ninguna notificación; el registro del servidor tiene la falla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. De punta a punta (D-1262 a D-1265)

#### CP-2234 — El alta de una marca

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2234)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta de una marca</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una operación real de un usuario, hecha desde su pantalla, deje su notificación y encienda su punto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1262 a D-1265; D-1251; CU-116</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Martín Sosa da de alta la marca &quot;Bahco&quot; desde el inventario.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta la marca.</td></tr><tr><td>2</td><td>Consultar el punto de Martín y el de la gerente.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: una notificación &quot;Alta de marca: Bahco (Martín Sosa).&quot;, con copias para Martín por &quot;Personal&quot; y la gerente por &quot;Gestión&quot;. Paso 2: el punto de Martín, con 1; el de la gerente, en 0 y &quot;Gestión (1)&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2235 — El vencimiento de lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2235)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El vencimiento de lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una operación real del sistema, la tarea diaria del vencimiento de lotes, deje su notificación para todos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1262 a D-1265; CU-117, RNF-10</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El producto expirable &quot;Latex interior 4 L&quot; (LAT004), con un lote de 10 unidades que vence el 21/11/2026 y otro de 20 que vence el 15/01/2027.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La tarea del vencimiento de lotes, el 22/11/2026 a las 00:05.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr la tarea.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Una notificación &quot;Vencimiento de lotes: &quot;Latex interior 4 L&quot;: 10 unidades vencidas.&quot;, del sistema, con copias para Martín, Ana y la gerente por &quot;Personal&quot; y la gerente por &quot;Gestión&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. `solo_gerente` y el botón (D-1266, D-1267)

#### CP-2236 — Ningún anuncio lleva solo_gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2236)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ningún anuncio lleva solo_gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que ningún anuncio del código lleve ya el dato solo_gerente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja blanca</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1266</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El código del sistema.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar el dato solo_gerente en el código del sistema (sin las pruebas).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No aparece en ningún archivo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2237 — El punto después de cada pedido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2237)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El punto después de cada pedido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón &quot;Notificaciones&quot; consulte el punto apenas termina cualquier otro pedido de la página, salvo los suyos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1267</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Martín Sosa, con sesión.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar una pantalla del sistema (el inventario).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las instrucciones del botón incluyen consultar al terminar cada pedido de la página (htmx:afterRequest), con la condición de que no sea un pedido del propio botón; las del paso 2 (al cargar, cada 10 segundos, al volver a la pestaña) siguen.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>
