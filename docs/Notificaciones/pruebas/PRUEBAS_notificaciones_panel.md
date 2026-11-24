# Pruebas — El panel de notificaciones

| | |
|---|---|
| **Módulo** | Notificaciones (el panel) |
| **Alcance de esta versión** | Paso 2 del plan del módulo (respuestas 1095 a 1111; CP-2219, respuesta 1117): quién lo usa (D-1244), cómo se carga (D-1245), la lista (D-1246), los filtros (D-1247), &quot;Ver más&quot; (D-1248), la ventana de cada notificación y la lectura (D-1249), la pestaña &quot;Gestión&quot; (D-1250), el punto de aviso (D-1251), la sesión (D-1252), lo que cambia del panel de ejemplo (D-1253) y cómo se prueba (D-1254); después, a pedido del autor (respuestas 1174 a 1176, 24/11/2026), la ventana sin la línea de las demás ventanas (D-1279) y el panel sin la pantalla de carga (D-1280); y (respuestas 1181 y 1182, 24/11/2026) que los pedidos del panel tampoco oculten la pantalla de carga de otra operación (D-1281). CU-118; RNF-10. |
| **Código de pruebas** | `apps/notificaciones/tests/test_panel.py` |
| **Documentos relacionados** | [PRUEBAS_notificaciones_modelos.md](PRUEBAS_notificaciones_modelos.md) (la notificación y sus destinatarios, D-1238 a D-1243) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2205 y D-1244 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** Que cada usuario vea solo sus notificaciones (D-1244); la lista, su orden, sus fechas y su estado (D-1246); cada filtro, con su lista pedida al servidor (D-1247); &quot;Ver más&quot; (D-1248); la ventana de cada notificación y que solo abrirla la marque como leída (D-1249); la pestaña &quot;Gestión&quot;, solo del gerente (D-1250); el punto de aviso y el número de &quot;Gestión&quot; (D-1251); que la consulta del punto no renueve la sesión (D-1252); y el panel en la página, con lo que se quita y lo que se mantiene del ejemplo (D-1245, D-1253).
- **Cómo.** Con el cliente de pruebas de Django, como en las pantallas de auditoría (D-1254). Las notificaciones y sus destinatarios se guardan directamente en la base. La hora del sistema se fija en el 23/11/2026 a las 12:00 (hora de Argentina).
- **Datos** (los usan todos los casos, salvo que el caso diga otra cosa).
  - Usuarios: la gerente Gabriela Gómez (gerente@gama.com) y los empleados Martín Sosa (martin@gama.com) y Ana Ruiz (ana@gama.com).
  - Las notificaciones 1 a 4:

| N.º | Fecha y hora | Operación | Mensaje | Destinatarios |
|---|---|---|---|---|
| 1 | 01/11/2026 09:14 | Alta de producto | Martín Sosa dio de alta el producto TOR001 &quot;Caja de tornillos 6x40&quot;. | Martín (Personal, leída); la gerente (Gestión, leída) |
| 2 | 22/11/2026 17:02 | Llegada de pedido | Llegó el pedido PED-00000044 del proveedor Bulonera Central: se sumaron 120 unidades al stock de 3 productos. | Martín, Ana y la gerente (Personal, sin leer); la gerente (Gestión, sin leer) |
| 3 | 23/11/2026 09:14 | Modificación de producto | No se pudo modificar el producto CLA002 &quot;Clavo 2 pulgadas a granel&quot;. | Martín (Personal, sin leer); la gerente (Gestión, sin leer) |
| 4 | 23/11/2026 11:30 | Alta de cliente | Ana Ruiz dio de alta al cliente Jorge Benítez. | Ana (Personal, sin leer); la gerente (Gestión, sin leer) |

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1244 | **Quién usa el panel** (CU-118; respuesta del autor 1105, 23/11/2026). Todo usuario con sesión, gerente o empleado, sin un permiso nuevo en los roles. Cada uno ve solo las notificaciones que le llegaron a él: el servidor busca siempre las del usuario de la sesión, y no da las de otro aunque se cambie la dirección. Sin sesión, nada del panel responde. |
| D-1245 | **Cómo se carga** (respuestas del autor 1095, 1107 y 1111, 23/11/2026). El panel sigue en la barra lateral, en todas las pantallas. Su lista no viene con la página: se le pide al servidor (con HTMX) al abrir el panel y al tocar cada pestaña, así está siempre al día. |
| D-1246 | **La lista** (CU-118, pasos 2 y 5; respuestas del autor 1102, 1103 y 1110, 23/11/2026). Las notificaciones del usuario, de la más reciente a la más antigua. De cada una: hasta dos líneas del mensaje (si es más largo, se corta con &quot;…&quot;; el mensaje completo está en su ventana, D-1249), la fecha y hora en que se generó y si está leída (el sobre abierto) o no (el sobre cerrado, resaltada). La fecha: &quot;Hoy, 09:14&quot;, &quot;Ayer, 17:02&quot; o, antes, &quot;01/11/2026 09:14&quot;, siempre con la hora (sin &quot;Hace 5 minutos&quot;). Las fallas no se muestran distintas (D-1239). Sin notificaciones, el texto &quot;No hay notificaciones para mostrar.&quot;. |
| D-1247 | **Los filtros** (CU-118, pasos 3 a 5; respuestas del autor 1098 y 1111, 23/11/2026). Las pestañas &quot;Todas&quot;, &quot;Leídas&quot; y &quot;No leídas&quot;, de las notificaciones personales. Cada una le pide al servidor su lista: &quot;No leídas&quot; trae solo las no leídas y &quot;Leídas&quot; solo las leídas, sin importar cuáles son las más recientes en general. Al abrir el panel, la pestaña es &quot;Todas&quot;. |
| D-1248 | **&quot;Ver más&quot;** (respuesta del autor 1101, 23/11/2026). Cada pestaña, también &quot;Gestión&quot;, trae las 50 más recientes de su lista; si hay más, al final aparece el botón &quot;Ver más&quot;, que agrega las 50 siguientes, y así hasta que no quedan (entonces el botón no aparece). Las siguientes se cuentan desde la última que se mostró, de modo que abrir notificaciones mientras tanto (que pasan a leídas) no hace saltear ninguna. |
| D-1249 | **La ventana de cada notificación y la lectura** (CU-118, paso 6; respuestas del autor 1097, 1099, 1101 y 1109, 23/11/2026). Al hacer clic en una notificación se abre una ventana chica con el mensaje completo y una X en la esquina para cerrarla, nada más. **Solo así se marca como leída**: abrir el panel, cambiar de pestaña o &quot;Ver más&quot; no marcan ninguna. Como cambia un dato, el pedido va por POST (con su CSRF). Se marca solo la del canal desde el que se abrió (D-1240): si el gerente la abre desde &quot;Gestión&quot;, su copia personal sigue sin leer. Sin recargar la página, la notificación pasa a leída en la lista (queda en la pestaña en la que está, con el sobre abierto, hasta que se vuelva a pedir la lista) y se actualizan el punto y el número de &quot;Gestión&quot;. Abrir una ya leída solo muestra el mensaje. |
| D-1250 | **La pestaña &quot;Gestión&quot;** (CU-118, secuencia alternativa del paso 3; RNF-10; respuestas del autor 1087, 1088 y 1099 a, 23/11/2026). Solo para el gerente: el empleado no la ve, y si la pide, el servidor no le muestra ninguna notificación. Trae las notificaciones del canal &quot;Gestión&quot;, sin filtros, con las no leídas resaltadas como en las personales, y se lee una por una como ellas (D-1249). |
| D-1251 | **El punto de aviso** (respuestas del autor 1096, 1100 a y 1107, 23/11/2026). El punto del botón del panel indica que hay notificaciones personales sin leer; las de &quot;Gestión&quot; no cuentan para el punto: la pestaña muestra su número, &quot;Gestión (3)&quot;, o solo &quot;Gestión&quot; si no tiene sin leer. Se actualiza sin recargar la página: se consulta al cargar cada página, cada 10 segundos mientras la pestaña del navegador está a la vista (minimizada o en segundo plano, no consulta), apenas se vuelve a ella, y al abrir una notificación (D-1249). Al instante también con las operaciones del propio usuario: se conecta en el paso 4. |
| D-1252 | **La consulta del punto no renueva la sesión** (respuesta del autor 1108, 23/11/2026). La sesión vence a las dos horas sin actividad; la consulta periódica no cuenta como actividad, para que una pestaña abierta no mantenga la sesión para siempre en el equipo compartido del local. Cuando la sesión vence, la próxima consulta lleva la pestaña al inicio de sesión con el aviso de sesión vencida. Los demás pedidos del panel (abrir el panel, una pestaña, una notificación) sí la renuevan, como toda acción del usuario. El cambio en la configuración lo hace el autor. |
| D-1253 | **Lo que cambia del panel de ejemplo** (respuesta del autor 1103, 23/11/2026). Se quitan el botón &quot;Marcar todo como leído&quot;, las notificaciones de ejemplo y sus comentarios desactualizados; los filtros dicen &quot;Todas&quot;, &quot;Leídas&quot; y &quot;No leídas&quot;. Se mantienen el estilo, el botón con su campana y su punto, los íconos de sobre, el cierre al hacer clic afuera del panel y el texto sin notificaciones. |
| D-1254 | **Cómo se prueba** (respuesta del autor 1106, 23/11/2026). Con el cliente de pruebas de Django, en `apps/notificaciones/tests/test_panel.py`, como las pantallas de auditoría: las notificaciones guardadas directamente, la hora del sistema fija. Lo que hace el navegador (las consultas periódicas, abrir y cerrar el panel) se prueba verificando que la página lleve sus instrucciones de HTMX. |
| D-1279 | **La ventana de la notificación, sin la línea de las demás ventanas** (respuesta del autor 1174, 24/11/2026). Las ventanas del sistema llevan arriba una línea de color de acento; la de la notificación, que solo muestra el mensaje y la X (D-1249), no la lleva. Las demás ventanas la conservan. Es solo de estilo: se verifica a la vista. |
| D-1280 | **El panel, sin la pantalla de carga** (respuesta del autor 1175, 24/11/2026). Ningún pedido del panel muestra la pantalla de carga (la de los tornillos), aunque tarde: ni la lista que se pide al abrir el panel, ni las pestañas, ni &quot;Ver más&quot;, ni abrir una notificación; tampoco la consulta del punto (D-1251). |
| D-1281 | **Los pedidos del panel tampoco ocultan la pantalla de carga** (respuestas del autor 1181 y 1182, 24/11/2026). Los pedidos marcados para no mostrar la pantalla de carga (D-1251, D-1280) tampoco la ocultan al terminar: solo la oculta el final de un pedido que la mostró. Antes, la consulta del punto cada 10 segundos la ocultaba mientras otra operación seguía en curso (por ejemplo, el recálculo de los precios al modificar la fórmula), y la ventana de esa operación quedaba abierta sin la pantalla de carga. Vale para todo el sistema. Las pruebas no ejecutan el JavaScript de la página: se verifica a mano, modificando la fórmula de cálculo. |

---

## 3. Casos de prueba

### 1. La lista (D-1244, D-1246)

#### CP-2205 — Las notificaciones del usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2205)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las notificaciones del usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada usuario vea solo sus notificaciones personales, de la más reciente a la más antigua, con su mensaje, su fecha y hora y si está leída.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1244, D-1245, D-1246, D-1247; CU-118</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las notificaciones 1 a 4 guardadas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de Martín Sosa, abrir el panel (pestaña &quot;Todas&quot;).</td></tr><tr><td>2</td><td>Con la sesión de Ana Ruiz, abrir el panel.</td></tr><tr><td>3</td><td>Con la sesión de la gerente, abrir el panel.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la 3 (&quot;Hoy, 09:14&quot;, sin leer), la 2 (&quot;Ayer, 17:02&quot;, sin leer) y la 1 (&quot;01/11/2026 09:14&quot;, leída), en ese orden, cada una con su mensaje. Paso 2: la 4 (&quot;Hoy, 11:30&quot;) y la 2, sin leer; ninguna de Martín. Paso 3: solo la 2, sin leer: sus notificaciones de &quot;Gestión&quot; no aparecen entre las personales. Abrir el panel no marca ninguna como leída.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2206 — El panel sin notificaciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2206)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El panel sin notificaciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el texto del panel cuando el usuario no tiene notificaciones en la pestaña elegida.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1246, D-1247</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las notificaciones 1 a 4 guardadas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de Ana Ruiz, pedir la pestaña &quot;Leídas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El texto &quot;No hay notificaciones para mostrar.&quot;, sin ninguna notificación ni &quot;Ver más&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2207 — Las notificaciones de otro usuario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2207)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las notificaciones de otro usuario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un usuario no pueda abrir una notificación que no le llegó, aunque cambie la dirección.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1244, D-1249</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las notificaciones 1 a 4 guardadas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La notificación 3, que solo le llegó a Martín (y a la gerente por &quot;Gestión&quot;).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de Ana Ruiz, pedir abrir la notificación 3 escribiendo su número en la dirección.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El servidor responde que no existe (404) y no muestra el mensaje; la notificación 3 sigue sin leer para Martín y para la gerente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Los filtros y &quot;Ver más&quot; (D-1247, D-1248)

#### CP-2208 — Leídas y no leídas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2208)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Leídas y no leídas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada filtro traiga del servidor solo las de su estado, aunque las más recientes sean del otro.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra (partición de equivalencia)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1247, D-1248; CU-118</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">80 notificaciones de Martín Sosa (Personal), una por hora hasta el 23/11/2026 a las 11:00: las 60 más recientes, leídas; las 20 más antiguas, sin leer.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de Martín, pedir la pestaña &quot;No leídas&quot;.</td></tr><tr><td>2</td><td>Pedir la pestaña &quot;Leídas&quot;.</td></tr><tr><td>3</td><td>Pedir la pestaña &quot;Todas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: las 20 sin leer, de la más reciente a la más antigua, sin &quot;Ver más&quot;. Paso 2: las 50 leídas más recientes y &quot;Ver más&quot;. Paso 3: las 50 más recientes (todas leídas) y &quot;Ver más&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2209 — Ver más

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2209)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ver más</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Ver más&quot; traiga las 50 siguientes hasta que no quedan, y que no aparezca con 50 justas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1248, D-1280</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">120 notificaciones de Martín Sosa y 50 de Ana Ruiz (Personal, sin leer), una por hora hasta el 23/11/2026 a las 11:00.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de Martín, abrir el panel.</td></tr><tr><td>2</td><td>Tocar &quot;Ver más&quot;.</td></tr><tr><td>3</td><td>Tocar &quot;Ver más&quot; otra vez.</td></tr><tr><td>4</td><td>Con la sesión de Ana, abrir el panel.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: las 50 más recientes y &quot;Ver más&quot;. Paso 2: las 50 siguientes y &quot;Ver más&quot;. Paso 3: las 20 restantes, sin &quot;Ver más&quot;. Entre los tres, las 120, cada una una sola vez y en orden; el botón &quot;Ver más&quot; no muestra la pantalla de carga. Paso 4: las 50, sin &quot;Ver más&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2210 — Ver más después de abrir notificaciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2210)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ver más después de abrir notificaciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que abrir notificaciones en &quot;No leídas&quot; (que pasan a leídas) no haga saltear ninguna al tocar &quot;Ver más&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1248, D-1249</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">70 notificaciones de Martín Sosa (Personal, sin leer), una por hora hasta el 23/11/2026 a las 11:00.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de Martín, pedir la pestaña &quot;No leídas&quot;.</td></tr><tr><td>2</td><td>Abrir las 5 más recientes.</td></tr><tr><td>3</td><td>Tocar &quot;Ver más&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: las 50 más recientes y &quot;Ver más&quot;. Paso 3: las 20 restantes (de la 51.ª a la 70.ª), sin &quot;Ver más&quot;: ninguna salteada ni repetida.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2219 — Ver más con notificaciones de la misma hora

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2219)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ver más con notificaciones de la misma hora</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Ver más&quot; no saltee ni repita notificaciones que tienen exactamente la misma fecha y hora (por ejemplo, las que genera una misma operación).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1248</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">—</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">60 notificaciones de Martín Sosa (Personal, sin leer), todas del 23/11/2026 a las 11:00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de Martín, abrir el panel.</td></tr><tr><td>2</td><td>Tocar &quot;Ver más&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: 50 notificaciones y &quot;Ver más&quot;. Paso 2: las 10 restantes, sin &quot;Ver más&quot;. Entre los dos pasos, las 60, cada una una sola vez.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. La ventana y la lectura (D-1249)

#### CP-2211 — Abrir una notificación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2211)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Abrir una notificación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que abrir una notificación muestre su mensaje completo, la marque como leída solo en ese canal y actualice la lista y el punto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1240, D-1249, D-1251, D-1280; CU-118</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las notificaciones 1 a 4 guardadas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La notificación 2, con su mensaje de más de dos líneas.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de Martín Sosa, abrir la notificación 2.</td></tr><tr><td>2</td><td>Abrirla de nuevo.</td></tr><tr><td>3</td><td>Con la sesión de la gerente, abrir la notificación 2 desde &quot;Gestión&quot;.</td></tr><tr><td>4</td><td>Con la sesión de la gerente, abrir la notificación 2 desde sus personales.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: una ventana con el mensaje completo y la X para cerrarla, sin otros datos; la 2 de Martín queda leída (las suyas 3, sin leer; las de Ana y la gerente, sin leer); la respuesta actualiza la notificación en la lista (sobre abierto) y el punto (1 sin leer). Paso 2: el mismo mensaje; sigue leída. Paso 3: la copia de &quot;Gestión&quot; de la gerente queda leída y su copia personal sigue sin leer; el número de &quot;Gestión&quot; baja a 2. Paso 4: su copia personal queda leída. Abrir una notificación no muestra la pantalla de carga.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2212 — Abrir una notificación sin POST

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2212)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Abrir una notificación sin POST</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que abrir una notificación (que la marca como leída) solo se acepte por POST.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1249</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las notificaciones 1 a 4 guardadas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La notificación 3 de Martín Sosa, sin leer.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de Martín, pedir abrir la notificación 3 por GET.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El servidor lo rechaza (405) y la notificación sigue sin leer.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. La pestaña &quot;Gestión&quot; (D-1250)

#### CP-2213 — La pestaña &quot;Gestión&quot; del gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2213)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pestaña &quot;Gestión&quot; del gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pestaña &quot;Gestión&quot; traiga al gerente todas las notificaciones de ese canal, sin marcarlas como leídas, con &quot;Ver más&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1248, D-1250; CU-118, RNF-10</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las notificaciones 1 a 4 guardadas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1 y, en el paso 2, 60 notificaciones más para la gerente por &quot;Gestión&quot; (sin leer), una por hora hasta el 21/11/2026 a las 23:00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de la gerente, pedir la pestaña &quot;Gestión&quot;.</td></tr><tr><td>2</td><td>Con las 60 más guardadas, pedir la pestaña &quot;Gestión&quot; y tocar &quot;Ver más&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la 4, la 3 y la 2, sin leer, y la 1, leída, en ese orden; ninguna queda marcada como leída. Paso 2: primero las 50 más recientes (la 4, la 3, la 2 y 47 de las nuevas) y &quot;Ver más&quot;; después las 14 restantes, sin &quot;Ver más&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2214 — El empleado y la pestaña &quot;Gestión&quot;

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2214)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El empleado y la pestaña &quot;Gestión&quot;</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el empleado no vea la pestaña &quot;Gestión&quot; ni pueda pedirla ni abrir una notificación por ese canal.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1244, D-1250</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las notificaciones 1 a 4 guardadas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de Martín Sosa, cargar una pantalla del sistema (el inventario).</td></tr><tr><td>2</td><td>Pedir la pestaña &quot;Gestión&quot; escribiendo su dirección.</td></tr><tr><td>3</td><td>Pedir abrir la notificación 3 por el canal &quot;Gestión&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el panel no tiene la pestaña &quot;Gestión&quot;. Paso 2: ninguna notificación de &quot;Gestión&quot; (ni la 4, que no le llegó). Paso 3: el servidor responde que no existe (404) y la copia de &quot;Gestión&quot; de la gerente sigue sin leer.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 5. El punto y la sesión (D-1251, D-1252)

#### CP-2215 — El punto de aviso y el número de &quot;Gestión&quot;

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2215)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El punto de aviso y el número de &quot;Gestión&quot;</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la consulta del punto cuente las personales sin leer y, para el gerente, las de &quot;Gestión&quot; aparte.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1250, D-1251</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las notificaciones 1 a 4 guardadas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de Martín Sosa, consultar el punto.</td></tr><tr><td>2</td><td>Con la sesión de la gerente, consultar el punto.</td></tr><tr><td>3</td><td>La gerente abre la 2 desde sus personales y las tres de &quot;Gestión&quot; sin leer; consulta el punto.</td></tr><tr><td>4</td><td>Martín abre la 2 y la 3; consulta el punto.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el punto con 2 sin leer, sin número de &quot;Gestión&quot;. Paso 2: el punto con 1 (la 2) y &quot;Gestión (3)&quot;. Paso 3: sin punto (0) y &quot;Gestión&quot; sin número. Paso 4: sin punto (0).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2216 — La consulta del punto no renueva la sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2216)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La consulta del punto no renueva la sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la consulta periódica del punto no alargue la sesión, que los demás pedidos del panel sí, y que con la sesión vencida la consulta lleve al inicio de sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1252</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las notificaciones 1 a 4 guardadas. Martín Sosa inició sesión el 23/11/2026 a las 12:00 (vence a las 14:00).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Las horas 13:00, 13:30 y 15:31 del 23/11/2026.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 13:00, consultar el punto (como HTMX).</td></tr><tr><td>2</td><td>A las 13:30, abrir el panel.</td></tr><tr><td>3</td><td>A las 15:31 (dos horas y un minuto después del paso 2), consultar el punto (como HTMX).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: responde el punto y la sesión sigue venciendo a las 14:00. Paso 2: la sesión pasa a vencer a las 15:30. Paso 3: la sesión venció: la respuesta lleva la página al inicio de sesión con el aviso de sesión vencida (HX-Redirect a &quot;?sesion_vencida=1&quot;).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2217 — El panel sin sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2217)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El panel sin sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que nada del panel responda sin una sesión iniciada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1244</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las notificaciones 1 a 4 guardadas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Sin sesión.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la lista, cada pestaña, el punto y abrir la notificación 3.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada pedido lleva al inicio de sesión, sin ninguna notificación; la 3 sigue sin leer.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 6. El panel en la página (D-1245, D-1251, D-1253)

#### CP-2218 — El panel en la página

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2218)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El panel en la página</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada pantalla lleve el panel con sus pestañas y las instrucciones para consultar el punto, sin lo que se quitó del ejemplo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1245, D-1250, D-1251, D-1253, D-1280</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las notificaciones 1 a 4 guardadas.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 1.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la sesión de la gerente, cargar una pantalla del sistema (el inventario).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El panel tiene las pestañas &quot;Todas&quot;, &quot;Leídas&quot;, &quot;No leídas&quot; y &quot;Gestión&quot;; el botón consulta el punto al cargar la página, cada 10 segundos solo con la pestaña a la vista y al volver a ella; abrir el panel pide la lista. No tiene &quot;Marcar todo como leído&quot; ni las notificaciones de ejemplo (&quot;VTA-0231&quot;, &quot;PED-0044&quot;). Ni las pestañas ni la lista del panel muestran la pantalla de carga.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>
