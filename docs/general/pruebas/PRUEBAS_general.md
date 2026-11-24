# Pruebas — Generales del sistema

| | |
|---|---|
| **Alcance** | Lo que no es propio de un módulo y afecta a todas las pantallas: la sesión del usuario (duración y pedidos de HTMX sin sesión), los atajos de teclado (Escape) el token CSRF de los pedidos de HTMX, las hojas de estilo de las pantallas y la configuración del servidor (dominio, HTTPS detrás de Nginx, el dispositivo en el bloqueo por intentos fallidos y el registro de los errores) El rendimiento del alta de cada módulo (D-1297, RNF-12). |
| **Código de pruebas** | `apps/comun/tests/test_sesion.py`, `apps/comun/tests/test_csrf.py`, `apps/comun/tests/test_estilos.py` y `apps/comun/tests/test_produccion.py` |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global. "Resultado obtenido" y "Estado" se completan después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** El comportamiento común a todas las pantallas, usando como ejemplo algunas de ellas (la del inventario y la ventana del alta manual del descuento por expiración).
- **Cómo.** Pruebas de integración con el cliente de pruebas de Django: cada caso pide la pantalla como lo haría el navegador (con o sin el encabezado de HTMX) y verifica la respuesta.
- **La configuración del servidor.** Las pruebas cargan `config/settings/production.py` con un dominio de ejemplo (`gestiongama.ejemplo.com`) y aplican solo los ajustes que ese archivo agrega o cambia respecto de `base.py`; la base de datos y la caché siguen siendo las de las pruebas. Los pedidos se arman como los pasa Nginx: desde 127.0.0.1, con el dominio, `X-Forwarded-Proto: https` y `X-Real-IP`.
- **Qué no se prueba automáticamente.** Lo que ocurre solo en la página (JavaScript), como los atajos de teclado (D-227): se verifica a mano.

---

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-227 | **Sin atajos con la tecla Escape** (decisión del autor, 21/10/2026; registrada antes en el documento de pantallas de descuentos). El sistema no reacciona a Escape: no cierra las ventanas, el panel de notificaciones, la pantalla de carga ni los globos de ayuda. Esas reacciones venían del código anterior a las pruebas (`templates/base.html`, `templates/partials/notificaciones.html`, `static/js/cargando.js` y `static/js/tooltip.js`) y no estaban en la documentación ni en las decisiones. Las ventanas se cierran con sus botones; en la del alta automática del descuento por expiración, la cruz cancela (D-222). No tiene pruebas automáticas, porque es comportamiento de la página: se verifica a mano. |
| D-245 | **Duración de la sesión** (decisión del autor, 22/10/2026): vence después de dos horas sin actividad; cada pedido renueva el plazo. Cerrar el navegador no la cierra. Antes duraba dos semanas desde el inicio de sesión (el valor por defecto de Django). |
| D-246 | **Pedido de HTMX sin sesión.** Si un pedido de HTMX llega sin sesión (venció, o se cerró en otra pestaña), la respuesta le indica a HTMX que lleve la página entera al inicio de sesión (`HX-Redirect`), en lugar de la redirección normal, que HTMX seguía por su cuenta y mostraba la pantalla de inicio de sesión dentro de la ventana o de la parte de la página que se actualizaba. Se resuelve en un solo lugar para todo el sistema. La dirección lleva `?sesion_vencida=1` y la pantalla de inicio de sesión muestra Su sesión venció. Inicie sesión nuevamente. Los pedidos normales (por ejemplo, escribir la dirección) siguen redirigiendo como antes. |
| D-247 | **Después de iniciar sesión** se va siempre a la pantalla del inventario, como antes. Volver a la pantalla donde estaba el usuario queda para más adelante: el `next` se tomaría de la página abierta (`HX-Current-URL`), se aceptaría solo una dirección del propio sistema (`url_has_allowed_host_and_scheme`) y la pantalla de inicio de sesión lo conservaría en un campo oculto. |
| D-249 | **Token CSRF en un solo lugar** (decisión del autor, 22/10/2026). Todo pedido que modifica datos envía el token CSRF. La página lo declara una sola vez, en `<body>` de `templates/base.html` (`hx-headers` con `X-CSRFToken`), y lo heredan todos los pedidos de HTMX de la página, también los de los botones que no están dentro de un formulario y los de las ventanas que se cargan después. Se quitan las declaraciones repetidas de las pantallas (los botones Activar y Desactivar de la pestaña por plazo y la ventana para modificar los lotes). El botón del tema, que usa JavaScript sin HTMX, toma el token del mismo lugar en lugar de leerlo de la cookie, y deja de depender de cómo se configure la cookie. Corrige la cruz del alta automática del descuento por expiración (D-222), que era rechazada (403) por no enviar el token. Los formularios conservan su `{% csrf_token %}`. El botón del tema no tiene pruebas automáticas (es JavaScript): se verifica a mano que el cambio se vea al instante y se mantenga al recargar y al volver a iniciar sesión. |
| D-358 | **Hojas de estilo de las pantallas** (decisión del autor, 28/10/2026). Lo que comparten las pantallas de listas (barra superior y contador, botones, panel, filtros, tabla, fila desplegable, estado vacío, paginación y pestañas) va en `static/css/pantallas.css`, que carga `templates/base.html` después de `modales.css`. Cada pantalla carga solo su propia hoja (`inventario.css`, `descuentos.css`, `ventas.css`) y nunca la de otro módulo: la pantalla de descuentos cargaba `inventario.css`, heredado del prototipo visual. Las reglas se mueven sin cambiar su contenido ni su prioridad. |
| D-760 | **La configuración del servidor** (decisión del autor, 13/11/2026). El servidor usa `config/settings/production.py`. Los errores no se muestran en pantalla (`DEBUG = False`). Solo se aceptan los pedidos dirigidos a los dominios de `HOSTS_EXTRA` del `.env` del servidor: un pedido dirigido a otro nombre, a `localhost` o a la IP se rechaza (400), para que nadie pueda hacer que el sistema arme enlaces con un nombre falso. Los formularios enviados desde el propio sitio por https se aceptan y los de otro origen se rechazan (403); Django ya acepta los del mismo sitio, así que no hace falta una lista de orígenes confiables (`CSRF_TRUSTED_ORIGINS`, que se quitó). |
| D-761 | **HTTPS detrás de Nginx** (decisión del autor, 13/11/2026). Nginx recibe la conexión cifrada y se la pasa a Django sin cifrar, dentro del servidor, avisando con `X-Forwarded-Proto: https` (`SECURE_PROXY_SSL_HEADER`). Un pedido que llega sin ese aviso (entró por http) se redirige a la misma dirección con https (301). Las cookies de la sesión y del token CSRF viajan solo cifradas (`Secure`), para que nadie pueda copiarlas en una red abierta. El navegador recuerda durante una hora, con los subdominios, que el sitio es solo https (HSTS; el plazo se puede subir cuando todo esté estable); la lista *preload* de los navegadores no se usa, porque un subdominio de cloudapp.azure.com no puede inscribirse, y su advertencia se silencia. Las direcciones que arma el sistema, como la de vuelta de Google, usan https. |
| D-762 | **El dispositivo detrás de Nginx** (decisión del autor, 13/11/2026; completa D-588). Detrás de Nginx todos los pedidos llegan desde la dirección de Nginx; si se usara esa, 5 fallos de una persona bloquearían a todos. En el servidor (`DETRAS_DE_PROXY = True` en `production.py`) el dispositivo se reconoce por la dirección que Nginx pone en `X-Real-IP`, que Nginx reemplaza siempre (nadie puede inventarla). Si un pedido llega sin ese encabezado, se usa la dirección de la conexión (opción a, elegida por el autor). En la PC (`DETRAS_DE_PROXY = False`, el valor de `base.py`) se usa la dirección de la conexión y el encabezado se ignora, porque cualquiera podría inventarlo para esquivar el bloqueo. Se cambia solo en `direccion_del_dispositivo`. Límite aceptado por el autor: los que comparten una misma conexión a internet (por ejemplo, las computadoras de la ferretería) salen con la misma dirección y cuentan como un mismo dispositivo. El bloqueo dura 20 segundos (D-765). |
| D-763 | **El registro de los errores** (decisión del autor, 13/11/2026). En el servidor, los errores y las advertencias se escriben en la salida del proceso, que systemd guarda y se consulta con `journalctl`; sin esto, con `DEBUG = False` el detalle de un error no quedaría en ningún lado. Los mensajes informativos no se escriben. |
| D-764 | **Gunicorn** (decisión del autor, 13/11/2026) ejecuta Django en el servidor (`requirements.txt`); `runserver` es solo para la PC. No tiene prueba automática: se verifica al instalarlo. |
| D-1297 | **El rendimiento del alta de cada módulo** (pedido del autor y respuestas 1226, 1235, 1236, 1239 b, 1240 y 1246, 24/11/2026; RNF-12). Un caso por módulo mide su alta por la pantalla real: inventario (alta de producto empaquetado, CU-01, CP-2267), proveedores (alta de proveedor, CU-28, CP-2268), usuarios (confirmar registro, CU-42, CP-2269), roles (alta de rol, CP-2270), ventas (registrar venta, CU-76, CP-2271), descuentos (alta de descuento por plazo, CU-87, CP-2272), pedidos (crear pedido, CU-101, CP-2273), clientes (alta de cliente, CP-2274). Informes y auditoría no se miden: generar un informe o un reporte corre en segundo plano y le llega al usuario por correo, así que no importa si tarda un poco más o menos (respuesta 1246); notificaciones no tiene un alta que haga el usuario. La base ya tiene 1000 productos, 500 ventas en los dos meses terminados, 200 clientes, 100 proveedores (uno con un catálogo de los 1000 productos), 1000 logs (el alta de cada producto) y 100 usuarios activos, más una cuenta pendiente. El volumen se carga una sola vez para las ocho pruebas, con las operaciones reales del sistema, antes de medir, dentro de una transacción que se deshace al final; cada prueba deshace su alta al terminar. Se mide desde que el usuario toca el botón que confirma el alta hasta que recibe la respuesta, con todo lo que dispara (correos, anuncios y tareas, que en las pruebas se ejecutan dentro del pedido): menos de 5 segundos. Cada prueba verifica además que el alta se haya hecho. Las ocho pruebas están en `apps/comun/tests/test_rendimiento_altas.py`; cada caso, en el documento de su módulo. Corren en la PC. |

---

## 3. Casos de prueba

### 1. Sesión del usuario

#### CP-467 — La sesión dura dos horas sin actividad

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-467)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La sesión dura dos horas sin actividad</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada pedido renueve el plazo de la sesión a dos horas y que cerrar el navegador no la cierre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, middleware y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-245</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. </td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inventario.</td></tr><tr><td>2</td><td>Volver a pedirla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Las dos respuestas renuevan la cookie de la sesión por dos horas (7200 segundos), aunque la sesión no haya cambiado. La sesión no vence al cerrar el navegador.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado en el caso (fase verde 1 general, 22/10/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-468 — Un pedido de HTMX sin sesión lleva la página al inicio de sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-468)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un pedido de HTMX sin sesión lleva la página al inicio de sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si un pedido de una ventana (abrirla o presionar uno de sus botones) llega sin sesión, la respuesta lleve la página entera al inicio de sesión, con el aviso, en lugar de mostrar esa página dentro de la ventana.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, middleware y plantilla), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-246</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada (venció o se cerró en otra pestaña). El usuario tenía abierta la pantalla de descuentos.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir con HTMX la ventana del alta manual del descuento por expiración.</td></tr><tr><td>2</td><td>Enviar con HTMX su &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso la respuesta indica a HTMX que lleve la página entera a /usuarios/login/?sesion_vencida=1 y no trae el contenido de esa pantalla (para que HTMX no lo coloque dentro de la ventana); la pantalla de inicio de sesión se carga después, en un pedido normal (CP-470).</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado en los 2 casos (fase verde 1 general, 22/10/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-469 — Los demás pedidos no cambian

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-469)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los demás pedidos no cambian</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un pedido normal sin sesión siga redirigiendo al inicio de sesión como hasta ahora, y que un pedido de HTMX con sesión se responda normalmente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, middleware y plantilla), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-246</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Sin sesión, y después con una sesión iniciada por un empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión, pedir la pantalla del inventario (escribiendo la dirección).</td></tr><tr><td>2</td><td>Con sesión, pedir con HTMX la ventana del alta manual.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Caso 1: se redirige al inicio de sesión, sin la indicación para HTMX. Caso 2: se muestra la ventana, sin la indicación para HTMX.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado en los 2 casos (fase verde 1 general, 22/10/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-470 — Aviso de sesión vencida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-470)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aviso de sesión vencida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pantalla de inicio de sesión muestre el aviso solo cuando se llega por un pedido sin sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, middleware y plantilla), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-246</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada (venció o se cerró en otra pestaña). </td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir /usuarios/login/?sesion_vencida=1.</td></tr><tr><td>2</td><td>Pedir /usuarios/login/.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Caso 1: se muestra Su sesión venció. Inicie sesión nuevamente. Caso 2: no se muestra.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado en los 2 casos (fase verde 1 general, 22/10/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-471 — Después de iniciar sesión se va al inventario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-471)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Después de iniciar sesión se va al inventario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al iniciar sesión desde el aviso de sesión vencida, se vaya a la pantalla del inventario, como siempre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, middleware y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-247</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada (venció o se cerró en otra pestaña). Existe el empleado empleado@gama.com, activo, con su contraseña.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar sesión desde /usuarios/login/?sesion_vencida=1.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se redirige a la pantalla del inventario.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado en el caso (fase verde 1 general, 22/10/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Token CSRF de los pedidos de HTMX

#### CP-473 — La página declara el token una sola vez

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-473)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La página declara el token una sola vez</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la página declare el token CSRF una sola vez, en &lt;body&gt;, y que ni los botones de la página ni las ventanas que se cargan dentro de ella lo repitan.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, middleware y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-249</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; con el descuento por plazo &quot;Verano&quot; y el descuento por expiración &quot;Vencimiento latex&quot;. El cliente controla el token CSRF.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de descuentos, pestaña por plazo (con los botones Activar y Desactivar).</td></tr><tr><td>2</td><td>Pedir con HTMX la ventana para modificar los lotes de &quot;Vencimiento latex&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &lt;body&gt; declara el token para los pedidos de HTMX (hx-headers con X-CSRFToken) y es la única declaración de la página. Paso 2: la ventana no declara el token.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado en el caso (fase verde 2 general, 22/10/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-474 — Un botón fuera de un formulario se acepta con el token de la página

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-474)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un botón fuera de un formulario se acepta con el token de la página</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un botón de HTMX que no está dentro de un formulario (la cruz del alta automática del descuento por expiración) se acepte cuando envía el token que declara la página, como lo hace HTMX.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, middleware y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-249; D-222</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot;, sin descuento por expiración. El cliente controla el token CSRF.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inventario y tomar el token de &lt;body&gt;.</td></tr><tr><td>2</td><td>Enviar con HTMX la cruz del alta automática del descuento de LAT004, con ese token.</td></tr><tr><td>3</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: el pedido se acepta y la respuesta recarga la pantalla. Paso 3: se informa que no se creó el descuento por expiración de &quot;Latex interior 4 L&quot;.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado en el caso (fase verde 2 general, 22/10/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-475 — Sin el token el pedido se rechaza

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-475)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el token el pedido se rechaza</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la protección siga activa: el mismo pedido sin el token se rechaza y no hace nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, middleware y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-249</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot;, sin descuento por expiración. El cliente controla el token CSRF. La pantalla del inventario está abierta.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar con HTMX la cruz del alta automática del descuento de LAT004, sin el token.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el pedido se rechaza (403). Paso 2: no se informa nada sobre el descuento.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado en el caso (fase verde 2 general, 22/10/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. Hojas de estilo de las pantallas

#### CP-682 — La pantalla de inventario carga solo sus estilos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-682)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pantalla de inventario carga solo sus estilos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pantalla de inventario cargue la hoja general de las pantallas y la suya, y ninguna de otro módulo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-358</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de inventario y leer las hojas de estilo que carga.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Carga pantallas.css y inventario.css; no carga descuentos.css ni ventas.css.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado en el caso (fase verde 3 general, 28/10/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-683 — La pantalla de descuentos carga solo sus estilos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-683)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pantalla de descuentos carga solo sus estilos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pantalla de descuentos cargue la hoja general de las pantallas y la suya, y ninguna de otro módulo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-358</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de descuentos y leer las hojas de estilo que carga.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Carga pantallas.css y descuentos.css; no carga inventario.css ni ventas.css.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado en el caso (fase verde 3 general, 28/10/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-684 — La pantalla de ventas carga solo sus estilos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-684)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pantalla de ventas carga solo sus estilos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pantalla de ventas, en sus dos pestañas, cargue la hoja general de las pantallas y la suya, y ninguna de otro módulo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-352, D-358</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de ventas (pestaña Ventas) y leer las hojas de estilo que carga.</td></tr><tr><td>2</td><td>Ídem con la pestaña Reservas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos carga pantallas.css y ventas.css; no carga inventario.css ni descuentos.css.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado en los 2 pasos (fase verde 10 de ventas, 28/10/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. Configuración del servidor

#### CP-1377 — Solo se aceptan los dominios del sistema

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1377)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo se aceptan los dominios del sistema</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el sistema responda solo a los pedidos dirigidos a su dominio y que un error no muestre su detalle.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, middleware y configuración), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-760</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La configuración es la del servidor (config/settings/production.py, con HOSTS_EXTRA = gestiongama.ejemplo.com). Los pedidos llegan por Nginx: desde 127.0.0.1, dirigidos a gestiongama.ejemplo.com, con X-Forwarded-Proto: https y con X-Real-IP 181.10.20.30, salvo que el paso diga otra cosa.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inicio de sesión.</td></tr><tr><td>2</td><td>Ídem, dirigido a otro.com.</td></tr><tr><td>3</td><td>Ídem, dirigido a localhost.</td></tr><tr><td>4</td><td>Ídem, dirigido a la IP 20.1.2.3.</td></tr><tr><td>5</td><td>Pedir una dirección que no existe (/no-existe/).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se muestra la pantalla (200). Pasos 2 a 4: el pedido se rechaza (400). Paso 5: responde 404 sin mostrar la lista de direcciones del sistema.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado en los 5 pasos (fase verde 5 general, 14/11/2026; el paso 5 se agregó en la mutación 5 general).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1378 — Un pedido por http se redirige a https

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1378)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un pedido por http se redirige a https</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que quien entra sin cifrar sea llevado a la misma dirección con https.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, middleware y configuración), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-761</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La configuración es la del servidor (config/settings/production.py, con HOSTS_EXTRA = gestiongama.ejemplo.com). Los pedidos llegan por Nginx: desde 127.0.0.1, dirigidos a gestiongama.ejemplo.com, con X-Forwarded-Proto: https y con X-Real-IP 181.10.20.30, salvo que el paso diga otra cosa.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir /login/?sesion_vencida=1 sin el aviso de Nginx de que llegó cifrado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Redirige (301) a https://gestiongama.ejemplo.com/login/?sesion_vencida=1.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 general, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1379 — Un pedido por https pide recordar https

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1379)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un pedido por https pide recordar https</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la respuesta le pida al navegador recordar que el sitio es solo https.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, middleware y configuración), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-761</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La configuración es la del servidor (config/settings/production.py, con HOSTS_EXTRA = gestiongama.ejemplo.com). Los pedidos llegan por Nginx: desde 127.0.0.1, dirigidos a gestiongama.ejemplo.com, con X-Forwarded-Proto: https y con X-Real-IP 181.10.20.30, salvo que el paso diga otra cosa.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inicio de sesión.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra la pantalla (200), con Strict-Transport-Security: max-age=3600; includeSubDomains.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 general, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1380 — Las cookies solo viajan por https

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1380)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las cookies solo viajan por https</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las cookies del token CSRF y de la sesión se marquen para viajar solo cifradas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, middleware y configuración), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-761</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La configuración es la del servidor (config/settings/production.py, con HOSTS_EXTRA = gestiongama.ejemplo.com). Los pedidos llegan por Nginx: desde 127.0.0.1, dirigidos a gestiongama.ejemplo.com, con X-Forwarded-Proto: https y con X-Real-IP 181.10.20.30, salvo que el paso diga otra cosa. Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inicio de sesión.</td></tr><tr><td>2</td><td>Iniciar sesión con Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la cookie del token CSRF sale marcada Secure. Paso 2: se inicia la sesión y la cookie de la sesión sale marcada Secure.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 general, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1381 — Los formularios del dominio se aceptan, los de otro origen no

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1381)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los formularios del dominio se aceptan, los de otro origen no</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con el control del token CSRF activo, se acepte el formulario enviado desde el propio sitio por https y se rechace el enviado desde otro sitio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, middleware y configuración), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-760</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La configuración es la del servidor (config/settings/production.py, con HOSTS_EXTRA = gestiongama.ejemplo.com). Los pedidos llegan por Nginx: desde 127.0.0.1, dirigidos a gestiongama.ejemplo.com, con X-Forwarded-Proto: https y con X-Real-IP 181.10.20.30, salvo que el paso diga otra cosa. Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado. El navegador controla el token CSRF.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la pantalla del inicio de sesión e iniciar sesión con Pérez, con el token, desde el origen https://gestiongama.ejemplo.com.</td></tr><tr><td>2</td><td>En otro navegador, ídem desde el origen https://otro.com.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se inicia la sesión. Paso 2: el pedido se rechaza (403) y no se inicia la sesión.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 general, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1382 — La vuelta de Google usa https y el dominio

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1382)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La vuelta de Google usa https y el dominio</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, en el servidor, la dirección de vuelta que se le envía a Google sea la del dominio con https.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, middleware y configuración), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-761, CU-48</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La configuración es la del servidor (config/settings/production.py, con HOSTS_EXTRA = gestiongama.ejemplo.com). Los pedidos llegan por Nginx: desde 127.0.0.1, dirigidos a gestiongama.ejemplo.com, con X-Forwarded-Proto: https y con X-Real-IP 181.10.20.30, salvo que el paso diga otra cosa.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar el botón de Google del inicio de sesión.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Lleva a Google (302) con la dirección de vuelta https://gestiongama.ejemplo.com/google/vuelta/.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 general, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1383 — Detrás de Nginx, los intentos se cuentan por dispositivo real

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1383)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Detrás de Nginx, los intentos se cuentan por dispositivo real</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, aunque todos los pedidos lleguen desde Nginx, los intentos fallidos se cuenten por la dirección real de cada dispositivo, y que sin esa dirección se use la de la conexión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, middleware y configuración), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-762, D-588, D-765</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La configuración es la del servidor (config/settings/production.py, con HOSTS_EXTRA = gestiongama.ejemplo.com). Los pedidos llegan por Nginx: desde 127.0.0.1, dirigidos a gestiongama.ejemplo.com, con X-Forwarded-Proto: https y con X-Real-IP 181.10.20.30, salvo que el paso diga otra cosa. Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Intentar 5 veces con credenciales inválidas desde el dispositivo 181.10.20.30.</td></tr><tr><td>2</td><td>Desde 181.10.20.30, iniciar sesión con Pérez.</td></tr><tr><td>3</td><td>Desde 190.5.6.7, iniciar sesión con Pérez.</td></tr><tr><td>4</td><td>En otro navegador, sin X-Real-IP, intentar 5 veces con credenciales inválidas (nadie@gama.com).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: Demasiados intentos fallidos. Intente nuevamente en 20 segundos., sin iniciar la sesión. Paso 3: se inicia la sesión y va al inventario. Paso 4: se anuncia &quot;Inicio de sesión bloqueado&quot; con &quot;5 intentos fallidos desde el dispositivo 127.0.0.1, con el correo nadie@gama.com.&quot;</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 general, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1384 — En la PC, el encabezado no esquiva el bloqueo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1384)</th></tr>
<tr><th align="left">Título</th><td colspan="2">En la PC, el encabezado no esquiva el bloqueo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con la configuración de la PC, la dirección que manda el pedido en X-Real-IP no se use, para que no se pueda esquivar el bloqueo inventándola.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista y formulario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-762, D-588, D-765</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La configuración es la de la PC. Existen los roles y permisos iniciales y el usuario activo &quot;Pérez, Juan&quot; (juan@gama.com, contraseña &quot;Ferre#2026&quot;), con el rol Empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde 192.168.100.20, intentar 5 veces con credenciales inválidas, cada vez con un X-Real-IP distinto.</td></tr><tr><td>2</td><td>Desde 192.168.100.20, con otro X-Real-IP, iniciar sesión con Pérez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: Demasiados intentos fallidos. Intente nuevamente en 20 segundos., sin iniciar la sesión.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 general, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1385 — Los errores y las advertencias quedan registrados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1385)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los errores y las advertencias quedan registrados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con el registro de mensajes del servidor, los errores y las advertencias se escriban en la salida del proceso y los mensajes informativos no.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (configuración del registro de mensajes), caja blanca</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-763</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Se aplica el registro de mensajes de config/settings/production.py.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Django registra un error.</td></tr><tr><td>2</td><td>Django registra una advertencia.</td></tr><tr><td>3</td><td>Django registra un mensaje informativo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: aparecen en la salida del proceso. Paso 3: no aparece.</td></tr>
<tr><th align="left">Resultado obtenido</th><td colspan="2">Igual al esperado (fase verde 5 general, 14/11/2026).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

### 4.1 Casos en orden numérico

| CP | Título | Sección |
|---|---|---|
| CP-467 | La sesión dura dos horas sin actividad | 1 |
| CP-468 | Un pedido de HTMX sin sesión lleva la página al inicio de sesión | 1 |
| CP-469 | Los demás pedidos no cambian | 1 |
| CP-470 | Aviso de sesión vencida | 1 |
| CP-471 | Después de iniciar sesión se va al inventario | 1 |
| CP-473 | La página declara el token una sola vez | 2 |
| CP-474 | Un botón fuera de un formulario se acepta con el token de la página | 2 |
| CP-475 | Sin el token el pedido se rechaza | 2 |
| CP-682 | La pantalla de inventario carga solo sus estilos | 3 |
| CP-683 | La pantalla de descuentos carga solo sus estilos | 3 |
| CP-684 | La pantalla de ventas carga solo sus estilos | 3 |
| CP-1377 | Solo se aceptan los dominios del sistema | 4 |
| CP-1378 | Un pedido por http se redirige a https | 4 |
| CP-1379 | Un pedido por https pide recordar https | 4 |
| CP-1380 | Las cookies solo viajan por https | 4 |
| CP-1381 | Los formularios del dominio se aceptan, los de otro origen no | 4 |
| CP-1382 | La vuelta de Google usa https y el dominio | 4 |
| CP-1383 | Detrás de Nginx, los intentos se cuentan por dispositivo real | 4 |
| CP-1384 | En la PC, el encabezado no esquiva el bloqueo | 4 |
| CP-1385 | Los errores y las advertencias quedan registrados | 4 |

### 4.2 Sección → casos

| Sección | CP |
|---|---|
| 1. Sesión del usuario | CP-467, CP-468, CP-469, CP-470, CP-471 |
| 2. Token CSRF de los pedidos de HTMX | CP-473, CP-474, CP-475 |
| 3. Hojas de estilo de las pantallas | CP-682, CP-683, CP-684 |
| 4. Configuración del servidor | CP-1377, CP-1378, CP-1379, CP-1380, CP-1381, CP-1382, CP-1383, CP-1384, CP-1385 |

### 4.3 Elemento de la documentación → casos

| Elemento | CP |
|---|---|
| D-222 | CP-474 |
| D-245 | CP-467 |
| D-246 | CP-468, CP-469, CP-470 |
| D-247 | CP-471 |
| D-249 | CP-473, CP-474, CP-475 |
| D-358 | CP-682, CP-683, CP-684 |
| D-352 | CP-684 |
| D-760 | CP-1377, CP-1381 |
| D-761 | CP-1378, CP-1379, CP-1380, CP-1382 |
| D-762 | CP-1383, CP-1384 |
| D-763 | CP-1385 |
| D-588, D-765 (PRUEBAS_usuarios_pantallas.md) | CP-1383, CP-1384 |
| CU-48 | CP-1382 |
| D-1297, RNF-12 | CP-2267 a CP-2274 (en los documentos de cada módulo) |


---

## 5. Cambios a realizar en la documentación del TF

| Elemento del TF | Cambio | Decisión |
|---|---|---|
| Requisitos no funcionales generales (7.2.5) | Agregar un requisito de protección de las operaciones: toda operación que modifica datos debe verificar que el pedido provenga de una pantalla del propio sistema (token CSRF); un pedido sin esa verificación se rechaza sin realizar la operación. | D-249 |
| Requisitos no funcionales generales (7.2.5) | Agregar un requisito de comunicación cifrada: el sistema solo se usa por HTTPS; las credenciales, la sesión y los datos nunca viajan sin cifrar entre el navegador y el servidor. RNF-14 cubre los datos guardados, no los que viajan. | D-761 |
