# Pruebas — Modelo del módulo de Descuentos

| | |
|---|---|
| **Módulo** | Gestión de descuentos (modelo) |
| **Alcance de esta versión** | Pasos 1 y 2 del plan del módulo: el modelo (descuentos por plazo y por expiración, lotes, vigencia y precio con descuento) y los puntos de contacto con inventario que usan solo el modelo (DEP-04, DEP-07c, DEP-07d, DEP-10). Paso 3: el precio rebajado de un descuento (CP-369). Paso 2 del módulo de ventas: el reparto de las unidades entre los descuentos (D-333, sección 24). Corrección del 28/10/2026: la carga de lotes con ventas simultáneas (D-340, sección 25). Corrección del 07/11/2026: la carga de lotes compara por fecha y conserva los lotes que no cambian (D-410 a D-412, sección 27) |
| **Código de pruebas** | `apps/descuentos/tests/test_models.py`, `apps/descuentos/tests/test_servicios.py`, `apps/descuentos/tests/test_tareas.py`, `apps/descuentos/tests/test_admin.py`, `apps/descuentos/tests/test_comandos.py`, `apps/descuentos/tests/conftest.py`; las integraciones con inventario, en `apps/inventario/tests/test_models.py` (CP-109, CP-124 y CP-127) |
| **Documentos relacionados** | [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md) (D-01 a D-78), [PRUEBAS_inventario_pantallas.md](../../Inventario/pruebas/PRUEBAS_inventario_pantallas.md) (D-79 a D-146), [Dependencias_externas_inventario.md](../../Inventario/pruebas/Dependencias_externas_inventario.md) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-282 y D-147 en adelante). El estado se completa después de ejecutar la prueba.

---

## 1. Estrategia

- **Qué se prueba.** Las operaciones del modelo que piden los DSD del módulo (alta, modificación, baja, activación y desactivación del descuento por plazo; alta, modificación y baja del descuento por expiración; carga, descuento y vencimiento de lotes) y las reglas de RNF-04, RNF-05 y RNF-07: la vigencia, el estado calculado, el mejor descuento y el precio con descuento.
- **Cómo.** Pruebas unitarias del modelo sobre la base de prueba: cada caso ejecuta una operación y verifica lo que queda registrado o el error, en el dato que corresponde (los textos no tienen que coincidir con los del DSD, D-83).
- **Fechas.** Las operaciones que dependen del día reciben la fecha como dato; la de referencia es el 18/10/2026.
- **Simulaciones (D-43: solo en las fronteras).** Los avisos de inventario a descuentos al dar de alta un producto expirable o al cambiar su stock (DEP-07a, DEP-07b, DEP-07d) se simulan: estas pruebas no los ejercitan.
- **Puntos de contacto (paso 2).** Las funciones que descuentos le ofrece a inventario (DEP-04, DEP-07c, DEP-07d, DEP-10) se prueban con pruebas unitarias (secciones 15 a 18), y las integraciones de inventario que las usan (CP-109, CP-124 y CP-127, en el documento de pruebas del modelo de inventario) se ejecutan con los dos módulos reales (D-176).
- **Reparto entre los descuentos (sección 24).** La función que usa la venta para repartir las unidades de un producto entre sus descuentos (D-333) se prueba con pruebas unitarias, con los lotes y los descuentos reales.
- **Carga de lotes con ventas simultáneas (sección 25).** Dos casos con dos conexiones a la base, como los registros simultáneos de ventas (D-338), y uno con el descuento leído antes de que cambie el stock (D-340). La venta y los lotes se ejecutan con los módulos reales: estos casos no simulan el aviso de inventario a descuentos.
- **Carga de lotes por fecha (sección 27).** Que la carga conserve los lotes que no cambian se verifica por su identificador en la base: un lote conservado o actualizado es el mismo registro de antes. La restricción de la fecha única se verifica guardando sin validar, para que la rechace la base.
- **Qué no entra.** El historial de descuentos (CU-100), que depende de las ventas; las pantallas (pasos 3 a 14); la tarea diaria de los lotes vencidos (paso 15).

---

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-147 | **Nombres del modelo relacional.** Clases `Descuento`, `DescPorPlazo`, `DescPorExpiracion` y `Lote` (el código anterior usaba `DescuentoPlazo` y `DescuentoExpiracion`), y atributos `nombre_desc`, `porcentaje_desc`, `estado_desc` ("Activo"/"Inactivo"), `baja`, `dia_inicio`, `mes_inicio`, `dia_finalizacion`, `mes_finalizacion`, `dias_anticipacion`, `cant_unidades` y `fecha_expiracion`. `DescPorPlazo` y `DescPorExpiracion` heredan de `Descuento`. |
| D-148 | **Días y meses del plazo, enteros** (día 1 a 31, mes 1 a 12), y no textos de dos caracteres como en el modelo relacional. |
| D-149 | **El nombre del descuento no es único** (no lo exige la documentación); tiene hasta 50 caracteres (modelo relacional). |
| D-150 | **Baja lógica del descuento por plazo**, conservando sus datos y sus productos, para la trazabilidad (CO-101 y el modelo relacional, en lugar de "elimina" de CU-89). |
| D-151 | **Fechas del plazo.** Es inválida solo una fecha que no existe (día fuera de su mes, mes fuera de 1 a 12). El 29/02 es válido. Un rango que cruza el fin de año (del 01/12 al 02/10) es válido, y también uno de un solo día. |
| D-152 | **Vigencia del plazo** (RNF-04): se aplica si está activo, no está dado de baja y la fecha cae dentro del rango, con los dos extremos, todos los años. Inactivo o dado de baja, no se aplica nunca. |
| D-153 | **Porcentaje y días de anticipación.** El porcentaje, entero de 1 a 99; los días de anticipación, enteros de 2 o más ("mayor a 1"). |
| D-154 | **Producto del descuento por expiración:** activo y expirable, empaquetado o fraccionado. |
| D-155 | **Estado del descuento por expiración**, calculado: "Activo" si algún lote vence en tantos días como la anticipación o menos; "Inactivo" si no. Se recalcula al cargar o descontar lotes, al modificar el descuento, al quitar lotes vencidos y al actualizarlo con la fecha (la tarea diaria del paso 15, que se ejecuta todos los días a las 00:00). Se crea inactivo. El estado guardado es el que se muestra y por el que se filtra; para aplicar el descuento se calcula con la fecha (D-165). |
| D-156 | **"Igual o menor"** (RNF-05) prevalece sobre "a menos días" de CU-90: un lote al que le faltan justo los días de anticipación ya activa el descuento. |
| D-157 | **Cantidad de un lote:** mayor a 0; entera, salvo en un fraccionado por peso, que admite hasta dos decimales (CU-91, en lugar del "número entero" del DSD de CO-104). Un empaquetado por peso se carga en paquetes enteros (D-20). |
| D-158 | **Fecha de vencimiento de un lote:** como mínimo, mañana. **Modificada por D-235:** como mínimo, hoy. |
| D-159 | **Unidades por cargar:** el stock del producto menos las unidades cargadas en lotes. `disminuirUnidadesTotales` y `aumentarUnidadesTotales` de los DSD de CO-104 y CO-105 se refieren a ese total por cargar, no al stock del producto. |
| D-160 | **Confirmar la carga de lotes** (`asociar_lotes`, CO-106): recibe la lista completa de lotes que quedó en la pantalla (lo agregado y lo quitado con CO-104 y CO-105), valida cada lote y que el total sea exactamente el stock, y reemplaza los lotes del descuento en una sola operación (**modificado por D-411:** compara por fecha y conserva los lotes que no cambian); si algo falla, quedan los lotes anteriores. Agregar y quitar un lote son pasos de la pantalla, sin guardar todavía. |
| D-161 | **Descontar unidades de los lotes** (`descontar_lotes`): desde el lote que vence primero, siguiendo con el siguiente; devuelve los lotes descontados (fecha y cantidad), que usa la propuesta del fraccionado (D-72). No puede descontar más de lo cargado. Actualiza el estado. |
| D-162 | **Lotes vencidos** (`quitar_lotes_vencidos`): un lote vence el día de su fecha (**modificado por D-235:** vence al terminar ese día y se elimina al día siguiente). Se elimina y sus unidades se descuentan del stock del producto (sin volver a descontarlas de los lotes). La tarea que lo ejecuta cada día va en el paso 15. |
| D-163 | **Baja de un descuento que participó en ventas.** Se permite: como la baja es lógica, el historial sigue apuntando al descuento y no se pierde la trazabilidad. Cambia CU-89, CO-100, CU-93 y RNF-05. |
| D-164 | **Un solo descuento por expiración vigente por producto:** no puede haber dos sin dar de baja; dado de baja el anterior, se admite uno nuevo y el anterior queda para el historial. Si se da de baja el producto, su descuento se da de baja con él (DEP-04, paso 2). |
| D-165 | **Porcentaje vigente** (`Descuento.porcentaje_vigente(producto, fecha)`): el mayor entre los descuentos por plazo vigentes en esa fecha que incluyen al producto y su descuento por expiración, si en esa fecha algún lote vence dentro de la anticipación; 0 si no hay ninguno (RNF-04). El descuento por expiración se evalúa con sus lotes y la fecha consultada, sin leer el estado guardado: así se aplica aunque la tarea diaria no haya corrido (medida de seguridad elegida por el autor). |
| D-166 | **Precio con descuento** (`Descuento.precio_con_descuento(producto, fecha)`): el precio de venta menos el porcentaje vigente, redondeado a centavos con redondeo comercial (la mitad sube, como D-68). Lo usan CU-96, CU-97 y ventas. |
| D-167 | **Estados y bajas.** Un descuento dado de baja no se modifica, no se activa ni desactiva y no carga lotes; dar de baja algo ya dado de baja se rechaza (como D-49). Activar exige que esté inactivo y desactivar, activo (CO-111 y CO-112). |
| D-168 | **Nombres de las operaciones** (traducidos de los DSD, como en inventario): `crear`, `modificar`, `dar_baja`, `activar`, `desactivar`, `aplica_en`, `asociar_lotes`, `unidades_por_cargar`, `actualizar_estado`, `descontar_lotes`, `calcular_propuesta_lotes`, `quitar_lotes_vencidos`, `Descuento.porcentaje_vigente` y `Descuento.precio_con_descuento`. Las que dependen del día reciben la fecha como dato. `modificar` y `activar`/`desactivar` devuelven el descuento. Los errores se informan en el dato que corresponde; los generales (total de lotes), sin dato. |
| D-169 | **Quitar de descuentos** (DEP-04), al darse de baja un producto: su descuento por expiración se da de baja (lógica, conservando sus lotes). Los descuentos por plazo no se modifican: la asociación con el producto se conserva, por trazabilidad. "Tachar" (CU-06 paso 3) significa que, en la lista de productos de un descuento por plazo, los dados de baja aparecen tachados (pantalla de consulta, paso 8). |
| D-170 | **Producto dado de baja:** no se le aplica ningún descuento (porcentaje vigente 0), aunque sus descuentos sigan vigentes. |
| D-171 | **Un descuento por plazo sin productos activos** sigue como está: darlo de baja lo decide el usuario. |
| D-172 | **Descontar unidades de los lotes** (DEP-07d): si el producto tiene un descuento por expiración sin dar de baja, se descuenta la cantidad de sus lotes desde el que vence primero; sin descuento, no se hace nada. Si hubiera menos unidades cargadas que las que se descuentan (no debería ocurrir, RNF-05), se descuenta lo cargado y la operación sigue con normalidad. |
| D-173 | **Lotes al fraccionar** (DEP-07c): si el paquete tiene descuento sin dar de baja, se descuentan los paquetes de sus lotes (con el mismo criterio de D-172). Responde nada si el fraccionado no tiene descuento sin dar de baja; una lista vacía si lo tiene pero no hay lotes descontados del paquete (carga manual); si no, la propuesta (D-72). |
| D-174 | **Descuentos del producto** (DEP-10): los nombres de los descuentos que no están dados de baja, activos o inactivos: primero los descuentos por plazo, ordenados por nombre, y después el de expiración. |
| D-175 | **Descuentos dados de baja:** ningún punto de contacto los toma en cuenta (no se dan de baja de nuevo, no se descuentan sus lotes, no se informan). |
| D-176 | **Cómo se prueba el paso 2:** pruebas unitarias de cada punto de contacto (`apps/descuentos/tests/test_servicios.py`), y las integraciones de inventario que dependían de estos puntos (CP-109, CP-124 y CP-127) se activan como pruebas reales con los dos módulos (D-52); solo se simula lo que todavía no existe (el pedido del descuento al dar de alta un expirable, DEP-07a, y pedidos, proveedores y reservas). |
| D-177 | **El producto de un descuento dado de baja no se controla.** Que el producto esté activo y sea expirable (D-154) y que no tenga otro descuento vigente (D-164) se controla al guardar un descuento sin dar de baja. Uno dado de baja queda para el historial, y se da de baja justamente cuando el producto deja de estar activo (inventario marca el producto antes de avisar a descuentos). Lo mostró CP-109 al implementar: la baja de un producto con descuento por expiración fallaba. |
| D-178 | **Descontar unidades de los lotes** (DEP-07d) devuelve los lotes descontados, como pares (fecha de vencimiento, cantidad), o una lista vacía si no descontó nada, en lugar de "nada": así lo reutiliza DEP-07c. Inventario no usa lo que devuelve. |
| D-234 | **Pedido de la carga de lotes (DEP-07b, redefinido como DEP-07a, D-216).** El modelo de inventario ya no avisa a descuentos cuando aumenta el stock de un expirable: el aumento se completa y las unidades nuevas quedan por cargar (`unidades_por_cargar`) hasta que se carguen. La carga la pide la pantalla que provocó el aumento, con `solicitar_carga_de_lotes(usuario, producto)`, que devuelve la dirección de la ventana de carga de lotes del producto o `None` si no corresponde (sin descuento por expiración sin dar de baja, sin el permiso o sin unidades por cargar). La carga automática se inicia en tres casos: al confirmar la llegada de un pedido (CU-103, módulo de pedidos; varios productos, ventanas en cadena), al crear el descuento de un producto con stock (pasos 9 y 10) y al fraccionar, si el fraccionado tiene descuento (DEP-07c). La ventana de carga se implementa en los pasos 11b y 11c. Modifica D-77 y D-180 en el documento de inventario: solo la disminución se sigue revisando al guardar. |
| D-235 | **Vencimiento de un lote** (decisión del autor, 22/10/2026). La fecha de vencimiento puede ser hoy (modifica D-158). Un lote vence al terminar el día de su fecha: ese día todavía cuenta para aplicar el descuento y se elimina, con sus unidades, al día siguiente (un lote que vence el 24/10 se elimina el 25/10; modifica D-162). Un lote con fecha anterior no cuenta para aplicar el descuento ni para su estado, aunque la tarea diaria todavía no lo haya eliminado. |
| D-260 | **Cantidades de la propuesta de lotes** (corrección del paso 11c-2, aprobada por el autor el 23/10/2026). Cada cantidad de la propuesta (paquetes descontados × contenido del paquete, D-72) se deja con dos decimales, como los lotes (D-157). Al multiplicar dos valores leídos de la base, que tienen dos decimales, quedaban cuatro (`500.0000`): el valor era correcto, pero el lote no se podía guardar y la carga mostraba Asegúrese de que no haya más de 2 decimales. Pasaba cuando un lote del paquete se descontaba entero; lo encontró el autor al probar (lotes de 5 y 30 paquetes, fraccionando 6). |
| D-269 | **Lotes de un descuento dado de baja** (respuesta del autor, 23/10/2026). Se conservan solo como registro y no pueden afectar al sistema de ninguna forma: no aplican el descuento ni cambian el precio, no se cargan ni se modifican (D-167), no se descuentan por una venta, una disminución de stock o un fraccionamiento (D-175), y al vencerse no se eliminan ni descuentan unidades del stock del producto (`quitar_lotes_vencidos` y `descontar_lotes` no hacen nada si el descuento está dado de baja). Un descuento nuevo del mismo producto empieza sin lotes. La tarea diaria del paso 15 solo procesa los descuentos que no están dados de baja. |
| D-275 | **Correo a los clientes** (RNF-07; aclaración del autor, 23/10/2026). Son dos cosas distintas: las notificaciones dentro del sistema, para el personal de la ferretería, informan lo que pasa en el sistema (los anuncios de `operacion_realizada`); el correo a los clientes registrados, que no usan el sistema, avisa que un descuento entró en vigencia. El correo queda para el módulo de clientes: podrá enviarse a partir de los anuncios de inicio de un descuento (D-277). |
| D-276 | **Tarea diaria** `revisar_descuentos` (respuestas del autor, 23/10/2026), todos los días a las 00:00 (hora de Buenos Aires), cuando cambia el día: reemplaza a la tarea anterior, que llamaba a un método que ya no existe. Para cada descuento por expiración que no está dado de baja (D-269): quita los lotes vencidos, descontando sus unidades del stock (D-162, D-235), y recalcula el estado. Si un descuento falla, se registra, se anuncia la falla y la tarea sigue con los demás. |
| D-277 | **Anuncios de la tarea** (respuesta del autor, 23/10/2026). Se anuncian sin usuario: lo hace el sistema, y las notificaciones lo mostrarán como "Operación del Sistema". Solo se anuncia lo que cambia: "Vencimiento de lotes" cuando se eliminan lotes vencidos (detalle: "Descuento": N unidades vencidas de "Producto"); "Inicio de descuento por expiración" o "Fin de descuento por expiración" cuando su estado cambia; "Inicio de descuento por plazo" el día en que empieza la vigencia de un plazo activo y no dado de baja, y "Fin de descuento por plazo" el día siguiente al último. El detalle de los inicios y fines es el nombre del descuento. Los cambios de estado que provoca una operación del usuario (cargar lotes, modificar la anticipación) no se anuncian aparte: ya se anuncia esa operación. |
| D-278 | **Reposición por vencimiento** (respuesta del autor, 23/10/2026): si las unidades vencidas dejan el producto bajo su umbral, se inicia la reposición automática (DEP-05), como en cualquier disminución de stock. |
| D-279 | **Admin** (respuesta del autor: igual que el de inventario). Herramienta de respaldo durante el desarrollo: los descuentos por plazo y por expiración se consultan y se les modifican solo el nombre y el porcentaje; no se dan de alta ni se borran desde el admin, y la baja se hace con la acción "Dar de baja", que usa la operación del modelo. Los lotes solo se consultan. |
| D-280 | **poblar_inventario** (respuestas del autor, 23/10/2026). Son expirables los productos que tiene sentido que venzan: Latex interior, Esmalte sintetico, Barniz marino, Diluyente, Bolsa de cemento y Bolsa de cal (y sus fraccionados). Deja dos o tres productos no fraccionables dados de baja directamente en la base, sin pasar por la baja, que todavía no funciona en el sistema real (D-141). Con --limpiar borra también los descuentos (dependen de los productos) y lo informa. |
| D-281 | **poblar_descuentos** (respuesta del autor, 23/10/2026), como poblar_inventario: carga los descuentos por plazo del catálogo (alguno desactivado, alguno que cruza el fin de año y alguno con un producto dado de baja) y descuentos por expiración sobre algunos productos expirables (no todos), con lotes cargados con fechas a partir de hoy: alguno activo, alguno inactivo y alguno con unidades sin cargar. Usa las operaciones del modelo, con una semilla fija; no duplica si se ejecuta de nuevo, y con --limpiar borra los descuentos antes de cargar. |
| D-329 | **Opciones en la base** (respuesta del autor, 27/10/2026). Django guarda los atributos con opciones como texto común, no como el enum del modelo relacional, y las opciones solo se controlaban en la validación: escribiendo directamente en la base, se aceptaba cualquier texto. Es el mismo hueco que se encontró en ventas (D-327). El estado del descuento (`estado_desc`) tiene además una restricción en la base que admite solo "Activo" e "Inactivo". |
| D-333 | **Reparto de las unidades entre los descuentos** (respuestas del autor del módulo de ventas, 27/10/2026; detalla D-303). La función `repartir_en_descuentos(producto, cantidad, fecha)`, en `apps/descuentos/servicios.py`, devuelve las partes de la cantidad como pares (descuento o ninguno, cantidad), primero la de mayor porcentaje y como mucho dos. Se aplican los descuentos por plazo que se aplican en la fecha y el descuento por expiración no dado de baja del producto; a un producto dado de baja no se le aplica ninguno. El descuento por expiración se evalúa con los lotes y la fecha, no con su estado guardado, y alcanza solo a las unidades de los lotes que vencen desde la fecha hasta tantos días como la anticipación (los vencidos no cuentan), contadas como las primeras de la cantidad. Si el porcentaje de la expiración es mayor o igual que el del mejor plazo (en el empate predomina la expiración), las unidades de esos lotes llevan la expiración y el resto el mejor plazo, o ninguno; si es menor, todas llevan el plazo. Entre dos plazos con el mismo porcentaje se aplica el creado primero. |
| D-340 | **La carga de lotes bloquea el producto** (respuesta del autor, 28/10/2026; completa D-160). `asociar_lotes` hace todo en una sola transacción: bloquea el producto (`select_for_update`, como la venta, D-332), lee su stock de la base (no el del producto leído antes) y recién entonces valida los lotes, compara el total y los reemplaza. Si se está registrando una venta del producto, la carga espera a que termine y se compara con el stock que dejó; si se está cargando, la venta espera y descuenta de los lotes nuevos. Sin el bloqueo, una carga confirmada durante una venta dejaba lotes que sumaban más que el stock. |
| D-342 | **Lotes vencidos y ventas** (respuesta del autor, 28/10/2026). La tarea diaria (D-276) y la venta (D-336) eliminan los lotes vencidos, y la tarea no bloquea el producto. No se corrige: la tarea corre a las 00:00, cuando el negocio está cerrado y no se registran ventas. Por eso no tiene caso de prueba. |
| D-375 | **(Deja de valer: D-1308, 27/11/2026, en el documento del modelo de ventas: ya no se devuelve nada a los lotes.)** **Devolver unidades a los lotes** (respuestas del autor, 28/10/2026, paso 8 de ventas; opción a). `devolver_unidades_a_lotes(producto, lotes)`, en `apps/descuentos/servicios.py`, recibe el producto y los lotes que se le descontaron, como pares (fecha de vencimiento, cantidad), y se los devuelve al descuento por expiración vigente del producto (el que no está dado de baja): suma la cantidad al lote de esa fecha o, si ya no existe, lo crea, aunque la fecha ya haya pasado (lo elimina después la venta siguiente o la tarea diaria, D-336, D-276); y recalcula el estado del descuento. Si el producto no tiene un descuento vigente, no hace nada: solo vuelve el stock (los lotes de un descuento dado de baja se conservan como registro, D-269). No cambia el stock: lo devuelve quien la llama. La carga de lotes (`asociar_lotes`) vence primero las órdenes pasadas de plazo (`vencer_cobros_pendientes`, D-371). |
| D-410 | **Una sola fecha por lote en cada descuento** (CU-91 paso 3; respuestas del autor, 07/11/2026). Un descuento por expiración no puede tener dos lotes con la misma fecha de vencimiento: la base lo impide con una restricción sobre el descuento y la fecha, y la carga lo controla (D-412). Dos descuentos distintos sí pueden tener lotes con la misma fecha. Así, dentro de su descuento, la fecha identifica al lote (D-411). Cambia el modelo relacional. |
| D-411 | **La carga de lotes conserva los lotes que no cambian** (CO-106; propuesta del autor, 07/11/2026; cambia D-160 en cómo se guardan los lotes). `asociar_lotes` ya no borra todos los lotes para crearlos de nuevo. En una sola transacción, con el producto bloqueado y su stock leído de la base (D-340): valida cada lote de la lista recibida, también los que no cambian (un lote vencido que todavía no se eliminó rechaza la carga, como antes); controla que no haya fechas repetidas (D-412) y que el total sea el stock; y recién entonces compara por fecha con los lotes guardados. Con la misma fecha y la misma cantidad, el lote no se toca; con la misma fecha y otra cantidad, se actualiza la cantidad; una fecha guardada que no está en la lista elimina ese lote; una fecha de la lista que no está guardada crea un lote. Después recalcula el estado. Si algo falla, no cambia ningún lote. Devuelve los lotes del descuento como quedaron. Así, un lote que no cambia conserva su identidad: las reservas van a depender de él (CU-126). |
| D-412 | **Fechas repetidas en la carga** (respuesta del autor, 07/11/2026, opción b). Si la lista que recibe `asociar_lotes` tiene dos lotes con la misma fecha de vencimiento, la carga se rechaza con el error general Hay dos lotes con la misma fecha de vencimiento. y no cambia nada. Sumar las cantidades de una misma fecha (CU-91 paso 3) le corresponde a la pantalla, que ya lo hace (D-238, D-258). |
| D-455 | **Cuándo se pide la notificación de una promoción** (CU-112 paso 1; RNF-06; respuestas del autor, 07/11/2026). Descuentos le pide a clientes que notifique la promoción (el punto de contacto `notificar_promocion`, D-460) cada vez que un descuento empieza a aplicarse. **Por plazo:** cuando pasa a aplicarse: el día de inicio (la tarea diaria), al darlo de alta si se aplica ese día y al activarlo dentro de sus fechas, también al reactivarlo. **Por expiración:** cuando queda dentro de la anticipación un lote que antes no estaba, o un lote que ya estaba suma unidades (son más unidades para reservar, como indicó el autor): al pasar los días (la tarea diaria), al cargar lotes y al modificar los días de anticipación. Los lotes se comparan por su fecha de vencimiento (D-410). Desactivar, una carga sin cambios o con menos unidades, o modificar solo el nombre o el porcentaje no la piden. |
| D-502 | **Un descuento aplicado en una reserva pendiente** (paso 10b de ventas; respuesta del autor del 07/11/2026). No se puede dar de baja un descuento (por plazo o por expiración) aplicado en un item de una reserva pendiente, ni desactivar un descuento por plazo en esa situación: &quot;No se puede dar de baja el descuento: está aplicado en una reserva pendiente.&quot; / &quot;No se puede desactivar el descuento: está aplicado en una reserva pendiente.&quot; Lo controla el modelo, con el punto de contacto de ventas `descuento_en_reserva_pendiente(descuento)`. Las reservas anuladas o confirmadas no cuentan. |
| D-701 | **Los días de anticipación, hasta 4.380** (respuestas del autor, 12/11/2026; completa D-153). Los días de anticipación de un descuento por expiración son enteros de 2 a 4.380 (doce años): uno mayor se rechaza con &quot;Los días de anticipación no pueden superar 4.380.&quot; al crear y al modificar. Los días de anticipación y el día y el mes de inicio y de finalización de un descuento por plazo quedan como enteros chicos en la base (`PositiveSmallIntegerField`, hasta 32.767), aunque el modelo relacional dice `integer`: decisión del autor; el modelo relacional se corrige en el TF. |
| D-705 | **Valores por defecto del descuento** (respuesta del autor, 12/11/2026; como D-704 en inventario). `estado_desc` es &quot;Activo&quot; por defecto y `baja` es falso. Las dos altas cargan el estado (el descuento por plazo, &quot;Activo&quot;; el de expiración, &quot;Inactivo&quot;, D-155) y un descuento nuevo nunca está dado de baja, así que no cambian lo que hace el sistema; el modelo relacional los agrega. |
| D-725 | **Crear un descuento por expiración para un producto con lotes** (decisión del autor, 13/11/2026; modifica D-155 en el alta y lo que D-705 dice del estado inicial). Como los lotes ya son del producto, el descuento nace conociéndolos: al crearlo, su estado se calcula con los lotes del producto y la fecha. Si alguno vence dentro de la anticipación, nace &quot;Activo&quot; y se pide la notificación de la promoción (D-455), como cuando una carga mete un lote en la anticipación; si no, &quot;Inactivo&quot;, como antes. |
| D-726 | **La tarea diaria de descuentos ya no quita lotes** (decisión del autor, 13/11/2026; modifica D-276 y D-277). `revisar_descuentos` sigue a las 00:00: para cada descuento por expiración no dado de baja recalcula el estado con la fecha (un lote de fecha pasada ya no cuenta, D-165), anuncia el inicio o el fin si cambió y pide la notificación si entró un lote en la anticipación (D-455); los plazos, igual. Los lotes vencidos los quita la tarea de inventario a las 00:05 (D-719, en el documento del modelo de inventario). Si un descuento falla, se registra en el log y se sigue con los demás. |
| D-727 | **Admin y datos de ejemplo sin lotes** (decisión del autor, 13/11/2026). El admin de descuentos ya no muestra los lotes (pasan al de inventario, D-720). `poblar_descuentos` ya no crea lotes: crea los descuentos por expiración sobre algunos productos expirables que ya tienen sus lotes (los carga `poblar_inventario`, D-721), con anticipaciones elegidas para que haya alguno activo y alguno inactivo; `--limpiar` borra los descuentos, no los lotes. |
| D-728 | **Los casos que cambian en este documento** (D-723). Pasan al documento del modelo de inventario, con el mismo número: CP-312 a CP-321, CP-323 a CP-329, CP-341 a CP-348, CP-493, CP-507, CP-508, CP-525, CP-529, CP-629 a CP-631, CP-738 a CP-740 y CP-805 a CP-809. Se reescriben acá: CP-509 y CP-510 (D-713, D-725: un descuento dado de baja no cambia los lotes; uno nuevo usa los del producto), CP-521, CP-524 y CP-527 (D-726), CP-528 (D-727), CP-534 y CP-535 (D-727), y CP-536 (D-721: limpiar el inventario lo vuelve a cargar con sus lotes; encontrado al escribir las pruebas). Del documento de pantallas de descuentos se reescribe CP-519: después de la baja, el descuento nuevo usa los lotes que el producto conserva (D-713, D-725). Casos nuevos: CP-1323 (el punto de contacto, D-717) y CP-1324 (D-725). En los demás, donde la precondición dice que el descuento tiene lotes, se lee que su producto los tiene; el resultado esperado no cambia. |
| D-757 | **poblar_inventario carga el catálogo de artículos** (pedido del autor, 13/11/2026; modifica D-280 y D-721). Los productos salen del archivo `apps/inventario/management/articulos_ferreteria.md` (1000 artículos), en su orden, en lugar del catálogo inventado del comando. De cada artículo se toman el nombre, el precio de compra, si es fraccionable, la cantidad por paquete (las unidades o los kilos, sin la abreviatura), el tipo de medición, si es expirable, la categoría (sin subcategorías: 16 categorías), el modelo, el tamaño y la marca; si ya existe una categoría, una marca, un modelo o un tamaño con el mismo nombre en otras mayúsculas, se usa ese, porque la base no admite dos nombres que solo difieren en mayúsculas (aprobado por el autor, 13/11/2026). El código es el del archivo sin el guion (TOR-0063 → TOR0063), porque el sistema solo admite letras mayúsculas y números, y el fraccionado lleva el mismo código con una F al final (TOR0063F). El stock, el umbral mínimo y la cantidad de reposición, que el archivo no tiene, se eligen al azar con la semilla fija, para que haya productos sin stock, con stock bajo y con stock ideal. Los lotes de los expirables con stock se cargan como dice D-721, salvo que ahora un solo producto (el primer expirable con más de un lote) queda con unidades por cargar, para ver el aviso; todos los demás quedan con todas sus unidades cargadas (pedido del autor, 13/11/2026; modifica D-721 y cambia lo esperado de CP-1321). Ya no deja productos dados de baja (respuesta del autor). `--cantidad N` carga los primeros N artículos del archivo (sin la opción, los 1000); repetirlo no duplica y `--limpiar` funciona como siempre. |
| D-758 | **poblar_descuentos: al menos 30 descuentos** (pedido del autor, 13/11/2026; modifica D-281 y D-727). El catálogo de descuentos por plazo pasa a tener 15 (alguno desactivado y alguno que cruza el fin de año; ya ninguno tiene un producto dado de baja, porque el inventario no los tiene: D-757). Los descuentos por expiración son 15, sobre los primeros productos expirables que tienen lotes (no todos los expirables tienen uno), con anticipaciones elegidas para que haya alguno activo y alguno inactivo. El resto, como siempre: las operaciones del modelo, la semilla fija, repetirlo no duplica y `--limpiar` borra los descuentos antes de cargar. |
| D-912 | **La limpieza de los casos** (respuestas 225 y 227 del autor, 16/11/2026; como D-908 en inventario). Pasan a ser pasos del caso que queda, que sigue probando lo que decían las decisiones de los que salen: CP-337 a CP-336 (el precio con descuento que cae justo en medio centavo) y CP-510 a CP-1324 (el descuento nuevo de un producto que ya tuvo uno, ahora dado de baja: usa sus lotes). Los pares &quot;datos inválidos / valores límite válidos&quot; quedan separados (respuesta 227). |
| D-914 | **Las pruebas de caja blanca** (respuestas 228 a 232 del autor, 16/11/2026; como D-910 en inventario). Se analizan las operaciones más complejas del módulo: el alta de un descuento por plazo, activarlo y desactivarlo, la modificación (por plazo y por expiración), el alta del descuento por expiración (manual y automática), la baja, el reparto de las unidades entre los descuentos, la tarea diaria y lo que hace descuentos en la carga de lotes. Para cada una se listan sus decisiones, de la vista al modelo, se cuentan sus caminos independientes y se verifica, con la cobertura de cada prueba, qué caso recorre cada camino. Se escribe un caso solo por cada camino que ningún caso recorre, con el resultado esperado de la documentación. El análisis está en la sección 6. |
| D-915 | **Un descuento dado de baja mientras tanto** (encontrado por la caja blanca; respuesta 228 del autor, 16/11/2026; como D-531 y D-911 en inventario). Modificar (un plazo o un descuento por expiración), activar y desactivar guardaban el descuento leído antes: si otro usuario lo daba de baja en el medio, la operación se hacía y el descuento volvía a quedar activo. Deben rechazarse: el descuento se bloquea y se vuelve a leer, y si está dado de baja se informa &quot;El descuento está dado de baja.&quot;, sin cambiar nada. La baja también bloquea y vuelve a leer el descuento: si otro lo modificó mientras tanto, se da de baja con sus datos nuevos, sin volver a los viejos. En las pantallas, la modificación vuelve al formulario con el error, sin recargar; activar y desactivar recargan con ese mensaje arriba de la lista. Lo mismo en el alta de un descuento por plazo (respuesta 233 del autor): se controlaba la baja de los productos leídos antes, así que un producto dado de baja mientras tanto quedaba en el descuento; ahora los productos se bloquean y se vuelven a leer, y si alguno está dado de baja el alta se rechaza. |
| D-939 | **El reparto con los lotes reservados** (reserva pasiva, paso 2, D-928 en el documento del modelo de ventas; respuesta 295). En `repartir_en_descuentos` (D-333), el descuento por expiración alcanza solo a las unidades no reservadas de los lotes dentro de la anticipación: de cada lote se restan sus unidades reservadas por las reservas pendientes con descuento por expiración (`unidades_reservadas_por_lote`, D-930 en ventas). Las reservas por plazo no ocupan lotes (respuesta 315). |

---

## 3. Casos de prueba

### 1. Alta de descuento por plazo

#### CP-282 — Alta válida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-282)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta válida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta de un descuento por plazo registre sus datos, lo deje activo y sin baja, y le asocie los productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 pasos 5-7; CO-97 (postcondiciones); DSD CO-97; MR Descuento, DescPorPlazo, Producto_DescPlazo; D-147, D-148</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta el descuento por plazo &quot;Verano&quot;, 20 %, del 01/01 al 31/03, sobre TOR001 y TOR002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El descuento queda registrado con esos datos, estado &quot;Activo&quot;, sin baja, y con TOR001 y TOR002 asociados.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-283 — Datos obligatorios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-283)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos obligatorios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace el alta si falta un dato obligatorio o el nombre supera los 50 caracteres, informando el error en ese dato.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 paso 5 y excepción 5; CO-97 (precondiciones); DSD CO-97; MR Descuento; D-149</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00).</td></tr>
<tr><th rowspan="8" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta el descuento con el nombre vacío.</td></tr><tr><td>2</td><td>Lo mismo, con un nombre de 51 caracteres.</td></tr><tr><td>3</td><td>Lo mismo, sin porcentaje.</td></tr><tr><td>4</td><td>Lo mismo, sin día de inicio.</td></tr><tr><td>5</td><td>Lo mismo, sin mes de inicio.</td></tr><tr><td>6</td><td>Lo mismo, sin día de finalización.</td></tr><tr><td>7</td><td>Lo mismo, sin mes de finalización.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada paso informa el error en el dato que falta o es inválido. No se registra ningún descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-284 — Porcentaje fuera de rango o no entero

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-284)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Porcentaje fuera de rango o no entero</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace un porcentaje que no sea un entero entre 1 y 99.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 paso 5 y excepción 5b; CO-97 (precondiciones)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta el descuento con porcentaje 0.</td></tr><tr><td>2</td><td>Lo mismo, con 100.</td></tr><tr><td>3</td><td>Lo mismo, con 10,5.</td></tr><tr><td>4</td><td>Lo mismo, con -5.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada paso informa el error en el porcentaje. No se registra ningún descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-285 — Porcentaje en los límites

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-285)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Porcentaje en los límites</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se admitan los porcentajes 1 y 99.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 paso 5</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta el descuento con porcentaje 1.</td></tr><tr><td>2</td><td>Lo mismo, con 99.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos el descuento queda registrado con el porcentaje indicado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-286 — Fechas inexistentes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-286)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fechas inexistentes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace una fecha de inicio o de finalización que no existe, informando el error en el día o en el mes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 paso 5 y excepción 5b; CO-97 (precondiciones); DSD CO-97; D-148, D-151</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00).</td></tr>
<tr><th rowspan="9" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta el descuento con inicio el 31/04.</td></tr><tr><td>2</td><td>Lo mismo, con inicio el 30/02.</td></tr><tr><td>3</td><td>Lo mismo, con inicio el 32/01.</td></tr><tr><td>4</td><td>Lo mismo, con inicio el 0/01.</td></tr><tr><td>5</td><td>Lo mismo, con inicio el 15/13.</td></tr><tr><td>6</td><td>Lo mismo, con inicio el 15/0.</td></tr><tr><td>7</td><td>Lo mismo, con finalización el 31/06.</td></tr><tr><td>8</td><td>Lo mismo, con finalización el 15/13.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 4: error en el día de inicio. Pasos 5 y 6: en el mes de inicio. Paso 7: en el día de finalización. Paso 8: en el mes de finalización. No se registra ningún descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-287 — Fechas válidas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-287)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fechas válidas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se admitan el 29/02, los rangos que cruzan el fin de año y un rango de un solo día.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 paso 5; D-151</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta el descuento del 29/02 al 15/03.</td></tr><tr><td>2</td><td>Lo mismo, del 01/12 al 02/10.</td></tr><tr><td>3</td><td>Lo mismo, del 01/12 al 31/01.</td></tr><tr><td>4</td><td>Lo mismo, del 15/05 al 15/05.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada paso el descuento queda registrado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-288 — Sin productos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-288)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin productos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace el alta sin productos, informando el error en los productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 paso 6 y excepción 6; CO-97 (precondiciones)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta el descuento sin productos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa el error en los productos. No se registra ningún descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-289 — Producto dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-289)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Producto dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda asociar un producto dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-87 (precondición: productos activos)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00). TOR002 está dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta el descuento sobre TOR001 y TOR002.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa el error en los productos. No se registra ningún descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Modificación de descuento por plazo

#### CP-290 — Modificación válida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-290)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificación válida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se modifiquen el nombre y el porcentaje, sin cambiar las fechas ni los productos, y que la operación devuelva el descuento.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-88 pasos 2-5; CO-99 (postcondiciones); DSD CO-99; D-168</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00). Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar &quot;Verano&quot; con el nombre &quot;Verano 2027&quot; y 35 %.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Devuelve el descuento. Queda &quot;Verano 2027&quot;, 35 %, del 01/01 al 31/03, sobre TOR001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-291 — Datos inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-291)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace un nombre vacío o un porcentaje vacío, fuera de rango o no entero, sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-88 paso 4 y excepción 4; CO-99 (precondiciones); DSD CO-99</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00). Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre TOR001.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar con el nombre vacío.</td></tr><tr><td>2</td><td>Lo mismo, sin porcentaje.</td></tr><tr><td>3</td><td>Lo mismo, con porcentaje 0.</td></tr><tr><td>4</td><td>Lo mismo, con 100.</td></tr><tr><td>5</td><td>Lo mismo, con 12,5.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada paso informa el error en el dato inválido. El descuento sigue &quot;Verano&quot;, 20 %.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-292 — Un descuento dado de baja no se modifica

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-292)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un descuento dado de baja no se modifica</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda modificar un descuento por plazo dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-167</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00). Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre TOR001. &quot;Verano&quot; está dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar &quot;Verano&quot; con el nombre &quot;Otro&quot; y 35 %.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza. El descuento sigue &quot;Verano&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. Activar y desactivar descuento por plazo

#### CP-293 — Desactivar y activar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-293)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Desactivar y activar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que desactivar un descuento activo lo deje inactivo y activarlo lo vuelva a activo, devolviendo el descuento.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-98 paso 2; CU-99 paso 2; CO-111; CO-112; DSD CO-111 y CO-112</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00). Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desactivar &quot;Verano&quot;.</td></tr><tr><td>2</td><td>Activar &quot;Verano&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: devuelve el descuento, que queda &quot;Inactivo&quot;. Paso 2: devuelve el descuento, que queda &quot;Activo&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-294 — Activar un activo o desactivar un inactivo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-294)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Activar un activo o desactivar un inactivo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace activar un descuento ya activo o desactivar uno ya inactivo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-111 y CO-112 (precondiciones); D-167</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00). Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre TOR001.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Activar &quot;Verano&quot; (activo).</td></tr><tr><td>2</td><td>Desactivarlo.</td></tr><tr><td>3</td><td>Volver a desactivarlo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 3: se rechazan. Al final el descuento queda &quot;Inactivo&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-295 — Un descuento dado de baja no cambia de estado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-295)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un descuento dado de baja no cambia de estado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda activar ni desactivar un descuento por plazo dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-167</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00). Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre TOR001. &quot;Verano&quot; está dado de baja (en el paso 1, estando inactivo).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Activar &quot;Verano&quot;.</td></tr><tr><td>2</td><td>Desactivar &quot;Verano&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos pasos se rechazan y el estado no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. Baja de descuento por plazo

#### CP-296 — Baja lógica

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-296)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Baja lógica</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la baja sea lógica: el descuento conserva sus datos y sus productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-89 paso 4; CO-101 (postcondición); DSD CO-101; MR Descuento.baja; D-150, D-163</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00). Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja &quot;Verano&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Verano&quot; queda dado de baja, con sus datos y TOR001 asociado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-297 — Ya dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-297)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ya dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace dar de baja un descuento ya dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-49, D-167</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00). Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre TOR001. &quot;Verano&quot; está dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja &quot;Verano&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 5. Vigencia del descuento por plazo

#### CP-298 — Se aplica dentro de su rango, todos los años

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-298)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Se aplica dentro de su rango, todos los años</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica en qué fechas se aplica un descuento por plazo activo: dentro del rango (con los dos extremos), en cualquier año, y también si el rango cruza el fin de año.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04; CU-87 (postcondición); CU-98 paso 3; D-151, D-152</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00). Existen descuentos activos sobre TOR001 del 10/03 al 20/03 y del 01/12 al 31/01.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar si el del 10/03 al 20/03 se aplica el 10/03/2026, el 20/03/2026, el 09/03/2026, el 21/03/2026 y el 15/03/2031.</td></tr><tr><td>2</td><td>Consultar si el del 01/12 al 31/01 se aplica el 15/12/2026, el 15/01/2027, el 15/06/2026, el 30/11/2026 y el 01/02/2027.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: sí, sí, no, no, sí. Paso 2: sí, sí, no, no, no.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-299 — Inactivo o dado de baja no se aplica

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-299)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Inactivo o dado de baja no se aplica</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un descuento por plazo inactivo o dado de baja no se aplique aunque la fecha esté dentro de su rango.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04; CU-99 paso 3; D-152</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00). Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desactivar &quot;Verano&quot; y consultar si se aplica el 15/02/2026.</td></tr><tr><td>2</td><td>Lo mismo, dándolo de baja (con los datos iniciales).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos casos no se aplica.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 6. Alta de descuento por expiración

#### CP-300 — Alta válida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-300)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta válida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta registre los datos del descuento, lo asocie al producto, sin baja y sin lotes, e inactivo hasta que tenga un lote próximo a vencer.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90 pasos 4-5; CU-119 pasos 4-5; CO-102 y CO-135 (postcondiciones); DSD CO-102 y CO-135; MR DescPorExpiracion; D-147, D-155</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, stock 30, precio de venta 2240,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta el descuento por expiración &quot;Vencimiento latex&quot;, 25 %, 10 días de anticipación, para LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Queda registrado con esos datos, asociado a LAT004, sin baja, sin lotes y en estado &quot;Inactivo&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-301 — Fraccionado expirable

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-301)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fraccionado expirable</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un producto fraccionado expirable también admita un descuento por expiración.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90 (precondición); CU-119 paso 2; D-154</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable CEM001 (por peso, fraccionable) con su fraccionado expirable CEM001F.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta un descuento por expiración (30 %, 5 días) para CEM001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El descuento queda asociado a CEM001F.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-302 — Datos inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-302)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechacen un nombre vacío o de más de 50 caracteres, un porcentaje vacío, fuera de rango o no entero, y unos días de anticipación vacíos, menores a 2 o no enteros, informando el error en ese dato.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90 y CU-119 paso 4, excepciones 4a y 4b; CO-102 y CO-135 (precondiciones); DSD CO-102 y CO-135; D-153</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, stock 30, precio de venta 2240,00).</td></tr>
<tr><th rowspan="11" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta el descuento para LAT004 con el nombre vacío.</td></tr><tr><td>2</td><td>Lo mismo, con 51 caracteres.</td></tr><tr><td>3</td><td>Lo mismo, sin porcentaje.</td></tr><tr><td>4</td><td>Lo mismo, con porcentaje 0.</td></tr><tr><td>5</td><td>Lo mismo, con 100.</td></tr><tr><td>6</td><td>Lo mismo, con 2,5.</td></tr><tr><td>7</td><td>Lo mismo, sin días de anticipación.</td></tr><tr><td>8</td><td>Lo mismo, con 1 día.</td></tr><tr><td>9</td><td>Lo mismo, con 0 días.</td></tr><tr><td>10</td><td>Lo mismo, con 2,5 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada paso informa el error en el dato inválido. No se registra ningún descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-303 — Días de anticipación mínimos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-303)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Días de anticipación mínimos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se admitan 2 días de anticipación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90 paso 4; D-153</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, stock 30, precio de venta 2240,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta el descuento para LAT004 con 2 días de anticipación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El descuento queda registrado con 2 días.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-304 — Producto no admitido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-304)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Producto no admitido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace el alta sin producto, para un producto no expirable o para uno dado de baja, informando el error en el producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-119 paso 4 y excepción 4b; CO-102 y CO-135 (precondiciones); DSD CO-135; D-154</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, stock 30, precio de venta 2240,00). Existe además TOR001 (no expirable).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta el descuento sin producto.</td></tr><tr><td>2</td><td>Lo mismo, para TOR001.</td></tr><tr><td>3</td><td>Lo mismo, para LAT004 dado de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada paso informa el error en el producto. No se registra ningún descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-305 — Un solo descuento vigente por producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-305)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un solo descuento vigente por producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un producto no pueda tener dos descuentos por expiración sin dar de baja, y que dado de baja el anterior se admita uno nuevo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR DescPorExpiracion (producto_unico); CO-134 y CO-135 (precondiciones); RNF-05; D-164</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, stock 30, precio de venta 2240,00). Existe su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta otro descuento por expiración para LAT004.</td></tr><tr><td>2</td><td>Dar de baja &quot;Vencimiento latex&quot; y repetir el paso 1.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se informa el error en el producto. Paso 2: el nuevo descuento queda registrado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 7. Modificación de descuento por expiración

#### CP-306 — Modificación válida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-306)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificación válida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se modifiquen el nombre, el porcentaje y los días de anticipación, devolviendo el descuento.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92 pasos 2-5; CO-108 (postcondiciones); DSD CO-108; D-168</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, stock 30, precio de venta 2240,00). Existe su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar &quot;Vencimiento latex&quot; con &quot;Vto latex&quot;, 40 % y 15 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Devuelve el descuento. Queda &quot;Vto latex&quot;, 40 %, 15 días.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-307 — La nueva anticipación actualiza el estado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-307)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La nueva anticipación actualiza el estado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la nueva anticipación abarca un lote que antes quedaba fuera, el descuento pase a estar activo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92 secuencia alternativa 5; CO-108 (postcondición de estado); D-155, D-156</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, stock 30, precio de venta 2240,00). Existe su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes. Tiene un lote de 30 unidades que vence en 12 días.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar su estado.</td></tr><tr><td>2</td><td>Modificarlo con 12 días de anticipación (mismo nombre y porcentaje) y consultar su estado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Inactivo&quot;. Paso 2: &quot;Activo&quot; (faltan 12 días, igual a la anticipación).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-308 — Datos inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-308)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechacen datos inválidos sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92 paso 4 y excepción 4; CO-108 (precondiciones); DSD CO-108; D-153</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, stock 30, precio de venta 2240,00). Existe su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar con el nombre vacío.</td></tr><tr><td>2</td><td>Lo mismo, con porcentaje 100.</td></tr><tr><td>3</td><td>Lo mismo, con 1 día.</td></tr><tr><td>4</td><td>Lo mismo, sin días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada paso informa el error en el dato inválido. El descuento sigue con 25 % y 10 días.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-309 — Un descuento dado de baja no se modifica

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-309)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un descuento dado de baja no se modifica</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda modificar un descuento por expiración dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-167</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, stock 30, precio de venta 2240,00). Existe su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes. Está dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar &quot;Vencimiento latex&quot; con &quot;Otro&quot;, 30 % y 5 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 8. Baja de descuento por expiración

#### CP-310 — Baja lógica

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-310)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Baja lógica</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la baja sea lógica y conserve los lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-93 paso 2; RNF-05; D-163, D-164</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, stock 30, precio de venta 2240,00). Existe su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes. Tiene un lote de 30 unidades que vence en 60 días.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja &quot;Vencimiento latex&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Queda dado de baja y conserva su lote.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-311 — Ya dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-311)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ya dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace dar de baja un descuento por expiración ya dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-49, D-167</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, stock 30, precio de venta 2240,00). Existe su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes. Está dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja &quot;Vencimiento latex&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 9. Carga de lotes

Los casos de esta sección pasaron al documento del modelo de inventario, sección 25, con el mismo número (D-728).

### 10. Estado del descuento por expiración

#### CP-322 — Estado según los lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-322)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Estado según los lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el descuento quede activo si algún lote vence en tantos días como la anticipación o menos, e inactivo si no.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; CU-90 (postcondición); CO-108 (postcondición de estado); D-155, D-156</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, stock 30, precio de venta 2240,00). Existe su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con un lote que vence en 10 días, actualizar el estado.</td></tr><tr><td>2</td><td>Lo mismo, en 9 días.</td></tr><tr><td>3</td><td>Lo mismo, en 11 días.</td></tr><tr><td>4</td><td>Con lotes que vencen en 60 y 8 días, actualizar el estado.</td></tr><tr><td>5</td><td>Lo mismo, en 60 y 90 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1, 2 y 4: &quot;Activo&quot;. Pasos 3 y 5: &quot;Inactivo&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 11. Descuento de unidades de los lotes

Los casos de esta sección pasaron al documento del modelo de inventario, sección 25, con el mismo número (D-728).

### 12. Propuesta de lotes del fraccionado

Los casos de esta sección pasaron al documento del modelo de inventario, sección 25, con el mismo número (D-728).

### 13. Lotes vencidos

#### CP-448 — Un lote vence al terminar el día de su fecha

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-448)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un lote vence al terminar el día de su fecha</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, el día de su fecha, un lote todavía cuente para aplicar el descuento, y que al día siguiente ya no cuente aunque la tarea diaria todavía no lo haya eliminado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-155, D-165, D-235</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto y el empaquetado expirable LAT004 (stock 30). Existe su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes. Tiene un lote de 30 unidades que vence en 5 días.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar el porcentaje vigente de LAT004 y actualizar el estado del descuento a los 5 días de HOY.</td></tr><tr><td>2</td><td>Lo mismo, a los 6 días, sin quitar los lotes vencidos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el porcentaje vigente es 25 y el descuento queda &quot;Activo&quot;. Paso 2: el porcentaje vigente es 0 y el descuento queda &quot;Inactivo&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 14. Mejor descuento y precio con descuento

#### CP-330 — Sin descuentos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-330)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin descuentos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un producto sin descuentos tenga porcentaje vigente 0 y conserve su precio de venta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04; D-165, D-166</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar el porcentaje vigente y el precio con descuento de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Porcentaje 0; precio 2240,00.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-331 — Descuento por plazo vigente y fuera de rango

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-331)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descuento por plazo vigente y fuera de rango</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el descuento por plazo cuente solo dentro de su rango.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04; D-152, D-165</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00). Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar el porcentaje vigente de TOR001 el 15/02/2026.</td></tr><tr><td>2</td><td>Lo mismo, el 15/06/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: 20. Paso 2: 0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-332 — Descuento inactivo o dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-332)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descuento inactivo o dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un descuento por plazo inactivo o dado de baja, o un descuento por expiración dado de baja, no cuenten.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04; RNF-05; D-152, D-163, D-165</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00). Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre TOR001. Existe el empaquetado activo expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, stock 30, precio de venta 2240,00). Existe su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desactivar &quot;Verano&quot; y consultar el porcentaje vigente de TOR001 el 15/02/2026.</td></tr><tr><td>2</td><td>Lo mismo, dándolo de baja.</td></tr><tr><td>3</td><td>Cargar en &quot;Vencimiento latex&quot; un lote de 30 unidades que vence en 5 días, darlo de baja y consultar el porcentaje vigente de LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los tres casos, 0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-333 — Descuento por expiración según sus lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-333)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descuento por expiración según sus lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el descuento por expiración cuente solo cuando, en la fecha consultada, algún lote vence dentro de la anticipación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-156, D-165</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, stock 30, precio de venta 2240,00). Existe su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes. Tiene un lote de 30 unidades que vence en 20 días.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar el porcentaje vigente de LAT004 en HOY.</td></tr><tr><td>2</td><td>Lo mismo, a los 10 días de HOY.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: 0 (faltan 20 días). Paso 2: 25 (faltan 10).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-334 — Se aplica el mayor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-334)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Se aplica el mayor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con varios descuentos vigentes, se aplique el de mayor porcentaje.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04 (mayor porcentaje); D-165</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, stock 30, precio de venta 2240,00). Existe su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación), sin lotes. LAT004 tiene además dos descuentos por plazo de todo el año, de 10 % y de 30 %, y su descuento por expiración un lote que vence en 5 días (25 %).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar el porcentaje vigente de LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">30.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-335 — Otro producto no recibe el descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-335)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Otro producto no recibe el descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un descuento por plazo solo cuente para los productos asociados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04; D-165</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente por defecto (factor 2,24) y los empaquetados activos no expirables TOR001 y TOR002 (stock 40, precio de venta 2240,00). Existe el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo) sobre TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar el porcentaje vigente de TOR002 el 15/02/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-336 — Precio con descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-336)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Precio con descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el precio con descuento, redondeado a centavos con redondeo comercial (si cae justo en medio centavo, sube).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-96 paso 3; CU-97 paso 2; RNF-04; D-68, D-166, D-912</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen productos con precios de venta 2240,00, 1234,55, 1000,14, 1400,00 y 2240,09, cada uno con un descuento por plazo de todo el año (25 %, 15 %, 15 %, 10 % y 50 %).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar el precio con descuento de cada producto.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">1680,00; 1049,37; 850,12; 1260,00; 1120,05 (2240,09 × 0,50 = 1120,045: la mitad sube).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-351 — Producto dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-351)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Producto dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que a un producto dado de baja no se le aplique ningún descuento, aunque sus descuentos sigan vigentes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-06; RNF-04; RNF-05; D-169, D-170</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen TOR001 con el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03) y LAT004 con su descuento por expiración (25 %) y un lote que vence en 5 días. Los dos productos están dados de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar el porcentaje vigente de TOR001 el 15/02/2026.</td></tr><tr><td>2</td><td>Consultar el porcentaje vigente de LAT004 en HOY.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos casos, 0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-369 — Precio rebajado con el porcentaje del descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-369)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Precio rebajado con el porcentaje del descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el precio de venta de un producto con el porcentaje de un descuento determinado, se aplique o no, redondeado a centavos con la mitad hacia arriba, para los dos tipos de descuento.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-96 paso 3; CU-97; D-166, D-184</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen un producto con precio de venta 2240,09 y un descuento por plazo del 50 % sobre él, inactivo; y LAT004 (precio de venta 2240,00) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, inactivo).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el precio rebajado del descuento por plazo para el producto (2240,09 × 0,50 = 1120,045).</td></tr><tr><td>2</td><td>Pedir el precio rebajado de &quot;Vencimiento latex&quot; para LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: 1120,05. Paso 2: 1680,00.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 15. Quitar de descuentos (DEP-04)

#### CP-338 — Da de baja su descuento por expiración

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-338)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Da de baja su descuento por expiración</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al darse de baja el producto, su descuento por expiración quede dado de baja, conservando sus lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-93; CU-03 (postcondición); DEP-04; D-163, D-164, D-169, D-177</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, stock 30) con su descuento por expiración &quot;Vencimiento latex&quot;. El descuento tiene lotes de 10 unidades (vence en 20 días) y de 20 (vence en 60).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Quitar a LAT004 de sus descuentos.</td></tr><tr><td>2</td><td>Lo mismo, con LAT004 ya marcado como dado de baja (como lo llama inventario al dar de baja el producto).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos casos, &quot;Vencimiento latex&quot; queda dado de baja y conserva sus dos lotes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-339 — Conserva los descuentos por plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-339)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Conserva los descuentos por plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los descuentos por plazo del producto no se modifiquen: siguen sin dar de baja, en su estado, y conservan al producto (la asociación no se rompe).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-06 paso 3; DEP-04; D-169, D-171</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe TOR001 en el descuento por plazo &quot;Verano&quot; (activo).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Quitar a TOR001 de sus descuentos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Verano&quot; sigue activo, sin dar de baja y con TOR001 asociado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-340 — Sin nada que dar de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-340)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin nada que dar de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el producto no tiene descuentos o su descuento por expiración ya está dado de baja, no pase nada ni se informe un error.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">DEP-04; D-175</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe LAT004 sin descuentos (paso 1) o con su descuento por expiración ya dado de baja (paso 2).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Quitar a LAT004 de sus descuentos.</td></tr><tr><td>2</td><td>Lo mismo, con su descuento ya dado de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se informa ningún error y no queda ningún descuento por expiración sin dar de baja.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 16. Descontar unidades de los lotes (DEP-07d)

Los casos de esta sección pasaron al documento del modelo de inventario, sección 25, con el mismo número (D-728).

### 17. Lotes al fraccionar (DEP-07c)

Los casos de esta sección pasaron al documento del modelo de inventario, sección 25, con el mismo número (D-728).

### 18. Descuentos del producto (DEP-10)

#### CP-349 — Nombres de sus descuentos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-349)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Nombres de sus descuentos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se devuelvan los nombres de los descuentos del producto que no están dados de baja: primero los descuentos por plazo (activos o inactivos), por nombre, y después el de expiración.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 paso 2; DEP-10; D-141, D-164, D-174, D-175</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 &quot;Latex interior 4 L&quot; (por unidades, stock 30) con su descuento por expiración &quot;Vencimiento latex&quot;. LAT004 tiene además los descuentos por plazo &quot;Verano&quot; (activo), &quot;Invierno&quot; (inactivo) y &quot;Liquidación&quot; (dado de baja).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir los descuentos de LAT004.</td></tr><tr><td>2</td><td>Lo mismo, con &quot;Vencimiento latex&quot; dado de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;Invierno&quot;, &quot;Verano&quot;, &quot;Vencimiento latex&quot;. Paso 2: &quot;Invierno&quot;, &quot;Verano&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-350 — Sin descuentos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-350)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin descuentos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un producto sin descuentos devuelva una lista vacía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">DEP-10; D-174</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe TOR001 sin descuentos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir los descuentos de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Una lista vacía.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 19. Lotes de un descuento dado de baja

#### CP-509 — Un descuento dado de baja no se aplica y los lotes siguen funcionando

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-509)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un descuento dado de baja no se aplica y los lotes siguen funcionando</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que dar de baja el descuento no congele los lotes del producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-167, D-175, D-269, D-713</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El empaquetado expirable LAT004 (stock 30) tiene un lote de 30 que vence en 3 días y su descuento "Vencimiento latex" (25 %, 10 días de anticipación) está dado de baja. Para el fraccionamiento, CEM001 (12 bolsas de 25 kg) tiene un lote de 12 bolsas y su descuento dado de baja.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar si se aplica y el porcentaje vigente de LAT004.</td></tr><tr><td>2</td><td>Consultar el precio con descuento de LAT004.</td></tr><tr><td>3</td><td>Cargar en LAT004 un lote de 30 que vence en 9 días.</td></tr><tr><td>4</td><td>Descontar 5 unidades de los lotes de LAT004.</td></tr><tr><td>5</td><td>Fraccionar 2 bolsas de CEM001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no se aplica y el porcentaje es 0. Paso 2: el precio es el de venta. Paso 3: LAT004 queda con el lote de 30 que vence en 9 días. Paso 4: queda con 25. Paso 5: la propuesta es 50 kg con el vencimiento del lote de CEM001. Los descuentos siguen dados de baja, sin cambios.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 20. Tarea diaria

#### CP-520 — La tarea está programada a las 00:00

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-520)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La tarea está programada a las 00:00</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea diaria de descuentos esté programada todos los días a las 00:00.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-276</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La configuración del proyecto.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar la tarea revisar_descuentos entre las tareas programadas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Está una sola vez, todos los días a las 00:00.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-521 — Al vencer un lote, la tarea anuncia el fin del descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-521)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al vencer un lote, la tarea anuncia el fin del descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea de descuentos anuncie el fin sin quitar los lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; RNF-10; D-162, D-165, D-235, D-276, D-277, D-726</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones. Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 "Latex interior 4 L" (stock 30, umbral 10) con lotes de 10 (vence en 3 días) y 20 (en 60) y su descuento por expiración "Vencimiento latex" (10 días de anticipación), "Activo".</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar la tarea de descuentos a los 4 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El descuento queda "Inactivo" y se anuncia, sin usuario (lo hace el sistema), "Fin de descuento por expiración" con el detalle Vencimiento latex. Los lotes y el stock de LAT004 no cambian (los quita la tarea de los lotes) y no se anuncia "Vencimiento de lotes".</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-522 — Un lote que entra en la anticipación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-522)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un lote que entra en la anticipación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si al pasar los días un lote entra en la anticipación, el descuento pase a Activo y se anuncie el inicio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; RNF-10; D-155, D-276, D-277</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones. Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30, umbral 10) con su descuento por expiración &quot;Vencimiento latex&quot; (10 días de anticipación). Tiene un lote de 30 que vence en 15 días (Inactivo).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar la tarea a los 5 días (faltan 10).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El descuento queda Activo y se anuncia, sin usuario (lo hace el sistema), &quot;Inicio de descuento por expiración&quot; con el detalle Vencimiento latex.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-523 — Sin cambios no se anuncia nada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-523)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin cambios no se anuncia nada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si no hay lotes vencidos ni cambia el estado, la tarea no cambie nada ni anuncie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-277</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones. Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30, umbral 10) con su descuento por expiración &quot;Vencimiento latex&quot; (10 días de anticipación). Tiene un lote de 30 que vence en 60 días.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar la tarea al día siguiente.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El lote y el stock no cambian y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-524 — Los dados de baja no se procesan

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-524)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los dados de baja no se procesan</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea de descuentos no procese descuentos dados de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-269, D-276, D-726</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones. Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos de CP-521, con "Vencimiento latex" dado de baja.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar la tarea de descuentos a los 4 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El descuento no cambia, los lotes y el stock tampoco, y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-526 — Descuentos por plazo que entran o salen de vigencia

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-526)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descuentos por plazo que entran o salen de vigencia</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea anuncie el inicio y el fin de la vigencia de un descuento por plazo activo, y nada en los demás casos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (tarea y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04; RNF-10; D-277</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; (del 01/01 al 31/03), activo.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar la tarea el 01/01/2027.</td></tr><tr><td>2</td><td>Lo mismo, el 01/04/2027.</td></tr><tr><td>3</td><td>Lo mismo, el 10/02/2027.</td></tr><tr><td>4</td><td>Lo mismo, el 01/01/2027 con &quot;Verano&quot; desactivado.</td></tr><tr><td>5</td><td>Lo mismo, el 01/01/2027 con &quot;Verano&quot; dado de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Caso 1: se anuncia, sin usuario (lo hace el sistema), &quot;Inicio de descuento por plazo&quot; con el detalle Verano. Caso 2: &quot;Fin de descuento por plazo&quot;. Casos 3 a 5: no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-527 — Una falla no frena a los demás

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-527)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una falla no frena a los demás</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la falla de un descuento no impida procesar los otros.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-276, D-277, D-726</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Al guardar el estado de "Vencimiento latex", la base de datos falla ("conexión perdida"). Hay un oyente de prueba en el anuncio de operaciones. Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos de CP-521. Existe además CEM001 con lotes de 2 bolsas (vence en 3 días) y 10 (en 60) y su descuento "Vto cemento" (10 días), "Activo".</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar la tarea de descuentos a los 4 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">"Vencimiento latex" queda como estaba ("Activo") y no se anuncia su fin. "Vto cemento" se procesa igual: queda "Inactivo" y se anuncia "Fin de descuento por expiración" con el detalle Vto cemento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 21. Admin

#### CP-528 — Nada se borra ni se agrega desde el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-528)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Nada se borra ni se agrega desde el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el admin de descuentos sea de consulta y no tenga lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-150, D-279, D-727</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un gerente con acceso al admin.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar los permisos de borrar y de agregar en el admin de descuentos por plazo y por expiración.</td></tr><tr><td>2</td><td>Buscar los lotes en el admin de descuentos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: en los dos, no se puede borrar ni agregar. Paso 2: el admin de descuentos no tiene lotes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-530 — En la modificación solo se editan el nombre y el porcentaje

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-530)</th></tr>
<tr><th align="left">Título</th><td colspan="2">En la modificación solo se editan el nombre y el porcentaje</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al modificar un descuento desde el admin, solo se puedan editar el nombre y el porcentaje (las fechas, los productos, la anticipación, el estado y la baja tienen sus propias operaciones).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-167, D-279</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un gerente con acceso al admin.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen &quot;Verano&quot; y &quot;Vencimiento latex&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de modificación de &quot;Verano&quot;.</td></tr><tr><td>2</td><td>Lo mismo, de &quot;Vencimiento latex&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos, el formulario tiene solo el nombre y el porcentaje.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-531 — La baja usa la operación del modelo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-531)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La baja usa la operación del modelo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la acción &quot;Dar de baja&quot; del admin use la operación del modelo: da de baja conservando los lotes, e informa el error si ya estaba dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-150, D-167, D-269, D-279</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un gerente con acceso al admin. Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">&quot;Vencimiento latex&quot; tiene un lote de 30; &quot;Verano&quot; ya está dado de baja.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja &quot;Vencimiento latex&quot; con la acción.</td></tr><tr><td>2</td><td>Dar de baja &quot;Verano&quot; con la acción.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: queda dado de baja, con su lote. Paso 2: se informa, como error, que ya está dado de baja.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 22. Datos de ejemplo

#### CP-532 — poblar_inventario carga el catálogo de artículos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-532)</th></tr>
<tr><th align="left">Título</th><td colspan="2">poblar_inventario carga el catálogo de artículos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que poblar_inventario cargue los artículos de apps/inventario/management/articulos_ferreteria.md con sus datos, sin productos dados de baja, y que repetirlo no duplique nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (comando y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-141, D-280, D-757</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La base está vacía (con los roles iniciales y la fórmula vigente).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar poblar_inventario.</td></tr><tr><td>2</td><td>Ejecutarlo de nuevo.</td></tr><tr><td>3</td><td>Ejecutarlo con --limpiar y --cantidad 150.</td></tr><tr><td>4</td><td>Limpiar el inventario, crear la marca &quot;bosch&quot; y ejecutar poblar_inventario --cantidad 150, sin limpiar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: hay 1000 empaquetados, uno por artículo, con el código sin el guion, y un fraccionado (el código con una F al final) por cada fraccionable, 492; cada empaquetado tiene el nombre, el precio de compra, la cantidad por paquete, el tipo de medición, si es fraccionable, si es expirable, la categoría, el modelo, el tamaño y la marca del archivo; hay 16 categorías, sin subcategorías; ningún producto está dado de baja; hay productos sin stock, con stock bajo y con stock ideal. Paso 2: siguen siendo 1000 empaquetados y 492 fraccionados. Paso 3: hay 150 empaquetados, los primeros 150 artículos del archivo, en su orden. Paso 4: hay una sola marca Bosch, la &quot;bosch&quot; que ya existía, y la tienen los productos Bosch de esos 150 artículos (aprobados por el autor, 13/11/2026, al cerrar la mutación).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-533 — poblar_descuentos: descuentos por plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-533)</th></tr>
<tr><th align="left">Título</th><td colspan="2">poblar_descuentos: descuentos por plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que poblar_descuentos cargue los descuentos por plazo del catálogo, válidos, con los casos que hacen falta para revisar las pantallas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (comando y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04; D-169, D-213, D-281, D-758</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Se ejecutaron poblar_inventario y poblar_descuentos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Revisar los descuentos por plazo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Son 15, todos válidos y con productos; alguno está inactivo y alguno cruza el fin de año.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-534 — poblar_descuentos: descuentos por expiración

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-534)</th></tr>
<tr><th align="left">Título</th><td colspan="2">poblar_descuentos: descuentos por expiración</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los descuentos por expiración de los datos de ejemplo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-236, D-281, D-727, D-758</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Se ejecutó poblar_inventario.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Contar los lotes.</td></tr><tr><td>2</td><td>Ejecutar poblar_descuentos y revisar los descuentos por expiración y los lotes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Hay 15 descuentos por expiración (con los 15 por plazo, 30 en total), pero no todos los productos expirables tienen uno; todos son válidos, de productos expirables no dados de baja que tienen lotes. Hay alguno activo y alguno inactivo. Las cantidades de lotes no cambiaron: poblar_descuentos no crea lotes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-535 — Repetir no duplica y limpiar vuelve a cargar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-535)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Repetir no duplica y limpiar vuelve a cargar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que poblar_descuentos se pueda repetir.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-281, D-727</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Se ejecutaron poblar_inventario y poblar_descuentos.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar de nuevo poblar_descuentos.</td></tr><tr><td>2</td><td>Ejecutar poblar_descuentos --limpiar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos casos quedan las mismas cantidades de descuentos por plazo y por expiración, y los lotes no cambian.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-536 — Limpiar el inventario borra también los descuentos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-536)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Limpiar el inventario borra también los descuentos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que poblar_inventario --limpiar borre también los descuentos (dependen de los productos) y lo informe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (comando y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-280, D-721</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Se ejecutaron poblar_inventario y poblar_descuentos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar poblar_inventario --limpiar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No queda ningún descuento y ninguno de los lotes de antes (los que hay son los del inventario que se vuelve a cargar, D-721); la salida lo informa y el inventario se vuelve a cargar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 23. Opciones en la base

#### CP-592 — La base rechaza un estado inválido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-592)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La base rechaza un estado inválido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la base de datos admita solo los estados &quot;Activo&quot; e &quot;Inactivo&quot; del descuento, aunque se escriba directamente en ella.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR (estado_desc); D-329</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el descuento por plazo &quot;Verano&quot; sobre un producto activo.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Escribir directamente en la base el estado &quot;Pausado&quot; y el estado vacío, uno por vez.</td></tr><tr><td>2</td><td>Escribir directamente en la base los estados &quot;Activo&quot; e &quot;Inactivo&quot;, uno por vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En el paso 1 la base de datos rechaza cada escritura. En el paso 2 la acepta y el estado queda guardado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 24. Reparto de las unidades entre los descuentos

#### CP-593 — Sin descuentos, una sola parte sin descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-593)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin descuentos, una sola parte sin descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las unidades de un producto sin descuentos queden en una sola parte, sin descuento.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04; D-333</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo TOR001, con stock 40.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Repartir 5 unidades de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Devuelve una parte: 5 unidades sin descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-594 — Descuentos por plazo que no se aplican

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-594)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descuentos por plazo que no se aplican</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se aplique un descuento por plazo fuera de su plazo, inactivo o dado de baja, ni ninguno a un producto dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04; D-333</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo TOR001, con stock 40.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03) sobre TOR001, repartir 5 unidades.</td></tr><tr><td>2</td><td>Con &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre TOR001, desactivado, repartir 5 unidades.</td></tr><tr><td>3</td><td>Con &quot;Primavera&quot; dado de baja, repartir 5 unidades.</td></tr><tr><td>4</td><td>Con &quot;Primavera&quot; activo y TOR001 dado de baja, repartir 5 unidades.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada paso devuelve una parte: 5 unidades sin descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-595 — Un descuento por plazo vigente alcanza a todas las unidades

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-595)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un descuento por plazo vigente alcanza a todas las unidades</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un descuento por plazo que se aplica en la fecha alcance a todas las unidades.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04; D-303, D-333</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo TOR001, con stock 40 y el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre él.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Repartir 5 unidades de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Devuelve una parte: 5 unidades con &quot;Primavera&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-596 — Entre dos plazos se aplica el de mayor porcentaje

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-596)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Entre dos plazos se aplica el de mayor porcentaje</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si se aplican dos descuentos por plazo, se aplique el de mayor porcentaje.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04; D-303, D-333</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo TOR001, con stock 40 y los descuentos por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) y &quot;Liquidación&quot; (35 %, del 01/10 al 31/10) sobre él.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Repartir 5 unidades de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Devuelve una parte: 5 unidades con &quot;Liquidación&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-597 — Entre dos plazos con el mismo porcentaje se aplica el creado primero

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-597)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Entre dos plazos con el mismo porcentaje se aplica el creado primero</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si dos descuentos por plazo tienen el mismo porcentaje, se aplique el que se creó primero.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04; D-303, D-333</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo TOR001, con stock 40.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear sobre TOR001 &quot;Primavera&quot; (20 %, del 21/09 al 20/12) y después &quot;Octubre&quot; (20 %, del 01/10 al 31/10), y repartir 5 unidades.</td></tr><tr><td>2</td><td>Partiendo de nuevo, crear primero &quot;Octubre&quot; y después &quot;Primavera&quot;, y repartir 5 unidades.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: 5 unidades con &quot;Primavera&quot;. Paso 2: 5 unidades con &quot;Octubre&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-598 — El descuento por expiración alcanza solo a los lotes por vencer

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-598)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El descuento por expiración alcanza solo a los lotes por vencer</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el descuento por expiración alcance solo a las unidades de los lotes que vencen dentro de la anticipación, y que el resto quede sin descuento o con el mejor plazo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04; RNF-05; D-303, D-333</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004, con stock 30 y el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Sus lotes: A, de 6 unidades, vence el 21/10/2026 (en 3 días); B, de 24, vence el 27/11/2026 (en 40 días).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Repartir 10 unidades de LAT004.</td></tr><tr><td>2</td><td>Crear el descuento por plazo &quot;Primavera&quot; (20 %, del 21/09 al 20/12) sobre LAT004 y repartir 10 unidades.</td></tr><tr><td>3</td><td>Repartir 4 unidades de LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: dos partes: 6 unidades con &quot;Vencimiento latex&quot; y 4 sin descuento. Paso 2: 6 con &quot;Vencimiento latex&quot; y 4 con &quot;Primavera&quot;. Paso 3: una parte: 4 con &quot;Vencimiento latex&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-599 — Si todas las unidades están en lotes por vencer, una sola parte

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-599)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si todas las unidades están en lotes por vencer, una sola parte</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si los lotes por vencer alcanzan para toda la cantidad, quede una sola parte con el descuento por expiración.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-303, D-333</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004, con stock 30 y el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Sus lotes: A, de 6 unidades, vence el 21/10/2026; B, de 24, vence el 25/10/2026 (en 7 días).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Repartir 10 unidades de LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Devuelve una parte: 10 unidades con &quot;Vencimiento latex&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-600 — Límites de la anticipación y lotes vencidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-600)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Límites de la anticipación y lotes vencidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cuenten los lotes que vencen desde la fecha hasta tantos días como la anticipación, y no los vencidos ni los que vencen después.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-303, D-333</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004, con stock 30 y el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Sus lotes: 2 unidades vencieron el 17/10/2026 (todavía sin eliminar), 3 vencen el 18/10/2026 (hoy), 4 el 28/10/2026 (en 10 días) y 21 el 29/10/2026 (en 11 días).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Repartir 12 unidades de LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Devuelve dos partes: 7 unidades con &quot;Vencimiento latex&quot; (las de los lotes de hoy y de dentro de 10 días) y 5 sin descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-601 — Un plazo de mayor porcentaje que la expiración alcanza a todas las unidades

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-601)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un plazo de mayor porcentaje que la expiración alcanza a todas las unidades</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si un descuento por plazo tiene mayor porcentaje que el de expiración, todas las unidades lleven el plazo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04; D-303, D-333</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004, con stock 30 y el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Sus lotes: A, de 6 unidades, vence el 21/10/2026 (en 3 días); B, de 24, vence el 27/11/2026 (en 40 días). Existe el descuento por plazo &quot;Liquidación&quot; (35 %, del 01/10 al 31/10) sobre LAT004.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Repartir 10 unidades de LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Devuelve una parte: 10 unidades con &quot;Liquidación&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-602 — Con el mismo porcentaje predomina la expiración

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-602)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Con el mismo porcentaje predomina la expiración</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si un descuento por plazo y el de expiración tienen el mismo porcentaje, las unidades de los lotes por vencer lleven el de expiración.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-04; D-303, D-333</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004, con stock 30 y el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Sus lotes: A, de 6 unidades, vence el 21/10/2026 (en 3 días); B, de 24, vence el 27/11/2026 (en 40 días). Existe el descuento por plazo &quot;Otoño&quot; (25 %, del 01/10 al 31/10) sobre LAT004.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Repartir 10 unidades de LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Devuelve dos partes: 6 unidades con &quot;Vencimiento latex&quot; y 4 con &quot;Otoño&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-603 — Descuento por expiración que no se aplica

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-603)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descuento por expiración que no se aplica</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se aplique un descuento por expiración dado de baja ni uno sin lotes por vencer.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-333, D-410</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004, con stock 30 y el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Sus lotes: A, de 6 unidades, vence el 21/10/2026 (en 3 días); B, de 24, vence el 27/11/2026 (en 40 días).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja &quot;Vencimiento latex&quot; y repartir 10 unidades de LAT004.</td></tr><tr><td>2</td><td>Partiendo de nuevo, con los lotes reemplazados por uno solo de 30 unidades que vence el 27/11/2026, repartir 10 unidades de LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos devuelve una parte: 10 unidades sin descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-604 — Reparto de un fraccionado por peso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-604)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Reparto de un fraccionado por peso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el reparto con cantidades con decimales de un producto fraccionado por peso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (punto de contacto), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-303, D-333</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el fraccionado expirable por peso CEM001F, con 37,5 kg en stock y el descuento por expiración &quot;Vencimiento cemento&quot; (15 %, 10 días de anticipación), con un lote de 2,5 kg que vence el 20/10/2026 y uno de 35 kg que vence el 30/12/2026.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Repartir 4,25 kg de CEM001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Devuelve dos partes: 2,5 kg con &quot;Vencimiento cemento&quot; y 1,75 kg sin descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 25. Carga de lotes con ventas simultáneas

Los casos de esta sección pasaron al documento del modelo de inventario, sección 25, con el mismo número (D-728).

### 26. Devolver unidades a los lotes (paso 8 de ventas)

Los casos de esta sección pasaron al documento del modelo de inventario, sección 25, con el mismo número (D-728).

### 27. Carga de lotes por fecha

Los casos de esta sección pasaron al documento del modelo de inventario, sección 25, con el mismo número (D-728).

### 28. Pedido de la notificación de promociones (paso 4 de clientes)

#### CP-890 — Alta de un plazo que se aplica hoy

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-890)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta de un plazo que se aplica hoy</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta de un descuento por plazo pida la notificación solo si se aplica el día del alta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y tarea de descuentos, con el punto de contacto simulado), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-112 paso 1; RNF-06; D-455</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 15/02/2026. El punto de contacto `notificar_promocion` de clientes se simula y registra con qué descuento se lo llama.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados TOR001 y TOR002, activos.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta el plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03) con TOR001 y TOR002.</td></tr><tr><td>2</td><td>Dar de alta el plazo &quot;Invierno&quot; (10 %, del 01/06 al 31/08) con TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide la notificación una vez, con Verano. Paso 2: no se pide (hoy no se aplica).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-891 — Activar un plazo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-891)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Activar un plazo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que activar un plazo pida la notificación solo si se aplica hoy, también al reactivarlo, y que desactivarlo no la pida.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y tarea de descuentos, con el punto de contacto simulado), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-98; CU-112 paso 1; RNF-06; D-455</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 15/02/2026. El punto de contacto `notificar_promocion` de clientes se simula y registra con qué descuento se lo llama.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados TOR001 y TOR002, activos. Existen los plazos &quot;Verano&quot; (del 01/01 al 31/03) e &quot;Invierno&quot; (del 01/06 al 31/08), inactivos.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Activar Verano.</td></tr><tr><td>2</td><td>Desactivar Verano y volver a activarlo.</td></tr><tr><td>3</td><td>Activar Invierno.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide la notificación de Verano. Paso 2: desactivarlo no la pide; reactivarlo, sí (otra vez). Paso 3: no se pide (hoy no se aplica).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-892 — La tarea diaria y los plazos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-892)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La tarea diaria y los plazos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea diaria pida la notificación de los plazos que empiezan a aplicarse ese día, y no la de los que ya se aplicaban o terminan.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y tarea de descuentos, con el punto de contacto simulado), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-112 paso 1; RNF-06; D-455</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El punto de contacto `notificar_promocion` de clientes se simula y registra con qué descuento se lo llama.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los plazos activos &quot;Verano&quot; (del 01/01 al 31/03), &quot;Otoño&quot; (del 01/04 al 30/06) y &quot;Febrero&quot; (del 01/02 al 28/02).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr la tarea diaria del 01/04/2026.</td></tr><tr><td>2</td><td>Correrla el 02/04/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide la notificación de Otoño, una vez; no la de Verano (terminó) ni la de Febrero. Paso 2: no se pide ninguna (Otoño ya se aplicaba).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-893 — Carga de lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-893)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Carga de lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la carga de lotes pida la notificación cuando deja dentro de la anticipación un lote que antes no estaba, o más unidades de un lote que ya estaba.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y tarea de descuentos, con el punto de contacto simulado), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91; CU-112 paso 1; RNF-06; D-455</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 10/11/2026. El punto de contacto `notificar_promocion` de clientes se simula y registra con qué descuento se lo llama.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). El descuento tiene un lote de 60 unidades que vence el 30/12/2026 (fuera de la anticipación: inactivo).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar 40 unidades que vencen el 30/12/2026 y 20 que vencen el 15/11/2026 (dentro de la anticipación).</td></tr><tr><td>2</td><td>Cargar los mismos lotes, sin cambios.</td></tr><tr><td>3</td><td>Cargar 30 unidades que vencen el 30/12/2026 y 30 que vencen el 15/11/2026 (el lote de la anticipación aumenta).</td></tr><tr><td>4</td><td>Cargar 50 unidades que vencen el 30/12/2026 y 10 que vencen el 15/11/2026 (el lote de la anticipación disminuye).</td></tr><tr><td>5</td><td>Cargar 10 unidades que vencen el 30/12/2026, 30 que vencen el 15/11/2026 y 20 que vencen el 18/11/2026 (entra otro lote).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se pide la notificación en los pasos 1, 3 y 5, una vez en cada uno; no en los pasos 2 y 4.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-894 — Modificar los días de anticipación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-894)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar los días de anticipación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que modificar los días de anticipación pida la notificación solo si con la nueva anticipación entra un lote que antes no estaba.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y tarea de descuentos, con el punto de contacto simulado), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92; CU-112 paso 1; RNF-06; D-455</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 10/11/2026. El punto de contacto `notificar_promocion` de clientes se simula y registra con qué descuento se lo llama.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). El descuento tiene un lote de 60 unidades que vence el 25/11/2026 (a 15 días: inactivo).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar la anticipación a 12 días.</td></tr><tr><td>2</td><td>Modificarla a 20 días.</td></tr><tr><td>3</td><td>Modificarla a 25 días.</td></tr><tr><td>4</td><td>Modificar solo el porcentaje a 30 %.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no se pide (el lote sigue fuera). Paso 2: se pide, una vez (el lote entra). Pasos 3 y 4: no se pide (el lote ya estaba dentro).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-895 — La tarea diaria y los lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-895)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La tarea diaria y los lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea diaria pida la notificación cuando un lote entra en la anticipación ese día, y no cuando ya estaba.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y tarea de descuentos, con el punto de contacto simulado), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-112 paso 1; RNF-06; D-455</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 10/11/2026. El punto de contacto `notificar_promocion` de clientes se simula y registra con qué descuento se lo llama.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). El descuento tiene un lote de 20 unidades que vence el 15/11/2026 y otro de 40 que vence el 21/11/2026.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr la tarea diaria del 10/11/2026 (el primer lote ya estaba dentro desde el 05/11; el segundo entra el 11/11).</td></tr><tr><td>2</td><td>Correrla el 11/11/2026.</td></tr><tr><td>3</td><td>Correrla el 12/11/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: no se pide. Paso 2: se pide, una vez (entra el lote del 21/11). Paso 3: no se pide.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 29. Descuentos aplicados en reservas pendientes (paso 10b de ventas)

#### CP-961 — No se da de baja ni se desactiva un descuento aplicado en una reserva pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-961)</th></tr>
<tr><th align="left">Título</th><td colspan="2">No se da de baja ni se desactiva un descuento aplicado en una reserva pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda dar de baja un descuento (plazo o expiración) ni desactivar un plazo mientras esté aplicado en una reserva pendiente, y que sí se pueda si la reserva ya no está pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo de descuentos con el de ventas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-89; CU-99; D-502</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: martes 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el cliente activo &quot;Benítez, Carlos&quot; (DNI 28456789, carlos.benitez@correo.com, teléfono 3758421100) y el gerente activo gerente@gama.com. Productos: TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo activo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (por unidades, 2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026. Reservas pendientes de Carlos Benítez, guardadas directamente en la base del 10/11/2026 a las 09:00 (con los importes que calcula el alta, D-479): RVA-00000001 (TOR001 2, con Verano); RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11, con Vencimiento latex); RVA-00000003 (LAT004 2 del lote del 15/11, con Vencimiento latex). Cada reserva tiene items de un solo descuento: el de la promoción de su enlace (D-479).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja Verano.</td></tr><tr><td>2</td><td>Desactivar Verano.</td></tr><tr><td>3</td><td>Dar de baja Vencimiento latex.</td></tr><tr><td>4</td><td>Anular las tres reservas; desactivar Verano, darlo de baja y dar de baja Vencimiento latex.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 3: se rechaza con &quot;No se puede dar de baja el descuento: está aplicado en una reserva pendiente.&quot; Paso 2: se rechaza con &quot;No se puede desactivar el descuento: está aplicado en una reserva pendiente.&quot; Los descuentos no cambian. Paso 4: los tres se hacen.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 30. Los días de anticipación hasta 4.380

#### CP-1309 — Los días de anticipación hasta 4.380

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1309)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los días de anticipación hasta 4.380</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el tope de los días de anticipación al crear y al modificar un descuento por expiración.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90; D-153; D-701</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe un producto empaquetado expirable activo, sin descuento por expiración.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear su descuento por expiración con 4.380 días de anticipación.</td></tr><tr><td>2</td><td>Modificarlo con 4.381 días.</td></tr><tr><td>3</td><td>Crear otro, para otro producto expirable, con 4.381 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se crea. Pasos 2 y 3: se rechazan con &quot;Los días de anticipación no pueden superar 4.380.&quot; en los días de anticipación; el descuento sigue con 4.380 y no se crea el otro.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 31. Los lotes del producto

#### CP-1323 — El punto de contacto actualiza el descuento del producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1323)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El punto de contacto actualiza el descuento del producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica `actualizar_descuento_expiracion`: el estado, la notificación y cuándo no hace nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">DEP-11; RNF-05; RNF-06; D-155, D-455, D-717</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El punto de contacto `notificar_promocion` de clientes se simula. Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 (stock 30) con su descuento "Vencimiento latex" (25 %, 10 días de anticipación), "Inactivo", y un lote de 30 que vence en 60 días. Existe TOR002 (expirable, stock 10) sin descuento, con un lote de 10.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar en LAT004, sin las operaciones del producto, lotes de 10 (vence en 5 días) y 20 (en 60), y llamar al punto de contacto con LAT004, los lotes de antes ({en 60 días: 30}) y HOY.</td></tr><tr><td>2</td><td>Llamarlo de nuevo con los lotes actuales como los de antes.</td></tr><tr><td>3</td><td>Guardar en LAT004 un solo lote de 30 que vence en 60 días y llamarlo con `None`.</td></tr><tr><td>4</td><td>Llamarlo con TOR002, `None` y HOY.</td></tr><tr><td>5</td><td>Dar de baja el descuento, guardar en LAT004 lotes de 10 (vence en 5 días) y 20 (en 60) y llamarlo con LAT004, {en 60 días: 30} y HOY.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el descuento queda "Activo" y se pide la notificación una vez. Paso 2: sigue "Activo" y no se pide. Paso 3: queda "Inactivo" y no se pide. Paso 4: no pasa nada, sin error. Paso 5: el descuento dado de baja no cambia y no se pide la notificación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1324 — Crear un descuento para un producto con lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1324)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Crear un descuento para un producto con lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el descuento nuevo calcule su estado con los lotes del producto, también si el producto ya tuvo un descuento, ahora dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90; CU-119; RNF-05; RNF-06; D-164, D-269, D-455, D-725, D-912</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El punto de contacto `notificar_promocion` de clientes se simula. Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los empaquetados expirables LAT004 (stock 30, con lotes de 10 que vence en 5 días y 20 en 60), LAT005 (stock 10, con un lote de 10 que vence en 60 días) y LAT006 (stock 0, sin lotes), sin descuentos. En el paso 4, con otros datos: el empaquetado expirable LAT004 (stock 30) con lotes de 10 (vence en 3 días) y 20 (en 60), y su descuento &quot;Vencimiento latex&quot; dado de baja.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el descuento por expiración de LAT004 (25 %, 10 días).</td></tr><tr><td>2</td><td>Lo mismo, de LAT005.</td></tr><tr><td>3</td><td>Lo mismo, de LAT006.</td></tr><tr><td>4</td><td>Crear el descuento &quot;Vencimiento latex nuevo&quot; (15 %, 5 días) del LAT004 que ya tuvo uno y consultar su porcentaje vigente y sus unidades por cargar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: nace &quot;Activo&quot; y se pide su notificación una vez. Pasos 2 y 3: nacen &quot;Inactivo&quot; y no se pide la notificación. Paso 4: nace &quot;Activo&quot; (el lote de 10 vence en 3 días) y se pide su notificación una vez; el porcentaje vigente es 15 y no hay unidades por cargar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 32. Caja blanca de las operaciones (D-914, D-915)

#### CP-1636 — Un plazo dado de baja mientras tanto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1636)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un plazo dado de baja mientras tanto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que modificar, activar o desactivar un descuento por plazo que otro usuario dio de baja después de leerlo se rechace y lo deje dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja blanca (camino 3 de activar y desactivar; camino 5 de modificar)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-88; CU-98; CU-99; CO-98; CO-111; D-914, D-915</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001 en el descuento por plazo &quot;Verano&quot; (20 %, del 01/01 al 31/03, activo; para activar, inactivo).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer &quot;Verano&quot;; otro usuario lo da de baja; con lo leído, modificarlo a &quot;Verano 2027&quot; y 25 %.</td></tr><tr><td>2</td><td>Lo mismo, activándolo.</td></tr><tr><td>3</td><td>Lo mismo, desactivándolo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los tres pasos se rechaza con &quot;El descuento está dado de baja.&quot;. &quot;Verano&quot; sigue dado de baja, con su nombre y su porcentaje.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1637 — Un descuento por expiración dado de baja mientras tanto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1637)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un descuento por expiración dado de baja mientras tanto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que modificar un descuento por expiración que otro usuario dio de baja después de leerlo se rechace y lo deje dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja blanca (camino 5 de modificar)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-92; CO-107; D-914, D-915</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 con su descuento &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer &quot;Vencimiento latex&quot;; otro usuario lo da de baja; con lo leído, modificarlo a &quot;Vencimiento latex 2027&quot;, 30 % y 12 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza con &quot;El descuento está dado de baja.&quot;. El descuento sigue dado de baja, con 25 % y 10 días.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1638 — La baja conserva lo que otro modificó mientras tanto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1638)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La baja conserva lo que otro modificó mientras tanto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que dar de baja un descuento que otro usuario modificó después de leerlo lo deje dado de baja con los datos nuevos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja blanca (camino 7 de dar de baja)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-89; CU-96; D-914, D-915</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el descuento por plazo &quot;Verano&quot; (20 %) sobre TOR001 y el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días) de LAT004.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer &quot;Verano&quot;; otro usuario lo modifica a &quot;Nuevo nombre&quot; y 30 %; con lo leído, darlo de baja.</td></tr><tr><td>2</td><td>Lo mismo con &quot;Vencimiento latex&quot; (y 12 días).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos, el descuento queda dado de baja con &quot;Nuevo nombre&quot; y 30 %.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1639 — Una falla al revisar las reservas no corta la tarea

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1639)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una falla al revisar las reservas no corta la tarea</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si falla la cancelación de las reservas obsoletas, la tarea diaria lo registre y el resto de su trabajo quede hecho.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (tarea y modelo), caja blanca (camino 6 de la tarea diaria)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-93; RNF-05; D-914</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026. La cancelación de las reservas obsoletas falla (&quot;conexión perdida&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe LAT004 con su descuento &quot;Vencimiento latex&quot; (25 %, 10 días) y un lote de 30 que vence en 15 días (inactivo).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar la tarea diaria a los 5 días (el lote entra en la anticipación).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se informa ningún error. El descuento queda &quot;Activo&quot; y el registro dice &quot;No se pudieron revisar las reservas.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 33. El reparto con los lotes reservados (D-939)

#### CP-1676 — El reparto con los lotes reservados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1676)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El reparto con los lotes reservados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el descuento por expiración de una venta común alcance solo a lo que no está reservado de los lotes dentro de la anticipación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio de descuentos y modelos de ventas, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-333, D-939</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 20 (CP-948): el cliente activo &quot;Benítez, Carlos&quot; (carlos.benitez@correo.com), el gerente activo gerente@gama.com y el cajero activo cajero1@gama.com; TOR001 &quot;Caja de tornillos 6x40&quot; (2240,00, stock 30) en el plazo &quot;Verano&quot; (20 %, del 01/11 al 11/11); LAT004 &quot;Latex interior 4 L&quot; (2240,00, stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026; y las reservas pendientes de Carlos Benítez del 10/11/2026 a las 09:00: RVA-00000001 (TOR001 2, con Verano), RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11) y RVA-00000003 (LAT004 2 del lote del 15/11).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Repartir 20 de LAT004 en los descuentos del 10/11/2026.</td></tr><tr><td>2</td><td>Cancelar RVA-00000002 y RVA-00000003 y repartir lo mismo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: 13 con Vencimiento latex (lo no reservado del lote del 15/11; el del 12/11 está todo reservado) y 7 sin descuento. Paso 2: las 20 con Vencimiento latex.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1679 — El reparto con un lote por debajo de lo reservado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1679)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El reparto con un lote por debajo de lo reservado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un lote con menos unidades que las reservadas no reste del descuento de los demás lotes: su parte libre es 0. (agregado por la mutación 36 de ventas, aprobado por el autor, respuesta 321)</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (servicio de descuentos y modelos de ventas, inventario y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-939</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 20 (CP-948): el cliente activo &quot;Benítez, Carlos&quot;; LAT004 &quot;Latex interior 4 L&quot; (stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026; y las reservas pendientes del 10/11/2026 a las 09:00 RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11) y RVA-00000003 (LAT004 2 del lote del 15/11), entre otras.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar los lotes de LAT004 con 8 unidades en el del 12/11 (8, 20 y 32): el lote queda por debajo de sus 10 unidades reservadas, y las reservas siguen pendientes.</td></tr><tr><td>2</td><td>Repartir 20 de LAT004 en los descuentos del 10/11/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: 13 con Vencimiento latex (lo no reservado del lote del 15/11) y 7 sin descuento: el lote del 12/11 no aporta ni resta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

### 4.1 Casos en orden numérico

| CP | Título | Sección |
|---|---|---|
| CP-282 | Alta válida | 1 |
| CP-283 | Datos obligatorios | 1 |
| CP-284 | Porcentaje fuera de rango o no entero | 1 |
| CP-285 | Porcentaje en los límites | 1 |
| CP-286 | Fechas inexistentes | 1 |
| CP-287 | Fechas válidas | 1 |
| CP-288 | Sin productos | 1 |
| CP-289 | Producto dado de baja | 1 |
| CP-290 | Modificación válida | 2 |
| CP-291 | Datos inválidos | 2 |
| CP-292 | Un descuento dado de baja no se modifica | 2 |
| CP-293 | Desactivar y activar | 3 |
| CP-294 | Activar un activo o desactivar un inactivo | 3 |
| CP-295 | Un descuento dado de baja no cambia de estado | 3 |
| CP-296 | Baja lógica | 4 |
| CP-297 | Ya dado de baja | 4 |
| CP-298 | Se aplica dentro de su rango, todos los años | 5 |
| CP-299 | Inactivo o dado de baja no se aplica | 5 |
| CP-300 | Alta válida | 6 |
| CP-301 | Fraccionado expirable | 6 |
| CP-302 | Datos inválidos | 6 |
| CP-303 | Días de anticipación mínimos | 6 |
| CP-304 | Producto no admitido | 6 |
| CP-305 | Un solo descuento vigente por producto | 6 |
| CP-306 | Modificación válida | 7 |
| CP-307 | La nueva anticipación actualiza el estado | 7 |
| CP-308 | Datos inválidos | 7 |
| CP-309 | Un descuento dado de baja no se modifica | 7 |
| CP-310 | Baja lógica | 8 |
| CP-311 | Ya dado de baja | 8 |
| CP-322 | Estado según los lotes | 10 |
| CP-330 | Sin descuentos | 14 |
| CP-331 | Descuento por plazo vigente y fuera de rango | 14 |
| CP-332 | Descuento inactivo o dado de baja | 14 |
| CP-333 | Descuento por expiración según sus lotes | 14 |
| CP-334 | Se aplica el mayor | 14 |
| CP-335 | Otro producto no recibe el descuento | 14 |
| CP-336 | Precio con descuento | 14 |
| CP-338 | Da de baja su descuento por expiración | 15 |
| CP-339 | Conserva los descuentos por plazo | 15 |
| CP-340 | Sin nada que dar de baja | 15 |
| CP-349 | Nombres de sus descuentos | 18 |
| CP-350 | Sin descuentos | 18 |
| CP-351 | Producto dado de baja | 14 |
| CP-369 | Precio rebajado con el porcentaje del descuento | 14 |
| CP-448 | Un lote vence al terminar el día de su fecha | 13 |
| CP-509 | Un descuento dado de baja no se aplica y los lotes siguen funcionando | 19 |
| CP-520 | La tarea está programada a las 00:00 | 20 |
| CP-521 | Al vencer un lote, la tarea anuncia el fin del descuento | 20 |
| CP-522 | Un lote que entra en la anticipación | 20 |
| CP-523 | Sin cambios no se anuncia nada | 20 |
| CP-524 | Los dados de baja no se procesan | 20 |
| CP-526 | Descuentos por plazo que entran o salen de vigencia | 20 |
| CP-527 | Una falla no frena a los demás | 20 |
| CP-528 | Nada se borra ni se agrega desde el admin | 21 |
| CP-530 | En la modificación solo se editan el nombre y el porcentaje | 21 |
| CP-531 | La baja usa la operación del modelo | 21 |
| CP-532 | poblar_inventario carga el catálogo de artículos | 22 |
| CP-533 | poblar_descuentos: descuentos por plazo | 22 |
| CP-534 | poblar_descuentos: descuentos por expiración | 22 |
| CP-535 | Repetir no duplica y limpiar vuelve a cargar | 22 |
| CP-536 | Limpiar el inventario borra también los descuentos | 22 |
| CP-592 | La base rechaza un estado inválido | 23 |
| CP-593 | Sin descuentos, una sola parte sin descuento | 24 |
| CP-594 | Descuentos por plazo que no se aplican | 24 |
| CP-595 | Un descuento por plazo vigente alcanza a todas las unidades | 24 |
| CP-596 | Entre dos plazos se aplica el de mayor porcentaje | 24 |
| CP-597 | Entre dos plazos con el mismo porcentaje se aplica el creado primero | 24 |
| CP-598 | El descuento por expiración alcanza solo a los lotes por vencer | 24 |
| CP-599 | Si todas las unidades están en lotes por vencer, una sola parte | 24 |
| CP-600 | Límites de la anticipación y lotes vencidos | 24 |
| CP-601 | Un plazo de mayor porcentaje que la expiración alcanza a todas las unidades | 24 |
| CP-602 | Con el mismo porcentaje predomina la expiración | 24 |
| CP-603 | Descuento por expiración que no se aplica | 24 |
| CP-604 | Reparto de un fraccionado por peso | 24 |
| CP-890 | Alta de un plazo que se aplica hoy | 28 |
| CP-891 | Activar un plazo | 28 |
| CP-892 | La tarea diaria y los plazos | 28 |
| CP-893 | Carga de lotes | 28 |
| CP-894 | Modificar los días de anticipación | 28 |
| CP-895 | La tarea diaria y los lotes | 28 |
| CP-961 | No se da de baja ni se desactiva un descuento aplicado en una reserva pendiente | 29 |
| CP-1309 | Los días de anticipación hasta 4.380 | 30 |
| CP-1323 | El punto de contacto actualiza el descuento del producto | 31 |
| CP-1324 | Crear un descuento para un producto con lotes | 31 |
| CP-1636 | Un plazo dado de baja mientras tanto | 32 |
| CP-1637 | Un descuento por expiración dado de baja mientras tanto | 32 |
| CP-1638 | La baja conserva lo que otro modificó mientras tanto | 32 |
| CP-1639 | Una falla al revisar las reservas no corta la tarea | 32 |
| CP-1676 | El reparto con los lotes reservados | 33 |
| CP-1679 | El reparto con un lote por debajo de lo reservado | 33 |

### 4.2 Sección → casos

| Sección | CP |
|---|---|
| 1. Alta de descuento por plazo | CP-282, CP-283, CP-284, CP-285, CP-286, CP-287, CP-288, CP-289 |
| 2. Modificación de descuento por plazo | CP-290, CP-291, CP-292 |
| 3. Activar y desactivar descuento por plazo | CP-293, CP-294, CP-295 |
| 4. Baja de descuento por plazo | CP-296, CP-297 |
| 5. Vigencia del descuento por plazo | CP-298, CP-299 |
| 6. Alta de descuento por expiración | CP-300, CP-301, CP-302, CP-303, CP-304, CP-305 |
| 7. Modificación de descuento por expiración | CP-306, CP-307, CP-308, CP-309 |
| 8. Baja de descuento por expiración | CP-310, CP-311 |
| 9. Carga de lotes | (pasaron al documento del modelo de inventario, D-728) |
| 10. Estado del descuento por expiración | CP-322 |
| 11. Descuento de unidades de los lotes | (pasaron al documento del modelo de inventario, D-728) |
| 12. Propuesta de lotes del fraccionado | (pasaron al documento del modelo de inventario, D-728) |
| 13. Lotes vencidos | CP-448 |
| 14. Mejor descuento y precio con descuento | CP-330, CP-331, CP-332, CP-333, CP-334, CP-335, CP-336, CP-351, CP-369 |
| 15. Quitar de descuentos (DEP-04) | CP-338, CP-339, CP-340 |
| 16. Descontar unidades de los lotes (DEP-07d) | (pasaron al documento del modelo de inventario, D-728) |
| 17. Lotes al fraccionar (DEP-07c) | (pasaron al documento del modelo de inventario, D-728) |
| 18. Descuentos del producto (DEP-10) | CP-349, CP-350 |
| 19. Lotes de un descuento dado de baja | CP-509, CP-1324 |
| 20. Tarea diaria | CP-520, CP-521, CP-522, CP-523, CP-524, CP-526, CP-527 |
| 21. Admin | CP-528, CP-530, CP-531 |
| 22. Datos de ejemplo | CP-532, CP-533, CP-534, CP-535, CP-536 |
| 23. Opciones en la base | CP-592 |
| 24. Reparto de las unidades entre los descuentos | CP-593, CP-594, CP-595, CP-596, CP-597, CP-598, CP-599, CP-600, CP-601, CP-602, CP-603, CP-604 |
| 25. Carga de lotes con ventas simultáneas | (pasaron al documento del modelo de inventario, D-728) |
| 26. Devolver unidades a los lotes (paso 8 de ventas) | (pasaron al documento del modelo de inventario, D-728) |
| 27. Carga de lotes por fecha | (pasaron al documento del modelo de inventario, D-728) |
| 28. Pedido de la notificación de promociones (paso 4 de clientes) | CP-890, CP-891, CP-892, CP-893, CP-894, CP-895 |
| 29. Descuentos aplicados en reservas pendientes (paso 10b de ventas) | CP-961 |
| 30. Los días de anticipación hasta 4.380 | CP-1309 |
| 31. Los lotes del producto | CP-1323, CP-1324 |
| 32. Caja blanca de las operaciones | CP-1636, CP-1637, CP-1638, CP-1639 |
| 33. El reparto con los lotes reservados | CP-1676, CP-1679 |

### 4.3 Elemento de la documentación → casos

| Elemento | CP |
|---|---|
| CU-03 | CP-338, CP-349 |
| CU-06 | CP-339, CP-351 |
| CU-87 | CP-282, CP-283, CP-284, CP-285, CP-286, CP-287, CP-288, CP-289, CP-298 |
| CU-88 | CP-290, CP-291, CP-1636 |
| CU-89 | CP-296, CP-961, CP-1638 |
| CU-90 | CP-300, CP-301, CP-302, CP-303, CP-322, CP-1309, CP-1324 |
| CU-91 | CP-893 |
| CU-92 | CP-306, CP-307, CP-308, CP-894, CP-1637 |
| CU-93 | CP-310, CP-338, CP-1639 |
| CU-96 | CP-336, CP-369, CP-1638 |
| CU-97 | CP-336, CP-369 |
| CU-98 | CP-293, CP-298, CP-891, CP-1636 |
| CU-99 | CP-293, CP-299, CP-961, CP-1636 |
| CU-112 | CP-890, CP-891, CP-892, CP-893, CP-894, CP-895 |
| CU-119 | CP-300, CP-301, CP-302, CP-304, CP-1324 |
| CO-97 | CP-282, CP-283, CP-284, CP-286, CP-288 |
| CO-98 | CP-1636 |
| CO-99 | CP-290, CP-291 |
| CO-101 | CP-296 |
| CO-102 | CP-300, CP-302, CP-304 |
| CO-107 | CP-1637 |
| CO-108 | CP-306, CP-307, CP-308, CP-322 |
| CO-111 | CP-293, CP-294, CP-1636 |
| CO-112 | CP-293, CP-294 |
| CO-134 | CP-305 |
| CO-135 | CP-300, CP-302, CP-304, CP-305 |
| RNF-04 | CP-298, CP-299, CP-330, CP-331, CP-332, CP-334, CP-335, CP-336, CP-351, CP-526, CP-533, CP-593, CP-594, CP-595, CP-596, CP-597, CP-598, CP-601, CP-602 |
| RNF-05 | CP-305, CP-310, CP-322, CP-332, CP-333, CP-351, CP-448, CP-509, CP-520, CP-521, CP-522, CP-524, CP-532, CP-534, CP-598, CP-599, CP-600, CP-603, CP-604, CP-1323, CP-1324, CP-1639 |
| RNF-06 | CP-890, CP-891, CP-892, CP-893, CP-894, CP-895, CP-1323, CP-1324 |
| RNF-10 | CP-521, CP-522, CP-523, CP-526, CP-527 |
| MR | CP-282, CP-283, CP-296, CP-300, CP-305 |
| D-49 | CP-297, CP-311 |
| D-68 | CP-336 |
| D-141 | CP-349, CP-532 |
| D-147 | CP-282, CP-300 |
| D-148 | CP-282, CP-286 |
| D-149 | CP-283 |
| D-150 | CP-296, CP-528, CP-531 |
| D-151 | CP-286, CP-287, CP-298 |
| D-152 | CP-298, CP-299, CP-331, CP-332 |
| D-153 | CP-302, CP-303, CP-308, CP-1309 |
| D-154 | CP-301, CP-304 |
| D-155 | CP-300, CP-307, CP-322, CP-448, CP-522, CP-1323 |
| D-156 | CP-307, CP-322, CP-333 |
| D-162 | CP-521 |
| D-163 | CP-296, CP-310, CP-332, CP-338 |
| D-164 | CP-305, CP-310, CP-338, CP-349, CP-1324 |
| D-165 | CP-330, CP-331, CP-332, CP-333, CP-334, CP-335, CP-448, CP-521 |
| D-166 | CP-330, CP-336, CP-369 |
| D-167 | CP-292, CP-294, CP-295, CP-297, CP-309, CP-311, CP-509, CP-530, CP-531 |
| D-168 | CP-290, CP-306 |
| D-169 | CP-338, CP-339, CP-351, CP-533 |
| D-170 | CP-351 |
| D-171 | CP-339 |
| D-174 | CP-349, CP-350 |
| D-175 | CP-340, CP-349, CP-509 |
| D-177 | CP-338 |
| D-184 | CP-369 |
| D-213 | CP-533 |
| D-235 | CP-448, CP-521 |
| D-236 | CP-534 |
| D-269 | CP-509, CP-1324, CP-524, CP-531 |
| D-276 | CP-520, CP-521, CP-522, CP-524, CP-527 |
| D-277 | CP-521, CP-522, CP-523, CP-526, CP-527 |
| D-279 | CP-528, CP-530, CP-531 |
| D-280 | CP-532, CP-536 |
| D-281 | CP-533, CP-534, CP-535 |
| D-303 | CP-595, CP-596, CP-597, CP-598, CP-599, CP-600, CP-601, CP-602, CP-604 |
| D-329 | CP-592 |
| D-333 | CP-593, CP-594, CP-595, CP-596, CP-597, CP-598, CP-599, CP-600, CP-601, CP-602, CP-603, CP-604, CP-1676 |
| D-410 | CP-603 |
| D-455 | CP-890, CP-891, CP-892, CP-893, CP-894, CP-895, CP-1323, CP-1324 |
| D-502 | CP-961 |
| D-701 | CP-1309 |
| D-713 | CP-509 |
| D-717 | CP-1323 |
| D-721 | CP-536 |
| D-725 | CP-1324 |
| D-726 | CP-521, CP-524, CP-527 |
| D-727 | CP-528, CP-534, CP-535 |
| D-757 | CP-532 |
| D-758 | CP-533, CP-534 |
| D-912 | CP-336, CP-1324 |
| D-914 | CP-1636 a CP-1639; CP-1640 a CP-1649 (en PRUEBAS_descuentos_pantallas.md) |
| D-915 | CP-1636, CP-1637, CP-1638; CP-1640, CP-1641, CP-1642, CP-1643 (en PRUEBAS_descuentos_pantallas.md) |
| D-939 | CP-1676, CP-1679; CP-1675 (en PRUEBAS_ventas_modelos.md) |

---

## 5. Cambios a realizar en la documentación del TF

| Documento | Cambio | Decisión |
|---|---|---|
| Modelo relacional, DescPorExpiracion y DescPorPlazo | `dias_anticipacion`, `dia_inicio`, `mes_inicio`, `dia_finalizacion` y `mes_finalizacion` pasan de `integer` a `smallint` (entero chico), como están en la base. | D-701 |
| CU-90, CU-91 (días de anticipación) | Los días de anticipación son de 2 a 4.380. | D-701 |
| Modelo relacional, Descuento | Agregar los valores por defecto: `estado_desc` 'Activo' y `baja` false. | D-705 |
| CU-89 (paso 4 y postcondición) | "El sistema elimina el descuento y las asignaciones" → da de baja el descuento de forma lógica, conservando sus datos y sus productos. | D-150 |
| CU-89 (precondición, paso 2 y excepción 2), CO-100 (precondición), CU-93 (secuencia alternativa 1), RNF-05 | Quitar la restricción de que el descuento no haya participado en ventas: la baja lógica conserva la trazabilidad. | D-163 |
| CU-90 (descripción y postcondición) | "cuando a alguno de sus lotes le falten menos días" → "tantos días como la anticipación o menos", como RNF-05. | D-156 |
| DSD CO-104 | "cant_unidades no es un número entero" → admite hasta dos decimales si el producto es fraccionado y se mide por peso (CU-91). | D-157 |
| DSD CO-104 y CO-105 | `disminuirUnidadesTotales` / `aumentarUnidadesTotales` sobre `:Producto` → sobre las unidades por cargar del descuento (no cambian el stock). | D-159 |
| DSD CO-102, CO-108 y CO-135 | Agregar los errores de rango que piden los CU: porcentaje fuera de 1 a 99, días de anticipación menores a 2. | D-153 |
| Modelo relacional, DescPorPlazo | `dia_inicio`, `mes_inicio`, `dia_finalizacion` y `mes_finalizacion`: de varchar2(2) a integer. | D-148 |
| Modelo relacional, DescPorExpiracion | `id_producto` único → único entre los descuentos no dados de baja. | D-164 |
| Modelo relacional, Lote | Agregar la unicidad de `id_descuento` y `fecha_expiracion`: un descuento no tiene dos lotes que vencen el mismo día. | D-410 |
| CO-97 y su DSD | El contrato se llama `confirmarAltaDescuento` y el DSD `confirmarAltaDescuentoPlazo`: unificar. | — |
| CO-106 y su DSD | El contrato se llama `confirmarCargarLotes` y el DSD `confirmarCargaLotes`: unificar. | — |
| CO-111 | `acivarPlazoDesc` → `activarPlazoDesc` (el DSD dice `activarDescPlazo`): unificar. | — |
| CU-06 (paso 3) y CU-03 (postcondición) | "Tacha al producto de todos los descuentos por plazo" → el producto se conserva en sus descuentos por plazo (trazabilidad), deja de recibirlos y aparece tachado en la lista de productos del descuento. | D-169, D-170 |
| CU-91 (paso 4 y excepción 4a) | "posteriores a la fecha actual, dejando margen de al menos un día" → "la fecha actual o posteriores": un lote vence al terminar el día de su fecha y se elimina al día siguiente. | D-235 |
| RNF-05 | "cuando pase la fecha de vencimiento del lote": aclarar que el lote se elimina el día siguiente al de su fecha. | D-235 |

---

## 6. Análisis de caja blanca (D-914)

Hecho el 16/11/2026, con la cobertura de cada prueba de descuentos (`--cov-branch --cov-context=test`). En cada operación, las decisiones van en el orden en que se recorren, desde la vista hasta el modelo. Los caminos independientes son el camino exitoso más uno por cada decisión con el otro resultado (V(G) = decisiones + 1). La columna &quot;Lo recorre&quot; nombra los casos que pasan por cada resultado; los casos nuevos van en negrita.

### 6.1 Alta de un descuento por plazo

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Tiene el permiso de alta? | CP-372 |
| 2 | Al agregar un producto: ¿existe y no está en la lista? | CP-377, CP-378 |
| 3 | ¿El formulario acepta los datos (&quot;Guardar&quot;)? | CP-382 |
| 4 | ¿Los sigue aceptando al confirmar? | CP-384 |
| 5 | Modelo: ¿fechas y números válidos? | CP-283, CP-284, CP-286 |
| 6 | Modelo: ¿tiene productos? ¿Alguno está dado de baja? | CP-288, CP-289 |
| 7 | Vista: ¿el modelo rechazó el alta? (los errores, en su campo) | **CP-1640** |
| 8 | Vista: ¿falla de forma inesperada? | CP-385 |
| 9 | ¿Se aplica hoy? (pide la notificación) | CP-890 |

9 decisiones: **10 caminos independientes**. Sin recorrer antes del análisis: el 7.

### 6.2 Activar y desactivar un descuento por plazo

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Tiene el permiso? | CP-400 |
| 2 | ¿El descuento existe y es por plazo? | CP-405 |
| 3 | Modelo: ¿está dado de baja (también si se dio de baja mientras tanto)? | CP-295; **CP-1636, CP-1643** |
| 4 | Modelo: ¿ya tiene ese estado? | CP-294, CP-406 |
| 5 | Al desactivar: ¿está aplicado en una reserva pendiente? | CP-961, CP-962 |
| 6 | Vista: ¿falla de forma inesperada? | CP-407 |
| 7 | Al activar: ¿se aplica hoy? (la notificación y el mensaje) | CP-403, CP-404, CP-891 |

7 decisiones: **8 caminos independientes**. Sin recorrer antes del análisis: el 3 con el descuento dado de baja mientras tanto (el defecto de D-915).

### 6.3 Modificar un descuento (por plazo y por expiración)

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Tiene el permiso? | CP-388, CP-497 |
| 2 | ¿Existe, no está dado de baja y es del tipo correcto? | CP-390, CP-499 |
| 3 | ¿El formulario acepta los datos (&quot;Guardar&quot;)? | CP-395, CP-504 |
| 4 | ¿Los sigue aceptando al confirmar? | **CP-1648, CP-1649** |
| 5 | Modelo: ¿está dado de baja (también si se dio de baja mientras tanto)? | CP-309; **CP-1636, CP-1637** |
| 6 | Modelo: ¿datos válidos? | CP-308 |
| 7 | Por expiración: ¿cambió el estado? ¿Suman unidades? (el mensaje y la notificación) | CP-502, CP-503, CP-894 |
| 8 | Vista: ¿el modelo rechazó la modificación? | **CP-1641, CP-1642** |
| 9 | Vista: ¿falla de forma inesperada? | CP-397, CP-506 |

9 decisiones: **10 caminos independientes**. Sin recorrer antes del análisis: el 4, el 5 con el descuento dado de baja mientras tanto y el 8.

### 6.4 Alta de un descuento por expiración (manual y automática)

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Tiene el permiso? | CP-425, CP-438 |
| 2 | ¿Hay productos que se puedan asociar? ¿El producto se admite? | CP-433, CP-439, CP-440 |
| 3 | ¿El formulario acepta los datos? | CP-428, CP-443, CP-445 |
| 4 | Modelo: ¿producto dado de baja, no expirable o con un descuento? | CP-304, CP-305 |
| 5 | Vista: ¿el modelo rechazó el alta? | **CP-1644** (manual), **CP-1645** (automática) |
| 6 | Vista: ¿falla de forma inesperada? | CP-434, CP-446 |
| 7 | Modelo: ¿algún lote dentro de la anticipación? (el estado y la notificación) | CP-1324 |
| 8 | Manual: ¿hay unidades por cargar? (abre la carga) | CP-441, CP-447, CP-482, CP-519 |
| 9 | Automática: ¿el fraccionado no tiene descuento? (sigue su ventana) | CP-431, CP-432 |

9 decisiones: **10 caminos independientes**. Sin recorrer antes del análisis: el 5.

### 6.5 Dar de baja un descuento (por plazo y por expiración)

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Tiene el permiso? | CP-410, CP-513 |
| 2 | ¿Existe y es del tipo correcto? | CP-414, CP-517 |
| 3 | Al pedirla: ¿está aplicado en una reserva pendiente? | CP-962 (plazo); **CP-1647** (expiración) |
| 4 | Modelo: ¿ya está dado de baja? | CP-311 |
| 5 | Al confirmar: ¿apareció una reserva pendiente? | CP-962 (expiración); **CP-1646** (plazo) |
| 6 | Vista: ¿falla de forma inesperada? | CP-415, CP-518 |
| 7 | Modelo: ¿guarda la baja con los datos actuales? | **CP-1638** |

7 decisiones: **8 caminos independientes**. Sin recorrer antes del análisis: el 3 por expiración, el 5 por plazo y el 7 (el defecto de D-915).

### 6.6 Reparto de las unidades entre los descuentos

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿El producto está dado de baja? | CP-594 |
| 2 | ¿Qué plazos se aplican? (ninguno, uno, varios, empate) | CP-593, CP-595, CP-596, CP-597 |
| 3 | ¿Tiene un descuento por expiración que se aplica? | CP-598, CP-603 |
| 4 | ¿Qué lotes están dentro de la anticipación? (límites, vencidos) | CP-600 |
| 5 | ¿La expiración tiene igual o más porcentaje que el plazo? | CP-601, CP-602 |
| 6 | ¿Alcanzan las unidades por vencer? (una o dos partes) | CP-598, CP-599 |
| 7 | ¿Por peso, con decimales? | CP-604 |

7 decisiones: **8 caminos independientes, todos recorridos**. Sin casos nuevos.

### 6.7 La tarea diaria

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | Cada descuento por expiración (los dados de baja no se procesan) | CP-521, CP-524 |
| 2 | ¿Falla uno? (sigue con los demás) | CP-527 |
| 3 | ¿Cambió su estado? (anuncia el inicio o el fin) | CP-521, CP-522, CP-523 |
| 4 | ¿Entraron unidades en la anticipación? (la notificación) | CP-895 |
| 5 | ¿Un plazo empieza o termina ese día? | CP-526, CP-892 |
| 6 | ¿Falla la cancelación de las reservas obsoletas? | **CP-1639** |

6 decisiones: **7 caminos independientes**. Sin recorrer antes del análisis: el 6.

### 6.8 Lo que hace descuentos en la carga de lotes

La carga y la modificación de los lotes están en el análisis de inventario (PRUEBAS_inventario_modelos.md, sección 9.5); acá, lo que hace descuentos al recibir el aviso (`actualizar_descuento_expiracion`).

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿El producto tiene un descuento sin dar de baja? | CP-509, CP-1323 |
| 2 | ¿Se recibieron los lotes de antes? (pide la notificación si suman) | CP-893, CP-1323 |
| 3 | El estado según los lotes | CP-322, CP-1323 |

3 decisiones: **4 caminos independientes, todos recorridos**. Sin casos nuevos.
