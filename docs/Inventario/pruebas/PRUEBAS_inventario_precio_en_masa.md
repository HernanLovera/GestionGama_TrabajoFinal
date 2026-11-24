# Pruebas — Modificar el precio de compra en masa

| | |
|---|---|
| **Módulo** | Gestión de inventario (agregado del 24/11/2026) |
| **Alcance de esta versión** | Pedido del autor del 24/11/2026 (respuestas 1192 a 1205 y la aclaración sobre el historial): el caso de uso nuevo y su botón (D-1283), quién puede (D-1284), qué productos alcanza (D-1285), los filtros (D-1286), el porcentaje y el cálculo (D-1287), la ventana y la confirmación con contraseña (D-1288), todo o nada (D-1289), el historial de los productos (D-1290), el log (D-1291), la notificación (D-1292), cómo se prueba (D-1293) la cantidad del mensaje (D-1294) y la dirección del navegador (D-1295). |
| **Código de pruebas** | `apps/inventario/tests/test_vistas_precio_en_masa.py` |
| **Documentos relacionados** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (la fórmula de cálculo y el historial del producto), `docs/Auditoria/pruebas/PRUEBAS_auditoria_pantalla_logs.md` (los datos sueltos de un log, D-1282), `docs/Notificaciones/pruebas/PRUEBAS_notificaciones_destinatarios.md` (la tabla de destinatarios) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-2248 y D-1283 en adelante). "Estado" se completa después de implementar.

---

## 1. Estrategia

- **Qué se prueba.** El botón y la ventana (D-1283), el permiso (D-1284), qué productos alcanza cada combinación de filtros (D-1285, D-1286), el porcentaje y el cálculo de los precios (D-1287), la confirmación con la cantidad y la contraseña, y volver con lo cargado (D-1288), que si algo falla no cambie ningún precio (D-1289), las entradas del historial (D-1290), el log (D-1291) y la notificación (D-1292). Un caso recorre el caso de uso de principio a fin.
- **Cómo.** Pruebas de integración con el cliente de pruebas de Django, como las demás pantallas de inventario (D-1293). La fórmula vigente es la de las pruebas de inventario: IVA 21 % y ganancia 103 % (precio de venta = 2,24 × precio de compra).
- **Datos** (los usan todos los casos, salvo que el caso diga otra cosa).
  - La gerente Gabriela Gómez (gerente@gama.com), con contraseña &quot;Ferre#2026&quot; (la de los usuarios de prueba); el empleado Martín Sosa (martin@gama.com), sin el permiso nuevo.
  - Las categorías: Herramientas, con la subcategoría Manuales (y, dentro de ella, Destornilladores) y la subcategoría Eléctricas; y Fijaciones. Las marcas: Tramontina y Bahco.
  - Los productos empaquetados:

| Código | Nombre | Categoría | Marca | Precio de compra | Precio de venta | Notas |
|---|---|---|---|---|---|---|
| MAR001 | Martillo carpintero 500 g | Herramientas › Manuales | Tramontina | 5000.00 | 11200.00 | |
| DES001 | Destornillador plano 6 mm | Herramientas › Manuales › Destornilladores | Tramontina | 1200.00 | 2688.00 | |
| TAL001 | Taladro percutor 650 W | Herramientas › Eléctricas | Bahco | 45000.00 | 100800.00 | |
| TOR001 | Caja de tornillos 6x40 | Fijaciones | Bahco | 1000.00 | 2240.00 | fraccionable: TOR001F, 100 unidades, a 22.40 cada una |
| CLV001 | Caja de clavos 2 pulgadas | Fijaciones | Tramontina | 833.33 | 1866.66 | |
| LLA001 | Llave francesa 10&quot; | Herramientas › Manuales | Tramontina | 7000.00 | 15680.00 | dada de baja |
| PIN001 | Pincel 2 pulgadas | Herramientas › Manuales | Tramontina | 0.00 | 0.00 | sin precio de compra |

---

## 2. Decisiones del autor

| Decisión | Detalle |
|---|---|
| D-1283 | **El caso de uso y el botón** (pedido del autor y respuesta 1202, 24/11/2026). Un caso de uso nuevo del inventario: modificar en un porcentaje el precio de compra de los productos que cumplen los filtros elegidos. En la pantalla de inventario, el botón &quot;Modificar precio en masa&quot; va abajo a la derecha del bloque de filtros; abre la ventana &quot;Modificar precio en masa&quot;, con el ajuste (&quot;Aumentar&quot;, elegido al abrir, o &quot;Disminuir&quot;, y el porcentaje, vacío) y los productos alcanzados (los filtros), y los botones &quot;Aceptar&quot; y &quot;Cancelar&quot;. Como el resto del sistema, una dirección por paso: mostrar la ventana, pedir la confirmación, volver a la ventana y aplicar. Es un cambio al TF: un caso de uso nuevo y su permiso. |
| D-1284 | **Quién puede** (respuesta del autor 1198, 24/11/2026). Un permiso nuevo, &quot;Modificar precio en masa&quot; (`inventario.modificar_precio_en_masa`), que al instalarse recibe solo el rol Gerente, como la fórmula de cálculo; el gerente puede dárselo a otro rol. El botón aparece solo para quien lo tiene, y el servidor también lo controla en cada paso. |
| D-1285 | **Qué productos alcanza** (respuesta del autor 1192, 24/11/2026). Los productos empaquetados activos con precio de compra mayor que 0 que cumplen los filtros. Los dados de baja y los de precio de compra 0 quedan afuera (como en el recálculo de la fórmula). Los fraccionados no tienen precio de compra propio: su precio de venta se recalcula a partir del de su paquete. |
| D-1286 | **Los filtros** (respuestas del autor 1193 y 1204, 24/11/2026). Categoría (con su subcategoría y su subcategoría 2), marca, modelo y tamaño. Cada uno empieza en &quot;---&quot; (no elegido) y ofrece &quot;Todos&quot; (o &quot;Todas&quot;) y sus valores activos. &quot;---&quot; no restringe, pero hace falta al menos un filtro distinto de &quot;---&quot;: con todos en &quot;---&quot; no se alcanza ningún producto, y con &quot;Todos&quot; en alguno se alcanza todo lo que cumpla los demás (con &quot;Todos&quot; y el resto en &quot;---&quot;, todo el catálogo). Los filtros elegidos se combinan: deben cumplirse todos. Una categoría sola incluye sus subcategorías; si se elige una subcategoría, solo los productos de esa subcategoría (y de las que tenga debajo), no los de la categoría padre; si se elige la subcategoría 2, solo los de esa. |
| D-1287 | **El porcentaje y el cálculo** (respuestas del autor 1194 y 1195, 24/11/2026). Un número entero: al disminuir, de 1 a 99 (100 dejaría el precio en 0); al aumentar, desde 1, sin otro límite que el máximo de los precios. El precio de compra nuevo es el actual por (1 + porcentaje/100) al aumentar, o por (1 − porcentaje/100) al disminuir, redondeado a centavos con la mitad hacia arriba. El precio de venta se recalcula con la fórmula vigente, y el del fraccionado a partir del de su paquete. Si algún precio superara el máximo, no se modifica ninguno y la ventana muestra un error que nombra el producto. Lo ya registrado no cambia: las reservas pendientes se cobran al precio con que se registraron. |
| D-1288 | **La ventana y la confirmación** (respuestas del autor 1196 y 1197, 24/11/2026). Al tocar &quot;Aceptar&quot;: si el porcentaje no es válido, el error junto al campo; si ningún producto cumple los filtros, el aviso &quot;Ningún producto cumple con los filtros elegidos.&quot;; si no, la confirmación: &quot;¿Está seguro? Se va a aumentar (o disminuir) un 10 % el precio de compra de 3 productos&quot; (y, si los hay, &quot;y sus N fraccionados&quot;), con la contraseña del usuario. &quot;Cancelar&quot; vuelve a la ventana con todo lo cargado. &quot;Confirmar&quot; con la contraseña correcta aplica el cambio y recarga la pantalla de inventario con el mensaje &quot;Precio de compra de 3 productos modificado con éxito.&quot;; con la contraseña incorrecta, la vuelve a pedir y no cambia nada. Ante una falla inesperada, recarga con el aviso &quot;No se pudo modificar el precio de compra. Intente nuevamente.&quot;. |
| D-1289 | **Todo o nada** (respuesta del autor 1199, 24/11/2026). Los precios se modifican en una sola transacción: cambian todos los productos alcanzados o ninguno. Los productos se bloquean en el orden de su clave, como en el recálculo de la fórmula: una venta en curso termina primero con su precio. |
| D-1290 | **El historial de los productos** (aclaración del autor, 24/11/2026). Cada producto modificado suma una entrada a su historial (CU-121) con el precio de compra y el de venta nuevos, y su fraccionado, una con su precio de venta nuevo, con la fecha y hora del cambio. Se guardan en la misma transacción: si el historial falla, no cambia ningún precio. |
| D-1291 | **El log** (respuestas del autor 1200 y 1205, 24/11/2026). La operación &quot;Modificación de precio en masa&quot; (Modificación, Inventario). De cada producto modificado, solo su código, su nombre, su precio de compra y su precio de venta, antes y después (&quot;producto&quot;, &quot;producto 2&quot;, …); de cada fraccionado, su código, su nombre y su precio de venta (&quot;fraccionado&quot;, &quot;fraccionado 2&quot;, …). Además, como datos de la operación (D-1282), el ajuste (&quot;Aumento&quot; o &quot;Disminución&quot;) y el porcentaje. |
| D-1292 | **La notificación** (respuesta del autor 1201, 24/11/2026). Le llega a todos los usuarios activos (regla &quot;todos&quot;, D-1256): &quot;Modificación de precio en masa: aumento del 10 % en el precio de compra de 3 productos (Gabriela Gómez).&quot;. Si falla, a quien la hizo (D-1258). |
| D-1293 | **Cómo se prueba** (respuesta del autor 1203, 24/11/2026). En `apps/inventario/tests/test_vistas_precio_en_masa.py`, con los datos de la sección 1. La operación se suma a la lista de las operaciones de auditoría y a la tabla de destinatarios (sus pruebas de cobertura lo controlan), y el permiso a los del rol Gerente. Se corren las pruebas de inventario, auditoría, notificaciones y roles. |
| D-1294 | **La cantidad del mensaje** (respuestas del autor 1220 y 1221, 24/11/2026). El mensaje de éxito y la notificación dicen la cantidad de productos alcanzados, la misma que mostró la confirmación, aunque alguno no cambie: un precio de pocos centavos con un porcentaje chico redondea al mismo valor (0,01 × 1,01 = 0,0101, que queda en 0,01). Ese producto no entra en el log (D-1291) ni suma una entrada a su historial (D-1290). No se prueba: el autor lo considera muy poco probable. |
| D-1295 | **El botón no cambia la dirección del navegador** (defecto que encontró el autor al probar el sistema, 24/11/2026; como D-859 de descuentos). El botón &quot;Modificar precio en masa&quot; está dentro del formulario de los filtros, que lleva los filtros a la dirección (`hx-push-url=&quot;true&quot;`), y lo heredaba: abrir la ventana cambiaba la dirección por la de la ventana, y la recarga después de confirmar la mostraba como página suelta, sin la pantalla de inventario ni sus estilos. El botón tiene `hx-push-url=&quot;false&quot;`. CP-2262 lo cuida: cada elemento que hace un pedido dentro del formulario de los filtros tiene que tenerlo. |

---

## 3. Casos de prueba

### 1. El botón, el permiso y la ventana (D-1283, D-1284, D-1295)

#### CP-2248 — El botón y la ventana

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2248)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón y la ventana</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la gerente vea el botón y que la ventana se abra con el ajuste, el porcentaje y los filtros en su estado inicial.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1283, D-1284, D-1286</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente, con sesión.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar la pantalla de inventario.</td></tr><tr><td>2</td><td>Tocar &quot;Modificar precio en masa&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el botón &quot;Modificar precio en masa&quot;. Paso 2: la ventana &quot;Modificar precio en masa&quot;, con &quot;Aumentar&quot; elegido y el porcentaje vacío; los filtros en &quot;---&quot;, con &quot;Todas&quot; o &quot;Todos&quot; y sus valores activos (las categorías Herramientas y Fijaciones; las marcas Bahco y Tramontina); los botones &quot;Aceptar&quot; y &quot;Cancelar&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2249 — Sin el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2249)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un usuario sin el permiso no vea el botón ni pueda usar ningún paso, aunque escriba la dirección.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1284</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Martín Sosa, con sesión. Aumentar 10 % la categoría Herramientas.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar la pantalla de inventario.</td></tr><tr><td>2</td><td>Pedir cada paso (mostrar, confirmar, volver y aplicar) escribiendo su dirección.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: sin el botón. Paso 2: cada paso responde que no tiene acceso; ningún precio cambia, no queda log ni notificación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2262 — El botón no cambia la dirección

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2262)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El botón no cambia la dirección</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que abrir la ventana no cambie la dirección del navegador, para que la recarga después de confirmar vuelva a la pantalla de inventario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1295; D-1283</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente, con sesión.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar la pantalla de inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Dentro del formulario de los filtros está el botón &quot;Modificar precio en masa&quot;, y todo elemento que hace un pedido (hx-get o hx-post) tiene hx-push-url=&quot;false&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Los productos alcanzados (D-1285, D-1286)

#### CP-2250 — Los filtros

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2250)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los filtros</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica qué productos alcanza cada combinación de filtros, por la cantidad que informa la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra (partición de equivalencia)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1285, D-1286, D-1288</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente. Aumentar 10 %, con cada combinación por separado: (1) categoría Herramientas, el resto en &quot;---&quot;; (2) Herramientas y subcategoría Manuales; (3) Herramientas, Manuales y subcategoría 2 Destornilladores; (4) Herramientas y marca Tramontina; (5) marca Bahco; (6) categoría &quot;Todas&quot;, el resto en &quot;---&quot;; (7) categoría Fijaciones y marca &quot;Todas&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar &quot;Aceptar&quot; con cada combinación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La confirmación informa: (1) 3 productos (MAR001, DES001, TAL001; sin LLA001, dado de baja, ni PIN001, sin precio de compra); (2) 2 (MAR001, DES001); (3) 1 (DES001); (4) 2 (MAR001, DES001); (5) 2 y sus 1 fraccionados (TAL001, TOR001); (6) 5 y sus 1 fraccionados (todos los activos con precio de compra); (7) 2 y sus 1 fraccionados (TOR001, CLV001).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2251 — Ningún producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2251)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ningún producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin productos alcanzados, no se abra la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1286, D-1288</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente. Aumentar 10 %: (1) todos los filtros en &quot;---&quot;; (2) categoría Herramientas, subcategoría Eléctricas y marca Tramontina (el único producto de Eléctricas, TAL001, es Bahco).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar &quot;Aceptar&quot; con cada combinación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos: la ventana sigue, con lo cargado y el aviso &quot;Ningún producto cumple con los filtros elegidos.&quot;; no hay confirmación y ningún precio cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. El porcentaje y los precios (D-1287)

#### CP-2252 — El porcentaje

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2252)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El porcentaje</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los porcentajes válidos e inválidos al aumentar y al disminuir.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1287, D-1288</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente, categoría Herramientas. Inválidos: vacío; 0; −5; 2,5; &quot;diez&quot;; disminuir 100. Válidos: aumentar 1; disminuir 1; disminuir 99.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar &quot;Aceptar&quot; con cada uno.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los inválidos: la ventana con el error junto al porcentaje, sin confirmación. Los válidos: la confirmación con 3 productos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2253 — Aumentar los precios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2253)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aumentar los precios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que al aumentar cambien el precio de compra y el de venta de los productos alcanzados, y no los demás, y que el redondeo a centavos suba la mitad.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1285, D-1287, D-1288 (el paso 2, agregado por la mutación: respuesta 1216)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente, con la contraseña correcta. Paso 1: aumentar 10 % la categoría Herramientas. Paso 2: aumentar 5 % la categoría Fijaciones (CLV001: 833,33 × 1,05 = 874,9965).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar y confirmar el aumento de Herramientas.</td></tr><tr><td>2</td><td>Aceptar y confirmar el aumento de Fijaciones.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: MAR001: compra 5500.00, venta 12320.00; DES001: 1320.00 y 2956.80; TAL001: 49500.00 y 110880.00. LLA001, PIN001, TOR001 (y TOR001F) y CLV001 no cambian. La pantalla de inventario se recarga con &quot;Precio de compra de 3 productos modificado con éxito.&quot;. Paso 2: CLV001: compra 875.00 (la mitad sube; hacia abajo sería 874.99), venta 1960.00; TOR001: 1050.00 y 2352.00; TOR001F: 23.52 la unidad.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2254 — Disminuir los precios, con su redondeo y el fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2254)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Disminuir los precios, con su redondeo y el fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que al disminuir se redondee a centavos y que el fraccionado tome su precio del paquete, y que el log y la notificación digan que fue una disminución.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1287; D-1291 y D-1292 (agregados por la mutación: respuesta 1218)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente. Disminuir 15 % la categoría Fijaciones, con la contraseña correcta.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">TOR001: compra 850.00, venta 1904.00; TOR001F: 19.04 la unidad; CLV001: compra 708.33 (833.33 × 0,85 = 708,3305), venta 1586.66. Los de Herramientas no cambian. El log guarda, como datos de la operación, &quot;ajuste&quot;: &quot;Disminución&quot; y &quot;porcentaje&quot;: 15. La notificación dice &quot;Modificación de precio en masa: disminución del 15 % en el precio de compra de 2 productos (Gabriela Gómez).&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2255 — Un precio que superaría el máximo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2255)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un precio que superaría el máximo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si algún precio superara el máximo, no cambie ninguno y se nombre el producto, también con un porcentaje tan grande que el precio ni se puede calcular.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1287, D-1289 (el paso 2, agregado por la mutación: respuesta 1217)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente, con la contraseña correcta. Paso 1: aumentar 300000 % la categoría Herramientas (el precio de compra de TAL001 pasaría a 135045000.00, más que el máximo de 99999999.99). Paso 2: aumentar la misma categoría un 1 seguido de 30 ceros por ciento.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar y confirmar el 300000 %.</td></tr><tr><td>2</td><td>Aceptar y confirmar el porcentaje de 31 cifras.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana con un error que nombra TAL001. Paso 2: la ventana con un error que nombra MAR001, el primero en el orden de la clave (no el aviso de una falla inesperada). En los dos, ningún precio cambia (tampoco MAR001 ni DES001 en el paso 1); no queda log, ni entradas nuevas en el historial, ni notificación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. La confirmación (D-1288, D-1289)

#### CP-2256 — Cancelar y la contraseña

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2256)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cancelar y la contraseña</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cancelar vuelva con lo cargado y que con la contraseña incorrecta no cambie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1288</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente. Disminuir 20 %, categoría Herramientas, subcategoría Manuales y marca Tramontina; la contraseña &quot;otra&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar.</td></tr><tr><td>2</td><td>En la confirmación, &quot;Cancelar&quot;.</td></tr><tr><td>3</td><td>Aceptar otra vez y confirmar con la contraseña &quot;otra&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;¿Está seguro? Se va a disminuir un 20 % el precio de compra de 2 productos.&quot;, con el campo de la contraseña. Paso 2: la ventana con &quot;Disminuir&quot;, 20 y los filtros elegidos; nada cambió. Paso 3: la confirmación otra vez, con el error de la contraseña; ningún precio cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2257 — Una falla inesperada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2257)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una falla inesperada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si falla el guardado de uno de los productos, no cambie ninguno.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1288, D-1289</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. Guardar TAL001 falla con un error de la base de datos (simulado).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente. Aumentar 10 % la categoría Herramientas, con la contraseña correcta.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla de inventario se recarga con &quot;No se pudo modificar el precio de compra. Intente nuevamente.&quot;; ningún precio cambia (tampoco MAR001 ni DES001), no quedan entradas nuevas en el historial ni log, y la notificación de la falla le llega a la gerente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 5. El historial, el log y la notificación (D-1290 a D-1292)

#### CP-2258 — El historial de los productos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2258)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El historial de los productos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada producto modificado y su fraccionado sumen una entrada a su historial con los precios nuevos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1290; CU-121</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1. El reloj marca el 24/11/2026 a las 10:00.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente. Aumentar 10 % la marca Bahco, con la contraseña correcta.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">TAL001, una entrada nueva del 24/11/2026 a las 10:00 con compra 49500.00 y venta 110880.00; TOR001, una con 1100.00 y 2464.00; TOR001F, una con venta 24.64. Los demás productos, sin entradas nuevas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2259 — El log

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2259)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El log</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el log de la operación: los productos y su fraccionado con sus precios, y el ajuste y el porcentaje.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1291; D-1282</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente. Aumentar 10 % la marca Bahco, con la contraseña correcta.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Un log &quot;Modificación de precio en masa&quot; (Modificación, Inventario), de la gerente. Antes, en el orden de los productos: &quot;producto&quot; TAL001 (Taladro percutor 650 W, compra 45000.00, venta 100800.00), &quot;producto 2&quot; TOR001 (Caja de tornillos 6x40, 1000.00, 2240.00) y &quot;fraccionado&quot; TOR001F (Caja de tornillos 6x40 - a granel, venta 22.40). Después: los mismos con 49500.00 y 110880.00, 1100.00 y 2464.00, y 24.64; y los datos de la operación: ajuste &quot;Aumento&quot; y porcentaje 10. Sin otros datos de los productos. La ventana del log se abre.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2260 — La notificación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2260)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La notificación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la notificación les llegue a todos los usuarios activos con su mensaje.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1292; D-1256</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente. Aumentar 10 % la categoría Herramientas, con la contraseña correcta.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aceptar y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Una notificación &quot;Modificación de precio en masa: aumento del 10 % en el precio de compra de 3 productos (Gabriela Gómez).&quot;, para Martín y la gerente por &quot;Personal&quot; y la gerente por &quot;Gestión&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 6. El recorrido completo (D-1283 a D-1292)

#### CP-2261 — Recorrido completo de la modificación del precio en masa

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2261)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo de la modificación del precio en masa</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el caso de uso de principio a fin por las pantallas reales.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas), caja negra (recorrido del caso de uso)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1283 a D-1292</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Los datos de la sección 1.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La gerente. Aumentar 10 % la categoría Herramientas y la marca Tramontina, con la contraseña correcta.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar la pantalla de inventario y tocar el botón.</td></tr><tr><td>2</td><td>Elegir el ajuste, el porcentaje y los filtros, y tocar &quot;Aceptar&quot;.</td></tr><tr><td>3</td><td>Confirmar con la contraseña.</td></tr><tr><td>4</td><td>Ver la pantalla de inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana. Paso 2: la confirmación con 2 productos. Paso 3: MAR001 y DES001 con sus precios nuevos, sus entradas en el historial, el log y la notificación. Paso 4: el mensaje de éxito y los precios de venta nuevos en la lista.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>
