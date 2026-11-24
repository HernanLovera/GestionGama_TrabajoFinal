# Pruebas — Pantallas del módulo de Descuentos

| | |
|---|---|
| **Módulo** | Gestión de descuentos (vistas y plantillas) |
| **Alcance de esta versión** | Paso 3 del plan del módulo: la pantalla de descuentos, con su lista, el filtro por estado (CU-94) y la búsqueda por nombre (CU-95). Paso 4: el alta de descuento por plazo (CU-87). Paso 5: la modificación de descuento por plazo (CU-88). Paso 6: activar y desactivar un descuento por plazo (CU-98, CU-99). Paso 7: la baja de descuento por plazo (CU-89). Paso 8: la consulta de descuento por plazo (CU-96). Paso 9: el alta automática del descuento por expiración (CU-90), con el punto de contacto DEP-07a. Paso 10: el alta manual del descuento por expiración (CU-119). Paso 11b: ver y modificar los lotes (CU-97 y CU-91 a mano), con su corrección: la fecha del lote se elige en un calendario (D-248). Paso 11c-1: la carga automática de los lotes al crear el descuento (CU-91, DEP-07b). Paso 11c-2: la propuesta de lotes al fraccionar (CU-91, secuencia alternativa 1). Paso 12: consultar lotes (CU-97), cubierto por los casos del paso 11b (CP-449 a CP-456). Paso 13: la modificación de descuento por expiración (CU-92). Paso 14: la baja de descuento por expiración (CU-93) Corrección del 07/11/2026: lo enviado se controla con formularios (D-413 a D-417, sección 21). El recorrido completo de cada caso de uso (D-949). El rendimiento del alta (D-1297, en PRUEBAS_general.md; RNF-12). |
| **Código de pruebas** | `apps/descuentos/tests/test_vistas_descuentos.py` (con CP-1536, D-859), `apps/descuentos/tests/test_vistas_alta_plazo.py`, `apps/descuentos/tests/test_vistas_modificar_plazo.py`, `apps/descuentos/tests/test_vistas_estado_plazo.py`, `apps/descuentos/tests/test_vistas_baja_plazo.py`, `apps/descuentos/tests/test_vistas_consulta_plazo.py`, `apps/descuentos/tests/test_vistas_alta_expiracion.py`, `apps/descuentos/tests/test_vistas_alta_manual_expiracion.py`, `apps/descuentos/tests/test_vistas_lotes.py`, `apps/descuentos/tests/test_vistas_modificar_expiracion.py`, `apps/descuentos/tests/test_vistas_baja_expiracion.py` y CP-424, CP-476 y CP-483 en `apps/descuentos/tests/test_servicios.py` (usan los fixtures de `apps/descuentos/tests/conftest.py`); el recorrido completo de CU-87 y CU-90 (D-949), en `test_vistas_alta_plazo.py` y `test_vistas_alta_expiracion.py`, sección 26 |
| **Documentos relacionados** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) (D-147 a D-178), [PRUEBAS_inventario_pantallas.md](../../Inventario/pruebas/PRUEBAS_inventario_pantallas.md) (D-79 a D-146) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-352 y D-182 en adelante). El estado se completa después de ejecutar la prueba.

---

## 1. Estrategia

- **Qué se prueba.** Las pantallas del módulo: que cada una muestre lo que piden los CU y las decisiones del autor, con los datos del modelo. Las reglas del modelo ya las verifica su documento y no se repiten: solo se comprueba que la pantalla las haga llegar al usuario.
- **Cómo.** Pruebas de integración con el cliente de pruebas de Django: cada caso pide la pantalla como lo haría el navegador, y ejercita juntos la vista, la plantilla y el modelo (son pruebas funcionales de la pantalla).
- **Fechas.** Lo que depende del día (el indicador de la duración, los lotes) se arma a partir de la fecha del día.
- **Simulaciones (D-43: solo en las fronteras).** Los avisos de inventario a descuentos (DEP-07a, DEP-07b, DEP-07d), como en el modelo. Los permisos no se simulan (D-189).
- **Datos alterados (sección 21).** Los casos nuevos envían lo que la pantalla nunca enviaría (datos ocultos modificados, valores con espacios o ceros de más, datos que el formulario no tiene), como lo haría un pedido armado a mano. Lo que las pantallas ya hacían lo siguen verificando los casos de las secciones anteriores.
- **Qué no entra todavía.** El funcionamiento de los botones de la pestaña por expiración (pasos 9 a 14), la tarea diaria (paso 15) y lo que se resuelve solo con JavaScript en la pantalla (quitar un producto de la lista del alta, D-193), que se revisa a mano.

---

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-182 | **Permiso para ver los descuentos.** `descuentos.ver_descuentos` (respuesta provisoria: gerente y empleado, los actores de CU-94 y CU-95), como `inventario.ver_inventario` (D-90). Sin él, el botón "Descuentos" del menú lateral no aparece y, si se pide la pantalla igual, se muestra que no tiene acceso. Las consultas (mostrar, filtrar, buscar) no se anuncian (como D-91). |
| D-183 | **Dos pestañas**, "Por plazo" (la que se muestra por defecto) y "Por expiración", con el parámetro `pestana` = "plazo" o "expiracion"; una pestaña desconocida muestra la de plazo. Cambiar de pestaña es un enlace normal (pantalla completa); filtrar, buscar o paginar es un pedido de HTMX que devuelve solo la tabla, y conserva la pestaña. |
| D-184 | **Lista.** Solo los descuentos que no están dados de baja. **Por plazo:** nombre; porcentaje ("20%"); duración ("01/01 – 31/03") con un indicador según la fecha del día: "Plazo desactivado" (inactivo), "Descuento aplicándose" (activo y hoy dentro del rango) o "Fuera del rango de fechas" (activo y hoy fuera del rango); estado ("Activo" o "Inactivo"); productos ("Ver (N)"); disponibilidad (activar y desactivar); acciones (modificar y eliminar). **Por expiración:** nombre; porcentaje; días de anticipación ("10 días"); precio de venta del producto; precio rebajado (el precio de venta con el porcentaje de **ese** descuento, esté activo o no, redondeado como D-166); estado; producto asociado; tipo ("Empaquetado" o "Fraccionado"); lotes ("Ver (N)"); acciones. Los precios, con el formato del inventario ("$ 2.240,00"). Los botones aparecen desde este paso, pero su funcionamiento se prueba en el paso de cada operación. |
| D-185 | **Filtro por estado:** parámetro `estado` = "Activo" o "Inactivo" (los valores del modelo, como D-98); sin el parámetro o con un valor desconocido, no se restringe ("Todos"). El de expiración es el estado guardado (D-155). |
| D-186 | **Búsqueda por nombre:** parámetro `q`; devuelve los descuentos cuyo nombre contiene el texto, sin distinguir mayúsculas, a medida que se escribe (sin botón "Buscar", que se quita), como D-95. Sin texto (o solo espacios), no se restringe. |
| D-187 | **Paginación, total y orden:** 15 descuentos por página; el total de resultados (de todas las páginas) se muestra al pie, "N descuentos" o "1 descuento", y si no hay ninguno, "No se encontraron descuentos". Orden por nombre (las pruebas no lo verifican), como D-93 y D-94. |
| D-188 | **La lista no modifica datos.** Mostrar la pestaña por expiración no quita los lotes vencidos (la pantalla anterior lo hacía): eso es la tarea diaria del paso 15 (D-162). |
| D-189 | **Cómo se verifica.** Del código existente solo se toman el nombre de la URL (`descuentos:descuentos`), los de los parámetros (`pestana`, `estado`, `q`, `page`) y los de los datos que la pantalla entrega a la plantilla (`descuentos`, `total_resultados`), como D-89. Lo demás se verifica sobre la página que recibe el usuario. Los permisos no se simulan: se usan usuarios con distintos roles (como D-100). |
| D-190 | **Permiso de alta.** `descuentos.alta_descuento_plazo` (respuesta provisoria: gerente y empleado, los actores de CU-87). Sin él, el botón "Agregar desc." de la pestaña por plazo no aparece y cada pedido del alta (abrir el formulario, buscar, seleccionar, "Guardar", "Cancelar", "Confirmar") informa que no tiene acceso, sin hacer nada. |
| D-191 | **Flujo del alta**, como el del alta de producto: "Agregar desc." abre el formulario; "Guardar" valida y pide la confirmación ("¿Está seguro…?", con el nombre); "Cancelar" vuelve al formulario con lo cargado; "Confirmar" registra, recarga la pantalla y muestra arriba de la lista: Descuento "X" creado con éxito. Se anuncia "Alta de descuento por plazo" con el nombre como detalle; los datos inválidos no se anuncian. Una falla inesperada se anuncia como no realizada y la pantalla informa que no se pudo crear el descuento. |
| D-192 | **Fechas:** un campo por fecha (`fecha_inicio`, `fecha_finalizacion`) con el formato DD/MM; el día y el mes admiten uno o dos dígitos ("1/3" = 01/03). Un formato inválido, un mes fuera de 1 a 12 o un día que no existe en ese mes se informan en el campo de esa fecha. |
| D-193 | **Productos:** la búsqueda (`busqueda`) sugiere hasta 8 productos activos, empaquetados o fraccionados, cuyo nombre o código contiene el texto, sin distinguir mayúsculas; sin texto no sugiere nada. Elegir una sugerencia selecciona el producto por su código (`seleccionarProducto`, CO-96): si no existe o está dado de baja, "El producto no existe"; si ya está en la lista, no se repite ("El producto ya está en la lista"); si no, se agrega a la lista con su nombre y su código. La lista viaja en el formulario (`productos`, los ids). Quitar un producto de la lista (si el usuario se equivocó) es de la pantalla, sin pedido al servidor: no se prueba automáticamente. |
| D-194 | **Un producto que deja de ser válido** (dado de baja por otro usuario mientras se arma el descuento, o inexistente): al guardar o confirmar, el alta se rechaza con el error en los productos. |
| D-195 | **Nombres.** Del código existente: las URL `agregar_plazo`, `confirmar_plazo`, `volver_plazo`, `aplicar_plazo` y `buscar_producto_plazo`, y el parámetro `busqueda`. Nuevos: la URL `seleccionar_producto_plazo` (parámetros `cod_producto` y `productos`) y los campos `nombre_desc`, `porcentaje_desc`, `fecha_inicio`, `fecha_finalizacion` y `productos`. |
| D-196 | **Flujo de la modificación**, como el de la modificación de producto (D-110 a D-114): el botón de modificar de la fila abre el formulario; "Guardar" valida y pide la confirmación ("¿Está seguro…?", con el nombre actual); "Cancelar" vuelve al formulario con los cambios; "Confirmar" guarda, recarga la pantalla y muestra arriba de la lista: Descuento "X" modificado con éxito (con el nombre nuevo). Se anuncia "Modificación de descuento por plazo" con el nombre nuevo como detalle; los datos inválidos no se anuncian. Una falla inesperada se anuncia como no realizada y la pantalla informa que no se pudo modificar el descuento. |
| D-197 | **El formulario** ofrece solo el nombre y el porcentaje, con sus valores actuales; las fechas y la cantidad de productos se muestran como información, sin poder modificarse. Otros datos que lleguen (por ejemplo, fechas) se ignoran. |
| D-198 | **Permiso:** `descuentos.modificar_descuento_plazo` (respuesta provisoria: gerente y empleado). Sin él, el botón de modificar no aparece y cada pedido de la modificación informa que no tiene acceso. |
| D-199 | **Descuento que no se puede modificar:** si no existe, está dado de baja o es un descuento por expiración, cada pedido informa "El descuento no existe" (DSD de CO-98) y no se modifica nada. Un descuento inactivo se modifica y su estado no cambia. |
| D-200 | **Nombres.** Del código existente: las URL `editar_plazo`, `confirmar_editar_plazo`, `volver_editar_plazo` y `aplicar_editar_plazo`. Los campos son los del modelo: `nombre_desc` y `porcentaje_desc`. |
| D-201 | **Activar y desactivar, sin confirmación** (como CU-98 y CU-99): el botón hace la operación, la pantalla se recarga y muestra arriba de la lista: Descuento "X" activado con éxito (o desactivado). Se anuncia "Activación de descuento por plazo" o "Desactivación de descuento por plazo", con el nombre como detalle. Una falla inesperada se anuncia como no realizada y la pantalla informa que no se pudo activar (o desactivar) el descuento. |
| D-202 | **Al activar se informa desde cuándo se aplica** (CU-98 paso 3): si la fecha actual está dentro del plazo, "Comenzará a aplicarse inmediatamente." (texto elegido por el autor al aprobar la implementación); si no, "Comenzará a aplicarse el DD/MM." (su fecha de inicio). En la fila, solo está habilitado el botón que cambia el estado: "Activar" si está inactivo, "Desactivar" si está activo. |
| D-203 | **Permiso:** uno solo para las dos operaciones, `descuentos.act_desac_descuento` (respuesta provisoria: gerente y empleado). Sin él, no aparece ninguno de los dos botones. |
| D-204 | **Cuando no se puede** (sin el permiso; el descuento no existe, está dado de baja o es por expiración; o ya tiene el estado pedido, por ejemplo desde una pantalla desactualizada): no se cambia nada, la pantalla se recarga y muestra el aviso arriba de la lista ("No tiene acceso…", "El descuento no existe", "El descuento ya está activo" o "ya está inactivo"). No se anuncia. |
| D-205 | **Nombres.** Del código existente: las URL `activar_plazo` y `desactivar_plazo`. |
| D-206 | **Flujo de la baja**, como la baja de producto (D-139 a D-146): el botón de baja de la fila pide la baja y muestra una ventana con "¿Está seguro de que quiere dar de baja el descuento "X"?" y a cuántos productos dejará de aplicarse ("Dejará de aplicarse a N productos." o "a 1 producto."; sin mencionar el historial). "Confirmar" lo da de baja (baja lógica, D-150; aunque haya participado en ventas, D-163), recarga la pantalla y muestra arriba de la lista: Descuento "X" dado de baja con éxito; se anuncia "Baja de descuento por plazo" con el nombre como detalle. "Cancelar" solo cierra la ventana. Una falla inesperada se anuncia como no realizada y la pantalla informa que no se pudo dar de baja el descuento. |
| D-207 | **"Dar de baja" en lugar de "eliminar"** en todos los textos de la pantalla, porque la baja es lógica (el autor corrige también la palabra en el TF). |
| D-208 | **Permiso:** `descuentos.baja_descuento_plazo` (respuesta provisoria: gerente y empleado). Sin él, el botón de baja no aparece y los dos pedidos informan que no tiene acceso. |
| D-209 | **Descuento que no se puede dar de baja:** si no existe, ya está dado de baja o es por expiración, pedir o confirmar la baja informa en la ventana "El descuento no existe" y no se cambia nada. Un descuento activo o inactivo se puede dar de baja. |
| D-210 | **Nombres.** Las URL y sus vistas se llaman `baja_plazo` (pedir la baja) y `aplicar_baja_plazo` (confirmarla), en lugar de `eliminar_plazo` y `aplicar_eliminar_plazo` del código anterior (decisión del autor al aprobar la implementación, por D-207). |
| D-211 | **Consulta de un descuento por plazo** (CU-96): el botón "Ver (N)" de la columna "Productos" abre una ventana con el nombre, el porcentaje y el plazo del descuento, y la tabla de sus productos ordenada por nombre: nombre, código, precio de venta y precio con el porcentaje de ese descuento (`precio_rebajado`, D-166), con el formato de la lista ("$ 2.240,00"). Sin paginación; se cierra con su botón. |
| D-212 | **Productos dados de baja en la consulta** (D-169): siguen en la lista, con la fila entera tachada (también los precios) y la aclaración "dado de baja", que no se tacha para que se lea (respuesta del autor, 12/11/2026). |
| D-213 | **Cantidad de productos:** "Ver (N)" cuenta todos los productos del descuento, también los dados de baja (los muestra la consulta). La confirmación de la baja del descuento cuenta solo los que no están dados de baja, porque a los otros ya no se les aplica (modifica D-206). |
| D-214 | **Permiso y avisos de la consulta:** no tiene un permiso propio; controla el de ver la pantalla de descuentos (`descuentos.ver_descuentos`, D-182), para que no se pueda abrir escribiendo la dirección. Si el descuento no existe, está dado de baja o es por expiración, la ventana de aviso común informa "El descuento no existe". La consulta no se anuncia (D-91). |
| D-215 | **Nombres.** La vista y su URL se llaman `ver_productos_plazo` (antes `productos_plazo`; decisión del autor al aprobar la implementación). |
| D-219 | **Ventana del alta automática** (CU-90, CO-102 y su DSD). La abre la pantalla del alta de inventario después de registrar un producto expirable (D-216). Muestra el nombre y el código del producto y pide el nombre del descuento (vacío), el porcentaje y los días de anticipación. Un solo paso, como el DSD: "Confirmar" registra el descuento, sin una confirmación previa. El descuento se crea inactivo y sin lotes (D-155). |
| D-220 | **Permiso** `descuentos.alta_descuento_expiracion` (respuesta provisoria: gerente y empleado). DEP-07a devuelve la dirección de la ventana solo si el usuario lo tiene; si no, devuelve `None` y el alta del producto termina sin abrirla. La ventana controla el mismo permiso, por si se escribe la dirección. Sin él tampoco aparecerá el botón del alta manual (paso 10). |
| D-221 | **Validación** (CU-90 paso 4, excepciones 4a y 4b): cada dato vacío o inválido se informa en su campo, con la ventana abierta. El nombre tiene hasta 50 caracteres (D-149); el porcentaje, entero de 1 a 99, y los días de anticipación, enteros de 2 o más (D-153). |
| D-222 | **Cancelar.** El botón "Cancelar" y la cruz de la ventana cancelan. No se crea el descuento ni se anuncia nada, y se informa No se creó el descuento por expiración de "X" (el producto). Después se puede crear con el alta manual (CU-119, paso 10). |
| D-223 | **Del paquete al fraccionado.** Al terminar la ventana de un empaquetado (creado, cancelado o con una falla), si tiene un fraccionado expirable sin descuento por expiración, la respuesta lleva a la ventana del fraccionado; si no, recarga la pantalla del inventario, que muestra todos los mensajes juntos (también el del alta del producto). |
| D-224 | **Mensajes, anuncio y lotes.** Al crearlo: Descuento por expiración "N" creado con éxito, y se anuncia "Alta de descuento por expiración" con el nombre del descuento. Ante una falla inesperada: No se pudo crear el descuento por expiración de "X" (el producto), y se anuncia la falla. Los lotes no son parte del alta: su carga empieza después de creado el descuento. La carga automática de lotes solo se inicia al aceptar un pedido de mercancía o al crear el descuento si el producto tiene unidades en stock (los únicos dos casos, porque el stock ya no se modifica a mano); eso se hace en el paso 11. En el alta, la carga de lotes del paquete va antes de la ventana de su fraccionado, que nunca tiene unidades al darse de alta (D-76). Queda registrada como la prueba de integración CP-435, omitida hasta el paso 11. |
| D-225 | **Avisos** (ventana de aviso común): producto inexistente o dado de baja, El producto no existe; no expirable, El producto no es expirable; con un descuento por expiración que no está dado de baja, El producto ya tiene un descuento por expiración; sin el permiso, No tiene acceso para crear descuentos por expiración. En ningún caso se crea nada. |
| D-226 | **Nombres.** URL `alta_automatica_expiracion` (la ventana), `aplicar_alta_automatica_expiracion` ("Confirmar") y `cancelar_alta_automatica_expiracion` ("Cancelar" y la cruz), con el id del producto. Los campos se llaman como en el modelo: `nombre_desc`, `porcentaje_desc` y `dias_anticipacion`. |
| D-228 | **Productos del alta manual** (CU-119, CO-134; respuesta del autor del 22/10/2026). Un producto no puede tener al mismo tiempo más de un descuento por expiración sin dar de baja; "sin descuento" (y "sin un descuento activo" en el TF) significa sin un descuento por expiración que no esté dado de baja, como D-164. Se ofrecen los productos activos y expirables, empaquetados o fraccionados, en esa situación, incluidos los que tienen su descuento anterior dado de baja. |
| D-229 | **Ventana del alta manual.** El botón "Agregar desc." de la pestaña por expiración aparece solo con el permiso `descuentos.alta_descuento_expiracion` (D-220), que la ventana también controla. La ventana tiene un desplegable con los productos admitidos, ordenados por nombre, como "Latex interior 4 L (LAT004)", y el nombre, el porcentaje y los días de anticipación, vacíos. Un solo paso, como el DSD de CO-135 (igual que D-219): "Confirmar" registra. "Cancelar" y la cruz cierran la ventana sin avisar al servidor: no hay nada que informar (CU-119, secuencia alternativa 4). |
| D-230 | **Sin productos admitidos.** El botón aparece igual; la ventana informa No hay productos expirables sin descuento por expiración, sin formulario. |
| D-231 | **Al confirmar**, como en el alta automática (D-224): el descuento se crea inactivo y sin lotes, se anuncia "Alta de descuento por expiración" con su nombre y se recarga la pantalla de descuentos, que muestra Descuento por expiración "N" creado con éxito. Ante una falla inesperada, No se pudo crear el descuento por expiración, y se anuncia la falla. Si el producto tiene stock, a continuación se abre la carga de lotes (paso 11): queda registrada como la prueba de integración CP-447, omitida hasta ese paso. |
| D-232 | **Errores.** Cada dato vacío o inválido se informa en su campo, con la ventana abierta; sin producto: Debe seleccionar un producto (DSD de CO-135). Si el producto enviado no existe o ya no se admite (otro usuario le creó un descuento o lo dio de baja mientras tanto), el error va en el campo del producto. |
| D-233 | **Nombres y código anterior.** Se reemplaza el alta manual anterior (búsqueda con sugerencias y confirmación en dos pasos). Se conservan las URL `agregar_expiracion` (la ventana) y `aplicar_expiracion` ("Confirmar"); desaparecen `confirmar_expiracion`, `volver_expiracion` y `buscar_producto_expirable`. El campo del producto se llama `producto`; los demás, como en el modelo. |
| D-236 | **"Ver (N)" y el aviso de unidades por cargar.** En la pestaña por expiración, el botón "Ver (N)" de la columna "Lotes" (N, la cantidad de lotes cargados) abre la ventana de los lotes (CU-97). Si al descuento le faltan unidades por cargar (D-159), a la izquierda del botón aparece un ícono de advertencia (un triángulo con un signo de exclamación) que, al pasar el mouse, dice Faltan cargar N unidades. |
| D-237 | **Ventana de los lotes** (CU-97, CO-110): el nombre y el código del producto, su precio de venta, el precio con el porcentaje de este descuento (`precio_rebajado`, como D-184 y D-211), sus unidades totales y los lotes, desde el que vence primero, con su fecha (DD/MM/AAAA) y su cantidad. Sin lotes, informa que el descuento no tiene lotes cargados. Alcanza con el permiso de ver los descuentos (como D-214); el botón "Modificar lotes" aparece solo con el permiso de cargar lotes (D-241). Es una consulta: no se anuncia. |
| D-238 | **Ventana para modificar los lotes** (CU-91 a mano). Empieza con los lotes guardados y muestra las unidades totales y las que faltan por cargar. El usuario ingresa la cantidad y la fecha y presiona "+": el lote se agrega a la lista, ordenada por vencimiento; si ya hay uno que vence el mismo día, se suman sus cantidades. Cada lote tiene un botón "-" que lo saca. Las unidades por cargar se actualizan con cada "+" y "-". Nada se guarda hasta "Confirmar". Abierta a mano se puede cancelar: "Cancelar" y la cruz la cierran sin guardar y los lotes quedan como estaban. (La carga automática, que no se puede cerrar, es el paso 11c.) |
| D-239 | **Validación de un lote al agregarlo** (CU-91 paso 4): cantidad mayor a 0, entera salvo en un fraccionado por peso (hasta dos decimales, D-157), y no mayor que las unidades que faltan; fecha con formato DD/MM/AAAA (modificado por D-248), válida y no anterior a hoy (D-235). Cada error se informa en su campo y la lista no cambia. |
| D-240 | **Confirmar.** Exige todas las unidades cargadas: si faltan, Faltan cargar N unidades; si sobran (el stock cambió mientras la ventana estaba abierta) o un lote no es válido (por ejemplo, venció y todavía no se eliminó), el error del modelo (D-160). Guarda con `asociar_lotes`, que reemplaza los lotes y recalcula el estado, anuncia "Carga de lotes" con el nombre del descuento, recarga la pantalla de descuentos y muestra Lotes de "N" cargados con éxito. Ante una falla inesperada, se anuncia la falla y se informa que no se pudo. |
| D-241 | **Permiso** `descuentos.cargar_lotes` (respuesta provisoria: gerente y empleado), para modificar los lotes; sin él, no aparece "Modificar lotes" y los pedidos informan que no tiene acceso. |
| D-242 | **Descuento que no admite los lotes:** si no existe, está dado de baja (D-167) o es por plazo, las ventanas informan que el descuento no existe. |
| D-243 | **Nombres y código anterior.** URL `ver_lotes` (la ventana de los lotes), `modificar_lotes` (la de modificación), `agregar_lote` ("+"), `quitar_lote` ("-") y `aplicar_lotes` ("Confirmar"), con el id del descuento. "+" envía `cantidad` y `fecha`; "-" envía en `quitar` el identificador del lote, como `quitarLote(id_lote)` del DSD de CO-105: el id de un lote guardado o, para uno agregado en la ventana, uno provisorio (`nuevo-1`, `nuevo-2`…) que genera el servidor y que nunca se guarda. La ventana entrega a la plantilla la lista como `lotes` (cada lote con `id`, `cantidad` y `fecha`). Se reemplaza la gestión de lotes anterior (`gestionar_lotes`, `confirmar_lotes`, `volver_lotes`, `LotesForm` y su plantilla). |
| D-244 | **La lista de la ventana se guarda en la sesión** (decisión del autor, 22/10/2026): para que no se pueda alterar desde el navegador, el servidor guarda la lista en la sesión del usuario, una por descuento. Se arma al abrir "Modificar lotes" (volver a abrirla descarta lo que no se confirmó); "+", "-" y "Confirmar" trabajan sobre ella, y se borra al confirmar. Si no está (no se abrió la ventana, o ya se confirmó en otra pestaña), los pedidos piden volver a abrir la ventana de los lotes, sin cambiar nada. Si la sesión del usuario venció, actúa antes D-246. Dos pestañas del mismo usuario con el mismo descuento comparten la lista; "Confirmar" igual vuelve a validar todo (D-240). |
| D-248 | **La fecha del lote se elige en un calendario** (decisión del autor, 22/10/2026; modifica D-239): el campo de la fecha de la ventana para modificar los lotes es el calendario del navegador (campo de fecha), que muestra la fecha como DD/MM/AAAA, empieza en hoy (no ofrece días pasados) y envía la fecha como AAAA-MM-DD. El servidor la vuelve a validar: vacía, con otro formato o inexistente se informa en su campo, y anterior a hoy, como D-239. Si el lote tiene un error, el calendario conserva la fecha elegida. |
| D-250 | **Ventana de la carga automática de los lotes** (CU-91 iniciado por el sistema, RNF-05). Es la ventana para modificar los lotes (D-238), abierta desde su propia dirección (`cargar_lotes`, con el id del descuento): empieza con los lotes guardados y funciona igual ("+", "-", "Confirmar", validaciones de D-239, D-240 y D-248), pero no se puede cerrar: no tiene la cruz ni "Cancelar". El título es Cargar lotes de N (el nombre del descuento) y una nota dice Cargue las N unidades restantes para continuar (las que faltan por cargar, actualizadas con cada cambio; texto elegido por el autor). Que es automática se guarda con la lista en la sesión (D-244), así sigue igual después de "+", "-" o de un error. Pide el permiso de cargar lotes y avisa como D-241 y D-242. |
| D-251 | **DEP-07b redefinido** (decisión del autor, 22/10/2026): `solicitar_carga_de_lotes(request, producto, propuesta=None)`. Recibe el pedido de la pantalla que provocó la carga, para guardar en la sesión lo que necesita la ventana (la propuesta del fraccionamiento, en el paso 11c-2), así no se puede alterar desde el navegador. Devuelve la dirección de la carga automática de los lotes del descuento del producto, o `None` si no corresponde: el producto no tiene un descuento por expiración sin dar de baja, el usuario no tiene el permiso de cargar lotes o no hay unidades por cargar. Modifica el contrato de D-234. |
| D-252 | **Al crear el descuento de un producto con stock** se abre la carga automática de sus lotes, con todas sus unidades por cargar (D-224, D-231). En el alta automática (desde el inventario), al confirmar los lotes sigue lo que correspondía: la ventana del descuento del fraccionado, si corresponde (D-223), o la recarga del inventario. En el alta manual (desde descuentos), al confirmar los lotes se recarga la pantalla. Lo que sigue lo deja anotado el alta en la sesión, no viaja por el navegador. Los mensajes del alta y de la carga aparecen juntos al recargar. Cambia lo esperado de CP-427, CP-429, CP-431, CP-432, CP-441, CP-442 y CP-444 (la respuesta lleva a la carga en lugar de recargar) y activa CP-435 y CP-447. |
| D-253 | **Cuándo no se abre** (respuesta del autor, 22/10/2026): si el usuario no tiene el permiso de cargar lotes o el producto no tiene unidades en stock, el pedido sigue como antes. Las unidades quedan por cargar y el aviso de la pestaña por expiración lo indica (D-236); al fraccionar sin el permiso, la propuesta se pierde y los lotes se cargan después a mano. |
| D-254 | **Unidades sin cargar** (respuesta del autor, 22/10/2026). La ventana automática no se puede cerrar, pero si se recarga o se abandona la página, no se puede impedir: las unidades quedan por cargar (D-72). Cuando exista el módulo de notificaciones, se notificará a todos los usuarios que hay unidades sin cargar en lotes. Queda pendiente para ese módulo, sin pruebas en este paso. |
| D-255 | **El paso 11c se divide en dos** (respuesta del autor, 22/10/2026): 11c-1, la ventana automática, DEP-07b y la carga al crear el descuento; 11c-2, el fraccionamiento con la propuesta ("Aceptar" y "Cargar a mano") y la pantalla de fraccionar del inventario (CP-268). |
| D-256 | **DEP-07b con la propuesta** (CU-91, secuencia alternativa 1). Si la propuesta tiene lotes, DEP-07b la guarda en la sesión del usuario, con la carga del descuento (D-244, D-251), y devuelve la dirección de la ventana de la propuesta (`propuesta_lotes`, con el id del descuento). Si es una lista vacía (el fraccionado tiene descuento, pero no se descontaron lotes del paquete), devuelve la carga automática (D-250). Sin propuesta (`None`), como en 11c-1. |
| D-257 | **Ventana de la propuesta** (respuestas del autor, 22/10/2026). El título es Lotes propuestos para N (el nombre del descuento del fraccionado), con la nota Se generaron a partir de los lotes del paquete fraccionado. y la línea La propuesta carga X de las Y unidades por cargar. Muestra solo los lotes propuestos (vencimiento y cantidad), desde el que vence primero. Tiene "Aceptar" y "Cargar a mano", y no tiene la cruz ni "Cancelar": la carga es obligatoria (RNF-05, D-73). Pide el permiso de cargar lotes y avisa como D-241 y D-242; si no hay una propuesta en la sesión, pide volver a abrir la ventana de los lotes. |
| D-258 | **"Aceptar" y "Cargar a mano"** (respuesta del autor, 22/10/2026). "Aceptar" (`aceptar_propuesta`) suma los lotes propuestos a los que ya tiene el fraccionado (si uno vence el mismo día que otro, se suman sus cantidades, como D-238). Si así quedan cargadas todas las unidades, guarda como "Confirmar" (D-240): anuncia "Carga de lotes", muestra el mensaje y sigue con lo anotado o recarga; ante una falla inesperada, igual que D-240. Si no alcanzan (el paquete tenía unidades sin cargar), abre la carga automática con la propuesta ya agregada, sin guardar, para completar lo que falta (CU-91, paso 3). "Cargar a mano" abre la carga automática con los lotes que ya tenía: la propuesta se descarta. |
| D-261 | **Estilos de las ventanas de descuentos** (corrección del paso 11c-2, aprobada por el autor el 23/10/2026). Las ventanas de los lotes se abren también sobre otras pantallas (la del inventario, al crear un descuento o al fraccionar), que no cargan `descuentos.css`. Por eso los estilos que usan esas ventanas (el botón de tabla `.btn-tabla` del "-" y el ancho y el tema del calendario de la fecha) pasan a `modales.css`, que se carga en todo el sistema. Sin pruebas automáticas: lo revisa el autor a mano. |
| D-262 | **Flujo de la modificación** (respuesta del autor, 23/10/2026), el mismo que la modificación por plazo (D-196): el botón de modificar de la fila abre el formulario; "Guardar" valida y pide la confirmación ("¿Está seguro…?", con el nombre actual); "Cancelar" vuelve al formulario con los cambios; "Confirmar" guarda, recarga la pantalla y muestra arriba de la lista: Descuento "X" modificado con éxito (con el nombre nuevo). |
| D-263 | **El formulario** ofrece el nombre, el porcentaje y los días de anticipación con sus valores actuales, y muestra el nombre y el código del producto como información. Otros datos que lleguen (por ejemplo, el producto) se ignoran (como D-197). Cada dato vacío o inválido se informa en su campo: nombre de hasta 50 caracteres (D-149); porcentaje entero de 1 a 99 y días de anticipación enteros de 2 o más (D-153). |
| D-264 | **Cambio de estado** (CU-92, secuencia alternativa 5; respuesta del autor, 23/10/2026). El estado se recalcula con la nueva anticipación (D-155). Si el descuento pasa a aplicarse, el mensaje de éxito agrega Comenzará a aplicarse inmediatamente. (el texto de D-201); si deja de aplicarse, Dejará de aplicarse. Si el estado no cambia, solo el mensaje de éxito. Los lotes no se modifican. |
| D-265 | **Permiso** `descuentos.modificar_descuento_expiracion` (respuesta provisoria: gerente y empleado). Sin él, el botón de modificar no aparece y cada pedido de la modificación informa que no tiene acceso. |
| D-266 | **Descuento que no se puede modificar:** si no existe, está dado de baja (D-167) o es un descuento por plazo, cada pedido informa "El descuento no existe" (DSD de CO-107) y no se modifica nada. |
| D-267 | **Anuncio.** "Modificación de descuento por expiración", con el nombre nuevo como detalle; los datos inválidos no se anuncian. Una falla inesperada se anuncia como no realizada y la pantalla informa que no se pudo modificar el descuento. |
| D-268 | **Nombres.** Del código existente: las URL `editar_expiracion`, `confirmar_editar_expiracion`, `volver_editar_expiracion` y `aplicar_editar_expiracion`, con el id del descuento. Los campos son los del modelo: `nombre_desc`, `porcentaje_desc` y `dias_anticipacion`. |
| D-270 | **Flujo de la baja manual** (CU-93, secuencia alternativa 1; respuestas del autor, 23/10/2026). Como la baja por plazo (D-206): el botón de baja de la fila pide la baja y muestra una ventana con "¿Está seguro de que quiere dar de baja el descuento "X"?" y "Dejará de aplicarse a "P"." (el producto). No dice "eliminar" (D-207), no menciona el historial ni advierte sobre los lotes, que se conservan (D-269). "Confirmar" lo da de baja (baja lógica, D-150; aunque haya participado en ventas, D-163), recarga la pantalla y muestra arriba de la lista: Descuento "X" dado de baja con éxito. "Cancelar" solo cierra la ventana. Un descuento activo o inactivo se puede dar de baja. Después, el producto se ofrece en el alta manual (D-228). |
| D-271 | **Permiso:** `descuentos.baja_descuento_expiracion` (respuesta provisoria: gerente y empleado). Sin él, el botón de baja no aparece y los dos pedidos informan que no tiene acceso. |
| D-272 | **Anuncio.** "Baja de descuento por expiración", con el nombre del descuento como detalle. Una falla inesperada se anuncia como no realizada y la pantalla informa que no se pudo dar de baja el descuento. |
| D-273 | **Descuento que no se puede dar de baja:** si no existe, ya está dado de baja (D-167) o es por plazo, pedir o confirmar la baja informa "El descuento no existe" y no se cambia nada. |
| D-274 | **Nombres.** Las URL y sus vistas se llaman `baja_expiracion` (pedir la baja) y `aplicar_baja_expiracion` (confirmarla), en lugar de `eliminar_expiracion` y `aplicar_eliminar_expiracion` del código anterior (como D-210). |
| D-413 | **Lo enviado se controla con formularios** (estándares del autor, 04/11/2026; corrección decidida el 07/11/2026). En las pantallas de descuentos, todo lo que envía el navegador (formularios, filtros y parámetros) lo controla un formulario de `apps/descuentos/forms.py`, y la vista usa solo sus datos validados: nunca lee `request.POST` ni `request.GET` para decidir, ni para volver a mostrar o reenviar algo. Lo que hoy hacen las pantallas no cambia; se agrega qué pasa si lo enviado llega alterado (D-414 a D-417). Quedan como están, por decisión del autor: los controles comunes que revisan el estado del descuento antes de abrir una ventana, los avisos que solo informan y el número de página (`page`). |
| D-414 | **Filtros de la lista** (D-183, D-185, D-186; respuesta del autor, 07/11/2026). `FiltroDescuentosForm` controla `pestana`, `estado` y `q`, y conserva el comportamiento actual: una pestaña desconocida muestra la de plazo; un estado desconocido no restringe, como &quot;Todos&quot;; la búsqueda se usa sin los espacios de los extremos. Un filtro que el formulario no puede validar (por ejemplo, con un carácter nulo) toma su valor por defecto, sin error, y los demás se conservan. Los enlaces de las páginas llevan solo los filtros validados, nunca lo recibido tal cual (aprobado por el autor, 07/11/2026, al cerrar los huecos de la mutación 26). |
| D-415 | **Sugerencias y productos del alta por plazo** (D-193). `BuscarProductoForm` controla el texto buscado (`busqueda`), sin los espacios de los extremos. `AgregarProductoPlazoForm` controla el código elegido (`cod_producto`) y la lista del alta (`productos`): informa El producto no existe. y El producto ya está en la lista. como hoy, y de la lista recibida descarta lo que no es un producto que existe, sin repetir y en el orden en que llegó. |
| D-416 | **Confirmaciones y &quot;Cancelar&quot;** (D-191, D-196, D-262; respuesta del autor, 07/11/2026). En el alta y la modificación de un descuento por plazo y en la modificación de uno por expiración, los datos que viajan ocultos hasta &quot;Confirmar&quot; se arman con los valores validados por el formulario: el nombre sin los espacios de los extremos, los números como enteros, las fechas como DD/MM y los productos sin repetir y en el orden de la lista; los datos que el formulario no tiene no viajan. &quot;Cancelar&quot; también valida con el formulario, como en la anulación de ventas (D-396): con los datos válidos vuelve el formulario con esos datos y sin errores; si llegan alterados, con el error en el dato. La lista de productos del alta la arma `DescPorPlazoForm` (un método nuevo), en lugar de `_productos_elegidos` y `_contexto_plazo` de la vista. |
| D-417 | **Los lotes** (D-240, D-243, D-258; respuestas del autor, 07/11/2026). `QuitarLoteForm` controla que el lote de &quot;-&quot; esté en la lista de la ventana; si no está (un pedido alterado o una lista ya cambiada en otra pestaña), la lista se muestra sin cambios y sin ningún mensaje, como hoy. `CargaDeLotesForm` recibe la lista de la sesión y el producto y controla que no falten unidades por cargar: al confirmar, informa Faltan cargar N unidades., como hoy; al aceptar una propuesta, decide si se guarda o se abre la ventana para completar. Los mensajes no cambian. |
| D-739 | **Los casos que pasan a inventario** (D-737 del documento de pantallas de inventario). La ventana de los lotes es del producto (D-729): CP-449 a CP-453, CP-455 a CP-466, CP-472, CP-476 a CP-480 y CP-483 a CP-489 pasan a ese documento con el mismo número. Se reescribe CP-454: &quot;Ver (N)&quot; abre la ventana de inventario (D-736). En los casos del alta del descuento por expiración (CP-435, CP-441, CP-447 y los que cargan lotes), la carga automática es la de inventario y el permiso de cargar lotes es `inventario.cargar_lotes` (D-733); el resultado esperado no cambia. |
| D-743 | **En el alta automática, los lotes ya están cargados** (decisión del autor, 13/11/2026; CU-90 paso 5; modifica D-224 y D-252). Los lotes del paquete se cargan antes de su descuento, en el alta del producto (D-740 del documento de pantallas de inventario): creado el descuento en la ventana del alta automática, ya no se pide la carga, haya o no unidades sin cargar y tenga o no el usuario el permiso de cargar lotes; se sigue con el fraccionado (D-223) o con la recarga. En el alta manual (CU-119) no cambia: creado el descuento, se abre la carga solo si el producto tiene unidades sin cargar (D-252). Cambia lo esperado de CP-427, CP-429, CP-431 y CP-432; se reescribe CP-435, y CP-481 (sin el permiso de cargar lotes) se une a CP-435 como su variante y se quita de este documento. |
| D-503 | **La pantalla de descuentos y las reservas pendientes** (respuesta del autor, 08/11/2026; como la baja de un cliente con reservas pendientes, D-443). El botón de dar de baja (por plazo o por expiración) abre directamente el aviso del rechazo de D-502, sin la confirmación. Al confirmar se vuelve a controlar: si mientras tanto se hizo una reserva, se muestra ese mismo mensaje como error, no el de una falla, y no se anuncia una falla. Desactivar un plazo muestra el mensaje del rechazo. |
| D-702 | **Los días de anticipación en los formularios** (D-701). El alta automática, el alta manual y la modificación de un descuento por expiración rechazan unos días de anticipación mayores a 4.380 con &quot;Los días de anticipación no pueden superar 4.380.&quot;, también un número gigante, sin romperse. |
| D-859 | **Los botones de los filtros no cambian la dirección** (decisión del autor, 14/11/2026; como D-858 de proveedores). El formulario de los filtros lleva la pestaña, el estado y la búsqueda a la dirección (`hx-push-url="true"`), y lo que está adentro lo hereda: los botones de alta de cada pestaña (&quot;Agregar descuento por plazo&quot; y &quot;por expiración&quot;) ya tienen `hx-push-url="false"`, para que abrir su ventana no cambie la dirección (si la cambiara, la recarga después de confirmar abriría la ventana como página suelta). CP-1536 lo cuida: cada elemento que hace un pedido dentro del formulario tiene que tenerlo. El código no cambia. |
| D-913 | **La limpieza de los casos** (respuestas 225 y 226 del autor, 16/11/2026; como D-909 en inventario). Se quitan, con su prueba, CP-367 (que no haya un botón &quot;Buscar&quot;: solo estético) y CP-420 (el tachado de un producto dado de baja en la consulta: no es significativo). CP-361 pasa a ser un paso de CP-360 (el total en singular). |
| D-949 | **El recorrido completo de cada caso de uso** (pedido del autor, 17/11/2026; respuestas 359 a 367; como D-905 y D-906). Un caso por CU (CU-87 y CU-90) que recorre su secuencia típica entera por las pantallas reales, desde donde empieza hasta el final, y verifica lo que muestra cada paso, la postcondición en la base, el mensaje de éxito, el anuncio y los correos. No compara los textos palabra por palabra (respuesta 366): eso lo cubren los demás casos. Las excepciones y las secuencias alternativas quedan afuera. Verifican el funcionamiento actual: donde el TF todavía no tiene aplicadas las correcciones pendientes, siguen lo decidido al implementar cada CU (esas decisiones están en sus referencias). Las pruebas están en los archivos existentes del módulo (`test_vistas_alta_plazo.py` y `test_vistas_alta_expiracion.py`, sección 26). |

---

## 3. Casos de prueba

### 1. Acceso a la pantalla

#### CP-352 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-352)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin una sesión iniciada, la pantalla de descuentos lleve al inicio de sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-94 y CU-95 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de descuentos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se redirige al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-353 — Sin el permiso de ver los descuentos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-353)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de ver los descuentos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un usuario sin el permiso vea que no tiene acceso, sin los descuentos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-94 y CU-95 (precondición); RF-20; RF-21; D-182</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario de un rol sin el permiso de ver los descuentos (&quot;cajero&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001, TOR002 y LAT004: 2240,00; de CEM001F: 89,60 el kilo. Descuentos por plazo: &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo, TOR001), &quot;Invierno&quot; (10 %, del 01/06 al 31/08, inactivo, TOR001 y TOR002) y &quot;Liquidación&quot; (dado de baja). Descuentos por expiración: &quot;Vencimiento latex&quot; (25 %, 10 días, LAT004 &quot;Latex interior 4 L&quot;, activo, con dos lotes, uno vence en 5 días), &quot;Vto cemento suelto&quot; (40 %, 5 días, CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot;, inactivo, sin lotes) y &quot;Vto cemento&quot; (CEM001, dado de baja).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de descuentos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra que no tiene acceso; no aparecen &quot;Verano&quot; ni &quot;Invierno&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-354 — Botón del menú según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-354)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón del menú según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón &quot;Descuentos&quot; del menú lateral aparezca solo para quien tiene el permiso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; RF-21; D-182</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un empleado (con el permiso) y un usuario &quot;cajero&quot; (sin el permiso), cada uno con su sesión.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla como empleado.</td></tr><tr><td>2</td><td>Pedirla como cajero.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el menú tiene el botón &quot;Descuentos&quot;. Paso 2: no lo tiene.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Lista de descuentos

#### CP-355 — Pestaña por plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-355)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Pestaña por plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pestaña por plazo, la que se muestra por defecto, liste los descuentos por plazo que no están dados de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-94; CU-95; D-183, D-184, D-414</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los descuentos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001, TOR002 y LAT004: 2240,00; de CEM001F: 89,60 el kilo. Descuentos por plazo: &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo, TOR001), &quot;Invierno&quot; (10 %, del 01/06 al 31/08, inactivo, TOR001 y TOR002) y &quot;Liquidación&quot; (dado de baja). Descuentos por expiración: &quot;Vencimiento latex&quot; (25 %, 10 días, LAT004 &quot;Latex interior 4 L&quot;, activo, con dos lotes, uno vence en 5 días), &quot;Vto cemento suelto&quot; (40 %, 5 días, CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot;, inactivo, sin lotes) y &quot;Vto cemento&quot; (CEM001, dado de baja).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla sin indicar pestaña.</td></tr><tr><td>2</td><td>Pedirla con la pestaña &quot;plazo&quot;.</td></tr><tr><td>3</td><td>Pedirla con una pestaña desconocida (&quot;otra&quot;).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los tres casos se muestran &quot;Verano&quot; e &quot;Invierno&quot;, con 2 resultados; &quot;Liquidación&quot; no aparece.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-356 — Pestaña por expiración

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-356)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Pestaña por expiración</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pestaña por expiración liste los descuentos por expiración que no están dados de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-94; CU-95; D-183, D-184, D-414</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los descuentos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001, TOR002 y LAT004: 2240,00; de CEM001F: 89,60 el kilo. Descuentos por plazo: &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo, TOR001), &quot;Invierno&quot; (10 %, del 01/06 al 31/08, inactivo, TOR001 y TOR002) y &quot;Liquidación&quot; (dado de baja). Descuentos por expiración: &quot;Vencimiento latex&quot; (25 %, 10 días, LAT004 &quot;Latex interior 4 L&quot;, activo, con dos lotes, uno vence en 5 días), &quot;Vto cemento suelto&quot; (40 %, 5 días, CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot;, inactivo, sin lotes) y &quot;Vto cemento&quot; (CEM001, dado de baja).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla con la pestaña &quot;expiracion&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestran &quot;Vencimiento latex&quot; y &quot;Vto cemento suelto&quot;, con 2 resultados (no &quot;Vto cemento&quot;).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-357 — Datos de cada descuento por plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-357)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos de cada descuento por plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las columnas de un descuento por plazo: nombre, porcentaje, duración, estado y cantidad de productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-94; D-184</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los descuentos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001, TOR002 y LAT004: 2240,00; de CEM001F: 89,60 el kilo. Descuentos por plazo: &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo, TOR001), &quot;Invierno&quot; (10 %, del 01/06 al 31/08, inactivo, TOR001 y TOR002) y &quot;Liquidación&quot; (dado de baja). Descuentos por expiración: &quot;Vencimiento latex&quot; (25 %, 10 días, LAT004 &quot;Latex interior 4 L&quot;, activo, con dos lotes, uno vence en 5 días), &quot;Vto cemento suelto&quot; (40 %, 5 días, CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot;, inactivo, sin lotes) y &quot;Vto cemento&quot; (CEM001, dado de baja).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;Verano&quot; en la pestaña por plazo.</td></tr><tr><td>2</td><td>Buscar &quot;Invierno&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Verano&quot;, 20%, 01/01, 31/03, Activo, Ver (1). Paso 2: &quot;Invierno&quot;, 10%, 01/06, 31/08, Inactivo, Ver (2).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-358 — Datos de cada descuento por expiración

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-358)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos de cada descuento por expiración</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las columnas de un descuento por expiración: nombre, porcentaje, días de anticipación, precio de venta, precio rebajado con el porcentaje de ese descuento, estado, producto asociado, tipo y cantidad de lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-94; RNF-05; D-155, D-166, D-184</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los descuentos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001, TOR002 y LAT004: 2240,00; de CEM001F: 89,60 el kilo. Descuentos por plazo: &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo, TOR001), &quot;Invierno&quot; (10 %, del 01/06 al 31/08, inactivo, TOR001 y TOR002) y &quot;Liquidación&quot; (dado de baja). Descuentos por expiración: &quot;Vencimiento latex&quot; (25 %, 10 días, LAT004 &quot;Latex interior 4 L&quot;, activo, con dos lotes, uno vence en 5 días), &quot;Vto cemento suelto&quot; (40 %, 5 días, CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot;, inactivo, sin lotes) y &quot;Vto cemento&quot; (CEM001, dado de baja).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;latex&quot; en la pestaña por expiración.</td></tr><tr><td>2</td><td>Buscar &quot;cemento&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Vencimiento latex&quot;, 25%, 10 días, $ 2.240,00, $ 1.680,00, Activo, &quot;Latex interior 4 L&quot;, Empaquetado, Ver (2). Paso 2: &quot;Vto cemento suelto&quot;, 40%, 5 días, $ 89,60, $ 53,76, Inactivo, &quot;Bolsa de cemento 25 kg - a granel&quot;, Fraccionado, Ver (0).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-359 — Indicador de la duración

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-359)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Indicador de la duración</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el indicador junto a la duración de un descuento por plazo, según su estado y la fecha del día.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04; D-152, D-184</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los descuentos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe TOR001. Un descuento por plazo &quot;Promo&quot; (15 %) sobre TOR001, distinto en cada paso.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>&quot;Promo&quot; inactivo, con un plazo de un solo día: hoy.</td></tr><tr><td>2</td><td>&quot;Promo&quot; activo, con un plazo de un solo día: hoy.</td></tr><tr><td>3</td><td>&quot;Promo&quot; activo, con un plazo de un solo día: mañana.</td></tr><tr><td>4</td><td>En cada caso, buscar &quot;Promo&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Plazo desactivado&quot;. Paso 2: &quot;Descuento aplicándose&quot;. Paso 3: &quot;Fuera del rango de fechas&quot;. En cada caso, solo ese indicador.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-360 — Paginación y total

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-360)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Paginación y total</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se muestren 15 descuentos por página y el total de resultados de todas las páginas, en singular si hay uno solo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-94 paso 5; CU-95 paso 3; D-187, D-913</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los descuentos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen 16 descuentos por plazo (&quot;Plazo 01&quot; a &quot;Plazo 16&quot;).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla.</td></tr><tr><td>2</td><td>Pedir la página 2.</td></tr><tr><td>3</td><td>Buscar &quot;Plazo 16&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Página 1: 15 descuentos; página 2: 1; entre las dos, los 16. El total es 16 y se muestra &quot;16 descuentos&quot;. Paso 3: se muestra &quot;1 descuento&quot; (no &quot;1 descuentos&quot;).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-362 — Sin resultados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-362)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin resultados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si ningún descuento coincide, la lista quede vacía con su aviso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-95 paso 3; D-187</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los descuentos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001, TOR002 y LAT004: 2240,00; de CEM001F: 89,60 el kilo. Descuentos por plazo: &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo, TOR001), &quot;Invierno&quot; (10 %, del 01/06 al 31/08, inactivo, TOR001 y TOR002) y &quot;Liquidación&quot; (dado de baja). Descuentos por expiración: &quot;Vencimiento latex&quot; (25 %, 10 días, LAT004 &quot;Latex interior 4 L&quot;, activo, con dos lotes, uno vence en 5 días), &quot;Vto cemento suelto&quot; (40 %, 5 días, CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot;, inactivo, sin lotes) y &quot;Vto cemento&quot; (CEM001, dado de baja).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;xyz&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se muestra ningún descuento, el total es 0 y aparece &quot;No se encontraron descuentos&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-363 — La lista no modifica los lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-363)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La lista no modifica los lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que mostrar la pestaña por expiración no quite los lotes vencidos ni cambie el stock (lo hace la tarea diaria).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-162, D-188</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los descuentos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe LAT004 (stock 30) con el descuento &quot;Vencimiento latex&quot; y un lote de 30 unidades que venció ayer.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla con la pestaña &quot;expiracion&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El lote sigue registrado y el stock de LAT004 sigue en 30.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. Filtro por estado y búsqueda por nombre

#### CP-364 — Filtrar por estado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-364)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por estado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el filtro por estado devuelva los descuentos de ese estado en la pestaña elegida, y que sin estado (o con uno desconocido) no se restrinja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-94 pasos 2-5 y secuencia alternativa 3; D-155, D-185, D-414</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los descuentos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001, TOR002 y LAT004: 2240,00; de CEM001F: 89,60 el kilo. Descuentos por plazo: &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo, TOR001), &quot;Invierno&quot; (10 %, del 01/06 al 31/08, inactivo, TOR001 y TOR002) y &quot;Liquidación&quot; (dado de baja). Descuentos por expiración: &quot;Vencimiento latex&quot; (25 %, 10 días, LAT004 &quot;Latex interior 4 L&quot;, activo, con dos lotes, uno vence en 5 días), &quot;Vto cemento suelto&quot; (40 %, 5 días, CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot;, inactivo, sin lotes) y &quot;Vto cemento&quot; (CEM001, dado de baja).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pestaña por plazo: estado &quot;Activo&quot;; &quot;Inactivo&quot;; sin estado; &quot;activos&quot; (desconocido).</td></tr><tr><td>2</td><td>Pestaña por expiración: estado &quot;Activo&quot;; &quot;Inactivo&quot;; sin estado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Plazo: {Verano}; {Invierno}; los dos; los dos. Expiración: {Vencimiento latex}; {Vto cemento suelto}; los dos. El total coincide en cada caso.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-365 — Buscar por nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-365)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar por nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la búsqueda devuelva los descuentos cuyo nombre contiene el texto, sin distinguir mayúsculas, y que sin texto no restrinja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-95 pasos 1-3 y secuencia alternativa 1; D-186, D-414</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los descuentos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001, TOR002 y LAT004: 2240,00; de CEM001F: 89,60 el kilo. Descuentos por plazo: &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo, TOR001), &quot;Invierno&quot; (10 %, del 01/06 al 31/08, inactivo, TOR001 y TOR002) y &quot;Liquidación&quot; (dado de baja). Descuentos por expiración: &quot;Vencimiento latex&quot; (25 %, 10 días, LAT004 &quot;Latex interior 4 L&quot;, activo, con dos lotes, uno vence en 5 días), &quot;Vto cemento suelto&quot; (40 %, 5 días, CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot;, inactivo, sin lotes) y &quot;Vto cemento&quot; (CEM001, dado de baja).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;Verano&quot;.</td></tr><tr><td>2</td><td>&quot;VERANO&quot;.</td></tr><tr><td>3</td><td>&quot;vier&quot;.</td></tr><tr><td>4</td><td>Sin texto.</td></tr><tr><td>5</td><td>Solo espacios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">{Verano}; {Verano}; {Invierno}; los dos; los dos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-366 — Los filtros se combinan

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-366)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los filtros se combinan</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el estado y la búsqueda se apliquen juntos, conservando los demás filtros, y solo dentro de la pestaña elegida.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-94 paso 4; CU-95 paso 2; D-183, D-185, D-186, D-414</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los descuentos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001, TOR002 y LAT004: 2240,00; de CEM001F: 89,60 el kilo. Descuentos por plazo: &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo, TOR001), &quot;Invierno&quot; (10 %, del 01/06 al 31/08, inactivo, TOR001 y TOR002) y &quot;Liquidación&quot; (dado de baja). Descuentos por expiración: &quot;Vencimiento latex&quot; (25 %, 10 días, LAT004 &quot;Latex interior 4 L&quot;, activo, con dos lotes, uno vence en 5 días), &quot;Vto cemento suelto&quot; (40 %, 5 días, CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot;, inactivo, sin lotes) y &quot;Vto cemento&quot; (CEM001, dado de baja).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Plazo: &quot;Activo&quot; y &quot;ver&quot;.</td></tr><tr><td>2</td><td>Plazo: &quot;Inactivo&quot; y &quot;ver&quot;.</td></tr><tr><td>3</td><td>Expiración: &quot;Activo&quot; y &quot;latex&quot;.</td></tr><tr><td>4</td><td>Expiración: &quot;Activo&quot; y &quot;cemento&quot;.</td></tr><tr><td>5</td><td>Expiración: &quot;verano&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">{Verano}; ninguno; {Vencimiento latex}; ninguno; ninguno. El total coincide en cada caso.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-368 — Las consultas no se anuncian

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-368)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las consultas no se anuncian</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que mostrar, filtrar o buscar descuentos no se anuncie como una operación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-182</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los descuentos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Precio de venta de TOR001, TOR002 y LAT004: 2240,00; de CEM001F: 89,60 el kilo. Descuentos por plazo: &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo, TOR001), &quot;Invierno&quot; (10 %, del 01/06 al 31/08, inactivo, TOR001 y TOR002) y &quot;Liquidación&quot; (dado de baja). Descuentos por expiración: &quot;Vencimiento latex&quot; (25 %, 10 días, LAT004 &quot;Latex interior 4 L&quot;, activo, con dos lotes, uno vence en 5 días), &quot;Vto cemento suelto&quot; (40 %, 5 días, CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot;, inactivo, sin lotes) y &quot;Vto cemento&quot; (CEM001, dado de baja).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla.</td></tr><tr><td>2</td><td>Filtrar la pestaña por expiración por &quot;Activo&quot; y &quot;latex&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. Acceso al alta de descuento por plazo

#### CP-370 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-370)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin una sesión iniciada, cada pedido del alta lleve al inicio de sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario, buscar productos, seleccionar un producto, &quot;Guardar&quot;, &quot;Cancelar&quot; y &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada pedido se redirige al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-371 — Botón de alta según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-371)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón de alta según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón &quot;Agregar desc.&quot; de la pestaña por plazo aparezca solo para quien tiene el permiso de alta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; RF-21; D-190</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de descuentos (pestaña por plazo).</td></tr><tr><td>2</td><td>Lo mismo, sin el permiso de alta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: tiene el botón que abre el alta. Paso 2: no lo tiene.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-372 — Sin el permiso de alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-372)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso de alta, cada pedido del alta informe que no tiene acceso, sin buscar, agregar ni registrar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 (precondición); RF-20; RF-21; D-190</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado sin el permiso de alta de descuentos por plazo. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados activos TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. Datos del alta: nombre &quot;Verano&quot;, porcentaje 20, inicio &quot;01/01&quot;, finalización &quot;31/03&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario, buscar &quot;tornillos&quot;, seleccionar TOR001, &quot;Guardar&quot;, &quot;Cancelar&quot; y &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada pedido informa que no tiene acceso y no muestra productos. No se registra ningún descuento ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 5. Productos del descuento

#### CP-373 — Formulario vacío

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-373)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Formulario vacío</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el formulario de alta pida el nombre, el porcentaje, las dos fechas y los productos, con la lista de productos vacía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 paso 2; CO-95; D-192, D-195</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de alta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El formulario tiene nombre, porcentaje, fecha de inicio, fecha de finalización y productos; la lista está vacía.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-374 — Buscar productos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-374)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar productos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la búsqueda sugiera los productos activos, de los dos tipos, cuyo nombre o código contiene el texto, sin distinguir mayúsculas ni los espacios de los extremos, y que sin texto no sugiera nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 paso 4; D-193, D-415</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados activos TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. Existen además la bolsa de cemento CEM001 con su fraccionado CEM001F y el empaquetado TOR009 &quot;Tornillos viejos&quot;, dado de baja.</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;tornillos&quot;.</td></tr><tr><td>2</td><td>&quot;TORNILLOS&quot;.</td></tr><tr><td>3</td><td>&quot;tor00&quot;.</td></tr><tr><td>4</td><td>&quot;cemento&quot;.</td></tr><tr><td>5</td><td>Sin texto.</td></tr><tr><td>6</td><td>&quot;  tornillos  &quot; (con espacios en los extremos).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">TOR001 y TOR002; lo mismo; lo mismo; CEM001 y CEM001F; nada; TOR001 y TOR002. TOR009 no aparece nunca.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-375 — Hasta ocho sugerencias

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-375)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Hasta ocho sugerencias</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la búsqueda sugiera como máximo 8 productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 paso 4; D-193</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen 10 empaquetados &quot;Clavo 01&quot; a &quot;Clavo 10&quot; (CLV001 a CLV010).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;clavo&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se sugieren 8 productos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-376 — Seleccionar agrega el producto a la lista

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-376)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Seleccionar agrega el producto a la lista</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que seleccionar un producto por su código lo agregue a la lista que se enviará al guardar, con su nombre y su código.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 paso 4; CO-96 y su DSD; D-193</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados activos TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Seleccionar TOR001 con la lista vacía.</td></tr><tr><td>2</td><td>Seleccionar TOR002 con TOR001 en la lista.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la lista tiene TOR001. Paso 2: TOR001 y TOR002, con sus nombres y códigos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-377 — Seleccionar un producto que no existe

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-377)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Seleccionar un producto que no existe</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que seleccionar un código inexistente o de un producto dado de baja informe que el producto no existe, sin cambiar la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-96 y su DSD; D-193</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados activos TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. En el paso 2, TOR002 está dado de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con TOR001 en la lista, seleccionar el código XXX999.</td></tr><tr><td>2</td><td>Lo mismo, seleccionar TOR002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos casos se informa que el producto no existe y la lista sigue con TOR001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-378 — Seleccionar un producto que ya está en la lista

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-378)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Seleccionar un producto que ya está en la lista</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un producto que ya está en la lista no se repita.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-96 (precondición) y su DSD; D-193</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados activos TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con TOR001 en la lista, seleccionar TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa que el producto ya está en la lista y la lista sigue con un solo TOR001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 6. Alta de descuento por plazo

#### CP-379 — &quot;Guardar&quot; pide la confirmación sin registrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-379)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Guardar&quot; pide la confirmación sin registrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Guardar&quot; con datos válidos pida la confirmación, con el nombre del descuento, sin registrarlo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 paso 4; D-191</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados activos TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. Datos del alta: nombre &quot;Verano&quot;, porcentaje 20, inicio &quot;01/01&quot;, finalización &quot;31/03&quot;. Productos: TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra &quot;¿Está seguro…?&quot; con &quot;Verano&quot;. No se registra ningún descuento ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-380 — &quot;Cancelar&quot; vuelve al formulario con los datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-380)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cancelar&quot; vuelve al formulario con los datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al cancelar en la confirmación, se vuelva al formulario con los datos y los productos cargados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 paso 4; D-191</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados activos TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. Datos del alta: nombre &quot;Verano&quot;, porcentaje 20, inicio &quot;01/01&quot;, finalización &quot;31/03&quot;. Productos: TOR001 y TOR002.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Cancelar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra el formulario con &quot;Verano&quot;, 20, &quot;01/01&quot;, &quot;31/03&quot; y la lista con TOR001 y TOR002, sin la confirmación. No se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-381 — &quot;Confirmar&quot; registra el descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-381)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Confirmar&quot; registra el descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al confirmar, se registre el descuento activo con sus productos, se anuncie la operación, se recargue la pantalla y el mensaje de éxito aparezca arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 pasos 5-8 y postcondición; CO-97 y su DSD; RNF-10; D-191</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados activos TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. Datos del alta: nombre &quot;Verano&quot;, porcentaje 20, inicio &quot;01/01&quot;, finalización &quot;31/03&quot;. Productos: TOR001 y TOR002.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot;.</td></tr><tr><td>2</td><td>Pedir la pantalla de descuentos (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: queda registrado &quot;Verano&quot;, 20 %, del 01/01 al 31/03, activo, con TOR001 y TOR002; la respuesta recarga la pantalla; se anuncia &quot;Alta de descuento por plazo&quot;, detalle &quot;Verano&quot;, éxito sí. Paso 2: arriba de la lista aparece Descuento &quot;Verano&quot; creado con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-382 — Un dato inválido se informa en su campo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-382)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un dato inválido se informa en su campo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al enviar &quot;Guardar&quot;, un dato vacío o inválido se informe en su campo, sin pedir la confirmación ni registrar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 paso 5, excepciones 5, 5b y 6; CO-97 y su DSD; D-149, D-151, D-153, D-192</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados activos TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. Datos del alta: nombre &quot;Verano&quot;, porcentaje 20, inicio &quot;01/01&quot;, finalización &quot;31/03&quot;. Productos: TOR001.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiando un dato por vez: nombre vacío; nombre de 51 caracteres; porcentaje vacío, 0, 100, 2,5 y &quot;abc&quot;.</td></tr><tr><td>2</td><td>Fecha de inicio vacía, &quot;1503&quot;, &quot;15-03&quot;, &quot;aa/bb&quot;, &quot;15/13&quot;, &quot;15/00&quot;, &quot;32/01&quot;, &quot;31/04&quot; y &quot;00/05&quot;.</td></tr><tr><td>3</td><td>Fecha de finalización vacía y &quot;30/02&quot;.</td></tr><tr><td>4</td><td>Sin productos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada caso informa el error en su campo (nombre, porcentaje, fecha de inicio, fecha de finalización o productos; sin productos, que debe ingresar al menos un producto), sin la confirmación. No se registra ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-383 — Valores límite válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-383)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Valores límite válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se acepten y registren los valores en el límite de lo válido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 pasos 3 y 5; D-151, D-153, D-192</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados activos TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. Datos del alta: nombre &quot;Verano&quot;, porcentaje 20, inicio &quot;01/01&quot;, finalización &quot;31/03&quot;. Productos: TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiando un dato por vez, enviar &quot;Guardar&quot; y &quot;Confirmar&quot;: porcentaje 1; porcentaje 99; nombre de 50 caracteres; inicio &quot;29/02&quot;; inicio &quot;1/3&quot;; del &quot;01/12&quot; al &quot;28/02&quot;; del &quot;15/03&quot; al &quot;15/03&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se pide la confirmación y se registra el descuento con ese valor (&quot;1/3&quot; como 01/03).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-384 — Al confirmar, un producto ya no es válido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-384)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar, un producto ya no es válido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si al confirmar un producto de la lista fue dado de baja o no existe, el alta se rechace con el error en los productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-97 (precondición); D-194</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados activos TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. Datos del alta: nombre &quot;Verano&quot;, porcentaje 20, inicio &quot;01/01&quot;, finalización &quot;31/03&quot;. Productos: TOR001 y TOR002.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot;; otro usuario da de baja TOR002; enviar &quot;Confirmar&quot;.</td></tr><tr><td>2</td><td>Enviar &quot;Confirmar&quot; con TOR001 y un producto inexistente.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos casos se informa el error en los productos, sin recargar la pantalla. No se registra ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-385 — Falla inesperada al registrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-385)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al registrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el registro falla por un error inesperado, no quede nada registrado, se anuncie la falla y el mensaje aparezca arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 paso 8; RNF-10; D-191</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo). El guardado del descuento falla (error de base de datos &quot;conexión perdida&quot;). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados activos TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. Datos del alta: nombre &quot;Verano&quot;, porcentaje 20, inicio &quot;01/01&quot;, finalización &quot;31/03&quot;. Productos: TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot;.</td></tr><tr><td>2</td><td>Pedir la pantalla de descuentos (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no se registra el descuento; se recarga la pantalla; se anuncia &quot;Alta de descuento por plazo&quot;, detalle &quot;Verano&quot;, éxito no, error &quot;conexión perdida&quot;. Paso 2: arriba de la lista aparece que no se pudo crear el descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 7. Acceso a la modificación de descuento por plazo

#### CP-386 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-386)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin una sesión iniciada, cada pedido de la modificación lleve al inicio de sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-88 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario, &quot;Guardar&quot;, &quot;Cancelar&quot; y &quot;Confirmar&quot; de &quot;Verano&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada pedido se redirige al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-387 — Botón de modificar según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-387)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón de modificar según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón de modificar de cada fila aparezca solo para quien tiene el permiso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; RF-21; D-198</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar descuentos por plazo).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de descuentos (pestaña por plazo).</td></tr><tr><td>2</td><td>Lo mismo, sin el permiso de modificar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la fila de &quot;Verano&quot; tiene el botón que abre la modificación. Paso 2: no lo tiene.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-388 — Sin el permiso de modificar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-388)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de modificar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso, cada pedido de la modificación informe que no tiene acceso, sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-88 (precondición); RF-20; RF-21; D-198</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado sin el permiso de modificar descuentos por plazo. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001. Datos nuevos: nombre &quot;Verano 2027&quot;, porcentaje 25.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario, &quot;Guardar&quot;, &quot;Cancelar&quot; y &quot;Confirmar&quot; de &quot;Verano&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada pedido informa que no tiene acceso. &quot;Verano&quot; no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 8. Modificación de descuento por plazo

#### CP-389 — Formulario con sus datos actuales

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-389)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Formulario con sus datos actuales</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el formulario ofrezca solo el nombre y el porcentaje, con sus valores actuales, y muestre como información las fechas y la cantidad de productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-88 paso 2; CO-98 y su DSD; D-197</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar descuentos por plazo).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de modificación de &quot;Verano&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El formulario tiene solo nombre y porcentaje, con &quot;Verano&quot; y 20; se muestran 01/01, 31/03 y &quot;1 producto&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-390 — Descuento que no se puede modificar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-390)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descuento que no se puede modificar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el descuento no existe, está dado de baja o es por expiración, cada pedido informe que no existe, sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">DSD CO-98; D-167, D-199</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar descuentos por plazo). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001. Existe además el descuento por expiración &quot;Vencimiento latex&quot; de LAT004. Datos nuevos: nombre &quot;Verano 2027&quot;, porcentaje 25.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario, &quot;Guardar&quot; y &quot;Confirmar&quot; de un descuento inexistente.</td></tr><tr><td>2</td><td>Lo mismo, con &quot;Verano&quot; dado de baja.</td></tr><tr><td>3</td><td>Lo mismo, con el id de &quot;Vencimiento latex&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada pedido informa que el descuento no existe. Ningún descuento cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-391 — &quot;Guardar&quot; pide la confirmación sin modificar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-391)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Guardar&quot; pide la confirmación sin modificar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Guardar&quot; con datos válidos pida la confirmación, con el nombre actual del descuento, sin modificarlo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-88 paso 3; D-196</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar descuentos por plazo). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001. Datos nuevos: nombre &quot;Verano 2027&quot;, porcentaje 25.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra &quot;¿Está seguro…?&quot; con &quot;Verano&quot;. El descuento no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-392 — &quot;Cancelar&quot; vuelve al formulario con los cambios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-392)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cancelar&quot; vuelve al formulario con los cambios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al cancelar en la confirmación, se vuelva al formulario con los cambios que se habían hecho.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-88 secuencia alternativa 3; D-196</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar descuentos por plazo). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001. Datos nuevos: nombre &quot;Verano 2027&quot;, porcentaje 25.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Cancelar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra el formulario con &quot;Verano 2027&quot; y 25, sin la confirmación. El descuento no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-393 — &quot;Confirmar&quot; modifica el descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-393)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Confirmar&quot; modifica el descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al confirmar, se modifiquen el nombre y el porcentaje (y nada más, aunque lleguen otros datos), se anuncie la operación, se recargue la pantalla y el mensaje de éxito, con el nombre nuevo, aparezca arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-88 pasos 4-6 y postcondición; CO-99 y su DSD; RNF-10; D-196</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar descuentos por plazo). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001. Datos nuevos: nombre &quot;Verano 2027&quot;, porcentaje 25. Se envían además un día de inicio 5 y un mes de finalización 6.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot;.</td></tr><tr><td>2</td><td>Pedir la pantalla de descuentos (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Verano 2027&quot;, 25 %; las fechas (01/01 al 31/03), los productos (TOR001) y el estado (activo) no cambian; la respuesta recarga la pantalla; se anuncia &quot;Modificación de descuento por plazo&quot;, detalle &quot;Verano 2027&quot;, éxito sí. Paso 2: arriba de la lista aparece Descuento &quot;Verano 2027&quot; modificado con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-394 — Un descuento inactivo se modifica y sigue inactivo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-394)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un descuento inactivo se modifica y sigue inactivo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se pueda modificar un descuento inactivo y que la modificación no cambie su estado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-88; D-167, D-196</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar descuentos por plazo).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001. &quot;Verano&quot; está inactivo. Datos nuevos: nombre &quot;Verano 2027&quot;, porcentaje 25.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Verano 2027&quot;, y sigue inactivo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-395 — Un dato inválido se informa en su campo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-395)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un dato inválido se informa en su campo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al enviar &quot;Guardar&quot;, un dato vacío o inválido se informe en su campo, sin pedir la confirmación ni modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-88 paso 4 y excepción 4; CO-99 y su DSD; D-149, D-153</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar descuentos por plazo). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001. Datos nuevos: nombre &quot;Verano 2027&quot;, porcentaje 25.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiando un dato por vez: nombre vacío; nombre de 51 caracteres; porcentaje vacío, 0, 100, 2,5 y &quot;abc&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada caso informa el error en su campo, sin la confirmación. El descuento no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-396 — Valores límite válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-396)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Valores límite válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se acepten y guarden los valores en el límite de lo válido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-88 paso 4; D-149, D-153</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar descuentos por plazo).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001. Datos nuevos: nombre &quot;Verano 2027&quot;, porcentaje 25.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiando un dato por vez, enviar &quot;Guardar&quot; y &quot;Confirmar&quot;: porcentaje 1; porcentaje 99; nombre de 50 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se pide la confirmación y el descuento queda con ese valor.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-397 — Falla inesperada al modificar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-397)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al modificar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el guardado falla por un error inesperado, el descuento no cambie, se anuncie la falla y el mensaje aparezca arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-88 paso 6; RNF-10; D-196</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar descuentos por plazo). El guardado del descuento falla (error de base de datos &quot;conexión perdida&quot;). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001. Datos nuevos: nombre &quot;Verano 2027&quot;, porcentaje 25.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot;.</td></tr><tr><td>2</td><td>Pedir la pantalla de descuentos (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el descuento no cambia; se recarga la pantalla; se anuncia &quot;Modificación de descuento por plazo&quot;, detalle &quot;Verano 2027&quot;, éxito no, error &quot;conexión perdida&quot;. Paso 2: arriba de la lista aparece que no se pudo modificar el descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 9. Acceso a la activación y la desactivación

#### CP-398 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-398)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin una sesión iniciada, activar o desactivar lleve al inicio de sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-98 y CU-99 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir activar &quot;Verano&quot;.</td></tr><tr><td>2</td><td>Pedir desactivarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos pedidos se redirigen al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-399 — Botones según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-399)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botones según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los botones &quot;Activar&quot; y &quot;Desactivar&quot; aparezcan solo para quien tiene el permiso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; RF-21; D-203</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de activarlos o desactivarlos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de descuentos (pestaña por plazo).</td></tr><tr><td>2</td><td>Lo mismo, sin el permiso de activar o desactivar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la fila de &quot;Verano&quot; tiene los dos botones. Paso 2: no tiene ninguno.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-400 — Sin el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-400)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso, activar o desactivar informe que no tiene acceso, sin cambiar el estado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-98 y CU-99 (precondición); RF-20; RF-21; D-203, D-204</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado sin el permiso de activar o desactivar descuentos. Hay un oyente de prueba en el anuncio de operaciones. Después de cada pedido se pide la pantalla de descuentos (la recarga).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con &quot;Verano&quot; inactivo, pedir activarlo.</td></tr><tr><td>2</td><td>Con &quot;Verano&quot; activo, pedir desactivarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos casos la pantalla se recarga y arriba de la lista se informa que no tiene acceso. El estado no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 10. Activación y desactivación de descuento por plazo

#### CP-401 — Solo se puede presionar el botón que corresponde

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-401)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo se puede presionar el botón que corresponde</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, según el estado del descuento, solo esté habilitado el botón que lo cambia.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-111 y CO-112 (precondiciones); D-202</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de activarlos o desactivarlos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla con &quot;Verano&quot; activo.</td></tr><tr><td>2</td><td>Lo mismo, con &quot;Verano&quot; inactivo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Activar&quot; deshabilitado y &quot;Desactivar&quot; habilitado. Paso 2: al revés.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-402 — Desactivar un descuento activo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-402)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Desactivar un descuento activo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que desactivar un descuento activo lo pase a inactivo, se anuncie la operación, se recargue la pantalla y el mensaje de éxito aparezca arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-99 y postcondición; CO-112 y su DSD; RNF-04; RNF-10; D-201</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de activarlos o desactivarlos). Hay un oyente de prueba en el anuncio de operaciones. Después de cada pedido se pide la pantalla de descuentos (la recarga).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir desactivar &quot;Verano&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Verano&quot; queda inactivo; la respuesta recarga la pantalla; se anuncia &quot;Desactivación de descuento por plazo&quot;, detalle &quot;Verano&quot;, éxito sí; arriba de la lista aparece Descuento &quot;Verano&quot; desactivado con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-403 — Activar un descuento cuyo plazo incluye hoy

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-403)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Activar un descuento cuyo plazo incluye hoy</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que activar un descuento inactivo lo pase a activo y que el mensaje informe que comenzará a aplicarse inmediatamente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-98 pasos 2-4 y postcondición; CO-111 y su DSD; RNF-04; RNF-10; D-201, D-202</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de activarlos o desactivarlos). Hay un oyente de prueba en el anuncio de operaciones. Después de cada pedido se pide la pantalla de descuentos (la recarga).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Hoy&quot; (15 %, inactivo) sobre TOR001, con un plazo que empieza hoy y termina mañana.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir activar &quot;Hoy&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Hoy&quot; queda activo; se recarga la pantalla; se anuncia &quot;Activación de descuento por plazo&quot;, detalle &quot;Hoy&quot;, éxito sí; arriba de la lista aparece Descuento &quot;Hoy&quot; activado con éxito. Comenzará a aplicarse inmediatamente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-404 — Activar un descuento cuyo plazo todavía no empieza

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-404)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Activar un descuento cuyo plazo todavía no empieza</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la fecha actual está fuera del plazo, el mensaje informe desde qué día se aplicará.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-98 paso 3; RNF-04; D-152, D-202</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de activarlos o desactivarlos). Después de cada pedido se pide la pantalla de descuentos (la recarga).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Mañana&quot; (15 %, inactivo) sobre TOR001, con un plazo que empieza mañana y termina pasado mañana.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir activar &quot;Mañana&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Mañana&quot; queda activo y arriba de la lista aparece Descuento &quot;Mañana&quot; activado con éxito. Comenzará a aplicarse el (fecha de mañana, DD/MM); no dice que comenzará a aplicarse inmediatamente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-405 — Descuento que no existe

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-405)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descuento que no existe</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el descuento no existe, está dado de baja o es por expiración, activar o desactivar informe que no existe, sin cambiar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">DSD CO-111 y CO-112; D-167, D-204</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de activarlos o desactivarlos). Hay un oyente de prueba en el anuncio de operaciones. Después de cada pedido se pide la pantalla de descuentos (la recarga).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001. Existe además el descuento por expiración &quot;Vencimiento latex&quot; de LAT004.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir activar y desactivar un descuento inexistente.</td></tr><tr><td>2</td><td>Lo mismo, con &quot;Verano&quot; dado de baja.</td></tr><tr><td>3</td><td>Lo mismo, con el id de &quot;Vencimiento latex&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada pedido recarga la pantalla con el aviso de que el descuento no existe arriba de la lista. Ningún estado cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-406 — El descuento ya tiene ese estado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-406)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El descuento ya tiene ese estado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que activar un descuento activo, o desactivar uno inactivo (por ejemplo, desde una pantalla desactualizada), informe que ya está en ese estado, sin cambiar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-111 y CO-112 (precondiciones); D-167, D-204</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de activarlos o desactivarlos). Hay un oyente de prueba en el anuncio de operaciones. Después de cada pedido se pide la pantalla de descuentos (la recarga).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con &quot;Verano&quot; activo, pedir activarlo.</td></tr><tr><td>2</td><td>Con &quot;Verano&quot; inactivo, pedir desactivarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: arriba de la lista, que el descuento ya está activo. Paso 2: que ya está inactivo. El estado no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-407 — Falla inesperada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-407)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el guardado falla por un error inesperado, el estado no cambie, se anuncie la falla y el mensaje aparezca arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-98 paso 4; CU-99 paso 4; RNF-10; D-201</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de activarlos o desactivarlos). El guardado del descuento falla (error de base de datos &quot;conexión perdida&quot;). Hay un oyente de prueba en el anuncio de operaciones. Después de cada pedido se pide la pantalla de descuentos (la recarga).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con &quot;Verano&quot; inactivo, pedir activarlo.</td></tr><tr><td>2</td><td>Con &quot;Verano&quot; activo, pedir desactivarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso el estado no cambia; se recarga la pantalla; se anuncia la operación (&quot;Activación…&quot; o &quot;Desactivación de descuento por plazo&quot;), detalle &quot;Verano&quot;, éxito no, error &quot;conexión perdida&quot;; arriba de la lista, que no se pudo activar (o desactivar) el descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 11. Acceso a la baja de descuento por plazo

#### CP-408 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-408)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin una sesión iniciada, pedir o confirmar la baja lleve al inicio de sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-89 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de &quot;Verano&quot;.</td></tr><tr><td>2</td><td>Confirmarla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos pedidos se redirigen al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-409 — Botón de baja según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-409)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón de baja según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón de baja de cada fila aparezca solo para quien tiene el permiso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; RF-21; D-208</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de darlos de baja).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de descuentos (pestaña por plazo).</td></tr><tr><td>2</td><td>Lo mismo, sin el permiso de dar de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la fila de &quot;Verano&quot; tiene el botón que pide la baja. Paso 2: no lo tiene.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-410 — Sin el permiso de dar de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-410)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de dar de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso, pedir o confirmar la baja informe que no tiene acceso, sin dar de baja nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-89 (precondición); RF-20; RF-21; D-208</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado sin el permiso de dar de baja descuentos por plazo. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de &quot;Verano&quot;.</td></tr><tr><td>2</td><td>Confirmarla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos pedidos informan que no tiene acceso. &quot;Verano&quot; no se da de baja y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 12. Baja de descuento por plazo

#### CP-411 — Pedir la baja muestra la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-411)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Pedir la baja muestra la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que pedir la baja muestre la confirmación con el nombre del descuento y a cuántos productos (no dados de baja) dejará de aplicarse, sin darlo de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-89 pasos 1-2; CO-100 y su DSD; D-206, D-207, D-213</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de &quot;Verano&quot; (con TOR001).</td></tr><tr><td>2</td><td>Lo mismo, con TOR001 y TOR002.</td></tr><tr><td>3</td><td>Lo mismo, con TOR001 y TOR002, y TOR002 dado de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se muestra &quot;¿Está seguro…?&quot; con &quot;Verano&quot; y &quot;Dejará de aplicarse a 1 producto.&quot; (paso 2: &quot;a 2 productos.&quot;; paso 3: &quot;a 1 producto.&quot;, porque el dado de baja no cuenta), sin mencionar el historial, con el botón para confirmar. &quot;Verano&quot; no se da de baja y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-412 — &quot;Confirmar&quot; da de baja el descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-412)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Confirmar&quot; da de baja el descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al confirmar, el descuento quede dado de baja (lógica, conservando sus productos), se anuncie la operación, se recargue la pantalla, el mensaje aparezca arriba de la lista y el descuento ya no se liste.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-89 pasos 3-5 y postcondición; CO-101 y su DSD; RNF-10; D-150, D-163, D-206</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la baja de &quot;Verano&quot;.</td></tr><tr><td>2</td><td>Pedir la pantalla de descuentos (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Verano&quot; queda dado de baja y conserva a TOR001; la respuesta recarga la pantalla; se anuncia &quot;Baja de descuento por plazo&quot;, detalle &quot;Verano&quot;, éxito sí. Paso 2: arriba de la lista aparece Descuento &quot;Verano&quot; dado de baja con éxito, y &quot;Verano&quot; ya no está en la lista.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-413 — Un descuento inactivo también se da de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-413)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un descuento inactivo también se da de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se pueda dar de baja un descuento inactivo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-89; D-209</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de darlos de baja).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001. &quot;Verano&quot; está inactivo.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la baja de &quot;Verano&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Verano&quot; queda dado de baja.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-414 — Descuento que no se puede dar de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-414)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descuento que no se puede dar de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el descuento no existe, ya está dado de baja (por ejemplo, por otro usuario mientras tanto) o es por expiración, pedir o confirmar la baja informe que no existe, sin cambiar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">DSD CO-100; D-167, D-209</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de darlos de baja). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001. Existe además el descuento por expiración &quot;Vencimiento latex&quot; de LAT004.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir y confirmar la baja de un descuento inexistente.</td></tr><tr><td>2</td><td>Lo mismo, con &quot;Verano&quot; ya dado de baja.</td></tr><tr><td>3</td><td>Lo mismo, con el id de &quot;Vencimiento latex&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada pedido informa en la ventana que el descuento no existe, sin recargar la pantalla. No se da de baja nada y no se anuncia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-415 — Falla inesperada al dar de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-415)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al dar de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el guardado falla por un error inesperado, el descuento no se dé de baja, se anuncie la falla y el mensaje aparezca arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-89 paso 5; RNF-10; D-206</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de darlos de baja). El guardado del descuento falla (error de base de datos &quot;conexión perdida&quot;). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la baja de &quot;Verano&quot;.</td></tr><tr><td>2</td><td>Pedir la pantalla de descuentos (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Verano&quot; no se da de baja; se recarga la pantalla; se anuncia &quot;Baja de descuento por plazo&quot;, detalle &quot;Verano&quot;, éxito no, error &quot;conexión perdida&quot;. Paso 2: arriba de la lista, que no se pudo dar de baja el descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 13. Consulta de descuento por plazo

#### CP-416 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-416)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin una sesión iniciada, la consulta lleve al inicio de sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-96 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la consulta de &quot;Verano&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se redirige al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-417 — Sin el permiso de ver los descuentos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-417)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de ver los descuentos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso de ver los descuentos (por ejemplo, escribiendo la dirección), la consulta informe que no tiene acceso, sin mostrar los productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-96 (precondición); RF-20; RF-21; D-182, D-214</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado sin el permiso de ver los descuentos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la consulta de &quot;Verano&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa que no tiene acceso; no aparece TOR001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-418 — &quot;Ver (N)&quot; cuenta todos los productos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-418)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Ver (N)&quot; cuenta todos los productos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón de la columna &quot;Productos&quot; abra la consulta y cuente todos los productos del descuento, también los dados de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-96 paso 1; D-184, D-213</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los descuentos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03) sobre TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot; (precio de venta de los dos: 2240,00). TOR002 está dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla de descuentos (pestaña por plazo).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La fila de &quot;Verano&quot; tiene el botón que abre su consulta, con &quot;Ver (2)&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-419 — Muestra el descuento y sus productos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-419)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Muestra el descuento y sus productos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la consulta muestre el nombre, el porcentaje y el plazo del descuento, y de cada producto su nombre, su código, su precio de venta y el precio con el porcentaje del descuento, ordenados por nombre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-96 pasos 2-4; CO-109 y su DSD; RNF-04; D-166, D-211</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los descuentos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03) sobre TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot; (precio de venta de los dos: 2240,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la consulta de &quot;Verano&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestran &quot;Verano&quot;, 20%, 01/01 y 31/03; las filas de TOR001 y TOR002 con su nombre, $ 2.240,00 y $ 1.792,00; primero &quot;Caja de tornillos 6x40&quot; y después &quot;Caja de tornillos 8x60&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-421 — Descuento que no se puede consultar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-421)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descuento que no se puede consultar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el descuento no existe, está dado de baja o es por expiración, la consulta informe que no existe, sin mostrar productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">DSD CO-109; D-214</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los descuentos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001. Existe además el descuento por expiración &quot;Vencimiento latex&quot; de LAT004.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la consulta de un descuento inexistente.</td></tr><tr><td>2</td><td>Lo mismo, con &quot;Verano&quot; dado de baja.</td></tr><tr><td>3</td><td>Lo mismo, con el id de &quot;Vencimiento latex&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se informa que el descuento no existe; no aparecen TOR001 ni LAT004.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-422 — La consulta no se anuncia

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-422)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La consulta no se anuncia</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que consultar un descuento no se anuncie como una operación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-91, D-214</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los descuentos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la consulta de &quot;Verano&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 14. Alta automática del descuento por expiración

#### CP-423 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-423)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin una sesión iniciada, abrir la ventana, confirmarla o cancelarla lleve al inicio de sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot;, sin descuento por expiración.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana del alta del descuento de LAT004.</td></tr><tr><td>2</td><td>Enviar &quot;Confirmar&quot;.</td></tr><tr><td>3</td><td>Enviar &quot;Cancelar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se redirige al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-424 — El pedido del descuento según el permiso (DEP-07a)

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-424)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pedido del descuento según el permiso (DEP-07a)</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el punto de contacto que usa el alta de inventario devuelva la dirección de la ventana del alta del descuento del producto si el usuario tiene el permiso, y nada si no lo tiene.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90; DEP-07a; RF-20; RF-21; D-216, D-220</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot;, sin descuento por expiración.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el descuento de LAT004 con un gerente.</td></tr><tr><td>2</td><td>Lo mismo, con un empleado.</td></tr><tr><td>3</td><td>Lo mismo, con un empleado sin el permiso de alta del descuento por expiración.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Casos 1 y 2: devuelve la dirección de la ventana de LAT004. Caso 3: no devuelve nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-425 — Sin el permiso de alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-425)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso (por ejemplo, escribiendo la dirección), la ventana, &quot;Confirmar&quot; y &quot;Cancelar&quot; informen que no tiene acceso, sin mostrar el producto ni crear nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90 (precondición); RF-20; RF-21; D-220, D-225</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado sin el permiso de alta del descuento por expiración. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot;, sin descuento por expiración.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de LAT004.</td></tr><tr><td>2</td><td>Enviar &quot;Confirmar&quot; con nombre &quot;Vencimiento latex&quot;, porcentaje 25 y 10 días de anticipación.</td></tr><tr><td>3</td><td>Enviar &quot;Cancelar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se informa que no tiene acceso y no aparece &quot;Latex interior 4 L&quot;. No se crea ningún descuento ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-426 — La ventana muestra el producto y el formulario vacío

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-426)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana muestra el producto y el formulario vacío</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana muestre el producto y pida el nombre, el porcentaje y los días de anticipación, vacíos, y que cerrarla sea cancelar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90 paso 2; CO-102; D-219, D-222</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de alta del descuento por expiración).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot;, sin descuento por expiración.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestran &quot;Latex interior 4 L&quot; y LAT004; el formulario tiene solo el nombre, el porcentaje y los días de anticipación, todos vacíos; la ventana confirma y cancela con sus direcciones, y no tiene un cierre que no avise la cancelación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-427 — &quot;Confirmar&quot; registra el descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-427)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Confirmar&quot; registra el descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al confirmar, se registre el descuento por expiración asociado al producto, inactivo y sin lotes, se anuncie la operación, la respuesta recargue la pantalla (no tiene fraccionado) y el mensaje de éxito aparezca arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90 pasos 3-5 y postcondición; CO-102 y su DSD; RNF-10; D-155, D-219, D-224, D-743</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de alta del descuento por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot;, sin descuento por expiración.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con nombre &quot;Vencimiento latex&quot;, porcentaje 25 y 10 días de anticipación.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: LAT004 tiene el descuento &quot;Vencimiento latex&quot;, 25 %, 10 días, Inactivo y sin lotes; se anuncia &quot;Alta de descuento por expiración&quot;, detalle &quot;Vencimiento latex&quot;, éxito sí; la respuesta recarga la pantalla (LAT004 tiene 30 unidades en stock sin cargar, pero los lotes no se piden después del descuento). Paso 2: arriba de la lista aparece Descuento por expiración &quot;Vencimiento latex&quot; creado con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-428 — Un dato inválido se informa en su campo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-428)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un dato inválido se informa en su campo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada dato vacío o inválido se informe en su campo, con la ventana abierta, sin crear el descuento.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90 paso 4, excepciones 4a y 4b; DSD CO-102; D-149, D-153, D-221</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de alta del descuento por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot;, sin descuento por expiración.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con los datos válidos, dejando vacío uno por vez: nombre, porcentaje, días.</td></tr><tr><td>2</td><td>Lo mismo, con nombre de 51 caracteres.</td></tr><tr><td>3</td><td>Lo mismo, con porcentaje 0; 100; 12,5; &quot;abc&quot;.</td></tr><tr><td>4</td><td>Lo mismo, con días de anticipación 1; 2,5; &quot;abc&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada envío informa el error solo en el dato inválido (nombre ×2, porcentaje ×5, días ×4) y la ventana sigue abierta. No se crea ningún descuento ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-429 — Valores límite válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-429)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Valores límite válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se acepten los extremos válidos del porcentaje, de los días de anticipación y del largo del nombre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90 paso 4; D-149, D-153, D-743</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de alta del descuento por expiración).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot;, sin descuento por expiración.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con los datos válidos y porcentaje 1.</td></tr><tr><td>2</td><td>Lo mismo, con porcentaje 99.</td></tr><tr><td>3</td><td>Lo mismo, con 2 días de anticipación.</td></tr><tr><td>4</td><td>Lo mismo, con un nombre de 50 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se crea el descuento y la respuesta recarga la pantalla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-430 — &quot;Cancelar&quot; no crea el descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-430)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cancelar&quot; no crea el descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cancelar (con el botón o la cruz de la ventana) no cree el descuento ni lo anuncie, recargue la pantalla del inventario e informe que no se creó.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90 secuencia alternativa 3; CU-119; D-222, D-224</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de alta del descuento por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot;, sin descuento por expiración.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Cancelar&quot; con nombre &quot;Vencimiento latex&quot;, porcentaje 25 y 10 días de anticipación.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no se crea ningún descuento ni se anuncia nada; la respuesta recarga la pantalla. Paso 2: aparece No se creó el descuento por expiración de &quot;Latex interior 4 L&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-431 — Después del paquete se pide el del fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-431)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Después del paquete se pide el del fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al terminar la ventana de un empaquetado con fraccionado (confirmada o cancelada), la respuesta lleve a la ventana del fraccionado, y que al terminar la del fraccionado se recargue la pantalla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90 paso 1; CU-04; D-216, D-223, D-224, D-743</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de alta del descuento por expiración).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable y fraccionable CEM001 &quot;Bolsa de cemento 25 kg&quot; con su fraccionado CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot;, sin descuentos por expiración. CEM001 tiene 12 bolsas en stock.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de CEM001 con nombre &quot;Vto cemento&quot;; después &quot;Confirmar&quot; de CEM001F con nombre &quot;Vto cemento suelto&quot;; pedir la pantalla del inventario.</td></tr><tr><td>2</td><td>Enviar &quot;Cancelar&quot; en las dos ventanas; pedir la pantalla del inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Caso 1: la respuesta de CEM001 lleva a la ventana de CEM001F, y la de CEM001F recarga la pantalla; los dos productos tienen su descuento y aparecen los dos mensajes de éxito. Caso 2: la respuesta de CEM001 lleva a la ventana de CEM001F y la de CEM001F recarga la pantalla; no se crea ninguno y aparecen los dos avisos de que no se creó, con el nombre de cada producto.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-432 — Fraccionado que ya tiene descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-432)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fraccionado que ya tiene descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el fraccionado ya tiene un descuento por expiración, al terminar la ventana del paquete no se pida el del fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-223, D-743</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de alta del descuento por expiración).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable y fraccionable CEM001 &quot;Bolsa de cemento 25 kg&quot; con su fraccionado CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot;. CEM001 tiene 12 bolsas en stock. CEM001F ya tiene el descuento por expiración &quot;Vto cemento suelto&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de CEM001 con nombre &quot;Vto cemento&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">CEM001 tiene su descuento y la respuesta recarga la pantalla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-433 — Producto que no admite el alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-433)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Producto que no admite el alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el producto no existe, está dado de baja, no es expirable o ya tiene un descuento por expiración, la ventana, &quot;Confirmar&quot; y &quot;Cancelar&quot; lo informen sin crear nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-102 (precondición); D-154, D-225</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de alta del descuento por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot;, sin descuento por expiración. Existe el empaquetado no expirable TOR002.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana, &quot;Confirmar&quot; y &quot;Cancelar&quot; de un producto inexistente.</td></tr><tr><td>2</td><td>Lo mismo, con LAT004 dado de baja.</td></tr><tr><td>3</td><td>Lo mismo, con TOR002.</td></tr><tr><td>4</td><td>Lo mismo, con LAT004, que ya tiene el descuento &quot;Vencimiento anterior&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Casos 1 y 2: se informa que el producto no existe. Caso 3: que no es expirable. Caso 4: que ya tiene un descuento por expiración. No se crea &quot;Vencimiento latex&quot; ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-434 — Falla inesperada al registrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-434)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al registrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, ante una falla inesperada, no se cree el descuento, se anuncie la falla, se informe que no se pudo crear y el pedido siga como al cancelar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-223, D-224</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de alta del descuento por expiración). Hay un oyente de prueba en el anuncio de operaciones. La base de datos falla al guardar el descuento (&quot;conexión perdida&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot;, sin descuento por expiración. Existe el empaquetado expirable y fraccionable CEM001 &quot;Bolsa de cemento 25 kg&quot; con su fraccionado CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot;, sin descuentos por expiración.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de LAT004 con nombre &quot;Vencimiento latex&quot;, porcentaje 25 y 10 días de anticipación; pedir la pantalla del inventario.</td></tr><tr><td>2</td><td>Lo mismo, con CEM001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se crea ningún descuento; se anuncia &quot;Alta de descuento por expiración&quot;, detalle &quot;Vencimiento latex&quot;, éxito no, error &quot;conexión perdida&quot;. Caso 1: la respuesta recarga la pantalla. Caso 2: lleva a la ventana de CEM001F. En los dos aparece No se pudo crear el descuento por expiración de &quot;X&quot;, con el nombre del producto.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-435 — Integración: creado el descuento, no se piden los lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-435)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Integración: creado el descuento, no se piden los lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Prueba completa, sin simuladores. Verifica que, en el alta automática, creado el descuento de un producto con unidades sin cargar no se abra la carga de sus lotes (se cargan antes, en el alta del producto), tenga o no el usuario el permiso de cargar lotes, y el pedido siga al fraccionado o a la recarga. Incluye el antiguo CP-481.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90 paso 5 y postcondición; D-76, D-223, D-224, D-253, D-743</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de alta del descuento por expiración y de cargar lotes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen LAT004 &quot;Latex interior 4 L&quot; (30 unidades en stock, sin lotes) y CEM001 &quot;Bolsa de cemento 25 kg&quot; (12 bolsas, sin lotes) con su fraccionado CEM001F, sin descuentos por expiración.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de LAT004 con nombre &quot;Vencimiento latex&quot;, porcentaje 25 y 10 días de anticipación.</td></tr><tr><td>2</td><td>Lo mismo, con CEM001.</td></tr><tr><td>3</td><td>Con los productos otra vez sin descuento, repetir los pasos 1 y 2 con un empleado sin el permiso de cargar lotes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En todos los casos se crea el descuento y los productos siguen sin lotes. LAT004: la respuesta recarga la pantalla. CEM001: lleva a la ventana del alta del descuento de CEM001F.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 15. Alta manual del descuento por expiración

#### CP-436 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-436)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin una sesión iniciada, abrir la ventana o confirmarla lleve al inicio de sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-119 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana del alta manual.</td></tr><tr><td>2</td><td>Enviar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se redirige al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-437 — Botón de alta según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-437)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón de alta según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón &quot;Agregar desc.&quot; de la pestaña por expiración aparezca solo con el permiso de alta del descuento por expiración.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-119 paso 1; RF-20; RF-21; D-220, D-229</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de alta del descuento por expiración).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pestaña por expiración de la pantalla de descuentos.</td></tr><tr><td>2</td><td>Lo mismo, con un empleado sin el permiso de alta del descuento por expiración.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Caso 1: está el botón que abre la ventana. Caso 2: no está.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-438 — Sin el permiso de alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-438)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso (por ejemplo, escribiendo la dirección), la ventana y &quot;Confirmar&quot; informen que no tiene acceso, sin mostrar productos ni crear nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-119 (precondición); RF-20; RF-21; D-220, D-229</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado sin el permiso de alta del descuento por expiración. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30), sin descuento por expiración.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana del alta manual.</td></tr><tr><td>2</td><td>Enviar &quot;Confirmar&quot; con LAT004, nombre &quot;Vencimiento latex&quot;, porcentaje 25 y 10 días de anticipación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se informa que no tiene acceso y no aparece &quot;Latex interior 4 L&quot;. No se crea ningún descuento ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-439 — La ventana ofrece solo los productos admitidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-439)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana ofrece solo los productos admitidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el desplegable ofrezca, ordenados por nombre y con su código, los productos activos y expirables (empaquetados y fraccionados) que no tienen un descuento por expiración sin dar de baja, y que los datos del descuento empiecen vacíos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-119 pasos 2-3; CO-134 y su DSD; D-164, D-228, D-229</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de alta del descuento por expiración).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen: CEM001 &quot;Bolsa de cemento 25 kg&quot; y su fraccionado CEM001F, expirables y sin descuento; ACE001 &quot;Aceite de lino 1 L&quot;, expirable, con su descuento por expiración dado de baja; LAT004, con el descuento por expiración &quot;Vencimiento anterior&quot;; TOR002, no expirable; YES001, expirable y dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana del alta manual.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El desplegable ofrece, en este orden: Aceite de lino 1 L (ACE001), Bolsa de cemento 25 kg (CEM001) y Bolsa de cemento 25 kg - a granel (CEM001F); no aparecen LAT004, TOR002 ni YES001. El formulario tiene el producto, el nombre, el porcentaje y los días de anticipación, todos vacíos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-440 — Sin productos admitidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-440)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin productos admitidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si no hay productos a los que asociar un descuento, la ventana lo informe sin formulario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-119 (precondición); CO-134 (precondición); D-230</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de alta del descuento por expiración).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">LAT004 ya tiene su descuento por expiración; existe TOR002, no expirable.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana del alta manual.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa No hay productos expirables sin descuento por expiración, sin formulario para confirmar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-441 — &quot;Confirmar&quot; registra el descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-441)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Confirmar&quot; registra el descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al confirmar, se registre el descuento por expiración asociado al producto elegido, inactivo y sin lotes, se anuncie la operación, la respuesta lleve a la carga de sus lotes (tiene stock) y el mensaje de éxito aparezca arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-119 pasos 4-6 y postcondición; CO-135 y su DSD; RNF-10; D-155, D-231, D-252</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de alta del descuento por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30), sin descuento por expiración.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con LAT004, nombre &quot;Vencimiento latex&quot;, porcentaje 25 y 10 días de anticipación.</td></tr><tr><td>2</td><td>Pedir la pestaña por expiración (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: LAT004 tiene el descuento &quot;Vencimiento latex&quot;, 25 %, 10 días, Inactivo y sin lotes; se anuncia &quot;Alta de descuento por expiración&quot;, detalle &quot;Vencimiento latex&quot;, éxito sí; la respuesta lleva a la carga automática de los lotes de LAT004. Paso 2: arriba de la lista aparece Descuento por expiración &quot;Vencimiento latex&quot; creado con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-442 — Un producto con su descuento dado de baja admite otro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-442)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto con su descuento dado de baja admite otro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un descuento por expiración dado de baja no cuente: el producto se ofrece y se le puede crear uno nuevo, que queda como su único descuento sin dar de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-119 paso 2; CO-134; D-164, D-228, D-252</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de alta del descuento por expiración).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe LAT004, con el descuento por expiración &quot;Vencimiento anterior&quot; dado de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana del alta manual.</td></tr><tr><td>2</td><td>Enviar &quot;Confirmar&quot; con LAT004, nombre &quot;Vencimiento latex&quot;, porcentaje 25 y 10 días de anticipación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el desplegable ofrece Latex interior 4 L (LAT004). Paso 2: se crea el descuento y la respuesta lleva a la carga de sus lotes (tiene stock); el único descuento de LAT004 sin dar de baja es &quot;Vencimiento latex&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-443 — Un dato inválido se informa en su campo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-443)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un dato inválido se informa en su campo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada dato vacío o inválido, incluido no haber elegido un producto, se informe en su campo, con la ventana abierta, sin crear el descuento.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-119 paso 5, excepciones 5a y 5b; DSD CO-135; D-149, D-153, D-232</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de alta del descuento por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30), sin descuento por expiración.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con los datos válidos, dejando vacío uno por vez: producto, nombre, porcentaje, días.</td></tr><tr><td>2</td><td>Lo mismo, con nombre de 51 caracteres.</td></tr><tr><td>3</td><td>Lo mismo, con porcentaje 0; 100; 12,5; &quot;abc&quot;.</td></tr><tr><td>4</td><td>Lo mismo, con días de anticipación 1; 2,5; &quot;abc&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada envío informa el error solo en el dato inválido (producto, con Debe seleccionar un producto; nombre ×2; porcentaje ×5; días ×4) y la ventana sigue abierta. No se crea ningún descuento ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-444 — Valores límite válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-444)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Valores límite válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se acepten los extremos válidos del porcentaje, de los días de anticipación y del largo del nombre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-119 paso 5; D-149, D-153, D-252</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de alta del descuento por expiración).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30), sin descuento por expiración.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con los datos válidos y porcentaje 1.</td></tr><tr><td>2</td><td>Lo mismo, con porcentaje 99.</td></tr><tr><td>3</td><td>Lo mismo, con 2 días de anticipación.</td></tr><tr><td>4</td><td>Lo mismo, con un nombre de 50 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se crea el descuento y la respuesta lleva a la carga de sus lotes (LAT004 tiene stock).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-445 — Al confirmar, el producto ya no se admite

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-445)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar, el producto ya no se admite</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el producto enviado no existe o ya no se admite (por ejemplo, otro usuario le creó un descuento o lo dio de baja mientras tanto), se informe en el campo del producto sin crear nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-135 (precondición); D-154, D-164, D-232</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de alta del descuento por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen: CEM001 &quot;Bolsa de cemento 25 kg&quot; y su fraccionado CEM001F, expirables y sin descuento; ACE001 &quot;Aceite de lino 1 L&quot;, expirable, con su descuento por expiración dado de baja; LAT004, con el descuento por expiración &quot;Vencimiento anterior&quot;; TOR002, no expirable; YES001, expirable y dado de baja.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con un producto inexistente.</td></tr><tr><td>2</td><td>Lo mismo, con LAT004.</td></tr><tr><td>3</td><td>Lo mismo, con TOR002.</td></tr><tr><td>4</td><td>Lo mismo, con YES001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada envío informa el error en el producto, con la ventana abierta. No se crea ningún descuento ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-446 — Falla inesperada al registrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-446)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al registrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, ante una falla inesperada, no se cree el descuento, se anuncie la falla, se recargue la pantalla y se informe que no se pudo crear.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-231</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de alta del descuento por expiración). Hay un oyente de prueba en el anuncio de operaciones. La base de datos falla al guardar el descuento (&quot;conexión perdida&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30), sin descuento por expiración.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con LAT004, nombre &quot;Vencimiento latex&quot;, porcentaje 25 y 10 días de anticipación.</td></tr><tr><td>2</td><td>Pedir la pestaña por expiración (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no se crea ningún descuento; se anuncia &quot;Alta de descuento por expiración&quot;, detalle &quot;Vencimiento latex&quot;, éxito no, error &quot;conexión perdida&quot;; la respuesta recarga la pantalla. Paso 2: arriba de la lista se informa que no se pudo crear el descuento por expiración.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-447 — Integración: con stock se abre la carga de lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-447)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Integración: con stock se abre la carga de lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Prueba completa, sin simuladores. Verifica que, si el producto tiene unidades en stock, al crear su descuento se abra la carga de sus lotes y, cargados, se recargue la pantalla, sin seguir con el fraccionado. Activa desde el paso 11c-1.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-119 postcondición; CU-91 precondición y paso 1; D-224, D-231, D-250, D-252</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos , de alta del descuento por expiración y de cargar lotes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30), sin descuento por expiración. Existe además CEM001 (12 bolsas) con su fraccionado CEM001F, sin descuentos.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con LAT004, nombre &quot;Vencimiento latex&quot;, porcentaje 25 y 10 días de anticipación; pedir la ventana a la que lleva la respuesta; cargar las 30 unidades en un lote y confirmar; pedir la pestaña por expiración.</td></tr><tr><td>2</td><td>Lo mismo, con CEM001 (12 bolsas).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso, se crea el descuento y la respuesta lleva a la carga automática de sus lotes, que dice Cargue las N unidades restantes para continuar (30 y 12); al confirmar los lotes, la respuesta recarga la pantalla (con CEM001 no se pide el descuento de CEM001F), y aparecen el mensaje de éxito del descuento y el de los lotes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 16. Ver y modificar los lotes

#### CP-454 — &quot;Ver (N)&quot; y el aviso de unidades por cargar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-454)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Ver (N)&quot; y el aviso de unidades por cargar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el botón de los lotes de la pestaña por expiración y el aviso de unidades por cargar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-97 paso 1; RNF-05; RNF-07; D-159, D-184, D-236, D-736</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de cargar lotes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con un lote de 30 y stock 50, pedir la pestaña por expiración.</td></tr><tr><td>2</td><td>Con lotes de 20 y 10 y stock 30, lo mismo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Caso 1: la fila tiene el botón &quot;Ver (1)&quot;, que abre la ventana de los lotes de LAT004 en inventario, y el aviso Faltan cargar 20 unidades. Caso 2: &quot;Ver (2)&quot; y ningún aviso.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 17. Carga automática de los lotes

#### CP-482 — Alta manual sin el permiso de cargar lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-482)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta manual sin el permiso de cargar lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el usuario no tiene el permiso de cargar lotes, al crear el descuento de un producto con stock desde la pantalla de descuentos no se abra la carga y se recargue la pantalla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-231, D-253</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado con los permisos de ver los descuentos y de alta del descuento por expiración, pero sin el de cargar lotes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe LAT004 (stock 30), sin descuento por expiración.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En el alta manual, enviar &quot;Confirmar&quot; con LAT004, nombre &quot;Vencimiento latex&quot;, porcentaje 25 y 10 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se crea el descuento y la respuesta recarga la pantalla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 18. Propuesta de lotes al fraccionar

Los casos de esta sección pasaron al documento de pantallas de inventario, sección 26, con el mismo número (D-739).

### 19. Modificación de descuento por expiración

#### CP-495 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-495)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin una sesión iniciada, cada pedido de la modificación lleve al inicio de sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de modificación de &quot;Vencimiento latex&quot;.</td></tr><tr><td>2</td><td>Enviar &quot;Guardar&quot;.</td></tr><tr><td>3</td><td>Enviar &quot;Cancelar&quot;.</td></tr><tr><td>4</td><td>Enviar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se redirige al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-496 — Botón de modificar según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-496)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón de modificar según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón de modificar de la pestaña por expiración aparezca solo con el permiso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92 paso 1; RF-20; RF-21; D-265</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar los descuentos por expiración).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pestaña por expiración.</td></tr><tr><td>2</td><td>Lo mismo, con un empleado sin el permiso de modificar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Caso 1: la fila de &quot;Vencimiento latex&quot; tiene el botón que abre la modificación. Caso 2: no lo tiene.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-497 — Sin el permiso de modificar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-497)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de modificar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso (por ejemplo, escribiendo la dirección), cada pedido informe que no tiene acceso, sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92 (precondición); RF-20; RF-21; D-265</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado sin el permiso de modificar los descuentos por expiración. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario.</td></tr><tr><td>2</td><td>Enviar &quot;Guardar&quot; con nombre &quot;Vencimiento latex 2027&quot;, porcentaje 30 y 12 días de anticipación.</td></tr><tr><td>3</td><td>Enviar &quot;Cancelar&quot;.</td></tr><tr><td>4</td><td>Enviar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se informa que no tiene acceso. El descuento no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-498 — Formulario con sus datos actuales

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-498)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Formulario con sus datos actuales</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el formulario ofrezca el nombre, el porcentaje y los días de anticipación con sus valores actuales, y muestre el producto como información.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92 paso 2; CO-107 y su DSD; D-263</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar los descuentos por expiración).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de modificación de &quot;Vencimiento latex&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El formulario tiene solo el nombre (Vencimiento latex), el porcentaje (25) y los días de anticipación (10); muestra Latex interior 4 L y LAT004.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-499 — Descuento que no se puede modificar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-499)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descuento que no se puede modificar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el descuento no existe, está dado de baja o es por plazo, el formulario, &quot;Guardar&quot; y &quot;Confirmar&quot; informen que no existe, sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">DSD CO-107; CO-108 (precondición); D-167, D-266</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar los descuentos por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes. Existe el descuento por plazo &quot;Verano&quot; (20 %).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario, &quot;Guardar&quot; y &quot;Confirmar&quot; de un descuento inexistente.</td></tr><tr><td>2</td><td>Lo mismo, con &quot;Vencimiento latex&quot; dado de baja.</td></tr><tr><td>3</td><td>Lo mismo, con &quot;Verano&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada pedido se informa que el descuento no existe. Ningún descuento cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-500 — &quot;Guardar&quot; pide la confirmación sin modificar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-500)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Guardar&quot; pide la confirmación sin modificar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Guardar&quot;, con datos válidos, pida la confirmación nombrando el descuento, sin modificarlo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92 paso 3; D-262</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar los descuentos por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; con nombre &quot;Vencimiento latex 2027&quot;, porcentaje 30 y 12 días de anticipación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se pregunta si está seguro de modificar &quot;Vencimiento latex&quot;. El descuento no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-501 — &quot;Cancelar&quot; vuelve al formulario con los cambios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-501)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cancelar&quot; vuelve al formulario con los cambios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Cancelar&quot; en la confirmación vuelva al formulario con los datos ingresados, sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92 secuencia alternativa 3; D-262</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar los descuentos por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Cancelar&quot; con nombre &quot;Vencimiento latex 2027&quot;, porcentaje 30 y 12 días de anticipación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El formulario muestra Vencimiento latex 2027, 30 y 12, sin la confirmación. El descuento no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-502 — &quot;Confirmar&quot; modifica el descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-502)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Confirmar&quot; modifica el descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Confirmar&quot; modifique el nombre, el porcentaje y los días de anticipación, sin cambiar el producto, los lotes ni (si no corresponde) el estado; que anuncie la operación y que, al recargar, muestre el mensaje de éxito arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92 pasos 4-6 y postcondición; CO-108 y su DSD; RNF-10; D-262, D-263, D-264, D-267</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar los descuentos por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes. Tiene un lote de 30 que vence en 60 días. Existe además el empaquetado TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con nombre &quot;Vencimiento latex 2027&quot;, porcentaje 30 y 12 días de anticipación y, además, el producto TOR001.</td></tr><tr><td>2</td><td>Pedir la pestaña por expiración.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta recarga la pantalla; el descuento queda Vencimiento latex 2027, 30 %, 12 días, sigue asociado a LAT004, con su lote, e Inactivo; se anuncia &quot;Modificación de descuento por expiración&quot;, detalle &quot;Vencimiento latex 2027&quot;, éxito sí. Paso 2: arriba de la lista aparece Descuento &quot;Vencimiento latex 2027&quot; modificado con éxito, sin aviso de cambio de estado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-503 — Si cambia el estado se avisa

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-503)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si cambia el estado se avisa</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la nueva anticipación hace que el descuento empiece o deje de aplicarse, el estado cambie y el mensaje lo diga.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92 secuencia alternativa 5; CO-108 (postcondición); D-155, D-201, D-264</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar los descuentos por expiración).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con un lote que vence en 15 días (Inactivo), enviar &quot;Confirmar&quot; con 20 días de anticipación; pedir la pestaña.</td></tr><tr><td>2</td><td>Con un lote que vence en 5 días (Activo), enviar &quot;Confirmar&quot; con 3 días de anticipación; pedir la pestaña.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Caso 1: el descuento queda Activo y el mensaje agrega Comenzará a aplicarse inmediatamente. Caso 2: queda Inactivo y el mensaje agrega Dejará de aplicarse.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-504 — Un dato inválido se informa en su campo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-504)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un dato inválido se informa en su campo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada dato vacío o inválido se informe en su campo, sin la confirmación y sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92 paso 4, excepción 4; DSD CO-108; D-149, D-153, D-263</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar los descuentos por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; con los datos nuevos, dejando vacío uno por vez: nombre, porcentaje, días.</td></tr><tr><td>2</td><td>Lo mismo, con nombre de 51 caracteres.</td></tr><tr><td>3</td><td>Lo mismo, con porcentaje 0; 100; 2,5; &quot;abc&quot;.</td></tr><tr><td>4</td><td>Lo mismo, con días de anticipación 1; 2,5; &quot;abc&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada envío informa el error solo en el dato inválido (nombre ×2, porcentaje ×5, días ×4), sin la confirmación. El descuento no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-505 — Valores límite válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-505)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Valores límite válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se acepten los extremos válidos del porcentaje, de los días de anticipación y del largo del nombre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92 paso 4; D-149, D-153</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar los descuentos por expiración).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; y &quot;Confirmar&quot; con los datos nuevos y porcentaje 1.</td></tr><tr><td>2</td><td>Lo mismo, con porcentaje 99.</td></tr><tr><td>3</td><td>Lo mismo, con 2 días de anticipación.</td></tr><tr><td>4</td><td>Lo mismo, con un nombre de 50 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se pide la confirmación y el descuento queda modificado con esos valores.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-506 — Falla inesperada al modificar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-506)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al modificar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, ante una falla inesperada, el descuento no cambie, se anuncie la falla y, al recargar, se informe que no se pudo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-267</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar los descuentos por expiración). Hay un oyente de prueba en el anuncio de operaciones. La base de datos falla al guardar el descuento (&quot;conexión perdida&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con nombre &quot;Vencimiento latex 2027&quot;, porcentaje 30 y 12 días de anticipación.</td></tr><tr><td>2</td><td>Pedir la pestaña por expiración.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta recarga la pantalla; el descuento no cambia; se anuncia &quot;Modificación de descuento por expiración&quot;, detalle &quot;Vencimiento latex 2027&quot;, éxito no, error &quot;conexión perdida&quot;. Paso 2: arriba de la lista se informa que no se pudo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 20. Baja de descuento por expiración

#### CP-511 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-511)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin una sesión iniciada, pedir y confirmar la baja lleve al inicio de sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-93 secuencia alternativa 1</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días), con lotes de 10 (vence en 5 días: está Activo) y 20 (en 60).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de &quot;Vencimiento latex&quot;.</td></tr><tr><td>2</td><td>Confirmarla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se redirige al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-512 — Botón de baja según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-512)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón de baja según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón de baja de la pestaña por expiración aparezca solo con el permiso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-93 secuencia alternativa 1; RF-20; RF-21; D-271</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de baja los descuentos por expiración).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días), con lotes de 10 (vence en 5 días: está Activo) y 20 (en 60).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pestaña por expiración.</td></tr><tr><td>2</td><td>Lo mismo, con un empleado sin el permiso de dar de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Caso 1: la fila de &quot;Vencimiento latex&quot; tiene el botón que pide la baja. Caso 2: no lo tiene.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-513 — Sin el permiso de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-513)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso (por ejemplo, escribiendo la dirección), pedir y confirmar la baja informen que no tiene acceso, sin dar de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-93; RF-20; RF-21; D-271</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado sin el permiso de dar de baja los descuentos por expiración. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días), con lotes de 10 (vence en 5 días: está Activo) y 20 (en 60).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja.</td></tr><tr><td>2</td><td>Confirmarla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se informa que no tiene acceso. El descuento no se da de baja y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-514 — Pedir la baja muestra la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-514)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Pedir la baja muestra la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que pedir la baja muestre la confirmación con el nombre del descuento y el producto al que deja de aplicarse, sin decir &quot;eliminar&quot;, sin mencionar el historial ni advertir sobre los lotes, y sin dar de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-93 secuencia alternativa 1; D-207, D-270</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de baja los descuentos por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días), con lotes de 10 (vence en 5 días: está Activo) y 20 (en 60).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de &quot;Vencimiento latex&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se pregunta si está seguro de que quiere dar de baja el descuento &quot;Vencimiento latex&quot; y se informa que dejará de aplicarse a &quot;Latex interior 4 L&quot;. No aparecen &quot;eliminar&quot;, el historial ni los lotes; está el botón &quot;Confirmar&quot;. El descuento no se da de baja y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-515 — &quot;Confirmar&quot; da de baja el descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-515)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Confirmar&quot; da de baja el descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Confirmar&quot; dé de baja el descuento (baja lógica, con sus lotes), sin cambiar el stock, anuncie la operación y, al recargar, muestre el mensaje y ya no lo liste.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-93 pasos 2-3 y postcondición; RNF-05; RNF-10; D-150, D-163, D-269, D-270, D-272</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de baja los descuentos por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días), con lotes de 10 (vence en 5 días: está Activo) y 20 (en 60).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la baja de &quot;Vencimiento latex&quot;.</td></tr><tr><td>2</td><td>Pedir la pestaña por expiración.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta recarga la pantalla; el descuento queda dado de baja con sus dos lotes; el stock de LAT004 sigue en 30; se anuncia &quot;Baja de descuento por expiración&quot;, detalle &quot;Vencimiento latex&quot;, éxito sí. Paso 2: arriba de la lista aparece Descuento &quot;Vencimiento latex&quot; dado de baja con éxito, y el descuento ya no está en la lista.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-516 — Un descuento inactivo también se da de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-516)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un descuento inactivo también se da de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un descuento inactivo (sin lotes) también se pueda dar de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-93; D-270</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de baja los descuentos por expiración).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe LAT004 con su descuento &quot;Vencimiento latex&quot;, sin lotes (Inactivo).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El descuento queda dado de baja.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-517 — Descuento que no se puede dar de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-517)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descuento que no se puede dar de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el descuento no existe, ya está dado de baja o es por plazo, pedir y confirmar la baja informen que no existe, sin cambiar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-93; D-167, D-273</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de baja los descuentos por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días), con lotes de 10 (vence en 5 días: está Activo) y 20 (en 60). Existe el descuento por plazo &quot;Verano&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir y confirmar la baja de un descuento inexistente.</td></tr><tr><td>2</td><td>Lo mismo, con &quot;Vencimiento latex&quot; ya dado de baja.</td></tr><tr><td>3</td><td>Lo mismo, con &quot;Verano&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada pedido se informa que el descuento no existe. &quot;Verano&quot; no se da de baja y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-518 — Falla inesperada al dar de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-518)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al dar de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, ante una falla inesperada, el descuento no se dé de baja, se anuncie la falla y, al recargar, se informe que no se pudo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-272</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de baja los descuentos por expiración). Hay un oyente de prueba en el anuncio de operaciones. La base de datos falla al guardar el descuento (&quot;conexión perdida&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días), con lotes de 10 (vence en 5 días: está Activo) y 20 (en 60).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la baja.</td></tr><tr><td>2</td><td>Pedir la pestaña por expiración.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta recarga la pantalla; el descuento no se da de baja; se anuncia &quot;Baja de descuento por expiración&quot;, detalle &quot;Vencimiento latex&quot;, éxito no, error &quot;conexión perdida&quot;. Paso 2: arriba de la lista se informa que no se pudo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-519 — Después de la baja el producto conserva sus lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-519)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Después de la baja el producto conserva sus lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica, de punta a punta, que después de la baja el producto se ofrezca en el alta manual y que su descuento nuevo empiece sin lotes, con todas las unidades por cargar, mientras los lotes del dado de baja quedan como estaban.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-93; CU-119; CU-91; RNF-05; D-228, D-252, D-269, D-713, D-725</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos , de alta, de cargar lotes y de dar de baja los descuentos por expiración).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días), con lotes de 10 (vence en 5 días: está Activo) y 20 (en 60).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la baja de &quot;Vencimiento latex&quot;.</td></tr><tr><td>2</td><td>Pedir el alta manual.</td></tr><tr><td>3</td><td>Confirmar el alta de &quot;Vencimiento latex nuevo&quot; (15 %, 7 días) para LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: el desplegable ofrece Latex interior 4 L (LAT004). Paso 3: el descuento nuevo usa los lotes que LAT004 conserva (D-713, D-725): queda &quot;Activo&quot; (el lote de 10 vence en 5 días), no hay unidades por cargar y la respuesta recarga la pantalla, sin abrir la carga. Los lotes siguen como estaban (10 y 20) y el stock de LAT004 sigue en 30.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 21. Datos enviados controlados con formularios

#### CP-810 — &quot;Cancelar&quot; del alta por plazo valida los datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-810)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cancelar&quot; del alta por plazo valida los datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Cancelar&quot; de la confirmación del alta vuelva al formulario con los datos validados y que, si llegan alterados, muestre el error en el dato, sin la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 paso 4; D-191, D-413, D-416</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados activos TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. Datos del alta: nombre &quot;Verano&quot;, porcentaje 20, inicio &quot;01/01&quot;, finalización &quot;31/03&quot;. Productos: TOR001 y TOR002.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Cancelar&quot; con los datos del alta, la fecha de inicio escrita &quot;1/1&quot; y los productos TOR002, TOR001 y TOR002 (repetido).</td></tr><tr><td>2</td><td>Enviar &quot;Cancelar&quot; con los datos del alta, cambiando uno por vez: porcentaje &quot;abc&quot;; fecha de finalización &quot;31/13&quot;; los productos TOR001 y uno que no existe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el formulario muestra &quot;Verano&quot;, 20, &quot;01/01&quot; y &quot;31/03&quot;, y la lista con TOR002 y TOR001 (en ese orden, sin repetir), sin errores ni la confirmación. Paso 2: cada caso muestra el formulario con el error en ese dato (el porcentaje, la fecha de finalización o los productos) y la lista con los productos que existen, sin la confirmación. No se registra ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-811 — &quot;Cancelar&quot; de la modificación por plazo valida los datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-811)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cancelar&quot; de la modificación por plazo valida los datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Cancelar&quot; de la confirmación de la modificación vuelva al formulario con los datos validados y que, si llegan alterados, muestre el error en el dato.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-88 secuencia alternativa 3; D-196, D-413, D-416</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar descuentos por plazo). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001. Datos nuevos: nombre &quot;Verano 2027&quot;, porcentaje 25.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Cancelar&quot; con el nombre &quot; Verano 2027 &quot; (con espacios en los extremos) y el porcentaje &quot;025&quot;.</td></tr><tr><td>2</td><td>Enviar &quot;Cancelar&quot; con el porcentaje 100; con el nombre vacío.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el formulario muestra &quot;Verano 2027&quot; y 25, sin errores ni la confirmación. Paso 2: cada caso muestra el formulario con el error en ese dato, sin la confirmación. El descuento no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-812 — &quot;Cancelar&quot; de la modificación por expiración valida los datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-812)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cancelar&quot; de la modificación por expiración valida los datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Cancelar&quot; de la confirmación de la modificación vuelva al formulario con los datos validados y que, si llegan alterados, muestre el error en el dato.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92 secuencia alternativa 3; D-262, D-413, D-416</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar los descuentos por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes. Datos nuevos: nombre &quot;Vencimiento latex 2027&quot;, porcentaje 30 y 12 días de anticipación.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Cancelar&quot; con el nombre &quot; Vencimiento latex 2027 &quot; (con espacios en los extremos), el porcentaje &quot;030&quot; y 12 días de anticipación.</td></tr><tr><td>2</td><td>Enviar &quot;Cancelar&quot; con los datos nuevos y 1 día de anticipación; con el porcentaje &quot;abc&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el formulario muestra &quot;Vencimiento latex 2027&quot;, 30 y 12, sin errores ni la confirmación. Paso 2: cada caso muestra el formulario con el error en ese dato, sin la confirmación. El descuento no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-813 — La confirmación del alta por plazo lleva los datos validados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-813)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación del alta por plazo lleva los datos validados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los datos que viajan ocultos hasta &quot;Confirmar&quot; sean los que validó el formulario, no los enviados: sin espacios de más, las fechas como DD/MM, los productos sin repetir y en el orden de la lista, y sin datos que el formulario no tiene.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 paso 4; D-191, D-413, D-416</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados activos TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. Datos del alta: nombre &quot;Verano&quot;, porcentaje 20, inicio &quot;01/01&quot;, finalización &quot;31/03&quot;. Productos: TOR001 y TOR002.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; con el nombre &quot;  Verano  &quot;, el porcentaje &quot;020&quot;, el inicio &quot;1/1&quot;, la finalización &quot;31/3&quot;, los productos TOR002, TOR001 y TOR002 (repetido) y, además, el dato &quot;baja&quot; con el valor 1.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra la confirmación. Sus datos ocultos son: nombre &quot;Verano&quot;, porcentaje 20, inicio &quot;01/01&quot;, finalización &quot;31/03&quot; y los productos TOR002 y TOR001, una vez cada uno y en ese orden; no hay ningún dato &quot;baja&quot;. No se registra ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-814 — La confirmación de las modificaciones lleva los datos validados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-814)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación de las modificaciones lleva los datos validados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los datos que viajan ocultos hasta &quot;Confirmar&quot; en la modificación de un descuento por plazo y en la de uno por expiración sean los que validó el formulario, no los enviados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-88 paso 4; CU-92 paso 4; D-196, D-262, D-413, D-416</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificar descuentos por plazo y por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre el empaquetado TOR001. Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; de la modificación de &quot;Verano&quot; con el nombre &quot; Verano 2027 &quot; y el porcentaje &quot;025&quot;.</td></tr><tr><td>2</td><td>Enviar &quot;Guardar&quot; de la modificación de &quot;Vencimiento latex&quot; con el nombre &quot; Vencimiento latex 2027 &quot;, el porcentaje &quot;030&quot; y los días de anticipación &quot;012&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la confirmación lleva ocultos el nombre &quot;Verano 2027&quot; y el porcentaje 25. Paso 2: lleva ocultos el nombre &quot;Vencimiento latex 2027&quot;, el porcentaje 30 y 12 días. Los descuentos no cambian y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-815 — Agregar un producto con la lista alterada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-815)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Agregar un producto con la lista alterada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al agregar un producto a la lista del alta, se descarten de la lista recibida los productos que no existen o que no son válidos, sin repetir los que llegan dos veces.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 paso 4; CO-96; D-193, D-413, D-415</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados activos TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Seleccionar TOR002, enviando como lista del alta TOR001, el valor &quot;abc&quot;, el identificador 999999 (que no existe) y TOR001 otra vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La lista queda con TOR001 y TOR002, en ese orden, sin ningún error.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-816 — Filtros con datos alterados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-816)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtros con datos alterados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un filtro de la lista que no se puede validar tome su valor por defecto, sin error y conservando los demás, y que los enlaces de las páginas no lleven lo recibido tal cual.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-94 pasos 2-5; CU-95 pasos 1-3; D-185, D-186, D-187, D-413, D-414</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver los descuentos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">En los pasos 1 a 3: descuentos por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo, TOR001), &quot;Invierno&quot; (10 %, del 01/06 al 31/08, inactivo, TOR001 y TOR002) y &quot;Liquidación&quot; (dado de baja); descuentos por expiración &quot;Vencimiento latex&quot; (25 %, 10 días, LAT004 &quot;Latex interior 4 L&quot;, activo, con dos lotes, uno vence en 5 días), &quot;Vto cemento suelto&quot; (40 %, 5 días, CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot;, inactivo, sin lotes) y &quot;Vto cemento&quot; (CEM001, dado de baja). En el paso 4: 16 descuentos por plazo activos (&quot;Plazo 01&quot; a &quot;Plazo 16&quot;).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pestaña por expiración con la búsqueda &quot;lat&quot; + carácter nulo + &quot;ex&quot;.</td></tr><tr><td>2</td><td>Pedir la pestaña por plazo con el estado &quot;Act&quot; + carácter nulo + &quot;ivo&quot;.</td></tr><tr><td>3</td><td>Pedir la pestaña &quot;expir&quot; + carácter nulo + &quot;acion&quot; con el estado &quot;Activo&quot;.</td></tr><tr><td>4</td><td>Pedir la pestaña por plazo con el estado &quot;activos&quot; (desconocido).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Ninguno da error. Paso 1: la búsqueda no restringe: &quot;Vencimiento latex&quot; y &quot;Vto cemento suelto&quot;. Paso 2: el estado no restringe: &quot;Verano&quot; e &quot;Invierno&quot;. Paso 3: la pestaña por plazo, filtrada por el estado: &quot;Verano&quot;. Paso 4: se muestran 15 descuentos y hay un enlace a la página 2, que no lleva el estado &quot;activos&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 22. Descuentos aplicados en reservas pendientes (paso 10b de ventas)

#### CP-962 — La baja y la desactivación informan la reserva pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-962)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La baja y la desactivación informan la reserva pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pantalla informe por qué no se puede dar de baja o desactivar un descuento aplicado en una reserva pendiente, sin mostrarlo como una falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-502, D-503</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado (puede dar de baja y activar o desactivar descuentos). Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tocar el botón de dar de baja de Verano.</td></tr><tr><td>2</td><td>Pedir la baja de Vencimiento latex (no está en ninguna reserva: anular antes RVA-00000002 y RVA-00000003), y antes de confirmar, crear una reserva pendiente con ese descuento; confirmar.</td></tr><tr><td>3</td><td>Tocar Desactivar en Verano.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se abre el aviso &quot;No se puede dar de baja el descuento: está aplicado en una reserva pendiente.&quot;, sin la confirmación. Paso 2: la pantalla se recarga con ese mismo mensaje como error (no &quot;No se pudo dar de baja el descuento. Intente nuevamente.&quot;); el descuento sigue activo y no se anuncia una falla. Paso 3: la pantalla se recarga con &quot;No se puede desactivar el descuento: está aplicado en una reserva pendiente.&quot;; Verano sigue activo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 23. Los días de anticipación fuera de rango

#### CP-1310 — Los días de anticipación fuera de rango

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1310)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los días de anticipación fuera de rango</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el tope de los días de anticipación en los formularios del descuento por expiración.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90; D-701; D-702</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable YER001, sin descuento por expiración, y el expirable PIN001 con su descuento por expiración.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar &quot;Confirmar&quot; del alta manual del descuento de YER001 con 4.381 días y con 9999999999999999999999999999999 (31 cifras).</td></tr><tr><td>2</td><td>Lo mismo, en la modificación del descuento de PIN001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En todos, el formulario muestra &quot;Los días de anticipación no pueden superar 4.380.&quot; en los días de anticipación, sin romper la pantalla ni crear ni modificar nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 24. La dirección de la pantalla

#### CP-1536 — Los botones de los filtros no cambian la dirección

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1536)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los botones de los filtros no cambian la dirección</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los elementos que hacen un pedido dentro del formulario de los filtros no cambien la dirección de la pantalla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista y plantilla), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87, CU-119 (el alta desde la pantalla); D-859</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente (con los permisos de alta).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla en la pestaña por plazo.</td></tr><tr><td>2</td><td>Pedirla en la pestaña por expiración.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada pestaña, dentro del formulario de los filtros está su botón de alta, y todo elemento que hace un pedido (hx-get o hx-post) tiene hx-push-url=&quot;false&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 25. Caja blanca de las operaciones (D-914, D-915)

#### CP-1640 — Al registrar, el modelo rechaza un producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1640)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al registrar, el modelo rechaza un producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si al registrar el modelo rechaza un producto que el formulario aceptó (otro usuario lo dio de baja en ese instante), se vuelva al formulario con el error en los productos, sin registrar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja blanca (camino 7 del alta por plazo)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 excepción 6; D-914, D-915</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de dar de alta descuentos por plazo). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados activos TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot;. Datos del alta: nombre &quot;Verano&quot;, porcentaje 20, inicio &quot;01/01&quot;, finalización &quot;31/03&quot;, con TOR001 y TOR002.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar el alta, mientras otro usuario da de baja TOR002 entre la validación del formulario y el registro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se recarga la pantalla. El formulario muestra el error en los productos. No se registra el descuento ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1641 — Al confirmar la modificación de un plazo, el descuento se dio de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1641)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar la modificación de un plazo, el descuento se dio de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si otro usuario da de baja el descuento mientras se confirma la modificación, se vuelva al formulario con el error, sin modificar ni recargar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja blanca (caminos 5 y 8 de modificar)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-88; CO-98; D-914, D-915</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificarlos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001. Datos nuevos: nombre &quot;Verano 2027&quot;, porcentaje 25.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la modificación, mientras otro usuario da de baja &quot;Verano&quot; entre el control de la pantalla y el guardado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se recarga la pantalla. El formulario muestra &quot;El descuento está dado de baja.&quot; arriba. &quot;Verano&quot; sigue dado de baja, con su nombre y su porcentaje. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1642 — Al confirmar la modificación de un descuento por expiración, se dio de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1642)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar la modificación de un descuento por expiración, se dio de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica lo mismo que CP-1641 en la modificación de un descuento por expiración.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja blanca (caminos 5 y 8 de modificar)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92; CO-107; D-914, D-915</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificarlos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 con su descuento &quot;Vencimiento latex&quot; (25 %, 10 días). Datos nuevos: nombre &quot;Vencimiento latex 2027&quot;, porcentaje 30 y 12 días de anticipación.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la modificación, mientras otro usuario da de baja &quot;Vencimiento latex&quot; entre el control de la pantalla y el guardado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se recarga la pantalla. El formulario muestra &quot;El descuento está dado de baja.&quot; arriba. El descuento sigue dado de baja, con 25 % y 10 días. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1643 — Activar o desactivar un descuento que se dio de baja en ese instante

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1643)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Activar o desactivar un descuento que se dio de baja en ese instante</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si otro usuario da de baja el descuento mientras se lo activa o desactiva, no se cambie nada y se informe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja blanca (camino 3 de activar y desactivar)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-98; CU-99; CO-111; D-914, D-915</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de activarlos o desactivarlos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001: inactivo para el paso 1, activo para el paso 2.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Activar &quot;Verano&quot;, mientras otro usuario lo da de baja entre el control de la pantalla y el guardado.</td></tr><tr><td>2</td><td>Lo mismo, desactivándolo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos, la pantalla se recarga con &quot;El descuento está dado de baja.&quot; arriba de la lista. &quot;Verano&quot; sigue dado de baja. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1644 — Al registrar el alta manual, otro le creó un descuento al producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1644)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al registrar el alta manual, otro le creó un descuento al producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si al registrar el modelo rechaza el alta manual porque otro usuario le creó un descuento al producto en ese instante, se informe en el producto, sin registrar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja blanca (camino 5 del alta por expiración)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-119; CO-134; D-914</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de alta del descuento por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004, sin descuento por expiración. Datos del alta: nombre &quot;Vencimiento latex&quot;, porcentaje 25, 10 días.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar el alta para LAT004, mientras otro usuario le crea el descuento &quot;Creado mientras tanto&quot; entre la validación y el registro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se recarga la pantalla. El formulario muestra el error en el producto. El único descuento de LAT004 es &quot;Creado mientras tanto&quot;. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1645 — Al registrar el alta automática, otro le creó un descuento al producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1645)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al registrar el alta automática, otro le creó un descuento al producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica lo mismo que CP-1644 en la ventana del alta automática.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja blanca (camino 5 del alta por expiración)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90; CO-102; D-914</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de alta del descuento por expiración). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004, sin descuento por expiración. Datos: nombre &quot;Vencimiento latex&quot;, porcentaje 25, 10 días.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la ventana de LAT004, mientras otro usuario le crea el descuento &quot;Creado mientras tanto&quot; entre la validación y el registro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se recarga la pantalla. La ventana muestra el error arriba. El único descuento de LAT004 es &quot;Creado mientras tanto&quot;. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1646 — Al confirmar la baja de un plazo, apareció una reserva pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1646)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar la baja de un plazo, apareció una reserva pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si mientras la confirmación de la baja está abierta se hace una reserva con el descuento, la baja se rechace como un rechazo, no como una falla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja blanca (camino 5 de dar de baja)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-89; CU-126; D-502, D-503, D-914</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado (puede dar de baja descuentos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen TOR001 con el descuento por plazo &quot;Verano&quot; (sin reservas pendientes) y el cliente Carlos Benítez.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de &quot;Verano&quot;.</td></tr><tr><td>2</td><td>Se guarda una reserva pendiente de Carlos con &quot;Verano&quot;; confirmar la baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se muestra la confirmación. Paso 2: la pantalla se recarga con &quot;No se puede dar de baja el descuento: está aplicado en una reserva pendiente.&quot;, sin &quot;No se pudo dar de baja&quot;; &quot;Verano&quot; no se da de baja y no se anuncia ninguna falla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1647 — Pedir la baja de un descuento por expiración con una reserva pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1647)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Pedir la baja de un descuento por expiración con una reserva pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que pedir la baja de un descuento por expiración aplicado en una reserva pendiente abra el aviso en lugar de la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja blanca (camino 3 de dar de baja)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-89; CU-126; D-502, D-914</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado (puede dar de baja descuentos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe LAT004 con su descuento &quot;Vencimiento latex&quot;, aplicado en reservas pendientes de Carlos Benítez.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de &quot;Vencimiento latex&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra &quot;No se puede dar de baja el descuento: está aplicado en una reserva pendiente.&quot;, sin el botón para confirmar. El descuento no se da de baja.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1648 — Al confirmar la modificación de un plazo, un dato inválido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1648)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar la modificación de un plazo, un dato inválido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si &quot;Confirmar&quot; de la modificación recibe un dato inválido (por ejemplo, alterado), se vuelva al formulario con el error, sin modificar ni recargar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja blanca (camino 4 de modificar)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-88; D-413, D-914</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificarlos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la modificación con nombre &quot;Verano 2027&quot; y porcentaje 100.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se recarga la pantalla. El formulario muestra el error en el porcentaje. &quot;Verano&quot; sigue con 20 %. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1649 — Al confirmar la modificación de un descuento por expiración, un dato inválido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1649)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar la modificación de un descuento por expiración, un dato inválido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica lo mismo que CP-1648 en la modificación de un descuento por expiración.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja blanca (camino 4 de modificar)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92; D-413, D-914</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver los descuentos y de modificarlos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 con su descuento &quot;Vencimiento latex&quot; (25 %, 10 días).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la modificación con nombre &quot;Vencimiento latex 2027&quot;, porcentaje 100 y 12 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se recarga la pantalla. El formulario muestra el error en el porcentaje. El descuento sigue con 25 % y 10 días. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 26. Recorrido completo de los casos de uso (D-949)

#### CP-1706 — Recorrido completo del alta de un descuento por plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1706)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo del alta de un descuento por plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el alta de un descuento por plazo de principio a fin, por la pantalla: el formulario, la búsqueda y la elección de los productos, la confirmación, el registro, el mensaje, el anuncio y el pedido de la promoción.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos, tareas y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87; CU-112; RF-07; D-182, D-190, D-193, D-949</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: 15/02/2026 10:00. Hay una sesión iniciada con una empleada (puede ver los descuentos y darlos de alta). Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen TOR001 &quot;Caja de tornillos 6x40&quot; y TOR002 &quot;Caja de tornillos 8x60&quot; (2240,00, stock 40) y el cliente activo Carlos Benítez.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la pantalla de descuentos, tocar &quot;Agregar descuento por plazo&quot;.</td></tr><tr><td>2</td><td>Buscar &quot;tornillos&quot; y elegir TOR001 y TOR002.</td></tr><tr><td>3</td><td>Completar el nombre &quot;Verano&quot;, el porcentaje 20, el inicio 01/01 y la finalización 31/03, y tocar &quot;Guardar&quot;.</td></tr><tr><td>4</td><td>Tocar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se abre el formulario con el nombre, el porcentaje, las fechas y la lista de productos vacía. Paso 2: la búsqueda sugiere los dos productos y la lista queda con TOR001 y TOR002. Paso 3: se pide la confirmación; no se registra nada. Paso 4: queda registrado &quot;Verano&quot;, activo, del 01/01 al 31/03, con 20 % y los dos productos; la pantalla se recarga con el mensaje de éxito y Verano en la lista; se anuncia &quot;Alta de descuento por plazo&quot;, realizada; como está vigente, sale el correo de la promoción a Carlos (CU-112).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1707 — Recorrido completo del alta de un descuento por expiración

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1707)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo del alta de un descuento por expiración</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el alta automática del descuento por expiración de principio a fin: el alta de un producto expirable con stock por la pantalla lleva a la carga de sus lotes y después a la ventana del descuento; el descuento queda registrado con los lotes del producto, se aplica y se notifica.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos de inventario y descuentos, tareas y correos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90; CU-01; CU-91; RNF-05, RNF-07; D-216 a D-220, D-223, D-224, D-701, D-725, D-949</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 10/11/2026, 10:00. Hay una sesión iniciada con una empleada (puede dar de alta productos, cargar lotes y dar de alta descuentos por expiración). Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente (IVA 21 % y ganancia 103 %: factor 2,24) y las clasificaciones activas: la marca Bahco, el modelo B640, la categoría Fijaciones y el tamaño 6x40 mm. Existe el cliente activo Carlos Benítez. No hay productos.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta por la pantalla LAT004 &quot;Latex interior 4 L&quot; (Bahco, B640, Fijaciones, 6x40 mm, por unidades, no fraccionable, expirable, contenido 1, stock 30, precio de compra 1000,00): &quot;Agregar&quot; y &quot;Confirmar&quot;.</td></tr><tr><td>2</td><td>En la carga de los lotes, agregar 10 unidades que vencen el 15/11/2026 y 20 que vencen el 30/12/2026, y confirmar.</td></tr><tr><td>3</td><td>En la ventana del descuento, completar el nombre &quot;Vencimiento latex&quot;, el porcentaje 25 y 10 días de anticipación, y confirmar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: LAT004 queda registrado y se abre la carga de sus lotes (D-224). Paso 2: los dos lotes quedan cargados y se abre la ventana del descuento, que pide el nombre, el porcentaje y los días de anticipación. Paso 3: queda registrado &quot;Vencimiento latex&quot; (25 %, 10 días) asociado a LAT004, con los lotes del producto a su disposición; como el lote del 15/11 vence dentro de la anticipación, nace activo y sale el correo de la promoción a Carlos (D-725); la pantalla se recarga con los mensajes del producto registrado, los lotes cargados y el descuento creado; se anuncia &quot;Alta de descuento por expiración&quot;, realizada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 27. El rendimiento del alta (D-1297)

#### CP-2272 — El alta de un descuento por plazo en menos de 5 segundos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2272)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta de un descuento por plazo en menos de 5 segundos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con la base cargada, el alta de un descuento por plazo responda en menos de 5 segundos (RNF-12).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Rendimiento (integración: vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-12; CU-87; CU-112; D-1297 (en docs/general/pruebas/PRUEBAS_general.md)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El volumen de D-1297, cargado con las operaciones del sistema antes de medir: 1000 productos empaquetados (REN0001 a REN1000, &quot;Caja de tornillos 6x40 n.º 1&quot; a &quot;n.º 1000&quot;, precio de compra 100,00 más su número, stock 1000), 500 ventas en los dos meses terminados, 200 clientes, 100 proveedores (Distribuidora Pérez S.R.L., ventas@perez.com.ar, con un catálogo de los 1000 productos a 90,00), 1000 logs (el alta de cada producto) y 100 usuarios activos (la gerente Gabriela Gómez y 99 empleados), más la cuenta pendiente de María Gómez. Una sesión de la gerente. Los correos quedan en memoria; las tareas se ejecutan en el momento; los archivos van a una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">&quot;Verano&quot;, 20 %, desde el día de la prueba hasta 30 días después, con REN0001 y REN0002.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar los datos en &quot;Agregar descuento&quot; y tocar &quot;Guardar&quot;: se pide la confirmación.</td></tr><tr><td>2</td><td>Tocar &quot;Confirmar&quot; y medir el tiempo hasta la respuesta, con lo que dispara (correos, anuncios y tareas).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: menos de 5 segundos. Verano queda registrado con los dos productos, la promoción les llega a los 200 clientes (200 correos) y la pantalla se recarga.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

### 4.1 Casos en orden numérico

| CP | Título | Sección |
|---|---|---|
| CP-352 | Sin sesión se pide iniciar sesión | 1 |
| CP-353 | Sin el permiso de ver los descuentos | 1 |
| CP-354 | Botón del menú según el permiso | 1 |
| CP-355 | Pestaña por plazo | 2 |
| CP-356 | Pestaña por expiración | 2 |
| CP-357 | Datos de cada descuento por plazo | 2 |
| CP-358 | Datos de cada descuento por expiración | 2 |
| CP-359 | Indicador de la duración | 2 |
| CP-360 | Paginación y total | 2 |
| CP-362 | Sin resultados | 2 |
| CP-363 | La lista no modifica los lotes | 2 |
| CP-364 | Filtrar por estado | 3 |
| CP-365 | Buscar por nombre | 3 |
| CP-366 | Los filtros se combinan | 3 |
| CP-368 | Las consultas no se anuncian | 3 |
| CP-370 | Sin sesión se pide iniciar sesión | 4 |
| CP-371 | Botón de alta según el permiso | 4 |
| CP-372 | Sin el permiso de alta | 4 |
| CP-373 | Formulario vacío | 5 |
| CP-374 | Buscar productos | 5 |
| CP-375 | Hasta ocho sugerencias | 5 |
| CP-376 | Seleccionar agrega el producto a la lista | 5 |
| CP-377 | Seleccionar un producto que no existe | 5 |
| CP-378 | Seleccionar un producto que ya está en la lista | 5 |
| CP-379 | "Guardar" pide la confirmación sin registrar | 6 |
| CP-380 | "Cancelar" vuelve al formulario con los datos | 6 |
| CP-381 | "Confirmar" registra el descuento | 6 |
| CP-382 | Un dato inválido se informa en su campo | 6 |
| CP-383 | Valores límite válidos | 6 |
| CP-384 | Al confirmar, un producto ya no es válido | 6 |
| CP-385 | Falla inesperada al registrar | 6 |
| CP-386 | Sin sesión se pide iniciar sesión | 7 |
| CP-387 | Botón de modificar según el permiso | 7 |
| CP-388 | Sin el permiso de modificar | 7 |
| CP-389 | Formulario con sus datos actuales | 8 |
| CP-390 | Descuento que no se puede modificar | 8 |
| CP-391 | "Guardar" pide la confirmación sin modificar | 8 |
| CP-392 | "Cancelar" vuelve al formulario con los cambios | 8 |
| CP-393 | "Confirmar" modifica el descuento | 8 |
| CP-394 | Un descuento inactivo se modifica y sigue inactivo | 8 |
| CP-395 | Un dato inválido se informa en su campo | 8 |
| CP-396 | Valores límite válidos | 8 |
| CP-397 | Falla inesperada al modificar | 8 |
| CP-398 | Sin sesión se pide iniciar sesión | 9 |
| CP-399 | Botones según el permiso | 9 |
| CP-400 | Sin el permiso | 9 |
| CP-401 | Solo se puede presionar el botón que corresponde | 10 |
| CP-402 | Desactivar un descuento activo | 10 |
| CP-403 | Activar un descuento cuyo plazo incluye hoy | 10 |
| CP-404 | Activar un descuento cuyo plazo todavía no empieza | 10 |
| CP-405 | Descuento que no existe | 10 |
| CP-406 | El descuento ya tiene ese estado | 10 |
| CP-407 | Falla inesperada | 10 |
| CP-408 | Sin sesión se pide iniciar sesión | 11 |
| CP-409 | Botón de baja según el permiso | 11 |
| CP-410 | Sin el permiso de dar de baja | 11 |
| CP-411 | Pedir la baja muestra la confirmación | 12 |
| CP-412 | "Confirmar" da de baja el descuento | 12 |
| CP-413 | Un descuento inactivo también se da de baja | 12 |
| CP-414 | Descuento que no se puede dar de baja | 12 |
| CP-415 | Falla inesperada al dar de baja | 12 |
| CP-416 | Sin sesión se pide iniciar sesión | 13 |
| CP-417 | Sin el permiso de ver los descuentos | 13 |
| CP-418 | "Ver (N)" cuenta todos los productos | 13 |
| CP-419 | Muestra el descuento y sus productos | 13 |
| CP-421 | Descuento que no se puede consultar | 13 |
| CP-422 | La consulta no se anuncia | 13 |
| CP-423 | Sin sesión se pide iniciar sesión | 14 |
| CP-424 | El pedido del descuento según el permiso (DEP-07a) | 14 |
| CP-425 | Sin el permiso de alta | 14 |
| CP-426 | La ventana muestra el producto y el formulario vacío | 14 |
| CP-427 | "Confirmar" registra el descuento | 14 |
| CP-428 | Un dato inválido se informa en su campo | 14 |
| CP-429 | Valores límite válidos | 14 |
| CP-430 | "Cancelar" no crea el descuento | 14 |
| CP-431 | Después del paquete se pide el del fraccionado | 14 |
| CP-432 | Fraccionado que ya tiene descuento | 14 |
| CP-433 | Producto que no admite el alta | 14 |
| CP-434 | Falla inesperada al registrar | 14 |
| CP-435 | Integración: creado el descuento, no se piden los lotes | 14 |
| CP-436 | Sin sesión se pide iniciar sesión | 15 |
| CP-437 | Botón de alta según el permiso | 15 |
| CP-438 | Sin el permiso de alta | 15 |
| CP-439 | La ventana ofrece solo los productos admitidos | 15 |
| CP-440 | Sin productos admitidos | 15 |
| CP-441 | "Confirmar" registra el descuento | 15 |
| CP-442 | Un producto con su descuento dado de baja admite otro | 15 |
| CP-443 | Un dato inválido se informa en su campo | 15 |
| CP-444 | Valores límite válidos | 15 |
| CP-445 | Al confirmar, el producto ya no se admite | 15 |
| CP-446 | Falla inesperada al registrar | 15 |
| CP-447 | Integración: con stock se abre la carga de lotes | 15 |
| CP-454 | "Ver (N)" y el aviso de unidades por cargar | 16 |
| CP-482 | Alta manual sin el permiso de cargar lotes | 17 |
| CP-495 | Sin sesión se pide iniciar sesión | 19 |
| CP-496 | Botón de modificar según el permiso | 19 |
| CP-497 | Sin el permiso de modificar | 19 |
| CP-498 | Formulario con sus datos actuales | 19 |
| CP-499 | Descuento que no se puede modificar | 19 |
| CP-500 | "Guardar" pide la confirmación sin modificar | 19 |
| CP-501 | "Cancelar" vuelve al formulario con los cambios | 19 |
| CP-502 | "Confirmar" modifica el descuento | 19 |
| CP-503 | Si cambia el estado se avisa | 19 |
| CP-504 | Un dato inválido se informa en su campo | 19 |
| CP-505 | Valores límite válidos | 19 |
| CP-506 | Falla inesperada al modificar | 19 |
| CP-511 | Sin sesión se pide iniciar sesión | 20 |
| CP-512 | Botón de baja según el permiso | 20 |
| CP-513 | Sin el permiso de baja | 20 |
| CP-514 | Pedir la baja muestra la confirmación | 20 |
| CP-515 | "Confirmar" da de baja el descuento | 20 |
| CP-516 | Un descuento inactivo también se da de baja | 20 |
| CP-517 | Descuento que no se puede dar de baja | 20 |
| CP-518 | Falla inesperada al dar de baja | 20 |
| CP-519 | Después de la baja sus lotes no cuentan | 20 |
| CP-810 | &quot;Cancelar&quot; del alta por plazo valida los datos | 21 |
| CP-811 | &quot;Cancelar&quot; de la modificación por plazo valida los datos | 21 |
| CP-812 | &quot;Cancelar&quot; de la modificación por expiración valida los datos | 21 |
| CP-813 | La confirmación del alta por plazo lleva los datos validados | 21 |
| CP-814 | La confirmación de las modificaciones lleva los datos validados | 21 |
| CP-815 | Agregar un producto con la lista alterada | 21 |
| CP-816 | Filtros con datos alterados | 21 |
| CP-962 | La baja y la desactivación informan la reserva pendiente | 22 |
| CP-1310 | Los días de anticipación fuera de rango | 23 |
| CP-1536 | Los botones de los filtros no cambian la dirección | 24 |
| CP-1640 | Al registrar, el modelo rechaza un producto | 25 |
| CP-1641 | Al confirmar la modificación de un plazo, el descuento se dio de baja | 25 |
| CP-1642 | Al confirmar la modificación de un descuento por expiración, se dio de baja | 25 |
| CP-1643 | Activar o desactivar un descuento que se dio de baja en ese instante | 25 |
| CP-1644 | Al registrar el alta manual, otro le creó un descuento al producto | 25 |
| CP-1645 | Al registrar el alta automática, otro le creó un descuento al producto | 25 |
| CP-1646 | Al confirmar la baja de un plazo, apareció una reserva pendiente | 25 |
| CP-1647 | Pedir la baja de un descuento por expiración con una reserva pendiente | 25 |
| CP-1648 | Al confirmar la modificación de un plazo, un dato inválido | 25 |
| CP-1649 | Al confirmar la modificación de un descuento por expiración, un dato inválido | 25 |
| CP-1706 | Recorrido completo del alta de un descuento por plazo | 26 |
| CP-1707 | Recorrido completo del alta de un descuento por expiración | 26 |
| CP-2272 | El alta de un descuento por plazo en menos de 5 segundos | 27 |

### 4.2 Sección → casos

| Sección | CP |
|---|---|
| 1. Acceso a la pantalla | CP-352, CP-353, CP-354 |
| 2. Lista de descuentos | CP-355, CP-356, CP-357, CP-358, CP-359, CP-360, CP-362, CP-363 |
| 3. Filtro por estado y búsqueda por nombre | CP-364, CP-365, CP-366, CP-368 |
| 4. Acceso al alta de descuento por plazo | CP-370, CP-371, CP-372 |
| 5. Productos del descuento | CP-373, CP-374, CP-375, CP-376, CP-377, CP-378 |
| 6. Alta de descuento por plazo | CP-379, CP-380, CP-381, CP-382, CP-383, CP-384, CP-385 |
| 7. Acceso a la modificación de descuento por plazo | CP-386, CP-387, CP-388 |
| 8. Modificación de descuento por plazo | CP-389, CP-390, CP-391, CP-392, CP-393, CP-394, CP-395, CP-396, CP-397 |
| 9. Acceso a la activación y la desactivación | CP-398, CP-399, CP-400 |
| 10. Activación y desactivación de descuento por plazo | CP-401, CP-402, CP-403, CP-404, CP-405, CP-406, CP-407 |
| 11. Acceso a la baja de descuento por plazo | CP-408, CP-409, CP-410 |
| 12. Baja de descuento por plazo | CP-411, CP-412, CP-413, CP-414, CP-415 |
| 13. Consulta de descuento por plazo | CP-416, CP-417, CP-418, CP-419, CP-421, CP-422 |
| 14. Alta automática del descuento por expiración | CP-423, CP-424, CP-425, CP-426, CP-427, CP-428, CP-429, CP-430, CP-431, CP-432, CP-433, CP-434, CP-435 |
| 15. Alta manual del descuento por expiración | CP-436, CP-437, CP-438, CP-439, CP-440, CP-441, CP-442, CP-443, CP-444, CP-445, CP-446, CP-447 |
| 16. Ver y modificar los lotes | CP-454 |
| 17. Carga automática de los lotes | CP-482 |
| 18. Propuesta de lotes al fraccionar | (pasaron al documento de pantallas de inventario, D-739) |
| 19. Modificación de descuento por expiración | CP-495, CP-496, CP-497, CP-498, CP-499, CP-500, CP-501, CP-502, CP-503, CP-504, CP-505, CP-506 |
| 20. Baja de descuento por expiración | CP-511, CP-512, CP-513, CP-514, CP-515, CP-516, CP-517, CP-518, CP-519 |
| 21. Datos enviados controlados con formularios | CP-810, CP-811, CP-812, CP-813, CP-814, CP-815, CP-816 |
| 22. Descuentos aplicados en reservas pendientes (paso 10b de ventas) | CP-962 |
| 23. Los días de anticipación fuera de rango | CP-1310 |
| 24. La dirección de la pantalla | CP-1536 |
| 25. Caja blanca de las operaciones | CP-1640 a CP-1649 |
| 26. Recorrido completo de los casos de uso | CP-1706, CP-1707 |
| 27. El rendimiento del alta | CP-2272 |

### 4.3 Elemento de la documentación → casos

| Elemento | CP |
|---|---|
| CU-04 | CP-431 |
| CU-06 | — |
| CU-87 | CP-370, CP-372, CP-373, CP-374, CP-375, CP-376, CP-379, CP-380, CP-381, CP-382, CP-383, CP-385, CP-810, CP-813, CP-815, CP-1536, CP-1640, CP-1706 |
| CU-88 | CP-386, CP-388, CP-389, CP-391, CP-392, CP-393, CP-394, CP-395, CP-396, CP-397, CP-811, CP-814, CP-1641, CP-1648 |
| CU-89 | CP-408, CP-410, CP-411, CP-412, CP-413, CP-415, CP-1646, CP-1647 |
| CU-90 | CP-423, CP-424, CP-425, CP-426, CP-427, CP-428, CP-429, CP-430, CP-431, CP-435, CP-1310, CP-1645, CP-1707 |
| CU-91 | CP-447, CP-519 |
| CU-92 | CP-495, CP-496, CP-497, CP-498, CP-500, CP-501, CP-502, CP-503, CP-504, CP-505, CP-812, CP-814, CP-1642, CP-1649 |
| CU-93 | CP-511, CP-512, CP-513, CP-514, CP-515, CP-516, CP-517, CP-519 |
| CU-94 | CP-352, CP-353, CP-355, CP-356, CP-357, CP-358, CP-360, CP-364, CP-366, CP-816 |
| CU-95 | CP-352, CP-353, CP-355, CP-356, CP-360, CP-362, CP-365, CP-366, CP-816 |
| CU-96 | CP-416, CP-417, CP-418, CP-419 |
| CU-97 | CP-454 |
| CU-98 | CP-398, CP-400, CP-403, CP-404, CP-407, CP-1643 |
| CU-99 | CP-398, CP-400, CP-402, CP-407, CP-1643 |
| CU-119 | CP-430, CP-436, CP-437, CP-438, CP-439, CP-440, CP-441, CP-442, CP-443, CP-444, CP-447, CP-519, CP-1536, CP-1644 |
| CU-126 | CP-1646, CP-1647 |
| CO-95 | CP-373 |
| CO-96 | CP-376, CP-377, CP-378, CP-815 |
| CO-97 | CP-381, CP-382, CP-384 |
| CO-98 | CP-389, CP-390, CP-1641 |
| CO-99 | CP-393, CP-395 |
| CO-100 | CP-411, CP-414 |
| CO-101 | CP-412 |
| CO-102 | CP-426, CP-427, CP-428, CP-433, CP-1645 |
| CO-103 | (pasaron al documento de pantallas de inventario, D-739) |
| CO-104 | (pasaron al documento de pantallas de inventario, D-739) |
| CO-105 | (pasaron al documento de pantallas de inventario, D-739) |
| CO-106 | (pasaron al documento de pantallas de inventario, D-739) |
| CO-107 | CP-498, CP-499, CP-1642 |
| CO-108 | CP-499, CP-502, CP-503, CP-504 |
| CO-109 | CP-419, CP-421 |
| CO-110 | (pasaron al documento de pantallas de inventario, D-739) |
| CO-111 | CP-401, CP-403, CP-405, CP-406, CP-1643 |
| CO-112 | CP-401, CP-402, CP-405, CP-406 |
| CO-134 | CP-439, CP-440, CP-442, CP-1644 |
| CO-135 | CP-441, CP-443, CP-445 |
| RF-20 | CP-353, CP-354, CP-371, CP-372, CP-387, CP-388, CP-399, CP-400, CP-409, CP-410, CP-417, CP-424, CP-425, CP-437, CP-438, CP-496, CP-497, CP-512, CP-513 |
| RF-21 | CP-353, CP-354, CP-371, CP-372, CP-387, CP-388, CP-399, CP-400, CP-409, CP-410, CP-417, CP-424, CP-425, CP-437, CP-438, CP-496, CP-497, CP-512, CP-513 |
| RNF-04 | CP-359, CP-402, CP-403, CP-404, CP-419 |
| RNF-05 | CP-358, CP-454, CP-515, CP-519 |
| RNF-07 | CP-454 |
| RNF-10 | CP-368, CP-381, CP-385, CP-393, CP-397, CP-402, CP-403, CP-407, CP-412, CP-415, CP-422, CP-427, CP-434, CP-441, CP-446, CP-502, CP-506, CP-515, CP-518 |
| DSS | (pasaron al documento de pantallas de inventario, D-739) |
| D-72 | (pasaron al documento de pantallas de inventario, D-739) |
| D-73 | (pasaron al documento de pantallas de inventario, D-739) |
| D-76 | CP-435 |
| D-91 | CP-422 |
| D-149 | CP-382, CP-395, CP-396, CP-428, CP-429, CP-443, CP-444, CP-504, CP-505 |
| D-150 | CP-412, CP-515 |
| D-151 | CP-382, CP-383 |
| D-152 | CP-359, CP-404 |
| D-153 | CP-382, CP-383, CP-395, CP-396, CP-428, CP-429, CP-443, CP-444, CP-504, CP-505 |
| D-154 | CP-433, CP-445 |
| D-155 | CP-358, CP-364, CP-427, CP-441, CP-503 |
| D-157 | (pasaron al documento de pantallas de inventario, D-739) |
| D-159 | CP-454 |
| D-160 | (pasaron al documento de pantallas de inventario, D-739) |
| D-162 | CP-363 |
| D-163 | CP-412, CP-515 |
| D-164 | CP-439, CP-442, CP-445 |
| D-166 | CP-358, CP-419 |
| D-167 | CP-390, CP-394, CP-405, CP-406, CP-414, CP-499, CP-517 |
| D-169 | — |
| D-182 | CP-353, CP-354, CP-368, CP-417 |
| D-183 | CP-355, CP-356, CP-366 |
| D-184 | CP-355, CP-356, CP-357, CP-358, CP-359, CP-418, CP-454 |
| D-185 | CP-364, CP-366, CP-816 |
| D-186 | CP-365, CP-366, CP-816 |
| D-187 | CP-360, CP-362, CP-816 |
| D-188 | CP-363 |
| D-190 | CP-371, CP-372 |
| D-191 | CP-379, CP-380, CP-381, CP-385, CP-810, CP-813 |
| D-192 | CP-373, CP-382, CP-383 |
| D-193 | CP-374, CP-375, CP-376, CP-377, CP-378, CP-815 |
| D-194 | CP-384 |
| D-195 | CP-373 |
| D-196 | CP-391, CP-392, CP-393, CP-394, CP-397, CP-811, CP-814 |
| D-197 | CP-389 |
| D-198 | CP-387, CP-388 |
| D-199 | CP-390 |
| D-201 | CP-402, CP-403, CP-407, CP-503 |
| D-202 | CP-401, CP-403, CP-404 |
| D-203 | CP-399, CP-400 |
| D-204 | CP-400, CP-405, CP-406 |
| D-206 | CP-411, CP-412, CP-415 |
| D-207 | CP-411, CP-514 |
| D-208 | CP-409, CP-410 |
| D-209 | CP-413, CP-414 |
| D-211 | CP-419 |
| D-212 | — |
| D-213 | CP-411, CP-418 |
| D-214 | CP-417, CP-421, CP-422 |
| D-216 | CP-424, CP-431 |
| D-219 | CP-426, CP-427 |
| D-220 | CP-424, CP-425, CP-437, CP-438 |
| D-221 | CP-428 |
| D-222 | CP-426, CP-430 |
| D-223 | CP-431, CP-432, CP-434, CP-435 |
| D-224 | CP-427, CP-430, CP-431, CP-434, CP-435, CP-447 |
| D-225 | CP-425, CP-433 |
| D-228 | CP-439, CP-442, CP-519 |
| D-229 | CP-437, CP-438, CP-439 |
| D-230 | CP-440 |
| D-231 | CP-441, CP-446, CP-447, CP-482 |
| D-232 | CP-443, CP-445 |
| D-234 | (pasaron al documento de pantallas de inventario, D-739) |
| D-235 | (pasaron al documento de pantallas de inventario, D-739) |
| D-236 | CP-454 |
| D-237 | (pasaron al documento de pantallas de inventario, D-739) |
| D-238 | (pasaron al documento de pantallas de inventario, D-739) |
| D-239 | (pasaron al documento de pantallas de inventario, D-739) |
| D-240 | (pasaron al documento de pantallas de inventario, D-739) |
| D-241 | (pasaron al documento de pantallas de inventario, D-739) |
| D-242 | (pasaron al documento de pantallas de inventario, D-739) |
| D-244 | (pasaron al documento de pantallas de inventario, D-739) |
| D-246 | (pasaron al documento de pantallas de inventario, D-739) |
| D-248 | (pasaron al documento de pantallas de inventario, D-739) |
| D-250 | CP-447 |
| D-251 | (pasaron al documento de pantallas de inventario, D-739) |
| D-252 | CP-441, CP-442, CP-444, CP-447, CP-519 |
| D-253 | CP-435, CP-482 |
| D-256 | (pasaron al documento de pantallas de inventario, D-739) |
| D-257 | (pasaron al documento de pantallas de inventario, D-739) |
| D-258 | (pasaron al documento de pantallas de inventario, D-739) |
| D-262 | CP-500, CP-501, CP-502, CP-812, CP-814 |
| D-263 | CP-498, CP-502, CP-504 |
| D-264 | CP-502, CP-503 |
| D-265 | CP-496, CP-497 |
| D-266 | CP-499 |
| D-267 | CP-502, CP-506 |
| D-269 | CP-515, CP-519 |
| D-270 | CP-514, CP-515, CP-516 |
| D-271 | CP-512, CP-513 |
| D-272 | CP-515, CP-518 |
| D-273 | CP-517 |
| D-413 | CP-810, CP-811, CP-812, CP-813, CP-814, CP-815, CP-816, CP-1648, CP-1649 |
| D-414 | CP-355, CP-356, CP-364, CP-365, CP-366, CP-816 |
| D-415 | CP-374, CP-815 |
| D-416 | CP-810, CP-811, CP-812, CP-813, CP-814 |
| D-417 | (pasaron al documento de pantallas de inventario, D-739) |
| D-502 | CP-962, CP-1646, CP-1647 |
| D-503 | CP-962, CP-1646 |
| D-701 | CP-1310 |
| D-702 | CP-1310 |
| D-713 | CP-519 |
| D-725 | CP-519 |
| D-736 | CP-454 |
| D-743 | CP-427, CP-429, CP-431, CP-432, CP-435 |
| D-859 | CP-1536 |
| D-913 | CP-360 |
| D-914 | CP-1640 a CP-1649; CP-1636 a CP-1639 (en PRUEBAS_descuentos_modelos.md) |
| D-915 | CP-1640, CP-1641, CP-1642, CP-1643; CP-1636, CP-1637, CP-1638 (en PRUEBAS_descuentos_modelos.md) |
| D-949 | CP-1706, CP-1707 |
| RNF-12 | CP-2272 |
| D-1297 (en docs/general/pruebas/PRUEBAS_general.md) | CP-2272 |

---


## 5. Cambios a realizar en la documentación del TF

| Documento | Cambio | Decisión |
|---|---|---|
| CU-94 y CU-95 (precondición) | "con el rol de gerente o empleado" → "con un rol que tenga el permiso de ver los descuentos" (RF-20, RF-21). | D-182 |
| CU-94 y CU-95 | Indicar que los descuentos se muestran separados por tipo (por plazo y por expiración) y que los filtros se aplican al tipo elegido; que solo se listan los que no están dados de baja. | D-183, D-184 |
| CU-87 (precondición) | "con el rol de gerente o empleado" → "con un rol que tenga el permiso de dar de alta descuentos por plazo". | D-190 |
| CU-87 (paso 4) | Agregar que el usuario puede quitar de la lista un producto que agregó por error. | D-193 |
| CO-97 y su DSD | El contrato se llama `confirmarAltaDescuento` y el DSS y el DSD `confirmarAltaDescuentoPlazo`: unificar (ya listado en el documento del modelo). Agregar el error de un producto dado de baja al confirmar. | D-194 |
| CU-88 (precondición) | "con el rol de gerente o empleado" → "con un rol que tenga el permiso de modificar descuentos por plazo". | D-198 |
| CO-99 y su DSD | Agregar el error del porcentaje fuera de 1 a 99 (CU-88 lo pide; el DSD solo controla que sea entero). | D-153 |
| CU-98 y CU-99 (precondición) | "con el rol de gerente o empleado" → "con un rol que tenga el permiso de activar o desactivar descuentos". | D-203 |
| CO-111 y CO-112 | Agregar las postcondiciones (hoy vacías): el atributo estado de la instancia de DescPorPlazo se modificó a "Activo" (o a "Inactivo"). | — |
| CO-111, su DSS y su DSD | `acivarPlazoDesc` (contrato) y `activarDescPlazo` (DSS y DSD); `desactivarPlazoDesc` y `desactivarDescPlazo`: unificar (ya listado en el documento del modelo). | — |
| CU-89 (precondición) | "con el rol de gerente o empleado" → "con un rol que tenga el permiso de dar de baja descuentos por plazo". | D-208 |
| CU-89, CO-100, CO-101 y sus DSS y DSD | "eliminar" → "dar de baja" en todo el texto (la baja es lógica). | D-150, D-207 |
| CU-96 (precondición) | "con el rol de gerente o empleado" → "con un rol que tenga el permiso de ver los descuentos". | D-214 |
| CU-96 (paso 4) | Agregar que los productos dados de baja se muestran tachados (siguen asociados al descuento, pero ya no lo reciben). | D-169, D-212 |
| CU-90 (precondición) | "con el rol de gerente o empleado" → "con un rol que tenga el permiso de alta del descuento por expiración"; sin él, el alta del producto termina sin pedir el descuento. | D-220 |
| CU-90 (pasos 1 y 5) | Si el producto es fraccionable, al terminar el caso de uso del empaquetado (creado o cancelado) se repite para su fraccionado. | D-223 |
| CU-90 (secuencia alternativa 3) | Cerrar la ventana también cancela, e informa que no se creó el descuento. | D-222 |
| CU-90 (postcondición) | Agregar que, si el producto tiene unidades en stock, a continuación se inicia la carga de lotes (CU-91). | D-224 |
| CU-119 (precondición) | "con el rol de gerente o empleado" → "con un rol que tenga el permiso de alta del descuento por expiración". | D-220, D-229 |
| CU-119 (postcondición) | Agregar que, si el producto tiene unidades en stock, a continuación se inicia la carga de lotes (CU-91). | D-231 |
| CO-110 (precondición) | Quitar "La instancia de DescPorExpiracion debe tener asociada al menos una instancia de Lote": la ventana también se abre sin lotes, lo informa y ofrece cargarlos. | D-237 |
| CU-91 (secuencia alternativa) | Agregar que la modificación iniciada a mano se puede cancelar sin cambiar los lotes; la iniciada por el sistema, no (RNF-07). | D-238 |
| CU-91 (paso 3) | Agregar que, si se agrega un lote con la misma fecha de vencimiento que uno de la lista, se suman sus cantidades. | D-238 |
| CU-91 (precondición y paso 1) | Agregar como disparador que se creó el descuento por expiración de un producto que ya tenía unidades en stock. | D-252 |
| RNF-05 | Agregar que, si quedan unidades de un producto con descuento por expiración sin cargar en lotes (por ejemplo, porque se abandonó la ventana de carga), se notifica a todos los usuarios. | D-254 |
| CU-91 (secuencia alternativa 1) | "Si el usuario cancela" → "Si el usuario elige cargar a mano" (la carga no se puede cancelar, RNF-05). Agregar que, si los lotes propuestos no cubren todas las unidades, al aceptarlos se continúa con el paso 3 con la propuesta ya agregada. | D-258 |
| DSD CO-110 (alternativa sin lotes) | En lugar de "Error: el descuento no tiene lotes asignados", se informa que el descuento no tiene lotes cargados y, con el permiso de cargar lotes, se ofrece modificarlos. | D-237 |
| CO-107 (postcondiciones) | Dice "Se asociaron o rompieron asociaciones de instancias de Lote al descuento por expiración", que es la postcondición de CO-106 (corrimiento de la tabla). Debe ser "- - - -" (ninguna), como su DSD, que solo obtiene el descuento. | — |
