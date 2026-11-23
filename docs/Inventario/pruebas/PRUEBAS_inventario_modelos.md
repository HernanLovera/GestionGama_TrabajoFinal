# Pruebas — Modelos del módulo de Inventario

| | |
|---|---|
| **Sistema** | GestiónGama+ — Gama Ferretería |
| **Módulo** | Gestión de inventario (modelos) |
| **Archivo de pruebas** | `apps/inventario/tests/test_models.py` y `apps/inventario/tests/test_historial.py` (fixtures en `apps/inventario/tests/conftest.py`) |
| **Metodología** | TDD: las pruebas se escriben antes que el código y solo a partir de la documentación |
| **Fecha** | 09/10/2026 (actualizado el 11/10/2026) |
| **Estado** | Propuesta pendiente de aprobación del autor |

---

## 1. Objetivo y alcance

Verificar que los modelos del módulo de inventario cumplan lo que establece la documentación del proyecto:

1. la **estructura** del modelo relacional (atributos, largos, precisión, obligatoriedad);
2. las **operaciones del dominio** definidas en los DSD y contratos (alta, modificación, baja, cálculo de precios y de estado de stock, fraccionamiento);
3. las **reglas de negocio** de los casos de uso y requisitos;
4. el **rechazo de datos no permitidos** desde el modelo (también al guardar) y desde la base de datos.

Las pruebas se construyeron **solo** a partir de la documentación y de las decisiones del autor (sección 3), sin tomar como referencia ningún código existente.

**Reglas que dependen de otros módulos.** Las que inventario dispara hacia módulos todavía no implementados (pedidos, proveedores, reservas y descuentos) se prueban **con simuladores** en la frontera entre módulos, y cada una tiene además una prueba de integración completa **omitida** hasta implementar el otro módulo (D-39 a D-52). El relevamiento y los contratos están en [Dependencias_externas_inventario.md](Dependencias_externas_inventario.md).

**Fuera de alcance de estas pruebas:**

| Elemento | Documento | Dónde se probará |
|---|---|---|
| Confirmar la contraseña del gerente al modificar la fórmula | CU-24 pasos 5-7, CO-27 | Vista de la fórmula, con el módulo de usuarios (D-45) |
| Preguntar al usuario si inicia la reposición al modificar el umbral | CU-26 paso 6 | Vista de modificación del umbral (D-41) |
| Notificaciones y auditoría de cada operación | CU-116, CU-117, RNF-01, RNF-10 | Sus propios módulos (D-42) |
| Aplicar un precio de compra elegido en la comparación de proveedores | CU-40, CO-44 a CO-46 | Módulo de proveedores (es proveedores quien llama a inventario) |
| Operaciones de `:Sistema` (pantallas, mensajes, filtros y búsquedas: CU-15 a CU-22) | DSS/DSD | Pruebas de vistas y formularios |

---

## 2. Documentación de referencia

| Fuente | Elementos usados |
|---|---|
| Modelo relacional (`docs/modelo_relacional.dbml`) | `Producto`, `ProductoEmpaquetado`, `ProductoFraccionado`, `Categoria`, `Marca`, `Modelo`, `Tamano`, `formula_calculo` |
| Casos de uso extendidos (TF §6.6.2) | CU-01 a CU-14, CU-23 a CU-26 |
| Contratos (TF §6.9) | CO-02, CO-04, CO-06, CO-08, CO-10 a CO-31 |
| DSD (TF §8.1) | CO-01 a CO-31 |
| Requisitos (TF §7) | RF-01 a RF-06 |
| Decisiones del autor | D-01 a D-78, D-104 y D-179 a D-181 (sección 3) |
| Dependencias externas | [Dependencias_externas_inventario.md](Dependencias_externas_inventario.md) (DEP-01 a DEP-07) |

---

## 3. Decisiones del autor aplicadas

Resuelven contradicciones o vacíos de la documentación. Tienen prioridad sobre el texto del TF, el MR y los DSD hasta que estos se actualicen (sección 8).

| ID | Decisión |
|---|---|
| D-01 | `precio_compra` y `precio_venta` son opcionales para el usuario pero nunca nulos: si no se carga el precio de compra, ambos quedan en 0. |
| D-02 | Las categorías raíz no repiten nombre entre sí. Una subcategoría puede llamarse igual que una raíz distinta de su padre, pero no igual que su padre ni que una hermana. Subcategorías de padres distintos pueden repetir nombre. La comparación no distingue mayúsculas. |
| D-03 | El producto fraccionado no tiene umbral mínimo (RF-02 tiene un error). |
| D-04 | Las tablas intermedias y los nombres de tabla pueden seguir el estilo de Django. Las clases del dominio usan los nombres del MR. |
| D-05 | Se respetan los nombres y medidas de los atributos del MR. |
| D-06 | Las claves primarias son las de Django (entero autoincremental) y las relaciones se nombran al estilo Django (`categoria`, `padre`, en lugar de `id_categoria`, `id_padre`). |
| D-07 | Baja lógica con el atributo `baja`. |
| D-08 | `Producto.tipo_producto` se mantiene, con los valores del enum `tipo_producto` del MR (Empaquetado, Fraccionado). |
| D-09 | Valores por defecto: IVA 21, ganancia 103, cantidad de reposición 50, umbral mínimo 30 (RF-03). |
| D-10 | `Producto.nombre` admite 100 caracteres. |
| D-11 | Stock igual al umbral es "Stock ideal"; "Stock bajo" solo si es estrictamente menor. |
| D-12 | `estado_stock` pertenece a `Producto`; el fraccionado solo puede estar en "Stock ideal" o "Sin stock". |
| D-13 | Los precios se redondean a 2 decimales (centavos). |
| D-14 | Categoría, Marca, Modelo y Tamaño tienen `baja` (baja lógica). Un producto dado de baja no cuenta como asignado a su clasificación. |
| D-15 | Las validaciones de dominio están en el modelo, no solo en los formularios. |
| D-16 | La unicidad de nombres de las clasificaciones se aplica solo a registros activos. |
| D-17 | Las subcategorías dadas de baja no impiden la baja de su categoría padre. |
| D-18 | Si el nombre del fraccionado supera 100 caracteres, más adelante se agregará un mensaje de error claro. **Resuelta por D-58.** |
| D-19 | Con precio de compra 0, el precio de venta es 0 sin aplicar la fórmula, y el recálculo masivo omite esos productos. |
| D-20 | `cant_stock` admite hasta 2 decimales solo en un fraccionado medido por peso. El empaquetado siempre es entero (aunque se mida por peso). |
| D-21 | `cod_producto` solo admite letras y dígitos: sin espacios, guiones ni otros símbolos. |
| D-22 | Todo guardado ejecuta la validación completa del modelo. |
| D-23 | Las reglas críticas también se controlan en la base de datos. |
| D-24 | Los tests anteriores del proyecto se eliminaron y se reemplazan por pruebas trazables a la documentación. |
| D-25 | Los datos de inventario y descuentos de la base de desarrollo se borraron para aplicar los cambios. |
| D-26 | Pruebas y documentos usan la numeración de CU, CO y RF del TF. |
| D-27 | Los métodos se escriben en *snake_case*; sus nombres no necesitan copiar los de los DSD, pero deben ser descriptivos y breves. |
| D-28 | Nombres cortos cuando la clase da el contexto (`ProductoEmpaquetado.crear()`), y el mismo nombre para la misma acción en clases distintas. Las consultas simples usan el ORM de Django. |
| D-29 | El precio del fraccionado es el precio de **venta** del paquete dividido por su contenido (los DSD de CO-02 y CO-46 tienen un error). |
| D-30 | La baja del empaquetado también lo da de baja a él (omisión en el DSD de CO-06). |
| D-31 | `dar_baja()` se rechaza si no se cumple alguna condición (clasificación con productos activos, categoría con subcategorías activas). |
| D-32 | Las condiciones que dependen de módulos no implementados quedan fuera hasta que estos se implementen. |
| D-33 | El alta de una categoría recibe la categoría padre (opcional); sin padre es una categoría raíz. |
| D-34 | Lista de métodos del dominio aprobada (sección 4), con la modificación de D-38. |
| D-35 | Si no se carga la cantidad en stock del empaquetado, queda en 0. |
| D-36 | La confirmación de contraseña del gerente se implementará con el módulo de usuarios. |
| D-37 | Un dato inválido se informa con el error de validación de Django, indicando el campo afectado. |
| D-38 | Donde el alta no tiene reglas propias (Categoría, Marca, Modelo, Tamaño) se usa el alta nativa de Django, `objects.create()`, en lugar de un método `crear()`. Los productos mantienen `crear()` porque su alta tiene reglas propias (CU-01, CU-04). |
| D-39 | La conexión con un módulo no implementado es una función en el `servicios.py` de ese módulo, que por ahora lanza `NotImplementedError`. (DEP-01 y DEP-02, provisoriamente, devuelven `False`: ver D-679.) Si el módulo no existe se crea su esqueleto de app; en `ventas` solo se agrega el archivo; en `descuentos`, las funciones van separadas de lo anterior con un comentario. Las pruebas reemplazan la función donde inventario la usa. |
| D-40 | Cada caso de prueba declara sus simuladores con la respuesta que corresponde a su situación. |
| D-41 | La reposición automática se inicia sin confirmación del usuario cuando el stock disminuye por fraccionamiento (o venta) y queda bajo el umbral. Al modificar el umbral (CU-26) se le pregunta al usuario, en la pantalla. Ver D-70. |
| D-42 | Notificaciones y auditoría se implementan y prueban en sus propios módulos. |
| D-43 | Los simuladores se usan solo en las fronteras con otros módulos o servicios externos. |
| D-44 | Si un módulo consultado falla durante una baja, la baja no se realiza. |
| D-45 | La contraseña del gerente la verifica `:Sistema` con el módulo de usuarios; `FormulaCalculo.modificar(iva, ganancia)` no cambia. |
| D-46 | CP-13 y CP-36 verifican solo el resultado, sin simular piezas internas de inventario. |
| D-47 | ~~Si el usuario baja el stock por debajo del umbral al modificar un producto (CU-02), no se inicia la reposición. Ver D-70.~~ Sin efecto: el stock ya no se modifica a mano (D-179). |
| D-48 | Si un módulo externo falla durante cualquier proceso (baja, fraccionamiento, aumento de stock), el proceso no se completa y no queda nada modificado. El alta ya no está incluida (D-217). |
| D-49 | Dar de baja algo ya dado de baja se rechaza (la pantalla no lo ofrece). |
| D-50 | El fraccionado no se da de baja por separado de su paquete: si se intenta, se rechaza. |
| D-51 | A pedidos y a consultas de disponibilidad solo se les consulta por productos empaquetados; a reservas, también por el fraccionado. |
| D-52 | Cada dependencia tiene una prueba de integración completa, sin simuladores, omitida hasta implementar el módulo correspondiente. |
| D-53 | Las condiciones propias de la reposición automática (no repetirla si hay una consulta automática pendiente; no iniciarla si hay un pedido pendiente del producto) las revisa proveedores; inventario solo avisa. |
| D-54 | La operación que devuelve la fórmula de cálculo vigente (DSD CO-25 `obtenerFormulaCalculo`) se llama `obtener_formula()`. |
| D-55 | Las operaciones del dominio se implementan de a una, cada una con su ciclo rojo → verde y la aprobación del autor. |
| D-56 | Una baja rechazada se informa con un error general (sin campo): el mensaje explica el motivo al usuario. |
| D-57 | Si se carga un código de fraccionado en un producto no fraccionable, el alta se rechaza con error en el código del fraccionado (control de seguridad, aunque la pantalla bloquee ese dato). |
| D-58 | La pantalla limita el nombre de todo producto a 89 caracteres, para que el nombre del fraccionado ("… - a granel") no supere 100. El modelo mantiene 100, como el MR. |
| D-59 | `precio_venta` pasa a `number(12,2)`. Si el precio de venta calculado supera ese máximo, el alta se rechaza con error en el precio de compra. |
| D-60 | Los campos enteros (`umbral_minimo`, `cant_reposicion`, y más adelante `iva` y `ganancia`) se controlan en el `save()` de cada modelo, **antes** de la validación de Django (que truncaría 2,5 a 2 sin avisar), con la función común `es_entero()`. Si hay un decimal, se informa primero ese error. |
| D-61 | En la modificación (CU-02, CU-05), todos los datos modificables son obligatorios: ninguno puede quedar vacío. |
| D-62 | Al modificar, el precio de compra puede ser 0 (mayor o igual a 0); solo se rechaza si queda vacío. |
| D-63 | `save()` del empaquetado mantiene la conversión de un precio de compra vacío en 0 como medida de seguridad, aunque `crear()` y `modificar()` no la necesiten. |
| D-64 | `modificar_umbral()` devuelve el producto actualizado, como indica el DSD de CO-31. La pregunta por la reposición (CU-26 paso 6) la hace `:Sistema` después de recibirlo, comparando stock y umbral (D-41). |
| D-65 | Si con la fórmula nueva el precio de venta de algún producto superara el máximo, la fórmula no se aplica: se informa con un error general que nombra el producto y no cambian ni la fórmula ni los precios. |
| D-66 | El recálculo de precios por un cambio de fórmula omite los productos dados de baja. |
| D-67 | `sincronizar_con_origen()` toma del paquete los datos heredados **y** recalcula el precio de venta del fraccionado, como `modificarProductoFraccionado` y `recalcularPrecioVenta` en el DSD de CO-04. No guarda: lo hace quien la llama. |
| D-68 | Los precios se redondean a centavos con redondeo comercial: cuando el resultado cae justo en la mitad, sube (0,025 → 0,03). |
| D-69 | Nuevo flujo de fraccionar (DSD CO-29): `:Sistema` → `ProductoEmpaquetado.fraccionar(cantidad)`; el empaquetado descuenta su stock (`descontar_stock()`, que devuelve solo las unidades obtenidas) y le aumenta el stock a su fraccionado (`aumentar_stock()`). |
| D-70 | La reposición automática se inicia siempre que un empaquetado activo quede con stock por debajo de su umbral, sea cual sea la operación que lo provocó, salvo tres excepciones que conservan lo ya decidido: el alta (CU-01) y la modificación del producto (CU-02, D-47) no la inician, y al modificar el umbral (CU-26) se le pregunta al usuario (D-41, D-64). El aviso a proveedores se hace cuando la operación ya quedó confirmada; si falla, la operación no se deshace (excepción a D-48). Las notificaciones sobre la reposición, incluidas sus fallas, las maneja proveedores. |
| D-71 | Al fraccionar un empaquetado con descuento por expiración, se descuentan `cantidad_a_fraccionar` paquetes de sus lotes desde el que vence primero; si un lote no alcanza, se sigue con el siguiente. Ocurre siempre, tenga o no descuento el fraccionado. |
| D-72 | Si el fraccionado tiene descuento por expiración, se le propone un lote por cada lote descontado del empaquetado (misma fecha; cantidad = paquetes descontados × cant_paquete). La propuesta no se guarda: `fraccionar()` la devuelve a `:Sistema`, que inicia CU-91 con ella precargada. Si se abandona la pantalla, las unidades quedan pendientes para la carga manual. |
| D-73 | La carga de lotes del fraccionado es obligatoria: "cancelar" la propuesta significa cargar los lotes a mano. |
| D-74 | Inventario resume la interacción con descuentos al fraccionar en un solo punto de contacto (DEP-07c, `descontar_lotes_por_fraccionamiento(paquete, cantidad_a_fraccionar)`), que solo llama si el producto es expirable. Responde `None` (el fraccionado no tiene descuento), `[]` (tiene descuento pero no hay propuesta: carga manual) o la propuesta. Si falla, el fraccionamiento no se completa (D-48). |
| D-75 | Fraccionar un producto dado de baja se rechaza. |
| D-76 | En el alta de un empaquetado expirable, los lotes no se piden en el alta del producto sino a partir del alta de su descuento por expiración (CU-90 → CU-91). Un fraccionado nunca se da de alta con unidades. |
| D-77 | Las unidades de un producto expirable con descuento por expiración siempre están cargadas en lotes. Si su stock aumenta, se pide la carga de lotes (CU-91, DEP-07b; **modificado por D-234:** ya no lo pide el modelo, sino la pantalla que provocó el aumento); si disminuye, se descuenta esa cantidad de sus lotes desde el que vence primero (DEP-07d). Se revisa al guardar (empaquetado y fraccionado), como la reposición; no aplica al alta (D-76) ni al fraccionamiento (DEP-07c). Si el aviso falla, la operación se deshace (D-48). Inventario avisa siempre que un expirable cambia de stock; si el producto no tiene descuento, descuentos no hace nada. |
| D-78 | Helpers anteriores a las pruebas: se mantienen los que usan las operaciones del modelo para cumplir reglas documentadas (`validar_codigo`, `CENTAVOS`, `CIEN`, `CERO`, `factor`, `PROFUNDIDAD_MAXIMA`, `nivel`, `admite_stock_decimal()`, `asignar_tipo_producto()`, `propagar_al_fraccionado()`, `CAMPOS_HEREDADOS`, `SUFIJO_NOMBRE`, `dividir_por_contenido()`), probados a través de las operaciones. Los que solo sirven para mostrar datos (`formatear_decimal()`, `cant_stock_texto`, `cant_paquete_texto`, `expresion`, `es_fraccionado`, `obtener_inst_hija`) se deciden al adaptar las vistas. `calcular_precio_compra()` se quitó (sin uso en el modelo). |
| D-104 | El código identificador (del producto y del fraccionado) solo admite letras **mayúsculas** y dígitos; el modelo rechaza las minúsculas. La pantalla convierte a mayúsculas lo que escribe el usuario (eso lo verifican las pruebas de la pantalla). |
| D-179 | **El stock no se modifica a mano** (decisión del autor, 19/10/2026). Ni el empaquetado ni el fraccionado: el stock sale de la modificación (CU-02, CU-05, CO-04, CO-08 y sus DSD) y de su pantalla, y una pantalla que reciba el dato igual lo ignora. Solo cambia por procesos del sistema (fraccionar, ventas, pedidos, lotes vencidos). El stock inicial del alta se mantiene. El admin se comporta igual: en el alta se cargan todos los datos (también el stock inicial) y, al modificar un empaquetado, quedan de solo lectura los que CU-02 no permite modificar (código, si es fraccionable, medición, contenido del paquete, si es expirable y stock). D-47 queda sin efecto. |
| D-180 | **Reacciones al cambio de stock.** Se mantienen al guardar el producto, para cualquier proceso que cambie el stock: un aumento pide la carga de lotes y una disminución descuenta de los lotes (D-77; **modificado por D-234:** el aumento ya no se revisa al guardar), y una disminución que deja el empaquetado bajo el umbral inicia la reposición (D-70). Los casos que las probaban con la modificación manual se rehacen con un proceso que cambia el stock. |
| D-181 | **Casos eliminados:** CP-66 (recalcular el estado al modificar el stock) y CP-78 (precisión del stock al modificar el fraccionado), en este documento, y CP-210 (stock del fraccionado en la pantalla de modificación), en el de pantallas. Sus números quedan sin usar. La precisión del stock del fraccionado sigue probada en CP-75 y el estado de stock, en CP-49 y CP-80. |
| D-216 | **Pedido del descuento por expiración en el alta (DEP-07a, redefinido).** El alta del producto (`ProductoEmpaquetado.crear`) ya no avisa a descuentos: registra el producto, y su fraccionado si es fraccionable, sin más. Después de registrar un producto expirable, la pantalla del alta llama a `solicitar_descuento_expiracion(usuario, paquete)`, que devuelve la dirección de la ventana del alta del descuento por expiración de ese producto, o `None` si el usuario no tiene el permiso de crearlo (lo decide descuentos). Con una dirección, la respuesta lleva a esa ventana en lugar de recargar la pantalla; con `None`, recarga como siempre. Solo se pasa el paquete: al terminar su ventana (creado o cancelado), descuentos pide el del fraccionado (CU-90 para cada uno). El mensaje de éxito del alta aparece cuando, al final, se recarga la pantalla del inventario. Corrige el contrato anterior, que suponía que la llamada podía esperar la respuesta del usuario dentro del alta. |
| D-217 | **Una falla de descuentos no deshace el alta** (corrige D-48). Se admite un producto expirable sin descuento: es lo que queda si el usuario cancela (CU-90, secuencia alternativa 3) y lo que resuelve el alta manual (CU-119). Si `solicitar_descuento_expiracion` falla, el producto queda registrado, se recarga la pantalla con el mensaje de éxito y se agrega el aviso No se pudo solicitar el descuento por expiración de "X". Puede crearlo desde la pantalla de descuentos. Si el alta del producto falla, no se pide el descuento. |
| D-218 | **Pruebas del pedido del descuento.** CP-100 a CP-102 pasan del documento del modelo al de pantallas (sección 11.1), con el mismo número, porque el pedido ahora lo hace la pantalla: CP-100, un expirable abre la ventana; CP-101, cuándo no se pide (no expirable, sin el permiso, alta fallida); CP-102, falla de descuentos. CP-111 (integración con el módulo real) también pasa, omitida hasta el paso 9 de descuentos. Mientras tanto `solicitar_descuento_expiracion` lanza `NotImplementedError`, así que en el sistema real el alta de un expirable termina con el aviso de D-217. |
| D-234 | **Pedido de la carga de lotes (DEP-07b, redefinido como DEP-07a, D-216).** El modelo ya no avisa a descuentos cuando aumenta el stock de un expirable: el aumento se completa y las unidades nuevas quedan por cargar en el descuento hasta que se carguen. La carga la pide la pantalla que provocó el aumento, con `solicitar_carga_de_lotes(usuario, producto)`, que devuelve la dirección de la ventana de carga de lotes o `None`. Se inicia al confirmar la llegada de un pedido (CU-103; varios productos, ventanas en cadena), al crear el descuento de un producto con stock y al fraccionar si el fraccionado tiene descuento. Solo la disminución se sigue revisando al guardar (D-77): si su aviso falla, se deshace. CP-103, CP-105, CP-112 y CP-126 se reescriben (detalle en el documento del modelo de descuentos). |
| D-282 | **Historial de cambios del producto** (CU-121; MR `HistorialProducto`). Cada entrada guarda el estado del producto después del alta o del cambio, con la fecha y la hora: el tipo, el código, el nombre, el precio de venta, las clasificaciones (categoría, marca, tamaño y modelo, por su nombre: si después se renombra una, la entrada conserva el nombre que tenía) y, en un empaquetado, el precio de compra, el umbral mínimo y la cantidad de reposición (en un fraccionado quedan vacíos). No guarda el usuario: eso lo registra la auditoría (respuesta del autor, 25/10/2026). El registro lo hace el modelo del producto, así cualquier operación que cambie esos datos lo genera, también las de módulos futuros (por ejemplo, aplicar un precio de compra de un proveedor, CU-40). |
| D-283 | **Qué genera una entrada** (respuestas del autor, 25/10/2026): el alta y los cambios en los datos que guarda el historial (D-282). El stock, el estado de stock y la baja no generan entradas. Una modificación confirmada sin cambiar ningún dato tampoco. |
| D-284 | **Lo que hereda el fraccionado** (CU-121, secuencia alternativa 2): si cambian las clasificaciones o el precio de venta de un empaquetado, se registra también una entrada para su fraccionado. El nombre, el precio de compra, el umbral y la reposición del paquete no los hereda: no generan entrada en el fraccionado. |
| D-285 | **Modificar la fórmula** (CU-24, CU-23): cambia el precio de venta de los productos, así que se registra una entrada por cada producto (empaquetado o fraccionado) cuyo precio de venta cambió. |
| D-286 | **Si falla el registro**, el alta o el cambio no se guardan (respuesta del autor, 25/10/2026): la entrada se registra en la misma operación. |
| D-287 | **Al dar de baja un producto**, sus entradas se conservan (respuesta del autor, 25/10/2026). Solo al borrar físicamente un producto, cosa que hace únicamente `poblar_inventario --limpiar`, se borra su historial con él. Después de implementar, se vuelve a poblar la base para que cada producto tenga la entrada de su alta. |
| D-288 | **Admin del historial** (respuesta del autor, 25/10/2026): el historial se consulta también desde el admin, como herramienta de respaldo; no se agregan, modifican ni borran entradas desde ahí. |
| D-328 | **Opciones en la base** (respuesta del autor, 27/10/2026). Django guarda los atributos con opciones como texto común, no como el enum del modelo relacional, y las opciones solo se controlaban en la validación: escribiendo directamente en la base, se aceptaba cualquier texto. Es el mismo hueco que se encontró en ventas (D-327). Cada atributo con opciones tiene además una restricción en la base que admite solo sus opciones: `tipo_medicion`, `estado_stock` y `tipo_producto` del producto, y `tipo_producto` del historial. |
| D-341 | **El fraccionamiento bloquea los productos** (respuesta del autor, 28/10/2026). `fraccionar` hace todo en una sola transacción: bloquea el paquete y su fraccionado (`select_for_update`, en el orden de su clave, como la venta, para que nunca se esperen uno al otro), lee el stock de los dos de la base (no el de los productos leídos antes), controla que la cantidad no lo supere (La cantidad a fraccionar supera el stock disponible.) y recién entonces descuenta los paquetes, suma lo obtenido al fraccionado y ajusta los lotes. Si se está registrando una venta de alguno de los dos, el fraccionamiento espera a que termine; si se está fraccionando, la venta espera. Sin el bloqueo, un fraccionamiento confirmado durante una venta guardaba el stock que había leído antes y la venta se perdía del stock. El stock no se modifica a mano (solo se carga en el alta), así que la modificación del producto no tiene este problema. **Corregido por D-530:** la modificación sí lo tenía, porque guarda el producto entero. |
| D-374 | **La baja y los cobros pendientes** (respuestas del autor, 28/10/2026, paso 8 de ventas). La baja del producto bloquea primero el producto (`select_for_update`) y recién después controla los pendientes: así una orden de Mercado Pago (que también lo bloquea) y una baja simultáneas se esperan, y no se cuela una orden ni una reserva entre el control y la baja. Además de los pedidos, las consultas y las reservas pendientes, controla los cobros pendientes del producto y de su fraccionado (`producto_en_cobro_pendiente`, D-372): No se puede dar de baja: el producto está en un cobro pendiente. La baja, `fraccionar` y la pantalla de inventario vencen primero las órdenes pasadas de plazo (`vencer_cobros_pendientes`, D-371), para trabajar con el stock real. |
| D-530 | **Las modificaciones del producto bloquean el producto** (respuesta del autor, 09/11/2026; corrige la última oración de D-341). La modificación del empaquetado (`modificar`), la de su umbral (`modificar_umbral`) y la del fraccionado (`modificar`) guardan el producto entero, con el stock que tenía cuando se leyó: si entretanto una venta, una orden de Mercado Pago, una confirmación de reserva o un fraccionamiento cambiaba el stock, se perdía ese cambio (si había bajado, volvía al número viejo; si había subido, `save()` lo tomaba como una disminución y descontaba lotes de más). Ahora cada una hace todo en una sola transacción: bloquea el producto (`select_for_update`, como la venta, D-332), lo vuelve a leer de la base, controla que siga activo (D-531) y recién entonces aplica los datos nuevos y lo guarda. Así el stock guardado es siempre el de la base, y la modificación y una operación que cambia el stock del mismo producto se esperan. Si dos usuarios modifican a la vez los datos del mismo producto, queda lo que guardó el último (como en clientes). |
| D-531 | **Un producto dado de baja mientras se lo modifica** (respuesta del autor, 09/11/2026). El guardado del producto entero también escribía la baja que se había leído: si otro usuario lo daba de baja mientras tanto, la modificación lo reactivaba. Ahora, al volver a leerlo (D-530), si está dado de baja la modificación y la del umbral se rechazan con el error general No se puede modificar: el producto está dado de baja.; el producto queda dado de baja y sin cambios, y el objeto vuelve a coincidir con la base. En el fraccionado, que solo se da de baja con su paquete, igual. |
| D-532 | **La fórmula bloquea los productos que recalcula** (respuesta del autor, 09/11/2026). `recalcular_precios` leía los empaquetados y los guardaba uno por uno sin bloquearlos: una venta o una baja entre la lectura y el guardado se perdía (el stock volvía al leído, o el producto se reactivaba). Ahora, dentro de la transacción de la modificación de la fórmula, bloquea en el orden de su clave (como la venta, para que nunca se esperen una a la otra) los empaquetados activos con precio de compra mayor a 0 y los lee de la base; uno dado de baja mientras tanto ya no está entre los activos y se saltea, como los demás dados de baja (D-65). Del fraccionado se guardan solo el precio de venta y los datos que hereda, no su stock. |
| D-533 | **El admin de productos guarda con las operaciones del modelo** (respuesta del autor, 09/11/2026, como el admin de clientes, D-528). Al modificar un empaquetado existente, el admin guarda con `modificar` y `modificar_umbral` (cada una registra su entrada del historial solo si cambió algo, D-283); al modificar un fraccionado, con `modificar` (solo el nombre). Así aplica D-530 y D-531. Un producto dado de baja solo se consulta: su página no tiene datos para modificar. Si otro usuario lo da de baja mientras se lo modifica desde el admin, el cambio se rechaza con la página de error del admin y el producto sigue dado de baja (como CP-1019). El alta desde el admin no cambia. |
| D-679 | **La baja funciona hasta implementar pedidos y proveedores** (decisión del autor, 12/11/2026; modifica D-39 para DEP-01 y DEP-02, y la nota de D-141). Provisorio: mientras los módulos de pedidos y de proveedores no estén implementados, `producto_en_pedido_pendiente` (DEP-01) y `producto_en_consulta_pendiente` (DEP-02) devuelven `False` en lugar de lanzar `NotImplementedError`: todavía no puede haber pedidos ni consultas de disponibilidad registrados, así que ningún producto participa de uno, y la baja de un producto funciona en el sistema real. Cuando se implemente cada módulo, su función responde con los datos reales. No cambia ninguna prueba: las de inventario reemplazan esas funciones con simuladores (D-40), y CP-106, CP-107 y CP-281 siguen omitidas hasta implementar los módulos (D-52). La reposición automática (DEP-05) queda como está: su falla no bloquea nada (se registra y la operación sigue). |
| D-534 | **Cómo se prueba** (respuesta del autor, 09/11/2026). Con los módulos de ventas y descuentos reales. Que se usa el stock de la base: con el producto leído antes de que otra operación cambie su stock, como CP-636. Que se esperan: con dos conexiones simultáneas, como CP-632 a CP-635. Que se rechaza un producto dado de baja mientras tanto: con el producto leído antes de la baja. En el admin, la otra operación se hace desde otra conexión justo antes de guardar (técnica de D-514). En las pantallas, D-535. |
| D-700 | **El modelo no se rompe con números fuera de rango** (aprobado por el autor, 12/11/2026, al encontrar que un precio de 31 cifras rompía la pantalla; D-59). Las operaciones del modelo (`crear`, `modificar`, `modificar_umbral` de los productos y `modificar` de la fórmula) controlan los mismos topes de D-699, con los mismos mensajes, antes de calcular el precio de venta: un precio de compra de cualquier largo se rechaza con &quot;El precio de compra no puede superar 99.999.999,99.&quot; en lugar de romperse al hacer la cuenta, y el contenido, el stock, el umbral, la reposición y la ganancia fuera de rango informan su mensaje propio en lugar del genérico de Django. |
| D-704 | **Otros valores por defecto** (respuesta del autor, 12/11/2026; como D-09). `es_expirable` y `es_fraccionable` son falsos por defecto y `estado_stock` es &quot;Sin stock&quot;. El alta siempre carga los tres (las casillas las elige la persona; el estado del stock lo calcula el sistema), así que no cambian lo que hace el sistema; el modelo relacional los agrega. `cant_paquete` no tiene valor por defecto (corrección del autor, 12/11/2026): lo carga siempre la persona, y es mayor a 0 (CP-43). |
| D-710 | **El lote es del producto** (decisión del autor, 13/11/2026; MR `Lote`; CU-90, CU-91 y CU-119 del TF del 13/11; reemplaza lo que D-147 y D-410 dicen del lote). `Lote` pasa del módulo de descuentos al de inventario, con `producto` (referencia a `Producto`, empaquetado o fraccionado; sus lotes se consultan con `producto.lotes`), `cant_unidades` (hasta 8 dígitos con 2 decimales) y `fecha_expiracion`. No tiene referencia al descuento: el descuento por expiración lee los lotes de su producto (`descuento.producto.lotes`). La fecha identifica al lote dentro de su producto: la base no admite dos lotes del mismo producto con la misma fecha (`lote_fecha_unica_por_producto`, en lugar de `lote_fecha_unica_por_descuento`); dos productos distintos sí. Los lotes se ordenan por vencimiento. Si se borra físicamente un producto (solo lo hace `poblar_inventario --limpiar`), se borran sus lotes. Todo producto expirable lleva sus unidades en lotes, tenga o no descuento por expiración; uno no expirable no tiene lotes. |
| D-711 | **Las operaciones de los lotes pasan al producto** (nombres aprobados por el autor, 13/11/2026). Las operaciones de los lotes del descuento por expiración pasan a `Producto`, con las mismas reglas (D-155 a D-162, D-235, D-340, D-410 y D-411, salvo lo que corrigen D-712 a D-715) y sin depender de que el producto tenga un descuento: `unidades_por_cargar()`, `cargar_lotes(lotes, fecha)` (antes `asociar_lotes`; el nombre viene de CU-91, &quot;Carga/Modificación de lotes&quot;), `descontar_lotes(cantidad, fecha)`, `descontar_del_lote(fecha_expiracion, cantidad)` y `quitar_lotes_vencidos(fecha)`; `calcular_propuesta_lotes(lotes_descontados, cant_paquete)` pasa a `ProductoFraccionado`, que recibe la propuesta. Se eliminan del descuento, como `Usuario.registrar` (D-681): no quedan copias sin uso. `cargar_lotes` sigue bloqueando el producto y comparando con el stock de la base (D-340) y venciendo antes las órdenes de Mercado Pago pasadas de plazo (D-375). |
| D-712 | **Qué productos admiten la carga** (decisión del autor, 13/11/2026). `cargar_lotes` se rechaza, con un error general y sin cambiar nada, en un producto no expirable (&quot;El producto no es expirable.&quot;) y en uno dado de baja (&quot;El producto está dado de baja.&quot;; antes, &quot;El descuento está dado de baja.&quot;). |
| D-713 | **Los lotes de un producto dado de baja quedan congelados** (decisión del autor, 13/11/2026; reemplaza D-269 en lo que se refiere a los lotes). Al dar de baja un producto expirable, sus lotes se conservan sin cambios: `descontar_lotes`, `descontar_del_lote`, `devolver_a_lotes` y `quitar_lotes_vencidos` no hacen nada (descontar devuelve una lista vacía) y la tarea diaria no lo procesa. Dar de baja un **descuento** ya no congela lotes: los lotes son del producto y se siguen cargando, descontando y venciendo como siempre; el descuento dado de baja solo deja de aplicarse. |
| D-714 | **Descontar más de lo cargado** (decisión del autor, 13/11/2026; corrige D-161 y lo unifica con D-172). `descontar_lotes` descuenta hasta lo cargado: si se pide descontar más unidades que las que hay en los lotes (porque hay unidades sin cargar), descuenta todos los lotes y sigue, sin informar un error, porque el stock ya cambió. Antes había dos reglas: el método del descuento rechazaba (&quot;No hay tantas unidades cargadas en los lotes.&quot;) y el servicio que usa el sistema recortaba la cantidad antes de llamarlo, así que el rechazo nunca ocurría. Devuelve los lotes descontados, como pares (fecha de vencimiento, cantidad). |
| D-715 | **Devolver unidades a los lotes** (`devolver_a_lotes(lotes)`, nombre aprobado por el autor, 13/11/2026; reemplaza al servicio `devolver_unidades_a_lotes` de descuentos, D-375). Recibe pares (fecha de vencimiento, cantidad), los que se descontaron al apartar el stock de una orden de Mercado Pago que no se aprobó: suma la cantidad al lote de esa fecha o, si ya no existe, lo vuelve a crear, aunque la fecha haya pasado (lo elimina después la venta siguiente o la tarea diaria). No cambia el stock. En un producto no expirable o dado de baja no hace nada. No pide la notificación de la promoción (D-717). |
| D-716 | **Los servicios de lotes de descuentos se eliminan** (decisión del autor, 13/11/2026; reemplaza DEP-07c, DEP-07d y `devolver_unidades_a_lotes`). Los lotes ya no son de descuentos, así que inventario y ventas usan directamente las operaciones del producto: al disminuir el stock de un producto expirable activo (D-77), `descontar_lotes(diferencia)`; al fraccionar, `paquete.descontar_lotes(cantidad)` y, con lo descontado, `fraccionado.calcular_propuesta_lotes(...)`; ventas, `descontar_lotes`, `descontar_del_lote` y `devolver_a_lotes`. **Al fraccionar** un paquete expirable (su fraccionado también lo es), `fraccionar` devuelve siempre una lista como propuesta, tengan o no descuento el paquete y el fraccionado: los lotes de la propuesta, o una lista vacía si no se descontó ningún lote (el paquete no tenía lotes cargados); con un paquete no expirable, ninguna propuesta (`None`), como antes. |
| D-717 | **El punto de contacto con descuentos: `actualizar_descuento_expiracion(producto, antes, fecha)`** (DEP-11, en `descuentos/servicios.py`; aprobado por el autor, 13/11/2026). Cuando cambian los lotes de un producto, el estado de su descuento por expiración y la promoción los resuelve descuentos. Lo llaman, al final y dentro de su misma transacción, las operaciones que cambian lotes: `cargar_lotes`, `descontar_lotes`, `descontar_del_lote`, `quitar_lotes_vencidos` (si quitó alguno) y `devolver_a_lotes`. `antes` son todos los lotes del producto antes del cambio, como {fecha de vencimiento: unidades}: solo los pasa `cargar_lotes`, la única que puede sumar unidades por vencer; las demás pasan `None`. Si el producto tiene un descuento por expiración no dado de baja, recalcula su estado con los lotes y la fecha (D-155, D-156) y, si recibió `antes`, pide la notificación de la promoción cuando hay dentro de la anticipación un lote que antes no estaba o más unidades de uno que estaba (D-455). Sin un descuento vigente, no hace nada. Si falla, la operación de lotes se deshace entera, también el stock (D-48). `devolver_a_lotes` pasa `None` por decisión del autor: avisar de nuevo mandaría otro enlace y anularía los anteriores (D-582). |
| D-718 | **Las reservas que se quedan sin su lote.** Como hasta ahora, `cargar_lotes`, `quitar_lotes_vencidos` y la disminución de stock al guardar (D-77) piden a ventas, dentro de su transacción, que cancele las reservas que dejaron de tener su lote o su descuento vigente (`cancelar_reservas_obsoletas`); `descontar_lotes` y `descontar_del_lote` no lo piden: lo hace ventas al terminar la venta o la confirmación de la reserva. |
| D-719 | **La tarea diaria de los lotes** (decisión del autor, 13/11/2026). Una tarea nueva de inventario, `revisar_lotes`, todos los días a las **00:05**: para cada producto expirable no dado de baja que tiene lotes vencidos, los quita y descuenta su stock (`quitar_lotes_vencidos`, D-162), tenga o no descuento, con `ejecutar_operacion`: se anuncia sin usuario (lo hace el sistema) &quot;Vencimiento de lotes&quot; con el detalle `&quot;Latex interior 4 L&quot;: 10 unidades vencidas` (antes nombraba al descuento); si falla, se anuncia la falla con el nombre del producto y sigue con los demás. La reposición automática se inicia como en cualquier disminución de stock (D-278). La tarea de descuentos (`revisar_descuentos`, 00:00) ya no quita lotes (D-726): corre antes para ver que el lote de ayer ya no cuenta (D-165) y anunciar el fin del descuento; si la de lotes corriera primero, el estado cambiaría al quitar el lote y ese fin no se anunciaría. |
| D-720 | **El admin de los lotes** pasa al de inventario, solo de consulta, como antes (D-279): se ven el producto, la cantidad y la fecha de vencimiento; no se agregan, modifican ni borran lotes desde ahí. El admin de descuentos ya no tiene lotes. |
| D-721 | **Los datos de ejemplo** (decisión del autor, 13/11/2026). `poblar_inventario` carga los lotes de todos los productos expirables activos con stock, con `cargar_lotes`: hasta tres lotes, fechados desde hoy, que suman el stock; en algunos se quita el último lote, para que queden unidades por cargar. Repetirlo no duplica lotes. `poblar_descuentos` ya no crea lotes (D-727). |
| D-722 | **Los lotes que ya existen en la base** (decisión del autor, 13/11/2026). La migración pasa los lotes de cada descuento por expiración **no dado de baja** a su producto, con la misma cantidad y fecha. Los de los descuentos dados de baja se descartan: quedaron congelados, sin seguir las ventas, y no coinciden con el stock. Un producto expirable que queda sin lotes conserva su stock como unidades por cargar. Antes de aplicarla a la base real se hace un respaldo, con permiso del autor. |
| D-723 | **Las pruebas que cambian** (como D-684). Las pruebas de las operaciones de lotes del documento del modelo de descuentos pasan a este documento con el mismo número (sección 25), con el producto en lugar del descuento: CP-312 a CP-321, CP-323 a CP-329, CP-341 a CP-348, CP-493, CP-507, CP-508, CP-525, CP-529, CP-629 a CP-631, CP-738 a CP-740 y CP-805 a CP-809. Esperan lo mismo que antes, salvo las que se reescriben por una regla nueva: CP-321 (D-712), CP-325 (D-714), CP-341 a CP-347 (D-713, D-716: con o sin descuento), CP-507 y CP-508 (D-713), CP-525 (D-719), CP-739 (D-713, D-715) y CP-807 (D-710). De este documento se reescriben CP-103 a CP-105, CP-120, CP-122 a CP-127, porque simulaban los servicios eliminados (D-716) o pedían un descuento (CP-125, encontrado al escribir las pruebas: simula que falla DEP-11 en lugar de DEP-07c). Del documento de pantallas de inventario se reescriben CP-490 a CP-492, que también simulaban DEP-07c: el paquete tiene sus lotes reales y, como la propuesta existe siempre (D-716), en CP-491 desaparece el caso del fraccionado sin descuento (era igual al de DEP-07b sin ventana). Del documento del modelo de ventas se reescribe CP-728: al cancelar una orden de Mercado Pago, las unidades vuelven a los lotes aunque el descuento esté dado de baja (D-713, D-715). En el resto de los documentos, donde una precondición dice que **el descuento** tiene lotes, se lee que **su producto** los tiene: el resultado esperado no cambia; las pruebas los cargan con las operaciones del producto. |
| D-724 | **Cómo se prueba.** Pruebas unitarias del modelo sobre la base de prueba, en un archivo nuevo, `apps/inventario/tests/test_lotes.py`, con el módulo de descuentos real, salvo en CP-1315 y CP-1316, que simulan el punto de contacto para verificar cuándo y con qué datos se lo llama y qué pasa si falla. La tarea, en `apps/inventario/tests/test_tareas.py` (nuevo), ejecutándola directamente con la fecha. La migración (CP-1322), llevando la base de prueba a la migración anterior, cargando los lotes como estaban y aplicando la nueva. Las fechas se reciben como dato; la de referencia es el 18/10/2026. |
| D-879 | **Aplicar un precio de compra desde el gráfico de precios** (CU-40; CO-46 y su DSD; respuestas del autor, 15/11/2026; la pantalla, en el documento de pantallas de proveedores, D-870 a D-880). `ProductoEmpaquetado.aplicar_precio_compra(precio_compra, nombre=None)` cambia el precio de compra y, al guardar, se recalculan el precio de venta del paquete y el de su fraccionado. Con un nombre, cambia también el nombre del paquete y el de su fraccionado (&quot;&lt;nombre&gt; - a granel&quot;). Como la modificación (D-530), se hace con el producto bloqueado y releído: uno dado de baja mientras tanto no se modifica (&quot;No se puede modificar: el producto está dado de baja.&quot;). Todo en una transacción: si algo falla (el precio de venta superaría el máximo, el nombre del fraccionado superaría los 100 caracteres), no cambia nada. Devuelve el producto. |
| D-898 | **La consulta pendiente real** (paso 7 del módulo de proveedores; respuestas del autor, 15/11/2026; la decisión completa está en <a href="../../Proveedores/pruebas/PRUEBAS_proveedores_pantallas.md">PRUEBAS_proveedores_pantallas.md</a>). `producto_en_consulta_pendiente` (DEP-02) deja de ser provisoria (D-679): un empaquetado está en una consulta pendiente si es un item de alguna consulta de disponibilidad con estado Pendiente. CP-107 deja de estar omitida: arma su consulta con la operación real (`Consulta.consultar`, CU-32). |
| D-908 | **La limpieza de los casos y la clasificación** (respuestas 208 a 213 y 217 del autor, 16/11/2026). Se quitan, con su prueba, los casos que otro ya cubre, que se repiten o que son muy similares: CP-79 (lo cubre CP-63, por la operación real), CP-318 (CP-809), CP-329 y CP-507 (CP-1318, la tarea, que llama a la misma operación) y CP-341 (CP-104). Otros pasan a ser pasos del caso que queda: CP-118 a CP-09 (el redondeo justo en la mitad), CP-117 a CP-12 (el recálculo omite los dados de baja), CP-342 a CP-104 (con el descuento dado de baja) y CP-345 y CP-346 a CP-344 (con los descuentos activos y dados de baja); el caso que queda sigue probando lo que decían las decisiones de los que salen. CP-508 toma sus datos de prueba, que estaban en CP-507. Además, CP-01 a CP-05, CP-1314 y CP-1320 pasan de caja blanca a caja negra: revisan la estructura contra el modelo relacional o la configuración y no ejecutan caminos del código, que es lo que define a la caja blanca (anotado en los cambios pendientes del TF). |
| D-910 | **Las pruebas de caja blanca** (respuestas 208, 210, 214, 215, 218 y 222 del autor, 16/11/2026; plan de pruebas del TF, pág. 324). Se aplican, después de la fase verde, a las operaciones más complejas del módulo: fraccionar un producto, dar de alta un empaquetado, modificar la fórmula con el recálculo de los precios, dar de baja un producto y cargar los lotes. Para cada una se arma el grafo de la operación (las decisiones de la vista, el formulario y el modelo que se recorren en ella), se cuentan sus caminos independientes (el camino exitoso y uno por cada decisión con el otro resultado) y se verifica, con la cobertura de cada prueba, qué caso recorre cada camino. Se escribe un caso nuevo solo por cada camino que ningún caso recorre; su resultado esperado sale de la documentación. El objetivo no es el 100 % de cobertura (respuesta 214). Las ramas defensivas, que el sistema no puede alcanzar, quedan como protección y se anotan (respuesta 216). El análisis está en la sección 9. |
| D-911 | **Fraccionar un producto que otro usuario dio de baja mientras tanto** (encontrado por la caja blanca; respuesta 220 del autor, 16/11/2026; como la modificación, D-530 y D-531). Hoy el fraccionamiento controla la baja con el producto que leyó antes y, si otro usuario lo dio de baja en el medio, fracciona igual y deja al paquete activo de nuevo. Debe rechazarse: el modelo vuelve a leer la baja con el producto bloqueado y, si está dado de baja, informa &quot;No se puede fraccionar: el producto está dado de baja.&quot;, sin cambiar nada; la ventana muestra ese error, sin fraccionar, sin recargar y sin anunciar. Es una corrección del código, con su ciclo (fase roja, aprobación, fase verde, mutación). |
| D-940 | **Descontar los lotes salteando lo reservado** (reserva pasiva, paso 2, D-928 en el documento del modelo de ventas; respuestas 312 y 315). `descontar_lotes` descuenta, desde el lote que vence primero, solo las unidades que cada lote tiene sin reservar: deja las unidades reservadas por las reservas pendientes con descuento por expiración, que guardan su lote (`unidades_reservadas_por_lote`, D-930 en ventas). Por ejemplo, con 4 lotes de 5 y una reserva de 5 unidades del primero y 1 del segundo, una venta de 4 las toma del segundo y, si necesita más, sigue con el tercero y el cuarto. Una reserva por plazo no ocupa lotes: sus unidades salen de los lotes desde el que vence primero, como siempre; mientras el stock alcance, no importa de qué lote (respuesta 315). Lo usan la venta, la orden de Mercado Pago y, en el paso 3, el fraccionamiento. Si no alcanzan las unidades sin reservar (unidades sin cargar), sigue como antes, sin error. Por eso una venta (o una orden de Mercado Pago) ya no termina un lote reservado ni cancela su reserva; la cancelación por un lote eliminado sigue valiendo para las demás operaciones (cargar los lotes, quitar los vencidos, modificar el descuento). Al confirmar una reserva por plazo, sus unidades también salen del lote no reservado que vence primero (respuesta 319 d). Cambian, por esto, CP-950, CP-953, CP-983 y CP-1008 (en el documento del modelo de ventas). |
| D-941 | **Fraccionar solo lo no reservado** (reserva pasiva, paso 3, D-928 en el documento del modelo de ventas; respuestas 294 a y 327). `fraccionar` cancela antes las reservas vencidas (`cancelar_reservas_vencidas`, como la venta, D-937 en ventas) y, al descontar los paquetes, controla que la cantidad no supere los disponibles: el stock del paquete menos sus unidades reservadas (`unidades_reservadas`, D-929 en ventas). Si los supera, el error es el de siempre (&quot;La cantidad a fraccionar supera el stock disponible.&quot;), y no cambia nada. Los lotes del paquete ya saltean lo reservado (D-940). Las pruebas, en `apps/ventas/tests/test_reserva_pasiva.py`, porque necesitan reservas (como D-938 en ventas). |
| D-1000 | **Aumentar el stock de un empaquetado** (paso 1 de pedidos; respuesta del autor 535, 19/11/2026). `ProductoEmpaquetado.aumentar_stock(cantidad)`: con el producto bloqueado y releído, suma la cantidad (un entero mayor a 0: &quot;La cantidad a aumentar debe ser mayor a 0.&quot;, como el del fraccionado) y guarda, lo que recalcula el estado del stock; suma sobre el stock de la base, aunque haya cambiado después de leer el producto (CP-1853 paso 3, respuesta 544). No controla la baja: la usa recibir un pedido, y mientras el pedido está pendiente sus productos no se pueden dar de baja (respuesta del autor 541). En los que vencen no crea lotes: las unidades nuevas quedan por cargar, y la carga la pide la pantalla (como el alta y el fraccionamiento, con `solicitar_carga_de_lotes`). Si algo falla, no cambia nada. La usa recibir un pedido (D-995 en el documento del modelo de pedidos). |

---

## 4. Operaciones del dominio que se prueban

Nombres aprobados por el autor (D-27, D-28, D-34, D-38), con su origen en la documentación.

| Clase | Operación | Origen |
|---|---|---|
| `ProductoEmpaquetado` | `crear(...)` | DSD CO-02 `crearProductoEmpaquetado` |
| | `calcular_estado_stock()` | DSD CO-02 `calcularEstado` |
| | `calcular_precio_venta()` | CU-23; DSD CO-46 `recalcularPrecioVenta` |
| | `modificar(...)` | DSD CO-04 `modificarProductoEmpaquetado` |
| | `modificar_umbral(umbral_minimo)` | DSD CO-31 `modificarUmbral` |
| | `unidades_al_fraccionar(cantidad)` | DSD CO-29 `obtenerUnidadesFraccionado` |
| | `descontar_stock(cantidad)` | DSD CO-29 `descontarStock` |
| | `dar_baja()` | DSD CO-06 `confirmarBaja` |
| | `producto_fraccionado` (relación) | Recorrido inverso de `producto_origen` (MR) |
| `ProductoFraccionado` | `crear(paquete, cod_producto)` | DSD CO-02 `crearProductoFraccionado` |
| | `calcular_precio_venta()` | DSD CO-02 / CO-04 |
| | `calcular_estado_stock()` | D-12 |
| | `sincronizar_con_origen()` | DSD CO-04 `modificarProductoFraccionado(marca, …)` |
| | `modificar(nombre, cant_stock)` | DSD CO-08 `modificarProductoFraccionado` |
| | `aumentar_stock(cantidad)` | DSD CO-29 `aumentarStock` |
| | `dar_baja()` | DSD CO-06 `darBaja` |
| `Categoria`, `Marca`, `Modelo`, `Tamano` | `objects.create(nombre=...)` / `Categoria.objects.create(nombre=..., padre=...)` (alta nativa de Django, D-38) | DSD CO-10/14/18/22 `altaX` + `crearX` |
| | `dar_baja()` | DSD CO-12/16/20/24 `darBajaX` |
| | `productos_asignados()` | CO-11/15/19/23 ("asignada a algún producto") |
| `Categoria` | `subcategorias_activas()` | CU-08, CO-11 |
| `FormulaCalculo` | `obtener_formula()` | DSD CO-25 `obtenerFormulaCalculo`; D-54 |
| | `modificar(iva, ganancia)` | DSD CO-26 `modificarParametros` |
| | `aplicar(precio_compra)` | RF-06 |
| | `recalcular_precios()` | CU-24 → CU-23 |

**Puntos de contacto con otros módulos** (contratos aprobados; detalle en [Dependencias_externas_inventario.md](Dependencias_externas_inventario.md)):

| ID | Función | Módulo | Recibe | Devuelve |
|---|---|---|---|---|
| DEP-01 | `producto_en_pedido_pendiente(producto)` | `pedidos` | Un producto empaquetado | `True` / `False` |
| DEP-02 | `producto_en_consulta_pendiente(producto)` | `proveedores` | Un producto empaquetado | `True` / `False` |
| DEP-03 | `producto_en_reserva_pendiente(producto)` | `ventas` | Un producto | `True` / `False` |
| DEP-04 | `quitar_de_descuentos(producto)` | `descuentos` | Un producto que se da de baja | Nada |
| DEP-05 | `iniciar_reposicion_automatica(producto)` | `proveedores` | Un empaquetado bajo su umbral | Nada |
| DEP-07a | `solicitar_descuento_expiracion(producto)` | `descuentos` | Un producto expirable recién creado | El descuento, o nada si se canceló |
| DEP-07b | `solicitar_carga_de_lotes(producto)` | `descuentos` | Un producto expirable cuyo stock aumentó | Nada |
| DEP-11 | `actualizar_descuento_expiracion(producto, antes, fecha)` | `descuentos` | El producto cuyos lotes cambiaron, sus lotes de antes ({fecha: unidades}) o `None`, y la fecha | Nada. Recalcula el estado del descuento por expiración vigente del producto y, con los lotes de antes, pide la notificación si suman unidades por vencer (D-717) |

---

## 5. Estrategia de prueba

| Tipo | Técnica | Qué se verifica |
|---|---|---|
| Unitaria, caja negra | Inspección de la estructura del modelo | Conformidad con el MR. |
| Unitaria, caja negra | Partición de equivalencias y valores límite | Operaciones del dominio y reglas de negocio con datos válidos, inválidos y en los bordes. |
| Unitaria con simuladores | Reemplazo de las funciones de otros módulos (*mocks*) en la frontera | Que inventario consulte o avise al otro módulo con los datos correctos y reaccione bien a cada respuesta posible, incluida una falla. |
| Integración (base de datos) | Ejecución contra PostgreSQL | Que la base rechace datos inválidos aunque se saltee la aplicación, que un guardado inválido no deje cambios y que una falla de otro módulo no deje la operación a medias. |
| Integración entre módulos | Ejecución sin simuladores | Que inventario y el otro módulo funcionen juntos. **Omitidas** hasta implementar ese módulo (D-52). |

**Convenciones:**
- Cada prueba tiene su identificador `[CP-NN]` en el código.
- Un dato inválido debe producir un error de validación que indique el campo afectado (D-37).
- Las restricciones de la base se prueban escribiendo directamente en ella, sin pasar por el modelo.
- Las funciones de otros módulos se reemplazan donde inventario las usa (`apps.inventario.models.<función>`), nunca donde se definen.
- El "Estado de la prueba" se completa después de ejecutar la prueba.

**Entorno:** Python 3.13, Django 6.0, pytest, pytest-django, PostgreSQL. **Ejecución:** `pytest apps/inventario/tests/test_models.py`

---

## 6. Casos de prueba

Cada caso pertenece a una sección temática (ver 6.2). Los casos agregados después de la numeración original llevan el número siguiente al último, aunque pertenezcan a una sección anterior, para no cambiar la numeración existente.

### 6.1 Casos de prueba (en orden numérico)

#### CP-01 — Atributos de Producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-01)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Atributos de Producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la clase Producto tenga los atributos del modelo relacional con su largo, precisión y obligatoriedad.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR (tabla Producto); D-05, D-06, D-07, D-08, D-10, D-12, D-59, D-908</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Inspeccionar la definición de cada atributo de Producto.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">cod_producto: 20 caracteres, único y obligatorio. nombre: 100 caracteres. tipo_medicion, es_expirable y tipo_producto obligatorios. precio_venta: decimal(12,2) obligatorio. cant_stock: decimal(10,2) obligatorio. estado_stock: 20 caracteres. baja: obligatorio, por defecto falso. categoria, marca, modelo y tamano: obligatorios y relacionados con Categoria, Marca, Modelo y Tamano.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-02 — Atributos de ProductoEmpaquetado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-02)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Atributos de ProductoEmpaquetado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los atributos propios del producto empaquetado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR (tabla ProductoEmpaquetado); D-01, D-12, D-908</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Inspeccionar la definición de cada atributo de ProductoEmpaquetado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">umbral_minimo, es_fraccionable y cant_reposicion obligatorios. precio_compra y cant_paquete: decimal(10,2) obligatorios.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-03 — Atributos de ProductoFraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-03)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Atributos de ProductoFraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el fraccionado esté vinculado uno a uno con su paquete de origen y que no tenga umbral mínimo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR (tabla ProductoFraccionado, producto_origen_unico); RF-02; D-03, D-908</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Inspeccionar la definición de producto_origen.</td></tr><tr><td>2</td><td>Buscar el atributo umbral_minimo en ProductoFraccionado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">producto_origen es una relación uno a uno con ProductoEmpaquetado. ProductoFraccionado no tiene umbral_minimo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-04 — Atributos de las clasificaciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-04)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Atributos de las clasificaciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica nombre y baja en Categoría, Marca, Modelo y Tamaño, y la relación con la categoría padre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR (tablas Categoria, Marca, Modelo, Tamano); D-14, D-908</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Para cada clasificación, inspeccionar nombre y baja.</td></tr><tr><td>2</td><td>En Categoría, inspeccionar padre.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">nombre: 30 caracteres, obligatorio. baja: obligatorio, por defecto falso. Categoría.padre: opcional, relacionada con Categoría.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-05 — Atributos de la fórmula de cálculo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-05)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Atributos de la fórmula de cálculo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que IVA y ganancia sean obligatorios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR (tabla formula_calculo); D-908</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Inspeccionar iva y ganancia.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Ambos atributos son obligatorios.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-06 — Fórmula vigente única

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-06)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fórmula vigente única</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el sistema maneje una única fórmula vigente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24; CO-25 (obtenerFormulaCalculo); RF-06</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la fórmula vigente.</td></tr><tr><td>2</td><td>Pedirla otra vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Ambas veces se obtiene la misma fórmula y existe una sola en el sistema.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-07 — Valores por defecto de la fórmula

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-07)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Valores por defecto de la fórmula</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los valores iniciales de la fórmula.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-09</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay fórmula registrada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la fórmula vigente.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">IVA 21 % y ganancia 103 %.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-08 — Cálculo del precio de venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-08)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cálculo del precio de venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la fórmula [(IVA% + ganancia% + 100%)/100] × precio de compra.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-06; CU-23 paso 3</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aplicar la fórmula a 1000,00.</td></tr><tr><td>2</td><td>Aplicar la fórmula a 1,00.</td></tr><tr><td>3</td><td>Aplicar la fórmula a 250,50.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">2240,00; 2,24; 561,12.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-09 — Redondeo a dos decimales

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-09)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Redondeo a dos decimales</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el resultado se redondee a centavos y que, si cae justo en la mitad de un centavo, se redondee hacia arriba (redondeo comercial).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-23 paso 4; D-13, D-68, D-908</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Paso 1: fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Paso 2: fórmula con IVA 1 % y ganancia 24 % (factor 1,25).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aplicar la fórmula a 0,33 (resultado exacto 0,7392).</td></tr><tr><td>2</td><td>Con la fórmula de factor 1,25, aplicarla a 0,02 (resultado exacto 0,025) y a 0,06 (resultado exacto 0,075).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: 0,74. Paso 2: 0,03 y 0,08.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-10 — Modificar la fórmula con valores válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-10)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar la fórmula con valores válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se registren nuevos parámetros válidos, incluidos los límites, y que se devuelva la fórmula actualizada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24 pasos 3-7; CO-26; CO-27; DSD CO-26</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar con IVA 1 y ganancia 1.</td></tr><tr><td>2</td><td>Con IVA 99 y ganancia 1.</td></tr><tr><td>3</td><td>Con IVA 10 y ganancia 40.</td></tr><tr><td>4</td><td>Con IVA 21 y ganancia 500.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada modificación devuelve la fórmula y queda registrada con los valores ingresados.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-11 — Modificar la fórmula con valores inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-11)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar la fórmula con valores inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechacen IVA fuera de 1-99, ganancia menor a 1, valores no enteros o vacíos, sin modificar la fórmula.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24 paso 4 y excepción 4; CO-26; DSD CO-26; D-37, D-60</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24).</td></tr>
<tr><th rowspan="8" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar con IVA 0.</td></tr><tr><td>2</td><td>Con IVA 100.</td></tr><tr><td>3</td><td>Con IVA 10,5.</td></tr><tr><td>4</td><td>Con ganancia 0.</td></tr><tr><td>5</td><td>Con ganancia 7,5.</td></tr><tr><td>6</td><td>Con IVA vacío.</td></tr><tr><td>7</td><td>Con ganancia vacía.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada intento se rechaza con un error en el parámetro inválido. La fórmula sigue en 21 / 103, en el objeto y en la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-12 — Modificar la fórmula recalcula todos los precios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-12)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar la fórmula recalcula todos los precios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que al cambiar la fórmula se recalcule el precio de venta de todos los productos activos, incluidos los fraccionados, y no el de los dados de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24 (postcondición) → CU-23 pasos 1-6; RF-06; D-14, D-66, D-908</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20). Existe además CLV001 con su fraccionado. Existe el empaquetado TOR009, dado de baja (precio de compra 1000,00, precio de venta 2240,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar la fórmula a IVA 10 y ganancia 40 (factor 1,50).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">TOR001 y CLV001: 1500,00. Fraccionado CLV001F: 15,00. TOR009, dado de baja, conserva 2240,00.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-13 — El recálculo omite productos con precio de compra 0

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-13)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El recálculo omite productos con precio de compra 0</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los productos con precio de compra 0 no se recalculen y sigan con precio de venta 0.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-23 excepción 3; D-01, D-19, D-46</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20). Existe SIN001 sin precio de compra.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar la fórmula a IVA 10 y ganancia 40.</td></tr><tr><td>2</td><td>Recalcular los precios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">SIN001 sigue con precio de venta 0. TOR001 queda en 1500,00.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-14 — La base rechaza parámetros fuera de rango

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-14)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La base rechaza parámetros fuera de rango</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la base de datos impida guardar IVA o ganancia inválidos aunque se saltee la aplicación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24; D-23</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Escribir directamente en la base IVA 0.</td></tr><tr><td>2</td><td>IVA 100.</td></tr><tr><td>3</td><td>Ganancia 0.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La base de datos rechaza cada escritura.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-15 — Alta de una clasificación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-15)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta de una clasificación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el alta de una categoría, marca, modelo o tamaño.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07, CU-09, CU-11, CU-13 (pasos 3-6); CO-10, CO-14, CO-18, CO-22; D-38</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta una clasificación llamada &quot;Pinturas&quot; (para cada uno de los cuatro tipos).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Queda registrada con ese nombre y activa (baja = falso).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-16 — Largo del nombre de una clasificación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-16)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Largo del nombre de una clasificación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el máximo de 30 caracteres y que el nombre sea obligatorio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07/09/11/13 paso 4 y excepción 4; MR</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta con 30 caracteres.</td></tr><tr><td>2</td><td>Con 31 caracteres.</td></tr><tr><td>3</td><td>Con nombre vacío.</td></tr><tr><td>4</td><td>Sin nombre.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">30 caracteres se acepta. Los demás se rechazan con error en el nombre (para los cuatro tipos).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-17 — Nombre repetido entre clasificaciones activas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-17)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Nombre repetido entre clasificaciones activas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se repita un nombre, sin distinguir mayúsculas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07/09/11/13 paso 5 y excepción 5; CO-10/14/18/22; D-02, D-16</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe la clasificación activa &quot;Pinturas&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta &quot;Pinturas&quot;.</td></tr><tr><td>2</td><td>Dar de alta &quot;pinturas&quot;.</td></tr><tr><td>3</td><td>Dar de alta &quot;PINTURAS&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada intento se rechaza con error en el nombre. Sigue existiendo una sola.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-18 — Reutilizar el nombre de una clasificación dada de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-18)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Reutilizar el nombre de una clasificación dada de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la unicidad solo alcance a las clasificaciones activas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-14, D-16</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta &quot;Pinturas&quot; y darla de baja.</td></tr><tr><td>2</td><td>Dar de alta &quot;pinturas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La nueva queda registrada y activa. Existen dos registros con ese nombre.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-19 — La base rechaza nombres repetidos entre activas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-19)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La base rechaza nombres repetidos entre activas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la restricción de unicidad en la base de datos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07/09/11/13; D-16, D-23</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe la clasificación activa &quot;Pinturas&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Insertar directamente en la base &quot;pinturas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La base de datos rechaza la inserción.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-20 — Baja de una clasificación sin productos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-20)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Baja de una clasificación sin productos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la baja lógica de una clasificación que no está asignada a ningún producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-08/10/12/14 pasos 3-5; CO-12, CO-16, CO-20, CO-24; D-14</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe la clasificación &quot;Pinturas&quot; sin productos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja la clasificación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Queda con baja = verdadero y el registro se conserva.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-21 — Baja de una clasificación con un producto activo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-21)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Baja de una clasificación con un producto activo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda dar de baja una clasificación asignada a un producto activo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-08/10/12/14 paso 4 y excepción 4; CO-11, CO-15, CO-19, CO-23; D-31</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Intentar dar de baja la categoría, la marca, el modelo y el tamaño de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada baja se rechaza y la clasificación sigue activa.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-22 — Los productos dados de baja no cuentan como asignados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-22)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los productos dados de baja no cuentan como asignados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un producto dado de baja deje de impedir la baja de su clasificación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-08/10/12/14 paso 4; D-14, D-40</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Simuladores: reservas responde &quot;no tiene nada pendiente&quot;; aviso a descuentos simulado. Pedidos y consultas, los reales, sin pendientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar los productos asignados a la clasificación.</td></tr><tr><td>2</td><td>Dar de baja TOR001.</td></tr><tr><td>3</td><td>Consultar otra vez.</td></tr><tr><td>4</td><td>Dar de baja la clasificación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Primero TOR001 aparece; después ya no. La clasificación queda dada de baja (para los cuatro tipos).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-23 — Alta de una categoría raíz

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-23)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta de una categoría raíz</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una categoría creada sin padre sea raíz.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07 paso 3; CO-10; D-33, D-38</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta &quot;Herramientas&quot; sin padre.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La categoría no tiene padre.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-24 — Alta de una subcategoría

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-24)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta de una subcategoría</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la asociación de una subcategoría a su categoría padre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07 paso 3; CO-10 (postcondición); D-33, D-38</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe la categoría raíz &quot;Herramientas&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta &quot;Manuales&quot; con padre &quot;Herramientas&quot;.</td></tr><tr><td>2</td><td>Consultar las subcategorías activas de &quot;Herramientas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Manuales&quot; tiene como padre a &quot;Herramientas&quot; y es su única subcategoría activa.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-25 — Profundidad máxima de subcategorías

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-25)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Profundidad máxima de subcategorías</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se admitan hasta dos niveles de subcategorías y no un tercero.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07 paso 3 y excepción 4; CO-10 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear Herramientas → Eléctricas → Taladros.</td></tr><tr><td>2</td><td>Crear &quot;Percutores&quot; con padre &quot;Taladros&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La rama de tres niveles se crea. &quot;Percutores&quot; se rechaza con error en el padre.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-26 — Subcategoría con el nombre de su padre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-26)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Subcategoría con el nombre de su padre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una subcategoría no pueda llamarse igual que su padre, sin distinguir mayúsculas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07 paso 5 y excepción 4; CO-10; D-02</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe &quot;Herramientas&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear &quot;Herramientas&quot; con padre &quot;Herramientas&quot;.</td></tr><tr><td>2</td><td>&quot;herramientas&quot;.</td></tr><tr><td>3</td><td>&quot;HERRAMIENTAS&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada intento se rechaza con error en el nombre.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-27 — Subcategoría con el nombre de otra raíz

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-27)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Subcategoría con el nombre de otra raíz</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una subcategoría pueda llamarse igual que una categoría raíz distinta de su padre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-02</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen las raíces &quot;Pinturas&quot; y &quot;Herramientas&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear &quot;pinturas&quot; con padre &quot;Herramientas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se crea correctamente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-28 — Subcategorías hermanas con el mismo nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-28)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Subcategorías hermanas con el mismo nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que dos subcategorías activas del mismo padre no repitan nombre, y que una dada de baja libere el nombre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07 excepción 4; CO-10; D-02, D-16</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe &quot;Herramientas&quot; con la subcategoría &quot;Manuales&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear &quot;MANUALES&quot; con padre &quot;Herramientas&quot;.</td></tr><tr><td>2</td><td>Dar de baja &quot;Manuales&quot;.</td></tr><tr><td>3</td><td>Crear &quot;Manuales&quot; con padre &quot;Herramientas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El primer intento se rechaza con error en el nombre. Después de la baja, la nueva se crea.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-29 — Subcategorías de padres distintos con el mismo nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-29)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Subcategorías de padres distintos con el mismo nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que subcategorías de padres distintos puedan repetir nombre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-02</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen &quot;Herramientas&quot; (con subcategoría &quot;Accesorios&quot;) y &quot;Pinturas&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear &quot;Accesorios&quot; con padre &quot;Pinturas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se crea correctamente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-30 — Categorías raíz con el mismo nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-30)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Categorías raíz con el mismo nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las categorías raíz no repitan nombre, sin distinguir mayúsculas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07 paso 5 y excepción 5; D-02</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe la raíz &quot;Herramientas&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la raíz &quot;Herramientas&quot;.</td></tr><tr><td>2</td><td>Crear la raíz &quot;herramientas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada intento se rechaza con error en el nombre.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-31 — Baja de una categoría con subcategorías

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-31)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Baja de una categoría con subcategorías</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda dar de baja una categoría con subcategorías activas, pero sí si están dadas de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-08 paso 4 y excepción 4; CO-11; D-17, D-31</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe &quot;Herramientas&quot; con la subcategoría &quot;Manuales&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja &quot;Herramientas&quot;.</td></tr><tr><td>2</td><td>Dar de baja &quot;Manuales&quot;.</td></tr><tr><td>3</td><td>Dar de baja &quot;Herramientas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La primera baja se rechaza. Después de dar de baja &quot;Manuales&quot;, &quot;Herramientas&quot; no tiene subcategorías activas y su baja se registra.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-32 — La base rechaza subcategorías hermanas repetidas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-32)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La base rechaza subcategorías hermanas repetidas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la restricción de unicidad por categoría padre en la base de datos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR (índice nombre_unico_por_padre); D-02, D-23</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe &quot;Herramientas&quot; con la subcategoría &quot;Manuales&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Insertar directamente en la base &quot;manuales&quot; con padre &quot;Herramientas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La base de datos rechaza la inserción.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-33 — Alta de un producto empaquetado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-33)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta de un producto empaquetado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta registre todos los datos ingresados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 pasos 1-8; CO-02; RF-01; D-08</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta TOR001 con todos sus datos (no fraccionable, por unidades, 100 por paquete, precio de compra 1000,00, stock 40, umbral 10, reposición 20).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Todos los datos quedan registrados. El producto está activo y su tipo es &quot;Empaquetado&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-34 — Precio de venta calculado en el alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-34)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Precio de venta calculado en el alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el producto quede con su precio de venta calculado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 (postcondición); CU-23; RF-01; RF-06</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar el precio de venta registrado.</td></tr><tr><td>2</td><td>Calcular el precio de venta del producto.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">2240,00 en ambos casos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-35 — Alta sin precio de compra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-35)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta sin precio de compra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin precio de compra, ambos precios queden en 0.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 2; D-01</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta un producto sin precio de compra.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Precio de compra 0 y precio de venta 0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-36 — Con precio de compra 0 el precio de venta es 0

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-36)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Con precio de compra 0 el precio de venta es 0</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con precio de compra 0, el precio de venta sea 0 sea cual sea la fórmula vigente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-19, D-46</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta un producto con precio de compra vacío.</td></tr><tr><td>2</td><td>Calcular su precio de venta.</td></tr><tr><td>3</td><td>Cambiar la fórmula a IVA 50 y ganancia 200.</td></tr><tr><td>4</td><td>Calcular otra vez su precio de venta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos cálculos el precio de venta es 0, y el registrado también.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-37 — Valores por defecto de los datos opcionales

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-37)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Valores por defecto de los datos opcionales</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los valores que toman cantidad en stock, umbral mínimo y cantidad de reposición si no se cargan.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 2; RF-03; D-09, D-35</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta un producto sin cantidad en stock, umbral mínimo ni cantidad de reposición.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Stock 0, umbral 30, reposición 50.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-38 — Alta sin un dato obligatorio

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-38)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta sin un dato obligatorio</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace el alta si falta un dato obligatorio, indicando cuál.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 pasos 2 y 6, excepción 6; DSD CO-02; D-37</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, la categoría, la marca, el modelo y el tamaño existentes, tipo de medición Unidades, contenido por paquete 100, precio de compra 1000,00, cantidad en stock 40, umbral mínimo 10, cantidad de reposición 20, no expirable y no fraccionable.</td></tr>
<tr><th rowspan="10" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tomar los datos válidos del alta.</td></tr><tr><td>2</td><td>Dar de alta el producto con los datos del paso 1, dejando vacío el nombre.</td></tr><tr><td>3</td><td>Lo mismo, dejando vacío solo el código.</td></tr><tr><td>4</td><td>Lo mismo, dejando vacía solo la marca.</td></tr><tr><td>5</td><td>Lo mismo, dejando vacío solo el modelo.</td></tr><tr><td>6</td><td>Lo mismo, dejando vacía solo la categoría.</td></tr><tr><td>7</td><td>Lo mismo, dejando vacío solo el tamaño.</td></tr><tr><td>8</td><td>Lo mismo, dejando vacío solo el tipo de medición.</td></tr><tr><td>9</td><td>Lo mismo, dejando vacío solo el contenido por paquete.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada alta se rechaza con error en el dato vacío y no se registra ningún producto.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-39 — Formato del código identificador

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-39)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Formato del código identificador</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el código sea una cadena de letras mayúsculas y dígitos, sin minúsculas, espacios, guiones ni otros símbolos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 6 y excepción 6; D-21, D-104</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, la categoría, la marca, el modelo y el tamaño existentes, tipo de medición Unidades, contenido por paquete 100, precio de compra 1000,00, cantidad en stock 40, umbral mínimo 10, cantidad de reposición 20, no expirable y no fraccionable.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tomar los datos válidos del alta.</td></tr><tr><td>2</td><td>Dar de alta con los datos del paso 1, cambiando el código por TOR001, 7791234567890 y A1 (cada uno por separado).</td></tr><tr><td>3</td><td>Lo mismo, con &quot;a1&quot;, &quot;tor001&quot;, &quot;Tor001&quot;, &quot;TOR 001&quot;, &quot; TOR001&quot;, &quot;TOR-001&quot;, &quot;TOR001-F&quot;, &quot;TOR#01&quot;, &quot;TOR.01&quot; y vacío.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los del paso 2 se registran. Los del paso 3 se rechazan con error en el código.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-40 — Código repetido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-40)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Código repetido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se registre un producto con un código ya existente, sea de un empaquetado o de un fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 7 y excepción 7a</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Los únicos productos registrados son el empaquetado fraccionable CLV001 (&quot;Caja de clavos 2 pulgadas&quot;; 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10, reposición 20) y su fraccionado CLV001F. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, la categoría, la marca, el modelo y el tamaño existentes, tipo de medición Unidades, contenido por paquete 100, precio de compra 1000,00, cantidad en stock 40, umbral mínimo 10, cantidad de reposición 20, no expirable y no fraccionable.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tomar los datos válidos del alta.</td></tr><tr><td>2</td><td>Dar de alta con los datos del paso 1, cambiando el código por CLV001.</td></tr><tr><td>3</td><td>Lo mismo, con CLV001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada alta se rechaza con error en el código. Cada código sigue existiendo una sola vez.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-41 — Largo del nombre del producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-41)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Largo del nombre del producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el máximo de 100 caracteres.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR; D-10</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, la categoría, la marca, el modelo y el tamaño existentes, tipo de medición Unidades, contenido por paquete 100, precio de compra 1000,00, cantidad en stock 40, umbral mínimo 10, cantidad de reposición 20, no expirable y no fraccionable.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tomar los datos válidos del alta.</td></tr><tr><td>2</td><td>Dar de alta con los datos del paso 1 y un nombre de 100 caracteres.</td></tr><tr><td>3</td><td>Dar de alta con los datos del paso 1, código TOR002 y un nombre de 101 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El de 100 se registra. El de 101 se rechaza con error en el nombre.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-42 — Tipo de medición

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-42)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Tipo de medición</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que solo se acepten Unidades o Peso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 3; MR (enum tipo_medicion)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, la categoría, la marca, el modelo y el tamaño existentes, tipo de medición Unidades, contenido por paquete 100, precio de compra 1000,00, cantidad en stock 40, umbral mínimo 10, cantidad de reposición 20, no expirable y no fraccionable.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tomar los datos válidos del alta.</td></tr><tr><td>2</td><td>Dar de alta con los datos del paso 1, cambiando el tipo de medición por &quot;Unidades&quot;, &quot;Peso&quot;, &quot;Litros&quot; y vacío (cada uno por separado).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Unidades y Peso se registran. Los demás se rechazan con error en el tipo de medición.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-43 — Contenido por paquete

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-43)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Contenido por paquete</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el contenido sea mayor a 0: entero si se mide por unidades, con hasta dos decimales si se mide por peso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 6 y excepción 6; MR (number(10,2))</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, la categoría, la marca, el modelo y el tamaño existentes, tipo de medición Unidades, contenido por paquete 100, precio de compra 1000,00, cantidad en stock 40, umbral mínimo 10, cantidad de reposición 20, no expirable y no fraccionable.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tomar los datos válidos del alta.</td></tr><tr><td>2</td><td>Con los datos del paso 1 (por unidades), dar de alta con contenido 1, 50, 2,5, 0 y −1 (cada uno por separado).</td></tr><tr><td>3</td><td>Con los datos del paso 1 y tipo de medición Peso, dar de alta con contenido 0,25, 25, 0,125 y 0.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se registran 1, 50, 0,25 y 25. Los demás se rechazan con error en el contenido por paquete.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-44 — Cantidad de reposición

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-44)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cantidad de reposición</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que sea un entero mayor a 0.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 6 y excepción 6; D-60</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, la categoría, la marca, el modelo y el tamaño existentes, tipo de medición Unidades, contenido por paquete 100, precio de compra 1000,00, cantidad en stock 40, umbral mínimo 10, cantidad de reposición 20, no expirable y no fraccionable.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tomar los datos válidos del alta.</td></tr><tr><td>2</td><td>Dar de alta con los datos del paso 1, cambiando la reposición por 1, 50, 0, −5 y 2,5 (cada uno por separado).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se registran 1 y 50. Los demás se rechazan con error en la cantidad de reposición.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-45 — Cantidad en stock del empaquetado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-45)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cantidad en stock del empaquetado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que sea un entero mayor o igual a 0, también si el producto se mide por peso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 6 y excepción 6; D-20</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, la categoría, la marca, el modelo y el tamaño existentes, tipo de medición Unidades, contenido por paquete 100, precio de compra 1000,00, cantidad en stock 40, umbral mínimo 10, cantidad de reposición 20, no expirable y no fraccionable.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tomar los datos válidos del alta.</td></tr><tr><td>2</td><td>Con los datos del paso 1 (por unidades), dar de alta con stock 0, 15, −1 y 10,5 (cada uno por separado).</td></tr><tr><td>3</td><td>Con los datos del paso 1 y tipo de medición Peso, dar de alta con stock 12 y 12,5.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se registran 0, 15 y 12. Los demás se rechazan con error en la cantidad en stock.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-46 — Precio de compra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-46)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Precio de compra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si se carga, sea mayor a 0 con hasta dos decimales y dentro de la precisión del MR.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 6 y excepción 6; MR (number(10,2)); D-01, D-59</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, la categoría, la marca, el modelo y el tamaño existentes, tipo de medición Unidades, contenido por paquete 100, precio de compra 1000,00, cantidad en stock 40, umbral mínimo 10, cantidad de reposición 20, no expirable y no fraccionable.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tomar los datos válidos del alta.</td></tr><tr><td>2</td><td>Dar de alta con los datos del paso 1, cambiando el precio de compra por 0,01, 1500,50 y 99.999.999,99 (cada uno por separado).</td></tr><tr><td>3</td><td>Lo mismo, con −10,00, 10,555 y 100.000.000,00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los del paso 2 se registran (con 99.999.999,99 el precio de venta es 223.999.999,98 y entra en number(12,2)). Los del paso 3 se rechazan con error en el precio de compra.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-47 — Umbral mínimo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-47)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Umbral mínimo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que sea un entero mayor o igual a 0.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 6 y excepción 6; D-60</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, la categoría, la marca, el modelo y el tamaño existentes, tipo de medición Unidades, contenido por paquete 100, precio de compra 1000,00, cantidad en stock 40, umbral mínimo 10, cantidad de reposición 20, no expirable y no fraccionable.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tomar los datos válidos del alta.</td></tr><tr><td>2</td><td>Dar de alta con los datos del paso 1, cambiando el umbral por 0, 30, −1 y 2,5 (cada uno por separado).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se registran 0 y 30. Los demás se rechazan con error en el umbral mínimo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-48 — Estado de stock registrado en el alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-48)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Estado de stock registrado en el alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta registre el estado de stock según la cantidad y el umbral.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">DSD CO-02 (calcularEstado); RF-03</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Alta con stock 40 y umbral 10.</td></tr><tr><td>2</td><td>Con stock 5 y umbral 10.</td></tr><tr><td>3</td><td>Con stock 0 y umbral 10.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Stock ideal; Stock bajo; Sin stock.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-49 — Cálculo del estado de stock

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-49)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cálculo del estado de stock</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la regla de estados: sin stock en 0, stock bajo por debajo del umbral, stock ideal desde el umbral.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-03; DSD CO-02 (calcularEstado); D-11</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular el estado con (stock, umbral): (31, 30), (30, 30), (29, 30), (1, 30), (0, 30), (0, 0) y (1, 0).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Stock ideal; Stock ideal; Stock bajo; Stock bajo; Sin stock; Sin stock; Stock ideal.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-50 — El paquete fraccionable crea su fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-50)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El paquete fraccionable crea su fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que al dar de alta un paquete fraccionable se cree su fraccionado vinculado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-04 pasos 1-6; CO-02; DSD CO-02 (crearProductoFraccionado)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 (100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10) con su fraccionado CLV001F.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar el fraccionado del paquete CLV001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Existe un producto fraccionado cuyo producto de origen es CLV001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-51 — Nombre y código del fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-51)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Nombre y código del fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la composición del nombre y el código ingresado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-04 pasos 2 y 4; CO-02</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 (100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10) con su fraccionado CLV001F.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar nombre y código del fraccionado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Nombre &quot;Caja de clavos 2 pulgadas - a granel&quot;; código CLV001F.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-52 — Datos heredados del paquete

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-52)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos heredados del paquete</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el fraccionado copie los datos que hereda, también cuando el paquete es expirable.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-04 paso 3; CO-02; RF-02</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Caso 2: el simulador de descuentos responde que el usuario canceló el descuento por expiración.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Caso 1: existe el empaquetado fraccionable CLV001 (no expirable; 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10) con su fraccionado CLV001F. Caso 2: existe el empaquetado fraccionable y expirable TOR001 con su fraccionado TOR001F.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En cada caso, comparar marca, modelo, categoría, tamaño, tipo de medición y expirable del fraccionado registrado con los de su paquete.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Todos coinciden. En el caso 2, el fraccionado queda registrado como expirable.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-53 — Estado inicial del fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-53)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Estado inicial del fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica stock, estado, tipo y baja del fraccionado recién creado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-04 paso 6; D-07, D-08, D-12</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 (100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10) con su fraccionado CLV001F.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar los datos registrados del fraccionado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Stock 0, estado &quot;Sin stock&quot;, tipo &quot;Fraccionado&quot;, activo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-54 — Precio del fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-54)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Precio del fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el precio sea el precio de venta del paquete dividido por su contenido (por kilo si se mide por peso).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-04 paso 5; CU-23 paso 5; RF-02; D-29</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 (100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10) con su fraccionado CLV001F. Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe la bolsa de cemento CEM001 (por peso, 25 kg, precio de compra 5000,00, stock 12) con su fraccionado CEM001F.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar el precio del fraccionado CLV001F.</td></tr><tr><td>2</td><td>Calcularlo.</td></tr><tr><td>3</td><td>Consultar el precio del fraccionado CEM001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">CLV001F: 22,40 (2240,00 / 100). CEM001F: 448,00 por kilo (11200,00 / 25).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-55 — Paquete no fraccionable

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-55)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Paquete no fraccionable</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un paquete no fraccionable no tenga fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 4; RF-04</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar un fraccionado de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No existe.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-56 — Paquete fraccionable sin código de fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-56)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Paquete fraccionable sin código de fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se exija el código del fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 4; DSD CO-02</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, la categoría, la marca, el modelo y el tamaño existentes, tipo de medición Unidades, contenido por paquete 100, precio de compra 1000,00, cantidad en stock 40, umbral mínimo 10, cantidad de reposición 20, no expirable y no fraccionable.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tomar los datos válidos del alta.</td></tr><tr><td>2</td><td>Dar de alta con los datos del paso 1, marcado como fraccionable y sin código de fraccionado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza con error en el código del fraccionado y no se registra ningún producto.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-57 — Código del fraccionado repetido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-57)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Código del fraccionado repetido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace un código de fraccionado ya registrado y que no quede registrado el paquete.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 7 y excepción 7b</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. El único producto registrado es el empaquetado TOR001 (&quot;Caja de tornillos 6x40&quot;, no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20). Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, la categoría, la marca, el modelo y el tamaño existentes, tipo de medición Unidades, contenido por paquete 100, precio de compra 1000,00, cantidad en stock 40, umbral mínimo 10, cantidad de reposición 20, no expirable y no fraccionable.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tomar los datos válidos del alta.</td></tr><tr><td>2</td><td>Dar de alta con los datos del paso 1, código CLV002, marcado como fraccionable y con código de fraccionado TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza con error en el código del fraccionado. CLV002 no queda registrado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-58 — Formato del código del fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-58)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Formato del código del fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el código del fraccionado siga las mismas reglas que el del paquete.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 6; D-21, D-104</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, la categoría, la marca, el modelo y el tamaño existentes, tipo de medición Unidades, contenido por paquete 100, precio de compra 1000,00, cantidad en stock 40, umbral mínimo 10, cantidad de reposición 20, no expirable y no fraccionable.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tomar los datos válidos del alta.</td></tr><tr><td>2</td><td>Dar de alta con los datos del paso 1, marcado como fraccionable y con código de fraccionado &quot;CLV-001F&quot;, &quot;CLV 001F&quot;, &quot;CLV#1&quot; y &quot;clv001f&quot; (cada uno por separado).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada alta se rechaza con error en el código del fraccionado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-59 — Nombre del fraccionado de 100 caracteres

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-59)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Nombre del fraccionado de 100 caracteres</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un paquete de 89 caracteres genere un fraccionado de 100 caracteres (el máximo).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-04 paso 2; D-10, D-18</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta un paquete fraccionable con nombre de 89 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El fraccionado se crea con un nombre de 100 caracteres.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-60 — La base impide dos fraccionados del mismo paquete

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-60)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La base impide dos fraccionados del mismo paquete</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la unicidad de producto_origen en la base de datos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR (producto_origen_unico); D-23</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 (100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10) con su fraccionado CLV001F. Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe la bolsa de cemento CEM001 (por peso, 25 kg, precio de compra 5000,00, stock 12) con su fraccionado CEM001F.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Escribir directamente en la base que CEM001F tiene como origen a CLV001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La base de datos rechaza la escritura.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-61 — Modificar los datos permitidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-61)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar los datos permitidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se actualicen nombre, marca, modelo, categoría, tamaño, precio de compra y cantidad de reposición, y que el stock no cambie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 pasos 2-5; CO-04; D-179</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar TOR001 con nuevos valores para todos los datos permitidos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Todos los datos quedan con los nuevos valores. El stock sigue en 40.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-62 — Recalcular el precio de venta al modificar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-62)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recalcular el precio de venta al modificar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un nuevo precio de compra recalcule el precio de venta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-04 (postcondición); CU-23; RF-06</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar el precio de compra a 2000,00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Precio de venta 4480,00.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-63 — Propagar los cambios al fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-63)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Propagar los cambios al fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el fraccionado refleje los datos heredados y el nuevo precio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 paso 5; CO-04; DSD CO-04; RF-02; D-29, D-67</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 (100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10) con su fraccionado CLV001F.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar CLV001 con nueva marca, modelo, categoría, tamaño y precio de compra 2000,00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El fraccionado tiene la nueva marca, modelo, categoría y tamaño, y precio 44,80 (4480,00 / 100).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-64 — No alterar los datos propios del fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-64)</th></tr>
<tr><th align="left">Título</th><td colspan="2">No alterar los datos propios del fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que modificar el paquete no cambie el nombre ni el stock del fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-02; CU-05; D-179</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 (100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10) con su fraccionado CLV001F. El fraccionado se llama &quot;Clavos sueltos&quot; y tiene stock 7.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar el nombre de CLV001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El fraccionado conserva &quot;Clavos sueltos&quot; y stock 7.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-65 — Precio de compra vacío o en 0 al modificar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-65)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Precio de compra vacío o en 0 al modificar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al modificar, el precio de compra vacío se rechace y el precio 0 se acepte, con precio de venta 0 en el paquete y en el fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 paso 4; CO-04; D-19, D-37, D-61, D-62</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existe el empaquetado fraccionable CLV001 (precio de compra 1000,00, precio de venta 2240,00) con su fraccionado CLV001F (precio 22,40).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar CLV001 con sus datos actuales, dejando vacío el precio de compra.</td></tr><tr><td>2</td><td>Modificar CLV001 con sus datos actuales y precio de compra 0.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza con error en el precio de compra; CLV001 y CLV001F conservan sus precios. Paso 2: se registra precio de compra 0, y el precio de venta del paquete y del fraccionado queda en 0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-67 — Modificar con datos inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-67)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar con datos inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechacen datos inválidos o vacíos y que el producto no cambie, ni en la base ni en el objeto con el que se trabaja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 paso 4, excepciones 4a y 4b; CO-04; D-37, D-61</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (&quot;Caja de tornillos 6x40&quot;, stock 40, precio de compra 1000,00, reposición 20).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar TOR001 con sus datos actuales, cambiando uno por vez: precio de compra −5,00; precio 5,555; reposición 0; nombre vacío; nombre de 101 caracteres; sin marca.</td></tr><tr><td>2</td><td>Lo mismo, dejando vacío uno por vez: nombre, modelo, categoría, tamaño, reposición.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada modificación se rechaza con error en el dato inválido o vacío. TOR001 conserva nombre, stock 40, precio 1000,00 y reposición 20, tanto en el objeto como en la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-68 — Modificar el umbral mínimo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-68)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar el umbral mínimo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se registre el nuevo umbral, se recalcule el estado sin cambiar el stock y se devuelva el producto actualizado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26 pasos 3-6; CO-31; DSD CO-31; D-64</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 con stock 40, umbral 10 y estado &quot;Stock ideal&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar el umbral de TOR001 a 50.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Devuelve TOR001 con umbral 50 y estado &quot;Stock bajo&quot;. En la base quedan umbral 50, stock 40 sin cambios y estado &quot;Stock bajo&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-69 — Valores del umbral mínimo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-69)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Valores del umbral mínimo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el umbral sea un entero mayor o igual a 0 y que, si se rechaza, el producto no cambie, ni en la base ni en el objeto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26 paso 4 y excepción 4; CO-31; DSD CO-31; D-60, D-61</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 con umbral 10.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar el umbral de TOR001 a 0.</td></tr><tr><td>2</td><td>A −1.</td></tr><tr><td>3</td><td>A 2,5.</td></tr><tr><td>4</td><td>Dejarlo vacío.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">0 se acepta. Los demás se rechazan con error en el umbral, que sigue en 10 en el objeto y en la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-70 — Unidades que resultan de fraccionar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-70)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Unidades que resultan de fraccionar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la cantidad de unidades o kilos que se obtienen al fraccionar paquetes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 paso 2; DSD CO-29 (obtenerUnidadesFraccionado); RF-04</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 (100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10) con su fraccionado CLV001F. Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe la bolsa de cemento CEM001 (por peso, 25 kg, precio de compra 5000,00, stock 12) con su fraccionado CEM001F.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular las unidades de fraccionar 2 paquetes de CLV001.</td></tr><tr><td>2</td><td>2 bolsas de CEM001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">200 unidades; 50 kg.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-71 — Fraccionar un paquete no fraccionable

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-71)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fraccionar un paquete no fraccionable</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda fraccionar un producto no fraccionable.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-04; DSD CO-28</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular las unidades de fraccionar 1 paquete de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza con un error.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-72 — Descontar paquetes del stock

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-72)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descontar paquetes del stock</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se resten los paquetes, se recalcule el estado y se devuelvan las unidades obtenidas, también al descontar todo el stock.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 pasos 5-7; CO-29; DSD CO-29 (descontarStock, obtenerUnidadesFraccionado); D-69</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 (100 unidades por paquete, stock 40, umbral 10) con su fraccionado CLV001F.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Descontar 35 paquetes de CLV001.</td></tr><tr><td>2</td><td>Por separado, descontar 40 paquetes de CLV001 (todo su stock).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El paso 1 devuelve 3500 unidades, y CLV001 queda con stock 5 y estado &quot;Stock bajo&quot;. El paso 2 devuelve 4000 unidades, y CLV001 queda con stock 0 y estado &quot;Sin stock&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-73 — Descontar una cantidad inválida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-73)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descontar una cantidad inválida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace una cantidad menor a 1, no entera o mayor al stock, con error en la cantidad a fraccionar, sin modificar el producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 paso 5, excepciones 5a y 5b; DSD CO-29; D-37</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 con stock 40.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Descontar 0.</td></tr><tr><td>2</td><td>−1.</td></tr><tr><td>3</td><td>1,5.</td></tr><tr><td>4</td><td>41 (stock 40).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada intento se rechaza con error en la cantidad a fraccionar. El stock sigue en 40, en el objeto y en la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-74 — Aumentar el stock del fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-74)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aumentar el stock del fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se sumen las unidades, se recalcule el estado y se devuelva el producto actualizado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 pasos 6-7; CO-29; DSD CO-29 (aumentarStock)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 con su fraccionado CLV001F (stock 0, &quot;Sin stock&quot;).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aumentar el stock de CLV001F en 200.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Devuelve CLV001F. En la base queda con stock 200 y estado &quot;Stock ideal&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-75 — Aumentar el stock con valores inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-75)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aumentar el stock con valores inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la cantidad sea mayor a 0 y respete la precisión según la medición, y que un valor inválido no modifique el fraccionado, ni en la base ni en el objeto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; CO-29; D-20, D-37</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existen CLV001F (por unidades, stock 0) y CEM001F (por peso, stock 0).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>CLV001F (unidades): aumentar 5, 2,5, 0 y −3.</td></tr><tr><td>2</td><td>CEM001F (peso): aumentar 12,25 y 12,255.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se aceptan 5 y 12,25. Los demás se rechazan con error en la cantidad en stock, y el stock sigue en 0 en el objeto y en la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-76 — Modificar el nombre del fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-76)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar el nombre del fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la modificación del dato permitido del fraccionado, su nombre, sin que cambie el stock.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-05 pasos 2-5; CO-08; DSD CO-08; D-12, D-179</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 (100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10) con su fraccionado CLV001F.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar CLV001F con nombre &quot;Clavos sueltos 2 pulgadas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Nombre actualizado; el stock sigue en 0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-77 — Modificar el fraccionado con datos inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-77)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar el fraccionado con datos inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace un nombre vacío, sin modificar el fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-05 paso 4 y excepción 4; CO-08; DSD CO-08; D-37, D-61</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 con su fraccionado CLV001F (&quot;Caja de clavos 2 pulgadas - a granel&quot;, stock 0).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar CLV001F con nombre vacío.</td></tr><tr><td>2</td><td>Sin nombre.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada intento se rechaza con error en el nombre. El fraccionado conserva su nombre, en el objeto y en la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-80 — Estados posibles del fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-80)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Estados posibles del fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el fraccionado solo tenga &quot;Sin stock&quot; o &quot;Stock ideal&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-03, D-12; CU-25 paso 7</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 (100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10) con su fraccionado CLV001F. Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe la bolsa de cemento CEM001 (por peso, 25 kg, precio de compra 5000,00, stock 12) con su fraccionado CEM001F.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular el estado de CLV001F con stock 0, 1 y 500.</td></tr><tr><td>2</td><td>De CEM001F con 0,01 kg.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Sin stock; Stock ideal; Stock ideal; Stock ideal. Nunca &quot;Stock bajo&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-81 — Baja de un paquete con fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-81)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Baja de un paquete con fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la baja lógica del paquete y de su fraccionado, conservando los registros.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 pasos 3-5; CU-06 paso 2; CO-06; D-30, D-40</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Simuladores: reservas responde &quot;no tiene nada pendiente&quot;; aviso a descuentos simulado. Pedidos y consultas, los reales, sin pendientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 (100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10) con su fraccionado CLV001F.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja CLV001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">CLV001 y CLV001F quedan con baja = verdadero y ambos registros se conservan.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-82 — Baja de un paquete sin fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-82)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Baja de un paquete sin fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la baja lógica de un paquete no fraccionable.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 paso 5; CO-06; D-40</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Simuladores: reservas responde &quot;no tiene nada pendiente&quot;; aviso a descuentos simulado. Pedidos y consultas, los reales, sin pendientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">TOR001 queda con baja = verdadero.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-83 — El fraccionado no se da de baja por separado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-83)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El fraccionado no se da de baja por separado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda dar de baja el fraccionado mientras su paquete sigue activo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-06; D-50</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Simuladores: reservas responde &quot;no tiene nada pendiente&quot;; aviso a descuentos simulado. Pedidos y consultas, los reales, sin pendientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 (100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10) con su fraccionado CLV001F.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja CLV001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza con un error. CLV001F y CLV001 siguen activos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-84 — Guardar un dato inválido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-84)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Guardar un dato inválido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que todo guardado valide los datos y no deje cambios en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-22</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar el stock de TOR001 a 10,5 y guardar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza con error en la cantidad en stock; la base conserva stock 40.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-85 — La base rechaza valores fuera de rango

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-85)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La base rechaza valores fuera de rango</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las restricciones de la base de datos sobre stock, precio, contenido y reposición.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-23, D-1038</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Escribir directamente en la base: stock −1.</td></tr><tr><td>2</td><td>Precio de compra −1,00.</td></tr><tr><td>3</td><td>Contenido 0.</td></tr><tr><td>4</td><td>Reposición 0.</td></tr><tr><td>5</td><td>Reposición 100.001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La base de datos rechaza cada escritura.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-86 — La base rechaza códigos repetidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-86)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La base rechaza códigos repetidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la unicidad del código de producto en la base de datos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR (cod_producto único); D-23</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20). Existe además CLV001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Escribir directamente en la base que CLV001 tiene el código TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La base de datos rechaza la escritura.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-87 — La base rechaza un producto sin tamaño

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-87)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La base rechaza un producto sin tamaño</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el tamaño sea obligatorio en la base de datos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR (id_tamano NN); CU-01 paso 2; D-23</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Escribir directamente en la base que TOR001 no tiene tamaño.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La base de datos rechaza la escritura.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-88 — Baja rechazada por un pedido pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-88)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Baja rechazada por un pedido pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se dé de baja un producto que participa de un pedido de mercancía pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 paso 4 y excepción 4; DSD CO-05; CO-06; DEP-01; D-40, D-51</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Simuladores: reservas responde &quot;no tiene nada pendiente&quot;; aviso a descuentos simulado. Pedidos y consultas, los reales, con un espía que registra por qué producto se les pregunta.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20). PED-00000001, Pendiente, de un gerente a Distribuidora Pérez S.R.L., con 20 TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza por el pedido pendiente; no se avisó a descuentos; TOR001 sigue activo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-89 — Baja rechazada por una consulta de disponibilidad pendiente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-89)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Baja rechazada por una consulta de disponibilidad pendiente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se dé de baja un producto que participa de una consulta de disponibilidad pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 paso 4 y excepción 4; DSD CO-05; CO-06; DEP-02; D-40, D-51</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Simuladores: reservas responde &quot;no tiene nada pendiente&quot;; aviso a descuentos simulado. Pedidos y consultas, los reales, con un espía que registra por qué producto se les pregunta.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20). CON-00000001, Pendiente, a Distribuidora Pérez S.R.L., con 20 TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza por la consulta pendiente; no se avisó a descuentos; TOR001 sigue activo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-90 — Baja rechazada por una reserva pendiente del paquete

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-90)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Baja rechazada por una reserva pendiente del paquete</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se dé de baja un producto que participa de una reserva pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 paso 4 y excepción 4; DEP-03; D-40</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Simulador de reservas: &quot;tiene una reserva pendiente&quot;.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza. Se consultó a reservas por TOR001; no se avisó a descuentos; TOR001 sigue activo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-91 — Baja rechazada por una reserva pendiente del fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-91)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Baja rechazada por una reserva pendiente del fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se dé de baja un paquete cuyo fraccionado participa de una reserva pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 paso 4 (&quot;o su fraccionado&quot;); DEP-03; D-40</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Simulador de reservas: solo CLV001F &quot;tiene una reserva pendiente&quot;.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 (100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10) con su fraccionado CLV001F.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja CLV001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza. Se consultó a reservas por CLV001F; CLV001 y CLV001F siguen activos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-92 — Baja correcta: consultas y aviso a descuentos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-92)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Baja correcta: consultas y aviso a descuentos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica a quién se consulta y a quién se avisa cuando la baja se realiza.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 pasos 4-5 y postcondición; CU-06 paso 3; CU-93; DEP-01 a DEP-04; D-51</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Simuladores: reservas responde &quot;no tiene nada pendiente&quot;; aviso a descuentos simulado. Pedidos y consultas, los reales, sin pendientes, con un espía que registra por qué producto se les pregunta.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 (100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10) con su fraccionado CLV001F.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja CLV001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">A pedidos y a consultas se les pregunta solo por CLV001. A reservas, por CLV001 y CLV001F. Se avisa a descuentos por CLV001 y por CLV001F.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-93 — Falla de un módulo durante la baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-93)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla de un módulo durante la baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si falla un módulo consultado o el aviso a descuentos, la baja no se realice.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-44, D-48; DEP-01 a DEP-04</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 (100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10) con su fraccionado CLV001F.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con un error simulado en pedidos, dar de baja CLV001.</td></tr><tr><td>2</td><td>Lo mismo, con error en consultas.</td></tr><tr><td>3</td><td>Lo mismo, con error en reservas.</td></tr><tr><td>4</td><td>Lo mismo, con error en el aviso a descuentos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se informa el error y CLV001 y CLV001F siguen activos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-95 — Baja de una clasificación ya dada de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-95)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Baja de una clasificación ya dada de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda volver a dar de baja una categoría, marca, modelo o tamaño.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-49</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe la clasificación &quot;Pinturas&quot; sin productos.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja la clasificación.</td></tr><tr><td>2</td><td>Volver a darla de baja (para los cuatro tipos).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La segunda baja se rechaza con un error.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-96 — Un proceso que deja el paquete bajo el umbral inicia la reposición

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-96)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un proceso que deja el paquete bajo el umbral inicia la reposición</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se inicie la reposición automática cuando el stock disminuye y queda bajo el umbral, por fraccionar o por otro proceso, y que el aviso salga recién al confirmarse la operación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-03; CU-25; CU-35; DEP-05; D-41, D-70, D-180</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe CLV001 (fraccionable, stock 40, umbral 10) con su fraccionado CLV001F. Distribuidora Pérez S.R.L., activo, con LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00) en su catálogo.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Fraccionar 35 paquetes de CLV001 (stock 40 → 5).</td></tr><tr><td>2</td><td>Lo mismo, con otro proceso del sistema (por ejemplo, una venta) que deja el stock en 5.</td></tr><tr><td>3</td><td>En cada caso, antes de confirmar la operación, verificar que todavía no se avisó; después, confirmarla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Antes de confirmar no hay consulta. Al confirmar, se registra una consulta automática, a Pérez, con CLV001 por su cantidad de reposición.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-97 — Fraccionar sin quedar bajo el umbral no inicia la reposición

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-97)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fraccionar sin quedar bajo el umbral no inicia la reposición</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se inicie la reposición si el stock queda en el umbral o por encima.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-03; D-11, D-70; DEP-05</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe CLV001 (fraccionable, stock 40, umbral 10) con su fraccionado CLV001F.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Fraccionar 30 paquetes (stock 40 → 10, igual al umbral).</td></tr><tr><td>2</td><td>Fraccionar 1 paquete (stock 40 → 39).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En ningún caso no se anuncia &quot;Reposición automática&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-98 — Operaciones que no inician la reposición

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-98)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Operaciones que no inician la reposición</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta, la modificación del umbral, la modificación del producto y el cambio de fórmula no inicien la reposición, aunque el producto esté bajo el umbral.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-03; CU-01; CU-02; CU-24; CU-26 paso 6; D-41, D-70, D-179; DEP-05</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe TOR001 (stock 5, umbral 10).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta TOR002 con stock 5 (umbral 10).</td></tr><tr><td>2</td><td>Modificar el umbral de TOR001 a 50.</td></tr><tr><td>3</td><td>Modificar el nombre de TOR001.</td></tr><tr><td>4</td><td>Modificar la fórmula a IVA 10 % y ganancia 40 %.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En ningún caso no se anuncia &quot;Reposición automática&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-99 — Si falla la reposición, el fraccionamiento se mantiene

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-99)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla la reposición, el fraccionamiento se mantiene</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si falla el inicio de la reposición, la operación que la disparó no se deshaga y el error no llegue a quien fracciona.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-03; D-70; DEP-05</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Simulador de proveedores que falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe CLV001 (fraccionable, 100 unidades por paquete, stock 40, umbral 10) con su fraccionado CLV001F (stock 0).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Fraccionar 35 paquetes de CLV001 y confirmar la operación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se intenta iniciar la reposición, falla, y el fraccionamiento queda hecho: CLV001 con stock 5 y CLV001F con 3500.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-103 — Un aumento de stock deja las unidades por cargar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-103)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un aumento de stock deja las unidades por cargar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un aumento de stock no cambie los lotes y deje las unidades nuevas por cargar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91; RNF-07; D-77, D-180, D-234, D-716</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El stock lo cambia un proceso del sistema (por ejemplo, una venta o un pedido), no el usuario (D-179).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe TOR001 (fraccionable y expirable, stock 40, con un lote de 40) con su fraccionado TOR001F (stock 10, con un lote de 10).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aumentar en 20 el stock de TOR001 (40 → 60).</td></tr><tr><td>2</td><td>Lo mismo, con TOR001F (10 → 30).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso el stock queda aumentado, el lote no cambia y quedan 20 unidades por cargar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-104 — Una disminución de stock de un expirable descuenta de los lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-104)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una disminución de stock de un expirable descuenta de los lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la disminución descuente la diferencia de los lotes, en el empaquetado y en el fraccionado, también si su descuento por expiración está dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91; RNF-05; RNF-07; D-77, D-180, D-234, D-713, D-716, D-908</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El stock lo cambia un proceso del sistema, no el usuario (D-179). Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe TOR001 (fraccionable y expirable, stock 40, con un lote de 40 que vence en 60 días) con su fraccionado TOR001F (stock 10, con un lote de 10 que vence en 60 días). En el paso 3, con los mismos datos, TOR001 y TOR001F tienen cada uno su descuento por expiración dado de baja.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Disminuir el stock de TOR001 de 40 a 25.</td></tr><tr><td>2</td><td>Disminuir el stock de TOR001F de 10 a 4.</td></tr><tr><td>3</td><td>Lo mismo que los pasos 1 y 2, con los descuentos dados de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: TOR001 queda con un lote de 25 (se descontó la diferencia, 15, no el stock nuevo) y TOR001F con un lote de 4. Paso 3: el mismo resultado (un descuento dado de baja no congela los lotes).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-105 — Operaciones que no ajustan los lotes por esta vía

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-105)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Operaciones que no ajustan los lotes por esta vía</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación, el alta y un no expirable no cambien lotes, y que el fraccionamiento los descuente una sola vez.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01; CU-02; CU-25; CU-91; D-74, D-76, D-77, D-180, D-234, D-716</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe TOR001 (fraccionable y expirable, 100 unidades por paquete, stock 40, con un lote de 40) con su fraccionado TOR001F (stock 0).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar el nombre de TOR001 (su stock no cambia).</td></tr><tr><td>2</td><td>Dar de alta CLV001 no expirable y aumentar su stock de 40 a 60 por un proceso.</td></tr><tr><td>3</td><td>Dar de alta TOR002 expirable con stock 40.</td></tr><tr><td>4</td><td>Fraccionar 2 paquetes de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el lote de TOR001 no cambia. Paso 2: CLV001 no tiene lotes. Paso 3: TOR002 no tiene lotes (40 por cargar). Paso 4: el lote de TOR001 queda en 38: se descontaron los 2 paquetes una sola vez.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-106 — Integración: baja con un pedido pendiente real

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-106)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Integración: baja con un pedido pendiente real</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Prueba completa, sin simuladores, de la baja de un producto que está en un pedido pendiente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 paso 4; DEP-01; D-52; D-998 (en el documento del modelo de pedidos, respuesta del autor 539)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20). Existe el pedido PED-00000001, Pendiente, a Distribuidora Pérez S.R.L., con 20 TOR001, guardado directamente en la base.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza con &quot;No se puede dar de baja: el producto está en un pedido pendiente.&quot; y TOR001 sigue activo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-107 — Integración: baja con una consulta pendiente real

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-107)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Integración: baja con una consulta pendiente real</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Prueba completa, sin simuladores: la consulta pendiente se registra con su operación (D-898).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 paso 4; CU-32; DEP-02; D-52, D-898</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20). Existe una consulta de disponibilidad pendiente con TOR001 (20 unidades), a un proveedor activo, registrada con su operación.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza y TOR001 sigue activo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-108 — Integración: baja con una reserva pendiente real

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-108)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Integración: baja con una reserva pendiente real</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Prueba con el módulo de ventas real (DEP-03, D-349). Pedidos y proveedores son los reales, sin pedidos ni consultas pendientes. Estuvo omitida hasta implementar el punto de contacto (paso 5 de ventas).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 paso 4; DEP-03; D-52, D-349</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20). Existe la reserva pendiente RVA-00000001 del cliente Juan Pérez, con un item de 1 unidad de TOR001 (creada directamente en la base).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza y TOR001 sigue activo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-109 — Integración: la baja da de baja el descuento por expiración del producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-109)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Integración: la baja da de baja el descuento por expiración del producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Prueba completa con el módulo de descuentos real (pedidos y proveedores, los reales, sin pendientes; reservas, simulada sin pendientes).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-06 paso 3; CU-93; DEP-04; D-52, D-169</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe TOR001 expirable y fraccionable (stock 40) con TOR001F. TOR001 tiene un descuento por plazo y un descuento por expiración.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El descuento por expiración de TOR001 queda dado de baja. El descuento por plazo sigue sin dar de baja y conserva a TOR001: la asociación no se rompe; el producto dado de baja ya no recibe el descuento (y se muestra tachado).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-110 — Integración: fraccionar bajo el umbral crea una consulta automática

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-110)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Integración: fraccionar bajo el umbral crea una consulta automática</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Prueba completa, sin simuladores: fraccionar deja el paquete bajo el umbral y proveedores registra la consulta automática (D-1036).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-03; CU-35; DEP-05; D-52, D-1036</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado fraccionable CLV001 (100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10) con su fraccionado CLV001F; su cantidad de reposición es 20. Distribuidora Pérez S.R.L., activo, con LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00) en su catálogo. Las tareas se ejecutan en el momento.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Descontar 35 paquetes de CLV001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Existe una consulta de disponibilidad automática pendiente, a Pérez, con 20 CLV001 (su cantidad de reposición).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-112 — Integración: la llegada de un pedido abre la carga de lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-112)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Integración: la llegada de un pedido abre la carga de lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Prueba completa con el módulo de pedidos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91; CU-103; RNF-07; DEP-07b; D-52, D-234</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe TOR001 expirable, con sus lotes, y un pedido pendiente que lo incluye.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la llegada del pedido.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El stock de TOR001 aumenta y la respuesta lleva a la carga de sus lotes, sin poder cerrarla; al confirmarla, se vuelve a la pantalla de pedidos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-113 — Código de fraccionado en un paquete no fraccionable

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-113)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Código de fraccionado en un paquete no fraccionable</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace el alta si se carga un código de fraccionado y el producto no es fraccionable.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 4; DSD CO-02; D-57</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, la categoría, la marca, el modelo y el tamaño existentes, tipo de medición Unidades, contenido por paquete 100, precio de compra 1000,00, cantidad en stock 40, umbral mínimo 10, cantidad de reposición 20, no expirable y no fraccionable.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tomar los datos válidos del alta.</td></tr><tr><td>2</td><td>Dar de alta con los datos del paso 1 (no fraccionable) y con código de fraccionado TOR001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza con error en el código del fraccionado y no se registra ningún producto.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-114 — Precio de venta fuera de rango en el alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-114)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Precio de venta fuera de rango en el alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace el alta si el precio de venta calculado supera el máximo permitido, y que se acepte cuando es igual al máximo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 6 y excepción 6; RF-06; MR (precio_venta number(12,2)); D-37, D-59</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 %. Existen una categoría, una marca, un modelo y un tamaño activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, la categoría, la marca, el modelo y el tamaño existentes, tipo de medición Unidades, contenido por paquete 100, precio de compra 1000,00, cantidad en stock 40, umbral mínimo 10, cantidad de reposición 20, no expirable y no fraccionable.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tomar los datos válidos del alta.</td></tr><tr><td>2</td><td>Con la ganancia de la fórmula en 19.879 % (factor 200), dar de alta con los datos del paso 1 y precio de compra 49.999.999,99.</td></tr><tr><td>3</td><td>Con la ganancia en 19.879 % (factor 200), dar de alta con los datos del paso 1 y precio de compra 50.000.000,00.</td></tr><tr><td>4</td><td>Con la ganancia en 9.979 % (factor 101), dar de alta con los datos del paso 1 y precio de compra 99.009.900,99.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El paso 2 se registra con precio de venta 9.999.999.998,00. El paso 3 se rechaza con error en el precio de compra (su precio de venta sería 10.000.000.000,00) y no se registra ningún producto. El paso 4 se registra con precio de venta 9.999.999.999,99, el máximo permitido.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-115 — Precio de venta fuera de rango al modificar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-115)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Precio de venta fuera de rango al modificar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace una modificación cuyo precio de venta calculado supere el máximo, sin cambiar el producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 paso 4; CO-04; RF-06; MR (precio_venta number(12,2)); D-37, D-59</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 19.879 % (factor 200). Existe el empaquetado TOR001 (precio de compra 1000,00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar TOR001 con sus datos actuales y precio de compra 49.999.999,99.</td></tr><tr><td>2</td><td>Lo mismo, con precio de compra 50.000.000,00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El paso 1 se registra con precio de venta 9.999.999.998,00. El paso 2 se rechaza con error en el precio de compra y TOR001 conserva su precio de compra anterior.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-116 — Fórmula que llevaría un precio de venta fuera de rango

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-116)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fórmula que llevaría un precio de venta fuera de rango</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se aplique una fórmula con la que el precio de venta de algún producto superaría el máximo, y que en ese caso no cambien ni la fórmula ni los precios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-23; CU-24 paso 7; RF-06; MR (precio_venta number(12,2)); D-59, D-65</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existe el empaquetado TOR001 con precio de compra 99.999.999,99 (precio de venta 223.999.999,98).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar la fórmula a IVA 21 % y ganancia 9.879 % (factor 100).</td></tr><tr><td>2</td><td>Lo mismo, con ganancia 9.880 % (factor 100,01).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se aplica y el precio de venta de TOR001 pasa a 9.999.999.999,00. Paso 2: se rechaza con un error general que nombra a TOR001; la fórmula sigue en 21 / 103 y el precio de venta de TOR001 en 223.999.999,98.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-119 — Redondeo del precio del fraccionado cuando cae justo en la mitad

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-119)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Redondeo del precio del fraccionado cuando cae justo en la mitad</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el precio del fraccionado (precio de venta del paquete / contenido) se redondee con redondeo comercial cuando cae justo en la mitad de un centavo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-04 paso 5; CU-23 paso 5; RF-02; D-29, D-68</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta TOR001 fraccionable (código de fraccionado TOR001F), por unidades, con 10 unidades por paquete y precio de compra 0,11 (precio de venta 0,11 × 2,24 = 0,2464 → 0,25).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El precio de venta de TOR001 es 0,25 y el de TOR001F es 0,03 (exacto 0,025; con redondeo bancario sería 0,02).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-120 — Fraccionar un producto no expirable

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-120)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fraccionar un producto no expirable</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que fraccionar un no expirable no devuelva propuesta ni toque lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 pasos 5-7; CO-29; DSD CO-29; D-69, D-716</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe CLV001 (fraccionable, no expirable, 100 unidades por paquete, stock 40, umbral 10) con su fraccionado CLV001F (stock 0).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Fraccionar 3 paquetes de CLV001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Devuelve CLV001, CLV001F y ninguna propuesta. CLV001 queda con stock 37 ("Stock ideal") y CLV001F con 300 ("Stock ideal"). Ninguno tiene lotes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-121 — Fraccionar con datos inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-121)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fraccionar con datos inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace una cantidad inválida, un producto no fraccionable o un producto dado de baja, sin modificar ninguno de los dos productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 paso 5, excepciones 5a y 5b; RF-04; DSD CO-29; D-49, D-75</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Simuladores: nada pendiente al dar de baja.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existen CLV001 (fraccionable, stock 40) con su fraccionado CLV001F (stock 0), y TOR001 (no fraccionable, stock 40).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Fraccionar CLV001 con 0 y con 41 (error en la cantidad a fraccionar).</td></tr><tr><td>2</td><td>Fraccionar 1 paquete de TOR001.</td></tr><tr><td>3</td><td>Dar de baja CLV001 y fraccionar 1 paquete.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada intento se rechaza. Los stocks no cambian (CLV001 40, CLV001F 0, TOR001 40), en el objeto y en la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-122 — Fraccionar un producto expirable descuenta sus lotes y devuelve la propuesta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-122)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fraccionar un producto expirable descuenta sus lotes y devuelve la propuesta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la respuesta de fraccionar un expirable, con y sin lotes cargados en el paquete.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 paso 6 y secuencia alternativa 8; CU-91; CO-29; DSD CO-29; D-71, D-72, D-74, D-716</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe TOR001 (fraccionable y expirable, 100 unidades por paquete, stock 40) con su fraccionado TOR001F (stock 0).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con TOR001 con un lote de 40 que vence el 30/11/2026, fraccionar 2 paquetes.</td></tr><tr><td>2</td><td>Con TOR001 sin lotes (40 por cargar), fraccionar 2 paquetes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la propuesta es 200 unidades que vencen el 30/11/2026; TOR001 queda con stock 38 y un lote de 38; TOR001F con 200, sin lotes. Paso 2: la propuesta es una lista vacía; TOR001 queda con 38 y TOR001F con 200.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-123 — Falla del aviso a descuentos al fraccionar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-123)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla del aviso a descuentos al fraccionar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si falla el punto de contacto con descuentos, el fraccionamiento se deshaga.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; DEP-11; D-48, D-74, D-717</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El punto de contacto `actualizar_descuento_expiracion` falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe TOR001 (fraccionable y expirable, stock 40, con un lote de 40) con TOR001F (stock 0).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Fraccionar 2 paquetes de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa el error. TOR001 sigue con 40 y su lote de 40, y TOR001F con 0, en el objeto y en la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-124 — Integración: fraccionar con los descuentos reales

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-124)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Integración: fraccionar con los descuentos reales</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Prueba completa con el módulo de descuentos real.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; CU-91; CO-29; DSD CO-29; D-52, D-71, D-72, D-173, D-716, D-717</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe TOR001 expirable y fraccionable (stock 40, 100 unidades por paquete) con lotes de 1 paquete (vence en 20 días) y de 39 (vence en 60), y TOR001F. Según el caso, cada uno tiene o no su descuento por expiración real.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Fraccionar 2 paquetes de TOR001 (con los dos descuentos, solo el del paquete, solo el del fraccionado y sin descuentos).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En todos los casos los lotes de TOR001 bajan 2 paquetes desde el que vence primero (queda un lote de 38 que vence en 60 días) y la propuesta es 100 unidades que vencen en 20 días y 100 que vencen en 60.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-125 — Si la operación falla, no se inicia la reposición

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-125)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si la operación falla, no se inicia la reposición</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la operación que dejaría el stock bajo el umbral falla y se deshace, no se avise a proveedores.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-03; D-48, D-70, D-717; DEP-05; DEP-11</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones. El punto de contacto con descuentos (DEP-11) falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe TOR001 (fraccionable y expirable, stock 40, umbral 10, con un lote de 40) con su fraccionado TOR001F.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Fraccionar 35 paquetes de TOR001 (quedaría en 5).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El fraccionamiento falla y se deshace, y no se anuncia &quot;Reposición automática&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-126 — Si falla el aviso a descuentos, la disminución de stock se deshace

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-126)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el aviso a descuentos, la disminución de stock se deshace</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si falla el punto de contacto con descuentos, la disminución de stock no se complete.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91; DEP-11; D-48, D-77, D-180, D-234, D-717</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El punto de contacto `actualizar_descuento_expiracion` falla. El stock lo cambia un proceso del sistema (D-179).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe TOR001 (fraccionable y expirable, stock 40, con un lote de 40) con su fraccionado TOR001F (stock 10, con un lote de 10).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Disminuir el stock de TOR001 de 40 a 20.</td></tr><tr><td>2</td><td>Disminuir el stock de TOR001F de 10 a 4.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa el error en cada caso. En la base, TOR001 sigue con stock 40 y su lote de 40, y TOR001F con 10 y su lote de 10.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-127 — Integración: una disminución de stock descuenta de los lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-127)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Integración: una disminución de stock descuenta de los lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Prueba completa, sin simuladores.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91; D-52, D-77, D-172, D-180, D-716</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El stock lo cambia un proceso del sistema (D-179).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe TOR001 expirable con lotes de 10 unidades (vence en 20 días) y de 30 (vence en 60).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Disminuir el stock de TOR001 de 40 a 20.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se descontaron 20 unidades de los lotes, desde el que vence primero: queda un lote de 20 que vence en 60 días.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-312 — Unidades por cargar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-312)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Unidades por cargar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las unidades por cargar sean las del stock que no están en lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 paso 2; DSD CO-104 y CO-105; D-159, D-710, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), sin lotes y sin descuento.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar las unidades por cargar de LAT004.</td></tr><tr><td>2</td><td>Cargar un lote de 30 unidades (vence en 60 días) y volver a consultar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: 30. Paso 2: 0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-313 — Carga válida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-313)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Carga válida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la carga registre los lotes en el producto y que su descuento actualice el estado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 pasos 3-6; CO-104 y CO-106; DSD CO-104 y CO-106; MR Lote; D-155, D-160, D-710, D-711, D-717</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), sin lotes. Tiene su descuento por expiración "Vencimiento latex" (25 %, 10 días de anticipación), "Inactivo".</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar en LAT004 los lotes de 10 unidades (vence en 5 días) y de 20 (vence en 60).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">LAT004 queda con los dos lotes. Su descuento queda "Activo" (un lote vence en 5 días).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-314 — La carga deja solo los lotes de la lista

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-314)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La carga deja solo los lotes de la lista</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la carga reemplace los lotes por los de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-105 y CO-106; D-160, D-411, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), con un lote de 30 unidades que vence en 60 días.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar los lotes de 15 unidades (vence en 40 días) y de 15 (vence en 80).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">LAT004 queda solo con los dos lotes nuevos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-315 — Lote inválido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-315)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lote inválido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la carga rechace cantidades y fechas inválidas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 paso 4, excepciones 4a y 4b; CO-104; DSD CO-104; D-157, D-235, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), sin lotes.</td></tr>
<tr><th rowspan="7" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar lotes de 0 y 30.</td></tr><tr><td>2</td><td>Lo mismo, de -1 y 31.</td></tr><tr><td>3</td><td>Lo mismo, de 2,5 y 27,5.</td></tr><tr><td>4</td><td>Lo mismo, de (vacío) y 30.</td></tr><tr><td>5</td><td>Cargar un lote de 30 que venció ayer.</td></tr><tr><td>6</td><td>Lo mismo, sin fecha.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 4: error en la cantidad. Pasos 5 y 6: error en la fecha de vencimiento. No se registra ningún lote.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-316 — Fecha mínima: hoy

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-316)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fecha mínima: hoy</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un lote pueda vencer hoy.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 paso 4; D-235, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), sin lotes.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar un lote de 30 unidades que vence hoy.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El lote queda registrado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-317 — El total debe ser el stock

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-317)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El total debe ser el stock</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los lotes deban sumar exactamente el stock.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 paso 5 y excepción 5; RNF-05; RNF-07; D-160, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), sin lotes.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar un lote de 20 (faltan 10).</td></tr><tr><td>2</td><td>Cargar lotes de 20 y 15 (sobran 5).</td></tr><tr><td>3</td><td>Confirmar sin lotes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada paso informa un error general. No se registra ningún lote.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-319 — Fraccionado por peso admite dos decimales

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-319)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fraccionado por peso admite dos decimales</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la precisión de un fraccionado por peso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 paso 4 y excepción 4b; D-157, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el fraccionado expirable CEM001F (por peso) con 37,5 kg en stock, sin lotes y sin descuento.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar lotes de 12,25 y 25,25 kg.</td></tr><tr><td>2</td><td>Cargar lotes de 12,255 y 25,245 kg.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: quedan los dos lotes. Paso 2: error en la cantidad (más de dos decimales).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-320 — Empaquetado por peso: paquetes enteros

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-320)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Empaquetado por peso: paquetes enteros</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un empaquetado por peso cargue paquetes enteros.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 paso 4 y excepción 4b; D-20, D-157, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable CEM001 (por peso, stock 12 bolsas), sin lotes.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar lotes de 5,5 y 6,5 bolsas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa el error en la cantidad.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-321 — Un producto dado de baja o no expirable no carga lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-321)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto dado de baja o no expirable no carga lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la carga se rechace en un producto dado de baja y en uno no expirable.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-712, D-713</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), sin lotes, dado de baja. Existe el empaquetado no expirable TOR001 "Caja de tornillos 6x40" (stock 40).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar en LAT004 un lote de 30 unidades que vence en 60 días.</td></tr><tr><td>2</td><td>Cargar en TOR001 un lote de 40 unidades que vence en 60 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza con el error general El producto está dado de baja. Paso 2: se rechaza con el error general El producto no es expirable. No se registra ningún lote.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-323 — Se descuenta desde el que vence primero

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-323)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Se descuenta desde el que vence primero</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el orden en que se descuentan los lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; DSD CO-29; D-71, D-77, D-161, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), con lotes de 10 unidades (vence en 20 días) y de 20 (vence en 60).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Descontar 15 unidades de los lotes de LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Devuelve los lotes descontados: 10 del que vence en 20 días y 5 del que vence en 60. Queda un lote de 15 que vence en 60 días.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-324 — Cantidades a descontar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-324)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cantidades a descontar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica descuentos parciales y totales de los lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-161, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), con lotes de 10 unidades (vence en 20 días) y de 20 (vence en 60).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Descontar 10 unidades.</td></tr><tr><td>2</td><td>Descontar 4 (con los datos iniciales).</td></tr><tr><td>3</td><td>Descontar 30 (lo mismo).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: queda el lote de 20. Paso 2: quedan lotes de 6 y de 20. Paso 3: no queda ningún lote.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-325 — Más de lo cargado: descuenta lo cargado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-325)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Más de lo cargado: descuenta lo cargado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que descontar más de lo cargado descuente todos los lotes, sin error.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-714</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), con lotes de 10 unidades (vence en 20 días) y de 20 (vence en 60).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Descontar 31 unidades de los lotes de LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se informa ningún error. Devuelve los lotes descontados: 10 del que vence en 20 días y 20 del que vence en 60. No queda ningún lote.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-326 — El estado del descuento se actualiza

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-326)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El estado del descuento se actualiza</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al descontar, el descuento del producto recalcule su estado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-155, D-161, D-711, D-717</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), con lotes de 10 unidades (vence en 5 días) y de 20 (vence en 60). Tiene su descuento por expiración "Vencimiento latex" (25 %, 10 días de anticipación), "Activo".</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Descontar 10 unidades de los lotes de LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El descuento queda "Inactivo".</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-327 — Un lote por cada lote descontado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-327)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un lote por cada lote descontado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la propuesta de lotes del fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 secuencia alternativa 1; DSD CO-29; RNF-07; D-72, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el fraccionado expirable CEM001F (de paquetes de 25 kg), sin descuento.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Calcular la propuesta de CEM001F para los lotes descontados del paquete: 1 paquete (vence en 20 días) y 2 paquetes (vence en 60).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La propuesta es 25 kg que vencen en 20 días y 50 kg que vencen en 60. No se registra ningún lote.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-328 — Se quitan los lotes vencidos y sus unidades

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-328)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Se quitan los lotes vencidos y sus unidades</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se eliminen los lotes vencidos y se descuente su stock.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-77, D-155, D-162, D-235, D-711, D-717</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), con lotes de 5 unidades (vence en 3 días), de 10 (vence en 5) y de 15 (vence en 60). Tiene su descuento por expiración "Vencimiento latex" (25 %, 10 días de anticipación).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Quitar los lotes vencidos de LAT004 a los 5 días de HOY.</td></tr><tr><td>2</td><td>Quitar los lotes vencidos a los 6 días de HOY.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se elimina el lote de 5 (venció a los 3 días); el de 10 vence ese día y sigue; LAT004 queda con stock 25. Paso 2: se elimina también el de 10; queda solo el de 15 y LAT004 queda con stock 15. Las unidades vencidas no se vuelven a descontar de los otros lotes. El descuento queda "Inactivo".</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-343 — Una disminución mayor que lo cargado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-343)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una disminución mayor que lo cargado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la disminución siga aunque haya menos unidades en lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-172, D-714, D-716</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El stock lo cambia un proceso del sistema. Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), con un solo lote de 10 unidades (vence en 20 días): quedan 20 por cargar.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Disminuir el stock de LAT004 de 30 a 15.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se informa ningún error. LAT004 queda con stock 15 y sin lotes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-344 — Fraccionar descuenta los lotes del paquete y propone los del fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-344)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fraccionar descuenta los lotes del paquete y propone los del fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los lotes y la propuesta al fraccionar, y que los descuentos, activos o dados de baja, no los cambien.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 paso 6; CU-91 secuencia alternativa 1; CO-29; DSD CO-29; D-71, D-72, D-713, D-716, D-908</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el empaquetado activo expirable y fraccionable CEM001 (Bolsa de cemento 25 kg, por peso, 12 bolsas de 25 kg) y su fraccionado CEM001F (stock 0). CEM001 tiene lotes de 4 bolsas (vencen en 20 días) y de 8 (vencen en 60). Cada paso parte de estos datos: en el paso 1 ninguno tiene descuento; en el paso 2, CEM001 y CEM001F tienen cada uno su descuento por expiración; en el paso 3, esos descuentos están dados de baja.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Fraccionar 5 bolsas de CEM001.</td></tr><tr><td>2</td><td>Lo mismo, con los descuentos activos.</td></tr><tr><td>3</td><td>Lo mismo, con los descuentos dados de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los tres pasos: CEM001 queda con stock 7 y un lote de 7 bolsas que vence en 60 días. CEM001F queda con 125 kg, sin lotes (125 kg por cargar). La propuesta es 100 kg que vencen en 20 días y 25 kg que vencen en 60.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-347 — Paquete sin lotes cargados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-347)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Paquete sin lotes cargados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin lotes en el paquete, la propuesta sea una lista vacía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; CU-91; D-716</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el empaquetado activo expirable y fraccionable CEM001 (Bolsa de cemento 25 kg, por peso, 12 bolsas de 25 kg) y su fraccionado CEM001F (stock 0). CEM001 no tiene lotes (12 bolsas por cargar).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Fraccionar 5 bolsas de CEM001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">CEM001 queda con stock 7 y sin lotes. CEM001F queda con 125 kg. La propuesta es una lista vacía (no confundible con ninguna propuesta).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-348 — Paquete con menos lotes cargados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-348)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Paquete con menos lotes cargados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la propuesta cuando el paquete tiene menos unidades en lotes que las fraccionadas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; D-172, D-714, D-716</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el empaquetado activo expirable y fraccionable CEM001 (Bolsa de cemento 25 kg, por peso, 12 bolsas de 25 kg) y su fraccionado CEM001F (stock 0). CEM001 tiene solo un lote de 4 bolsas (vencen en 20 días).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Fraccionar 5 bolsas de CEM001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">CEM001 queda con stock 7 y sin lotes. La propuesta es 100 kg que vencen en 20 días.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-493 — La propuesta tiene dos decimales como mucho

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-493)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La propuesta tiene dos decimales como mucho</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la propuesta se pueda cargar tal cual en el fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; CU-91; D-72, D-157, D-260, D-716</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El paquete se lee de la base, como lo usa la pantalla de fraccionar. Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos de CP-344.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Fraccionar 5 bolsas de CEM001.</td></tr><tr><td>2</td><td>Cargar la propuesta en CEM001F, que recibió los 125 kg.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la propuesta es 100 kg que vencen en 20 días y 25 kg que vencen en 60, cada cantidad con dos decimales como mucho. Paso 2: CEM001F queda con esos dos lotes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-508 — Un producto dado de baja: sus lotes no se descuentan ni se devuelven

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-508)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto dado de baja: sus lotes no se descuentan ni se devuelven</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los lotes de un producto dado de baja no cambien.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-713, D-715, D-908</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 (stock 30), dado de baja, con lotes de 10 (vence en 3 días) y 20 (en 60).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Descontar 5 unidades de los lotes de LAT004.</td></tr><tr><td>2</td><td>Descontar 2 unidades del lote que vence en 60 días.</td></tr><tr><td>3</td><td>Devolver 5 unidades al lote que vence en 60 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: devuelve una lista vacía. En los tres pasos los lotes no cambian.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-525 — La tarea de los lotes inicia la reposición bajo el umbral

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-525)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La tarea de los lotes inicia la reposición bajo el umbral</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que quitar lotes vencidos inicie la reposición si el stock queda bajo el umbral.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; DEP-05; D-70, D-278, D-719</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Las tareas se ejecutan en el momento. Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 "Latex interior 4 L" (stock 30, umbral 10), con lotes de 25 (vence en 3 días) y 5 (en 60), sin descuento. Distribuidora Pérez S.R.L., activo, con L-4 &quot;Latex interior 4 L&quot; (LAT004, 9000,00) en su catálogo.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar la tarea de los lotes a los 4 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El stock de LAT004 baja a 5 (bajo el umbral de 10) y se registra una consulta automática, a Pérez, con LAT004 por su cantidad de reposición.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-529 — Los lotes solo se consultan en el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-529)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los lotes solo se consultan en el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los lotes se vean y no se modifiquen desde el admin de inventario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-279, D-720</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un gerente con acceso al admin. Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">LAT004 tiene un lote de 30.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar en el admin de inventario los permisos de ver, de modificar, de agregar y de borrar el lote, y su lista.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se puede ver y no se puede modificar, agregar ni borrar. La lista muestra el producto, la cantidad y la fecha de vencimiento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-537 — El alta registra el estado inicial

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-537)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta registra el estado inicial</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta de un empaquetado registre en su historial su estado inicial, con la fecha y la hora.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01; CU-121 pasos 2-3; MR HistorialProducto; D-282</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría (Fijaciones), una marca (Bahco), un modelo (B640) y un tamaño (6x40 mm) activos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta TOR001 &quot;Caja de tornillos 6x40&quot; con precio de compra 1000, umbral 10 y reposición 20.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Su historial tiene una entrada: Empaquetado, TOR001, Caja de tornillos 6x40, venta 2240,00, compra 1000,00, Fijaciones, Bahco, 6x40 mm, B640, umbral 10, reposición 20, con la fecha y la hora del alta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-538 — El alta de un fraccionable registra los dos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-538)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta de un fraccionable registra los dos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta de un empaquetado fraccionable registre una entrada para el paquete y otra para su fraccionado, que no tiene precio de compra, umbral ni reposición.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01; CU-04; CU-121 paso 2; D-282</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría (Fijaciones), una marca (Bahco), un modelo (B640) y un tamaño (6x40 mm) activos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta CLV001 &quot;Caja de clavos 2 pulgadas&quot; (fraccionable, código del fraccionado CLV001F).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">CLV001 tiene una entrada. CLV001F tiene una: Fraccionado, CLV001F, Caja de clavos 2 pulgadas - a granel, venta 22,40, las clasificaciones del paquete, y sin precio de compra, umbral ni reposición.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-539 — Modificar registra el estado nuevo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-539)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar registra el estado nuevo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que modificar un empaquetado agregue una entrada con su estado después del cambio, conservando la del alta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02; CU-121 pasos 1-3; D-282</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría (Fijaciones), una marca (Bahco), un modelo (B640) y un tamaño (6x40 mm) activos. Existe TOR001 &quot;Caja de tornillos 6x40&quot; (empaquetado, no fraccionable, precio de compra 1000 → venta 2240,00, umbral 10, reposición 20), con la entrada de su alta en el historial.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar el nombre a &quot;Tornillos 6x40&quot;.</td></tr><tr><td>2</td><td>Cambiar el precio de compra a 2000.</td></tr><tr><td>3</td><td>Cambiar la reposición a 50.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso hay dos entradas: la del alta, sin cambios, y una nueva con el dato cambiado (con el precio de compra 2000, también la venta 4480,00).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-540 — Una clasificación se registra por su nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-540)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una clasificación se registra por su nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al cambiar una clasificación, la entrada guarde el nombre de la nueva.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02; CU-121 paso 2; MR HistorialProducto; D-282</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría (Fijaciones), una marca (Bahco), un modelo (B640) y un tamaño (6x40 mm) activos. Existe TOR001 &quot;Caja de tornillos 6x40&quot; (empaquetado, no fraccionable, precio de compra 1000 → venta 2240,00, umbral 10, reposición 20), con la entrada de su alta en el historial. Existe además la marca Tramontina.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar la marca de TOR001 a Tramontina.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La nueva entrada tiene la marca Tramontina y el resto de los datos de TOR001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-541 — Lo que hereda el fraccionado también se registra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-541)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que hereda el fraccionado también se registra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el cambio del paquete alcanza a lo que hereda su fraccionado (clasificaciones o precio de venta), se registre también una entrada para el fraccionado; si no, solo para el paquete.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 paso 5; CU-121 secuencia alternativa 2; D-284</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría (Fijaciones), una marca (Bahco), un modelo (B640) y un tamaño (6x40 mm) activos. Existe CLV001 &quot;Caja de clavos 2 pulgadas&quot; (fraccionable, 100 unidades por paquete, stock 40) con su fraccionado CLV001F (precio de venta 22,40), cada uno con la entrada de su alta. Existe además la marca Tramontina.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar el nombre de CLV001.</td></tr><tr><td>2</td><td>Cambiar la reposición.</td></tr><tr><td>3</td><td>Cambiar el precio de compra a 2000.</td></tr><tr><td>4</td><td>Cambiar la marca a Tramontina.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En todos los casos CLV001 tiene una entrada nueva. CLV001F tiene una nueva solo en los casos 3 y 4, con su precio de venta y su marca actuales.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-542 — Modificar sin cambios no registra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-542)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar sin cambios no registra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que confirmar una modificación sin cambiar ningún dato no agregue entradas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02; CU-05; CU-26; CU-121; D-283</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría (Fijaciones), una marca (Bahco), un modelo (B640) y un tamaño (6x40 mm) activos. Existe CLV001 &quot;Caja de clavos 2 pulgadas&quot; (fraccionable, 100 unidades por paquete, stock 40) con su fraccionado CLV001F (precio de venta 22,40), cada uno con la entrada de su alta.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar CLV001 con los mismos datos.</td></tr><tr><td>2</td><td>Modificar su umbral con el mismo valor.</td></tr><tr><td>3</td><td>Modificar CLV001F con el mismo nombre.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">CLV001 y CLV001F siguen con una sola entrada cada uno.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-543 — Modificar el umbral registra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-543)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar el umbral registra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que modificar el umbral mínimo agregue una entrada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26; CU-121; D-282</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría (Fijaciones), una marca (Bahco), un modelo (B640) y un tamaño (6x40 mm) activos. Existe TOR001 &quot;Caja de tornillos 6x40&quot; (empaquetado, no fraccionable, precio de compra 1000 → venta 2240,00, umbral 10, reposición 20), con la entrada de su alta en el historial.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar el umbral de TOR001 a 25.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La nueva entrada tiene el umbral 25 y el resto de los datos de TOR001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-544 — Modificar el fraccionado registra solo el fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-544)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar el fraccionado registra solo el fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que modificar el nombre de un fraccionado agregue una entrada para él y no para su paquete.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-05; CU-121; D-282</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría (Fijaciones), una marca (Bahco), un modelo (B640) y un tamaño (6x40 mm) activos. Existe CLV001 &quot;Caja de clavos 2 pulgadas&quot; (fraccionable, 100 unidades por paquete, stock 40) con su fraccionado CLV001F (precio de venta 22,40), cada uno con la entrada de su alta.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar el nombre de CLV001F a &quot;Clavos sueltos&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">CLV001F tiene una entrada nueva con el nombre Clavos sueltos; CLV001 sigue con una.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-545 — Modificar la fórmula registra los precios que cambian

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-545)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar la fórmula registra los precios que cambian</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que modificar la fórmula agregue una entrada por cada producto cuyo precio de venta cambia, también los fraccionados, y ninguna a los que no cambia.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-23; CU-24; CU-121 secuencia alternativa 2; D-284, D-285</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría (Fijaciones), una marca (Bahco), un modelo (B640) y un tamaño (6x40 mm) activos. Existe TOR001 &quot;Caja de tornillos 6x40&quot; (empaquetado, no fraccionable, precio de compra 1000 → venta 2240,00, umbral 10, reposición 20), con la entrada de su alta en el historial. Existen además CLV001 con su fraccionado CLV001F, y TOR009 con precio de compra 0.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar la fórmula a IVA 21 % y ganancia 50 %.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">TOR001, CLV001 y CLV001F tienen una entrada nueva con su nuevo precio de venta. TOR009 (precio 0, que no cambia) sigue con una.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-546 — El stock y la baja no se registran

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-546)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El stock y la baja no se registran</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los cambios de stock (de un proceso o al fraccionar) y la baja no agreguen entradas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03; CU-25; CU-121; D-283</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Simuladores de reservas y descuentos (DEP-03, DEP-04); pedidos y consultas, los reales, sin pendientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría (Fijaciones), una marca (Bahco), un modelo (B640) y un tamaño (6x40 mm) activos. Existe TOR001 &quot;Caja de tornillos 6x40&quot; (empaquetado, no fraccionable, precio de compra 1000 → venta 2240,00, umbral 10, reposición 20), con la entrada de su alta en el historial. Existe CLV001 &quot;Caja de clavos 2 pulgadas&quot; (fraccionable, 100 unidades por paquete, stock 40) con su fraccionado CLV001F (precio de venta 22,40), cada uno con la entrada de su alta.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar el stock de TOR001 a 35 (un proceso del sistema).</td></tr><tr><td>2</td><td>Fraccionar 2 paquetes de CLV001.</td></tr><tr><td>3</td><td>Dar de baja TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">TOR001, CLV001 y CLV001F siguen con una sola entrada cada uno.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-547 — Si falla el registro no se guarda nada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-547)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el registro no se guarda nada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si falla el registro en el historial, el alta o la modificación no se guarden.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01; CU-02; CU-121; D-286</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Falla el guardado de las entradas del historial.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría (Fijaciones), una marca (Bahco), un modelo (B640) y un tamaño (6x40 mm) activos. Existe TOR001 &quot;Caja de tornillos 6x40&quot; (empaquetado, no fraccionable, precio de compra 1000 → venta 2240,00, umbral 10, reposición 20), con la entrada de su alta en el historial.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta TOR002 (fraccionable, con TOR002F).</td></tr><tr><td>2</td><td>Cambiar el nombre de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Caso 1: no se registra TOR002 ni TOR002F. Caso 2: TOR001 conserva su nombre y su única entrada. En los dos se informa la falla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-548 — La baja conserva el historial

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-548)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La baja conserva el historial</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al dar de baja un producto, sus entradas se conserven.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03; CU-121; D-287</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Simuladores de reservas y descuentos (DEP-03, DEP-04); pedidos y consultas, los reales, sin pendientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría (Fijaciones), una marca (Bahco), un modelo (B640) y un tamaño (6x40 mm) activos. Existe TOR001 &quot;Caja de tornillos 6x40&quot; (empaquetado, no fraccionable, precio de compra 1000 → venta 2240,00, umbral 10, reposición 20), con la entrada de su alta en el historial.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar el nombre de TOR001.</td></tr><tr><td>2</td><td>Dar de baja TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">TOR001 conserva sus dos entradas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-549 — poblar_inventario registra el alta de cada producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-549)</th></tr>
<tr><th align="left">Título</th><td colspan="2">poblar_inventario registra el alta de cada producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los datos de ejemplo tengan la entrada del alta de cada producto y que --limpiar borre los productos junto con su historial.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (comando y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-121; D-287</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La base está vacía.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar poblar_inventario.</td></tr><tr><td>2</td><td>Ejecutar poblar_inventario --limpiar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: cada producto tiene una entrada. Paso 2: quedan solo las entradas de los productos nuevos, una por cada uno.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-550 — El historial se consulta en el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-550)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El historial se consulta en el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el historial se pueda consultar desde el admin, pero no agregar, modificar ni borrar entradas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-121; D-288</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Un gerente con acceso al admin.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría (Fijaciones), una marca (Bahco), un modelo (B640) y un tamaño (6x40 mm) activos. Existe TOR001 &quot;Caja de tornillos 6x40&quot; (empaquetado, no fraccionable, precio de compra 1000 → venta 2240,00, umbral 10, reposición 20), con la entrada de su alta en el historial.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar los permisos del admin del historial sobre la entrada del alta de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se puede ver; no se puede agregar, modificar ni borrar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-591 — La base rechaza opciones inválidas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-591)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La base rechaza opciones inválidas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la base de datos admita solo las opciones del tipo de medición, el estado de stock y el tipo de producto, y del tipo de producto del historial, aunque se escriba directamente en ella.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR (enums tipo_medicion, estado_stock, tipo_producto); D-23, D-328</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos. Existe el empaquetado TOR001 (no fraccionable, precio de compra 1000,00, stock 40, umbral 10, reposición 20), con la entrada de su alta en el historial.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Escribir directamente en la base, uno por vez: tipo de medición &quot;Litros&quot; y vacío; estado de stock &quot;Agotado&quot; y vacío; tipo de producto &quot;Granel&quot; y vacío.</td></tr><tr><td>2</td><td>Escribir directamente en la base, una por vez, cada opción: tipo de medición &quot;Unidades&quot; y &quot;Peso&quot;; estado de stock &quot;Sin stock&quot;, &quot;Stock bajo&quot; y &quot;Stock ideal&quot;; tipo de producto &quot;Empaquetado&quot; y &quot;Fraccionado&quot;.</td></tr><tr><td>3</td><td>Escribir directamente en la base, en la entrada del historial de TOR001, el tipo de producto &quot;Granel&quot; y vacío, uno por vez.</td></tr><tr><td>4</td><td>Lo mismo, con &quot;Empaquetado&quot; y &quot;Fraccionado&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los pasos 1 y 3 la base de datos rechaza cada escritura. En los pasos 2 y 4 la acepta y el dato queda guardado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-629 — Una carga de lotes espera a la venta en curso y se rechaza

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-629)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una carga de lotes espera a la venta en curso y se rechaza</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la carga espere a la venta simultánea y compare con el stock que dejó.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91; CO-106; CU-76; D-160, D-340, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1 y el empaquetado expirable LAT004 (Latex interior 4 L, por unidades, precio de venta 2240,00, stock 30), con un lote de 30 unidades que vence el 17/12/2026. La venta de 5 unidades de LAT004 se armó antes.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar la venta sin terminar su transacción.</td></tr><tr><td>2</td><td>Desde otra conexión, confirmar la carga de un lote de 30 unidades que vence el 27/12/2026.</td></tr><tr><td>3</td><td>Terminar la transacción de la venta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: la carga espera, sin terminar. Paso 3: la venta queda registrada y la carga se rechaza con el error general, que informa las 25 unidades del producto. LAT004 queda con stock 25 y un lote de 25 unidades que vence el 17/12/2026.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-630 — Una venta espera a la carga de lotes en curso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-630)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una venta espera a la carga de lotes en curso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la venta espere a la carga simultánea y descuente de los lotes nuevos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91; CO-106; CU-76; RNF-05; D-160, D-340, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos de CP-629.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la carga de un lote de 10 unidades que vence el 27/11/2026 y uno de 20 que vence el 06/01/2027, sin terminar su transacción.</td></tr><tr><td>2</td><td>Desde otra conexión, registrar la venta.</td></tr><tr><td>3</td><td>Terminar la transacción de la carga.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: la venta espera, sin terminar. Paso 3: la venta queda registrada. LAT004 queda con stock 25, con un lote de 5 unidades que vence el 27/11/2026 y uno de 20 que vence el 06/01/2027.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-631 — La carga de lotes compara con el stock de la base

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-631)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La carga de lotes compara con el stock de la base</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la carga use el stock de la base y no el del producto leído antes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91; CO-106; D-160, D-340, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos de CP-629, sin la venta armada.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer LAT004 (stock 30).</td></tr><tr><td>2</td><td>Registrar una venta de 5 unidades de LAT004.</td></tr><tr><td>3</td><td>Con LAT004 leído en el paso 1, confirmar la carga de un lote de 30 unidades que vence el 27/12/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La carga se rechaza con el error general, que informa las 25 unidades del producto. LAT004 queda con un lote de 25 unidades que vence el 17/12/2026.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-632 — Un fraccionamiento espera a la venta en curso de la bolsa

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-632)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un fraccionamiento espera a la venta en curso de la bolsa</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si se fracciona mientras se registra una venta del paquete, el fraccionamiento espere a la venta y descuente del stock que dejó.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos, dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; CO-29; CU-76; D-341</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: el día en que se ejecuta la prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1 y la bolsa CEM001 (Bolsa de cemento 25 kg, empaquetado expirable y fraccionable por peso, precio de compra 5000,00, precio de venta 11200,00, umbral 5), con stock 10, y su fraccionado CEM001F (448,00 el kg), con 50 kg. La bolsa tiene el descuento por expiración &quot;Vencimiento cemento&quot; (20 %, 10 días de anticipación), con un lote de 4 bolsas que vence dentro de 60 días y uno de 6 que vence dentro de 90. La venta de 1 bolsa se armó antes.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar la venta sin terminar su transacción.</td></tr><tr><td>2</td><td>Desde otra conexión, fraccionar 2 bolsas con la bolsa leída antes de la venta.</td></tr><tr><td>3</td><td>Terminar la transacción de la venta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: el fraccionamiento espera, sin terminar. Paso 3: los dos quedan hechos. La bolsa queda con stock 7 y sus lotes suman 7 (1 que vence dentro de 60 días y 6 dentro de 90); CEM001F queda con 100 kg.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-633 — Un fraccionamiento espera a la venta en curso del fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-633)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un fraccionamiento espera a la venta en curso del fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si se fracciona mientras se registra una venta del fraccionado, el fraccionamiento espere a la venta y sume al stock que dejó.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos, dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; CO-29; CU-76; D-341</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: el día en que se ejecuta la prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1 y la bolsa CEM001 (Bolsa de cemento 25 kg, empaquetado expirable y fraccionable por peso, precio de compra 5000,00, precio de venta 11200,00, umbral 5), con stock 10, y su fraccionado CEM001F (448,00 el kg), con 50 kg. La venta de 5 kg de CEM001F se armó antes.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar la venta sin terminar su transacción.</td></tr><tr><td>2</td><td>Desde otra conexión, fraccionar 2 bolsas con la bolsa y el fraccionado leídos antes de la venta.</td></tr><tr><td>3</td><td>Terminar la transacción de la venta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: el fraccionamiento espera, sin terminar. Paso 3: los dos quedan hechos. CEM001F queda con 95 kg (50 − 5 + 50) y la bolsa con stock 8.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-634 — Un fraccionamiento que ya no tiene stock después de la venta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-634)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un fraccionamiento que ya no tiene stock después de la venta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si una venta en curso deja al paquete sin los paquetes que se quieren fraccionar, el fraccionamiento espere y se rechace sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos, dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; CO-29; CU-76; D-341</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: el día en que se ejecuta la prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1 y la bolsa CEM001 (Bolsa de cemento 25 kg, empaquetado expirable y fraccionable por peso, precio de compra 5000,00, precio de venta 11200,00, umbral 5), con stock 2, y su fraccionado CEM001F (448,00 el kg), con 250 kg. La venta de 1 bolsa se armó antes.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar la venta sin terminar su transacción.</td></tr><tr><td>2</td><td>Desde otra conexión, fraccionar 2 bolsas con la bolsa leída antes de la venta.</td></tr><tr><td>3</td><td>Terminar la transacción de la venta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: el fraccionamiento espera, sin terminar. Paso 3: la venta queda registrada y el fraccionamiento se rechaza con el error en la cantidad a fraccionar. La bolsa queda con stock 1 y CEM001F con 250 kg.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-635 — Una venta espera al fraccionamiento en curso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-635)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una venta espera al fraccionamiento en curso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si se registra una venta del paquete mientras se fracciona, la venta espere al fraccionamiento y descuente del stock que dejó.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos, dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; CO-29; CU-76; D-341</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: el día en que se ejecuta la prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1 y la bolsa CEM001 (Bolsa de cemento 25 kg, empaquetado expirable y fraccionable por peso, precio de compra 5000,00, precio de venta 11200,00, umbral 5), con stock 10, y su fraccionado CEM001F (448,00 el kg), con 50 kg. La venta de 1 bolsa se armó antes.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Fraccionar 2 bolsas sin terminar su transacción.</td></tr><tr><td>2</td><td>Desde otra conexión, registrar la venta.</td></tr><tr><td>3</td><td>Terminar la transacción del fraccionamiento.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: la venta espera, sin terminar. Paso 3: los dos quedan hechos. La bolsa queda con stock 7 y CEM001F con 100 kg.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-636 — El fraccionamiento usa el stock de la base

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-636)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El fraccionamiento usa el stock de la base</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el fraccionamiento descuente y sume sobre el stock guardado en la base y no sobre el que se leyó antes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; CO-29; D-341</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: el día en que se ejecuta la prueba.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1 y la bolsa CEM001 (Bolsa de cemento 25 kg, empaquetado expirable y fraccionable por peso, precio de compra 5000,00, precio de venta 11200,00, umbral 5), con stock 10, y su fraccionado CEM001F (448,00 el kg), con 50 kg.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer la bolsa (stock 10) y su fraccionado (50 kg).</td></tr><tr><td>2</td><td>Registrar una venta de 1 bolsa y 5 kg de CEM001F.</td></tr><tr><td>3</td><td>Con la bolsa y el fraccionado leídos en el paso 1, fraccionar 2 bolsas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La bolsa queda con stock 7 y CEM001F con 95 kg.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-734 — Baja rechazada: cobro pendiente del producto o de su fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-734)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Baja rechazada: cobro pendiente del producto o de su fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda dar de baja un producto, ni el paquete de un fraccionado, que está en una orden de Mercado Pago pendiente, y que sí se pueda cuando la orden terminó.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (inventario con ventas reales), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03; DEP-03; D-372, D-374</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos. Los módulos de ventas, descuentos, pedidos y proveedores son los reales, sin pedidos ni consultas pendientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, TOR001 (Tornillo 6 mm, por unidades, precio de venta 224,00, stock 40) y la bolsa CEM001 (25 kg, stock 10) con su fraccionado CEM001F (89,60 el kg, stock 50 kg). Existen las órdenes pendientes de cajero1 de 2 unidades de TOR001 y de 2,5 kg de CEM001F.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja TOR001.</td></tr><tr><td>2</td><td>Dar de baja CEM001.</td></tr><tr><td>3</td><td>Cancelar las dos órdenes y dar de baja TOR001 y CEM001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: se rechaza con No se puede dar de baja: el producto está en un cobro pendiente. y los productos siguen activos. Paso 3: los dos quedan dados de baja (CEM001F también).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-735 — La baja y una orden simultáneas se esperan

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-735)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La baja y una orden simultáneas se esperan</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la baja bloquee el producto: una orden en curso hace esperar a la baja, y una baja en curso hace esperar a la orden.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos, dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03; D-374, D-367</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos. Los módulos de ventas, descuentos, pedidos y proveedores son los reales, sin pedidos ni consultas pendientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, TOR001 (Tornillo 6 mm, por unidades, precio de venta 224,00, stock 40) y la bolsa CEM001 (25 kg, stock 10) con su fraccionado CEM001F (89,60 el kg, stock 50 kg).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden de 2 unidades de TOR001 sin terminar su transacción; desde otra conexión, dar de baja TOR001; terminar la transacción de la orden.</td></tr><tr><td>2</td><td>En otra ejecución: dar de baja TOR001 sin terminar su transacción; desde otra conexión, crear la orden de 2 unidades de TOR001; terminar la transacción de la baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la baja espera y después se rechaza por el cobro pendiente; TOR001 sigue activo, con 38. Paso 2: la orden espera y después se rechaza con El producto no fue encontrado.; TOR001 queda dado de baja, con 40.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-736 — Fraccionar y dar de baja vencen primero las órdenes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-736)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fraccionar y dar de baja vencen primero las órdenes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, aunque la tarea no haya corrido, fraccionar y dar de baja vencen antes las órdenes pasadas de plazo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (inventario con ventas reales), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03; CU-25; D-371, D-374</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos. Los módulos de ventas, descuentos, pedidos y proveedores son los reales, sin pedidos ni consultas pendientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, TOR001 (Tornillo 6 mm, por unidades, precio de venta 224,00, stock 40) y la bolsa CEM001 (25 kg, stock 10) con su fraccionado CEM001F (89,60 el kg, stock 50 kg). Se crearon a las 10:30 las órdenes de cajero1 de 10 bolsas CEM001 (CEM001 quedó con 0) y de 2 unidades de TOR001 (TOR001 quedó con 38).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:36, fraccionar 1 bolsa de CEM001.</td></tr><tr><td>2</td><td>A las 10:36, dar de baja TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la orden de CEM001 queda &quot;Vencida&quot; y el fraccionamiento se hace: CEM001 queda con 9 y CEM001F con 75 kg. Paso 2: la orden de TOR001 queda &quot;Vencida&quot;, TOR001 vuelve a 40 y queda dado de baja.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-738 — Devolver unidades a los lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-738)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Devolver unidades a los lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se devuelvan las unidades a sus lotes sin cambiar el stock y sin pedir la promoción.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; RNF-07; D-375, D-715, D-717</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 27/10/2026. El punto de contacto `notificar_promocion` de clientes se simula.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT001 (Látex interior 4 L, por unidades, precio de venta 224,00), con stock 10 y solo el lote B de 10 que vence el 06/12/2026, y su descuento por expiración "Liquidación látex" (30 %, 5 días de anticipación), inactivo.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Devolver a LAT001 6 unidades del 30/10/2026 y 4 del 06/12/2026.</td></tr><tr><td>2</td><td>Devolver 2 unidades del 20/10/2026 (fecha pasada).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: LAT001 queda con el lote de 6 del 30/10/2026 (nuevo) y el lote B con 14; el descuento queda activo y no se pide la notificación. Paso 2: se crea un lote de 2 del 20/10/2026. El stock de LAT001 no cambia (10).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-739 — Devolver sin descuento, en un no expirable o en un dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-739)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Devolver sin descuento, en un no expirable o en un dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la devolución no dependa del descuento y no cambie un producto no expirable o dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-713, D-715</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: 27/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">LAT001 (stock 10) tiene el lote B de 10 que vence el 06/12/2026 y su descuento "Liquidación látex" está dado de baja. TOR001 (no expirable) tiene stock 40. LAT002 (expirable, stock 5) tiene un lote de 5 que vence el 06/12/2026 y está dado de baja.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Devolver a LAT001 6 unidades del 30/10/2026.</td></tr><tr><td>2</td><td>Devolver a TOR001 2 unidades del 30/10/2026.</td></tr><tr><td>3</td><td>Devolver a LAT002 2 unidades del 06/12/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: LAT001 queda con el lote de 6 del 30/10/2026 y el lote B con 10. Paso 2: no se crea ningún lote. Paso 3: LAT002 sigue con su lote de 5. El stock no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-740 — La carga de lotes vence primero las órdenes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-740)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La carga de lotes vence primero las órdenes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la carga devuelva antes el stock de las órdenes vencidas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91; D-340, D-371, D-375, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el usuario cajero1 y LAT001 (precio de venta 224,00, stock 16) con el lote A de 6 que vence el 30/10/2026 y el lote B de 10 que vence el 06/12/2026. Se creó a las 10:30 la orden de 6 unidades de LAT001: LAT001 quedó con 10, solo con el lote B.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:36, confirmar la carga de un lote de 16 unidades que vence el 10/12/2026.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La orden queda "Vencida" y la carga se acepta: LAT001 tiene 16 y queda con un solo lote, de 16 del 10/12/2026.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-805 — La carga conserva los lotes que no cambian

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-805)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La carga conserva los lotes que no cambian</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la carga conserve el mismo registro de los lotes que no cambian.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 pasos 3 a 6; CO-106; DSD CO-106; D-160, D-410, D-411, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), con tres lotes: A de 10 unidades que vence en 20 días, B de 10 que vence en 40 y C de 10 que vence en 60. Tiene su descuento por expiración "Vencimiento latex" (25 %, 10 días de anticipación).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la carga de los lotes de 10 unidades (vence en 20 días), de 15 (vence en 40) y de 5 (vence en 80), y consultar los lotes que devuelve.</td></tr><tr><td>2</td><td>Leer los lotes de LAT004 de la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">LAT004 queda con tres lotes, que suman 30: el lote A, el mismo de antes (conserva su identificador) con sus 10 unidades; el lote B, el mismo de antes, ahora con 15; y un lote nuevo de 5 que vence en 80 días. El lote C ya no existe. El descuento sigue "Inactivo". La carga devuelve esos mismos tres lotes, como quedaron en la base.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-806 — Dos lotes con la misma fecha en la carga

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-806)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dos lotes con la misma fecha en la carga</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la carga rechace dos lotes con la misma fecha.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 paso 3; D-410, D-412, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), con un lote de 30 unidades que vence en 60 días.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la carga de los lotes de 20 unidades y de 10, los dos con vencimiento en 40 días.</td></tr><tr><td>2</td><td>Lo mismo, con los lotes de 20 y de 10 que vencen en 60 días (la fecha del lote guardado).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada carga se rechaza con el error general Hay dos lotes con la misma fecha de vencimiento. LAT004 sigue con su lote de 30 unidades que vence en 60 días, el mismo lote de antes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-807 — La base no admite dos lotes con la misma fecha en un producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-807)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La base no admite dos lotes con la misma fecha en un producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la restricción de la base: la fecha es única dentro de cada producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR Lote; D-410, D-710</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), con un lote de 30 unidades que vence en 60 días. Existe el empaquetado activo expirable LAT005 "Esmalte sintetico 1 L" (por unidades, stock 10), sin lotes.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar sin validar, en LAT004, otro lote de 5 unidades que vence en 60 días.</td></tr><tr><td>2</td><td>Guardar sin validar, en LAT005, un lote de 10 unidades que vence en 60 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la base lo rechaza y LAT004 sigue con su único lote. Paso 2: la base lo acepta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-808 — Un lote vencido que no cambia también rechaza la carga

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-808)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un lote vencido que no cambia también rechaza la carga</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la carga controle también los lotes que no cambian.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 paso 4 y excepción 4a; D-235, D-411, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), con dos lotes: A de 10 unidades que venció ayer y todavía no se eliminó, y B de 20 que vence en 40 días.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la carga de los mismos lotes: 10 unidades que vencieron ayer y 20 que vencen en 40 días.</td></tr><tr><td>2</td><td>Confirmar la carga de 10 unidades que vencieron ayer y 20 que vencen en 50 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada carga se rechaza con el error en la fecha de vencimiento. Los lotes A y B siguen como estaban.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-809 — Una carga rechazada no aplica ningún cambio

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-809)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una carga rechazada no aplica ningún cambio</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una carga rechazada no cambie ningún lote.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 excepciones 4b y 5; D-160, D-411, D-711</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), con dos lotes: A de 10 unidades que vence en 20 días y B de 20 que vence en 40.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la carga de los lotes de 15 unidades (vence en 20 días), de 20 (vence en 40) y de 5 (vence en 80): sobran 10.</td></tr><tr><td>2</td><td>Confirmar la carga de los lotes de 10 unidades (vence en 20 días) y de 0 (vence en 80), sin el lote B.</td></tr><tr><td>3</td><td>Leer los lotes de LAT004 de la base.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se rechaza con el error general que informa las 30 unidades del producto. Paso 2: se rechaza con el error en la cantidad. Paso 3: LAT004 sigue con los lotes A y B, los mismos de antes; no hay ningún lote que venza en 80 días.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1020 — La modificación del empaquetado usa el stock de la base

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1020)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación del empaquetado usa el stock de la base</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si una venta cambió el stock después de leer el producto, la modificación guarde el stock que dejó la venta, sin tocar los lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (inventario con ventas y descuentos reales), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02; CO-04; CU-76; D-530</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: el día en que se ejecuta la prueba. Los módulos de ventas, descuentos, pedidos y proveedores son los reales, sin pedidos ni consultas pendientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, una categoría, una marca, un modelo y un tamaño activos, y la bolsa CEM001 (Bolsa de cemento 25 kg, empaquetado expirable y fraccionable por peso, precio de compra 5000,00, precio de venta 11200,00, umbral 5, reposición 20), con stock 10, y su fraccionado CEM001F (Bolsa de cemento 25 kg - a granel, 448,00 el kg), con 50 kg. La bolsa tiene el descuento por expiración &quot;Vencimiento cemento&quot; (20 %, 10 días de anticipación), con un lote de 4 bolsas que vence dentro de 60 días y uno de 6 que vence dentro de 90.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer CEM001.</td></tr><tr><td>2</td><td>Registrar una venta de 1 bolsa de CEM001.</td></tr><tr><td>3</td><td>Con la bolsa leída en el paso 1, modificarla con el nombre &quot;Bolsa de cemento portland 25 kg&quot; y el precio de compra 6000,00; los demás datos, sin cambios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">CEM001 queda con el nombre &quot;Bolsa de cemento portland 25 kg&quot;, el precio de compra 6000,00, el precio de venta 13440,00 y stock 9, y sus lotes suman 9 (3 que vencen dentro de 60 días y 6 dentro de 90). CEM001F queda con 537,60 el kg y 50 kg.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>
#### CP-1021 — La modificación no descuenta lotes si el stock subió

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1021)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación no descuenta lotes si el stock subió</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si una orden vencida devolvió unidades después de leer el producto, la modificación guarde el stock de la base y no lo tome como una disminución.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (inventario con ventas y descuentos reales), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02; CO-04; D-371, D-530</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 10/11/2026 10:30. Plazo del cobro: 5 minutos. Los módulos de ventas, descuentos, pedidos y proveedores son los reales, sin pedidos ni consultas pendientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, una categoría, una marca, un modelo y un tamaño activos, y la bolsa CEM001 (Bolsa de cemento 25 kg, empaquetado expirable y fraccionable por peso, precio de compra 5000,00, precio de venta 11200,00, umbral 5, reposición 20), con stock 10, y su fraccionado CEM001F (Bolsa de cemento 25 kg - a granel, 448,00 el kg), con 50 kg. La bolsa tiene el descuento por expiración &quot;Vencimiento cemento&quot; (20 %, 10 días de anticipación), con un lote de 4 bolsas que vence dentro de 60 días y uno de 6 que vence dentro de 90.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:30, crear la orden de cobro de cajero1 de 2 bolsas de CEM001 (CEM001 queda con 8 y sus lotes, con 2 y 6).</td></tr><tr><td>2</td><td>Leer CEM001.</td></tr><tr><td>3</td><td>A las 10:36, vencer las órdenes pasadas de plazo.</td></tr><tr><td>4</td><td>Con la bolsa leída en el paso 2, modificarla con el nombre &quot;Bolsa de cemento portland 25 kg&quot;; los demás datos, sin cambios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 3: la orden queda &quot;Vencida&quot; y CEM001 vuelve a 10, con sus lotes en 4 y 6. Paso 4: CEM001 queda con el nombre &quot;Bolsa de cemento portland 25 kg&quot; y stock 10, y sus lotes siguen en 4 (dentro de 60 días) y 6 (dentro de 90).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>
#### CP-1022 — La modificación y una venta simultáneas se esperan

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1022)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación y una venta simultáneas se esperan</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación bloquee el producto: una venta en curso hace esperar a la modificación, y una modificación en curso hace esperar a la venta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos, dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02; CO-04; CU-76; D-530</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: el día en que se ejecuta la prueba. Los módulos de ventas, descuentos, pedidos y proveedores son los reales, sin pedidos ni consultas pendientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, una categoría, una marca, un modelo y un tamaño activos, y la bolsa CEM001 (Bolsa de cemento 25 kg, empaquetado expirable y fraccionable por peso, precio de compra 5000,00, precio de venta 11200,00, umbral 5, reposición 20), con stock 10, y su fraccionado CEM001F (Bolsa de cemento 25 kg - a granel, 448,00 el kg), con 50 kg. La bolsa tiene el descuento por expiración &quot;Vencimiento cemento&quot; (20 %, 10 días de anticipación), con un lote de 4 bolsas que vence dentro de 60 días y uno de 6 que vence dentro de 90. La venta de 1 bolsa se armó antes y CEM001 se leyó antes de la venta.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar la venta sin terminar su transacción; desde otra conexión, modificar CEM001 con la cantidad de reposición 30 (un dato que la venta no muestra); terminar la transacción de la venta.</td></tr><tr><td>2</td><td>En otra ejecución: modificar CEM001 con la misma cantidad de reposición sin terminar su transacción; desde otra conexión, registrar la venta; terminar la transacción de la modificación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la modificación espera, sin terminar; al terminar la venta, las dos quedan hechas. Paso 2: la venta espera, sin terminar; al terminar la modificación, las dos quedan hechas. En los dos: CEM001 queda con la cantidad de reposición 30 y stock 9, y sus lotes suman 9 (3 dentro de 60 días y 6 dentro de 90).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>
#### CP-1023 — Modificar un empaquetado dado de baja mientras tanto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1023)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar un empaquetado dado de baja mientras tanto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si otro usuario dio de baja el producto después de leerlo, la modificación se rechace y el producto siga dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (inventario con ventas y descuentos reales), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 excepciones; CO-04; CU-03; D-530, D-531</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: el día en que se ejecuta la prueba. Los módulos de ventas, descuentos, pedidos y proveedores son los reales, sin pedidos ni consultas pendientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, una categoría, una marca, un modelo y un tamaño activos, y la bolsa CEM001 (Bolsa de cemento 25 kg, empaquetado expirable y fraccionable por peso, precio de compra 5000,00, precio de venta 11200,00, umbral 5, reposición 20), con stock 10, y su fraccionado CEM001F (Bolsa de cemento 25 kg - a granel, 448,00 el kg), con 50 kg. La bolsa tiene el descuento por expiración &quot;Vencimiento cemento&quot; (20 %, 10 días de anticipación), con un lote de 4 bolsas que vence dentro de 60 días y uno de 6 que vence dentro de 90.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer CEM001.</td></tr><tr><td>2</td><td>Otro usuario da de baja CEM001 (con su fraccionado).</td></tr><tr><td>3</td><td>Con la bolsa leída en el paso 1, modificarla con el nombre &quot;Bolsa de cemento portland 25 kg&quot;; los demás datos, sin cambios.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 3: se rechaza con el error general No se puede modificar: el producto está dado de baja. CEM001 y CEM001F siguen dados de baja y CEM001 conserva el nombre &quot;Bolsa de cemento 25 kg&quot; y stock 10; la bolsa leída queda como en la base (dada de baja). No se registra una entrada nueva en el historial.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>
#### CP-1024 — La modificación del umbral usa el stock de la base

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1024)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación del umbral usa el stock de la base</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación del umbral guarde el stock de la base, calcule el estado con él, espere a una venta en curso y se rechace si el producto se dio de baja mientras tanto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (inventario con ventas y descuentos reales, caja negra; el paso 3, con dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26; CO-31; D-530, D-531</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: el día en que se ejecuta la prueba. Los módulos de ventas, descuentos, pedidos y proveedores son los reales, sin pedidos ni consultas pendientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, una categoría, una marca, un modelo y un tamaño activos, y la bolsa CEM001 (Bolsa de cemento 25 kg, empaquetado expirable y fraccionable por peso, precio de compra 5000,00, precio de venta 11200,00, umbral 5, reposición 20), con stock 10, y su fraccionado CEM001F (Bolsa de cemento 25 kg - a granel, 448,00 el kg), con 50 kg. La bolsa tiene el descuento por expiración &quot;Vencimiento cemento&quot; (20 %, 10 días de anticipación), con un lote de 4 bolsas que vence dentro de 60 días y uno de 6 que vence dentro de 90.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer CEM001; registrar una venta de 1 bolsa; con la bolsa leída antes de la venta, modificar el umbral a 12.</td></tr><tr><td>2</td><td>En otra ejecución: leer CEM001; otro usuario da de baja CEM001; con la bolsa leída antes de la baja, modificar el umbral a 12.</td></tr><tr><td>3</td><td>En otra ejecución: registrar una venta de 1 bolsa sin terminar su transacción; desde otra conexión, con la bolsa leída antes de la venta, modificar el umbral a 12; terminar la transacción de la venta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: devuelve CEM001 con stock 9, umbral 12 y estado &quot;Stock bajo&quot;; en la base quedan los mismos datos y los lotes suman 9. Paso 2: se rechaza con el error general No se puede modificar: el producto está dado de baja. CEM001 sigue dado de baja, con umbral 5 y stock 10. Paso 3: la modificación del umbral espera, sin terminar; al terminar la venta, CEM001 queda con stock 9, umbral 12 y estado &quot;Stock bajo&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>
#### CP-1025 — La modificación del fraccionado usa el stock de la base

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1025)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación del fraccionado usa el stock de la base</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación del fraccionado guarde su stock de la base, espere a una venta en curso y se rechace si se dio de baja mientras tanto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (inventario con ventas y descuentos reales, caja negra; el paso 3, con dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-05; CO-08; D-530, D-531</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: el día en que se ejecuta la prueba. Los módulos de ventas, descuentos, pedidos y proveedores son los reales, sin pedidos ni consultas pendientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, una categoría, una marca, un modelo y un tamaño activos, y la bolsa CEM001 (Bolsa de cemento 25 kg, empaquetado expirable y fraccionable por peso, precio de compra 5000,00, precio de venta 11200,00, umbral 5, reposición 20), con stock 10, y su fraccionado CEM001F (Bolsa de cemento 25 kg - a granel, 448,00 el kg), con 50 kg. La bolsa tiene el descuento por expiración &quot;Vencimiento cemento&quot; (20 %, 10 días de anticipación), con un lote de 4 bolsas que vence dentro de 60 días y uno de 6 que vence dentro de 90.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer CEM001F; registrar una venta de 5 kg de CEM001F; con el fraccionado leído antes de la venta, modificarlo con el nombre &quot;Cemento suelto&quot;.</td></tr><tr><td>2</td><td>En otra ejecución: leer CEM001F; otro usuario da de baja CEM001 (con su fraccionado); con el fraccionado leído antes de la baja, modificarlo con el nombre &quot;Cemento suelto&quot;.</td></tr><tr><td>3</td><td>En otra ejecución: registrar una venta de 5 kg de CEM001F sin terminar su transacción; desde otra conexión, con el fraccionado leído antes de la venta, modificarlo con el nombre &quot;Cemento suelto&quot;; terminar la transacción de la venta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: CEM001F queda con el nombre &quot;Cemento suelto&quot; y 45 kg. Paso 2: se rechaza con el error general No se puede modificar: el producto está dado de baja. CEM001F sigue dado de baja, con el nombre &quot;Bolsa de cemento 25 kg - a granel&quot; y 50 kg. Paso 3: la modificación espera, sin terminar; al terminar la venta, CEM001F queda con el nombre &quot;Cemento suelto&quot; y 45 kg.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>
#### CP-1026 — La fórmula espera a la venta y a la baja en curso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1026)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La fórmula espera a la venta y a la baja en curso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación de la fórmula bloquee los productos que recalcula: espera a una venta en curso y guarda el stock que dejó, y espera a una baja en curso y saltea el producto dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos, dos conexiones simultáneas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24; CU-23; CO-26; D-65, D-532</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: el día en que se ejecuta la prueba. Los módulos de ventas, descuentos, pedidos y proveedores son los reales, sin pedidos ni consultas pendientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, una categoría, una marca, un modelo y un tamaño activos, y la bolsa CEM001 (Bolsa de cemento 25 kg, empaquetado expirable y fraccionable por peso, precio de compra 5000,00, precio de venta 11200,00, umbral 5, reposición 20), con stock 10, y su fraccionado CEM001F (Bolsa de cemento 25 kg - a granel, 448,00 el kg), con 50 kg. La bolsa tiene el descuento por expiración &quot;Vencimiento cemento&quot; (20 %, 10 días de anticipación), con un lote de 4 bolsas que vence dentro de 60 días y uno de 6 que vence dentro de 90. La venta de 1 bolsa se armó antes.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Registrar la venta sin terminar su transacción; desde otra conexión, modificar la fórmula a IVA 10 y ganancia 40 (factor 1,50); terminar la transacción de la venta.</td></tr><tr><td>2</td><td>En otra ejecución: dar de baja CEM001 sin terminar su transacción; desde otra conexión, modificar la fórmula a IVA 10 y ganancia 40; terminar la transacción de la baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la fórmula espera, sin terminar; al terminar la venta, las dos quedan hechas: CEM001 queda con precio de venta 7500,00 y stock 9, sus lotes suman 9, y CEM001F, con 300,00 el kg y 50 kg. Paso 2: la fórmula espera, sin terminar; al terminar la baja, la fórmula queda modificada y CEM001 y CEM001F siguen dados de baja, con sus precios de venta anteriores (11200,00 y 448,00) y su stock (10 y 50 kg).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>
#### CP-1027 — Modificar desde el admin usa el stock de la base

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1027)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar desde el admin usa el stock de la base</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el admin guarde con las operaciones del modelo: si otro usuario vende el producto justo antes de guardar, se conserva el stock que dejó la venta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin, modelo y base de datos, dos conexiones), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02; CU-05; CU-26; D-530, D-533</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: el día en que se ejecuta la prueba. Los módulos de ventas, descuentos, pedidos y proveedores son los reales, sin pedidos ni consultas pendientes. Hay una sesión iniciada en el admin con un gerente con acceso al admin.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, una categoría, una marca, un modelo y un tamaño activos, y la bolsa CEM001 (Bolsa de cemento 25 kg, empaquetado expirable y fraccionable por peso, precio de compra 5000,00, precio de venta 11200,00, umbral 5, reposición 20), con stock 10, y su fraccionado CEM001F (Bolsa de cemento 25 kg - a granel, 448,00 el kg), con 50 kg. La bolsa tiene el descuento por expiración &quot;Vencimiento cemento&quot; (20 %, 10 días de anticipación), con un lote de 4 bolsas que vence dentro de 60 días y uno de 6 que vence dentro de 90.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar CEM001 desde el admin con el nombre &quot;Bolsa de cemento portland 25 kg&quot; y el umbral 12; justo antes de guardar, otro usuario, con su propia conexión, registra una venta de 1 bolsa.</td></tr><tr><td>2</td><td>Modificar CEM001F desde el admin con el nombre &quot;Cemento suelto&quot;; justo antes de guardar, otro usuario, con su propia conexión, registra una venta de 5 kg de CEM001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: CEM001 queda con el nombre &quot;Bolsa de cemento portland 25 kg&quot;, umbral 12, stock 9 y estado &quot;Stock bajo&quot;, y sus lotes suman 9. Paso 2: CEM001F queda con el nombre &quot;Cemento suelto&quot; y 45 kg.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>
#### CP-1028 — Un producto dado de baja solo se consulta en el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1028)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto dado de baja solo se consulta en el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la página de un producto dado de baja no tenga datos para modificar y que, si otro usuario lo da de baja mientras se lo modifica desde el admin, el cambio se rechace.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin, modelo y base de datos, dos conexiones), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02; CU-03; CU-05; D-531, D-533</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha de referencia: el día en que se ejecuta la prueba. Los módulos de ventas, descuentos, pedidos y proveedores son los reales, sin pedidos ni consultas pendientes. Hay una sesión iniciada en el admin con un gerente con acceso al admin.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen el usuario cajero1, una categoría, una marca, un modelo y un tamaño activos, y la bolsa CEM001 (Bolsa de cemento 25 kg, empaquetado expirable y fraccionable por peso, precio de compra 5000,00, precio de venta 11200,00, umbral 5, reposición 20), con stock 10, y su fraccionado CEM001F (Bolsa de cemento 25 kg - a granel, 448,00 el kg), con 50 kg. La bolsa tiene el descuento por expiración &quot;Vencimiento cemento&quot; (20 %, 10 días de anticipación), con un lote de 4 bolsas que vence dentro de 60 días y uno de 6 que vence dentro de 90.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja CEM001 (con su fraccionado). Pedir el formulario del admin de CEM001 y de CEM001F, y enviar cada uno con el nombre &quot;Otro nombre&quot;.</td></tr><tr><td>2</td><td>En otra ejecución: modificar CEM001 desde el admin con el nombre &quot;Bolsa de cemento portland 25 kg&quot;; justo antes de guardar, otro usuario, con su propia conexión, da de baja CEM001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los dos formularios no tienen datos para modificar y los dos productos conservan su nombre. Paso 2: el cambio se rechaza con la página de error del admin; CEM001 sigue dado de baja, con el nombre &quot;Bolsa de cemento 25 kg&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>
#### CP-1031 — El alta desde el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1031)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta desde el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta de un producto desde el admin siga guardando como antes, sin pasar por las operaciones de modificación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin, modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01; CU-04; D-533</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada en el admin con un gerente con acceso al admin.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). Existen una categoría, una marca, un modelo y un tamaño activos, sin productos.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta desde el admin el empaquetado CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, fraccionable, no expirable, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10, reposición 20).</td></tr><tr><td>2</td><td>Dar de alta desde el admin el fraccionado CLV001F &quot;Clavos sueltos&quot;, con CLV001 como paquete de origen.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: CLV001 queda registrado con esos datos, precio de venta 2240,00 y estado &quot;Stock ideal&quot;. Paso 2: CLV001F queda registrado con el nombre &quot;Clavos sueltos&quot;, CLV001 como origen, precio de venta 22,40 y stock 0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1308 — Las operaciones del modelo con números fuera de rango

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1308)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las operaciones del modelo con números fuera de rango</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las operaciones del modelo rechacen con su mensaje propio cada número que pasa el tope de la base, también uno gigante, sin romperse.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-59; D-700</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 %. Existe el empaquetado TOR001 (precio de compra 1000,00). Datos válidos del alta: los de CP-33.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar TOR001 con el precio de compra 100.000.000,00 y con 9999999999999999999999999999999 (31 cifras).</td></tr><tr><td>2</td><td>Dar de alta con el precio de compra 9999999999999999999999999999999 (31 cifras); con el contenido por paquete 100.000.000,00; con el stock 100.000.000; con el umbral 2.147.483.648; con la reposición 100.001.</td></tr><tr><td>3</td><td>Modificar el umbral de TOR001 a 2.147.483.648, y la fórmula con la ganancia 2.147.483.648.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada operación se rechaza, sin romperse, con el mensaje en su dato: &quot;El precio de compra no puede superar 99.999.999,99.&quot;, &quot;El contenido por paquete no puede superar 99.999.999,99.&quot;, &quot;El stock no puede superar 99.999.999.&quot;, &quot;El umbral mínimo no puede superar 2.147.483.647.&quot;, &quot;La cantidad de reposición no puede superar 100.000.&quot; o &quot;La ganancia no puede superar 2.147.483.647.&quot;. No se registra ni se modifica nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1314 — Atributos de Lote

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1314)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Atributos de Lote</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la estructura del lote según el modelo relacional.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">MR Lote; D-710, D-908</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Inspeccionar los campos de Lote y su relación con Producto.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Lote tiene `producto` (referencia obligatoria a Producto; desde el producto, `lotes`), `cant_unidades` (decimal de 8 dígitos con 2 decimales) y `fecha_expiracion` (fecha), y no tiene ninguna referencia a un descuento. Se ordenan por vencimiento. Borrar físicamente un producto borra sus lotes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1315 — Las operaciones de lotes avisan a descuentos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1315)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las operaciones de lotes avisan a descuentos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica cuándo y con qué datos las operaciones de lotes llaman al punto de contacto con descuentos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria con simuladores</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">DEP-11; D-717</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El punto de contacto `actualizar_descuento_expiracion` de descuentos se simula y registra con qué datos se lo llama. Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), con lotes de 10 unidades (vence en 5 días) y de 20 (vence en 60).</td></tr>
<tr><th rowspan="8" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar en LAT004 los lotes de 10 (vence en 5 días) y de 20 (vence en 40).</td></tr><tr><td>2</td><td>Descontar 5 unidades de los lotes.</td></tr><tr><td>3</td><td>Descontar 2 unidades del lote que vence en 5 días.</td></tr><tr><td>4</td><td>Devolver 1 unidad al lote que vence en 5 días.</td></tr><tr><td>5</td><td>Quitar los lotes vencidos a los 6 días.</td></tr><tr><td>6</td><td>Quitar los lotes vencidos a HOY (no hay vencidos).</td></tr><tr><td>7</td><td>Sin ningún lote en LAT004, descontar 5 unidades (agregado por la mutación del paso 1 de los lotes, aprobado por el autor, 13/11/2026).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 5: se llama una vez en cada uno, con LAT004 y la fecha; en el paso 1, con los lotes de antes de la carga ({en 5 días: 10, en 60 días: 20}); en los pasos 2 a 5, con `None`. Pasos 6 y 7: no se llama (no cambió ningún lote).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1316 — Si falla el aviso a descuentos, la operación de lotes se deshace

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1316)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el aviso a descuentos, la operación de lotes se deshace</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una falla del punto de contacto deshaga la operación entera.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">DEP-11; D-48, D-717</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El punto de contacto `actualizar_descuento_expiracion` falla (&quot;conexión perdida&quot;). Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), con lotes de 10 unidades (vence en 3 días) y de 20 (vence en 60).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar los lotes de 15 (vence en 40 días) y de 15 (vence en 80).</td></tr><tr><td>2</td><td>Descontar 5 unidades de los lotes.</td></tr><tr><td>3</td><td>Devolver 1 unidad al lote que vence en 60 días.</td></tr><tr><td>4</td><td>Quitar los lotes vencidos a los 4 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada paso informa el error. LAT004 sigue con stock 30 y con sus lotes de 10 (vence en 3 días) y de 20 (vence en 60).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1317 — La tarea de los lotes quita los vencidos y lo anuncia

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1317)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La tarea de los lotes quita los vencidos y lo anuncia</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la tarea diaria de inventario con productos con y sin descuento.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; RNF-10; D-162, D-719</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones. Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), con lotes de 10 (vence en 3 días) y de 20 (en 60). Tiene su descuento por expiración "Vencimiento latex" (25 %, 10 días de anticipación). Existe CEM001 "Bolsa de cemento 25 kg" (expirable, stock 12 bolsas), sin descuento, con lotes de 2 bolsas (vence en 3 días) y de 10 (en 60).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar la tarea de los lotes a los 4 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">LAT004 queda con stock 20 y solo el lote de 20; CEM001, con stock 10 y solo el lote de 10. Se anuncian, sin usuario (lo hace el sistema), "Vencimiento de lotes" con el detalle "Latex interior 4 L": 10 unidades vencidas y "Vencimiento de lotes" con el detalle "Bolsa de cemento 25 kg": 2 unidades vencidas. La tarea no anuncia el inicio ni el fin de ningún descuento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1318 — Sin vencidos o dado de baja, la tarea no hace nada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1318)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin vencidos o dado de baja, la tarea no hace nada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la tarea no cambie productos sin lotes vencidos ni productos dados de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-711, D-713, D-719</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones. Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado activo expirable LAT004 "Latex interior 4 L" (por unidades, stock 30, precio de venta 2240,00), con un lote de 30 que vence en 60 días. Existe CEM001 (expirable, stock 12 bolsas), dado de baja, con lotes de 2 bolsas (vence en 3 días) y de 10 (en 60).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar la tarea de los lotes a los 4 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los lotes y el stock de los dos productos no cambian y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1319 — Una falla de la tarea de los lotes no frena a los demás

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1319)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una falla de la tarea de los lotes no frena a los demás</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la falla de un producto se anuncie y no impida procesar los otros.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-719</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Al quitar los lotes vencidos de LAT004, la base de datos falla (&quot;conexión perdida&quot;). Hay un oyente de prueba en el anuncio de operaciones. Fecha de referencia (HOY): 18/10/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los datos de CP-1317.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar la tarea de los lotes a los 4 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">LAT004 queda como estaba (stock 30, sus dos lotes) y se anuncia "Vencimiento de lotes", detalle Latex interior 4 L, éxito no, error "conexión perdida". CEM001 se procesa igual: queda con stock 10, el lote de 10, y se anuncia su vencimiento de 2 unidades.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1320 — La tarea de los lotes está programada a las 00:05

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1320)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La tarea de los lotes está programada a las 00:05</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la programación de las dos tareas diarias.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-719, D-726, D-908</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La configuración del proyecto.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar las tareas revisar_lotes y revisar_descuentos entre las tareas programadas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">revisar_lotes está una sola vez, todos los días a las 00:05; revisar_descuentos, una sola vez, todos los días a las 00:00.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1321 — poblar_inventario carga los lotes de los expirables

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1321)</th></tr>
<tr><th align="left">Título</th><td colspan="2">poblar_inventario carga los lotes de los expirables</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los lotes de los datos de ejemplo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; D-721, D-757</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La base está vacía.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar poblar_inventario.</td></tr><tr><td>2</td><td>Ejecutarlo de nuevo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: cada producto expirable activo con stock tiene lotes, que vencen hoy o después, con cantidad mayor a 0 y sin superar su stock; en uno solo faltan unidades por cargar y en todos los demás no (D-757 del documento del modelo de descuentos); los productos no expirables no tienen lotes. Paso 2: las cantidades de lotes no cambian.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1322 — La migración pasa los lotes al producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1322)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La migración pasa los lotes al producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la migración de los lotes que ya existen en la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-710, D-722</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La base de prueba en la migración anterior al cambio.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">LAT004 (stock 30) tiene su descuento "Vencimiento latex", no dado de baja, con lotes de 10 (vence el 30/11/2026) y de 20 (vence el 30/12/2026). LAT005 (stock 5) tiene solo un descuento dado de baja, con un lote de 5. CEM001 (stock 12) tiene un descuento dado de baja con un lote de 3 bolsas y otro descuento, no dado de baja, con un lote de 12 bolsas (vence el 15/12/2026).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aplicar la migración.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">LAT004 queda con sus lotes de 10 (30/11/2026) y de 20 (30/12/2026); LAT005, sin lotes (5 unidades por cargar); CEM001, solo con el lote de 12 bolsas (15/12/2026). Los descuentos siguen como estaban.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 27. Aplicar un precio de compra desde el gráfico de precios (D-879)

#### CP-1548 — Solo el precio

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1548)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solo el precio</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se aplique el precio de compra.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-40; CO-46; D-879</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El paquete TOR001 a 1.000,00, no fraccionable (fórmula de 2,24).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aplicarle el precio 705,31.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El paquete queda a 705,31, con precio de venta 1.579,89 y el mismo nombre; se devuelve el producto.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1549 — El fraccionado se recalcula

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1549)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El fraccionado se recalcula</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el precio del fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-46; D-879</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El paquete fraccionable CLV001 a 1.000,00, con su fraccionado de 100 unidades a 22,40.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aplicarle el precio 900,00.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El paquete se vende a 2.016,00 y el fraccionado a 20,16, con su mismo nombre.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1550 — Con el nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1550)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Con el nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se apliquen el precio y el nombre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-40; CO-46; D-879</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 y CLV001 (fraccionable), a 1.000,00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aplicarle a CLV001 900,00 con el nombre &quot;Caja de clavos punta paris 2 pulgadas&quot;.</td></tr><tr><td>2</td><td>Aplicarle a TOR001 705,31 con el nombre &quot;Tornillos 6x40 x100&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el paquete con el nombre nuevo; su fraccionado, &quot;Caja de clavos punta paris 2 pulgadas - a granel&quot;, a 20,16. Paso 2: TOR001 con el nombre nuevo, a 705,31.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1551 — Un producto dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1551)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un producto dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se modifique un producto dado de baja mientras tanto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-530; D-879</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">TOR001 leído; después, otro usuario lo da de baja.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aplicarle 705,31 con otro nombre.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se rechaza con &quot;No se puede modificar: el producto está dado de baja.&quot;; el precio y el nombre no cambian.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1552 — Si algo falla, no cambia nada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1552)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si algo falla, no cambia nada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la operación sea una sola transacción.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-879</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">TOR001 y CLV001 (fraccionable, con su fraccionado), a 1.000,00.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con una ganancia de 2.147.483.647 %, aplicarle a TOR001 99.999.999,99 con otro nombre.</td></tr><tr><td>2</td><td>Con la fórmula normal, aplicarle a CLV001 900,00 con un nombre de 95 caracteres (el del fraccionado tendría 106).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos se rechazan; los dos paquetes siguen a 1.000,00 con su nombre, y el fraccionado, con su nombre y a 22,40.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 28. Caja blanca de las operaciones (D-910, D-911)

#### CP-1632 — Fraccionar un producto que otro usuario dio de baja mientras tanto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1632)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fraccionar un producto que otro usuario dio de baja mientras tanto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si otro usuario dio de baja el producto después de que se lo leyó, el fraccionamiento se rechace y el producto siga dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja blanca (camino 7 de fraccionar un producto)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; CO-29; D-910, D-911</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Simuladores: reservas responde &quot;no tiene nada pendiente&quot;; aviso a descuentos simulado (para la baja). Pedidos y consultas, los reales, sin pendientes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe CLV001 (fraccionable, stock 40, umbral 10) con su fraccionado CLV001F (stock 0).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer CLV001 (activo).</td></tr><tr><td>2</td><td>Otro usuario da de baja CLV001.</td></tr><tr><td>3</td><td>Con el CLV001 leído en el paso 1, fraccionar 1 paquete.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 3: se rechaza con &quot;No se puede fraccionar: el producto está dado de baja.&quot;. CLV001 y CLV001F siguen dados de baja, con stock 40 y 0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 29. Los lotes reservados (D-940)

#### CP-1677 — Descontar los lotes salteando lo reservado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1677)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descontar los lotes salteando lo reservado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que al descontar unidades de los lotes se salteen las unidades reservadas de cada lote por las reservas con descuento por expiración, y que una reserva por plazo no ocupe lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de inventario, descuentos, ventas y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-940</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El cliente activo &quot;Benítez, Carlos&quot;. PEG001 &quot;Pegamento&quot; (expirable, por unidades, stock 20) con lotes de 5 unidades que vencen el 13/11/2026, el 14/11/2026, el 20/11/2026 y el 30/11/2026; el descuento por expiración &quot;Vencimiento pegamento&quot; (10 %, 10 días de anticipación) y el plazo &quot;Obra&quot; (10 %, del 01/11 al 30/11), los dos sobre PEG001.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar la reserva pendiente RVA-00000001 de Carlos Benítez (10/11/2026, 09:00) con PEG001: 5 del lote del 13/11 y 1 del 14/11, con Vencimiento pegamento; descontar 4 de los lotes de PEG001.</td></tr><tr><td>2</td><td>Descontar otras 6.</td></tr><tr><td>3</td><td>En otra situación inicial, guardar la reserva pendiente RVA-00000001 con 6 de PEG001 con Obra (sin lote) y descontar 4.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se descuentan 4 del lote del 14/11; quedan 5 (13/11), 1 (14/11), 5 (20/11) y 5 (30/11). Paso 2: se descuentan 5 del lote del 20/11 (se elimina) y 1 del 30/11; quedan 5 (13/11), 1 (14/11) y 4 (30/11). Paso 3: se descuentan 4 del lote del 13/11; quedan 1 (13/11), 5 (14/11), 5 (20/11) y 5 (30/11).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1680 — Descontar con un lote por debajo de lo reservado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1680)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Descontar con un lote por debajo de lo reservado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un lote con menos unidades que las reservadas se saltee al descontar, sin cambiar. (agregado por la mutación 36 de ventas, aprobado por el autor, respuesta 321)</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de inventario, descuentos, ventas y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-940</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de la sección 20 (CP-948 de ventas): el cliente activo &quot;Benítez, Carlos&quot;; LAT004 &quot;Latex interior 4 L&quot; (stock 60) con el descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación) y lotes de 10 unidades que vencen el 12/11/2026, 20 que vencen el 15/11/2026 y 30 que vencen el 30/12/2026; y las reservas pendientes del 10/11/2026 a las 09:00 RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del lote del 15/11) y RVA-00000003 (LAT004 2 del lote del 15/11), entre otras.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar los lotes de LAT004 con 8 unidades en el del 12/11 (8, 20 y 32): el lote queda por debajo de sus 10 unidades reservadas, y las reservas siguen pendientes.</td></tr><tr><td>2</td><td>Descontar 5 de los lotes de LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: se descuentan 5 del lote del 15/11 (queda con 15); el del 12/11 sigue con 8 y el del 30/12, con 32.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 30. Fraccionar con paquetes reservados (D-941)

#### CP-1681 — Fraccionar solo lo no reservado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1681)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fraccionar solo lo no reservado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se puedan fraccionar los paquetes no reservados y que fraccionar más se rechace, sin cambiar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de inventario, ventas y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 paso 5 y excepción 5a; D-941</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026. Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El cliente activo &quot;Benítez, Carlos&quot; y el gerente activo gerente@gama.com. CEM001 &quot;Bolsa de cemento 25 kg&quot; (empaquetado, por peso, fraccionable, 12 bolsas en stock, umbral mínimo 5) con su fraccionado CEM001F; el plazo &quot;Obra&quot; (10 %, del 01/11 al 30/11) sobre CEM001; y la reserva pendiente RVA-00000004 de Carlos Benítez del 10/11/2026 a las 09:00, de 2 bolsas de CEM001 con Obra.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Fraccionar 10 bolsas de CEM001.</td></tr><tr><td>2</td><td>En otra situación inicial, fraccionar 11 bolsas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se fraccionan; CEM001 queda con 2 bolsas (las reservadas) y CEM001F suma 250 kg; RVA-00000004 sigue pendiente. Paso 2: se rechaza con &quot;La cantidad a fraccionar supera el stock disponible.&quot;; CEM001 sigue con 12 y CEM001F sin cambios.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1682 — Fraccionar cancela antes las reservas vencidas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1682)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fraccionar cancela antes las reservas vencidas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al fraccionar, se cancelen antes las reservas vencidas, con sus avisos, y que sus paquetes se puedan fraccionar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelos de inventario, ventas y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; CU-126; D-941</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba en el anuncio de operaciones; los correos quedan guardados en memoria y las tareas en segundo plano se ejecutan al confirmarse la operación.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El cliente activo &quot;Benítez, Carlos&quot; y el gerente activo gerente@gama.com. CEM001 &quot;Bolsa de cemento 25 kg&quot; (empaquetado, por peso, fraccionable, 12 bolsas en stock, umbral mínimo 5) con su fraccionado CEM001F; el plazo &quot;Obra&quot; (10 %, del 01/11 al 30/11) sobre CEM001; y la reserva pendiente RVA-00000004 de Carlos Benítez del 10/11/2026 a las 09:00, de 2 bolsas de CEM001 con Obra.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>El 12/11/2026 a las 09:00, fraccionar las 12 bolsas de CEM001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se fraccionan las 12; RVA-00000004 queda &quot;Anulada&quot;, con el anuncio &quot;Cancelación automática de reserva&quot; (&quot;RVA-00000004 (pasaron 48 horas)&quot;) y su correo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 31. Aumentar el stock de un empaquetado (D-1000)

#### CP-1853 — Aumentar el stock de un empaquetado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1853)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Aumentar el stock de un empaquetado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se sume el stock, se recalcule su estado y, en uno que vence, las unidades queden por cargar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo de inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1000; CU-103 paso 5; paso 3 agregado por la mutación 1 de pedidos, respuesta 544</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente. MAR001 &quot;Martillo carpintero&quot; (stock 5, umbral 10: stock bajo) y PIN001 &quot;Pintura látex interior 4 L&quot; (expirable, stock 0, sin lotes).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aumentar en 20 el stock de MAR001.</td></tr><tr><td>2</td><td>Aumentar en 4 el de PIN001.</td></tr><tr><td>3</td><td>En otra situación inicial, leer MAR001 (stock 5); cambiar su stock a 3 directamente en la base, como una venta hecha mientras tanto; aumentar en 20 desde lo leído.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: MAR001 queda con 25, en stock ideal. Paso 2: PIN001 queda con 4, en stock bajo, con 4 unidades por cargar y sin lotes. Paso 3: MAR001 queda con 23: se suma sobre el stock de la base, no sobre el leído.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1854 — Una cantidad que no es mayor a 0

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1854)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una cantidad que no es mayor a 0</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se aumente con una cantidad que no es mayor a 0.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo de inventario), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1000</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente. MAR001 &quot;Martillo carpintero&quot; (stock 5).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aumentar el stock de MAR001 en 0 y en -3.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos: &quot;La cantidad a aumentar debe ser mayor a 0.&quot;; MAR001 sigue con 5.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 6.2 Clasificación de los casos por sección

| Sección | Casos de prueba |
|---|---|
| 1. Estructura según el modelo relacional | CP-01 a CP-05 |
| 2. Fórmula de cálculo | CP-06 a CP-14, CP-116 |
| 3. Clasificaciones (categoría, marca, modelo, tamaño) | CP-15 a CP-22 |
| 4. Jerarquía de categorías | CP-23 a CP-32 |
| 5. Alta de producto empaquetado | CP-33 a CP-48, CP-114 |
| 6. Estado de stock del empaquetado | CP-49 |
| 7. Alta del producto fraccionado | CP-50 a CP-60, CP-113, CP-119 |
| 8. Modificación del producto empaquetado | CP-61 a CP-65, CP-67, CP-115 |
| 9. Umbral mínimo | CP-68 a CP-69 |
| 10. Fraccionar productos | CP-70 a CP-75, CP-120 a CP-123 |
| 11. Modificación del producto fraccionado | CP-76 a CP-77 |
| 12. Estado de stock del fraccionado | CP-80 |
| 13. Baja de productos | CP-81 a CP-83 |
| 14. Validación al guardar y restricciones de la base de datos | CP-84 a CP-87, CP-591 |
| 15. Baja de productos con dependencias de otros módulos | CP-88 a CP-95 |
| 16. Reposición automática | CP-96 a CP-99, CP-125 |
| 17. Descuento por expiración en el alta (CP-100 a CP-102 y CP-111 pasaron al documento de pantallas, D-218) |  |
| 18. Lotes al cambiar el stock de un expirable | CP-103 a CP-105, CP-126 |
| 19. Integración con otros módulos (omitidas hasta implementarlos; CP-106, CP-107 y CP-112 ya habilitadas) | CP-106 a CP-110, CP-112, CP-124, CP-127 |
| 20. Historial de cambios del producto | CP-537 a CP-550 |
| 21. Fraccionamientos simultáneos con ventas | CP-632 a CP-636 |
| 22. Cobros pendientes de ventas | CP-734 a CP-736 |
| 23. Modificaciones simultáneas con otras operaciones | CP-1020 a CP-1028, CP-1031 |
| 24. Los números fuera de rango | CP-1308 |
| 25. Lotes del producto (pasaron del documento de descuentos con el mismo número, D-723) | CP-312, CP-313, CP-314, CP-315, CP-316, CP-317, CP-809, CP-319, CP-320, CP-321, CP-323, CP-324, CP-325, CP-326, CP-327, CP-328, CP-1318, CP-104, CP-343, CP-344, CP-347, CP-348, CP-493, CP-508, CP-529, CP-629, CP-630, CP-631, CP-738, CP-739, CP-740, CP-805, CP-806, CP-807, CP-808, CP-1314, CP-1315, CP-1316, CP-1321, CP-1322 |
| 26. Tarea diaria de los lotes | CP-525, CP-1317, CP-1318, CP-1319, CP-1320 |
| 27. Aplicar un precio de compra desde el gráfico de precios | CP-1548 a CP-1552 |
| 28. Caja blanca de las operaciones | CP-1632 |
| 29. Los lotes reservados | CP-1677, CP-1680 |
| 30. Fraccionar con paquetes reservados | CP-1681, CP-1682 |
| 31. Aumentar el stock de un empaquetado | CP-1853, CP-1854 |

**Total:** 211 casos de prueba (CP-01 a CP-127, CP-66 y CP-78 eliminados por D-181; CP-537 a CP-550, el historial de cambios; CP-591, las opciones en la base, CP-632 a CP-636, los fraccionamientos simultáneos con ventas, CP-734 a CP-736, los cobros pendientes de ventas, CP-1020 a CP-1028 y CP-1031, las modificaciones simultáneas con otras operaciones; CP-1308, los números fuera de rango; y los lotes del producto: los que pasaron del documento de descuentos y CP-1314 a CP-1322, D-723; y CP-1548 a CP-1552, aplicar un precio de compra desde el gráfico de precios).

---

## 7. Elemento de la documentación → casos

| Elemento | CP |
|---|---|
| CU-01 | CP-33, CP-34, CP-35, CP-37, CP-38, CP-39, CP-40, CP-42, CP-43, CP-44, CP-45, CP-46, CP-47, CP-55, CP-56, CP-57, CP-58, CP-87, CP-98, CP-105, CP-113, CP-114, CP-537, CP-538, CP-547, CP-1031 |
| CU-02 | CP-61, CP-63, CP-65, CP-67, CP-98, CP-105, CP-115, CP-539, CP-540, CP-541, CP-542, CP-547, CP-1020, CP-1021, CP-1022, CP-1023, CP-1027, CP-1028 |
| CU-03 | CP-81, CP-82, CP-88, CP-89, CP-90, CP-91, CP-92, CP-106, CP-107, CP-108, CP-546, CP-548, CP-734, CP-735, CP-736, CP-1023, CP-1028 |
| CU-04 | CP-50, CP-51, CP-52, CP-53, CP-54, CP-59, CP-119, CP-538, CP-1031 |
| CU-05 | CP-64, CP-76, CP-77, CP-542, CP-544, CP-1025, CP-1027, CP-1028 |
| CU-06 | CP-81, CP-83, CP-92, CP-109 |
| CU-07 | CP-15, CP-16, CP-17, CP-19, CP-23, CP-24, CP-25, CP-26, CP-28, CP-30 |
| CU-08 | CP-20, CP-21, CP-22, CP-31 |
| CU-09 | CP-15, CP-16, CP-17, CP-19 |
| CU-10 | CP-20, CP-21, CP-22 |
| CU-11 | CP-15, CP-16, CP-17, CP-19 |
| CU-12 | CP-20, CP-21, CP-22 |
| CU-13 | CP-15, CP-16, CP-17, CP-19 |
| CU-14 | CP-20, CP-21, CP-22 |
| CU-23 | CP-08, CP-09, CP-12, CP-13, CP-34, CP-54, CP-62, CP-116, CP-119, CP-545, CP-1026 |
| CU-24 | CP-06, CP-10, CP-11, CP-12, CP-14, CP-98, CP-116, CP-545, CP-1026 |
| CU-25 | CP-70, CP-72, CP-73, CP-74, CP-75, CP-80, CP-96, CP-105, CP-120, CP-121, CP-122, CP-123, CP-124, CP-344, CP-347, CP-348, CP-493, CP-546, CP-632, CP-633, CP-634, CP-635, CP-636, CP-736, CP-1632, CP-1681, CP-1682 |
| CU-26 | CP-68, CP-69, CP-98, CP-542, CP-543, CP-1024, CP-1027 |
| CU-32 | CP-107 |
| CU-35 | CP-96, CP-110 |
| CU-40 | CP-1548, CP-1550 |
| CU-76 | CP-629, CP-630, CP-632, CP-633, CP-634, CP-635, CP-1020, CP-1022 |
| CU-91 | CP-103, CP-104, CP-105, CP-112, CP-122, CP-124, CP-126, CP-127, CP-312, CP-313, CP-315, CP-316, CP-317, CP-319, CP-320, CP-327, CP-344, CP-347, CP-493, CP-629, CP-630, CP-631, CP-740, CP-805, CP-806, CP-808, CP-809 |
| CU-93 | CP-92, CP-109 |
| CU-103 | CP-112 |
| CU-121 | CP-537, CP-538, CP-539, CP-540, CP-541, CP-542, CP-543, CP-544, CP-545, CP-546, CP-547, CP-548, CP-549, CP-550 |
| CO-02 | CP-33, CP-38, CP-48, CP-49, CP-50, CP-51, CP-52, CP-56, CP-113 |
| CO-04 | CP-61, CP-62, CP-63, CP-65, CP-67, CP-115, CP-1020, CP-1021, CP-1022, CP-1023 |
| CO-05 | CP-88, CP-89 |
| CO-06 | CP-81, CP-82, CP-88, CP-89 |
| CO-08 | CP-76, CP-77, CP-1025 |
| CO-10 | CP-15, CP-17, CP-23, CP-24, CP-25, CP-26, CP-28 |
| CO-11 | CP-21, CP-31 |
| CO-12 | CP-20 |
| CO-14 | CP-15, CP-17 |
| CO-15 | CP-21 |
| CO-16 | CP-20 |
| CO-18 | CP-15, CP-17 |
| CO-19 | CP-21 |
| CO-20 | CP-20 |
| CO-22 | CP-15, CP-17 |
| CO-23 | CP-21 |
| CO-24 | CP-20 |
| CO-25 | CP-06 |
| CO-26 | CP-10, CP-11, CP-1026 |
| CO-27 | CP-10 |
| CO-28 | CP-71 |
| CO-29 | CP-70, CP-72, CP-73, CP-74, CP-75, CP-120, CP-121, CP-122, CP-124, CP-323, CP-327, CP-344, CP-632, CP-633, CP-634, CP-635, CP-636, CP-1632 |
| CO-31 | CP-68, CP-69, CP-1024 |
| CO-46 | CP-1548, CP-1549, CP-1550 |
| CO-104 | CP-312, CP-313, CP-315 |
| CO-105 | CP-312, CP-314 |
| CO-106 | CP-313, CP-314, CP-629, CP-630, CP-631, CP-805 |
| RF-01 | CP-33, CP-34 |
| RF-02 | CP-03, CP-52, CP-54, CP-63, CP-64, CP-119 |
| RF-03 | CP-37, CP-48, CP-49, CP-96, CP-97, CP-98, CP-99, CP-110, CP-125 |
| RF-04 | CP-55, CP-70, CP-71, CP-121 |
| RF-06 | CP-06, CP-08, CP-12, CP-34, CP-62, CP-114, CP-115, CP-116 |
| RNF-05 | CP-104, CP-317, CP-323, CP-324, CP-325, CP-326, CP-328, CP-343, CP-508, CP-525, CP-630, CP-738, CP-1317, CP-1318, CP-1320, CP-1321 |
| RNF-07 | CP-103, CP-104, CP-112, CP-317, CP-327, CP-738 |
| RNF-10 | CP-1317, CP-1319 |
| MR | CP-01, CP-02, CP-03, CP-04, CP-05, CP-16, CP-32, CP-41, CP-42, CP-43, CP-46, CP-60, CP-86, CP-87, CP-114, CP-115, CP-116, CP-313, CP-537, CP-540, CP-591, CP-807, CP-1314 |
| DSD | CP-10, CP-11, CP-38, CP-48, CP-49, CP-50, CP-56, CP-63, CP-68, CP-69, CP-70, CP-71, CP-72, CP-73, CP-74, CP-76, CP-77, CP-88, CP-89, CP-113, CP-120, CP-121, CP-122, CP-124, CP-312, CP-313, CP-315, CP-323, CP-327, CP-344, CP-805 |
| D-01 | CP-02, CP-13, CP-35, CP-46 |
| D-02 | CP-17, CP-26, CP-27, CP-28, CP-29, CP-30, CP-32 |
| D-03 | CP-03, CP-80 |
| D-05 | CP-01 |
| D-06 | CP-01 |
| D-07 | CP-01, CP-53 |
| D-08 | CP-01, CP-33, CP-53 |
| D-09 | CP-07, CP-37 |
| D-10 | CP-01, CP-41, CP-59 |
| D-11 | CP-49, CP-97 |
| D-12 | CP-01, CP-02, CP-53, CP-76, CP-80 |
| D-13 | CP-09 |
| D-14 | CP-04, CP-12, CP-18, CP-20, CP-22 |
| D-16 | CP-17, CP-18, CP-19, CP-28 |
| D-17 | CP-31 |
| D-18 | CP-59 |
| D-19 | CP-13, CP-36, CP-65 |
| D-20 | CP-45, CP-75, CP-320 |
| D-21 | CP-39, CP-58 |
| D-22 | CP-84 |
| D-23 | CP-14, CP-19, CP-32, CP-60, CP-85, CP-86, CP-87, CP-591 |
| D-29 | CP-54, CP-63, CP-119 |
| D-30 | CP-81 |
| D-31 | CP-21, CP-31 |
| D-33 | CP-23, CP-24 |
| D-35 | CP-37 |
| D-37 | CP-11, CP-38, CP-65, CP-67, CP-73, CP-75, CP-77, CP-114, CP-115 |
| D-38 | CP-15, CP-23, CP-24 |
| D-40 | CP-22, CP-81, CP-82, CP-88, CP-89, CP-90, CP-91 |
| D-41 | CP-96, CP-98 |
| D-44 | CP-93 |
| D-46 | CP-13, CP-36 |
| D-48 | CP-93, CP-123, CP-125, CP-126, CP-1316 |
| D-49 | CP-95, CP-121 |
| D-50 | CP-83 |
| D-51 | CP-88, CP-89, CP-92 |
| D-52 | CP-106, CP-107, CP-108, CP-109, CP-110, CP-112, CP-124, CP-127 |
| D-57 | CP-113 |
| D-59 | CP-01, CP-46, CP-114, CP-115, CP-116, CP-1308 |
| D-60 | CP-11, CP-44, CP-47, CP-69 |
| D-61 | CP-65, CP-67, CP-69, CP-77 |
| D-62 | CP-65 |
| D-64 | CP-68 |
| D-65 | CP-116, CP-1026 |
| D-66 | CP-12 |
| D-67 | CP-63 |
| D-68 | CP-09, CP-119 |
| D-69 | CP-72, CP-120 |
| D-70 | CP-96, CP-97, CP-98, CP-99, CP-125, CP-525 |
| D-71 | CP-122, CP-124, CP-323, CP-344 |
| D-72 | CP-122, CP-124, CP-327, CP-344, CP-493 |
| D-74 | CP-105, CP-122, CP-123 |
| D-75 | CP-121 |
| D-76 | CP-105 |
| D-77 | CP-103, CP-104, CP-105, CP-126, CP-127, CP-323, CP-328 |
| D-104 | CP-39, CP-58 |
| D-155 | CP-313, CP-326, CP-328 |
| D-157 | CP-315, CP-319, CP-320, CP-493 |
| D-159 | CP-312 |
| D-160 | CP-313, CP-314, CP-317, CP-629, CP-630, CP-631, CP-805, CP-809 |
| D-161 | CP-323, CP-324, CP-326 |
| D-162 | CP-328, CP-1317 |
| D-169 | CP-109 |
| D-172 | CP-127, CP-343, CP-348 |
| D-173 | CP-124 |
| D-179 | CP-61, CP-64, CP-76, CP-98 |
| D-180 | CP-96, CP-103, CP-104, CP-105, CP-126, CP-127 |
| D-234 | CP-103, CP-104, CP-105, CP-112, CP-126 |
| D-235 | CP-315, CP-316, CP-328, CP-808 |
| D-260 | CP-493 |
| D-278 | CP-525 |
| D-279 | CP-529 |
| D-282 | CP-537, CP-538, CP-539, CP-540, CP-543, CP-544 |
| D-283 | CP-542, CP-546 |
| D-284 | CP-541, CP-545 |
| D-285 | CP-545 |
| D-286 | CP-547 |
| D-287 | CP-548, CP-549 |
| D-288 | CP-550 |
| D-328 | CP-591 |
| D-340 | CP-629, CP-630, CP-631, CP-740 |
| D-341 | CP-632, CP-633, CP-634, CP-635, CP-636 |
| D-349 | CP-108 |
| D-367 | CP-735 |
| D-371 | CP-736, CP-740, CP-1021 |
| D-372 | CP-734 |
| D-374 | CP-734, CP-735, CP-736 |
| D-375 | CP-738, CP-740 |
| D-410 | CP-805, CP-806, CP-807 |
| D-411 | CP-314, CP-805, CP-808, CP-809 |
| D-412 | CP-806 |
| D-530 | CP-1020, CP-1021, CP-1022, CP-1023, CP-1024, CP-1025, CP-1027, CP-1551 |
| D-531 | CP-1023, CP-1024, CP-1025, CP-1028 |
| D-532 | CP-1026 |
| D-533 | CP-1027, CP-1028, CP-1031 |
| D-700 | CP-1308 |
| D-710 | CP-312, CP-313, CP-807, CP-1314, CP-1322 |
| D-711 | CP-312, CP-313, CP-314, CP-315, CP-316, CP-317, CP-319, CP-320, CP-323, CP-324, CP-326, CP-327, CP-328, CP-629, CP-630, CP-631, CP-740, CP-805, CP-806, CP-808, CP-809, CP-1318 |
| D-712 | CP-321 |
| D-713 | CP-104, CP-321, CP-344, CP-508, CP-739, CP-1318 |
| D-714 | CP-325, CP-343, CP-348 |
| D-715 | CP-508, CP-738, CP-739 |
| D-716 | CP-103, CP-104, CP-105, CP-120, CP-122, CP-124, CP-127, CP-343, CP-344, CP-347, CP-348, CP-493 |
| D-717 | CP-123, CP-124, CP-125, CP-126, CP-313, CP-326, CP-328, CP-738, CP-1315, CP-1316 |
| D-719 | CP-525, CP-1317, CP-1318, CP-1319, CP-1320 |
| D-720 | CP-529 |
| D-721 | CP-1321 |
| D-722 | CP-1322 |
| D-726 | CP-1320 |
| D-757 | CP-1321 |
| D-879 | CP-1548, CP-1549, CP-1550, CP-1551, CP-1552 |
| D-898 | CP-107 |
| D-908 | CP-01, CP-02, CP-03, CP-04, CP-05, CP-09, CP-12, CP-104, CP-344, CP-508, CP-1314, CP-1320 |
| D-910 | CP-1632; CP-1631, CP-1634, CP-1635 (en PRUEBAS_inventario_pantallas.md) |
| D-911 | CP-1632 |
| D-940 | CP-1677, CP-1680; CP-1675 (en PRUEBAS_ventas_modelos.md) |
| D-941 | CP-1681, CP-1682; CP-1683, CP-1684, CP-1685 (en PRUEBAS_inventario_pantallas.md) |
| D-1000 | CP-1853, CP-1854; CP-1843, CP-1845 (en PRUEBAS_pedidos_modelos.md) |

---

## 8. Cambios a realizar en la documentación del proyecto

Para que la documentación coincida con lo que se implementa. Solo se listan los cambios **pendientes**: la lista se revisó el 14/10/2026 contra la versión corregida del TF (PDF de 309 páginas) y del modelo relacional (`docs/modelo_relacional.dbml`, 13/10/2026), y se quitaron los que ya están hechos. Las páginas corresponden a esa versión del PDF.

### 8.1 Modelo relacional (dbdiagram.io — TF §8.2)

| Tabla | Cambio | Decisión |
|---|---|---|
| `Categoria` | Nota en el índice `nombre_unico_por_padre`: la unicidad es solo entre registros activos y sin distinguir mayúsculas; además, las categorías raíz no repiten nombre entre sí. | D-02, D-16 |
| `Marca`, `Modelo`, `Tamano` | Nota en el `unique` de `nombre` (hoy `nombre_unico`): solo entre registros activos y sin distinguir mayúsculas. | D-16 |
| `formula_calculo` | Valores por defecto: `iva` 21 y `ganancia` 103. | D-09 |
| `Producto`, `ProductoEmpaquetado` | Valores por defecto: `es_expirable` false, `estado_stock` 'Sin stock' y `es_fraccionable` false (`cant_paquete` no tiene). | D-704 |
| `Categoria`, `Marca`, `Modelo`, `Tamano` | (Opcional) Valor por defecto `false` en `baja`, como ya tiene `Producto`. | D-07, D-14 |
| (Opcional) Todas | Aclarar que las PK/FK se implementan con el estilo de Django (id entero; relaciones como `categoria` en lugar de `id_categoria`). | D-04, D-06 |
| `HistorialProducto` | La columna `cant_reposición` lleva tilde: debe ser `cant_reposicion`, como en `ProductoEmpaquetado`. | D-282 |

### 8.2 Modelo de dominio (TF §6.7)

Sin cambios pendientes.

### 8.3 Requisitos (TF §7.1.1)

| Requisito | Cambio | Decisión |
|---|---|---|
| RF-01 (p. 214-215) | Aclarar que la cantidad en stock del empaquetado es siempre un número entero, aunque se mida por peso. | D-20 |
| RF-01 (p. 214-215) | El código del fraccionado solo se carga si el producto es fraccionable; si no, el alta se rechaza. El nombre del producto se ingresa con hasta 89 caracteres. Si el precio de venta calculado supera el máximo (`number(12,2)`), el alta se rechaza. | D-57, D-58, D-59 |
| RF-02 (p. 215) | Aclarar que el stock del fraccionado es entero si se mide por unidades, o con hasta 2 decimales si se mide por peso. | D-20 |
| RF-03 (p. 216) | "sin stock, **bajo stock** y stock ideal" → "sin stock, **stock bajo** y stock ideal", como en CU-20. | CU-20 |
| RF-03 (p. 216) | Agregar: si falla el inicio de la reposición automática, la operación que la disparó no se deshace; las notificaciones sobre la reposición las maneja proveedores. | D-70 |
| RF-06 (p. 217-218) | "se redondea **hacia arriba** (redondeo comercial)" puede leerse como "siempre hacia arriba". Debe decir que se redondea a dos decimales y que la mitad sube (2,241 → 2,24; 2,245 → 2,25). | D-68 |
| RNF-07 | Agregar que las unidades de un producto expirable con descuento por expiración siempre están cargadas en lotes: los aumentos de stock piden la carga y las disminuciones descuentan de los lotes, desde el que vence primero. | D-77 |
| RF-06 (p. 217-218) | La condición "recalcular el precio de venta de todos los productos [...] sin excepción" debe exceptuar a los productos dados de baja, y aclarar que, si con la fórmula nueva el precio de venta de algún producto superara el máximo, la fórmula no se aplica. | D-65, D-66 |
| RNF-13 | La condición de verificación dice "comparación de precios y actualización de los productos modificados": debe decir que se actualizan los precios del catálogo cargado anteriormente, no los de los productos del sistema (respuesta del autor, 25/10/2026). Aclarar también la descripción ("comparar los precios del catálogo con los ya existentes"). | — |

### 8.4 Casos de uso extendidos (TF §6.6.2)

| CU | Paso / sección | Cambio | Decisión |
|---|---|---|---|
| CU-01 (p. 57-58) | Pasos 2 y 6 | Indicar los valores por defecto de los datos opcionales: stock 0, precio de compra 0 (y precio de venta 0), umbral 30 y reposición 50. | D-01, D-09, D-35 |
| CU-01 (p. 57-58) | Paso 2 y excepción 6 | El nombre admite hasta 100 caracteres y se ingresa con hasta 89. Agregar a la excepción: se cargó un código de fraccionado en un producto no fraccionable; el precio de venta calculado supera el máximo permitido. | D-10, D-57, D-58, D-59 |
| CU-01 (p. 57-58) | Paso 6 y excepción 6 | El código identificador (del producto y del fraccionado) es una cadena de letras mayúsculas y dígitos, sin espacios; lo que el usuario escribe en minúsculas se convierte a mayúsculas. | D-104 |
| CU-07 (p. 62-63) | Paso 5 y excepción 5 | "No exista otra categoría activa con el mismo nombre" aplica solo entre categorías **raíz**: una subcategoría puede llamarse igual que una raíz distinta de su padre. La comparación no distingue mayúsculas. | D-02, D-16 |
| CU-08 (p. 63-64) | Paso 4 y excepción 4 | Solo impiden la baja los productos **activos** y las subcategorías **activas**. | D-14, D-17 |
| CU-09, CU-11, CU-13 (p. 64-68) | Paso 5 | "Otra marca / otro modelo / otro tamaño **activo** con el mismo nombre", sin distinguir mayúsculas. | D-16 |
| CU-10, CU-12, CU-14 (p. 65-69) | Paso 4 y excepción 4 | Solo impiden la baja los productos **activos**. En CU-12 y CU-14 (paso 5), agregar "de forma lógica", como en CU-10. | D-14 |
| CU-08, CU-10, CU-12, CU-14 | Excepciones | Dar de baja una clasificación ya dada de baja se rechaza. | D-49 |
| CU-03 / CU-06 (p. 59-62) | Excepciones | Dar de baja un producto ya dado de baja se rechaza. | D-49 |
| CU-20 (p. 73-74) | Paso 4 | Los fraccionados solo están en "Sin stock" o "Stock ideal". | D-12 |
| CU-23 (p. 75-76) | Paso 4 | Misma aclaración del redondeo que en RF-06 (la mitad sube). | D-68 |
| CU-23 (p. 75-76) | Paso 3 y excepciones | Se omiten los productos dados de baja. Si con la fórmula nueva el precio de venta de algún producto superara el máximo, la fórmula no se aplica. | D-65, D-66 |
| CU-25 (p. 77-78) | Paso 7 | "(“Stock ideal” o “Sin stock”)" vale solo para el fraccionado; el empaquetado puede quedar también en "Stock bajo". | D-12 |
| CU-25 (p. 77-78) | Secuencia alternativa 6 | Quitar "y el usuario confirme": la reposición se inicia automáticamente, sin confirmación. | D-41, D-70 |
| CU-25 (p. 77-78) | Secuencia alternativa 8 | "tenga un **producto** por expiración asociado" → "tenga un **descuento** por expiración asociado". Indicar que CU-91 se inicia con la propuesta de lotes. | Decisión del autor (14/10/2026) |
| CU-25 (p. 77-78) | Excepciones | Si falla el aviso al módulo de descuentos, el fraccionamiento no se completa. Si falla el inicio de la reposición, el fraccionamiento no se deshace. | D-48, D-70 |
| CU-03, CU-91 | Excepciones | Si un módulo involucrado falla, la operación no se completa y no queda nada modificado. | D-44, D-48 |
| CU-01 | Postcondición y excepciones | Si el producto es expirable, una vez registrado se solicita el alta de su descuento por expiración (CU-90), primero del empaquetado y después de su fraccionado. Si esa solicitud falla, o el usuario la cancela, el producto queda registrado sin descuento. | D-216, D-217 |
| CU-91 (p. 132-133) | Secuencia alternativa 1 | Aclarar que la carga de lotes es obligatoria: "cancelar" la propuesta significa cargar los lotes a mano. Si el usuario abandona la pantalla, la propuesta se pierde y las unidades quedan pendientes de asignar para cargarlas a mano. | Decisión del autor (14/10/2026) |
| CU-91 (p. 132-133) | Precondición | Cuando un proceso del sistema cambia el stock de un producto expirable con descuento por expiración: un aumento inicia la carga de lotes (CU-91) y una disminución descuenta esa cantidad de sus lotes, desde el que vence primero. Si el aviso falla, el cambio de stock no se completa. | D-77, D-180 |
| CU-02 (p. 58-59) | Paso 2 y excepciones | Quitar la cantidad en stock de los datos que se pueden modificar: el stock solo cambia por procesos del sistema (fraccionar, ventas, pedidos, lotes vencidos). | D-179 |
| CU-05 (p. 61) | Paso 2 y excepciones | Quitar el stock de los datos que se pueden modificar del fraccionado: solo se modifica el nombre. | D-179 |
| CU-121 | Paso 1 | "el alta producto" → "el alta de un producto". | — |
| CU-121 | Paso 2 | Falta cerrar el paréntesis de la lista de atributos del empaquetado. | — |
| CU-120, CU-121 | Requisitos asociados | Están vacíos; en CU-120, además, el texto de la precondición quedó corrido a esa fila. | — |
| CU-25 | Excepciones | Agregar: si el producto se dio de baja mientras se fraccionaba, se rechaza con &quot;No se puede fraccionar: el producto está dado de baja.&quot; y no se cambia nada. | D-911 |

### 8.5 Contratos (TF §6.9)

| Contrato | Cambio | Decisión |
|---|---|---|
| CO-02 (p. 186) | Postcondiciones: el `estado_stock` de pe se calcula; el de pf queda en "Sin stock". Precondiciones: `umbral_minimo` y `cant_reposicion` son opcionales (toman sus valores por defecto) y `cod_fraccionable` solo se completa si `es_fraccionable = true`. | D-09, D-12, D-57 |
| CO-04 (p. 187) | `modificarProductoEmpaquetado(nombre, marca, modelo, categoria, tamaño, precio_compra, cant_reposicion)`: quitar `cant_stock` de la firma, de las precondiciones y de las postcondiciones. | D-179 |
| CO-08 | `modificarProductoFraccionado(nombre)`: quitar `cant_stock` de la firma, de las precondiciones y de las postcondiciones. | D-179 |
| CO-06 (p. 187) | Precondiciones: agregar que ni el producto ni su fraccionado participan de una reserva pendiente (el DSD de CO-05 ya lo controla). | D-51 |
| CO-10 (p. 188) | "No existe una instancia de Categoria activa con el mismo nombre" → solo entre categorías raíz y sin distinguir mayúsculas. "ninguna subcategoría ya existente" → "ninguna subcategoría **activa**". Postcondición: `baja` inicializada en false. | D-02, D-07, D-16 |
| CO-14, CO-18, CO-22 (p. 189-191) | La comparación del nombre no distingue mayúsculas. | D-16 |
| CO-46 (p. 206) | `aplicarPrecioCompra(precio_compra)` recibe también el nombre (opcional): con él, cambia el nombre del paquete y el de su fraccionado (&quot;&lt;nombre&gt; - a granel&quot;). | D-879 |
| CO-103 (p. 207) | La postcondición dice que se crean los lotes de forma automática. Según lo acordado (y el DSD de CO-103), en CO-103 los lotes solo se **presentan precargados**; se crean al confirmar (CO-106). | Decisión del autor (14/10/2026) |

### 8.6 Diagramas de secuencia del sistema (TF §6.8)

| DSS | Cambio | Decisión |
|---|---|---|
| CU-25 (p. 162) | La respuesta de `fraccionarProducto(cantidad_a_fraccionar)` incluye `propuestaLotes` (cuando corresponde), como en el DSD de CO-29. | Decisión del autor (14/10/2026) |
| CU-91 (p. 180) | Mostrar el inicio automático después de un fraccionamiento y que la respuesta de `solicitarModificarLotes` incluye `propuestaLotes` (si corresponde). | Decisión del autor (14/10/2026) |
| CU-02 y CU-05 (p. 156-157) | Quitar `cant_stock` de los datos de `modificarProductoEmpaquetado` y `modificarProductoFraccionado`. | D-179 |
| CU-91 (p. 180) / DSD CO-106 | El mensaje se llama `confirmarCargaLotes()` y el contrato `confirmarCargarLotes()`: unificar el nombre. | — |

### 8.7 Diagramas de secuencia de diseño (TF §8.1)

| DSD | Cambio | Decisión |
|---|---|---|
| CO-02 (p. 239) | La guarda "todos excepto precio_compra y cant_stock" debe excluir también `umbral_minimo` y `cant_reposicion`, que toman valores por defecto. Agregar las alternativas de error: código de fraccionado en un producto no fraccionable y precio de venta que supera el máximo. | D-09, D-57, D-59 |
| CO-04 y CO-08 | Quitar `cant_stock` de los mensajes y de las asignaciones a `:ProductoEmpaquetado` y `:ProductoFraccionado`. | D-179 |
| CO-104 (p. 290) | `disminuirUnidadesTotales(cant_unidades)` se envía a `:Producto`: si se refiere a su stock, es un error (agregar un lote no cambia el stock del producto); si es el contador de unidades sin asignar, no corresponde a `:Producto`. Además, la guarda "cant_unidades no es un número entero" debe admitir hasta 2 decimales en un fraccionado medido por peso (CU-91 paso 4). | CU-91 |

---

## 9. Análisis de caja blanca (D-910)

Hecho el 16/11/2026, con la cobertura de cada prueba de inventario (`--cov-branch --cov-context=test`). En cada operación, las decisiones van en el orden en que se recorren, desde la vista hasta el modelo. Los **caminos independientes** son el camino exitoso más uno por cada decisión con el otro resultado (V(G) = decisiones + 1, contando cada decisión una vez). La columna &quot;Lo recorre&quot; nombra los casos que pasan por cada resultado.

### 9.1 Fraccionar un producto

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Tiene el permiso de fraccionar? | CP-252 |
| 2 | ¿El producto existe y está activo? | CP-254 |
| 3 | ¿Es un fraccionado o un empaquetado no fraccionable? | CP-255 |
| 4 | ¿Tiene paquetes en stock? | CP-256 |
| 5 | ¿El formulario acepta la cantidad? | CP-266 |
| 6 | ¿Se mide por peso? (el detalle en kg) | CP-261 |
| 7 | Modelo: ¿el producto está dado de baja? | CP-121; **CP-1632** (dado de baja mientras tanto, D-911; CP-1633 se eliminó, D-1043) |
| 8 | Modelo: ¿la cantidad es entera y al menos 1, y no supera el stock de la base? | CP-121, CP-634; **CP-1631** (el rechazo del modelo, en la pantalla) |
| 9 | Modelo: ¿es expirable? (descuenta los lotes y arma la propuesta) | CP-120, CP-122 |
| 10 | Lotes: ¿hay lotes? ¿Un lote alcanza o se descuenta entero? | CP-122, CP-344, CP-347, CP-494 |
| 11 | Modelo: ¿el paquete queda por debajo del umbral? (la reposición) | CP-96, CP-97, CP-262 |
| 12 | Vista: ¿el modelo rechazó el fraccionamiento? (el error, en su campo) | **CP-1631** |
| 13 | Vista: ¿falla de forma inesperada? | CP-267 |
| 14 | ¿Se fraccionó un paquete o varios? (el mensaje) | CP-260 |
| 15 | ¿Hay propuesta de lotes (expirable)? | CP-490, CP-491 |
| 16 | ¿Falla el pedido de la carga de lotes? | CP-492 |
| 17 | ¿Descuentos devuelve la ventana de la carga? | CP-490, CP-491 |

17 decisiones: **18 caminos independientes**. Sin recorrer antes del análisis: el 7 con el producto dado de baja mientras tanto (el defecto de D-911) y el 12 (la pantalla nunca recibía un rechazo del modelo). Casos nuevos: **CP-1631, CP-1632 y CP-1633**. Ramas defensivas: la cantidad a sumar menor o igual a 0 al aumentar el stock del fraccionado (siempre llega mayor) y un error al guardar dentro de `descontar_stock` y de `aumentar_stock` (la cantidad ya está controlada).

### 9.2 Dar de alta un empaquetado

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Tiene el permiso de alta? | CP-184 |
| 2 | ¿El formulario acepta los datos al confirmar? (contenido entero por unidades, código del fraccionado, precio de venta máximo) | CP-192, CP-196; **CP-1635** (el precio de venta máximo) |
| 3 | Modelo: ¿código de fraccionado en un producto no fraccionable? | CP-113 |
| 4 | Vista: ¿el modelo rechazó el alta? (los errores, en su campo) | **CP-1634** |
| 5 | Vista: ¿falla de forma inesperada? | CP-197 |
| 6 | ¿Es fraccionable? (crea su fraccionado; su código repetido) | CP-57, CP-189, CP-195 |
| 7 | ¿Se registró un producto o dos? (el mensaje) | CP-188, CP-189 |
| 8 | ¿Es expirable? | CP-100, CP-188 |
| 9 | ¿Falla el pedido del descuento? | CP-102 |
| 10 | ¿Tiene stock? (solo entonces, la carga de los lotes) | CP-100, CP-1336 |
| 11 | ¿Puede cargar los lotes? | CP-1333 |
| 12 | ¿Falla el pedido de la carga? | CP-1335 |
| 13 | ¿Hay una carga o una ventana del descuento a la que seguir, o se recarga? | CP-100, CP-101, CP-1334 |

13 decisiones: **14 caminos independientes**. Sin recorrer antes del análisis: el 4 (en CP-196 el formulario detecta el código repetido antes que el modelo) y el del precio de venta máximo en el formulario del alta (solo estaba probado en el modelo, CP-114). Casos nuevos: **CP-1634 y CP-1635**. Rama defensiva: un precio de compra vacío al guardar (el alta ya lo pasa a 0).

### 9.3 Modificar la fórmula y recalcular los precios

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Tiene el permiso de modificar la fórmula? | CP-236 |
| 2 | ¿Los parámetros son válidos? | CP-243, CP-245 |
| 3 | ¿La contraseña es correcta? | CP-241, CP-242 |
| 4 | Modelo: ¿IVA y ganancia enteros y en su rango? | CP-11, CP-1308 |
| 5 | Recálculo: ¿hay productos activos con precio de compra? (ninguno, uno, varios; omite precio 0 y dados de baja) | CP-10, CP-12, CP-13 |
| 6 | ¿El precio de venta de algún producto superaría el máximo? | CP-116, CP-246 |
| 7 | ¿El paquete tiene fraccionado? (se le propaga el precio) | CP-12 |
| 8 | ¿Cambió el precio? (la entrada del historial) | CP-545 |
| 9 | Vista: ¿falla de forma inesperada? | CP-247 |

9 decisiones: **10 caminos independientes, todos recorridos**. Sin casos nuevos.

### 9.4 Dar de baja un producto

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Tiene el permiso de dar de baja? | CP-272 |
| 2 | ¿El producto existe y está activo? | CP-273 |
| 3 | ¿Es un fraccionado? | CP-274 |
| 4 | Modelo: ¿ya está dado de baja? | Sin caso (CP-94 se eliminó, D-1043) |
| 5 | ¿Está en un pedido pendiente? | CP-88, CP-279 |
| 6 | ¿Está en una consulta de disponibilidad pendiente? | CP-89, CP-107 |
| 7 | ¿El paquete o su fraccionado están en una reserva pendiente? | CP-90, CP-91, CP-108 |
| 8 | ¿El paquete o su fraccionado están en un cobro pendiente? | CP-734, CP-735 |
| 9 | ¿Falla un módulo consultado o el aviso a descuentos? | CP-93, CP-280 |
| 10 | ¿Tiene fraccionado? (se da de baja con él) | CP-81, CP-82, CP-278 |
| 11 | Vista: ¿apareció un pendiente al confirmar? | CP-279 |

11 decisiones: **12 caminos independientes, todos recorridos**. Sin casos nuevos.

### 9.5 Cargar los lotes

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Tiene el permiso de cargar lotes? | CP-452 |
| 2 | ¿El producto existe y es expirable? | CP-453 |
| 3 | ¿La lista de la ventana está en la sesión? | CP-466 |
| 4 | ¿El formulario acepta el total? | CP-464 |
| 5 | Modelo: ¿expirable y no dado de baja? | CP-321 |
| 6 | ¿Cada lote es válido? (cantidad mayor a 0 y entera salvo por peso, fecha no anterior a hoy) | CP-315, CP-319, CP-320, CP-808, CP-809 |
| 7 | ¿Hay dos lotes con la misma fecha? | CP-806 |
| 8 | ¿Los lotes suman el stock? | CP-317, CP-464 |
| 9 | Cada lote: ¿nuevo, igual, con otra cantidad o quitado? | CP-314, CP-463, CP-485, CP-805 |
| 10 | ¿Falla el aviso a descuentos? | CP-1316 |
| 11 | Vista: ¿falla de forma inesperada? | CP-465, CP-489 |
| 12 | ¿Hay una ventana siguiente? | CP-100, CP-1331 |

12 decisiones: **13 caminos independientes, todos recorridos**. Sin casos nuevos.
