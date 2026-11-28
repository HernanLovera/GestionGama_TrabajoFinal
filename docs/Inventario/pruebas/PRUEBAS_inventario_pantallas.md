# Pruebas — Pantallas del módulo de Inventario

| | |
|---|---|
| **Módulo** | Gestión de inventario (formularios, vistas y plantillas) |
| **Alcance de esta versión** | Paso 1: clasificaciones (CU-07 a CU-14), más el anuncio de operaciones (RNF-10) y el punto de contacto de permisos (DEP-08) que usan. Paso 2: lista del inventario (RF-05, CU-15 a CU-22). Corrección del 07/11/2026: lo enviado se controla con formularios (D-418 a D-421, sección 23). El recorrido completo de cada caso de uso (D-947). El rendimiento de la modificación de la fórmula con 1000 productos (D-1296, RNF-12). El rendimiento del alta (D-1297, en PRUEBAS_general.md; RNF-12). |
| **Código de pruebas** | `apps/inventario/tests/test_vistas_clasificaciones.py`, `apps/inventario/tests/test_vistas_inventario.py`, `apps/comun/tests/test_operaciones.py`, `apps/usuarios/tests/test_servicios.py`; el historial de un producto (CU-120, sección 21), `apps/inventario/tests/test_vistas_historial.py`; el recorrido completo de CU-01, CU-04 y CU-25 (D-947), en `test_vistas_alta_producto.py` y `test_vistas_fraccionar.py`, sección 29 |
| **Documento del modelo** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) (CP-01 a CP-127, D-01 a D-78) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos continúan la numeración del documento del modelo (CP-128 en adelante) y las decisiones también (D-79 en adelante). El estado se completa después de ejecutar la prueba.

---

## 1. Estrategia

- **Qué se prueba.** Las pantallas: que cada operación del sistema (DSS) reciba los datos, ejecute la operación del modelo, muestre el resultado o el error en el campo que corresponde, y anuncie su resultado. Las reglas de negocio ya las verifica el documento del modelo y no se repiten acá: solo se comprueba que la pantalla las haga llegar al usuario.
- **Cómo.** Pruebas de integración con el cliente de pruebas de Django: cada caso pide la pantalla como lo haría el navegador, así que ejercita juntos la vista, el formulario, la plantilla y el modelo. El anuncio de operaciones y los permisos tienen además pruebas unitarias propias.
- **Simulaciones (D-43: solo en las fronteras).**
  - Permisos: el punto de contacto `tiene_permiso` (DEP-08), donde lo usan las vistas.
  - Notificaciones: el módulo todavía no existe; se anota un oyente de prueba en el anuncio de operaciones.
  - Base de datos: para simular una falla inesperada, el guardado lanza un error de base de datos.
- **Qué se observa.** Lo que ve el usuario (la página que devuelve cada pedido), lo que queda en la base y lo que se anuncia. Del código existente solo se toman los nombres de las URL que ya existen (`gestionar_clasificaciones`, `crear_clasificacion`) y los datos `form` e `items` (D-89).
- **Datos alterados (sección 23).** Los casos nuevos envían lo que la pantalla nunca enviaría (valores con espacios o ceros de más, datos que el formulario no tiene, valores imposibles o con un carácter nulo), como lo haría un pedido armado a mano. Lo que las pantallas ya hacían lo siguen verificando los casos de las secciones anteriores.
- **Sesión.** Las pruebas inician sesión directamente (sin pasar por la pantalla de inicio de sesión, que es de otro módulo); el usuario de prueba no tiene contraseña.

---

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-79 | **Anuncio de operaciones (RNF-10).** Cada operación del sistema se ejecuta con `ejecutar_operacion` (`apps/comun/operaciones.py`), que anuncia su resultado en la señal `operacion_realizada`: usuario, operación, detalle, éxito y error. Los datos inválidos no se anuncian (el CU informa el error y vuelve a pedir los datos). Una falla inesperada se registra en el log y se anuncia como no realizada. Ningún módulo depende del de notificaciones: este, cuando exista, escucha la señal y decide a quién notificar. Si quien escucha falla, la operación no se deshace. |
| D-80 | **Permisos (RF-20, RF-21).** Las vistas consultan `tiene_permiso(usuario, permiso)` (DEP-08, `apps/usuarios/servicios.py`), un permiso por operación del sistema (por ejemplo, `inventario.alta_marca`). Hasta que exista el módulo de roles, la respuesta es provisoria y sigue los actores de cada CU. |
| D-81 | **Baja por id.** La baja de clasificaciones identifica la clasificación por su id, no por su nombre: dos subcategorías de padres distintos pueden llamarse igual (CP-29). Corrección pendiente en el TF (sección 6). |
| D-82 | **Categoría principal dada de baja o inexistente.** Solo se ofrecen las categorías activas; si se envía una dada de baja o inexistente (por ejemplo, desde una pantalla desactualizada), el alta se rechaza como "la categoría no existe", con error en la categoría principal. |
| D-83 | **Textos de error.** No tienen que coincidir con los del DSD: alcanza con que el error sea el correcto y esté en el campo correcto. |
| D-84 | **Interfaz.** Se mantiene la interfaz actual (por ahora; se cambiará si hace falta): cada clasificación se gestiona en un modal con su lista, un campo con el botón "+" para el alta y un tacho de basura en cada fila para la baja. En las categorías, el alta tiene además un campo para elegir la categoría padre. |
| D-85 | **Permisos en pantalla.** Ver la lista solo requiere la sesión iniciada. El botón "+" y el tacho se muestran siempre; si el usuario no tiene el permiso de la operación, al usarlos aparece en el modal un mensaje de que no tiene acceso (no una página de error: HTMX no muestra las respuestas de error). |
| D-86 | **Baja en dos pedidos.** El tacho solicita la baja (`solicitar_baja_clasificacion`): el sistema verifica que nada la use y muestra la ventana "¿Está seguro…?" o lo que lo impide, sin modificar nada. Confirmar en esa ventana (`confirmar_baja_clasificacion`) envía el id de la clasificación, vuelve a verificar y la da de baja (baja lógica). Son dos URL, como las demás operaciones con confirmación del módulo. |
| D-87 | **Clasificación inexistente o dada de baja.** Al solicitar o confirmar su baja, se informa en el modal que no existe y se vuelve a la lista. |
| D-88 | **Falla inesperada.** Además de anunciarla (D-79), el modal informa que no se pudo realizar la operación y la lista queda como estaba. |
| D-89 | **Cómo se verifica.** Las pruebas usan los dos datos que la pantalla ya entrega a la plantilla en el código actual: el formulario (`form`), para saber en qué campo está cada error, y la lista de clasificaciones que muestra (`items`), para saber cuáles muestra, con su atributo `baja` (todas deben estar activas). El resto se verifica sobre la página que recibe el usuario. Los mensajes se reconocen por una frase clave: "éxito", "no tiene acceso", "no existe", "no se pudo". |
| D-90 | **Permiso para ver el inventario.** `inventario.ver_inventario` (respuesta provisoria: gerente y empleado, los actores de CU-15 a CU-22). Sin él, el botón de Inventario no aparece en el menú lateral y, si se pide la pantalla igual (por ejemplo, escribiendo la dirección), se muestra que no tiene acceso, dentro de la estructura normal del sistema. Los permisos son propios del sistema (como los de alta y baja), no los de Django. |
| D-91 | **Las consultas no se anuncian**: filtrar o buscar no es una operación que se notifique. |
| D-92 | **Lista.** Solo productos activos, de los dos tipos. Cada fila: nombre, código, tipo, marca, modelo, categoría, tamaño, precio de venta, stock (con el estado de stock indicado en esa celda) y acciones. Al hacer clic se despliega la información adicional, que en el empaquetado incluye la cantidad de reposición. |
| D-93 | **Paginación**: 15 productos por página; el total de resultados (de todas las páginas) se muestra al pie, junto a las páginas. |
| D-94 | **Orden** por nombre, como define el modelo; las pruebas no lo verifican. |
| D-95 | **Búsqueda**: una sola barra con un selector "nombre" o "código"; devuelve los que contienen el texto, sin distinguir mayúsculas, a medida que se escribe (sin botón "Buscar", que se quita). Las pruebas verifican lo que devuelve el servidor para el texto ingresado. |
| D-96 | **Categoría en cascada**: tres desplegables (`categoria` con las categorías raíz, `subcategoria` y `subcategoria_2`), los de subcategoría encogidos hasta que se elige el nivel anterior y tiene subcategorías. Se filtra por el más específico elegido, incluyendo todas sus subcategorías. Las opciones se entregan como `subcategorias` y `subcategorias_2`, y al filtrar la respuesta incluye los desplegables actualizados. |
| D-97 | **Opciones activas**: los filtros ofrecen solo clasificaciones activas; los filtros por marca, modelo, categoría y tamaño alcanzan a los fraccionados (heredan esos datos de su paquete). |
| D-98 | **Parámetros** con los valores actuales del modelo: `tipo` = "Empaquetado" o "Fraccionado"; `estado` = "Sin stock", "Stock bajo" o "Stock ideal"; marca, modelo, tamaño y categorías por su id; `campo` = "nombre" o "codigo". Sin el parámetro, no se restringe ("Todos"). |
| D-99 | **Cómo se verifica**: del contexto se usan los nombres que ya existen (`productos`, `total_resultados`, `categorias`, `marcas`, `modelos`, `tamanos`, `estados`) y los nuevos `subcategorias` y `subcategorias_2`. |
| D-100 | **Permisos en las pruebas de la lista**: no se simulan; se usan usuarios con distintos roles (un empleado, con el permiso, y un rol "cajero", sin él), porque el menú lateral también los consulta. |
| D-101 | **Elección que no corresponde o dada de baja**: en los filtros se ignora, como "Todas" en ese filtro o nivel de la cascada: una subcategoría que no es hija de lo elegido en el nivel anterior (o que llega sin categoría), y una categoría, subcategoría, marca, modelo o tamaño dado de baja. Los desplegables no las ofrecen; pueden llegar, por ejemplo, desde una dirección guardada. |
| D-102 | **Respuesta al filtrar**: además de la tabla, trae los desplegables de categoría y el contador de productos ("N productos", o "1 producto"), marcados para que reemplacen, por su id (`filtro-categorias` y `contador-productos`), a los de la pantalla. Las pruebas verifican esa marca (`hx-swap-oob`). |
| D-103 | **Los filtros se actualizan sin recargar**: cuando el alta o la baja de una clasificación se realiza, su respuesta avisa a la pantalla con el evento de HTMX `clasificacionesActualizadas` (encabezado `HX-Trigger`); si no se realiza, no avisa. El formulario de filtros escucha ese aviso y vuelve a pedir la lista con los filtros elegidos. La respuesta al filtrar trae, además de lo indicado en D-102, la grilla de marca, modelo, estado y tamaño (id `filtro-atributos`), marcada para reemplazar a la de la pantalla. |
| D-105 | **Permiso de alta de producto.** `inventario.alta_producto` (respuesta provisoria: gerente y empleado, los actores de CU-01). Sin él, el botón "Agregar producto" no aparece en la pantalla del inventario, y si se hace el pedido igual, se informa que no tiene acceso. A diferencia de las clasificaciones (D-85), el botón se oculta porque no da acceso a nada más que al alta. |
| D-106 | **Confirmación del alta.** Al completar el formulario, el usuario presiona "Agregar" y se le pregunta si está seguro de que quiere agregar el producto, nombrándolo entre comillas; recién al confirmar se registra. Si cancela, vuelve al formulario con los datos que había cargado. Si al presionar "Agregar" algún dato es inválido, el error se informa en su campo y no se pide la confirmación. |
| D-107 | **Después de confirmar.** La pantalla del inventario se recarga (conservando los filtros, que están en la dirección) y el mensaje aparece arriba de la lista: de éxito (verde), Producto "X" registrado con éxito, o, si el producto es fraccionable, Productos "X" y "X - a granel" registrados con éxito; o, si hubo una falla inesperada, que no se pudo registrar el producto. Si al confirmar los datos ya no son válidos (por ejemplo, otro usuario registró el mismo código), se vuelve al formulario con el error, sin recargar. |
| D-108 | **Una sola notificación del alta**, aunque el producto sea fraccionable y se registre también su fraccionado (CU-04): operación "Alta de producto", con el nombre del producto como detalle, o "X y X - a granel" si es fraccionable. |
| D-109 | **Códigos en mayúsculas.** El usuario puede escribir el código del producto y el del fraccionado en minúsculas; el formulario los convierte a mayúsculas antes de registrar (el modelo no acepta minúsculas, D-104). |
| D-110 | **Permiso de modificar productos.** Uno solo, `inventario.modificar_producto`, para el empaquetado y el fraccionado (respuesta provisoria: gerente y empleado, los actores de CU-02 y CU-05). Sin él, el botón de modificar de cada producto no aparece, y si se hace el pedido igual, se informa que no tiene acceso. |
| D-111 | **Confirmación de la modificación**, igual que en el alta (D-106), para los dos tipos: "Guardar" valida y pregunta si está seguro de que quiere modificar el producto, nombrándolo entre comillas (el nombre que tenía); recién al confirmar se guarda. Si cancela, vuelve al formulario con los cambios que había hecho (nueva URL `volver_edicion_producto`). |
| D-112 | **Después de confirmar**, igual que en el alta (D-107): se recarga la pantalla y el mensaje aparece arriba de la lista, Producto "X" modificado con éxito (con el nombre nuevo) o que no se pudo. Si al confirmar los datos ya no son válidos, se vuelve al formulario con el error. Si el producto no existe o está dado de baja, se informa que no existe. El producto se identifica por su id en la dirección. |
| D-113 | **Formulario de modificación.** Solo los datos modificables (empaquetado: nombre, marca, modelo, categoría, tamaño, stock, precio de compra y reposición; fraccionado: nombre y stock), completos con su información actual. El nombre admite hasta 89 caracteres en el empaquetado, como en el alta (D-58), y hasta 100 en el fraccionado (el largo máximo de un nombre, D-10). Como en el alta, el formulario valida todas las reglas antes de pedir la confirmación, incluido que el precio de venta resultante no supere el máximo (resuelve lo pendiente de D-59 para CU-02). |
| D-114 | **Una sola notificación** por modificación, "Modificación de producto", con el nombre (nuevo) del producto que modificó el usuario. Si es un empaquetado con fraccionado, lo que el fraccionado hereda se actualiza en la misma operación y no se nombra. |
| D-115 | **Confirmación del cambio de umbral**, igual que en el alta y la modificación: "Guardar" valida y pregunta si está seguro de que quiere modificar el umbral mínimo del producto, nombrándolo entre comillas; "Cancelar" vuelve al formulario con el valor cargado (URL nueva `volver_umbral`); "Confirmar" guarda. |
| D-116 | **Permiso.** El umbral es un dato del producto: alcanza con `inventario.modificar_producto` (D-110). Sin él, el botón del umbral no aparece y los pedidos informan que no tiene acceso. |
| D-117 | **Pregunta por la reposición** (CU-26 paso 6). Si el stock quedó por debajo del umbral nuevo, después de guardar el modal pregunta si desea iniciar la reposición. "No" recarga la pantalla. "Sí" envía un pedido a la URL nueva `iniciar_reposicion_desde_umbral`, que le avisa a proveedores con el mismo punto de contacto de la reposición automática (`iniciar_reposicion_automatica`, DEP-05) y recarga la pantalla; el proceso sigue en proveedores. Si el producto no existe, está dado de baja o es un fraccionado (no tiene umbral), se informa que no existe. |
| D-118 | **Después de guardar**, igual que en los pasos anteriores: la pantalla se recarga (después de responder la pregunta, si la hubo) con el mensaje Umbral mínimo de "X" modificado con éxito, o que no se pudo. Si el aviso a proveedores falla, el umbral no se deshace y la pantalla muestra igual el éxito: la falla de la reposición la notifica proveedores a los usuarios, porque puede ocurrir después. |
| D-119 | **Formulario y notificación.** El formulario trae el umbral vigente y valida que esté completo y sea un entero mayor o igual a 0 (los tres errores del DSD de CO-31); el modelo lo vuelve a controlar al guardar. Una sola notificación, "Modificación de umbral mínimo", con el nombre del producto; la reposición, si se acepta, la notifica proveedores. |
| D-120 | **Flujo de la modificación de la fórmula**, igual que en los pasos anteriores y con la contraseña en la confirmación (DSS de CU-24): "Guardar" valida los parámetros y muestra la nueva expresión, el aviso de que se modificarán los precios de todos los productos y el campo de la contraseña; "Cancelar" vuelve al formulario con los parámetros cargados (URL nueva `volver_formula`); "Confirmar" verifica la contraseña y aplica. |
| D-121 | **Permiso.** `inventario.modificar_formula`, solo para el gerente (actor de CU-24). Sin él, el botón para modificar la fórmula no aparece y los pedidos informan que no tiene acceso. La fórmula vigente se muestra a todos en la pantalla del inventario. |
| D-122 | **Contraseña incorrecta** (CU-24 excepción 7). Se vuelve a la confirmación con el error en la contraseña y los parámetros cargados, sin aplicar nada. No hay límite de intentos. Como todo dato inválido, no se anuncia (D-79). |
| D-123 | **Precio de venta superior al máximo** (D-65). Recién se conoce al aplicar, porque hace falta recalcular todos los productos: se vuelve al formulario con el error, que nombra el producto, y con los parámetros cargados, sin aplicar nada. Lo controla solo el modelo. No se anuncia (D-79). |
| D-124 | **Después de aplicar**, igual que en los pasos anteriores: la pantalla se recarga, con los precios ya actualizados en la lista y el mensaje "Fórmula de cálculo modificada con éxito", o que no se pudo, arriba de la lista. |
| D-125 | **Notificación.** Una sola, "Modificación de fórmula de cálculo", con el detalle "IVA X %, ganancia Y %. Se actualizaron los precios de todos los productos según la nueva fórmula." Si falla, no se actualizó nada y el detalle lo aclara: "Se intentó aplicar IVA X %, ganancia Y %. La fórmula y los precios no cambiaron." |
| D-126 | **Validaciones en el formulario.** El formulario valida que el IVA y la ganancia estén completos y sean enteros (los dos errores del DSD de CO-26), el IVA entre 1 y 99 y la ganancia de 1 o más (CU-24 paso 4), con el error en el parámetro que corresponde ("El IVA debe estar entre 1 y 99." y "La ganancia debe ser mayor o igual a 1." para los rangos); el modelo los vuelve a controlar al aplicar. |
| D-127 | **Expresión de la fórmula.** Se muestra como (100% + IVA% + ganancia%) / 100 = factor, con el factor con coma decimal y dos decimales: (100% + 21% + 103%) / 100 = 2,24. |
| D-128 | **Sin bloqueo durante el recálculo.** Se quitan `bloquear_durante_recalculo` y el módulo `bloqueo`: el recálculo se hace en una sola transacción, así que las demás operaciones ven todos los precios viejos hasta que termina, y todos los nuevos después. Requisito para el módulo de ventas: registrar cada venta en una sola transacción que reserve sus productos (`select_for_update`) y tome los precios de esa misma lectura, para que una venta quede entera antes o después del recálculo. |
| D-129 | **Flujo del fraccionamiento**, igual que en los pasos anteriores: "Guardar" valida y pregunta si está seguro de que quiere fraccionar N paquetes del producto, nombrándolo entre comillas; si la cantidad deja el paquete por debajo de su umbral, la confirmación advierte que el stock quedará por debajo del umbral mínimo y que se iniciará la reposición automática (D-70); "Cancelar" vuelve al formulario con la cantidad; "Confirmar" fracciona. |
| D-130 | **Producto del pedido.** Como en la documentación (CO-28), los pedidos identifican al empaquetado: las URL `fraccionar_producto`, `confirmar_fraccionar`, `volver_fraccionar` y `aplicar_fraccionar` reciben el id del empaquetado. |
| D-131 | **Botón.** El botón de fraccionar está únicamente en los productos empaquetados fraccionables, después de los de edición y baja ("Fraccionar paquetes de X"). Los fraccionados no lo tienen. |
| D-132 | **Permiso.** `inventario.fraccionar_producto`, para el gerente y el empleado. Sin él, el botón no aparece y los pedidos informan que no tiene acceso. |
| D-133 | **Producto que no se puede fraccionar.** Si no existe o está dado de baja: "El producto no existe". Si es un fraccionado o un empaquetado no fraccionable: "El producto es no fraccionable". |
| D-134 | **Sin stock.** Si el paquete no tiene paquetes disponibles, el formulario informa "No hay paquetes disponibles para fraccionar", sin pedir la cantidad; si igual se envía una, se responde lo mismo. |
| D-135 | **Después de fraccionar**, igual que en los pasos anteriores: la pantalla se recarga con el mensaje arriba de la lista, Se fraccionaron N paquetes de "X" con éxito (en singular: Se fraccionó 1 paquete de "X" con éxito), o que no se pudo. |
| D-136 | **Notificación.** Una sola, "Fraccionamiento de producto". Detalle del éxito: N paquetes de "X" → M unidades de "Y" (o M kg, si se mide por peso; "1 paquete" en singular; las unidades siempre en plural, porque no tiene sentido fraccionar un paquete de una sola unidad). Detalle de la falla (`detalle_falla`): Se intentó fraccionar N paquetes de "X". El stock no cambió. |
| D-137 | **Propuesta de lotes** (D-72). Hasta adaptar el módulo de descuentos, después de fraccionar la pantalla se recarga igual con el éxito; la apertura de la carga de lotes con la propuesta precargada (CU-91) queda como prueba de integración omitida (CP-268) y se resuelve al adaptar descuentos. Resuelto en el paso 11c-2 de descuentos (D-259): CP-268 queda activa. |
| D-138 | **Formulario** (diseño del autor). Un recuadro informa: El producto "X" posee N paquetes disponibles para fraccionar (1 paquete disponible, en singular). Cada paquete contiene M unidades (o M kg), con las cantidades sin decimales de más y coma decimal (12,5 kg). Pide solo "Paquetes a fraccionar" y, debajo, muestra la cuenta: Se fraccionarán N paquetes y se sumarán M unidades (o kg) al producto "Y" (el fraccionado); al abrirlo dice 0, y se actualiza en el navegador mientras se escribe, sea cual sea el valor (se valida recién al presionar "Aceptar"; la actualización la revisa el autor a mano, porque las pruebas no ejecutan JavaScript). Valida que la cantidad sea un entero de al menos 1 y que no supere el stock, con un error que informa los paquetes disponibles ("La cantidad a fraccionar supera el stock disponible. (Hay 40 paquetes disponibles)."); el modelo lo vuelve a controlar al fraccionar. |
| D-139 | **Flujo de la baja**, como en las clasificaciones (D-86): el tacho pide la baja (`eliminar_producto`) y la pantalla consulta los pendientes como el DSD de CO-05; si hay alguno, lo informa en lugar de la confirmación. Si no, pide confirmación: ¿Está seguro de que quiere dar de baja "X"?, "Stock restante: N paquetes", los descuentos que dejarán de aplicarse (si hay) y "También se dará de baja su producto fraccionado "Y"" (si tiene). "Confirmar" (`aplicar_eliminar`) da de baja con `dar_baja()`, que vuelve a controlar los pendientes (CU-03 paso 4). "Cancelar" cierra el modal. |
| D-140 | **Permiso.** `inventario.baja_producto`, para el gerente y el empleado. Sin él, el botón de baja no aparece y los pedidos informan que no tiene acceso. |
| D-141 | **Descuentos que dejarán de aplicarse.** Punto de contacto nuevo DEP-10 `descuentos_del_producto(producto)` (módulo de descuentos): devuelve los nombres de los descuentos que aplican al producto. Por ahora lanza `NotImplementedError`, como los demás; en las pruebas se simula y su integración queda omitida (CP-281). Mientras pedidos, proveedores, reservas y descuentos no estén implementados, la baja no funciona en el sistema real (sus puntos de contacto lanzan ese error). Desde D-679 (en el documento del modelo), la baja funciona en el sistema real: reservas y descuentos ya están implementados, y pedidos y proveedores responden provisoriamente que el producto no está en nada pendiente. |
| D-142 | **Producto que no se puede dar de baja.** Si no existe o ya está dado de baja: "El producto no existe". Si es un fraccionado (solo se da de baja con su paquete, CU-06; la pantalla no ofrece el botón): "No se puede dar de baja un producto fraccionado sin su empaquetado de origen". |
| D-143 | **Lo que impide la baja** se informa con los textos del modelo: "No se puede dar de baja: el producto está en un pedido pendiente." (o en una consulta de disponibilidad pendiente, o en una reserva pendiente, también si es la de su fraccionado). |
| D-144 | **Si aparece un pendiente al confirmar**, se informa en el modal, sin dar de baja ni anunciar (como todo dato inválido, D-79). |
| D-145 | **Después de la baja**, la pantalla se recarga con el mensaje arriba de la lista: Producto "X" dado de baja con éxito (o, con fraccionado, Productos "X" y "Y" dados de baja con éxito), o que no se pudo. |
| D-146 | **Notificación.** Una sola, "Baja de producto", con un detalle que nombra los productos ("X", o "X y Y" con el fraccionado), igual en el éxito y en la falla: el resultado lo indica el anuncio. La baja del fraccionado (CU-06) no se notifica aparte. |
| D-179 a D-181 | **El stock no se modifica a mano** (ver el documento del modelo): las pantallas de modificación del empaquetado y del fraccionado no tienen el campo de stock, y si lo reciben lo ignoran. CP-210 se eliminó (D-181). |
| D-216 | **Pedido del descuento por expiración en el alta (DEP-07a, redefinido).** El alta del producto (`ProductoEmpaquetado.crear`) ya no avisa a descuentos: registra el producto, y su fraccionado si es fraccionable, sin más. Después de registrar un producto expirable, la pantalla del alta llama a `solicitar_descuento_expiracion(usuario, paquete)`, que devuelve la dirección de la ventana del alta del descuento por expiración de ese producto, o `None` si el usuario no tiene el permiso de crearlo (lo decide descuentos). Con una dirección, la respuesta lleva a esa ventana en lugar de recargar la pantalla; con `None`, recarga como siempre. Solo se pasa el paquete: al terminar su ventana (creado o cancelado), descuentos pide el del fraccionado (CU-90 para cada uno). El mensaje de éxito del alta aparece cuando, al final, se recarga la pantalla del inventario. Corrige el contrato anterior, que suponía que la llamada podía esperar la respuesta del usuario dentro del alta. |
| D-217 | **Una falla de descuentos no deshace el alta** (corrige D-48). Se admite un producto expirable sin descuento: es lo que queda si el usuario cancela (CU-90, secuencia alternativa 3) y lo que resuelve el alta manual (CU-119). Si `solicitar_descuento_expiracion` falla, el producto queda registrado, se recarga la pantalla con el mensaje de éxito y se agrega el aviso No se pudo solicitar el descuento por expiración de "X". Puede crearlo desde la pantalla de descuentos. Si el alta del producto falla, no se pide el descuento. |
| D-218 | **Pruebas del pedido del descuento.** CP-100 a CP-102 pasan del documento del modelo al de pantallas (sección 11.1), con el mismo número, porque el pedido ahora lo hace la pantalla: CP-100, un expirable abre la ventana; CP-101, cuándo no se pide (no expirable, sin el permiso, alta fallida); CP-102, falla de descuentos. CP-111 (integración con el módulo real) también pasa, omitida hasta el paso 9 de descuentos. Mientras tanto `solicitar_descuento_expiracion` lanza `NotImplementedError`, así que en el sistema real el alta de un expirable termina con el aviso de D-217. |
| D-259 | **Lotes al fraccionar en la pantalla** (paso 11c-2 de descuentos; modifica D-137; respuestas del autor, 22/10/2026). Si el fraccionamiento sale bien y el fraccionado tiene descuento por expiración (DEP-07c devuelve una lista, aunque esté vacía), la pantalla llama a `solicitar_carga_de_lotes(request, fraccionado, propuesta)` (DEP-07b, D-251). Con una dirección, la respuesta lleva a esa ventana en lugar de recargar (la propuesta, D-257, o la carga automática); con `None` (por ejemplo, sin el permiso de cargar lotes), recarga como siempre. Si el pedido falla, el fraccionamiento no se deshace: se recarga con el mensaje de éxito y el aviso No se pudo solicitar la carga de lotes de "X". Puede cargarlos desde la pantalla de descuentos. (X, el fraccionado), como D-217. Si el producto no es expirable, si DEP-07c devuelve `None` o si el fraccionamiento falla, no se pide. El mensaje del fraccionamiento aparece cuando, al final, se recarga el inventario. |
| D-289 | **Botón del historial** (respuesta del autor, 25/10/2026): en cada fila del inventario (empaquetado o fraccionado), justo a la derecha del nombre del producto, un botón con el ícono de un reloj con una flecha que gira hacia atrás. Abre la ventana del historial. Presionarlo no despliega la fila (eso lo revisa el autor a mano, porque las pruebas no ejecutan JavaScript). |
| D-290 | **Ventana del historial** (respuestas del autor, 25/10/2026). El título es Historial de cambios de N (el nombre actual del producto; respuesta del autor), con su código. Una tabla con una fila por entrada, de la más reciente a la más vieja, y una columna por cada dato que guarda el historial, sin los identificadores: Fecha y hora (DD/MM/AAAA HH:MM), Tipo, Código, Nombre, Categoría, Marca, Tamaño, Modelo, P. compra, P. venta, Umbral y Reposición. Los precios con el formato de la pantalla del inventario (1.000,00); los datos que no tiene un fraccionado (precio de compra, umbral y reposición), con una raya (—). De a 10 entradas por página (respuesta del autor: con muchas entradas sería incómodo), con la página actual, el total de páginas y los botones de la anterior y la siguiente, que cambian la página sin cerrar la ventana; una página que no existe muestra la más cercana (como en las listas del sistema). La ventana se cierra solo con la X de la esquina; no tiene un botón Cerrar (respuesta del autor, 25/10/2026). |
| D-291 | **Acceso** (respuestas del autor, 25/10/2026): solo hace falta una sesión iniciada, sin un permiso propio, porque es una consulta. No se controla que el producto esté activo: uno dado de baja no aparece en la lista, y si se pide su historial igual, se muestra. Si el producto no existe, se informa que no existe. La consulta no se anuncia. |
| D-292 | **Nombres.** La URL `historial_producto` (`productos/<id>/historial/`), con el id del producto; la ventana entrega a la plantilla el producto (`producto`) y la página de sus entradas, de la más reciente a la más vieja (`entradas`); la página se indica con el parámetro `page`, como en las demás listas. |
| D-418 | **Lo enviado se controla con formularios** (estándares del autor, 04/11/2026; corrección decidida el 07/11/2026, como en descuentos). En las pantallas de inventario, todo lo que envía el navegador (formularios, filtros y parámetros) lo controla un formulario de `apps/inventario/forms.py`, y la vista usa solo sus datos validados: nunca lee `request.POST` ni `request.GET` para decidir, ni para volver a mostrar o reenviar algo. Lo que hoy hacen las pantallas no cambia; se agrega qué pasa si lo enviado llega alterado (D-419 a D-421). Quedan como están, por decisión del autor: los controles comunes que revisan el estado del producto antes de abrir una ventana, los avisos que solo informan (en el fraccionado, que el paquete quedará por debajo del umbral; en el umbral, la pregunta por la reposición) y el número de página (`page`). Las clasificaciones y el historial ya cumplen. |
| D-419 | **Filtros de la lista** (D-95, D-96, D-98, D-101; respuestas del autor, 07/11/2026). `FiltroInventarioForm` controla `tipo`, `marca`, `modelo`, `tamano`, `estado`, `q`, `campo`, `categoria`, `subcategoria` y `subcategoria_2`, en lugar de `leer_filtros`, `leer_categorias` y `buscar_categoria` de la vista, y conserva el comportamiento actual: un tipo o un estado desconocidos no muestran ningún producto (respuesta del autor: se deja como hoy, igual que en ventas); un campo de búsqueda desconocido busca por nombre; la búsqueda se usa sin los espacios de los extremos; una marca, un modelo, un tamaño o una categoría que no es un número, que no existe o que está dada de baja se ignora, como &quot;Todas&quot;, y la cascada descarta la subcategoría que no corresponde (D-101). Un filtro que el formulario no puede validar (por ejemplo, con un carácter nulo) toma su valor por defecto (&quot;Todos&quot;, o &quot;nombre&quot; en el campo de búsqueda), sin error, y los demás se conservan. Los enlaces de las páginas llevan solo los filtros validados, nunca lo recibido tal cual. |
| D-420 | **Confirmaciones** (D-106, D-111, D-115; respuestas del autor, 07/11/2026). En el alta, en la modificación de los dos tipos y en la modificación del umbral, los datos que viajan ocultos hasta &quot;Confirmar&quot; se arman con los valores validados por el formulario: los textos sin los espacios de los extremos, los códigos en mayúsculas, los números ya convertidos y la marca, el modelo, la categoría y el tamaño por su id. Las casillas marcadas viajan como las envía el navegador; las sin marcar y los datos opcionales vacíos no viajan, como hoy, y los datos que el formulario no tiene tampoco. En el alta y la modificación de productos, la lista la arma una función nueva de `forms.py`, `datos_ocultos(form)` (opción a, elegida por el autor, en lugar de un método repetido en cada formulario). Las confirmaciones del fraccionado y de la fórmula ya usan los valores validados y no cambian. |
| D-421 | **&quot;Cancelar&quot; valida** (D-106, D-111, D-115, D-120, D-129; respuesta del autor, 07/11/2026, como en descuentos). En el alta, la modificación de productos, el umbral, el fraccionado y la fórmula, &quot;Cancelar&quot; valida lo recibido con el formulario: con los datos válidos vuelve el formulario con los valores validados y sin errores; si llegan alterados, con el error en el dato. Por ejemplo, si mientras tanto otro usuario registró el mismo código, &quot;Cancelar&quot; del alta ya muestra ese error en el código. En la fórmula, la contraseña que viaja con &quot;Cancelar&quot; no se usa. |
| D-535 | **Un producto dado de baja al confirmar la modificación** (D-531; respuesta del autor, 09/11/2026). Si entre el control del producto que hace la pantalla al recibir &quot;Confirmar&quot; y el guardado otro usuario lo da de baja, la modificación del producto (los dos tipos) y la del umbral muestran el formulario con el error general No se puede modificar: el producto está dado de baja., sin recargar la pantalla y sin anunciar la operación (es un rechazo, D-79). Hasta ahora esas dos pantallas solo mostraban los errores del modelo que vienen en un dato: con un error general fallaban. Ahora aceptan también los generales, como la del fraccionamiento (respuesta del autor, 09/11/2026, opción a): el error de un dato va en su dato y el general, arriba del formulario. El modelo informa este error como los demás errores generales de inventario. Se prueba haciendo la baja justo antes de guardar (técnica de D-514). |
| D-699 | **Los números fuera de rango en los formularios de inventario** (aprobado por el autor, 12/11/2026, al encontrar que un precio de 31 cifras rompía la pantalla; D-59, D-09, modelo relacional). Cada número que se escribe se controla en el formulario con el mismo tope que tiene en la base, antes de hacer cualquier cuenta, y con un mensaje propio (nunca el genérico de Django): el precio de compra (alta y modificación), number(10,2): &quot;El precio de compra no puede superar 99.999.999,99.&quot;; el contenido por paquete (alta), number(10,2): &quot;El contenido por paquete no puede superar 99.999.999,99.&quot;; el stock inicial (alta, entero), number(10,2): &quot;El stock no puede superar 99.999.999.&quot;; el umbral mínimo (alta y ventana del umbral), integer: &quot;El umbral mínimo no puede superar 2.147.483.647.&quot;; la cantidad de reposición (alta y modificación), integer: &quot;La cantidad de reposición no puede superar 2.147.483.647.&quot; (cambiada por D-1038, en el documento del modelo de proveedores: hasta 100.000, &quot;La cantidad de reposición no puede superar 100.000.&quot;); y la ganancia de la fórmula, integer: &quot;La ganancia no puede superar 2.147.483.647.&quot; Un número de cualquier largo (por ejemplo, de 31 cifras) se rechaza con el mismo mensaje, sin que la pantalla se rompa. Un valor justo en el tope se acepta (salvo que otra regla lo rechace, como el precio de venta máximo de D-59). |
| D-729 | **La ventana de los lotes pasa a inventario** (aprobado por el autor, 13/11/2026; plan de los lotes del producto, paso 2; D-710). Las ventanas de los lotes (verlos, modificarlos, la carga automática y la propuesta del fraccionamiento) son del producto: sus vistas pasan a `apps/inventario/views/lotes.py`, sus formularios (`LoteForm`, `QuitarLoteForm`, `CargaDeLotesForm` y `unidades_por_cargar`) a `apps/inventario/forms.py` y sus plantillas a `inventario/partials/` (`_modal_ver_lotes.html`, `_modal_modificar_lotes.html` y `_modal_propuesta_lotes.html`); los estilos siguen en `modales.css`. Las direcciones son `productos/<id del producto>/lotes/…`, con los nombres de antes en el espacio de inventario: `ver_lotes`, `modificar_lotes`, `agregar_lote`, `quitar_lote`, `aplicar_lotes`, `cargar_lotes`, `propuesta_lotes` y `aceptar_propuesta`; las de descuentos se quitan. Funcionan como antes (D-237 a D-240, D-243, D-244, D-248, D-250, D-254, D-257, D-258 y D-417 del documento de pantallas de descuentos), con el producto en lugar del descuento: la lista de la ventana se guarda en la sesión por producto. |
| D-730 | **El producto de las ventanas** (aprobado por el autor, 13/11/2026; reemplaza D-242). Si el producto no existe o está dado de baja, cada ventana y cada botón informan &quot;El producto no existe.&quot;; si no es expirable, &quot;El producto no es expirable.&quot;. No se guarda nada. |
| D-731 | **Los textos de las ventanas** (aprobado por el autor, 13/11/2026). Los títulos son &quot;Lotes de N&quot;, &quot;Modificar lotes de N&quot;, &quot;Cargar lotes de N&quot; y &quot;Lotes propuestos para N&quot;, con N el nombre del producto. La ventana de los lotes muestra &quot;P. con descuento&quot; solo si el producto tiene un descuento por expiración no dado de baja (el precio con su porcentaje, D-166); sin lotes, &quot;El producto no tiene lotes cargados.&quot;. Al guardar: Lotes de &quot;N&quot; cargados con éxito., y se anuncia &quot;Carga de lotes&quot; con el nombre del producto como detalle. En la pantalla de fraccionar, si falla el pedido de la carga, el aviso termina &quot;Puede cargarlos desde la pantalla de inventario.&quot;. |
| D-732 | **Los permisos de las ventanas** (aprobado por el autor, 13/11/2026; reemplaza D-241). Los lotes se ven con el permiso de ver el inventario **o** el de ver los descuentos (el botón está en las dos pantallas); sin ninguno: &quot;No tiene acceso para ver los lotes.&quot;. Modificarlos, la carga automática y la propuesta piden `inventario.cargar_lotes` (D-733); sin él: &quot;No tiene acceso para modificar los lotes.&quot;, y la ventana de los lotes no muestra &quot;Modificar lotes&quot;. |
| D-733 | **El permiso de cargar lotes pasa a inventario** (aprobado por el autor, 13/11/2026). La migración `apps/roles/migrations/0003_permiso_de_cargar_lotes.py` cambia el permiso `descuentos.cargar_lotes` por `inventario.cargar_lotes`, con la descripción &quot;Permite modificar los lotes de un producto expirable (para que el sistema pida la carga de lotes al fraccionar, al aceptar el ingreso de un pedido de mercancía o durante la creación de un producto, se debe tener este permiso).&quot;. Los roles que lo tenían (Gerente y Empleado) lo conservan: es el mismo permiso, renombrado. En la ventana de los roles pasa al grupo Inventario. Antes de aplicarla a la base real se hace un respaldo. |
| D-734 | **El pedido de la carga pasa a inventario** (aprobado por el autor, 13/11/2026; reemplaza DEP-07b, D-251, D-253 y D-256). `solicitar_carga_de_lotes(request, producto, propuesta=None, al_terminar=None)`, en un archivo nuevo, `apps/inventario/servicios.py`: la usan la pantalla de fraccionar y el alta del descuento por expiración. Si la propuesta tiene lotes, la guarda en la sesión y devuelve la dirección de su ventana; si no, la de la carga automática de los lotes del producto. Devuelve `None` (no se abre nada) si el usuario no tiene `inventario.cargar_lotes`, si el producto no es expirable o está dado de baja, o si no tiene unidades por cargar. **Ya no depende del descuento**: al fraccionar un expirable sin descuento también se abre la carga. `al_terminar` es la dirección que sigue al confirmar la carga (o al aceptar una propuesta que carga todo); sin ella, la pantalla se recarga. Se eliminan de descuentos `solicitar_carga_de_lotes`, `anotar_al_terminar` y `guardar_propuesta`: el alta del descuento pasa la dirección siguiente en `al_terminar`. |
| D-735 | **&quot;Ver lotes&quot; en la pantalla de inventario** (aprobado por el autor, 13/11/2026). En la parte desplegable de cada producto expirable (empaquetado o fraccionado), a la derecha del todo, está el botón &quot;Ver lotes&quot; (el de las tablas, `btn-tabla`), que abre la ventana de los lotes del producto. Si al producto le faltan unidades por cargar, a la izquierda del botón aparece el aviso de descuentos (el triángulo, con &quot;Faltan cargar N unidades&quot;; D-236). Los productos no expirables no tienen el botón. La pantalla calcula las unidades por cargar de cada producto expirable de la página. Los estilos del aviso (`.celda-lotes` y `.aviso-lotes`) pasan de `descuentos.css` a `modales.css`, y se agrega `.detalle-cuerpo .celda-lotes { margin-left: auto; }` para que el botón quede a la derecha. |
| D-736 | **&quot;Ver (N)&quot; de descuentos** (aprobado por el autor, 13/11/2026; modifica D-236). El botón de la pestaña por expiración abre la ventana de los lotes de inventario, del producto del descuento. N sigue siendo la cantidad de lotes del producto. |
| D-737 | **Los casos que cambian** (como D-723). Pasan del documento de pantallas de descuentos a este, con el mismo número (sección 26): CP-449 a CP-453, CP-455 a CP-466, CP-472, CP-476 a CP-480 y CP-483 a CP-489. Esperan lo mismo con el producto en lugar del descuento (D-729, D-731), salvo los que se reescriben: CP-450 (D-732), CP-453 (D-730), CP-456 (D-731), CP-476 y CP-483 (D-734), CP-479 y CP-488 (D-730). En los demás casos de pantallas que pasan por la carga de lotes (el alta del descuento por expiración, fraccionar), las direcciones de la carga son las de inventario; el resultado esperado no cambia. Casos nuevos: CP-1326 a CP-1331, y CP-1332 en el documento del modelo de roles (la migración del permiso, D-738; agregado al escribir las pruebas). CP-492 cambia el final del aviso (D-731). |
| D-738 | **Cómo se prueba.** Las ventanas, en `apps/inventario/tests/test_vistas_lotes.py` (nuevo, a partir de las pruebas de descuentos); el pedido de la carga, en `apps/inventario/tests/test_servicios.py` (nuevo); el botón y el aviso, con la pantalla del inventario. La migración del permiso, con la base de prueba como en CP-1322. |
| D-740 | **El alta de un expirable: primero los lotes, después el descuento** (decisión del autor, 13/11/2026; CU-90 paso 5 y postcondición, CU-91 precondición y paso 1; modifica D-216). Registrado el producto, la pantalla del alta pide a descuentos la dirección de la ventana del descuento del paquete, como siempre (DEP-07a). Si el paquete tiene stock y el usuario tiene el permiso de cargar lotes, pide la carga de sus lotes (`solicitar_carga_de_lotes`, D-734) con esa dirección como lo que sigue, y la respuesta lleva a la carga automática: es obligatoria y no se puede cerrar. Al confirmarla, sigue la ventana del descuento; al terminar esa ventana (creado o cancelado), la del fraccionado si corresponde (D-223), y al final se recarga el inventario. Si no se abre la carga (sin stock, o sin el permiso de cargar lotes: el producto queda con el aviso de unidades por cargar, D-735), la respuesta lleva directo a la ventana del descuento. Si descuentos no devuelve una ventana (el usuario no puede crear el descuento), al confirmar los lotes se recarga el inventario; sin carga ni ventana, se recarga como siempre. El fraccionado nace sin stock (D-76): nunca pide lotes en el alta. Los mensajes del alta, de los lotes y del descuento aparecen juntos al recargar. |
| D-741 | **Si falla el pedido de la carga en el alta** (decisión del autor, 13/11/2026; como al fraccionar, D-731). El producto ya quedó registrado: se agrega el aviso No se pudo solicitar la carga de lotes de "X". Puede cargarlos desde la pantalla de inventario., y se sigue como si no se abriera la carga (a la ventana del descuento, o a la recarga). |
| D-742 | **Los casos que cambian** (decisión del autor, 13/11/2026). Se reescriben CP-100 (un expirable con stock va primero a la carga de los lotes), CP-102 (la falla de descuentos con stock también pasa por la carga) y CP-111 (la integración, sin simuladores, del alta a la carga, al descuento y al del fraccionado). En CP-101, el caso 2 es un expirable sin stock (con stock, va a la carga: CP-1334). Casos nuevos: CP-1333 a CP-1336. En el documento de pantallas de descuentos, D-743. |
| D-909 | **La limpieza de los casos** (respuestas 209, 211 y 213 del autor, 16/11/2026). Se quitan, con su prueba, CP-132, CP-133, CP-153, CP-182, CP-199, CP-234, CP-249 y CP-270 (los permisos de cada rol, que ya cubren CP-1126 y CP-1127 en el documento del modelo de usuarios), CP-552 (la posición del botón del historial: solo estética) y CP-1328 (el botón &quot;Ver lotes&quot;). CP-176 y CP-179 pasan a ser pasos de CP-172, que controla todos los desplegables y el contador que se reemplazan al filtrar. |
| D-942 | **La ventana del fraccionamiento con paquetes reservados** (reserva pasiva, paso 3; respuestas 324 a, 325 y 326; modifica D-138). Lo disponible para fraccionar son los paquetes en stock menos los reservados (D-941, en el documento del modelo). **El recuadro:** &quot;El producto &quot;X&quot; posee 10 paquetes disponibles para fraccionar (2 en reserva).&quot; (1 paquete disponible, en singular); sin paquetes reservados, como hoy, sin el paréntesis. **El error de la cantidad:** &quot;La cantidad a fraccionar supera el stock disponible. (Hay 10 paquetes disponibles y 2 en reserva).&quot; (&quot;Hay 1 paquete disponible y 2 en reserva&quot;, en singular); sin reservados, el de hoy. **Sin paquetes disponibles:** si todos los paquetes están reservados, la ventana no se abre y avisa &quot;No hay paquetes disponibles para fraccionar (12 en reserva).&quot;; sin stock, como hoy. `FraccionarForm` calcula, al crearse con el paquete, los paquetes disponibles y los reservados (`disponibles` y `en_reserva`): los usa al validar la cantidad y la plantilla los toma del formulario; la vista no calcula nada (respuesta 329 a). El aviso sin paquetes disponibles queda en el control común de la vista (`validar_operacion_fraccionar`), como el aviso sin stock: es el estado del producto, no un dato que envía el usuario. Las pruebas, en `apps/ventas/tests/test_reserva_pasiva.py` (como D-941). |
| D-947 | **El recorrido completo de cada caso de uso** (pedido del autor, 17/11/2026; respuestas 359 a 367; como D-905 y D-906). Un caso por CU (CU-01, CU-04 y CU-25) que recorre su secuencia típica entera por las pantallas reales, desde donde empieza hasta el final, y verifica lo que muestra cada paso, la postcondición en la base, el mensaje de éxito, el anuncio y los correos. No compara los textos palabra por palabra (respuesta 366): eso lo cubren los demás casos. Las excepciones y las secuencias alternativas quedan afuera. Verifican el funcionamiento actual: donde el TF todavía no tiene aplicadas las correcciones pendientes, siguen lo decidido al implementar cada CU (esas decisiones están en sus referencias). Las pruebas están en los archivos existentes del módulo (`test_vistas_alta_producto.py` y `test_vistas_fraccionar.py`, sección 29). |
| D-1296 | **El rendimiento de la modificación de la fórmula** (pedido del autor y respuestas 1230 a 1233, 24/11/2026; RNF-12). Con 1000 productos empaquetados activos con precio de compra, 200 de ellos con su fraccionado, la modificación de la fórmula se completa en menos de 2 minutos (respuesta 1245). Se mide por la pantalla real, desde que la gerente toca &quot;Confirmar&quot; con su contraseña hasta que recibe la respuesta: incluye el recálculo, el historial de cada producto, el log y la notificación. Es una prueba de rendimiento: el tiempo es lo que se controla, pero la prueba también verifica que el recálculo se haya hecho bien (los precios de los 1200 productos, sus entradas en el historial y los 40 que se omiten), para que un recálculo rápido pero incompleto no pase. Los datos se preparan antes de empezar a medir. La prueba corre en la PC: pasar en la PC no garantiza los 2 minutos en el servidor, que tiene menos procesador. |
| D-1314 | **La ventana del fraccionamiento con paquetes en cobro** (respuesta 1266, opción b; cambia D-942). Los paquetes de un cobro pendiente se nombran aparte, como los reservados: el recuadro, &quot;El producto &quot;X&quot; posee 10 paquetes disponibles para fraccionar (2 en reserva y 1 en un cobro pendiente).&quot; (sin reservados, &quot;(1 en un cobro pendiente)&quot;); el error, &quot;La cantidad a fraccionar supera el stock disponible. (Hay 10 paquetes disponibles, 2 en reserva y 1 en un cobro pendiente).&quot;; sin paquetes disponibles, &quot;No hay paquetes disponibles para fraccionar (12 en reserva y 1 en un cobro pendiente).&quot;. Con paquetes en más de un cobro, &quot;3 en cobros pendientes&quot;. `FraccionarForm` calcula también `en_cobro`. Sin paquetes en cobro, los textos de D-942 no cambian. |

---

## 3. Puntos de contacto

| Id | Función | Módulo | Contrato |
|---|---|---|---|
| DEP-08 | `tiene_permiso(usuario, permiso)` | usuarios (`apps/usuarios/servicios.py`) | Devuelve `True` si el usuario puede realizar la operación del sistema `permiso`. Provisorio (D-80): `PERMISOS_PROVISORIOS` indica qué roles tiene cada permiso según los actores del CU; un permiso desconocido o un usuario sin rol dan `False`. |
| — | Señal `operacion_realizada` | común (`apps/comun/operaciones.py`) | Datos: `usuario`, `operacion`, `detalle`, `exito`, `error`. La envía `ejecutar_operacion` (D-79); la escuchará el módulo de notificaciones. |

---

## 4. Casos de prueba

### 1. Anuncio de las operaciones del sistema (apps/comun/operaciones.py)

#### CP-128 — Una operación realizada se anuncia

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-128)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una operación realizada se anuncia</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que ejecutar_operacion devuelva el resultado de la operación y anuncie su éxito con el usuario, la operación y el detalle.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-79</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba anotado en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar la operación &quot;Alta de marca&quot; con detalle &quot;Bosch&quot;, sobre una función que devuelve &quot;marca Bosch&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Devuelve &quot;marca Bosch&quot;. Se recibe un único anuncio: el usuario, &quot;Alta de marca&quot;, &quot;Bosch&quot;, éxito sí, sin error.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-129 — Los datos inválidos no se anuncian

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-129)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los datos inválidos no se anuncian</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la operación rechaza los datos (ValidationError), el error llegue a quien la llamó y no se anuncie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; CU-09 excepciones 4 y 5; D-79</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba anotado en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar &quot;Alta de marca&quot; sobre una función que rechaza los datos con un error de validación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Llega el mismo error de validación. No se recibe ningún anuncio.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-130 — Una falla inesperada se anuncia y se registra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-130)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una falla inesperada se anuncia y se registra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una falla inesperada se registre en el log, se anuncie como no realizada y el error llegue a quien la llamó.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-79</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente de prueba anotado en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar &quot;Alta de marca&quot; con detalle &quot;Bosch&quot; sobre una función que falla con &quot;se perdió la conexión con la base de datos&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Llega el mismo error. Se recibe un único anuncio: el usuario, &quot;Alta de marca&quot;, &quot;Bosch&quot;, éxito no, con el texto de la falla. El log registra la falla de &quot;Alta de marca&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-131 — Si falla quien escucha, la operación no se afecta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-131)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla quien escucha, la operación no se afecta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una falla del módulo de notificaciones no interrumpa la operación ni reemplace su propio error.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria, caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-79</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay un oyente anotado en el anuncio de operaciones que falla al recibirlo.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar una operación que devuelve &quot;ok&quot;.</td></tr><tr><td>2</td><td>Ejecutar una operación que falla con su propio error.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El paso 1 devuelve &quot;ok&quot;. El paso 2 deja llegar el error de la operación, no el del oyente.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Permisos (apps/usuarios/servicios.py, DEP-08)

### 3. Acceso a las pantallas de clasificaciones

#### CP-134 — Sin sesión iniciada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-134)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión iniciada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin sesión iniciada, cada pantalla de clasificaciones pida iniciar sesión y no modifique nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07 a CU-14 (precondición); RF-20</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay ninguna sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe la marca activa &quot;Bahco&quot;.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la lista de marcas.</td></tr><tr><td>2</td><td>Enviar el alta de la marca &quot;Stanley&quot;.</td></tr><tr><td>3</td><td>Solicitar la baja de &quot;Bahco&quot;.</td></tr><tr><td>4</td><td>Confirmar la baja de &quot;Bahco&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada pedido redirige a la pantalla de inicio de sesión. Sigue existiendo solo &quot;Bahco&quot;, activa.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-135 — La lista se ve sin permisos de alta ni de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-135)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La lista se ve sin permisos de alta ni de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que ver la lista de una clasificación solo requiera la sesión iniciada, y que el botón de alta (+) y el tacho de cada fila se muestren siempre. Se repite para categoría, marca, modelo y tamaño.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07, CU-09, CU-11, CU-13 paso 2; CU-08, CU-10, CU-12, CU-14 paso 2; RF-20; D-85</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos (DEP-08): el usuario no tiene ningún permiso.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe la clasificación activa &quot;Existente&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la lista de la clasificación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra la lista con &quot;Existente&quot; y su tacho, y el botón de alta. No aparece ningún mensaje de falta de acceso.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-136 — Sin el permiso de la operación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-136)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de la operación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso de la operación, al intentar el alta, la solicitud de baja o la confirmación de la baja se muestre en el modal que el usuario no tiene acceso, que se consulte el permiso correcto y que no se modifique ni se anuncie nada. Se repite para categoría, marca, modelo y tamaño.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07 a CU-14; RF-20; RF-21; D-80, D-85</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos (DEP-08): el usuario no tiene ningún permiso. Hay un oyente de prueba anotado en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe la clasificación activa &quot;Existente&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar el alta de &quot;Nueva&quot; (permiso inventario.alta_&lt;tipo&gt;).</td></tr><tr><td>2</td><td>Solicitar la baja de &quot;Existente&quot; (inventario.baja_&lt;tipo&gt;).</td></tr><tr><td>3</td><td>Confirmar la baja de &quot;Existente&quot; (inventario.baja_&lt;tipo&gt;).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada intento muestra en el modal que el usuario no tiene acceso (sin la ventana de confirmación), tras consultar el permiso indicado. Sigue existiendo solo &quot;Existente&quot;, activa. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. Alta de clasificaciones (CU-07, CU-09, CU-11, CU-13)

#### CP-137 — Presentar las clasificaciones activas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-137)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Presentar las clasificaciones activas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al solicitar el alta, se presenten las clasificaciones activas y el formulario, sin las dadas de baja. Se repite para categoría, marca, modelo y tamaño.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07, CU-09, CU-11, CU-13 paso 2; CO-09, CO-13, CO-17, CO-21; CU-08 paso 5; DSS</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos (DEP-08): el usuario tiene todos los permisos. Hay un oyente de prueba anotado en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen las clasificaciones activas &quot;Beta&quot; y &quot;Alfa&quot;, y la dada de baja &quot;Dada de baja&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la lista de la clasificación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestran &quot;Alfa&quot; y &quot;Beta&quot; y el formulario con el nombre. &quot;Dada de baja&quot; no aparece.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-138 — La categoría principal se elige entre las activas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-138)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La categoría principal se elige entre las activas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta de categorías ofrezca, como categoría principal opcional, solo las categorías activas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07 paso 3; CU-08 paso 5; CO-10; D-82</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos (DEP-08): el usuario tiene todos los permisos. Hay un oyente de prueba anotado en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la categoría &quot;Herramientas&quot;, su subcategoría &quot;Manuales&quot; y la categoría dada de baja &quot;Pinturas&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la lista de categorías.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La categoría principal es opcional y ofrece &quot;Herramientas&quot; y &quot;Manuales&quot;, no &quot;Pinturas&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-139 — Alta válida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-139)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta válida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta registre la clasificación activa, devuelva la lista actualizada con un mensaje de éxito y anuncie la operación. Se repite para categoría, marca, modelo y tamaño.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07, CU-09, CU-11, CU-13 pasos 3 a 7; CO-10, CO-14, CO-18, CO-22; DSD; RNF-10; D-79</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos (DEP-08): el usuario tiene todos los permisos. Hay un oyente de prueba anotado en el anuncio de operaciones. No hay clasificaciones de ese tipo.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar el alta con nombre &quot;Nueva&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Nueva&quot; queda registrada y activa, aparece en la lista devuelta y el mensaje de éxito la nombra entre comillas (Categoría/Marca/Modelo/Tamaño &quot;Nueva&quot; registrada/o con éxito). Se anuncia &quot;Alta de &lt;tipo&gt;&quot;, detalle &quot;Nueva&quot;, éxito sí.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-140 — Alta con un nombre inválido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-140)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta con un nombre inválido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace un nombre vacío, de solo espacios, de más de 30 caracteres o repetido entre las activas sin distinguir mayúsculas, con error en el nombre y sin anunciar nada. Se repite para categoría, marca, modelo y tamaño.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07, CU-09, CU-11, CU-13 paso 4 y 5, excepciones 4 y 5; MR (nombre varchar(30)); DSD; D-16, D-37, D-79, D-83, D-89</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos (DEP-08): el usuario tiene todos los permisos. Hay un oyente de prueba anotado en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe la clasificación activa &quot;Pinturas&quot;.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar el alta con nombre vacío.</td></tr><tr><td>2</td><td>Lo mismo, con &quot;   &quot;.</td></tr><tr><td>3</td><td>Lo mismo, con 31 caracteres.</td></tr><tr><td>4</td><td>Lo mismo, con &quot;PINTURAS&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada alta se rechaza con error en el campo nombre del formulario. Sigue existiendo solo &quot;Pinturas&quot;. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-141 — Alta de una subcategoría

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-141)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta de una subcategoría</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al elegir una categoría principal, la nueva quede como su subcategoría.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07 paso 3; CO-10 (&quot;se asoció la categoría creada a la padre&quot;); DSD CO-10</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos (DEP-08): el usuario tiene todos los permisos. Hay un oyente de prueba anotado en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe la categoría &quot;Herramientas&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar el alta de &quot;Manuales&quot; con categoría principal &quot;Herramientas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Manuales&quot; queda registrada como subcategoría de &quot;Herramientas&quot;. Se anuncia el alta con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-142 — Alta de una subcategoría inválida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-142)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta de una subcategoría inválida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechacen las subcategorías que no cumplen las reglas de la jerarquía, con el error en el campo correspondiente y sin anunciar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07 pasos 4 y 5, excepciones 4 y 5; CO-10; DSD CO-10; D-37, D-82, D-83, D-89</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos (DEP-08): el usuario tiene todos los permisos. Hay un oyente de prueba anotado en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen &quot;Herramientas&quot; &gt; &quot;Manuales&quot; &gt; &quot;Martillos&quot; y la categoría dada de baja &quot;Pinturas&quot;.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Alta de &quot;HERRAMIENTAS&quot; bajo &quot;Herramientas&quot; (igual a la principal).</td></tr><tr><td>2</td><td>Alta de &quot;manuales&quot; bajo &quot;Herramientas&quot; (subcategoría repetida).</td></tr><tr><td>3</td><td>Alta de &quot;Carpintero&quot; bajo &quot;Martillos&quot; (tercer nivel de subcategorías).</td></tr><tr><td>4</td><td>Alta de &quot;Látex&quot; bajo &quot;Pinturas&quot; (dada de baja).</td></tr><tr><td>5</td><td>Alta de &quot;Látex&quot; bajo una categoría inexistente.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: error en el campo nombre. Pasos 3 a 5: error en el campo de la categoría padre. No se registra ninguna categoría y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-143 — Falla inesperada en el alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-143)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada en el alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el alta falla de forma inesperada con datos válidos, no se registre nada, se informe al usuario y se anuncie como no realizada. Se repite para categoría, marca, modelo y tamaño.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-48, D-79, D-88</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos (DEP-08): el usuario tiene todos los permisos. Hay un oyente de prueba anotado en el anuncio de operaciones. Simulación: la base de datos falla al guardar (&quot;conexión perdida&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe la clasificación activa &quot;Existente&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar el alta con nombre &quot;Nueva&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla informa que no se pudo dar de alta y la lista queda como estaba. &quot;Nueva&quot; no queda registrada. Se anuncia &quot;Alta de &lt;tipo&gt;&quot;, detalle &quot;Nueva&quot;, éxito no, error &quot;conexión perdida&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 5. Baja de clasificaciones (CU-08, CU-10, CU-12, CU-14)

#### CP-144 — Solicitar la baja pide confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-144)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solicitar la baja pide confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que solicitar la baja de una clasificación sin uso pida la confirmación sin modificar nada. Se repite para categoría, marca, modelo y tamaño.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-08, CU-10, CU-12, CU-14 paso 3; CO-11, CO-15, CO-19, CO-23; DSS; D-81, D-86</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos (DEP-08): el usuario tiene todos los permisos. Hay un oyente de prueba anotado en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe la clasificación activa &quot;Sin uso&quot;, sin productos ni subcategorías.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Solicitar la baja de &quot;Sin uso&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra la ventana de confirmación de la baja de &quot;Sin uso&quot;. Sigue activa. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-145 — Solicitar la baja de una clasificación con productos activos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-145)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solicitar la baja de una clasificación con productos activos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace la baja de una clasificación que usa un producto activo, mostrando los productos activos que la usan (nombre y código), sin los dados de baja. Se repite para categoría, marca, modelo y tamaño.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-08, CU-10, CU-12, CU-14 paso 4 y excepción 4; CO-11, CO-15, CO-19, CO-23; DSD CO-11; D-14</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos (DEP-08): el usuario tiene todos los permisos. Hay un oyente de prueba anotado en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen el empaquetado activo TOR001 y el dado de baja TOR002, con la misma categoría, marca, modelo y tamaño.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Solicitar la baja de la clasificación de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se muestra la ventana de confirmación. Se muestra que no puede darse de baja, con TOR001 (nombre y código) y sin TOR002. Sigue activa. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-146 — Solicitar la baja de una categoría con subcategorías activas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-146)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Solicitar la baja de una categoría con subcategorías activas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se rechace la baja de una categoría con subcategorías activas, mostrándolas, sin las dadas de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-08 paso 4 y excepción 4; CO-11; D-17</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos (DEP-08): el usuario tiene todos los permisos. Hay un oyente de prueba anotado en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe &quot;Herramientas&quot; con la subcategoría activa &quot;Manuales&quot; y la dada de baja &quot;Eléctricas&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Solicitar la baja de &quot;Herramientas&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se muestra la ventana de confirmación. Se muestra &quot;Manuales&quot; y no &quot;Eléctricas&quot;. Sigue activa. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-147 — Confirmar la baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-147)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar la baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la confirmación dé de baja la clasificación de forma lógica, devuelva la lista sin ella con un mensaje de éxito y anuncie la operación. Se repite para categoría, marca, modelo y tamaño.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-08, CU-10, CU-12, CU-14 pasos 5 y 6; CO-12, CO-16, CO-20, CO-24; DSD; RNF-10; D-79</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos (DEP-08): el usuario tiene todos los permisos. Hay un oyente de prueba anotado en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen las clasificaciones activas &quot;Sin uso&quot; y &quot;Otro&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la baja de &quot;Sin uso&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Sin uso&quot; queda dada de baja (el registro se conserva). La lista devuelta muestra solo &quot;Otro&quot; y el mensaje de éxito nombra a &quot;Sin uso&quot; entre comillas. Se anuncia &quot;Baja de &lt;tipo&gt;&quot;, detalle &quot;Sin uso&quot;, éxito sí.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-148 — Confirmar la baja cuando se asignó un producto mientras tanto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-148)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar la baja cuando se asignó un producto mientras tanto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si entre la solicitud y la confirmación un producto pasó a usar la clasificación, la baja se rechace mostrando ese producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-10 paso 4 y excepción 4; CO-15, CO-16; D-48</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos (DEP-08): el usuario tiene todos los permisos. Hay un oyente de prueba anotado en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe la marca activa &quot;Bahco&quot;, sin productos.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Solicitar la baja de &quot;Bahco&quot;.</td></tr><tr><td>2</td><td>Dar de alta el empaquetado TOR001 con la marca &quot;Bahco&quot;.</td></tr><tr><td>3</td><td>Confirmar la baja de &quot;Bahco&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La confirmación se rechaza mostrando TOR001. &quot;Bahco&quot; sigue activa. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-149 — Baja de una clasificación inexistente o dada de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-149)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Baja de una clasificación inexistente o dada de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al solicitar o confirmar la baja de una clasificación que no existe o que ya está dada de baja, se informe en el modal que no existe y se vuelva a la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">DSD CO-11 (&quot;la categoría no existe&quot;); D-49, D-81, D-87</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos (DEP-08): el usuario tiene todos los permisos. Hay un oyente de prueba anotado en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la marca activa &quot;Stanley&quot; y la marca &quot;Bahco&quot;, dada de baja en los pasos 3 y 4.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Solicitar la baja de una marca inexistente.</td></tr><tr><td>2</td><td>Confirmar la baja de una marca inexistente.</td></tr><tr><td>3</td><td>Solicitar la baja de &quot;Bahco&quot; dada de baja.</td></tr><tr><td>4</td><td>Confirmar la baja de &quot;Bahco&quot; dada de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada pedido informa en el modal que la marca no existe y muestra la lista (con &quot;Stanley&quot;), sin la ventana de confirmación. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-150 — Falla inesperada en la baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-150)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada en la baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la baja falla de forma inesperada, la clasificación siga activa, se informe al usuario y se anuncie como no realizada. Se repite para categoría, marca, modelo y tamaño.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-48, D-79, D-88</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos (DEP-08): el usuario tiene todos los permisos. Hay un oyente de prueba anotado en el anuncio de operaciones. Simulación: la base de datos falla al guardar (&quot;conexión perdida&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe la clasificación activa &quot;Sin uso&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la baja de &quot;Sin uso&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La pantalla informa que no se pudo dar de baja y la lista queda como estaba. &quot;Sin uso&quot; sigue activa. Se anuncia &quot;Baja de &lt;tipo&gt;&quot;, detalle &quot;Sin uso&quot;, éxito no, error &quot;conexión perdida&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 6. Notificaciones

#### CP-151 — Si falla la notificación, la operación se mantiene

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-151)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla la notificación, la operación se mantiene</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una falla del módulo de notificaciones no deshaga el alta ni la baja ni le llegue al usuario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-79</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos (DEP-08): el usuario tiene todos los permisos. Hay un oyente anotado en el anuncio de operaciones que falla al recibirlo.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe la marca activa &quot;Bahco&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar el alta de la marca &quot;Stanley&quot;.</td></tr><tr><td>2</td><td>Confirmar la baja de &quot;Bahco&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;Stanley&quot; queda registrada y &quot;Bahco&quot; dada de baja. En ambos casos la pantalla muestra el mensaje de éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 7. Acceso a la pantalla del inventario

#### CP-152 — Sin sesión iniciada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-152)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión iniciada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin sesión iniciada, la pantalla del inventario pida iniciar sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-05; CU-15 a CU-22 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay ninguna sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Redirige a la pantalla de inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-154 — Sin el permiso de ver el inventario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-154)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de ver el inventario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso, la pantalla del inventario informe que el usuario no tiene acceso y no muestre productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-90</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario &quot;cajero&quot; (sin el permiso).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inventario (por ejemplo, escribiendo su dirección).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La página informa que no tiene acceso. No aparece ningún producto (ni TOR001 ni Martillo carpintero).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-155 — Botón del menú según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-155)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón del menú según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón de Inventario del menú lateral se muestre solo si el usuario tiene el permiso de ver el inventario.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-90</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen un usuario empleado (con el permiso) y uno &quot;cajero&quot; (sin el permiso).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con el empleado, pedir la pantalla del inventario.</td></tr><tr><td>2</td><td>Con el cajero, pedir la pantalla del inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En el paso 1 el menú muestra el botón de Inventario; en el paso 2, no.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 8. Lista del inventario

#### CP-156 — Lista completa de productos activos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-156)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lista completa de productos activos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al abrir el inventario, se muestren todos los productos activos de los dos tipos, sin los dados de baja, con el total de resultados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-05; D-92</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inventario, sin filtros.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestran TOR001, TOR001F, MAR001, PIN001 y MAN001, y el total es 5. BAJ001 no aparece.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-157 — Datos de cada producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-157)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos de cada producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la lista muestre los datos de cada producto, su estado de stock y, en la información desplegable, la cantidad de reposición.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-05; RF-03; D-92</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde la pantalla, buscar &quot;Martillo&quot; por nombre (pedido sin recargar: la respuesta trae la tabla, sin las opciones de los filtros, que también contienen la marca, el modelo, el tamaño y el estado).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Aparecen el código MAR001, el nombre, la marca Stanley, el modelo X100, el tamaño Grande, la categoría Martillos, el precio de venta 2.240,00, el stock 5, el estado &quot;Stock bajo&quot; y la cantidad de reposición 37.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-158 — Paginación y total de resultados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-158)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Paginación y total de resultados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la lista se muestre de a 15 productos por página y que el total cuente los productos de todas las páginas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-05; D-93</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen 16 productos activos (P001 a P016).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la primera página.</td></tr><tr><td>2</td><td>Pedir la segunda página.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La primera página muestra 15 productos y la segunda, 1; entre las dos están los 16. El total es 16 y aparece en la página.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 9. Filtros y búsqueda del inventario

#### CP-159 — Filtrar por tipo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-159)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por tipo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el filtro por tipo de producto, y que sin elegir un tipo se muestren ambos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-15; RF-05; D-98, D-419</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por tipo Empaquetado.</td></tr><tr><td>2</td><td>Filtrar por tipo Fraccionado.</td></tr><tr><td>3</td><td>No elegir tipo (todos).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: TOR001, MAR001, PIN001 y MAN001. Paso 2: TOR001F. Paso 3: los cinco activos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-160 — Filtrar por categoría (incluye sus subcategorías)

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-160)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por categoría (incluye sus subcategorías)</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al elegir una categoría, se muestren sus productos y los de todas sus subcategorías.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-16; D-96</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por la categoría Herramientas.</td></tr><tr><td>2</td><td>Filtrar por la categoría Pinturas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: TOR001, TOR001F, MAN001 (Manuales) y MAR001 (Martillos). Paso 2: PIN001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-161 — Filtrar por subcategoría

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-161)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por subcategoría</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al elegir una subcategoría (y una subcategoría de segundo nivel), se filtre por la más específica elegida, incluyendo sus subcategorías.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-16; D-96</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por Herramientas y la subcategoría Manuales.</td></tr><tr><td>2</td><td>Agregar la subcategoría 2 Martillos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: MAN001 y MAR001. Paso 2: MAR001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-162 — Opciones de subcategoría en cascada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-162)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Opciones de subcategoría en cascada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los desplegables de subcategoría ofrezcan solo las subcategorías activas de la categoría (o subcategoría) elegida, y queden vacíos si no se eligió ninguna.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-16 paso 3; CU-08 (postcondición); D-96, D-97</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla sin categoría.</td></tr><tr><td>2</td><td>Elegir la categoría Herramientas.</td></tr><tr><td>3</td><td>Elegir además la subcategoría Manuales.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: ambos desplegables vacíos. Paso 2: subcategoría ofrece Manuales y Neumáticas (no Eléctricas, dada de baja); subcategoría 2, vacío. Paso 3: subcategoría 2 ofrece Martillos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-163 — Filtrar por modelo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-163)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por modelo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el filtro por modelo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-17; D-98</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por el modelo X100.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestran MAR001 y PIN001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-164 — Filtrar por tamaño

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-164)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por tamaño</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el filtro por tamaño.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-18; D-98</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por el tamaño Grande.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestran MAR001 y MAN001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-165 — Filtrar por marca

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-165)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por marca</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el filtro por marca, que alcanza también a los fraccionados (heredan la marca de su paquete).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-19; D-97, D-98, D-419</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por la marca Bahco.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestran TOR001, TOR001F y PIN001 (BAJ001 no, está dado de baja).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-166 — Filtrar por estado de stock

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-166)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtrar por estado de stock</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el filtro por estado de stock.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-20; RF-03; D-98, D-419</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por &quot;Sin stock&quot;.</td></tr><tr><td>2</td><td>Filtrar por &quot;Stock bajo&quot;.</td></tr><tr><td>3</td><td>Filtrar por &quot;Stock ideal&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: PIN001 y TOR001F. Paso 2: MAR001. Paso 3: TOR001 y MAN001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-167 — Buscar por nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-167)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar por nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la búsqueda por nombre: los que contienen el texto, sin distinguir mayúsculas ni los espacios de los extremos; sin texto no se restringe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-21; D-95, D-419</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;TORNI&quot; por nombre.</td></tr><tr><td>2</td><td>Buscar &quot;martillo&quot;.</td></tr><tr><td>3</td><td>Buscar sin texto.</td></tr><tr><td>4</td><td>Buscar &quot;xyz&quot;.</td></tr><tr><td>5</td><td>Buscar &quot;  martillo  &quot; (con espacios en los extremos).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: TOR001, TOR001F y MAN001 (Destornillador). Paso 2: MAR001. Paso 3: los cinco activos. Paso 4: ninguno. Paso 5: MAR001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-168 — Buscar por código

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-168)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Buscar por código</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la búsqueda por código: los que contienen el texto, sin distinguir mayúsculas; sin texto no se restringe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-22; D-95, D-419</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;tor001&quot; por código.</td></tr><tr><td>2</td><td>Buscar &quot;R00&quot;.</td></tr><tr><td>3</td><td>Buscar sin texto.</td></tr><tr><td>4</td><td>Buscar &quot;Tornillo&quot; (un nombre, no un código).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: TOR001 y TOR001F. Paso 2: TOR001, TOR001F y MAR001. Paso 3: los cinco activos. Paso 4: ninguno.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-169 — Los filtros se combinan

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-169)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los filtros se combinan</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que cada filtro y la búsqueda conserven los demás criterios aplicados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-15 a CU-22 (paso 4: conservar los demás filtros); RF-05; D-419</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Tipo Empaquetado, marca Bahco y buscar &quot;pint&quot; por nombre.</td></tr><tr><td>2</td><td>Tipo Fraccionado y categoría Herramientas.</td></tr><tr><td>3</td><td>Marca Stanley y estado &quot;Stock ideal&quot;.</td></tr><tr><td>4</td><td>Categoría Pinturas y buscar &quot;tor&quot; por código.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: PIN001. Paso 2: TOR001F. Paso 3: MAN001. Paso 4: ninguno.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-170 — Total de resultados con filtros

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-170)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Total de resultados con filtros</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el total de resultados cuente los productos que cumplen los filtros.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-15 a CU-22 (paso 5); D-93</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Filtrar por la marca Bahco.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El total es 3.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-171 — Los filtros ofrecen solo opciones activas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-171)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los filtros ofrecen solo opciones activas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los filtros ofrezcan solo las clasificaciones activas (y, en categoría, solo las raíz), y los tres estados de stock.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-16 a CU-20 (paso 2); CU-08 (postcondición); D-96, D-97</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Categoría: Herramientas y Pinturas. Marca: Bahco y Stanley. Modelo: B640 y X100. Tamaño: Chico y Grande. Estado: Sin stock, Stock bajo y Stock ideal.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-172 — Al filtrar se actualizan los desplegables y el contador

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-172)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al filtrar se actualizan los desplegables y el contador</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al filtrar desde la pantalla (sin recargarla), la respuesta traiga, marcados para reemplazar a los de la pantalla, los desplegables de categoría y de subcategoría, los de marca, modelo y tamaño (solo con las activas y conservando lo elegido) y el contador de productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-15 a CU-22 (paso 5); CU-16 paso 3; CU-17 a CU-19 (paso 2); D-96, D-97, D-102, D-103, D-909</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Desde la pantalla, elegir la categoría Herramientas (pedido de la pantalla sin recargar).</td></tr><tr><td>2</td><td>Desde la pantalla, filtrar por la marca Bahco.</td></tr><tr><td>3</td><td>Desde la pantalla, buscar &quot;martillo&quot; por nombre.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta ofrece Neumáticas (que solo aparece en el desplegable, porque no tiene productos) y no Eléctricas, y lista TOR001, TOR001F, MAN001 y MAR001; los desplegables de categoría, la grilla de marca, modelo, estado y tamaño y el contador llegan marcados para reemplazar a los de la pantalla, y el contador dice &quot;4 productos&quot;. Paso 2: ofrece Stanley, X100 y Grande, y no Vieja, Z900 ni Gigante (dados de baja); Bahco queda elegida. Paso 3: el contador dice &quot;1 producto&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-174 — Una subcategoría que no corresponde se descarta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-174)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una subcategoría que no corresponde se descarta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una subcategoría que no es hija de lo elegido en el nivel anterior (o que llega sin categoría) no se use para filtrar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-16 (paso 3); D-96, D-101, D-419</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Categoría Pinturas con la subcategoría Manuales (que es de Herramientas).</td></tr><tr><td>2</td><td>Categoría Herramientas, subcategoría Neumáticas y subcategoría 2 Martillos (que es de Manuales).</td></tr><tr><td>3</td><td>Subcategoría Manuales, sin categoría.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: PIN001 (Manuales se descarta). Paso 2: ninguno (se filtra por Neumáticas, que no tiene productos; Martillos se descarta). Paso 3: los cinco activos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-175 — Una clasificación dada de baja no filtra

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-175)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una clasificación dada de baja no filtra</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si se pide filtrar por una categoría, subcategoría, marca, modelo o tamaño dado de baja, ese filtro se ignore (como &quot;Todas&quot;).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-16 a CU-19 (paso 2); D-97, D-101, D-419</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Categoría Viejas.</td></tr><tr><td>2</td><td>Categoría Herramientas con la subcategoría Eléctricas.</td></tr><tr><td>3</td><td>Marca Vieja.</td></tr><tr><td>4</td><td>Modelo Z900.</td></tr><tr><td>5</td><td>Tamaño Gigante.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los cinco activos. Paso 2: TOR001, TOR001F, MAN001 y MAR001 (como con Herramientas sola). Pasos 3 a 5: los cinco activos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-173 — Las consultas no se anuncian

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-173)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las consultas no se anuncian</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que consultar y filtrar el inventario no anuncie ninguna operación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-91</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario). Hay un oyente de prueba anotado en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inventario.</td></tr><tr><td>2</td><td>Filtrar por marca Bahco y buscar &quot;tor&quot; por código.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se recibe ningún anuncio.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 10. Los filtros se actualizan sin recargar

#### CP-177 — El alta o la baja de una clasificación avisa a la pantalla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-177)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta o la baja de una clasificación avisa a la pantalla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, cuando el alta o la baja de una clasificación se realiza, la respuesta avise a la pantalla del inventario que las clasificaciones cambiaron.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07 a CU-14; D-103</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos: el usuario tiene todos los permisos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Para la baja, existe la clasificación &quot;Sin uso&quot;, sin productos. Se prueba con las cuatro clasificaciones.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta &quot;Nueva&quot;.</td></tr><tr><td>2</td><td>Confirmar la baja de &quot;Sin uso&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos, la respuesta trae el aviso de que las clasificaciones cambiaron (evento clasificacionesActualizadas).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-178 — Si la operación no se realiza, no avisa

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-178)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si la operación no se realiza, no avisa</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el alta o la baja de una clasificación no se realiza, la respuesta no avise a la pantalla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07 a CU-14; D-103</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Simulador de permisos: el usuario tiene todos los permisos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Se prueba con las cuatro clasificaciones.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta una clasificación sin nombre.</td></tr><tr><td>2</td><td>Confirmar la baja de una clasificación que no existe.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos, la respuesta no trae el aviso.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-180 — La pantalla vuelve a filtrar cuando cambian las clasificaciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-180)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pantalla vuelve a filtrar cuando cambian las clasificaciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el formulario de filtros de la pantalla escuche el aviso de que las clasificaciones cambiaron, para volver a pedir la lista con los filtros elegidos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-15 a CU-22; D-103</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El formulario de filtros vuelve a filtrar cuando recibe el aviso clasificacionesActualizadas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 11. Alta de producto empaquetado

#### CP-181 — Sin sesión iniciada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-181)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión iniciada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin sesión iniciada, ningún pedido del alta (formulario, agregar, cancelar, confirmar) se atienda.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 (precondición); CO-01, CO-02 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay ninguna sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de alta.</td></tr><tr><td>2</td><td>Enviar &quot;Agregar&quot;.</td></tr><tr><td>3</td><td>Enviar &quot;Cancelar&quot; en la confirmación.</td></tr><tr><td>4</td><td>Enviar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los cuatro pasos se redirige a la pantalla de inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-183 — Botón de alta según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-183)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón de alta según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón &quot;Agregar producto&quot; de la pantalla del inventario se muestre solo si el usuario tiene el permiso de alta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-105</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). Simulador de permisos (DEP-08): en el paso 2, el empleado no tiene el permiso de alta (sí el de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inventario.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario sin el permiso de alta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En el paso 1 aparece el botón &quot;Agregar producto&quot;; en el paso 2, no.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-184 — Sin el permiso de alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-184)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso de alta, los pedidos del alta informen que no tiene acceso y no registren nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-105</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). No hay productos registrados. Simulador de permisos (DEP-08): el empleado no tiene el permiso de alta. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de alta.</td></tr><tr><td>2</td><td>Enviar &quot;Agregar&quot; con los datos válidos.</td></tr><tr><td>3</td><td>Enviar &quot;Cancelar&quot; en la confirmación con los mismos datos.</td></tr><tr><td>4</td><td>Enviar &quot;Confirmar&quot; con los mismos datos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los cuatro pasos se informa que no tiene acceso. No se registra ningún producto ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-185 — El formulario ofrece las clasificaciones activas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-185)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El formulario ofrece las clasificaciones activas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el formulario de alta ofrezca solo las categorías (de cualquier nivel), marcas, modelos y tamaños activos, los dos tipos de medición y el campo del código del fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 pasos 2-4; CO-01 y su DSD; D-97</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen activos la categoría Fijaciones y su subcategoría Tornillos, la marca Bahco, el modelo B640 y el tamaño 6x40 mm; y dados de baja la categoría Viejas, la marca Vieja, el modelo Z900 y el tamaño Gigante.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de alta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Categoría: Fijaciones y Tornillos. Marca: Bahco. Modelo: B640. Tamaño: 6x40 mm. Tipo de medición: Unidades y Peso. Incluye el código del fraccionado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-186 — &quot;Agregar&quot; pide confirmación sin registrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-186)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Agregar&quot; pide confirmación sin registrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con datos válidos, &quot;Agregar&quot; muestre la confirmación con el nombre del producto entre comillas, sin registrar nada todavía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 5; D-106</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). No hay productos registrados. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Agregar&quot; con los datos válidos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se pregunta si está seguro de que quiere agregar el producto &quot;Caja de tornillos 6x40&quot;. No se registra ningún producto ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-187 — &quot;Cancelar&quot; vuelve al formulario con los datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-187)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cancelar&quot; vuelve al formulario con los datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al cancelar en la confirmación, se vuelva al formulario de alta con los datos que se habían cargado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 pasos 3 y 5; D-106, D-421</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). No hay productos registrados. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Cancelar&quot; con los datos válidos, marcado como fraccionable y con código de fraccionado TOR001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra el formulario con el nombre, el código, la marca y el código del fraccionado cargados, sin la confirmación. No se registra nada ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-188 — &quot;Confirmar&quot; registra el producto

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-188)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Confirmar&quot; registra el producto</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al confirmar, se registre el producto con su precio de venta, se anuncie la operación, se recargue la pantalla y el mensaje de éxito aparezca arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 8 y postcondición; CO-02; RF-06; RNF-10; D-107, D-108</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). No hay productos registrados. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con los datos válidos.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: queda registrado TOR001 con sus datos y precio de venta 2240,00, sin fraccionado; la respuesta recarga la pantalla; se anuncia &quot;Alta de producto&quot;, detalle &quot;Caja de tornillos 6x40&quot;, éxito sí. Paso 2: arriba de la lista aparece Producto &quot;Caja de tornillos 6x40&quot; registrado con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-189 — Confirmar un fraccionable registra los dos productos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-189)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar un fraccionable registra los dos productos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al confirmar un producto fraccionable, se registren el empaquetado y su fraccionado, con una sola notificación y un solo mensaje que nombran a los dos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 pasos 4 y 8; CU-04; CO-02; D-107, D-108</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). No hay productos registrados. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con los datos válidos, marcado como fraccionable y con código de fraccionado TOR001F.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: quedan registrados TOR001 y su fraccionado TOR001F, &quot;Caja de tornillos 6x40 - a granel&quot;; se anuncia una vez &quot;Alta de producto&quot;, detalle &quot;Caja de tornillos 6x40 y Caja de tornillos 6x40 - a granel&quot;. Paso 2: aparece Productos &quot;Caja de tornillos 6x40&quot; y &quot;Caja de tornillos 6x40 - a granel&quot; registrados con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-190 — Los datos opcionales pueden quedar vacíos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-190)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los datos opcionales pueden quedar vacíos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el formulario acepte vacíos el precio de compra, el stock, el umbral mínimo y la cantidad de reposición, que toman sus valores por defecto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 2; CO-02; D-01, D-35</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con los datos válidos, dejando vacíos el precio de compra, el stock, el umbral y la reposición.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Queda registrado TOR001 con precio de compra 0, precio de venta 0 y stock 0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-191 — Los códigos se convierten a mayúsculas

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-191)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los códigos se convierten a mayúsculas</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el formulario convierta a mayúsculas el código del producto y el del fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 6; D-104, D-109</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con los datos válidos, con código &quot;tor001&quot;, marcado como fraccionable y con código de fraccionado &quot;tor001f&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Quedan registrados TOR001 y TOR001F.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-192 — Un dato inválido se informa en su campo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-192)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un dato inválido se informa en su campo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al enviar &quot;Agregar&quot;, un dato faltante o inválido se informe en su campo, sin pedir la confirmación ni registrar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 6 y excepción 6; CO-02 y su DSD; D-57, D-59</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). No hay productos registrados. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="16" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Agregar&quot; con los datos válidos, pero sin nombre.</td></tr><tr><td>2</td><td>Lo mismo, sin código.</td></tr><tr><td>3</td><td>Lo mismo, con código &quot;TOR 001&quot;.</td></tr><tr><td>4</td><td>Lo mismo, sin marca.</td></tr><tr><td>5</td><td>Lo mismo, sin tipo de medición.</td></tr><tr><td>6</td><td>Lo mismo, con contenido por paquete 0.</td></tr><tr><td>7</td><td>Lo mismo, con precio de compra -1.</td></tr><tr><td>8</td><td>Lo mismo, con umbral 2,5.</td></tr><tr><td>9</td><td>Lo mismo, marcado como fraccionable y sin código de fraccionado.</td></tr><tr><td>10</td><td>Lo mismo, marcado como fraccionable y con código de fraccionado TOR001 (el mismo del paquete).</td></tr><tr><td>11</td><td>Lo mismo, sin marcar como fraccionable y con código de fraccionado TOR001F.</td></tr><tr><td>12</td><td>Lo mismo, con contenido por paquete 2,5 (se mide por unidades).</td></tr><tr><td>13</td><td>Lo mismo, con precio de compra 5.000.000.000 (el precio de venta sería 11.200.000.000, mayor al máximo).</td></tr><tr><td>14</td><td>Lo mismo, con cantidad de reposición 0.</td></tr><tr><td>15</td><td>Lo mismo, con stock -1.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada paso informa el error en su campo (nombre, código, código, marca, tipo de medición, contenido, precio de compra, umbral, código del fraccionado, código del fraccionado, código del fraccionado, contenido, precio de compra, reposición, stock), sin la confirmación. No se registra nada ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-193 — Largo del nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-193)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Largo del nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el nombre admita hasta 89 caracteres.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 2; D-58</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Agregar&quot; con los datos válidos y un nombre de 89 caracteres.</td></tr><tr><td>2</td><td>Lo mismo, con 90 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide la confirmación. Paso 2: error en el nombre, sin la confirmación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-194 — Código repetido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-194)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Código repetido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el código ya lo tiene otro producto (empaquetado o fraccionado), el error informe el nombre y el modelo de ese producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 7 y excepción 7a</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm. Paso 2: existe TOR001, &quot;Caja de tornillos 6x40&quot; (modelo B640). Paso 3: existe CLV001 con su fraccionado CLV001F, &quot;Caja de clavos 2 pulgadas - a granel&quot; (modelo B640). Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Preparar los datos válidos con nombre &quot;Otro producto&quot;.</td></tr><tr><td>2</td><td>Enviar &quot;Agregar&quot; con código TOR001.</td></tr><tr><td>3</td><td>Enviar &quot;Agregar&quot; con código CLV001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: error en el código con &quot;Caja de tornillos 6x40&quot; y B640. Paso 3: error en el código con &quot;Caja de clavos 2 pulgadas - a granel&quot; y B640. No se registra &quot;Otro producto&quot; ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-195 — Código del fraccionado repetido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-195)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Código del fraccionado repetido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el código del fraccionado ya lo tiene otro producto, el error se informe en el código del fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 7 y excepción 7b</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640, el tamaño 6x40 mm y el producto TOR001. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Agregar&quot; con los datos válidos, código CLV002, marcado como fraccionable y con código de fraccionado TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Error en el código del fraccionado. No se registra CLV002 ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-196 — Al confirmar, los datos ya no son válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-196)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar, los datos ya no son válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si entre &quot;Agregar&quot; y &quot;Confirmar&quot; otro usuario registró el mismo código, la confirmación vuelva al formulario con el error, sin registrar ni recargar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 7 y excepción 7a</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). No hay productos registrados. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Agregar&quot; con los datos válidos.</td></tr><tr><td>2</td><td>Otro usuario registra TOR001.</td></tr><tr><td>3</td><td>Enviar &quot;Confirmar&quot; con los mismos datos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra el formulario con el error en el código, sin recargar la pantalla. Queda un solo TOR001 (el del paso 2) y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-197 — Falla inesperada al registrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-197)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al registrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, ante una falla inesperada al registrar, no quede nada registrado, se anuncie la falla y, al recargarse la pantalla, se informe que no se pudo arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-79, D-107, D-108</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). No hay productos registrados. Hay un oyente de prueba en el anuncio de operaciones. La base de datos falla al guardar el producto (&quot;conexión perdida&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con los datos válidos.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta recarga la pantalla; no se registra nada; se anuncia &quot;Alta de producto&quot;, detalle &quot;Caja de tornillos 6x40&quot;, éxito no, error &quot;conexión perdida&quot;. Paso 2: arriba de la lista se informa que no se pudo registrar el producto.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 11.1 Lotes y descuento por expiración en el alta

#### CP-100 — Un expirable con stock: primero los lotes, después el descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-100)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un expirable con stock: primero los lotes, después el descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al confirmar el alta de un producto expirable con stock, el producto quede registrado, el descuento se pida una sola vez y por el paquete, y la respuesta lleve primero a la carga automática de los lotes del paquete y, al confirmarla, a la ventana del alta del descuento.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 8; CU-04; CU-90 paso 1, paso 5 y postcondición; CU-91 precondición y paso 1; DEP-07a; D-76, D-216, D-734, D-740</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario, de alta de producto y de cargar lotes). No hay productos registrados. Hay un oyente de prueba en el anuncio de operaciones. Simulador de descuentos que devuelve la dirección de la ventana del alta del descuento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con los datos válidos, marcado como expirable.</td></tr><tr><td>2</td><td>Lo mismo, marcado también como fraccionable, con código de fraccionado TOR001F.</td></tr><tr><td>3</td><td>En cada caso, pedir la ventana a la que lleva la respuesta, cargar las 40 unidades en un lote que vence en 60 días y confirmar.</td></tr><tr><td>4</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: TOR001 (y TOR001F en el paso 2) quedan registrados como expirables; se anuncia el alta con éxito; se pide el descuento una sola vez, con el usuario y TOR001; la respuesta lleva a la carga automática de los lotes de TOR001, sin recargar la pantalla. Paso 3: la ventana dice Cargue las 40 unidades restantes para continuar; al confirmar, TOR001 tiene el lote y la respuesta lleva a la dirección recibida de descuentos. Paso 4: aparecen el mensaje de éxito del alta y el de los lotes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-101 — Cuándo no se pide el descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-101)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cuándo no se pide el descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta termine como siempre, recargando la pantalla, cuando el producto no es expirable, cuando es expirable sin stock y descuentos responde que no hay ventana para el usuario (no tiene el permiso) o cuando el producto no se pudo registrar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 8; CU-90; DEP-07a; D-107, D-216, D-217, D-740</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). No hay productos registrados. Simulador de descuentos que devuelve la dirección de la ventana, o nada en el caso 2.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con los datos válidos, no expirable.</td></tr><tr><td>2</td><td>Enviar &quot;Confirmar&quot; con los datos válidos, marcado como expirable y con stock 0; descuentos responde que no hay ventana.</td></tr><tr><td>3</td><td>Lo mismo, con la base de datos fallando al guardar el producto (&quot;conexión perdida&quot;).</td></tr><tr><td>4</td><td>En cada caso, pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Casos 1 y 2: la respuesta recarga la pantalla, TOR001 queda registrado y aparece el mensaje de éxito, sin avisos; en el caso 1 no se pide el descuento y en el 2 se pide una vez. Caso 3: la respuesta recarga la pantalla, no se registra nada, no se pide el descuento y se informa que no se pudo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-102 — Falla del módulo de descuentos después del alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-102)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla del módulo de descuentos después del alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si falla el pedido del descuento, el alta no se deshaga: el producto queda registrado, igual se cargan sus lotes (tiene stock) y al confirmarlos se recarga la pantalla con el mensaje de éxito y el aviso de que no se pudo solicitar el descuento.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90 secuencia alternativa 3; CU-119; DEP-07a; D-216, D-217, D-740</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario, de alta de producto y de cargar lotes). No hay productos registrados. Hay un oyente de prueba en el anuncio de operaciones. Simulador de descuentos que falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con los datos válidos, marcado como expirable y fraccionable, con código de fraccionado TOR001F.</td></tr><tr><td>2</td><td>Cargar las 40 unidades de TOR001 en un lote que vence en 60 días y confirmar.</td></tr><tr><td>3</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: TOR001 y TOR001F quedan registrados; se anuncia una vez &quot;Alta de producto&quot;, detalle &quot;Caja de tornillos 6x40 y Caja de tornillos 6x40 - a granel&quot;, éxito sí; la respuesta lleva a la carga automática de los lotes de TOR001. Paso 2: la respuesta recarga la pantalla. Paso 3: aparecen el mensaje de éxito, el de los lotes y el aviso No se pudo solicitar el descuento por expiración de &quot;Caja de tornillos 6x40&quot;. Puede crearlo desde la pantalla de descuentos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-111 — Integración: el alta de un expirable con stock, de punta a punta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-111)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Integración: el alta de un expirable con stock, de punta a punta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Prueba completa, sin simuladores: del alta a la carga de los lotes, a la ventana del descuento y, en un fraccionable, a la del fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90 pasos 1-2 y 5; CU-91 paso 1; DEP-07a; D-52, D-216, D-223, D-740</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario, de alta de producto, de alta del descuento por expiración y de cargar lotes). No hay productos registrados.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con los datos válidos, marcado como expirable; cargar las 40 unidades en un lote que vence en 60 días y confirmar.</td></tr><tr><td>2</td><td>En la ventana del descuento, confirmar &quot;Vencimiento tornillos&quot;, 25 % y 10 días; pedir la pantalla del inventario.</td></tr><tr><td>3</td><td>Repetir los pasos 1 y 2 con otro producto, TOR002, marcado también como fraccionable (TOR002F); después, en la ventana del fraccionado, &quot;Cancelar&quot;; pedir la pantalla del inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta del alta lleva a la carga de los lotes de TOR001; la de la carga, a la ventana del alta del descuento por expiración de TOR001, que pide el nombre, el porcentaje y los días de anticipación. Paso 2: TOR001 tiene su lote y su descuento; la respuesta recarga la pantalla, con los mensajes del alta, de los lotes y del descuento. Paso 3: lo mismo con TOR002, pero creado su descuento la respuesta lleva a la ventana de TOR002F; al cancelarla se recarga la pantalla con los mensajes del alta, de los lotes, del descuento de TOR002 y el aviso de que no se creó el de TOR002F.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1333 — Sin el permiso de cargar lotes, directo al descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1333)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de cargar lotes, directo al descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el usuario no tiene el permiso de cargar lotes, el alta de un expirable con stock lleve directo a la ventana del descuento, y que el producto quede con sus unidades por cargar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90 paso 1; RNF-05; D-735, D-740</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto, pero no el de cargar lotes). No hay productos registrados. Simulador de descuentos que devuelve la dirección de la ventana del alta del descuento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con los datos válidos, marcado como expirable.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: TOR001 queda registrado; se pide el descuento una vez; la respuesta lleva a la dirección recibida de descuentos; TOR001 no tiene lotes. Paso 2: aparece el mensaje de éxito del alta y, al lado de &quot;Ver lotes&quot; de TOR001, el aviso Faltan cargar 40 unidades.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1334 — Sin la ventana del descuento, los lotes y después la recarga

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1334)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin la ventana del descuento, los lotes y después la recarga</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si descuentos no devuelve una ventana (el usuario no puede crear el descuento), el alta de un expirable con stock lleve a la carga de sus lotes y, al confirmarla, recargue la pantalla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-90 excepción 1; CU-91 paso 1; D-740</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario, de alta de producto y de cargar lotes). No hay productos registrados. Simulador de descuentos que no devuelve una ventana.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con los datos válidos, marcado como expirable.</td></tr><tr><td>2</td><td>Cargar las 40 unidades en un lote que vence en 60 días y confirmar.</td></tr><tr><td>3</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: TOR001 queda registrado; se pide el descuento una vez; la respuesta lleva a la carga automática de los lotes de TOR001. Paso 2: TOR001 tiene el lote y la respuesta recarga la pantalla. Paso 3: aparecen el mensaje de éxito del alta y el de los lotes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1335 — Falla el pedido de la carga en el alta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1335)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla el pedido de la carga en el alta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si falla el pedido de la carga de los lotes, el alta no se deshaga: se avisa y se sigue a la ventana del descuento.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-217, D-740, D-741</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario, de alta de producto y de cargar lotes). No hay productos registrados. Hay un oyente de prueba en el anuncio de operaciones. Simulador de descuentos que devuelve la dirección de la ventana del alta del descuento. El pedido de la carga de los lotes falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con los datos válidos, marcado como expirable.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: TOR001 queda registrado; se anuncia una vez &quot;Alta de producto&quot;, éxito sí; la respuesta lleva a la dirección recibida de descuentos. Paso 2: aparecen el mensaje de éxito del alta y el aviso No se pudo solicitar la carga de lotes de &quot;Caja de tornillos 6x40&quot;. Puede cargarlos desde la pantalla de inventario.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1336 — Un expirable sin stock va directo al descuento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1336)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un expirable sin stock va directo al descuento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta de un expirable sin stock no abra la carga de los lotes: la respuesta lleva directo a la ventana del descuento.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 precondición; D-740</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario, de alta de producto y de cargar lotes). No hay productos registrados. Simulador de descuentos que devuelve la dirección de la ventana del alta del descuento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con los datos válidos, marcado como expirable y con stock 0.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">TOR001 queda registrado, sin lotes; se pide el descuento una vez; la respuesta lleva a la dirección recibida de descuentos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 12. Modificación de productos

#### CP-198 — Sin sesión iniciada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-198)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión iniciada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin sesión iniciada, ningún pedido de la modificación (formulario, guardar, cancelar, confirmar) se atienda.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02, CU-05 (precondición); CO-03, CO-07 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay ninguna sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el producto TOR001.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de modificación de TOR001.</td></tr><tr><td>2</td><td>Enviar &quot;Guardar&quot;.</td></tr><tr><td>3</td><td>Enviar &quot;Cancelar&quot; en la confirmación.</td></tr><tr><td>4</td><td>Enviar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los cuatro pasos se redirige a la pantalla de inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-200 — Botón de modificar según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-200)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón de modificar según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón de modificar de cada producto en la pantalla del inventario se muestre solo si el usuario tiene el permiso de modificar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-110</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Simulador de permisos (DEP-08): en el paso 2, el empleado no tiene el permiso de modificar (sí el de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, y el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; (no fraccionable; stock 40, precio de compra 1000,00, reposición 20).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inventario.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario sin el permiso de modificar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En el paso 1 aparece el botón de modificar de TOR001; en el paso 2, no.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-201 — Sin el permiso de modificar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-201)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de modificar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso de modificar, los pedidos de la modificación informen que no tiene acceso y no modifiquen nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-110</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Simulador de permisos (DEP-08): el empleado no tiene el permiso de modificar. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, y el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; (no fraccionable; stock 40, precio de compra 1000,00, reposición 20).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de modificación de TOR001.</td></tr><tr><td>2</td><td>Enviar &quot;Guardar&quot; con el nombre &quot;Otro nombre&quot;.</td></tr><tr><td>3</td><td>Enviar &quot;Cancelar&quot; con los mismos datos.</td></tr><tr><td>4</td><td>Enviar &quot;Confirmar&quot; con los mismos datos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los cuatro pasos se informa que no tiene acceso. TOR001 no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-202 — Formulario del empaquetado con sus datos actuales

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-202)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Formulario del empaquetado con sus datos actuales</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el formulario de modificación del empaquetado ofrezca solo los datos modificables (sin el stock), completos con su información actual, y solo las clasificaciones activas.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 paso 2; CO-03 y su DSD; D-97, D-113, D-179</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, y el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; (no fraccionable; stock 40, precio de compra 1000,00, reposición 20). Existen además la subcategoría Tornillos (activa) y, dados de baja, la categoría Viejas, la marca Vieja, el modelo Z900 y el tamaño Gigante.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de modificación de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El formulario tiene solo nombre, marca, modelo, categoría, tamaño, precio de compra y reposición, con &quot;Caja de tornillos 6x40&quot;, Bahco, Fijaciones, 1000,00 y 20; la página no tiene campo de stock. Ofrece solo las clasificaciones activas.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-203 — Formulario del fraccionado con sus datos actuales

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-203)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Formulario del fraccionado con sus datos actuales</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el formulario de modificación del fraccionado ofrezca solo el nombre, con su información actual.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-05 paso 2; CO-07; D-113, D-179</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (100 unidades por paquete, precio de compra 1000,00) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0, Sin stock).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de modificación de CLV001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El formulario tiene solo el nombre, con &quot;Caja de clavos 2 pulgadas - a granel&quot;; la página no tiene campo de stock.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-204 — Producto inexistente o dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-204)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Producto inexistente o dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el producto no existe o está dado de baja, el formulario, &quot;Guardar&quot; y &quot;Confirmar&quot; informen que no existe, sin modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-03 y su DSD; CU-02 (precondición); D-112</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, y el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; (no fraccionable; stock 40, precio de compra 1000,00, reposición 20).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario, enviar &quot;Guardar&quot; y enviar &quot;Confirmar&quot; de un producto que no existe.</td></tr><tr><td>2</td><td>Lo mismo, con TOR001 dado de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada pedido se informa que el producto no existe. No se modifica nada ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-205 — &quot;Guardar&quot; pide confirmación sin modificar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-205)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Guardar&quot; pide confirmación sin modificar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con datos válidos, &quot;Guardar&quot; pregunte si está seguro de modificar el producto, nombrándolo entre comillas, sin modificar nada todavía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 paso 3; CU-05 paso 3; D-111</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, y el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; (no fraccionable; stock 40, precio de compra 1000,00, reposición 20).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; de TOR001 con el nombre &quot;Caja de tornillos 8x50&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se pregunta si está seguro de que quiere modificar el producto &quot;Caja de tornillos 6x40&quot;. TOR001 no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-206 — &quot;Cancelar&quot; vuelve al formulario con los cambios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-206)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cancelar&quot; vuelve al formulario con los cambios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al cancelar en la confirmación, se vuelva al formulario de modificación con los cambios que se habían hecho.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 paso 3; D-111, D-421</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, y el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; (no fraccionable; stock 40, precio de compra 1000,00, reposición 20). Existe también la marca Stanley.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Cancelar&quot; de TOR001 con el nombre &quot;Caja de tornillos 8x50&quot; y la marca Stanley.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra el formulario con &quot;Caja de tornillos 8x50&quot; y Stanley, sin la confirmación. TOR001 no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-207 — &quot;Confirmar&quot; modifica el empaquetado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-207)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Confirmar&quot; modifica el empaquetado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al confirmar, se modifique el empaquetado y se recalcule su precio de venta, sin cambiar su stock aunque la pantalla reciba ese dato, se anuncie la operación, se recargue la pantalla y el mensaje de éxito, con el nombre nuevo, aparezca arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 pasos 4-6 y postcondición; CO-04; RF-06; RNF-10; D-112, D-114, D-179</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, y el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; (no fraccionable; stock 40, precio de compra 1000,00, reposición 20). Existe también la marca Stanley.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de TOR001 con nombre &quot;Caja de tornillos 8x50&quot;, marca Stanley, precio de compra 2000,00 y reposición 30; se envía además stock 35, aunque la pantalla no lo ofrece.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: TOR001 queda con esos datos y precio de venta 4480,00, y su stock sigue en 40; la respuesta recarga la pantalla; se anuncia &quot;Modificación de producto&quot;, detalle &quot;Caja de tornillos 8x50&quot;, éxito sí. Paso 2: arriba de la lista aparece Producto &quot;Caja de tornillos 8x50&quot; modificado con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-208 — Modificar un empaquetado actualiza su fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-208)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar un empaquetado actualiza su fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al modificar un empaquetado fraccionable, su fraccionado tome los datos que hereda y su nuevo precio, con un solo anuncio que nombra solo al empaquetado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 paso 5 y postcondición; CO-04; D-114</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (100 unidades por paquete, precio de compra 1000,00) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0, Sin stock). Existe también la marca Stanley.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de CLV001 con la marca Stanley y precio de compra 2000,00 (el resto sin cambios).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">CLV001F queda con la marca Stanley y precio de venta 44,80 (4480,00 / 100). Se anuncia una vez &quot;Modificación de producto&quot;, detalle &quot;Caja de clavos 2 pulgadas&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-209 — &quot;Confirmar&quot; modifica el fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-209)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Confirmar&quot; modifica el fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al confirmar, se modifique el nombre del fraccionado, sin cambiar su stock aunque la pantalla reciba ese dato, con su anuncio y su mensaje.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-05 pasos 4-6 y postcondición; CO-08; RNF-10; D-112, D-114, D-179</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (100 unidades por paquete, precio de compra 1000,00) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0, Sin stock).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de CLV001F con nombre &quot;Clavos sueltos&quot;; se envía además stock 15, aunque la pantalla no lo ofrece.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: CLV001F queda con &quot;Clavos sueltos&quot; y su stock sigue en 0; la respuesta recarga la pantalla; se anuncia &quot;Modificación de producto&quot;, detalle &quot;Clavos sueltos&quot;. Paso 2: aparece Producto &quot;Clavos sueltos&quot; modificado con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-211 — El precio de compra 0 es válido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-211)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El precio de compra 0 es válido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al modificar, el precio de compra admita 0, y entonces el precio de venta sea 0.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 paso 4; D-62</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, y el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; (no fraccionable; stock 40, precio de compra 1000,00, reposición 20).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de TOR001 con precio de compra 0.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">TOR001 queda con precio de compra 0 y precio de venta 0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-212 — Un dato inválido del empaquetado se informa en su campo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-212)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un dato inválido del empaquetado se informa en su campo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al enviar &quot;Guardar&quot;, un dato faltante o inválido del empaquetado se informe en su campo, sin pedir la confirmación ni modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 paso 4 y excepciones 4a y 4b; CO-04 y su DSD; D-59, D-61</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, y el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; (no fraccionable; stock 40, precio de compra 1000,00, reposición 20).</td></tr>
<tr><th rowspan="9" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; de TOR001 sin nombre.</td></tr><tr><td>2</td><td>Lo mismo, sin marca.</td></tr><tr><td>3</td><td>Lo mismo, sin precio de compra.</td></tr><tr><td>4</td><td>Lo mismo, con precio de compra -1.</td></tr><tr><td>5</td><td>Lo mismo, con precio de compra 1000,555.</td></tr><tr><td>6</td><td>Lo mismo, con precio de compra 5.000.000.000 (el precio de venta sería 11.200.000.000, mayor al máximo).</td></tr><tr><td>7</td><td>Lo mismo, sin reposición.</td></tr><tr><td>8</td><td>Lo mismo, con reposición 0.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada paso informa el error en su campo (nombre, marca, precio de compra ×4, reposición ×2), sin la confirmación. TOR001 no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-213 — Un dato inválido del fraccionado se informa en su campo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-213)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un dato inválido del fraccionado se informa en su campo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al enviar &quot;Guardar&quot;, un nombre faltante del fraccionado se informe en su campo, sin pedir la confirmación ni modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-05 paso 4 y excepción 4; CO-08; D-61</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (100 unidades por paquete, precio de compra 1000,00) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0, Sin stock).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; de CLV001F sin nombre.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa el error en el nombre, sin la confirmación. CLV001F no cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-214 — Largo del nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-214)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Largo del nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al modificar, el nombre admita hasta 89 caracteres en el empaquetado y hasta 100 en el fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 paso 2; CU-05 paso 2; D-58, D-113</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, y el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; (no fraccionable; stock 40, precio de compra 1000,00, reposición 20). Existe además el empaquetado fraccionable CLV001 con su fraccionado CLV001F.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; de TOR001 con un nombre de 89 caracteres.</td></tr><tr><td>2</td><td>Lo mismo, con 90 caracteres.</td></tr><tr><td>3</td><td>Enviar &quot;Guardar&quot; de CLV001F con un nombre de 100 caracteres.</td></tr><tr><td>4</td><td>Lo mismo, con 101 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 3: se pide la confirmación. Pasos 2 y 4: error en el nombre, sin la confirmación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-215 — Al confirmar, los datos ya no son válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-215)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar, los datos ya no son válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si entre &quot;Guardar&quot; y &quot;Confirmar&quot; otro usuario dio de baja la marca elegida, la confirmación vuelva al formulario con el error, sin modificar ni recargar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 excepción 4b; D-112</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, y el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; (no fraccionable; stock 40, precio de compra 1000,00, reposición 20). Existe también la marca Stanley, sin productos.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; de TOR001 con la marca Stanley.</td></tr><tr><td>2</td><td>Otro usuario da de baja la marca Stanley.</td></tr><tr><td>3</td><td>Enviar &quot;Confirmar&quot; con los mismos datos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra el formulario con el error en la marca, sin recargar la pantalla. TOR001 sigue con su marca y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-216 — Falla inesperada al modificar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-216)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al modificar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, ante una falla inesperada al guardar, no quede nada modificado, se anuncie la falla y, al recargarse la pantalla, se informe que no se pudo arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-48, D-79, D-112</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones. La base de datos falla al guardar el producto (&quot;conexión perdida&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, y el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; (no fraccionable; stock 40, precio de compra 1000,00, reposición 20).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de TOR001 con el nombre &quot;Caja de tornillos 8x50&quot;.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta recarga la pantalla; TOR001 no cambia; se anuncia &quot;Modificación de producto&quot;, detalle &quot;Caja de tornillos 8x50&quot;, éxito no, error &quot;conexión perdida&quot;. Paso 2: arriba de la lista se informa que no se pudo modificar el producto.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 13. Modificación del umbral mínimo

#### CP-217 — Sin sesión iniciada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-217)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión iniciada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin sesión iniciada, ningún pedido de la modificación del umbral se atienda.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26 (precondición); CO-30 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay ninguna sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el producto TOR001.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario del umbral de TOR001.</td></tr><tr><td>2</td><td>Enviar &quot;Guardar&quot;.</td></tr><tr><td>3</td><td>Enviar &quot;Cancelar&quot; en la confirmación.</td></tr><tr><td>4</td><td>Enviar &quot;Confirmar&quot;.</td></tr><tr><td>5</td><td>Enviar &quot;Sí&quot; a la pregunta por la reposición.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los cinco pasos se redirige a la pantalla de inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-218 — Botón del umbral según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-218)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón del umbral según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón para modificar el umbral mínimo (en el detalle del producto) se muestre solo si el usuario tiene el permiso de modificar productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-116</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Simulador de permisos (DEP-08): en el paso 2, el empleado no tiene el permiso de modificar productos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con stock 40 y umbral mínimo 10 (&quot;Stock ideal&quot;).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inventario.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario sin el permiso de modificar productos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En el paso 1 aparece el botón del umbral de TOR001; en el paso 2, no.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-219 — Sin el permiso de modificar productos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-219)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de modificar productos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso de modificar productos, los pedidos de la modificación del umbral informen que no tiene acceso y no modifiquen nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-116</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Simulador de permisos (DEP-08): el empleado no tiene el permiso de modificar productos. Hay un oyente de prueba en el anuncio de operaciones. La reposición automática es la real.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con stock 40 y umbral mínimo 10 (&quot;Stock ideal&quot;).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario del umbral de TOR001.</td></tr><tr><td>2</td><td>Enviar &quot;Guardar&quot; con umbral 50.</td></tr><tr><td>3</td><td>Enviar &quot;Cancelar&quot; con umbral 50.</td></tr><tr><td>4</td><td>Enviar &quot;Confirmar&quot; con umbral 50.</td></tr><tr><td>5</td><td>Enviar &quot;Sí&quot; a la pregunta por la reposición.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los cinco pasos se informa que no tiene acceso. El umbral sigue en 10, no se anuncia nada (tampoco &quot;Reposición automática&quot;).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-220 — Formulario con el umbral vigente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-220)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Formulario con el umbral vigente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el formulario muestre solo el umbral mínimo, completo con su valor vigente.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26 paso 2; CO-30</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con stock 40 y umbral mínimo 10 (&quot;Stock ideal&quot;).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario del umbral de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El formulario tiene solo el umbral mínimo, con 10.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-221 — Producto inexistente, dado de baja o fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-221)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Producto inexistente, dado de baja o fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el producto no existe, está dado de baja o es un fraccionado (no tiene umbral), los pedidos del umbral informen que no existe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-30 y su DSD; CU-26 (precondición); D-117</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones. La reposición automática es la real.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con stock 40 y umbral mínimo 10 (&quot;Stock ideal&quot;). Existe además el fraccionado CLV001F.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario, enviar &quot;Guardar&quot;, &quot;Confirmar&quot; y &quot;Sí&quot; para un producto que no existe.</td></tr><tr><td>2</td><td>Lo mismo, con TOR001 dado de baja.</td></tr><tr><td>3</td><td>Lo mismo, con el fraccionado CLV001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada pedido se informa que el producto no existe. No se anuncia nada (tampoco &quot;Reposición automática&quot;).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-222 — &quot;Guardar&quot; pide confirmación sin modificar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-222)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Guardar&quot; pide confirmación sin modificar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con un valor válido, &quot;Guardar&quot; pregunte si está seguro de modificar el umbral mínimo del producto, nombrándolo entre comillas, sin modificar nada todavía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26 paso 3; D-115</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con stock 40 y umbral mínimo 10 (&quot;Stock ideal&quot;).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; de TOR001 con umbral 25.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se pregunta si está seguro de que quiere modificar el umbral mínimo de &quot;Caja de tornillos 6x40&quot;. El umbral sigue en 10 y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-223 — &quot;Cancelar&quot; vuelve al formulario con el valor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-223)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cancelar&quot; vuelve al formulario con el valor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al cancelar en la confirmación, se vuelva al formulario con el valor que se había cargado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26 paso 3; D-115, D-421</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con stock 40 y umbral mínimo 10 (&quot;Stock ideal&quot;).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Cancelar&quot; de TOR001 con umbral 25.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra el formulario con 25, sin la confirmación. El umbral sigue en 10.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-224 — Confirmar sin quedar por debajo del umbral

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-224)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar sin quedar por debajo del umbral</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el stock no queda por debajo del umbral nuevo (queda por encima o igual), se guarde el umbral, se recalcule el estado, se anuncie la operación y se recargue la pantalla con el mensaje de éxito, sin preguntar por la reposición.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias y valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26 pasos 4-7 y postcondición; CO-31 y su DSD; RNF-10; D-11, D-118, D-119</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones. La reposición automática es la real.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con stock 40 y umbral mínimo 10 (&quot;Stock ideal&quot;).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de TOR001 con umbral 30.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr><tr><td>3</td><td>Repetir los pasos 1 y 2 con umbral 40 (igual al stock).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 3: TOR001 queda con el umbral nuevo y &quot;Stock ideal&quot;; la respuesta recarga la pantalla, sin preguntar por la reposición; se anuncia &quot;Modificación de umbral mínimo&quot;, detalle &quot;Caja de tornillos 6x40&quot;, éxito sí; no se anuncia &quot;Reposición automática&quot;. Pasos 2 y 4: arriba de la lista aparece Umbral mínimo de &quot;Caja de tornillos 6x40&quot; modificado con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-225 — Confirmar quedando por debajo: pregunta por la reposición

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-225)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar quedando por debajo: pregunta por la reposición</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el stock queda por debajo del umbral nuevo, se guarde el umbral y el modal pregunte si desea iniciar la reposición, sin pedirla todavía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26 paso 6 y su secuencia alternativa; D-41, D-64, D-117</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones. La reposición automática es la real.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con stock 40 y umbral mínimo 10 (&quot;Stock ideal&quot;).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de TOR001 con umbral 50 (el stock, 40, queda por debajo).</td></tr><tr><td>2</td><td>Responder &quot;No&quot;: pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: TOR001 queda con umbral 50 y &quot;Stock bajo&quot;; se anuncia una vez la operación; el modal pregunta si desea iniciar la reposición de &quot;Caja de tornillos 6x40&quot;, con el botón &quot;Sí&quot;; no se anuncia &quot;Reposición automática&quot;. Paso 2: aparece el mensaje de éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-226 — &quot;Sí&quot; inicia la reposición y recarga

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-226)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Sí&quot; inicia la reposición y recarga</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al responder &quot;Sí&quot;, se pida la reposición automática a proveedores para el producto y se recargue la pantalla con el mensaje de éxito.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26 paso 6 (secuencia alternativa); RF-03; DEP-05; D-70, D-117</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones. La reposición automática es la real.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con stock 40 y umbral mínimo 10 (&quot;Stock ideal&quot;). Distribuidora Pérez S.R.L., activo, con T-40 &quot;Tornillos 6x40&quot; (TOR001, 900,00) en su catálogo. Las tareas se ejecutan en el momento.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de TOR001 con umbral 50.</td></tr><tr><td>2</td><td>Responder &quot;Sí&quot;.</td></tr><tr><td>3</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: se registra una consulta automática, a Pérez, con TOR001 por su cantidad de reposición, y la respuesta recarga la pantalla; la única operación que se anuncia es &quot;Reposición automática&quot;. Paso 3: aparece el mensaje de éxito del umbral.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-227 — Si falla el aviso a proveedores, el umbral se mantiene

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-227)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Si falla el aviso a proveedores, el umbral se mantiene</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el aviso a proveedores falla, el umbral quede guardado y la pantalla se recargue con el mensaje de éxito: la falla de la reposición la notifica proveedores.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-70, D-118</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Proveedores simulado (DEP-05): se registra cada pedido de reposición. En el paso 2, proveedores falla al recibir el pedido.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con stock 40 y umbral mínimo 10 (&quot;Stock ideal&quot;).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de TOR001 con umbral 50.</td></tr><tr><td>2</td><td>Responder &quot;Sí&quot;.</td></tr><tr><td>3</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: la respuesta recarga la pantalla y TOR001 sigue con umbral 50. Paso 3: aparece el mensaje de éxito, sin ningún aviso de error.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-228 — Un umbral inválido se informa en su campo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-228)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un umbral inválido se informa en su campo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al enviar &quot;Guardar&quot;, un umbral vacío, con decimales, negativo o no numérico se informe en su campo, sin pedir la confirmación ni modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26 paso 4 y excepción 4; CO-31 y su DSD; D-119</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con stock 40 y umbral mínimo 10 (&quot;Stock ideal&quot;).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; de TOR001 sin umbral.</td></tr><tr><td>2</td><td>Lo mismo, con 2,5.</td></tr><tr><td>3</td><td>Lo mismo, con -1.</td></tr><tr><td>4</td><td>Lo mismo, con &quot;diez&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada paso informa el error en el umbral, sin la confirmación. El umbral sigue en 10 y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-229 — El umbral 0 es válido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-229)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El umbral 0 es válido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el umbral mínimo admita 0.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26 paso 4</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con stock 40 y umbral mínimo 10 (&quot;Stock ideal&quot;).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; de TOR001 con umbral 0.</td></tr><tr><td>2</td><td>Enviar &quot;Confirmar&quot; con umbral 0.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide la confirmación. Paso 2: TOR001 queda con umbral 0.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-230 — Al confirmar, un valor inválido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-230)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar, un valor inválido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si &quot;Confirmar&quot; recibe un umbral inválido, se vuelva al formulario con el error, sin modificar ni recargar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26 excepción 4; CO-31</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con stock 40 y umbral mínimo 10 (&quot;Stock ideal&quot;).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de TOR001 con umbral -5.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra el formulario con el error en el umbral, sin recargar la pantalla. El umbral sigue en 10 y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-231 — Falla inesperada al modificar el umbral

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-231)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al modificar el umbral</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, ante una falla inesperada al guardar, no quede nada modificado, se anuncie la falla, no se pregunte por la reposición y, al recargarse la pantalla, se informe que no se pudo arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-48, D-79, D-118</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones. La reposición automática es la real. La base de datos falla al guardar el producto (&quot;conexión perdida&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con stock 40 y umbral mínimo 10 (&quot;Stock ideal&quot;).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de TOR001 con umbral 50.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta recarga la pantalla; el umbral sigue en 10; se anuncia &quot;Modificación de umbral mínimo&quot;, éxito no, error &quot;conexión perdida&quot;; no se anuncia &quot;Reposición automática&quot;. Paso 2: arriba de la lista se informa que no se pudo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 14. Integración con proveedores (omitida hasta implementarlo)

#### CP-232 — &quot;Sí&quot; inicia una consulta de reposición

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-232)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Sí&quot; inicia una consulta de reposición</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica, sin simuladores, que al responder &quot;Sí&quot; el módulo de proveedores registre una consulta de disponibilidad automática para el producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla y módulo de proveedores), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26 paso 6; CU-35; DEP-05; D-52, D-1036</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Módulo de proveedores real. Las tareas se ejecutan en el momento.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con stock 40, umbral mínimo 10 (&quot;Stock ideal&quot;) y cantidad de reposición 20. Distribuidora Pérez S.R.L., activo, con T-40 &quot;Tornillos 6x40&quot; (TOR001, 900,00) en su catálogo.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de TOR001 con umbral 50.</td></tr><tr><td>2</td><td>Responder &quot;Sí&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Existe una consulta de disponibilidad automática pendiente, a Pérez, con 20 TOR001 (su cantidad de reposición, CU-35).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 15. Modificación de la fórmula de cálculo

#### CP-233 — Sin sesión iniciada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-233)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión iniciada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin sesión iniciada, ningún pedido de la modificación de la fórmula se atienda.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24 (precondición); CO-25 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay ninguna sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de la fórmula.</td></tr><tr><td>2</td><td>Enviar &quot;Guardar&quot;.</td></tr><tr><td>3</td><td>Enviar &quot;Cancelar&quot; en la confirmación.</td></tr><tr><td>4</td><td>Enviar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los cuatro pasos se redirige a la pantalla de inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-235 — Botón de la fórmula según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-235)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón de la fórmula según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón para modificar la fórmula se muestre solo al gerente, y que la fórmula vigente la vean todos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-121, D-127</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Paso 1: sesión del gerente. Paso 2: sesión de un empleado.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 %, ganancia 103 %.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inventario como gerente.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario como empleado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos se ve la fórmula vigente (100% + 21% + 103%) / 100 = 2,24. El botón para modificarla aparece solo en el paso 1.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-236 — Sin el permiso de modificar la fórmula

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-236)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de modificar la fórmula</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso de modificar la fórmula, los pedidos de la modificación informen que no tiene acceso y no modifiquen nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24 (precondición); RF-20; D-121</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario, pero no el de modificar la fórmula). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 %, ganancia 103 %. Existe el empaquetado TOR001 con precio de venta 2240,00.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de la fórmula.</td></tr><tr><td>2</td><td>Enviar &quot;Guardar&quot; con IVA 10 y ganancia 40.</td></tr><tr><td>3</td><td>Enviar &quot;Cancelar&quot; con IVA 10 y ganancia 40.</td></tr><tr><td>4</td><td>Enviar &quot;Confirmar&quot; con IVA 10, ganancia 40 y la contraseña.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los cuatro pasos se informa que no tiene acceso. La fórmula sigue en 21 y 103, TOR001 sigue a 2240,00 y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-237 — Formulario con los parámetros vigentes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-237)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Formulario con los parámetros vigentes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el formulario muestre solo el IVA y la ganancia, completos con los valores vigentes, junto a la expresión resultante.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24 paso 2; CO-25 y su DSD; D-127</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario gerente activo, con la contraseña &quot;Clave-del-gerente-1&quot; (tiene el permiso de modificar la fórmula).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 %, ganancia 103 % (factor 2,24).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de la fórmula.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El formulario tiene solo el IVA (21) y la ganancia (103), y se muestra la expresión (100% + 21% + 103%) / 100 = 2,24.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-238 — &quot;Guardar&quot; muestra la nueva expresión y pide la contraseña

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-238)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Guardar&quot; muestra la nueva expresión y pide la contraseña</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con parámetros válidos, &quot;Guardar&quot; muestre la nueva expresión, avise que se modificarán los precios de todos los productos y pida la contraseña, sin modificar nada todavía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24 pasos 3-5; CO-26 y su DSD; DSS CU-24; D-120</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario gerente activo, con la contraseña &quot;Clave-del-gerente-1&quot; (tiene el permiso de modificar la fórmula). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 %, ganancia 103 % (factor 2,24). Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con precio de compra 1000,00 (precio de venta 2240,00).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; con IVA 10 y ganancia 40.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra la expresión (100% + 10% + 40%) / 100 = 1,50, el aviso de que se modificarán los precios de todos los productos y el campo de la contraseña. La fórmula sigue en 21 y 103, TOR001 sigue a 2240,00 y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-239 — &quot;Cancelar&quot; vuelve al formulario con los parámetros

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-239)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cancelar&quot; vuelve al formulario con los parámetros</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al cancelar en la confirmación, se vuelva al formulario con los parámetros que se habían cargado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24 secuencia alternativa 6; D-120, D-421</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario gerente activo, con la contraseña &quot;Clave-del-gerente-1&quot; (tiene el permiso de modificar la fórmula).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 %, ganancia 103 % (factor 2,24).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Cancelar&quot; con IVA 10 y ganancia 40.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra el formulario con 10 y 40, sin el aviso. La fórmula sigue en 21 y 103.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-240 — Confirmar con la contraseña correcta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-240)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar con la contraseña correcta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con la contraseña correcta, se registre la fórmula nueva, se recalculen los precios de venta (CU-23), se anuncie la operación y se recargue la pantalla con el mensaje de éxito y la fórmula nueva.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24 pasos 6-8 y postcondición; CU-23; CO-27 y su DSD; RF-06; RNF-10; D-45, D-124, D-125</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario gerente activo, con la contraseña &quot;Clave-del-gerente-1&quot; (tiene el permiso de modificar la fórmula). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 %, ganancia 103 % (factor 2,24). Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con precio de compra 1000,00 (precio de venta 2240,00). Existe además el empaquetado fraccionable CLV001 (precio de compra 1000,00, 100 unidades por paquete) con su fraccionado CLV001F.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con IVA 10, ganancia 40 y la contraseña &quot;Clave-del-gerente-1&quot;.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta recarga la pantalla; la fórmula queda en 10 y 40; TOR001 pasa a 1500,00 y CLV001F a 15,00; se anuncia &quot;Modificación de fórmula de cálculo&quot;, detalle &quot;IVA 10 %, ganancia 40 %. Se actualizaron los precios de todos los productos según la nueva fórmula.&quot;, éxito sí. Paso 2: arriba de la lista aparece &quot;Fórmula de cálculo modificada con éxito&quot; y se ve la fórmula (100% + 10% + 40%) / 100 = 1,50.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-241 — Contraseña incorrecta: no se aplica y se vuelve a pedir

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-241)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Contraseña incorrecta: no se aplica y se vuelve a pedir</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con la contraseña vacía o incorrecta, se informe el error en la contraseña, no se aplique nada y se vuelva a la confirmación con los parámetros cargados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24 excepción 7; CO-27 (precondición) y su DSD; D-45, D-122</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario gerente activo, con la contraseña &quot;Clave-del-gerente-1&quot; (tiene el permiso de modificar la fórmula). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 %, ganancia 103 % (factor 2,24). Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con precio de compra 1000,00 (precio de venta 2240,00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con IVA 10, ganancia 40 y sin contraseña.</td></tr><tr><td>2</td><td>Lo mismo, con la contraseña &quot;otra-clave&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada paso: el error está en la contraseña; se sigue en la confirmación, con el aviso y la expresión (100% + 10% + 40%) / 100 = 1,50; no se recarga la pantalla. La fórmula sigue en 21 y 103, TOR001 sigue a 2240,00 y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-242 — Sin límite de intentos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-242)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin límite de intentos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, después de varias contraseñas incorrectas, la correcta aplique la fórmula.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24 excepción 7; D-122</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario gerente activo, con la contraseña &quot;Clave-del-gerente-1&quot; (tiene el permiso de modificar la fórmula). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 %, ganancia 103 % (factor 2,24).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con IVA 10, ganancia 40 y la contraseña &quot;otra-clave&quot;, cinco veces.</td></tr><tr><td>2</td><td>Enviar &quot;Confirmar&quot; con la contraseña correcta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La respuesta del paso 2 recarga la pantalla, la fórmula queda en 10 y 40, y se anuncia una sola operación.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-243 — Un parámetro inválido se informa en su campo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-243)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un parámetro inválido se informa en su campo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al enviar &quot;Guardar&quot;, un parámetro vacío, con decimales, no numérico o fuera de rango se informe en su campo, sin pedir la contraseña ni modificar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24 paso 4 y excepción 4; CO-26 (precondición) y su DSD; D-126</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario gerente activo, con la contraseña &quot;Clave-del-gerente-1&quot; (tiene el permiso de modificar la fórmula). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 %, ganancia 103 % (factor 2,24).</td></tr>
<tr><th rowspan="10" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; sin IVA (ganancia 40).</td></tr><tr><td>2</td><td>Lo mismo, sin ganancia (IVA 10).</td></tr><tr><td>3</td><td>Lo mismo, con IVA 10,5.</td></tr><tr><td>4</td><td>Lo mismo, con ganancia 4,5.</td></tr><tr><td>5</td><td>Lo mismo, con IVA &quot;diez&quot;.</td></tr><tr><td>6</td><td>Lo mismo, con IVA 0.</td></tr><tr><td>7</td><td>Lo mismo, con IVA 100.</td></tr><tr><td>8</td><td>Lo mismo, con ganancia 0.</td></tr><tr><td>9</td><td>Lo mismo, con ganancia -5.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada paso informa el error en el parámetro inválido (IVA en los pasos 1, 3, 5, 6 y 7; ganancia en los demás), sin el aviso ni la contraseña. La fórmula sigue en 21 y 103 y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-244 — Valores límite válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-244)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Valores límite válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se admitan el IVA 1 y 99 y la ganancia 1.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24 paso 4</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario gerente activo, con la contraseña &quot;Clave-del-gerente-1&quot; (tiene el permiso de modificar la fórmula).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 %, ganancia 103 % (factor 2,24).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; con IVA 1 y ganancia 1.</td></tr><tr><td>2</td><td>Enviar &quot;Confirmar&quot; con esos valores y la contraseña.</td></tr><tr><td>3</td><td>Repetir los pasos 1 y 2 con IVA 99 y ganancia 1.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 3: se pide la contraseña. Pasos 2 y 4: la fórmula queda con los valores enviados.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-245 — Al confirmar, un parámetro inválido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-245)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar, un parámetro inválido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si &quot;Confirmar&quot; recibe un parámetro inválido, se vuelva al formulario con el error, sin aplicar ni recargar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24 excepción 4; CO-26 (precondición); D-126</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario gerente activo, con la contraseña &quot;Clave-del-gerente-1&quot; (tiene el permiso de modificar la fórmula). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 %, ganancia 103 % (factor 2,24).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con IVA 100, ganancia 40 y la contraseña correcta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra el formulario con el error en el IVA, sin el aviso y sin recargar la pantalla. La fórmula sigue en 21 y 103 y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-246 — Un precio de venta superior al máximo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-246)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un precio de venta superior al máximo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si con la fórmula nueva el precio de venta de algún producto superara el máximo, no se aplique nada y se vuelva al formulario con un error que nombra el producto y los parámetros cargados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-23; RF-06; D-65, D-123</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario gerente activo, con la contraseña &quot;Clave-del-gerente-1&quot; (tiene el permiso de modificar la fórmula). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 %, ganancia 103 % (factor 2,24). Existe el empaquetado TOR001 con precio de compra 99.999.999,99 (precio de venta 223.999.999,98).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con IVA 21, ganancia 9880 (factor 100,01) y la contraseña correcta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra el formulario con 21 y 9880 y un error que nombra TOR001, sin recargar la pantalla. La fórmula sigue en 21 y 103, TOR001 sigue a 223.999.999,98 y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-247 — Falla inesperada al modificar la fórmula

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-247)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al modificar la fórmula</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, ante una falla inesperada al guardar, no quede nada modificado, se anuncie la falla y, al recargarse la pantalla, se informe que no se pudo arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-48, D-79, D-124, D-125</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario gerente activo, con la contraseña &quot;Clave-del-gerente-1&quot; (tiene el permiso de modificar la fórmula). Hay un oyente de prueba en el anuncio de operaciones. La base de datos falla al guardar la fórmula (&quot;conexión perdida&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 %, ganancia 103 % (factor 2,24). Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con precio de compra 1000,00 (precio de venta 2240,00).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; con IVA 10, ganancia 40 y la contraseña correcta.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta recarga la pantalla; la fórmula sigue en 21 y 103 y TOR001 a 2240,00; se anuncia &quot;Modificación de fórmula de cálculo&quot;, detalle &quot;Se intentó aplicar IVA 10 %, ganancia 40 %. La fórmula y los precios no cambiaron.&quot;, éxito no, error &quot;conexión perdida&quot;. Paso 2: arriba de la lista se informa que no se pudo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 16. Fraccionamiento de productos

#### CP-248 — Sin sesión iniciada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-248)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión iniciada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin sesión iniciada, ningún pedido del fraccionamiento se atienda.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 (precondición); CO-28 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay ninguna sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de fraccionamiento de CLV001.</td></tr><tr><td>2</td><td>Enviar &quot;Guardar&quot;.</td></tr><tr><td>3</td><td>Enviar &quot;Cancelar&quot; en la confirmación.</td></tr><tr><td>4</td><td>Enviar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los cuatro pasos se redirige a la pantalla de inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-250 — Botón de fraccionar según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-250)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón de fraccionar según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón de fraccionar se muestre solo si el usuario tiene el permiso de fraccionar productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-131, D-132</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Simulador de permisos (DEP-08): en el paso 2, el empleado no tiene el permiso de fraccionar.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inventario.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario sin el permiso de fraccionar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En el paso 1 aparece el botón de fraccionar CLV001; en el paso 2, no.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-251 — Botón de fraccionar solo en los empaquetados fraccionables

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-251)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón de fraccionar solo en los empaquetados fraccionables</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón de fraccionar aparezca solo en la fila del empaquetado fraccionable (nombrándolo), y no en la de su fraccionado ni en la de un empaquetado no fraccionable.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-131</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0). Existe además el empaquetado no fraccionable TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El botón de fraccionar CLV001 aparece una sola vez, en la fila de CLV001 (&quot;Fraccionar paquetes de Caja de clavos 2 pulgadas&quot;), y no en la de CLV001F. TOR001 no tiene botón de fraccionar.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-252 — Sin el permiso de fraccionar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-252)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de fraccionar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso de fraccionar, los pedidos del fraccionamiento informen que no tiene acceso y no modifiquen nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-132</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Simulador de permisos (DEP-08): el empleado no tiene el permiso de fraccionar. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de fraccionamiento de CLV001.</td></tr><tr><td>2</td><td>Enviar &quot;Guardar&quot; con 2 paquetes.</td></tr><tr><td>3</td><td>Enviar &quot;Cancelar&quot; con 2 paquetes.</td></tr><tr><td>4</td><td>Enviar &quot;Confirmar&quot; con 2 paquetes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los cuatro pasos se informa que no tiene acceso. CLV001 sigue con 40 y CLV001F con 0; no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-253 — Formulario con los datos del paquete

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-253)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Formulario con los datos del paquete</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el formulario informe el paquete de origen, sus paquetes disponibles y el contenido de cada paquete, pida solo la cantidad a fraccionar y muestre la cuenta de lo que se va a fraccionar (al abrirlo, con 0 paquetes).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 pasos 2-3; CO-28 y su DSD; D-78, D-138</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0). Existen además los empaquetados fraccionables CEM001 &quot;Bolsa de cemento 25 kg&quot; (por peso, 25 kg por paquete, stock 12) y CAL001 &quot;Bolsa de cal&quot; (por peso, 12,5 kg por paquete, stock 8), con sus fraccionados.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de fraccionamiento de CLV001.</td></tr><tr><td>2</td><td>Pedir el formulario de fraccionamiento de CEM001.</td></tr><tr><td>3</td><td>Pedir el formulario de fraccionamiento de CAL001.</td></tr><tr><td>4</td><td>Pedir el formulario de fraccionamiento de CLV001 con stock 1.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El formulario pide solo la cantidad a fraccionar. Paso 1: El producto &quot;Caja de clavos 2 pulgadas&quot; posee 40 paquetes disponibles para fraccionar. Cada paquete contiene 100 unidades. Debajo: Se fraccionarán 0 paquetes y se sumarán 0 unidades al producto &quot;Caja de clavos 2 pulgadas - a granel&quot;. Paso 2: … posee 12 paquetes … Cada paquete contiene 25 kg; … se sumarán 0 kg al producto &quot;Bolsa de cemento 25 kg - a granel&quot;. Paso 3: … posee 8 paquetes … Cada paquete contiene 12,5 kg (coma decimal). Paso 4: … posee 1 paquete disponible para fraccionar (singular).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-254 — Producto inexistente o dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-254)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Producto inexistente o dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el producto no existe o está dado de baja, los pedidos del fraccionamiento informen que el producto no existe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-28 y su DSD; D-75, D-133</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario, enviar &quot;Guardar&quot;, &quot;Cancelar&quot; y &quot;Confirmar&quot; para un producto que no existe.</td></tr><tr><td>2</td><td>Lo mismo, con CLV001 dado de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada pedido se informa &quot;El producto no existe&quot;. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-255 — Producto no fraccionable

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-255)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Producto no fraccionable</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el producto es un fraccionado o un empaquetado no fraccionable, los pedidos del fraccionamiento informen que el producto es no fraccionable.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-28 y su DSD; D-133</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0). Existe además el empaquetado no fraccionable TOR001 (stock 40).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario, enviar &quot;Guardar&quot;, &quot;Cancelar&quot; y &quot;Confirmar&quot; para el fraccionado CLV001F.</td></tr><tr><td>2</td><td>Lo mismo, para TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada pedido se informa &quot;El producto es no fraccionable&quot;. Los stocks no cambian y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-256 — Sin paquetes disponibles

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-256)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin paquetes disponibles</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el paquete no tiene stock, el formulario informe que no hay paquetes disponibles para fraccionar, sin pedir la cantidad, y que tampoco se pueda fraccionar enviando una.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 (precondición); CO-29 (precondición); D-134</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0). CLV001 tiene stock 0.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el formulario de fraccionamiento de CLV001.</td></tr><tr><td>2</td><td>Enviar &quot;Guardar&quot; con 1 paquete.</td></tr><tr><td>3</td><td>Enviar &quot;Confirmar&quot; con 1 paquete.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los tres pasos se informa &quot;No hay paquetes disponibles para fraccionar&quot;, sin el campo de la cantidad. Los stocks siguen en 0 y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-257 — &quot;Guardar&quot; pide confirmación sin fraccionar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-257)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Guardar&quot; pide confirmación sin fraccionar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con una cantidad válida, &quot;Guardar&quot; pregunte si está seguro de fraccionar esa cantidad de paquetes del producto, nombrándolo entre comillas, sin fraccionar todavía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 paso 4; D-129</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; de CLV001 con 2 paquetes.</td></tr><tr><td>2</td><td>Enviar &quot;Guardar&quot; de CLV001 con 1 paquete.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se pregunta si está seguro de que quiere fraccionar 2 paquetes de &quot;Caja de clavos 2 pulgadas&quot; (paso 1) o 1 paquete de &quot;Caja de clavos 2 pulgadas&quot; (paso 2, en singular). Los stocks no cambian y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-258 — Advertencia si queda por debajo del umbral

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-258)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Advertencia si queda por debajo del umbral</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la confirmación advierta que el stock quedará por debajo del umbral mínimo y que se iniciará la reposición automática solo si la cantidad deja el paquete por debajo del umbral (igual al umbral no es por debajo).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 paso 5 y secuencia alternativa 6; D-11, D-70, D-129</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; de CLV001 con 30 paquetes (queda en 10, igual al umbral).</td></tr><tr><td>2</td><td>Enviar &quot;Guardar&quot; con 31 paquetes (queda en 9).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos pasos piden la confirmación. Paso 1: sin advertencia. Paso 2: advierte que el stock quedará por debajo del umbral mínimo y que se iniciará la reposición automática.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-259 — &quot;Cancelar&quot; vuelve al formulario con la cantidad

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-259)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cancelar&quot; vuelve al formulario con la cantidad</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al cancelar en la confirmación, se vuelva al formulario con la cantidad cargada, sin fraccionar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 secuencia alternativa 4; D-129, D-421</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Cancelar&quot; de CLV001 con 2 paquetes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra el formulario con 2, sin la confirmación. Los stocks no cambian.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-260 — Confirmar fracciona

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-260)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar fracciona</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Confirmar&quot; descuente los paquetes, sume las unidades al fraccionado, anuncie la operación y recargue la pantalla con el mensaje de éxito.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 pasos 6-8 y postcondición; CO-29 y su DSD; RNF-10; D-69, D-135, D-136</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Hay un oyente de prueba en el anuncio de operaciones. La reposición automática es la real.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de CLV001 con 2 paquetes.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr><tr><td>3</td><td>Repetir los pasos 1 y 2 con 1 paquete (sobre los datos iniciales).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta recarga la pantalla; CLV001 queda con 38 y CLV001F con 200; se anuncia &quot;Fraccionamiento de producto&quot;, detalle 2 paquetes de &quot;Caja de clavos 2 pulgadas&quot; → 200 unidades de &quot;Caja de clavos 2 pulgadas - a granel&quot;, éxito sí; no se anuncia &quot;Reposición automática&quot;. Paso 2: arriba de la lista aparece Se fraccionaron 2 paquetes de &quot;Caja de clavos 2 pulgadas&quot; con éxito. Pasos 3 y 4: 39 y 100, detalle 1 paquete de … → 100 unidades de …, mensaje Se fraccionó 1 paquete de &quot;Caja de clavos 2 pulgadas&quot; con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-261 — Confirmar un producto por peso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-261)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar un producto por peso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, en un producto por peso, el fraccionado reciba los kilos obtenidos y el detalle los informe en kg.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 paso 6; CO-29 (postcondición); D-136</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CEM001 &quot;Bolsa de cemento 25 kg&quot; (por peso, 25 kg por paquete, stock 12) con su fraccionado (stock 0).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de CEM001 con 3 paquetes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">CEM001 queda con 9 y su fraccionado con 75. Detalle del anuncio: 3 paquetes de &quot;Bolsa de cemento 25 kg&quot; → 75 kg de &quot;Bolsa de cemento 25 kg - a granel&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-262 — Confirmar por debajo del umbral inicia la reposición

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-262)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar por debajo del umbral inicia la reposición</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el paquete queda por debajo de su umbral al confirmar, se pida la reposición automática a proveedores.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 secuencia alternativa 6; RF-03; DEP-05; D-70</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Hay un oyente de prueba en el anuncio de operaciones. La reposición automática es la real.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0). Distribuidora Pérez S.R.L., activo, con LT-02 &quot;Caja de clavos 2 pulgadas&quot; (CLV001, 1200,00) en su catálogo. Las tareas se ejecutan en el momento.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de CLV001 con 35 paquetes (queda en 5, umbral 10).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La respuesta recarga la pantalla; CLV001 queda con 5 y CLV001F con 3500; se registra una consulta automática, a Pérez, con CLV001 por su cantidad de reposición; se anuncian, con éxito, el fraccionamiento y &quot;Reposición automática&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-263 — Una cantidad inválida se informa en su campo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-263)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una cantidad inválida se informa en su campo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al enviar &quot;Guardar&quot;, una cantidad vacía, menor a 1, con decimales o no numérica se informe en su campo, sin pedir la confirmación ni fraccionar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 paso 5 y excepción 5a; CO-29 y su DSD; D-138</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; de CLV001 sin cantidad.</td></tr><tr><td>2</td><td>Lo mismo, con 0.</td></tr><tr><td>3</td><td>Lo mismo, con -1.</td></tr><tr><td>4</td><td>Lo mismo, con 1,5.</td></tr><tr><td>5</td><td>Lo mismo, con &quot;dos&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada paso informa el error en la cantidad, sin la confirmación. Los stocks no cambian y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-264 — Una cantidad mayor al stock informa los paquetes disponibles

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-264)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Una cantidad mayor al stock informa los paquetes disponibles</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que una cantidad mayor al stock se informe en su campo, con la cantidad de paquetes disponibles.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 excepción 5b; CO-29 (precondición) y su DSD; D-138</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; de CLV001 con 41 paquetes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El error en la cantidad informa que hay 40 paquetes, sin la confirmación. Los stocks no cambian y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-265 — Fraccionar todo el stock

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-265)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fraccionar todo el stock</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se pueda fraccionar exactamente el stock disponible.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 paso 5; CO-29 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; de CLV001 con 40 paquetes.</td></tr><tr><td>2</td><td>Enviar &quot;Confirmar&quot; con 40 paquetes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide la confirmación. Paso 2: CLV001 queda con 0 (&quot;Sin stock&quot;) y CLV001F con 4000.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-266 — Al confirmar, una cantidad inválida

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-266)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar, una cantidad inválida</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si &quot;Confirmar&quot; recibe una cantidad inválida o mayor al stock, se vuelva al formulario con el error, sin fraccionar ni recargar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 excepciones 5a y 5b; CO-29</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de CLV001 con 0 paquetes.</td></tr><tr><td>2</td><td>Lo mismo, con 41.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada paso muestra el formulario con el error en la cantidad, sin recargar la pantalla. Los stocks no cambian y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-267 — Falla inesperada al fraccionar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-267)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al fraccionar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, ante una falla inesperada, no quede nada modificado, se anuncie la falla y, al recargarse la pantalla, se informe que no se pudo arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-48, D-79, D-135, D-136</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Hay un oyente de prueba en el anuncio de operaciones. La reposición automática es la real. La base de datos falla al guardar el fraccionado (&quot;conexión perdida&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de CLV001 con 2 paquetes.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta recarga la pantalla; los stocks no cambian; se anuncia &quot;Fraccionamiento de producto&quot;, detalle &quot;Se intentó fraccionar 2 paquetes de &quot;Caja de clavos 2 pulgadas&quot;. El stock no cambió.&quot;, éxito no, error &quot;conexión perdida&quot;; no se anuncia &quot;Reposición automática&quot;. Paso 2: arriba de la lista se informa que no se pudo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 17. Lotes al fraccionar

#### CP-490 — Al fraccionar un expirable se pide la carga de lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-490)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al fraccionar un expirable se pide la carga de lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, después de fraccionar un expirable cuyo fraccionado tiene descuento por expiración, la pantalla pida la carga de lotes del fraccionado con la propuesta y lleve a la ventana que devuelve descuentos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; CU-91; DEP-07b; D-72, D-259, D-716</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Hay un oyente de prueba en el anuncio de operaciones. Simulador de DEP-07b (el pedido de la carga de lotes), que devuelve una dirección.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0). CLV001 y su fraccionado CLV001F son expirables.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con los 40 paquetes de CLV001 en un lote que vence el 31/12/2026, enviar &quot;Confirmar&quot; de CLV001 con 2 paquetes.</td></tr><tr><td>2</td><td>Lo mismo, con CLV001 sin lotes cargados.</td></tr><tr><td>3</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: CLV001 queda con 38 paquetes y CLV001F con 200 unidades; se anuncia el fraccionamiento con éxito; se pide la carga una sola vez, con el pedido del usuario, CLV001F y la propuesta (paso 1: un lote de 200 unidades que vence el 31/12/2026; paso 2: vacía); la respuesta lleva a la dirección de descuentos, sin recargar. Paso 3: aparece el mensaje de éxito del fraccionamiento.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-491 — Cuándo no se abre la carga de lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-491)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Cuándo no se abre la carga de lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pida la carga si el producto no es expirable, si el fraccionado no tiene descuento o si falla el fraccionamiento, y que se recargue si descuentos no abre la carga.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; DEP-07b; D-253, D-259, D-716</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Simulador de DEP-07b (el pedido de la carga de lotes), que no devuelve una dirección (None).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de CLV001 (no expirable) con 2 paquetes.</td></tr><tr><td>2</td><td>Lo mismo, con los dos expirables y los 40 paquetes en un lote (hay propuesta; DEP-07b devuelve None).</td></tr><tr><td>3</td><td>Lo mismo, con la base de datos fallando al guardar el fraccionado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Casos 1 y 3: no se pide la carga. Caso 2: se pide una vez. En todos, la respuesta recarga la pantalla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-492 — Falla de descuentos al pedir la carga

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-492)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla de descuentos al pedir la carga</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si falla el pedido de la carga de lotes, el fraccionamiento no se deshaga y se recargue la pantalla con el éxito y un aviso.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; DEP-07b; D-217, D-259, D-716</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Hay un oyente de prueba en el anuncio de operaciones. Simulador de DEP-07b (el pedido de la carga de lotes), que falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0). CLV001 y su fraccionado CLV001F son expirables, y los 40 paquetes están en un lote que vence el 31/12/2026.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de CLV001 con 2 paquetes.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: CLV001 queda con 38 paquetes y CLV001F con 200 unidades; se anuncia el fraccionamiento con éxito; la respuesta recarga la pantalla. Paso 2: aparecen el mensaje de éxito y No se pudo solicitar la carga de lotes de &quot;Caja de clavos 2 pulgadas - a granel&quot;. Puede cargarlos desde la pantalla de inventario.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-268 — La propuesta de lotes abre la carga de lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-268)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La propuesta de lotes abre la carga de lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica, sin simuladores, que al fraccionar un producto expirable cuyo fraccionado tiene descuento por expiración se abra la propuesta de lotes del fraccionado y que, al aceptarla, quede cargada. Activa desde el paso 11c-2 de descuentos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla y módulo de descuentos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; CU-91 secuencia alternativa 1; CO-29 y su DSD; DEP-07b; DEP-07c; D-52, D-72, D-137, D-257, D-258, D-259</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Módulo de descuentos real.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0). CLV001 y su fraccionado CLV001F son expirables. CLV001 tiene el descuento &quot;Vto clavos&quot; con sus 40 paquetes en un lote que vence en 30 días; CLV001F tiene el descuento &quot;Vto clavos sueltos&quot;, sin lotes.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de CLV001 con 2 paquetes.</td></tr><tr><td>2</td><td>Pedir la ventana a la que lleva la respuesta.</td></tr><tr><td>3</td><td>Enviar &quot;Aceptar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta lleva a la ventana de la propuesta de &quot;Vto clavos sueltos&quot;. Paso 2: muestra un lote con la fecha del lote descontado del paquete y La propuesta carga 200 de las 200 unidades por cargar (2 paquetes × 100, D-72). Paso 3: la respuesta recarga la pantalla y CLV001F queda con ese lote de 200 unidades.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-494 — Un lote del paquete que se descuenta entero

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-494)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un lote del paquete que se descuenta entero</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica, sin simuladores, el caso que encontró el autor: si el primer lote del paquete es más chico que lo que se fracciona, se descuenta entero y la propuesta del fraccionado se puede aceptar y guardar; y si la propuesta no carga todo, se completa en la carga y se guarda.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla y módulo de descuentos), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; CU-91 secuencia alternativa 1; DEP-07b; DEP-07c; D-72, D-258, D-259, D-260</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de fraccionar y de cargar lotes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40) con su fraccionado CLV001F, los dos expirables. CLV001 tiene el descuento &quot;Vto clavos&quot; con lotes de 5 paquetes (vencen en 10 días) y 35 (en 30); CLV001F tiene el descuento &quot;Vto clavos sueltos&quot;, sin lotes.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con CLV001F sin stock: enviar &quot;Confirmar&quot; de CLV001 con 6 paquetes, abrir la propuesta y enviar &quot;Aceptar&quot;.</td></tr><tr><td>2</td><td>Lo mismo, con CLV001F con 50 unidades sin cargar; después de &quot;Aceptar&quot;, agregar 50 unidades que vencen en 5 días y enviar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos casos, CLV001 queda con un lote de 34 paquetes (30 días) y la respuesta lleva a la propuesta de &quot;Vto clavos sueltos&quot;. Caso 1: al aceptar se guarda y recarga la pantalla; CLV001F queda con lotes de 500 (10 días) y 100 (30 días). Caso 2: al aceptar se abre la carga, que dice Cargue las 50 unidades restantes para continuar; al confirmar se guarda y recarga; CLV001F queda con lotes de 50 (5 días), 500 (10 días) y 100 (30 días).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 18. Baja de productos

#### CP-269 — Sin sesión iniciada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-269)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión iniciada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin sesión iniciada, ningún pedido de la baja se atienda.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 (precondición); CO-05 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay ninguna sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de TOR001.</td></tr><tr><td>2</td><td>Enviar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos se redirige a la pantalla de inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-271 — Botón de baja según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-271)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón de baja según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el botón de baja (el tacho) de un empaquetado se muestre solo si el usuario tiene el permiso de dar de baja productos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-140</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de dar de baja productos). Simulador de permisos (DEP-08): en el paso 2, el empleado no tiene el permiso de dar de baja.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado no fraccionable TOR001 &quot;Caja de tornillos 6x40&quot; (stock 40).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la pantalla del inventario.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario sin el permiso de dar de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En el paso 1 aparece el botón de baja de TOR001; en el paso 2, no.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-272 — Sin el permiso de dar de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-272)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de dar de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso de dar de baja, los pedidos de la baja informen que no tiene acceso y no den de baja nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-140</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de dar de baja productos). Simulador de permisos (DEP-08): el empleado no tiene el permiso de dar de baja. Reservas simuladas (DEP-03), en la pantalla y en el modelo; pedidos y consultas, los reales: el producto no participa de nada pendiente. Descuentos simulado: sin descuentos que dejen de aplicarse (DEP-10) y quitar_de_descuentos registra cada aviso (DEP-04). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado no fraccionable TOR001 &quot;Caja de tornillos 6x40&quot; (stock 40).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de TOR001.</td></tr><tr><td>2</td><td>Enviar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos se informa que no tiene acceso. TOR001 sigue activo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-273 — Producto inexistente o ya dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-273)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Producto inexistente o ya dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el producto no existe o ya está dado de baja, los pedidos de la baja informen que el producto no existe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-05 y su DSD; D-49, D-142</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de dar de baja productos). Reservas simuladas (DEP-03), en la pantalla y en el modelo; pedidos y consultas, los reales: el producto no participa de nada pendiente. Descuentos simulado: sin descuentos que dejen de aplicarse (DEP-10) y quitar_de_descuentos registra cada aviso (DEP-04). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado no fraccionable TOR001 &quot;Caja de tornillos 6x40&quot; (stock 40).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja y enviar &quot;Confirmar&quot; para un producto que no existe.</td></tr><tr><td>2</td><td>Lo mismo, con TOR001 ya dado de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada pedido se informa &quot;El producto no existe&quot;. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-274 — Un fraccionado no se da de baja sin su paquete

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-274)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un fraccionado no se da de baja sin su paquete</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si se pide la baja de un fraccionado (la pantalla no lo ofrece), se informe que no se puede dar de baja sin su empaquetado de origen y no se dé de baja nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-06 (actor: el sistema); D-50, D-142</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de dar de baja productos). Reservas simuladas (DEP-03), en la pantalla y en el modelo; pedidos y consultas, los reales: el producto no participa de nada pendiente. Descuentos simulado: sin descuentos que dejen de aplicarse (DEP-10) y quitar_de_descuentos registra cada aviso (DEP-04). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 40) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de CLV001F.</td></tr><tr><td>2</td><td>Enviar &quot;Confirmar&quot; para CLV001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos se informa &quot;No se puede dar de baja un producto fraccionado sin su empaquetado de origen&quot;. CLV001F y CLV001 siguen activos y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-275 — Pedir la baja muestra la confirmación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-275)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Pedir la baja muestra la confirmación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si nada impide la baja, se pida confirmación informando el stock restante, los descuentos que dejarán de aplicarse y el fraccionado que se dará de baja junto al paquete, sin dar de baja nada todavía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 paso 2; CO-05 y su DSD; DSS CU-03; DEP-10; D-139, D-141</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de dar de baja productos). Reservas simuladas (DEP-03), en la pantalla y en el modelo; pedidos y consultas, los reales: el producto no participa de nada pendiente. Descuentos simulado: dejarán de aplicarse &quot;Descuento de verano&quot; y &quot;Liquidación de clavos&quot; (DEP-10) y quitar_de_descuentos registra cada aviso (DEP-04). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 40) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de CLV001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se pregunta si está seguro de que quiere dar de baja &quot;Caja de clavos 2 pulgadas&quot;, con &quot;Stock restante: 40 paquetes&quot;, los dos descuentos y &quot;También se dará de baja su producto fraccionado &quot;Caja de clavos 2 pulgadas - a granel&quot;&quot;, y el botón &quot;Confirmar&quot;. A descuentos se le preguntó por CLV001. Nada queda dado de baja y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-276 — Confirmación sin fraccionado ni descuentos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-276)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmación sin fraccionado ni descuentos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el paquete no tiene fraccionado ni descuentos que dejen de aplicarse, la confirmación no los mencione.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 paso 2; D-139, D-141</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de dar de baja productos). Reservas simuladas (DEP-03), en la pantalla y en el modelo; pedidos y consultas, los reales: el producto no participa de nada pendiente. Descuentos simulado: sin descuentos que dejen de aplicarse (DEP-10) y quitar_de_descuentos registra cada aviso (DEP-04).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado no fraccionable TOR001 &quot;Caja de tornillos 6x40&quot; (stock 40).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se pide la confirmación con &quot;Stock restante: 40 paquetes&quot;, sin mencionar un producto fraccionado ni descuentos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-277 — Lo que impide la baja se informa al pedirla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-277)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que impide la baja se informa al pedirla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el paquete participa de un pedido, una consulta de disponibilidad o una reserva pendiente, o su fraccionado de una reserva pendiente, se informe lo que lo impide en lugar de la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 paso 4 y excepción 4; CO-06 (precondiciones); DSD CO-05; D-51, D-139, D-143</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de dar de baja productos). Reservas simuladas (DEP-03), en la pantalla y en el modelo; pedidos y consultas, los reales: el producto no participa de nada pendiente. Descuentos simulado: sin descuentos que dejen de aplicarse (DEP-10) y quitar_de_descuentos registra cada aviso (DEP-04). Hay un oyente de prueba en el anuncio de operaciones. En los pasos 3 y 4, el simulador de reservas responde que hay un pendiente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 40) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot;. Para el paso 1, PED-00000001, Pendiente, de un gerente a Distribuidora Pérez S.R.L., con 20 CLV001; para el 2, CON-00000001, Pendiente, a Pérez, con 20 CLV001.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de CLV001 con un pedido pendiente.</td></tr><tr><td>2</td><td>Lo mismo, con una consulta de disponibilidad pendiente.</td></tr><tr><td>3</td><td>Lo mismo, con una reserva pendiente del paquete.</td></tr><tr><td>4</td><td>Lo mismo, con una reserva pendiente del fraccionado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada paso informa lo que impide la baja (pedido pendiente, consulta de disponibilidad pendiente, reserva pendiente), sin la confirmación ni el botón &quot;Confirmar&quot;. Nada queda dado de baja y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-278 — Confirmar da de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-278)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar da de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Confirmar&quot; dé de baja el paquete (y su fraccionado, si tiene), avise a descuentos, anuncie la operación y recargue la pantalla con el mensaje de éxito.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 pasos 5-6 y postcondición; CU-06; CO-06 y su DSD; RNF-10; DEP-04; D-145, D-146</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de dar de baja productos). Reservas simuladas (DEP-03), en la pantalla y en el modelo; pedidos y consultas, los reales: el producto no participa de nada pendiente. Descuentos simulado: sin descuentos que dejen de aplicarse (DEP-10) y quitar_de_descuentos registra cada aviso (DEP-04). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 40) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot;. Existe además TOR001.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de TOR001.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr><tr><td>3</td><td>Enviar &quot;Confirmar&quot; de CLV001.</td></tr><tr><td>4</td><td>Pedir la pantalla del inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta recarga la pantalla; TOR001 queda dado de baja; se le avisa a descuentos; se anuncia &quot;Baja de producto&quot;, detalle &quot;Caja de tornillos 6x40&quot;, éxito sí. Paso 2: arriba de la lista aparece Producto &quot;Caja de tornillos 6x40&quot; dado de baja con éxito. Paso 3: CLV001 y CLV001F quedan dados de baja; detalle &quot;Caja de clavos 2 pulgadas y Caja de clavos 2 pulgadas - a granel&quot;. Paso 4: Productos &quot;Caja de clavos 2 pulgadas&quot; y &quot;Caja de clavos 2 pulgadas - a granel&quot; dados de baja con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-279 — Lo que impide la baja se informa al confirmarla

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-279)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que impide la baja se informa al confirmarla</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si aparece un pendiente entre el pedido de la baja y su confirmación, se informe en el modal, sin dar de baja ni recargar ni anunciar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03 excepción 4; CO-06 (precondiciones); D-144</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de dar de baja productos). Reservas simuladas (DEP-03), en la pantalla y en el modelo; pedidos y consultas, los reales: el producto no participa de nada pendiente. Descuentos simulado: sin descuentos que dejen de aplicarse (DEP-10) y quitar_de_descuentos registra cada aviso (DEP-04). Hay un oyente de prueba en el anuncio de operaciones. Al confirmar, TOR001 está en un pedido pendiente real (PED-00000001, de un gerente a Distribuidora Pérez S.R.L., con 20 TOR001), que el modelo encuentra.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado no fraccionable TOR001 &quot;Caja de tornillos 6x40&quot; (stock 40).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa que el producto está en un pedido pendiente, sin recargar la pantalla. TOR001 sigue activo y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-280 — Falla inesperada al dar de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-280)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al dar de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si un módulo falla durante la baja, no quede nada dado de baja, se anuncie la falla y, al recargarse la pantalla, se informe que no se pudo arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-44, D-48, D-79, D-145, D-146</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de dar de baja productos). Reservas simuladas (DEP-03), en la pantalla y en el modelo; pedidos y consultas, los reales: el producto no participa de nada pendiente. Descuentos simulado: sin descuentos que dejen de aplicarse (DEP-10) y quitar_de_descuentos registra cada aviso (DEP-04). Hay un oyente de prueba en el anuncio de operaciones. Descuentos falla al recibir el aviso (&quot;descuentos no responde&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 40) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de CLV001.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta recarga la pantalla; CLV001 y CLV001F siguen activos; se anuncia &quot;Baja de producto&quot;, detalle &quot;Caja de clavos 2 pulgadas y Caja de clavos 2 pulgadas - a granel&quot;, éxito no, error &quot;descuentos no responde&quot;. Paso 2: arriba de la lista se informa que no se pudo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 19. Integración de la baja con los demás módulos (omitida hasta implementarlos)

#### CP-281 — Baja con los módulos reales

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-281)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Baja con los módulos reales</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica, sin simuladores, que la confirmación nombre los descuentos reales del producto y que, al confirmar, el paquete y su fraccionado queden dados de baja y tachados de sus descuentos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla y módulos de pedidos, proveedores, ventas y descuentos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-03; CU-06; CU-93; DEP-01 a DEP-04, DEP-10; D-52</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de dar de baja productos). Módulos reales, sin simuladores (respuesta del autor 1080, 23/11/2026).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (stock 40) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot;. El paquete y su fraccionado tienen el descuento por plazo &quot;Liquidación de invierno&quot; (15 %, del 01/01 al 31/12, activo) y no participan de pedidos, consultas ni reservas pendientes.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la baja de CLV001.</td></tr><tr><td>2</td><td>Enviar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la confirmación dice &quot;Dejarán de aplicarse los descuentos: Liquidación de invierno.&quot;. Paso 2: CLV001 y CLV001F quedan dados de baja; en la ventana de productos del descuento siguen en la lista, con la fila tachada y la aclaración &quot;dado de baja&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 21. Historial de un producto

#### CP-551 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-551)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin una sesión iniciada, pedir el historial de un producto lleve al inicio de sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-120 (precondición)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe TOR001.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el historial de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se redirige al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-553 — Muestra las entradas de la más reciente a la más vieja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-553)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Muestra las entradas de la más reciente a la más vieja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana muestre el producto y sus entradas, desde la más reciente, con una columna por cada dato que guarda el historial, sin anunciar la consulta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-120 pasos 2-3; CU-121; MR HistorialProducto; D-282, D-290, D-291</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe TOR001 &quot;Caja de tornillos 6x40&quot; (Fijaciones, Bahco, 6x40 mm, B640; precio de compra 1000 → venta 2240,00), con la entrada de su alta en el historial. Después se le cambió el nombre a &quot;Tornillos 6x40&quot; y el precio de compra a 2000.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el historial de TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El título es Historial de cambios de Tornillos 6x40. Las entradas van del cambio de precio, al de nombre y al alta. Las columnas son Fecha y hora, Tipo, Código, Nombre, Categoría, Marca, Tamaño, Modelo, P. compra, P. venta, Umbral y Reposición. La fila del alta muestra su fecha y hora (DD/MM/AAAA HH:MM), Empaquetado, TOR001, Fijaciones, Bahco, 6x40 mm, B640, 1.000,00 y 2.240,00. No hay un botón Cerrar. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-554 — Un fraccionado no tiene compra, umbral ni reposición

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-554)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un fraccionado no tiene compra, umbral ni reposición</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, en el historial de un fraccionado, el precio de compra, el umbral y la reposición se muestren vacíos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-120; CU-121 paso 2; D-282, D-290</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe CLV001 con su fraccionado CLV001F (precio de venta 22,40).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el historial de CLV001F.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Tiene una entrada, de tipo Fraccionado, con precio de venta 22,40 y una raya (—) en el precio de compra, el umbral y la reposición.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-555 — Es de solo lectura y no controla más que la sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-555)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Es de solo lectura y no controla más que la sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el historial no controle que el producto esté activo, porque es solo una consulta. (Modificado por D-577: el historial pide el permiso de ver el inventario; ese paso pasó a CP-1134.)</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-120; D-291; D-577</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe TOR001 &quot;Caja de tornillos 6x40&quot; (Fijaciones, Bahco, 6x40 mm, B640; precio de compra 1000 → venta 2240,00), con la entrada de su alta en el historial.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el historial de TOR001 dado de baja.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra el historial de TOR001, con su entrada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-556 — Producto inexistente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-556)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Producto inexistente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el producto no existe, la ventana lo informe.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-120; D-291</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Ninguno.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el historial de un producto inexistente.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa que el producto no existe.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-557 — Las entradas se muestran de a diez

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-557)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Las entradas se muestran de a diez</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el historial se pagine de a diez entradas, con la página actual, el total y el botón de la página siguiente, y que una página que no existe muestre la última.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-120; D-290, D-292</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe TOR001 &quot;Caja de tornillos 6x40&quot; (Fijaciones, Bahco, 6x40 mm, B640; precio de compra 1000 → venta 2240,00), con la entrada de su alta en el historial. Después se le cambió 11 veces la reposición (21 a 31): tiene 12 entradas.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir el historial de TOR001.</td></tr><tr><td>2</td><td>Pedir su página 2.</td></tr><tr><td>3</td><td>Pedir su página 9.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: las 10 más recientes (reposición 31 a 22), Página 1 de 2 y el botón de la página 2. Paso 2: las 2 restantes (21 y la del alta, 20). Paso 3: la última página (2 entradas).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

### 22. Stock de las órdenes de Mercado Pago vencidas

#### CP-737 — La pantalla de inventario muestra el stock con las órdenes pendientes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-737)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La pantalla de inventario muestra el stock con las órdenes pendientes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la pantalla de inventario venza primero las órdenes pasadas de plazo y muestre la cantidad en stock, que no baja mientras se espera el pago.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelo, con ventas reales), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-19; D-371, D-374, D-1301</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Fecha y hora de referencia: martes 27/10/2026 10:30. Hay una sesión iniciada con un usuario con el permiso de ver el inventario. Plazo del cobro: 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe TOR001 (stock 40). Se creó a las 10:30 una orden de 2 unidades de TOR001: TOR001 siguió con 40.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>A las 10:34, pedir la pantalla de inventario.</td></tr><tr><td>2</td><td>A las 10:36, pedir la pantalla de inventario.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: TOR001 se muestra con 40 y la orden sigue &quot;Pendiente&quot;. Paso 2: TOR001 se muestra con 40 y la orden queda &quot;Vencida&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 23. Datos enviados controlados con formularios

#### CP-817 — &quot;Cancelar&quot; del alta valida los datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-817)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cancelar&quot; del alta valida los datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Cancelar&quot; de la confirmación del alta vuelva al formulario con los datos validados y que, si llegan alterados, muestre el error en el dato, sin la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 pasos 3 y 5; D-106, D-418, D-421</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). No hay productos registrados. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Cancelar&quot; con los datos válidos, el nombre &quot;  Caja de tornillos 6x40  &quot;, el código &quot;tor001&quot; y el stock &quot;040&quot;.</td></tr><tr><td>2</td><td>Enviar &quot;Cancelar&quot; con los datos válidos, cambiando uno por vez: precio de compra &quot;abc&quot;; una marca que no existe; código &quot;TOR-001&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el formulario muestra &quot;Caja de tornillos 6x40&quot;, TOR001, 40 y la marca Bahco, sin errores ni la confirmación. Paso 2: cada caso muestra el formulario con el error en ese dato (el precio de compra, la marca o el código), sin la confirmación. No se registra ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-818 — &quot;Cancelar&quot; de la modificación valida los datos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-818)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cancelar&quot; de la modificación valida los datos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Cancelar&quot; de la confirmación de la modificación, en los dos tipos, vuelva al formulario con los datos validados y que, si llegan alterados, muestre el error en el dato, sin la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 paso 3; CU-05 paso 3; D-111, D-418, D-421</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, y el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; (no fraccionable; stock 40, precio de compra 1000,00, reposición 20). Existe también la marca Stanley, y el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Cancelar&quot; de TOR001 con sus datos, el nombre &quot;  Caja de tornillos 8x50  &quot;, la marca Stanley y la reposición &quot;020&quot;.</td></tr><tr><td>2</td><td>Enviar &quot;Cancelar&quot; de TOR001 con sus datos, cambiando uno por vez: precio de compra &quot;abc&quot;; una marca que no existe.</td></tr><tr><td>3</td><td>Enviar &quot;Cancelar&quot; de CLV001F con el nombre &quot;  Clavos sueltos  &quot;; con el nombre vacío.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el formulario muestra &quot;Caja de tornillos 8x50&quot;, Stanley y 20, sin errores ni la confirmación. Paso 2: cada caso muestra el formulario con el error en ese dato (el precio de compra o la marca), sin la confirmación. Paso 3: con &quot;  Clavos sueltos  &quot;, el formulario muestra &quot;Clavos sueltos&quot; sin errores; con el nombre vacío, el error en el nombre; en los dos, sin la confirmación. Ningún producto cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-819 — &quot;Cancelar&quot; del umbral valida el valor

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-819)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cancelar&quot; del umbral valida el valor</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Cancelar&quot; de la confirmación del umbral vuelva al formulario con el valor validado y que, si llega alterado, muestre el error, sin la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26 paso 3; D-115, D-418, D-421</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; con stock 40 y umbral mínimo 10 (&quot;Stock ideal&quot;).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Cancelar&quot; de TOR001 con el umbral &quot;025&quot;.</td></tr><tr><td>2</td><td>Enviar &quot;Cancelar&quot; de TOR001 con el umbral &quot;abc&quot;; con -1.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el formulario muestra 25, sin errores ni la confirmación. Paso 2: en los dos casos, el formulario con el error en el umbral, sin la confirmación. El umbral sigue en 10 y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-820 — &quot;Cancelar&quot; del fraccionado valida la cantidad

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-820)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cancelar&quot; del fraccionado valida la cantidad</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Cancelar&quot; de la confirmación del fraccionado vuelva al formulario con la cantidad validada y que, si llega alterada, muestre el error, sin la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 secuencia alternativa 4; D-129, D-418, D-421</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (por unidades, 100 unidades por paquete, stock 40, umbral mínimo 10) con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot; (stock 0).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Cancelar&quot; de CLV001 con la cantidad &quot;02&quot;.</td></tr><tr><td>2</td><td>Enviar &quot;Cancelar&quot; de CLV001 con la cantidad &quot;abc&quot;; con 41 (más paquetes de los disponibles).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el formulario muestra 2, sin errores ni la confirmación. Paso 2: en los dos casos, el formulario con el error en la cantidad (con 41: La cantidad a fraccionar supera el stock disponible. (Hay 40 paquetes disponibles).), sin la confirmación. Los stocks no cambian y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-821 — &quot;Cancelar&quot; de la fórmula valida los parámetros

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-821)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cancelar&quot; de la fórmula valida los parámetros</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Cancelar&quot; de la confirmación de la fórmula vuelva al formulario con los parámetros validados y que, si llegan alterados, muestre el error, sin el aviso ni la contraseña.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-24 secuencia alternativa 6; D-120, D-418, D-421</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario gerente activo, con la contraseña &quot;Clave-del-gerente-1&quot; (tiene el permiso de modificar la fórmula). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente: IVA 21 %, ganancia 103 % (factor 2,24).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Cancelar&quot; con el IVA &quot;010&quot;, la ganancia &quot;040&quot; y la contraseña &quot;cualquiera&quot;.</td></tr><tr><td>2</td><td>Enviar &quot;Cancelar&quot; cambiando un parámetro por vez: IVA &quot;abc&quot;; ganancia 0.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el formulario muestra 10 y 40, sin errores, sin el aviso y sin pedir la contraseña. Paso 2: en los dos casos, el formulario con el error del parámetro, sin el aviso. La fórmula sigue en 21 y 103 y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-822 — La confirmación del alta lleva los datos validados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-822)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación del alta lleva los datos validados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los datos que viajan ocultos hasta &quot;Confirmar&quot; en el alta sean los que validó el formulario, no los enviados: sin espacios de más, el código en mayúsculas, los números convertidos, las clasificaciones por su id, y sin las casillas sin marcar, los datos vacíos ni los que el formulario no tiene.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 5; D-106, D-418, D-420</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). No hay productos registrados. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. Datos válidos: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Agregar&quot; con los datos válidos, el nombre &quot;  Caja de tornillos 6x40  &quot;, el código &quot;tor001&quot;, el stock &quot;040&quot;, el código del fraccionado vacío y, además, el dato &quot;baja&quot; con el valor 1.</td></tr><tr><td>2</td><td>Enviar &quot;Agregar&quot; con los datos válidos, marcado como fraccionable y con el código de fraccionado &quot;tor001f&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se pide la confirmación, y viajan ocultos el nombre &quot;Caja de tornillos 6x40&quot;, el código TOR001, la categoría, la marca, el modelo y el tamaño por su id, la medición &quot;Unidades&quot;, el contenido 100, el precio de compra 1000.00, el stock 40, el umbral 10 y la reposición 20; no viajan las casillas sin marcar (fraccionable y expira), el código del fraccionado ni &quot;baja&quot;. Paso 2: viajan además la casilla de fraccionable, marcada, y el código de fraccionado TOR001F. No se registra ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-823 — La confirmación de las modificaciones lleva los datos validados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-823)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La confirmación de las modificaciones lleva los datos validados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los datos que viajan ocultos hasta &quot;Confirmar&quot; en la modificación de los dos tipos y del umbral sean los que validó el formulario, y que no viajen datos que el formulario no tiene.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 paso 3; CU-05 paso 3; CU-26 paso 3; D-111, D-115, D-418, D-420</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, y el empaquetado TOR001 &quot;Caja de tornillos 6x40&quot; (no fraccionable; stock 40, precio de compra 1000,00, reposición 20). Existe también la marca Stanley, y el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; con su fraccionado CLV001F &quot;Caja de clavos 2 pulgadas - a granel&quot;. El umbral mínimo de TOR001 es 10.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Guardar&quot; de TOR001 con sus datos, el nombre &quot;  Caja de tornillos 8x50  &quot;, la marca Stanley, la reposición &quot;020&quot; y, además, el código &quot;XXX999&quot;, que el formulario no tiene.</td></tr><tr><td>2</td><td>Enviar &quot;Guardar&quot; de CLV001F con el nombre &quot;  Clavos sueltos  &quot; y, además, el stock 15.</td></tr><tr><td>3</td><td>Enviar &quot;Guardar&quot; del umbral de TOR001 con &quot;025&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: viajan ocultos el nombre &quot;Caja de tornillos 8x50&quot;, la marca Stanley, el modelo, la categoría y el tamaño por su id, el precio de compra 1000.00 y la reposición 20; el código no viaja. Paso 2: viaja solo el nombre &quot;Clavos sueltos&quot;. Paso 3: viaja el umbral 25. En los tres se pide la confirmación; ningún producto cambia y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-824 — Filtros con datos alterados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-824)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Filtros con datos alterados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los filtros de la lista conserven lo que hacen ante un valor desconocido, que un filtro que no se puede validar tome su valor por defecto, sin error y conservando los demás, y que los enlaces de las páginas no lleven lo recibido tal cual.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (seguridad)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-15 a CU-22; RF-05; D-95, D-96, D-98, D-101, D-418, D-419</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. En los pasos 1 a 4, el inventario de prueba: categorías Herramientas &gt; Manuales &gt; Martillos, Herramientas &gt; Neumáticas (sin productos), Herramientas &gt; Eléctricas (dada de baja), Pinturas y Viejas (dada de baja); marcas Bahco, Stanley y Vieja (dada de baja); modelos B640, X100 y Z900 (dado de baja); tamaños Chico, Grande y Gigante (dado de baja). Productos activos: TOR001 Tornillo (Herramientas, Bahco, B640, Chico, stock 40/10, Stock ideal) y su fraccionado TOR001F (stock 0, Sin stock); MAR001 Martillo carpintero (Martillos, Stanley, X100, Grande, 5/10, Stock bajo, reposición 37); PIN001 Pintura latex (Pinturas, Bahco, X100, Chico, 0/10, Sin stock); MAN001 Destornillador (Manuales, Stanley, B640, Grande, 50/10, Stock ideal). Producto dado de baja: BAJ001 (Herramientas, Bahco). En el paso 5: la categoría Fijaciones y 16 empaquetados activos de esa categoría (P001 a P016).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la lista con el tipo &quot;xyz&quot;; con el estado &quot;xyz&quot;.</td></tr><tr><td>2</td><td>Buscar &quot;martillo&quot; con el campo de búsqueda &quot;otro&quot;.</td></tr><tr><td>3</td><td>Pedir la lista con la marca &quot;abc&quot;; con la categoría &quot;abc&quot;.</td></tr><tr><td>4</td><td>Pedir la lista con un carácter nulo, uno por vez: en la búsqueda (&quot;mar&quot; + nulo + &quot;tillo&quot;), junto con la marca Stanley; en el tipo (&quot;Frac&quot; + nulo + &quot;cionado&quot;); en el estado (&quot;Sin&quot; + nulo + &quot; stock&quot;); en la marca; en la categoría; en el campo de búsqueda, buscando &quot;tor001&quot;.</td></tr><tr><td>5</td><td>Pedir la lista con el tipo &quot;Empaquetado&quot;, la categoría Fijaciones y la marca &quot;abc&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Ninguno da error. Paso 1: ningún producto, en los dos casos. Paso 2: busca por nombre: MAR001. Paso 3: los cinco productos activos, en los dos casos. Paso 4: la búsqueda no restringe y se conserva la marca: MAR001 y MAN001; el tipo, el estado, la marca y la categoría no restringen: los cinco activos; el campo es &quot;nombre&quot;: ningún producto (ninguno tiene &quot;tor001&quot; en el nombre). Paso 5: se muestran 15 productos y hay un enlace a la página 2, que lleva el tipo &quot;Empaquetado&quot; y la categoría, y no la marca.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 24. Modificaciones de un producto dado de baja mientras tanto

#### CP-1029 — Al confirmar la modificación, el producto se dio de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1029)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar la modificación, el producto se dio de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si otro usuario da de baja el producto justo antes de guardar la modificación, se muestre el formulario con el error general, sin modificar ni recargar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 excepciones; CU-05 excepciones; D-531, D-535</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, y el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (100 unidades por paquete; stock 40, umbral 10, precio de compra 1000,00, reposición 20) con su fraccionado CLV001F.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; de CLV001 con el nombre &quot;Caja de clavos 3 pulgadas&quot;; justo antes de guardar, otro usuario da de baja CLV001 (con su fraccionado).</td></tr><tr><td>2</td><td>En otra ejecución: enviar &quot;Confirmar&quot; de CLV001F con el nombre &quot;Clavos sueltos&quot;; justo antes de guardar, otro usuario da de baja CLV001 (con su fraccionado).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos pasos: se muestra el formulario con el error general No se puede modificar: el producto está dado de baja., sin recargar la pantalla. Los productos siguen dados de baja con su nombre y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1030 — Al confirmar el umbral, el producto se dio de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1030)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar el umbral, el producto se dio de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si otro usuario da de baja el producto justo antes de guardar el umbral, se muestre el formulario con el error general, sin modificar ni recargar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26 excepciones; D-531, D-535</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de modificar productos). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con factor 2,24. Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, y el empaquetado fraccionable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (100 unidades por paquete; stock 40, umbral 10, precio de compra 1000,00, reposición 20) con su fraccionado CLV001F.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; del umbral de CLV001 con el valor 50; justo antes de guardar, otro usuario da de baja CLV001 (con su fraccionado).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestra el formulario del umbral con el error general No se puede modificar: el producto está dado de baja., sin recargar la pantalla. CLV001 sigue dado de baja, con umbral 10, y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 25. Los números fuera de rango

#### CP-1304 — El alta con números fuera de rango

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1304)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta con números fuera de rango</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta rechace con su mensaje cada número que pasa el tope de la base, también uno gigante, sin romperse, y acepte el valor justo en el tope.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 excepción 6; D-59; D-699, D-1038</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente (tiene todos los permisos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existe el empaquetado TOR001 (precio de compra 1000,00, umbral 10, reposición 20). Datos válidos del alta: los de CP-185, con un código nuevo.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar &quot;Aceptar&quot; del alta con el precio de compra 99.999.999,99; después, 100.000.000,00 y 9999999999999999999999999999999 (31 cifras).</td></tr><tr><td>2</td><td>Lo mismo, con el contenido por paquete 99.999.999,99, 100.000.000,00 y 9999999999999999999999999999999 (31 cifras) (medido por peso).</td></tr><tr><td>3</td><td>Lo mismo, con el stock inicial 99.999.999, 100.000.000 y 9999999999999999999999999999999 (31 cifras).</td></tr><tr><td>4</td><td>Lo mismo, con el umbral mínimo 2.147.483.647, 2.147.483.648 y 9999999999999999999999999999999 (31 cifras).</td></tr><tr><td>5</td><td>Lo mismo, con la cantidad de reposición 100.000, 100.001 y 9999999999999999999999999999999 (31 cifras).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada paso, el primer valor pide la confirmación; el segundo y el gigante muestran el formulario con el mensaje en su campo: &quot;El precio de compra no puede superar 99.999.999,99.&quot;, &quot;El contenido por paquete no puede superar 99.999.999,99.&quot;, &quot;El stock no puede superar 99.999.999.&quot;, &quot;El umbral mínimo no puede superar 2.147.483.647.&quot; y &quot;La cantidad de reposición no puede superar 100.000.&quot;. Ninguno rompe la pantalla ni registra un producto.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1305 — La modificación con números fuera de rango

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1305)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación con números fuera de rango</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica lo mismo en la modificación del empaquetado: el precio de compra y la cantidad de reposición.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-02 excepciones; D-59; D-699, D-1038</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente (tiene todos los permisos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existe el empaquetado TOR001 (precio de compra 1000,00, umbral 10, reposición 20). Datos válidos del alta: los de CP-185, con un código nuevo.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar &quot;Confirmar&quot; de la modificación de TOR001 con el precio de compra 99.999.999,99; después, 100.000.000,00 y 9999999999999999999999999999999 (31 cifras).</td></tr><tr><td>2</td><td>Lo mismo, con la cantidad de reposición 100.000, 100.001 y 9999999999999999999999999999999 (31 cifras).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada paso, el primer valor pide la confirmación; los otros dos muestran el formulario con &quot;El precio de compra no puede superar 99.999.999,99.&quot; o &quot;La cantidad de reposición no puede superar 100.000.&quot; en su campo. Ninguno rompe la pantalla ni modifica TOR001.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1306 — El umbral fuera de rango

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1306)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El umbral fuera de rango</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana del umbral con un umbral que pasa el tope de la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-26; D-699</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente (tiene todos los permisos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existe el empaquetado TOR001 (precio de compra 1000,00, umbral 10, reposición 20). Datos válidos del alta: los de CP-185, con un código nuevo.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar el umbral de TOR001 con 2.147.483.647; después, con 2.147.483.648 y 9999999999999999999999999999999 (31 cifras).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El primero pide la confirmación; los otros dos muestran &quot;El umbral mínimo no puede superar 2.147.483.647.&quot; sin romper la pantalla ni modificar el umbral.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1307 — La ganancia fuera de rango

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1307)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ganancia fuera de rango</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de la fórmula con una ganancia que pasa el tope de la base.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-07; D-699</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con el gerente (tiene todos los permisos).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Fórmula vigente con IVA 21 % y ganancia 103 % (factor 2,24). Existe el empaquetado TOR001 (precio de compra 1000,00, umbral 10, reposición 20). Datos válidos del alta: los de CP-185, con un código nuevo.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar la fórmula con IVA 21 y ganancia 2.147.483.648; después, con 9999999999999999999999999999999 (31 cifras).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los dos muestran &quot;La ganancia no puede superar 2.147.483.647.&quot; en la ganancia, sin romper la pantalla ni modificar la fórmula.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 26. Los lotes del producto

Los casos que pasaron del documento de pantallas de descuentos conservan su número (D-737).

#### CP-449 — Sin sesión se pide iniciar sesión

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-449)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin sesión se pide iniciar sesión</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin una sesión iniciada, cada pedido de las ventanas de los lotes lleve al inicio de sesión.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-97 y CU-91 (precondiciones); D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No hay una sesión iniciada.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de los lotes.</td></tr><tr><td>2</td><td>Pedir la ventana para modificarlos.</td></tr><tr><td>3</td><td>Enviar &quot;+&quot;.</td></tr><tr><td>4</td><td>Enviar &quot;-&quot;.</td></tr><tr><td>5</td><td>Enviar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se redirige al inicio de sesión.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-450 — Sin los permisos de ver los lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-450)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin los permisos de ver los lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que sin ninguno de los dos permisos de consulta no se muestren los lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-97 (precondición); RF-20; RF-21; D-732</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado sin los permisos de ver el inventario ni de ver los descuentos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00). LAT004 tiene stock 30, cargado en lotes de 20 (vence en 60 días) y 10 (vence en 5).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de los lotes de LAT004.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No tiene acceso para ver los lotes.; no aparece &quot;Latex interior 4 L&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-451 — Botón &quot;Modificar lotes&quot; según el permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-451)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Botón &quot;Modificar lotes&quot; según el permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana de los lotes ofrezca &quot;Modificar lotes&quot; solo con el permiso de cargar lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 paso 1; RF-20; RF-21; D-237, D-241; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). LAT004 tiene stock 30, cargado en lotes de 20 (vence en 60 días) y 10 (vence en 5).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de los lotes.</td></tr><tr><td>2</td><td>Lo mismo, con un empleado sin el permiso de cargar lotes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Caso 1: está el botón que abre la ventana de modificación. Caso 2: no está.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-452 — Sin el permiso de cargar lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-452)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin el permiso de cargar lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, sin el permiso (por ejemplo, escribiendo la dirección), modificar, &quot;+&quot;, &quot;-&quot; y &quot;Confirmar&quot; informen que no tiene acceso, sin cambiar los lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 (precondición); RF-20; RF-21; D-241; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un empleado sin el permiso de cargar lotes. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). LAT004 tiene stock 30, cargado en lotes de 20 (vence en 60 días) y 10 (vence en 5).</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana para modificar los lotes.</td></tr><tr><td>2</td><td>Enviar &quot;+&quot; con 5 unidades que vencen en 9 días.</td></tr><tr><td>3</td><td>Enviar &quot;-&quot; de un lote guardado, por su id.</td></tr><tr><td>4</td><td>Enviar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso se informa que no tiene acceso. Los lotes siguen siendo los de 10 y 20; no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-453 — Producto que no admite los lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-453)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Producto que no admite los lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica las ventanas de un producto inexistente, dado de baja o no expirable.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CO-103 y CO-110 (precondiciones); D-730</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00). Existe el empaquetado no expirable TOR001.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de los lotes, la de modificarlos, enviar &quot;+&quot; y enviar &quot;Confirmar&quot; de un producto inexistente.</td></tr><tr><td>2</td><td>Lo mismo, con LAT004 dado de baja.</td></tr><tr><td>3</td><td>Lo mismo, con TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Casos 1 y 2: en cada uno se informa El producto no existe. Caso 3: El producto no es expirable. No se guarda ningún lote.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-455 — La ventana muestra el producto y sus lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-455)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana muestra el producto y sus lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana de los lotes muestre el nombre y el código del producto, su precio de venta, el precio con el porcentaje del descuento, sus unidades totales y los lotes desde el que vence primero.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-97 pasos 2-3; CO-110 y su DSD; RNF-04; D-166, D-237; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). LAT004 tiene stock 30, cargado en lotes de 20 (vence en 60 días) y 10 (vence en 5).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de los lotes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se muestran &quot;Latex interior 4 L&quot;, LAT004, $ 2.240,00, $ 1.680,00, Unidades totales: 30 y los lotes con su fecha (DD/MM/AAAA) y cantidad, primero el que vence en 5 días.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-456 — Producto sin lotes cargados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-456)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Producto sin lotes cargados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica la ventana de un producto sin lotes.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-97; CO-110 (precondición); D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00). No tiene lotes cargados.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de los lotes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa El producto no tiene lotes cargados. y está el botón &quot;Modificar lotes&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-457 — La ventana de modificación empieza con los lotes guardados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-457)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana de modificación empieza con los lotes guardados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana para modificar los lotes empiece con los lotes guardados (cada uno con su id), las unidades totales y las que faltan por cargar, pida la cantidad y la fecha del lote a agregar y, abierta a mano, se pueda cancelar; y que volver a abrirla descarte lo que no se confirmó.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 pasos 1-2; CO-103 y su DSD; DSS CU-91; D-159, D-238, D-244; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Tiene un lote de 30 (vence en 60 días) y un proceso llevó el stock de LAT004 a 50: faltan 20 por cargar.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana para modificar los lotes.</td></tr><tr><td>2</td><td>Enviar &quot;+&quot; con 5 unidades que vencen en 9 días.</td></tr><tr><td>3</td><td>Volver a pedir la ventana.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la lista tiene el lote de 30 que vence en 60 días, con su id; se muestran Unidades totales: 50 y Por cargar: 20; el formulario pide la cantidad y la fecha; la ventana tiene &quot;Cancelar&quot;, que la cierra sin guardar. Paso 3: la lista vuelve a tener solo el lote de 30.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-458 — &quot;+&quot; agrega el lote a la lista

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-458)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;+&quot; agrega el lote a la lista</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;+&quot; agregue el lote a la lista, ordenada por vencimiento y con un identificador provisorio, y baje las unidades por cargar, sin guardar nada todavía.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 paso 3; CO-104 y su DSD; D-159, D-160, D-238, D-244; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes). La ventana para modificar los lotes está abierta. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Tiene un lote de 30 (vence en 60 días) y un proceso llevó el stock de LAT004 a 50: faltan 20 por cargar.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;+&quot; con 5 unidades que vencen en 9 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La lista queda con el lote de 5 (9 días, identificador nuevo-1) y el de 30 (60 días); Por cargar: 15. Los lotes guardados no cambian y no se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-459 — Un lote con una fecha que ya está se suma

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-459)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un lote con una fecha que ya está se suma</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si el lote agregado vence el mismo día que uno de la lista, se sumen sus cantidades y el lote conserve su identificador.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 paso 3; D-238, D-244; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes). La ventana para modificar los lotes está abierta.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Tiene un lote de 30 (vence en 60 días) y un proceso llevó el stock de LAT004 a 50: faltan 20 por cargar.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;+&quot; con 5 unidades que vencen en 60 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La lista queda con un solo lote de 35 que vence en 60 días, con el id del lote guardado; Por cargar: 15.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-460 — &quot;-&quot; saca el lote de la lista

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-460)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;-&quot; saca el lote de la lista</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;-&quot; saque de la lista el lote indicado por su identificador (el id de un lote guardado o el provisorio de uno agregado) y suba las unidades por cargar, sin guardar nada; un identificador que no está no cambia la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 paso 3; CO-105 y su DSD; D-159, D-160, D-238, D-244; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes). La ventana para modificar los lotes está abierta.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). LAT004 tiene stock 30, cargado en lotes de 20 (vence en 60 días) y 10 (vence en 5).</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;-&quot; del lote que vence en 5 días, por su id.</td></tr><tr><td>2</td><td>Quitar ese lote, agregar uno de 4 que vence en 9 días (nuevo-1) y enviar &quot;-&quot; de nuevo-1.</td></tr><tr><td>3</td><td>Enviar &quot;-&quot; de nuevo-7, que no está en la lista.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Casos 1 y 2: la lista queda con el lote de 20; Por cargar: 10. Caso 3: la lista no cambia. En ningún caso cambian los lotes guardados.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-461 — Un lote inválido se informa en su campo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-461)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un lote inválido se informa en su campo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, al agregar, una cantidad o una fecha inválida se informe en su campo, sin cambiar la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 paso 4, excepciones 4a y 4b; CO-104 (precondiciones); DSD CO-104; D-157, D-235, D-239, D-248; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes). La ventana para modificar los lotes está abierta.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Tiene un lote de 30 (vence en 60 días) y un proceso llevó el stock de LAT004 a 50: faltan 20 por cargar.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;+&quot; con la fecha válida y cantidad vacía; 0; -1; 2,5 (producto por unidades); &quot;abc&quot;; 21 (faltan 20).</td></tr><tr><td>2</td><td>Lo mismo, con 5 unidades y fecha vacía; 31/01/2027 (no es como la envía el calendario, AAAA-MM-DD); 2027-02-31 (no existe); ayer.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cada envío informa el error solo en su dato (cantidad ×6, fecha ×4). La lista y las unidades por cargar (20) no cambian.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-462 — Valores límite válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-462)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Valores límite válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que se admitan un lote que vence hoy y, en un fraccionado por peso, una cantidad con dos decimales.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (valores límite)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 paso 4; D-157, D-235, D-239; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Tiene un lote de 30 (vence en 60 días) y un proceso llevó el stock de LAT004 a 50: faltan 20 por cargar. Existe además el fraccionado por peso CEM001F (37,5 kg) con su descuento por expiración.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la ventana de LAT004 abierta, enviar &quot;+&quot; con 20 unidades que vencen hoy.</td></tr><tr><td>2</td><td>Con la ventana de CEM001F abierta, enviar &quot;+&quot; con 12.25 kg que vencen en 30 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En cada caso el lote se agrega a la lista sin errores.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-463 — &quot;Confirmar&quot; guarda los lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-463)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Confirmar&quot; guarda los lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con todas las unidades cargadas, &quot;Confirmar&quot; guarde la lista de la ventana, actualice el estado, anuncie la operación, recargue la pantalla y muestre el mensaje de éxito arriba de la lista.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 pasos 5-6 y postcondición; CO-106 y su DSD; RNF-10; D-155, D-160, D-240; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Tiene un lote de 30 (vence en 60 días) y un proceso llevó el stock de LAT004 a 50: faltan 20 por cargar.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la ventana para modificar los lotes y agregar 20 unidades que vencen en 5 días.</td></tr><tr><td>2</td><td>Enviar &quot;Confirmar&quot;.</td></tr><tr><td>3</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: los lotes son el de 20 (5 días) y el de 30 (60 días); el descuento queda &quot;Activo&quot; (un lote vence dentro de la anticipación); se anuncia &quot;Carga de lotes&quot;, detalle &quot;Latex interior 4 L&quot;, éxito sí; la respuesta recarga la pantalla. Paso 3: arriba de la lista aparece Lotes de &quot;Latex interior 4 L&quot; cargados con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-464 — &quot;Confirmar&quot; con una lista que no se puede guardar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-464)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Confirmar&quot; con una lista que no se puede guardar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si faltan o sobran unidades o un lote no es válido, no se guarde nada y se informe, con la ventana abierta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 paso 5 y excepción 5; RNF-05; RNF-07; D-160, D-235, D-240; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Tiene un lote de 30 (vence en 60 días) y un proceso llevó el stock de LAT004 a 50: faltan 20 por cargar.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la ventana y enviar &quot;Confirmar&quot; sin agregar nada.</td></tr><tr><td>2</td><td>Abrir la ventana, agregar 20 unidades, una venta lleva el stock a 45 y enviar &quot;Confirmar&quot;.</td></tr><tr><td>3</td><td>Con un lote de 20 que venció ayer y todavía no se eliminó, abrir la ventana y enviar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Caso 1: Faltan cargar 20 unidades. Caso 2: se informa que sobran unidades. Caso 3: se informa que la fecha no puede ser anterior a hoy. En ningún caso cambian los lotes ni se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-465 — Falla inesperada al guardar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-465)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al guardar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, ante una falla inesperada, los lotes no cambien, se anuncie la falla, se recargue la pantalla y se informe que no se pudo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-240; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes). Hay un oyente de prueba en el anuncio de operaciones. La base de datos falla al guardar un lote (&quot;conexión perdida&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Tiene un lote de 30 (vence en 60 días) y un proceso llevó el stock de LAT004 a 50: faltan 20 por cargar.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la ventana, agregar 20 unidades y enviar &quot;Confirmar&quot;.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los lotes no cambian; se anuncia &quot;Carga de lotes&quot;, detalle &quot;Latex interior 4 L&quot;, éxito no, error &quot;conexión perdida&quot;; la respuesta recarga la pantalla. Paso 2: se informa que no se pudo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-466 — Sin la lista de la ventana

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-466)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Sin la lista de la ventana</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la lista de la ventana no está en la sesión (no se abrió la ventana, ya se confirmó en otra pestaña, o el sistema pidió la carga pero la ventana no se abrió), &quot;+&quot;, &quot;-&quot; y &quot;Confirmar&quot; pidan volver a abrirla, sin cambiar nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-244; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes). Hay un oyente de prueba en el anuncio de operaciones. No se abrió la ventana para modificar los lotes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). LAT004 tiene stock 30, cargado en lotes de 20 (vence en 60 días) y 10 (vence en 5).</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;+&quot; con 5 unidades que vencen en 9 días.</td></tr><tr><td>2</td><td>Enviar &quot;-&quot; de un lote guardado.</td></tr><tr><td>3</td><td>Enviar &quot;Confirmar&quot;.</td></tr><tr><td>4</td><td>Abrir la ventana con &quot;Modificar lotes&quot;, enviar &quot;Confirmar&quot; y volver a enviar &quot;Confirmar&quot; (como desde otra pestaña).</td></tr><tr><td>5</td><td>Con el stock de LAT004 en 40 (faltan cargar 10), que el sistema pida la carga de los lotes sin que se abra la ventana; enviar &quot;+&quot; con 5 unidades que vencen en 9 días y &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 3 y 5: en cada caso se pide volver a abrir la ventana de los lotes; los lotes no cambian y no se anuncia nada. Paso 4: el primer &quot;Confirmar&quot; guarda los lotes y se anuncia una sola &quot;Carga de lotes&quot;; el segundo pide volver a abrir la ventana y los lotes no cambian.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-472 — La fecha se elige en un calendario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-472)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La fecha se elige en un calendario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la fecha del lote se elija en un calendario que no ofrece días pasados, y que, si el lote tiene un error, el calendario conserve la fecha elegida.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 paso 3; D-235, D-248; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Tiene un lote de 30 (vence en 60 días) y un proceso llevó el stock de LAT004 a 50: faltan 20 por cargar.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana para modificar los lotes.</td></tr><tr><td>2</td><td>Enviar &quot;+&quot; con 0 unidades que vencen en 9 días.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el campo de la fecha es un calendario (campo de fecha) cuyo primer día elegible es hoy. Paso 2: se informa el error de la cantidad y el calendario conserva la fecha que vence en 9 días.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-476 — El pedido de la carga de lotes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-476)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pedido de la carga de lotes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica cuándo el pedido devuelve la dirección de la carga automática.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 precondición y paso 1; RNF-05; D-234, D-734</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El pedido es de un empleado con sesión y el permiso de cargar lotes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 (stock 30), sin lotes.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la carga de lotes de LAT004, sin descuento.</td></tr><tr><td>2</td><td>Lo mismo, con su descuento por expiración.</td></tr><tr><td>3</td><td>Lo mismo, con LAT004 dado de baja; sin el permiso de cargar lotes; con las 30 unidades cargadas en un lote; con el empaquetado no expirable TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Casos 1 y 2: devuelve la dirección de la carga automática de los lotes de LAT004 (sin depender del descuento). Los demás: no devuelve una dirección (None).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-477 — La ventana automática no se puede cerrar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-477)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana automática no se puede cerrar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la carga automática de los lotes empiece con los lotes guardados, pida la cantidad y la fecha, indique cuántas unidades faltan y no tenga la cruz ni &quot;Cancelar&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 pasos 1-2; RNF-05; D-250; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Tiene un lote de 30 (vence en 60 días) y un proceso llevó el stock de LAT004 a 50: faltan 20 por cargar.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la carga automática de los lotes de &quot;Vencimiento latex&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La lista tiene el lote de 30 que vence en 60 días; el formulario pide la cantidad y la fecha; el título es Cargar lotes de Latex interior 4 L y la nota, Cargue las 20 unidades restantes para continuar. La ventana no tiene la cruz ni &quot;Cancelar&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-478 — La ventana sigue siendo automática

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-478)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana sigue siendo automática</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, después de &quot;+&quot;, &quot;-&quot; o de un error al confirmar, la ventana siga sin poder cerrarse y la nota se actualice.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 paso 3, excepción 5; RNF-05; D-244, D-250; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Tiene un lote de 30 (vence en 60 días) y un proceso llevó el stock de LAT004 a 50: faltan 20 por cargar.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la carga automática y enviar &quot;+&quot; con 5 unidades que vencen en 9 días.</td></tr><tr><td>2</td><td>Enviar &quot;-&quot; de nuevo-1.</td></tr><tr><td>3</td><td>Enviar &quot;Confirmar&quot; (faltan 20).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Cargue las 15 unidades restantes para continuar. Paso 2: Cargue las 20 unidades restantes para continuar. Paso 3: se informa Faltan cargar 20 unidades. En los tres, la ventana no tiene la cruz ni &quot;Cancelar&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-479 — Acceso a la carga automática

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-479)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Acceso a la carga automática</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica quién puede abrir la carga automática y de qué producto.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 (precondiciones); RF-20; RF-21; D-246, D-250, D-730, D-732</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30). Existe el empaquetado no expirable TOR001.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión, pedir con HTMX la carga automática de LAT004.</td></tr><tr><td>2</td><td>Lo mismo, con sesión, sin el permiso de cargar lotes.</td></tr><tr><td>3</td><td>Lo mismo, con LAT004 dado de baja.</td></tr><tr><td>4</td><td>Lo mismo, con TOR001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Caso 1: la respuesta lleva la página entera al inicio de sesión, con el aviso de sesión vencida (D-246). Caso 2: se informa que no tiene acceso. Caso 3: El producto no existe. Caso 4: El producto no es expirable.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-480 — Confirmar la carga automática

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-480)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Confirmar la carga automática</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con todas las unidades cargadas, &quot;Confirmar&quot; guarde los lotes, anuncie la operación y, sin un paso siguiente, recargue la pantalla con el mensaje de éxito.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 pasos 5-6; CO-106; RNF-10; D-240, D-250, D-252; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (stock 30) con su descuento por expiración &quot;Vencimiento latex&quot; (25 %, 10 días de anticipación). Tiene un lote de 30 (vence en 60 días) y un proceso llevó el stock de LAT004 a 50: faltan 20 por cargar.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la carga automática y agregar 20 unidades que vencen en 5 días.</td></tr><tr><td>2</td><td>Enviar &quot;Confirmar&quot;.</td></tr><tr><td>3</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: los lotes son el de 20 (5 días) y el de 30 (60 días); se anuncia &quot;Carga de lotes&quot;, detalle &quot;Latex interior 4 L&quot;, éxito sí; la respuesta recarga la pantalla. Paso 3: aparece que los lotes se cargaron con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-483 — El pedido de la carga con la propuesta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-483)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El pedido de la carga con la propuesta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica adónde lleva el pedido con una propuesta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 secuencia alternativa 1; D-256, D-734</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El pedido es de un empleado con sesión y el permiso de cargar lotes.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 (stock 30), sin lotes ni descuento.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la carga de lotes de LAT004 con la propuesta de un lote de 30 que vence en 20 días.</td></tr><tr><td>2</td><td>Lo mismo, con una propuesta vacía.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Caso 1: devuelve la dirección de la ventana de la propuesta de LAT004. Caso 2: la de su carga automática de los lotes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-484 — La ventana de la propuesta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-484)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana de la propuesta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana muestre solo los lotes propuestos, cuántas unidades carga la propuesta, &quot;Aceptar&quot; y &quot;Cargar a mano&quot;, y que no se pueda cerrar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 secuencia alternativa 1; RNF-05; D-72, D-73, D-257; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes). La pantalla de fraccionar pidió la carga con la propuesta de un lote de 50 kg que vence en 20 días (DEP-07b).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el fraccionado CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot; (por peso) con su descuento por expiración &quot;Vto cemento suelto&quot; (40 %, 5 días) y un lote de 37,5 kg que vence en 60 días; se fraccionaron 2 bolsas de CEM001 (50 kg): su stock es 87,5 y faltan 50 por cargar.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana a la que lleva la dirección recibida.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El título es Lotes propuestos para Bolsa de cemento 25 kg - a granel, con la nota Se generaron a partir de los lotes del paquete fraccionado. y La propuesta carga 50 de las 50 unidades por cargar. Aparece el lote que vence en 20 días, pero no el que ya tenía (60 días). Tiene &quot;Aceptar&quot; y &quot;Cargar a mano&quot; (que abre la carga automática), sin la cruz ni &quot;Cancelar&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-485 — &quot;Aceptar&quot; una propuesta que carga todo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-485)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Aceptar&quot; una propuesta que carga todo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la propuesta carga todas las unidades, &quot;Aceptar&quot; la sume a los lotes que ya tenía (los de la misma fecha, en un solo lote), guarde, anuncie y recargue con el mensaje de éxito.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra (partición de equivalencias)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 secuencia alternativa 1, pasos 5-6; CO-106; RNF-10; D-238, D-240, D-258; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes). Hay un oyente de prueba en el anuncio de operaciones. La ventana de la propuesta está abierta.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el fraccionado CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot; (por peso) con su descuento por expiración &quot;Vto cemento suelto&quot; (40 %, 5 días) y un lote de 37,5 kg que vence en 60 días; se fraccionaron 2 bolsas de CEM001 (50 kg): su stock es 87,5 y faltan 50 por cargar.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con la propuesta de 50 kg que vence en 20 días, enviar &quot;Aceptar&quot;; pedir la pantalla del inventario.</td></tr><tr><td>2</td><td>Lo mismo, con la propuesta de 50 kg que vence en 60 días (la fecha del lote que ya tenía).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Caso 1: los lotes son 50 (20 días) y 37,5 (60 días). Caso 2: un solo lote de 87,5 que vence en 60 días. En los dos se anuncia &quot;Carga de lotes&quot;, detalle &quot;Bolsa de cemento 25 kg - a granel&quot;, éxito sí; la respuesta recarga la pantalla y aparece que los lotes se cargaron con éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-486 — &quot;Aceptar&quot; una propuesta que no carga todo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-486)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Aceptar&quot; una propuesta que no carga todo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si la propuesta no alcanza para todas las unidades, &quot;Aceptar&quot; abra la carga automática con la propuesta ya agregada, sin guardar, y que se pueda completar como cualquier carga.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 secuencia alternativa 1, paso 3, excepción 5; RNF-05; D-250, D-258, D-417; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes). Hay un oyente de prueba en el anuncio de operaciones. La pantalla de fraccionar pidió la carga con la propuesta de un lote de 30 kg que vence en 20 días (el paquete tenía unidades sin cargar). La ventana de la propuesta está abierta.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el fraccionado CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot; (por peso) con su descuento por expiración &quot;Vto cemento suelto&quot; (40 %, 5 días) y un lote de 37,5 kg que vence en 60 días; se fraccionaron 2 bolsas de CEM001 (50 kg): su stock es 87,5 y faltan 50 por cargar.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Aceptar&quot;.</td></tr><tr><td>2</td><td>Enviar &quot;+&quot; con 20 kg que vencen en 9 días y &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la carga automática tiene los lotes de 30 (20 días) y 37,5 (60 días), dice Cargue las 20 unidades restantes para continuar, no muestra ningún error (tampoco Faltan cargar 20 unidades.) y no tiene la cruz ni &quot;Cancelar&quot;; no se guarda nada ni se anuncia. Paso 2: se guardan los tres lotes y la respuesta recarga la pantalla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-487 — &quot;Cargar a mano&quot;

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-487)</th></tr>
<tr><th align="left">Título</th><td colspan="2">&quot;Cargar a mano&quot;</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que &quot;Cargar a mano&quot; abra la carga automática con los lotes que ya tenía y descarte la propuesta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 secuencia alternativa 1; RNF-05; D-73, D-258; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes). La pantalla de fraccionar pidió la carga con la propuesta de un lote de 50 kg que vence en 20 días (DEP-07b).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el fraccionado CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot; (por peso) con su descuento por expiración &quot;Vto cemento suelto&quot; (40 %, 5 días) y un lote de 37,5 kg que vence en 60 días; se fraccionaron 2 bolsas de CEM001 (50 kg): su stock es 87,5 y faltan 50 por cargar.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la carga automática (&quot;Cargar a mano&quot;).</td></tr><tr><td>2</td><td>Enviar &quot;Aceptar&quot; de la propuesta.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la lista tiene solo el lote de 37,5 que vence en 60 días y dice Cargue las 50 unidades restantes para continuar. Paso 2: se pide volver a abrir la ventana de los lotes (la propuesta ya no está).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-488 — Acceso a la propuesta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-488)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Acceso a la propuesta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica quién puede abrir y aceptar la propuesta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-91 (precondiciones); RF-20; RF-21; D-244, D-246, D-257, D-730, D-732</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes). En los casos 1 a 3, la pantalla de fraccionar pidió la carga con la propuesta de un lote de 30 kg que vence en 20 días.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el fraccionado CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot; (por peso) con un lote de 37,5 kg que vence en 60 días; se fraccionaron 2 bolsas de CEM001 (50 kg): su stock es 87,5 y faltan 50 por cargar.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Sin sesión, pedir con HTMX la ventana de la propuesta y enviar &quot;Aceptar&quot;.</td></tr><tr><td>2</td><td>Lo mismo, con sesión, sin el permiso de cargar lotes.</td></tr><tr><td>3</td><td>Lo mismo, con CEM001F dado de baja.</td></tr><tr><td>4</td><td>Lo mismo, sin una propuesta pedida.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Caso 1: las respuestas llevan la página entera al inicio de sesión, con el aviso de sesión vencida. Caso 2: se informa que no tiene acceso. Caso 3: El producto no existe. Caso 4: se pide volver a abrir la ventana de los lotes. En ningún caso cambian los lotes.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-489 — Falla inesperada al aceptar

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-489)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Falla inesperada al aceptar</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, ante una falla inesperada al guardar la propuesta, no cambien los lotes, se anuncie la falla, se recargue la pantalla y se informe que no se pudo.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-10; D-240, D-258; D-729, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes). La pantalla de fraccionar pidió la carga con la propuesta de un lote de 50 kg que vence en 20 días (DEP-07b). Hay un oyente de prueba en el anuncio de operaciones. La base de datos falla al guardar un lote (&quot;conexión perdida&quot;).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el fraccionado CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot; (por peso) con su descuento por expiración &quot;Vto cemento suelto&quot; (40 %, 5 días) y un lote de 37,5 kg que vence en 60 días; se fraccionaron 2 bolsas de CEM001 (50 kg): su stock es 87,5 y faltan 50 por cargar.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir la ventana de la propuesta y enviar &quot;Aceptar&quot;.</td></tr><tr><td>2</td><td>Pedir la pantalla del inventario (la recarga).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: los lotes no cambian; se anuncia &quot;Carga de lotes&quot;, detalle &quot;Bolsa de cemento 25 kg - a granel&quot;, éxito no, error &quot;conexión perdida&quot;; la respuesta recarga la pantalla. Paso 2: se informa que no se pudo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1326 — Ver los lotes con el permiso de inventario o de descuentos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1326)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Ver los lotes con el permiso de inventario o de descuentos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana de los lotes se abra con cualquiera de los dos permisos de consulta.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-97 (precondición); RF-20; D-732</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00), con stock 30 cargado en un lote de 30 que vence en 60 días.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de los lotes con un empleado que solo tiene el permiso de ver el inventario.</td></tr><tr><td>2</td><td>Lo mismo, con uno que solo tiene el de ver los descuentos.</td></tr><tr><td>3</td><td>Lo mismo, con uno que no tiene ninguno de los dos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Casos 1 y 2: se muestra la ventana con el lote. Caso 3: No tiene acceso para ver los lotes., sin los datos del producto.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1327 — El precio con descuento, solo con un descuento vigente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1327)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El precio con descuento, solo con un descuento vigente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana muestre el precio con descuento solo si el producto tiene un descuento por expiración no dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-97 paso 2; D-166, D-731</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00), con stock 30 cargado en un lote de 30 que vence en 60 días.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana de los lotes de LAT004 sin descuento.</td></tr><tr><td>2</td><td>Crear su descuento &quot;Vencimiento latex&quot; (25 %, 10 días) y pedirla de nuevo.</td></tr><tr><td>3</td><td>Dar de baja el descuento y pedirla de nuevo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 3: se muestran el nombre, el código, $ 2.240,00, las unidades totales y el lote, sin &quot;P. con descuento&quot;. Paso 2: se muestra también P. con descuento: $ 1.680,00.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1329 — El aviso de unidades por cargar en inventario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1329)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El aviso de unidades por cargar en inventario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el aviso al lado de &quot;Ver lotes&quot;.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-05; RNF-07; D-236, D-735</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene el permiso de ver el inventario).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Con un lote de 30 y stock 50, pedir la pantalla del inventario.</td></tr><tr><td>2</td><td>Con los 30 cargados en lotes y stock 30, lo mismo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Caso 1: al lado del botón &quot;Ver lotes&quot; de LAT004 aparece el aviso Faltan cargar 20 unidades. Caso 2: no aparece.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1330 — Fraccionar sin descuentos abre la propuesta

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1330)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Fraccionar sin descuentos abre la propuesta</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que fraccionar un expirable sin descuentos pida la carga de los lotes del fraccionado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; CU-91 secuencia alternativa 1; D-716, D-734</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario, de fraccionar productos y de cargar lotes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado fraccionable y expirable CLV001 &quot;Caja de clavos 2 pulgadas&quot; (100 unidades por paquete, stock 40) con su fraccionado CLV001F (stock 0), sin descuentos. Los 40 paquetes están en un lote que vence en 30 días.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Confirmar&quot; del fraccionamiento de 2 paquetes de CLV001.</td></tr><tr><td>2</td><td>Pedir la ventana a la que lleva la respuesta y enviar &quot;Aceptar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la respuesta lleva a la ventana de la propuesta de los lotes de CLV001F. Paso 2: la ventana muestra un lote de 200 unidades con la fecha del lote del paquete; al aceptar, la respuesta recarga la pantalla y CLV001F queda con ese lote.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1331 — Lo que sigue a la carga

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1331)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que sigue a la carga</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, después de confirmar la carga pedida con `al_terminar`, se siga con esa dirección.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vistas)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-223, D-252, D-734</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de cargar lotes).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el empaquetado expirable LAT004 &quot;Latex interior 4 L&quot; (precio de venta 2240,00), con stock 30 y sin lotes. Existe el fraccionado CEM001F (37,5 kg) con un lote de 37,5 que vence en 60 días; un fraccionamiento lo llevó a 87,5 kg.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la carga de LAT004 con `al_terminar` igual a la dirección del alta del descuento de CEM001F; abrir la ventana, cargar las 30 unidades y enviar &quot;Confirmar&quot;.</td></tr><tr><td>2</td><td>Pedir la carga de CEM001F con la propuesta de 50 kg que vence en 20 días y la misma dirección en `al_terminar`; abrir la propuesta y enviar &quot;Aceptar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">En los dos casos se guardan los lotes y la respuesta lleva a la dirección indicada, sin recargar la pantalla.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>


### 27. Caja blanca de las operaciones (D-910, D-911)

#### CP-1631 — Al confirmar, el modelo rechaza la cantidad

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1631)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al confirmar, el modelo rechaza la cantidad</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si al confirmar el modelo rechaza el fraccionamiento que el formulario aceptó, la ventana muestre el error en la cantidad, sin fraccionar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja blanca (caminos 8 y 12 de fraccionar un producto)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 excepciones 5a y 5b; CO-29; D-910</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de fraccionar productos). La reposición automática es la real. Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen una categoría, una marca, un modelo y un tamaño activos. Existe CLV001 &quot;Caja de clavos 2 pulgadas&quot; (fraccionable, 100 unidades por paquete, stock 40, umbral 10) con su fraccionado CLV001F (stock 0).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar el fraccionamiento de 2 paquetes de CLV001, mientras una venta deja a CLV001 con 1 paquete entre el control de la pantalla y el fraccionamiento.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se recarga la pantalla. El formulario muestra en la cantidad &quot;La cantidad a fraccionar supera el stock disponible.&quot;. CLV001 queda con 1 (lo que dejó la venta) y CLV001F con 0. No se anuncia nada (tampoco &quot;Reposición automática&quot;).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1634 — Al registrar, el modelo rechaza el código

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1634)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Al registrar, el modelo rechaza el código</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si al registrar el modelo rechaza el alta que el formulario aceptó, se vuelva al formulario con el error en su campo, sin registrar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja blanca (camino 4 de dar de alta un empaquetado)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 7 y excepción 7a; D-910</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. No hay productos registrados. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Confirmar el alta con los datos válidos, mientras otro usuario registra &quot;Registrado mientras tanto&quot; con el código TOR001 entre la validación del formulario y el registro.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se recarga la pantalla. El formulario muestra el error en el código. El único producto registrado es &quot;Registrado mientras tanto&quot;. No se anuncia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1635 — El precio de venta superaría el máximo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1635)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El precio de venta superaría el máximo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el formulario del alta rechace un precio de compra con el que el precio de venta superaría el máximo, sin pedir la confirmación.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelo), caja blanca (camino 2 de dar de alta un empaquetado)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01 paso 6 y excepción 6; RF-06; D-59, D-910</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con un usuario empleado activo (tiene los permisos de ver el inventario y de alta de producto). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la categoría Fijaciones, la marca Bahco, el modelo B640 y el tamaño 6x40 mm, activos. No hay productos registrados. Datos válidos del alta: nombre &quot;Caja de tornillos 6x40&quot;, código TOR001, categoría Fijaciones, marca Bahco, modelo B640, tamaño 6x40 mm, medición por unidades, no fraccionable, no expira, 100 unidades por paquete, precio de compra 1000,00, stock 40, umbral 10 y reposición 20. Fórmula vigente con IVA 21 % y ganancia 9880 % (factor 100,01).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar &quot;Agregar&quot; con los datos válidos y precio de compra 99.999.999,99.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El formulario muestra en el precio de compra &quot;Con ese precio de compra, el precio de venta supera el máximo permitido.&quot;, sin la confirmación. No se registra nada ni se anuncia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 28. Fraccionar con paquetes reservados (D-942)

#### CP-1683 — El recuadro con los paquetes reservados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1683)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El recuadro con los paquetes reservados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la ventana del fraccionamiento muestre los paquetes no reservados y cuántos están en reserva. El paso 3, con un solo paquete disponible, en singular (agregado por la mutación 37 de ventas, aprobado por el autor, respuesta 332).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelos de inventario, ventas y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 paso 2; D-138, D-942</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026. Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El cliente activo &quot;Benítez, Carlos&quot; y el gerente activo gerente@gama.com. CEM001 &quot;Bolsa de cemento 25 kg&quot; (empaquetado, por peso, fraccionable, 12 bolsas en stock, umbral mínimo 5) con su fraccionado CEM001F; el plazo &quot;Obra&quot; (10 %, del 01/11 al 30/11) sobre CEM001; y la reserva pendiente RVA-00000004 de Carlos Benítez del 10/11/2026 a las 09:00, de 2 bolsas de CEM001 con Obra.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana del fraccionamiento de CEM001.</td></tr><tr><td>2</td><td>Cancelar RVA-00000004 y pedirla otra vez.</td></tr><tr><td>3</td><td>Registrar la reserva pendiente RVA-00000005 de Carlos Benítez, del 10/11/2026 a las 10:00, de 11 bolsas de CEM001 con Obra, y pedir la ventana otra vez.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el recuadro dice que &quot;Bolsa de cemento 25 kg&quot; posee 10 paquetes disponibles para fraccionar (2 en reserva). Paso 2: posee 12 paquetes disponibles para fraccionar, sin el paréntesis. Paso 3: posee 1 paquete disponible para fraccionar (11 en reserva), en singular.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1684 — El error de la cantidad con paquetes reservados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1684)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El error de la cantidad con paquetes reservados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el error al pedir fraccionar más de lo no reservado, en plural y en singular.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, formulario, plantilla y modelos de inventario, ventas y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 excepción 5a; D-138, D-942</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026. Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El cliente activo &quot;Benítez, Carlos&quot; y el gerente activo gerente@gama.com. CEM001 &quot;Bolsa de cemento 25 kg&quot; (empaquetado, por peso, fraccionable, 12 bolsas en stock, umbral mínimo 5) con su fraccionado CEM001F; el plazo &quot;Obra&quot; (10 %, del 01/11 al 30/11) sobre CEM001; y la reserva pendiente RVA-00000004 de Carlos Benítez del 10/11/2026 a las 09:00, de 2 bolsas de CEM001 con Obra. Para el paso 2, la reserva es de 11 bolsas.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Presionar Guardar con 11 paquetes.</td></tr><tr><td>2</td><td>En otra situación inicial, presionar Guardar con 2 paquetes.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: en la cantidad, &quot;La cantidad a fraccionar supera el stock disponible. (Hay 10 paquetes disponibles y 2 en reserva).&quot; Paso 2: &quot;La cantidad a fraccionar supera el stock disponible. (Hay 1 paquete disponible y 11 en reserva).&quot; En los dos no se pide la confirmación ni se fracciona nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1685 — Todos los paquetes reservados

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1685)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Todos los paquetes reservados</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si todos los paquetes están reservados, la ventana no se abra y lo avise.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (vista, plantilla y modelos de inventario, ventas y clientes), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; D-942</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026. Hay una sesión iniciada con el gerente.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El cliente activo &quot;Benítez, Carlos&quot; y el gerente activo gerente@gama.com. CEM001 &quot;Bolsa de cemento 25 kg&quot; (empaquetado, por peso, fraccionable, 12 bolsas en stock, umbral mínimo 5) con su fraccionado CEM001F; el plazo &quot;Obra&quot; (10 %, del 01/11 al 30/11) sobre CEM001; y la reserva pendiente RVA-00000004 de Carlos Benítez del 10/11/2026 a las 09:00, de 12 bolsas de CEM001 con Obra.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la ventana del fraccionamiento de CEM001.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No se muestra el formulario: el aviso dice &quot;No hay paquetes disponibles para fraccionar (12 en reserva).&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 29. Recorrido completo de los casos de uso (D-947)

#### CP-1698 — Recorrido completo del alta de un producto empaquetado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1698)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo del alta de un producto empaquetado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el alta de un producto empaquetado de principio a fin, por la pantalla: el formulario, la confirmación, el registro con el precio de venta calculado, el mensaje y el anuncio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-01; RF-01, RF-02, RF-06; D-09, D-104, D-105 a D-109, D-947</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con una empleada (rol Empleado, con los permisos iniciales). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente (IVA 21 % y ganancia 103 %: factor 2,24) y las clasificaciones activas: la marca Bahco, el modelo B640, la categoría Fijaciones y el tamaño 6x40 mm. No hay productos.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la pantalla del inventario, tocar &quot;Agregar producto&quot;.</td></tr><tr><td>2</td><td>Completar: código &quot;tor001&quot; (en minúsculas), nombre &quot;Caja de tornillos 6x40&quot;, Bahco, B640, Fijaciones, 6x40 mm, medición por unidades, no fraccionable, no expirable, contenido 100, stock 40, precio de compra 1000,00, umbral mínimo 10 y cantidad de reposición 20; tocar &quot;Agregar&quot;.</td></tr><tr><td>3</td><td>Tocar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se abre el formulario con los datos del producto y ofrece las clasificaciones activas. Paso 2: se pide la confirmación; todavía no se registra nada. Paso 3: queda registrado TOR001 (el código en mayúsculas, D-104) con los datos cargados, el precio de venta 2240,00 (1000,00 × 2,24) y el estado &quot;Stock ideal&quot;; la pantalla del inventario se recarga con el mensaje de éxito arriba de la lista y TOR001 en la lista; se anuncia &quot;Alta de producto&quot;, realizada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1699 — Recorrido completo del alta automática del producto fraccionado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1699)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo del alta automática del producto fraccionado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta de un empaquetado fraccionable, hecha por la pantalla, registre su producto fraccionado con los datos heredados, el precio calculado y el stock en cero.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-04; CU-01 paso 4; RF-01, RF-02, RF-06; D-03, D-12, D-947</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con una empleada (rol Empleado, con los permisos iniciales). Hay un oyente de prueba en el anuncio de operaciones.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente (IVA 21 % y ganancia 103 %: factor 2,24) y las clasificaciones activas: la marca Bahco, el modelo B640, la categoría Fijaciones y el tamaño 6x40 mm. No hay productos.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de alta por la pantalla el empaquetado CEM001 &quot;Bolsa de cemento 25 kg&quot;: Bahco, B640, Fijaciones, 6x40 mm, medición por peso, fraccionable con el código CEM001F, no expirable, contenido 25, stock 12, precio de compra 1000,00, umbral mínimo 5 y reposición 20; &quot;Agregar&quot; y &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Además de CEM001, queda registrado CEM001F &quot;Bolsa de cemento 25 kg - a granel&quot;, vinculado a CEM001, con la marca, el modelo, la categoría, el tamaño, la medición por peso y el &quot;no expirable&quot; del paquete; el precio de venta 89,60 el kg (2240,00 / 25); el stock en 0 y el estado &quot;Sin stock&quot;. Se anuncia una sola &quot;Alta de producto&quot;, realizada, que nombra a los dos productos, y el mensaje de éxito también los nombra; CEM001F aparece en la lista del inventario.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1700 — Recorrido completo del fraccionamiento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1700)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Recorrido completo del fraccionamiento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica el fraccionamiento de principio a fin, por la pantalla: la ventana con los datos del paquete, la confirmación, los stocks y los estados de los dos productos, el mensaje y el anuncio.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (recorrido completo del caso de uso: vistas, formularios, plantillas, modelos de inventario y ventas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25; RF-03, RF-04; D-69, D-70, D-138, D-941, D-942, D-947</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con una empleada (rol Empleado, con los permisos iniciales). Hay un oyente de prueba en el anuncio de operaciones. La reposición automática es la real.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen la fórmula vigente (IVA 21 % y ganancia 103 %: factor 2,24) y las clasificaciones activas: la marca Bahco, el modelo B640, la categoría Fijaciones y el tamaño 6x40 mm. Existe CEM001 &quot;Bolsa de cemento 25 kg&quot; (empaquetado, por peso, 25 kg por bolsa, fraccionable, no expirable, 12 bolsas en stock, umbral mínimo 5) con su fraccionado CEM001F (stock 0). No hay reservas.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>En la lista del inventario, tocar &quot;Fraccionar&quot; en CEM001.</td></tr><tr><td>2</td><td>Ingresar 2 y tocar &quot;Guardar&quot;.</td></tr><tr><td>3</td><td>Tocar &quot;Confirmar&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la ventana muestra que CEM001 posee 12 paquetes disponibles para fraccionar y que cada uno contiene 25 kg, y pide la cantidad. Paso 2: se pide la confirmación; los stocks no cambian. Paso 3: CEM001 queda con 10 bolsas y &quot;Stock ideal&quot;, y CEM001F con 50 kg y &quot;Stock ideal&quot;; la pantalla se recarga con el mensaje de éxito; se anuncia &quot;Fraccionamiento de producto&quot;, realizado; no se anuncia &quot;Reposición automática&quot; (10 no es menor que 5).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 30. Rendimiento de la modificación de la fórmula (D-1296)

#### CP-2263 — El recálculo de 1000 productos en menos de 2 minutos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2263)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El recálculo de 1000 productos en menos de 2 minutos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que modificar la fórmula con 1000 productos empaquetados y 200 fraccionados se complete en menos de 2 minutos, con todos los precios recalculados bien.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Rendimiento (integración: vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-12; CU-24; RF-06; D-1296; D-120, D-124, D-125</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión iniciada con la gerente (tiene el permiso de modificar la fórmula).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La fórmula vigente: IVA 21 % y ganancia 103 % (factor 2,24). 1000 productos empaquetados activos, de REN0001 a REN1000 (&quot;Caja de tornillos 6x40 n.º 1&quot; a &quot;n.º 1000&quot;), con contenido 100 y precio de compra 100,00 más su número (REN0001: 101,00; REN1000: 1100,00). Los 200 primeros (REN0001 a REN0200) son fraccionables y tienen su fraccionado. Además, 20 paquetes dados de baja (BAJ001 a BAJ020) y 20 activos con precio de compra 0 (CER001 a CER020). Todos con sus precios calculados con la fórmula vigente y su entrada de alta en el historial. Los datos se cargan antes de empezar a medir.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cambiar la ganancia a 110 % (IVA 21 %: factor 2,31), ingresar la contraseña y tocar &quot;Confirmar&quot;.</td></tr><tr><td>2</td><td>Medir el tiempo desde el envío de &quot;Confirmar&quot; hasta la respuesta, incluidos el log y la notificación.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: menos de 2 minutos. Además: cada uno de los 1000 paquetes tiene como precio de venta su precio de compra × 2,31, redondeado al centavo (REN0001: 233,31; REN1000: 2541,00); cada uno de los 200 fraccionados, el precio de venta de su paquete dividido por 100, redondeado al centavo (REN0001: 2,33); cada uno de los 1200 tiene una entrada nueva en su historial con el precio nuevo; los 40 omitidos no cambian y no suman entradas al historial; el log &quot;Modificación de fórmula de cálculo&quot; guarda &quot;productos recalculados&quot;: 1200; llegan la notificación y el mensaje de éxito.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 31. El rendimiento del alta (D-1297)

#### CP-2267 — El alta de un producto en menos de 5 segundos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2267)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El alta de un producto en menos de 5 segundos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, con la base cargada, el alta de un producto responda en menos de 5 segundos (RNF-12).</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Rendimiento (integración: vista, formulario, plantilla y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RNF-12; CU-01; D-1297 (en docs/general/pruebas/PRUEBAS_general.md)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El volumen de D-1297, cargado con las operaciones del sistema antes de medir: 1000 productos empaquetados (REN0001 a REN1000, &quot;Caja de tornillos 6x40 n.º 1&quot; a &quot;n.º 1000&quot;, precio de compra 100,00 más su número, stock 1000), 500 ventas en los dos meses terminados, 200 clientes, 100 proveedores (Distribuidora Pérez S.R.L., ventas@perez.com.ar, con un catálogo de los 1000 productos a 90,00), 1000 logs (el alta de cada producto) y 100 usuarios activos (la gerente Gabriela Gómez y 99 empleados), más la cuenta pendiente de María Gómez. Una sesión de la gerente. Los correos quedan en memoria; las tareas se ejecutan en el momento; los archivos van a una carpeta temporal.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">NUE001 &quot;Caja de tornillos 8x60&quot;: Bahco, Estándar, Fijaciones, 6x40 mm, por unidades, no fraccionable, no expirable, contenido 100, stock 40, precio de compra 1000,00, umbral mínimo 10 y cantidad de reposición 20.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Cargar los datos en &quot;Agregar producto&quot; y tocar &quot;Agregar&quot;: se pide la confirmación.</td></tr><tr><td>2</td><td>Tocar &quot;Confirmar&quot; y medir el tiempo hasta la respuesta, con lo que dispara (correos, anuncios y tareas).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 2: menos de 5 segundos. NUE001 queda registrado, con precio de venta 2240,00, y la pantalla se recarga.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

### 32. La ventana del fraccionamiento con paquetes en cobro (D-1314)

#### CP-2294 — La ventana del fraccionamiento con paquetes en cobro

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2294)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La ventana del fraccionamiento con paquetes en cobro</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el recuadro, el error de la cantidad y el aviso sin paquetes disponibles nombren aparte los paquetes de los cobros pendientes, con o sin reservas, en singular y en plural.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (pantalla, formulario y modelos de inventario y ventas), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-25 paso 2 y excepción 5a; D-942, D-1314</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Son las 10:00 del 10/11/2026. Hay una sesión iniciada con el gerente. El plazo del cobro es de 5 minutos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Los de CP-1683: CEM001 (12 bolsas en stock) con su fraccionado CEM001F, y la reserva pendiente RVA-00000004 de 2 bolsas de CEM001. Existe el cajero activo cajero1@gama.com.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear la orden de cajero1 de 1 bolsa de CEM001 y pedir la ventana del fraccionamiento de CEM001.</td></tr><tr><td>2</td><td>Pedir fraccionar 10 bolsas.</td></tr><tr><td>3</td><td>Crear otra orden de 2 bolsas y pedir la ventana otra vez.</td></tr><tr><td>4</td><td>Cancelar RVA-00000004, cancelar las dos órdenes, crear una orden de 1 bolsa y pedir la ventana.</td></tr><tr><td>5</td><td>Crear una orden de 11 bolsas y pedir la ventana.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el recuadro dice que &quot;Bolsa de cemento 25 kg&quot; posee 9 paquetes disponibles para fraccionar (2 en reserva y 1 en un cobro pendiente). Paso 2: en la cantidad, &quot;La cantidad a fraccionar supera el stock disponible. (Hay 9 paquetes disponibles, 2 en reserva y 1 en un cobro pendiente).&quot;; no se fracciona nada. Paso 3: posee 7 paquetes disponibles para fraccionar (2 en reserva y 3 en cobros pendientes). Paso 4: posee 11 paquetes disponibles para fraccionar (1 en un cobro pendiente). Paso 5: no se muestra el formulario: el aviso dice &quot;No hay paquetes disponibles para fraccionar (12 en cobros pendientes).&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2"></td></tr>
</table>

## 5. Trazabilidad

### 5.1 Casos en orden numérico

| CP | Título | Sección |
|---|---|---|
| CP-100 | Un expirable con stock: primero los lotes, después el descuento | 11 |
| CP-101 | Cuándo no se pide el descuento | 11 |
| CP-102 | Falla del módulo de descuentos después del alta | 11 |
| CP-111 | Integración: el alta de un expirable con stock, de punta a punta | 11 |
| CP-128 | Una operación realizada se anuncia | 1 |
| CP-129 | Los datos inválidos no se anuncian | 1 |
| CP-130 | Una falla inesperada se anuncia y se registra | 1 |
| CP-131 | Si falla quien escucha, la operación no se afecta | 1 |
| CP-134 | Sin sesión iniciada | 3 |
| CP-135 | La lista se ve sin permisos de alta ni de baja | 3 |
| CP-136 | Sin el permiso de la operación | 3 |
| CP-137 | Presentar las clasificaciones activas | 4 |
| CP-138 | La categoría principal se elige entre las activas | 4 |
| CP-139 | Alta válida | 4 |
| CP-140 | Alta con un nombre inválido | 4 |
| CP-141 | Alta de una subcategoría | 4 |
| CP-142 | Alta de una subcategoría inválida | 4 |
| CP-143 | Falla inesperada en el alta | 4 |
| CP-144 | Solicitar la baja pide confirmación | 5 |
| CP-145 | Solicitar la baja de una clasificación con productos activos | 5 |
| CP-146 | Solicitar la baja de una categoría con subcategorías activas | 5 |
| CP-147 | Confirmar la baja | 5 |
| CP-148 | Confirmar la baja cuando se asignó un producto mientras tanto | 5 |
| CP-149 | Baja de una clasificación inexistente o dada de baja | 5 |
| CP-150 | Falla inesperada en la baja | 5 |
| CP-151 | Si falla la notificación, la operación se mantiene | 6 |
| CP-152 | Sin sesión iniciada | 7 |
| CP-154 | Sin el permiso de ver el inventario | 7 |
| CP-155 | Botón del menú según el permiso | 7 |
| CP-156 | Lista completa de productos activos | 8 |
| CP-157 | Datos de cada producto | 8 |
| CP-158 | Paginación y total de resultados | 8 |
| CP-159 | Filtrar por tipo | 9 |
| CP-160 | Filtrar por categoría (incluye sus subcategorías) | 9 |
| CP-161 | Filtrar por subcategoría | 9 |
| CP-162 | Opciones de subcategoría en cascada | 9 |
| CP-163 | Filtrar por modelo | 9 |
| CP-164 | Filtrar por tamaño | 9 |
| CP-165 | Filtrar por marca | 9 |
| CP-166 | Filtrar por estado de stock | 9 |
| CP-167 | Buscar por nombre | 9 |
| CP-168 | Buscar por código | 9 |
| CP-169 | Los filtros se combinan | 9 |
| CP-170 | Total de resultados con filtros | 9 |
| CP-171 | Los filtros ofrecen solo opciones activas | 9 |
| CP-172 | Al filtrar se actualizan los desplegables y el contador | 9 |
| CP-173 | Las consultas no se anuncian | 9 |
| CP-174 | Una subcategoría que no corresponde se descarta | 9 |
| CP-175 | Una clasificación dada de baja no filtra | 9 |
| CP-177 | El alta o la baja de una clasificación avisa a la pantalla | 10 |
| CP-178 | Si la operación no se realiza, no avisa | 10 |
| CP-180 | La pantalla vuelve a filtrar cuando cambian las clasificaciones | 10 |
| CP-181 | Sin sesión iniciada | 11 |
| CP-183 | Botón de alta según el permiso | 11 |
| CP-184 | Sin el permiso de alta | 11 |
| CP-185 | El formulario ofrece las clasificaciones activas | 11 |
| CP-186 | "Agregar" pide confirmación sin registrar | 11 |
| CP-187 | "Cancelar" vuelve al formulario con los datos | 11 |
| CP-188 | "Confirmar" registra el producto | 11 |
| CP-189 | Confirmar un fraccionable registra los dos productos | 11 |
| CP-190 | Los datos opcionales pueden quedar vacíos | 11 |
| CP-191 | Los códigos se convierten a mayúsculas | 11 |
| CP-192 | Un dato inválido se informa en su campo | 11 |
| CP-193 | Largo del nombre | 11 |
| CP-194 | Código repetido | 11 |
| CP-195 | Código del fraccionado repetido | 11 |
| CP-196 | Al confirmar, los datos ya no son válidos | 11 |
| CP-197 | Falla inesperada al registrar | 11 |
| CP-198 | Sin sesión iniciada | 12 |
| CP-200 | Botón de modificar según el permiso | 12 |
| CP-201 | Sin el permiso de modificar | 12 |
| CP-202 | Formulario del empaquetado con sus datos actuales | 12 |
| CP-203 | Formulario del fraccionado con sus datos actuales | 12 |
| CP-204 | Producto inexistente o dado de baja | 12 |
| CP-205 | "Guardar" pide confirmación sin modificar | 12 |
| CP-206 | "Cancelar" vuelve al formulario con los cambios | 12 |
| CP-207 | "Confirmar" modifica el empaquetado | 12 |
| CP-208 | Modificar un empaquetado actualiza su fraccionado | 12 |
| CP-209 | "Confirmar" modifica el fraccionado | 12 |
| CP-211 | El precio de compra 0 es válido | 12 |
| CP-212 | Un dato inválido del empaquetado se informa en su campo | 12 |
| CP-213 | Un dato inválido del fraccionado se informa en su campo | 12 |
| CP-214 | Largo del nombre | 12 |
| CP-215 | Al confirmar, los datos ya no son válidos | 12 |
| CP-216 | Falla inesperada al modificar | 12 |
| CP-217 | Sin sesión iniciada | 13 |
| CP-218 | Botón del umbral según el permiso | 13 |
| CP-219 | Sin el permiso de modificar productos | 13 |
| CP-220 | Formulario con el umbral vigente | 13 |
| CP-221 | Producto inexistente, dado de baja o fraccionado | 13 |
| CP-222 | "Guardar" pide confirmación sin modificar | 13 |
| CP-223 | "Cancelar" vuelve al formulario con el valor | 13 |
| CP-224 | Confirmar sin quedar por debajo del umbral | 13 |
| CP-225 | Confirmar quedando por debajo: pregunta por la reposición | 13 |
| CP-226 | "Sí" inicia la reposición y recarga | 13 |
| CP-227 | Si falla el aviso a proveedores, el umbral se mantiene | 13 |
| CP-228 | Un umbral inválido se informa en su campo | 13 |
| CP-229 | El umbral 0 es válido | 13 |
| CP-230 | Al confirmar, un valor inválido | 13 |
| CP-231 | Falla inesperada al modificar el umbral | 13 |
| CP-232 | "Sí" inicia una consulta de reposición | 14 |
| CP-233 | Sin sesión iniciada | 15 |
| CP-235 | Botón de la fórmula según el permiso | 15 |
| CP-236 | Sin el permiso de modificar la fórmula | 15 |
| CP-237 | Formulario con los parámetros vigentes | 15 |
| CP-238 | "Guardar" muestra la nueva expresión y pide la contraseña | 15 |
| CP-239 | "Cancelar" vuelve al formulario con los parámetros | 15 |
| CP-240 | Confirmar con la contraseña correcta | 15 |
| CP-241 | Contraseña incorrecta: no se aplica y se vuelve a pedir | 15 |
| CP-242 | Sin límite de intentos | 15 |
| CP-243 | Un parámetro inválido se informa en su campo | 15 |
| CP-244 | Valores límite válidos | 15 |
| CP-245 | Al confirmar, un parámetro inválido | 15 |
| CP-246 | Un precio de venta superior al máximo | 15 |
| CP-247 | Falla inesperada al modificar la fórmula | 15 |
| CP-248 | Sin sesión iniciada | 16 |
| CP-250 | Botón de fraccionar según el permiso | 16 |
| CP-251 | Botón de fraccionar solo en los empaquetados fraccionables | 16 |
| CP-252 | Sin el permiso de fraccionar | 16 |
| CP-253 | Formulario con los datos del paquete | 16 |
| CP-254 | Producto inexistente o dado de baja | 16 |
| CP-255 | Producto no fraccionable | 16 |
| CP-256 | Sin paquetes disponibles | 16 |
| CP-257 | "Guardar" pide confirmación sin fraccionar | 16 |
| CP-258 | Advertencia si queda por debajo del umbral | 16 |
| CP-259 | "Cancelar" vuelve al formulario con la cantidad | 16 |
| CP-260 | Confirmar fracciona | 16 |
| CP-261 | Confirmar un producto por peso | 16 |
| CP-262 | Confirmar por debajo del umbral inicia la reposición | 16 |
| CP-263 | Una cantidad inválida se informa en su campo | 16 |
| CP-264 | Una cantidad mayor al stock informa los paquetes disponibles | 16 |
| CP-265 | Fraccionar todo el stock | 16 |
| CP-266 | Al confirmar, una cantidad inválida | 16 |
| CP-267 | Falla inesperada al fraccionar | 16 |
| CP-268 | La propuesta de lotes abre la carga de lotes | 17 |
| CP-269 | Sin sesión iniciada | 18 |
| CP-271 | Botón de baja según el permiso | 18 |
| CP-272 | Sin el permiso de dar de baja | 18 |
| CP-273 | Producto inexistente o ya dado de baja | 18 |
| CP-274 | Un fraccionado no se da de baja sin su paquete | 18 |
| CP-275 | Pedir la baja muestra la confirmación | 18 |
| CP-276 | Confirmación sin fraccionado ni descuentos | 18 |
| CP-277 | Lo que impide la baja se informa al pedirla | 18 |
| CP-278 | Confirmar da de baja | 18 |
| CP-279 | Lo que impide la baja se informa al confirmarla | 18 |
| CP-280 | Falla inesperada al dar de baja | 18 |
| CP-281 | Baja con los módulos reales | 19 |
| CP-490 | Si el fraccionado tiene descuento se pide la carga de lotes | 17 |
| CP-491 | Cuándo no se abre la carga de lotes | 17 |
| CP-492 | Falla de descuentos al pedir la carga | 17 |
| CP-494 | Un lote del paquete que se descuenta entero | 17 |
| CP-551 | Sin sesión se pide iniciar sesión | 21 |
| CP-553 | Muestra las entradas de la más reciente a la más vieja | 21 |
| CP-554 | Un fraccionado no tiene compra, umbral ni reposición | 21 |
| CP-555 | Es de solo lectura y no controla más que la sesión | 21 |
| CP-556 | Producto inexistente | 21 |
| CP-557 | Las entradas se muestran de a diez | 21 |
| CP-737 | La pantalla de inventario muestra el stock con las órdenes pendientes | 22 |
| CP-817 | &quot;Cancelar&quot; del alta valida los datos | 23 |
| CP-818 | &quot;Cancelar&quot; de la modificación valida los datos | 23 |
| CP-819 | &quot;Cancelar&quot; del umbral valida el valor | 23 |
| CP-820 | &quot;Cancelar&quot; del fraccionado valida la cantidad | 23 |
| CP-821 | &quot;Cancelar&quot; de la fórmula valida los parámetros | 23 |
| CP-822 | La confirmación del alta lleva los datos validados | 23 |
| CP-823 | La confirmación de las modificaciones lleva los datos validados | 23 |
| CP-824 | Filtros con datos alterados | 23 |
| CP-1029 | Al confirmar la modificación, el producto se dio de baja | 24 |
| CP-1030 | Al confirmar el umbral, el producto se dio de baja | 24 |
| CP-1304 | El alta con números fuera de rango | 25 |
| CP-1305 | La modificación con números fuera de rango | 25 |
| CP-1306 | El umbral fuera de rango | 25 |
| CP-1307 | La ganancia fuera de rango | 25 |
| CP-449 | Sin sesión se pide iniciar sesión | 26 |
| CP-450 | Sin los permisos de ver los lotes | 26 |
| CP-451 | Botón &quot;Modificar lotes&quot; según el permiso | 26 |
| CP-452 | Sin el permiso de cargar lotes | 26 |
| CP-453 | Producto que no admite los lotes | 26 |
| CP-455 | La ventana muestra el producto y sus lotes | 26 |
| CP-456 | Producto sin lotes cargados | 26 |
| CP-457 | La ventana de modificación empieza con los lotes guardados | 26 |
| CP-458 | &quot;+&quot; agrega el lote a la lista | 26 |
| CP-459 | Un lote con una fecha que ya está se suma | 26 |
| CP-460 | &quot;-&quot; saca el lote de la lista | 26 |
| CP-461 | Un lote inválido se informa en su campo | 26 |
| CP-462 | Valores límite válidos | 26 |
| CP-463 | &quot;Confirmar&quot; guarda los lotes | 26 |
| CP-464 | &quot;Confirmar&quot; con una lista que no se puede guardar | 26 |
| CP-465 | Falla inesperada al guardar | 26 |
| CP-466 | Sin la lista de la ventana | 26 |
| CP-472 | La fecha se elige en un calendario | 26 |
| CP-476 | El pedido de la carga de lotes | 26 |
| CP-477 | La ventana automática no se puede cerrar | 26 |
| CP-478 | La ventana sigue siendo automática | 26 |
| CP-479 | Acceso a la carga automática | 26 |
| CP-480 | Confirmar la carga automática | 26 |
| CP-483 | El pedido de la carga con la propuesta | 26 |
| CP-484 | La ventana de la propuesta | 26 |
| CP-485 | &quot;Aceptar&quot; una propuesta que carga todo | 26 |
| CP-486 | &quot;Aceptar&quot; una propuesta que no carga todo | 26 |
| CP-487 | &quot;Cargar a mano&quot; | 26 |
| CP-488 | Acceso a la propuesta | 26 |
| CP-489 | Falla inesperada al aceptar | 26 |
| CP-1326 | Ver los lotes con el permiso de inventario o de descuentos | 26 |
| CP-1327 | El precio con descuento, solo con un descuento vigente | 26 |
| CP-1329 | El aviso de unidades por cargar en inventario | 26 |
| CP-1330 | Fraccionar sin descuentos abre la propuesta | 26 |
| CP-1331 | Lo que sigue a la carga | 26 |
| CP-1333 | Sin el permiso de cargar lotes, directo al descuento | 11 |
| CP-1334 | Sin la ventana del descuento, los lotes y después la recarga | 11 |
| CP-1335 | Falla el pedido de la carga en el alta | 11 |
| CP-1336 | Un expirable sin stock va directo al descuento | 11 |
| CP-1631 | Al confirmar, el modelo rechaza la cantidad | 27 |
| CP-1634 | Al registrar, el modelo rechaza el código | 27 |
| CP-1635 | El precio de venta superaría el máximo | 27 |
| CP-1683 | El recuadro con los paquetes reservados | 28 |
| CP-1684 | El error de la cantidad con paquetes reservados | 28 |
| CP-1685 | Todos los paquetes reservados | 28 |
| CP-1698 | Recorrido completo del alta de un producto empaquetado | 29 |
| CP-1699 | Recorrido completo del alta automática del producto fraccionado | 29 |
| CP-1700 | Recorrido completo del fraccionamiento | 29 |
| CP-2263 | El recálculo de 1000 productos en menos de 2 minutos | 30 |
| CP-2267 | El alta de un producto en menos de 5 segundos | 31 |
| CP-2294 | La ventana del fraccionamiento con paquetes en cobro | 32 |

### 5.2 Sección → casos

| Sección | CP |
|---|---|
| 1. Anuncio de las operaciones del sistema (apps/comun/operaciones.py) | CP-128, CP-129, CP-130, CP-131 |
| 2. Permisos (apps/usuarios/servicios.py, DEP-08) | — (los cubren CP-1126 y CP-1127, en PRUEBAS_usuarios_modelos.md) |
| 3. Acceso a las pantallas de clasificaciones | CP-134, CP-135, CP-136 |
| 4. Alta de clasificaciones (CU-07, CU-09, CU-11, CU-13) | CP-137, CP-138, CP-139, CP-140, CP-141, CP-142, CP-143 |
| 5. Baja de clasificaciones (CU-08, CU-10, CU-12, CU-14) | CP-144, CP-145, CP-146, CP-147, CP-148, CP-149, CP-150 |
| 6. Notificaciones | CP-151 |
| 7. Acceso a la pantalla del inventario | CP-152, CP-154, CP-155 |
| 8. Lista del inventario | CP-156, CP-157, CP-158 |
| 9. Filtros y búsqueda del inventario | CP-159, CP-160, CP-161, CP-162, CP-163, CP-164, CP-165, CP-166, CP-167, CP-168, CP-169, CP-170, CP-171, CP-172, CP-174, CP-175, CP-173 |
| 10. Los filtros se actualizan sin recargar | CP-177, CP-178, CP-172, CP-180 |
| 11. Alta de producto empaquetado | CP-181, CP-183, CP-184, CP-185, CP-186, CP-187, CP-188, CP-189, CP-190, CP-191, CP-192, CP-193, CP-194, CP-195, CP-196, CP-197 |
| 11.1 Lotes y descuento por expiración en el alta | CP-100, CP-101, CP-102, CP-111, CP-1333, CP-1334, CP-1335, CP-1336 |
| 12. Modificación de productos | CP-198, CP-200, CP-201, CP-202, CP-203, CP-204, CP-205, CP-206, CP-207, CP-208, CP-209, CP-211, CP-212, CP-213, CP-214, CP-215, CP-216 |
| 13. Modificación del umbral mínimo | CP-217, CP-218, CP-219, CP-220, CP-221, CP-222, CP-223, CP-224, CP-225, CP-226, CP-227, CP-228, CP-229, CP-230, CP-231 |
| 14. Integración con proveedores (omitida hasta implementarlo) | CP-232 |
| 15. Modificación de la fórmula de cálculo | CP-233, CP-235, CP-236, CP-237, CP-238, CP-239, CP-240, CP-241, CP-242, CP-243, CP-244, CP-245, CP-246, CP-247 |
| 16. Fraccionamiento de productos | CP-248, CP-250, CP-251, CP-252, CP-253, CP-254, CP-255, CP-256, CP-257, CP-258, CP-259, CP-260, CP-261, CP-262, CP-263, CP-264, CP-265, CP-266, CP-267 |
| 17. Lotes al fraccionar | CP-490, CP-491, CP-492, CP-268, CP-494 |
| 18. Baja de productos | CP-269, CP-271, CP-272, CP-273, CP-274, CP-275, CP-276, CP-277, CP-278, CP-279, CP-280 |
| 19. Integración de la baja con los demás módulos (omitida hasta implementarlos) | CP-281 |
| 21. Historial de un producto | CP-551, CP-553, CP-554, CP-555, CP-556, CP-557 |
| 22. Stock de las órdenes de Mercado Pago vencidas | CP-737 |
| 23. Datos enviados controlados con formularios | CP-817, CP-818, CP-819, CP-820, CP-821, CP-822, CP-823, CP-824 |
| 24. Modificaciones de un producto dado de baja mientras tanto | CP-1029, CP-1030 |
| 25. Los números fuera de rango | CP-1304, CP-1305, CP-1306, CP-1307 |
| 26. Los lotes del producto | CP-449, CP-450, CP-451, CP-452, CP-453, CP-455, CP-456, CP-457, CP-458, CP-459, CP-460, CP-461, CP-462, CP-463, CP-464, CP-465, CP-466, CP-472, CP-476, CP-477, CP-478, CP-479, CP-480, CP-483, CP-484, CP-485, CP-486, CP-487, CP-488, CP-489, CP-1326, CP-1327, CP-1329, CP-1330, CP-1331 |
| 27. Caja blanca de las operaciones | CP-1631, CP-1634, CP-1635 |
| 28. Fraccionar con paquetes reservados | CP-1683, CP-1684, CP-1685 |
| 29. Recorrido completo de los casos de uso | CP-1698, CP-1699, CP-1700 |
| 30. Rendimiento de la modificación de la fórmula | CP-2263 |
| 31. El rendimiento del alta | CP-2267 |
| 32. La ventana del fraccionamiento con paquetes en cobro | CP-2294 |

### 5.3 Elemento de la documentación → casos

| Elemento | CP |
|---|---|
| CU-01 | CP-100, CP-101, CP-181, CP-185, CP-186, CP-187, CP-188, CP-189, CP-190, CP-191, CP-192, CP-193, CP-194, CP-195, CP-196, CP-817, CP-822, CP-1304, CP-1634, CP-1635, CP-1698 |
| CU-02 | CP-198, CP-202, CP-204, CP-205, CP-206, CP-207, CP-208, CP-211, CP-212, CP-214, CP-215, CP-818, CP-823, CP-1029, CP-1305 |
| CU-03 | CP-269, CP-275, CP-276, CP-277, CP-278, CP-279, CP-281 |
| CU-04 | CP-100, CP-189, CP-1699 |
| CU-05 | CP-198, CP-203, CP-205, CP-209, CP-213, CP-214, CP-818, CP-823, CP-1029 |
| CU-06 | CP-274, CP-278, CP-281 |
| CU-07 | CP-134, CP-135, CP-136, CP-137, CP-138, CP-139, CP-140, CP-141, CP-142, CP-177, CP-178, CP-1307 |
| CU-08 | CP-134, CP-135, CP-136, CP-137, CP-138, CP-144, CP-145, CP-146, CP-147, CP-162, CP-171, CP-177, CP-178 |
| CU-09 | CP-129, CP-134, CP-135, CP-136, CP-137, CP-139, CP-140, CP-177, CP-178 |
| CU-10 | CP-134, CP-135, CP-136, CP-144, CP-145, CP-147, CP-148, CP-177, CP-178 |
| CU-11 | CP-134, CP-135, CP-136, CP-137, CP-139, CP-140, CP-177, CP-178 |
| CU-12 | CP-134, CP-135, CP-136, CP-144, CP-145, CP-147, CP-177, CP-178 |
| CU-13 | CP-134, CP-135, CP-136, CP-137, CP-139, CP-140, CP-177, CP-178 |
| CU-14 | CP-134, CP-135, CP-136, CP-144, CP-145, CP-147, CP-177, CP-178 |
| CU-15 | CP-152, CP-159, CP-169, CP-170, CP-172, CP-180, CP-824 |
| CU-16 | CP-152, CP-160, CP-161, CP-162, CP-169, CP-170, CP-171, CP-172, CP-174, CP-175, CP-180, CP-824 |
| CU-17 | CP-152, CP-163, CP-169, CP-170, CP-171, CP-172, CP-175, CP-180, CP-824 |
| CU-18 | CP-152, CP-164, CP-169, CP-170, CP-171, CP-172, CP-175, CP-180, CP-824 |
| CU-19 | CP-152, CP-165, CP-169, CP-170, CP-171, CP-172, CP-175, CP-180, CP-737, CP-824 |
| CU-20 | CP-152, CP-166, CP-169, CP-170, CP-171, CP-172, CP-180, CP-824 |
| CU-21 | CP-152, CP-167, CP-169, CP-170, CP-172, CP-180, CP-824 |
| CU-22 | CP-152, CP-168, CP-169, CP-170, CP-172, CP-180, CP-824 |
| CU-23 | CP-240, CP-246 |
| CU-24 | CP-233, CP-236, CP-237, CP-238, CP-239, CP-240, CP-241, CP-242, CP-243, CP-244, CP-245, CP-821, CP-2263 |
| CU-25 | CP-248, CP-253, CP-256, CP-257, CP-258, CP-259, CP-260, CP-261, CP-262, CP-263, CP-264, CP-265, CP-266, CP-268, CP-490, CP-491, CP-492, CP-494, CP-820, CP-1330, CP-1631, CP-1683, CP-1684, CP-1685, CP-1700 |
| CU-26 | CP-217, CP-220, CP-221, CP-222, CP-223, CP-224, CP-225, CP-226, CP-228, CP-229, CP-230, CP-232, CP-819, CP-823, CP-1030, CP-1306 |
| CU-35 | CP-232 |
| CU-90 | CP-100, CP-101, CP-102, CP-111, CP-1333, CP-1334 |
| CU-91 | CP-100, CP-111, CP-268, CP-449, CP-451, CP-452, CP-457, CP-458, CP-459, CP-460, CP-461, CP-462, CP-463, CP-464, CP-472, CP-476, CP-477, CP-478, CP-479, CP-480, CP-483, CP-484, CP-485, CP-486, CP-487, CP-488, CP-490, CP-494, CP-1330, CP-1334, CP-1336 |
| CU-93 | CP-281 |
| CU-97 | CP-449, CP-450, CP-455, CP-456, CP-1326, CP-1327 |
| CU-119 | CP-102 |
| CU-120 | CP-551, CP-553, CP-554, CP-555, CP-556, CP-557 |
| CU-121 | CP-553, CP-554 |
| CO-01 | CP-181, CP-185 |
| CO-02 | CP-181, CP-188, CP-189, CP-190, CP-192 |
| CO-03 | CP-198, CP-202, CP-204 |
| CO-04 | CP-207, CP-208, CP-212 |
| CO-05 | CP-269, CP-273, CP-275, CP-277 |
| CO-06 | CP-277, CP-278, CP-279 |
| CO-07 | CP-198, CP-203 |
| CO-08 | CP-209, CP-213 |
| CO-09 | CP-137 |
| CO-10 | CP-138, CP-139, CP-141, CP-142 |
| CO-11 | CP-144, CP-145, CP-146, CP-149 |
| CO-12 | CP-147 |
| CO-13 | CP-137 |
| CO-14 | CP-139 |
| CO-15 | CP-144, CP-145, CP-148 |
| CO-16 | CP-147, CP-148 |
| CO-17 | CP-137 |
| CO-18 | CP-139 |
| CO-19 | CP-144, CP-145 |
| CO-20 | CP-147 |
| CO-21 | CP-137 |
| CO-22 | CP-139 |
| CO-23 | CP-144, CP-145 |
| CO-24 | CP-147 |
| CO-25 | CP-233, CP-237 |
| CO-26 | CP-238, CP-243, CP-245 |
| CO-27 | CP-240, CP-241 |
| CO-28 | CP-248, CP-253, CP-254, CP-255 |
| CO-29 | CP-256, CP-260, CP-261, CP-263, CP-264, CP-265, CP-266, CP-268, CP-1631 |
| CO-30 | CP-217, CP-220, CP-221 |
| CO-31 | CP-224, CP-228, CP-230 |
| CO-103 | CP-453, CP-457 |
| CO-104 | CP-458, CP-461 |
| CO-105 | CP-460 |
| CO-106 | CP-463, CP-480, CP-485 |
| CO-110 | CP-453, CP-455, CP-456 |
| RF-03 | CP-157, CP-166, CP-226, CP-262 |
| RF-05 | CP-152, CP-156, CP-157, CP-158, CP-159, CP-169, CP-824 |
| RF-06 | CP-188, CP-207, CP-240, CP-246, CP-1635, CP-2263 |
| RF-20 | CP-134, CP-135, CP-136, CP-154, CP-155, CP-183, CP-184, CP-200, CP-201, CP-218, CP-219, CP-235, CP-236, CP-250, CP-252, CP-271, CP-272, CP-450, CP-451, CP-452, CP-479, CP-488, CP-1326 |
| RF-21 | CP-136, CP-450, CP-451, CP-452, CP-479, CP-488 |
| RNF-04 | CP-455 |
| RNF-05 | CP-464, CP-476, CP-477, CP-478, CP-484, CP-486, CP-487, CP-1329, CP-1333 |
| RNF-07 | CP-464, CP-1329 |
| RNF-10 | CP-128, CP-129, CP-130, CP-131, CP-139, CP-143, CP-147, CP-150, CP-151, CP-173, CP-188, CP-197, CP-207, CP-209, CP-216, CP-224, CP-231, CP-240, CP-247, CP-260, CP-267, CP-278, CP-280, CP-463, CP-465, CP-480, CP-485, CP-489, CP-1335 |
| RNF-12 | CP-2263, CP-2267 |
| MR | CP-140, CP-553 |
| DSS | CP-137, CP-144, CP-238, CP-275, CP-457 |
| DSD | CP-139, CP-140, CP-141, CP-142, CP-145, CP-147, CP-149, CP-185, CP-192, CP-202, CP-204, CP-212, CP-221, CP-224, CP-228, CP-237, CP-238, CP-240, CP-241, CP-243, CP-253, CP-254, CP-255, CP-260, CP-263, CP-264, CP-268, CP-273, CP-275, CP-277, CP-278, CP-455, CP-457, CP-458, CP-460, CP-461, CP-463 |
| D-01 | CP-190 |
| D-11 | CP-224, CP-258 |
| D-14 | CP-145 |
| D-16 | CP-140 |
| D-17 | CP-146 |
| D-35 | CP-190 |
| D-37 | CP-140, CP-142 |
| D-41 | CP-225 |
| D-44 | CP-280 |
| D-45 | CP-240, CP-241 |
| D-48 | CP-143, CP-148, CP-150, CP-216, CP-231, CP-247, CP-267, CP-280 |
| D-49 | CP-149, CP-273 |
| D-50 | CP-274 |
| D-51 | CP-277 |
| D-52 | CP-111, CP-232, CP-268, CP-281 |
| D-57 | CP-192 |
| D-58 | CP-193, CP-214 |
| D-59 | CP-192, CP-212, CP-1304, CP-1305, CP-1635 |
| D-61 | CP-212, CP-213 |
| D-62 | CP-211 |
| D-64 | CP-225 |
| D-65 | CP-246 |
| D-69 | CP-260 |
| D-70 | CP-226, CP-227, CP-258, CP-262 |
| D-72 | CP-268, CP-484, CP-490, CP-494 |
| D-73 | CP-484, CP-487 |
| D-75 | CP-254 |
| D-76 | CP-100 |
| D-78 | CP-253 |
| D-79 | CP-128, CP-129, CP-130, CP-131, CP-139, CP-140, CP-143, CP-147, CP-150, CP-151, CP-197, CP-216, CP-231, CP-247, CP-267, CP-280 |
| D-80 | CP-136 |
| D-81 | CP-144, CP-149 |
| D-82 | CP-138, CP-142 |
| D-83 | CP-140, CP-142 |
| D-85 | CP-135, CP-136 |
| D-86 | CP-144 |
| D-87 | CP-149 |
| D-88 | CP-143, CP-150 |
| D-89 | CP-140, CP-142 |
| D-90 | CP-154, CP-155 |
| D-91 | CP-173 |
| D-92 | CP-156, CP-157 |
| D-93 | CP-158, CP-170 |
| D-95 | CP-167, CP-168, CP-824 |
| D-96 | CP-160, CP-161, CP-162, CP-171, CP-172, CP-174, CP-824 |
| D-97 | CP-162, CP-165, CP-171, CP-172, CP-175, CP-185, CP-202 |
| D-98 | CP-159, CP-163, CP-164, CP-165, CP-166, CP-824 |
| D-101 | CP-174, CP-175, CP-824 |
| D-102 | CP-172 |
| D-103 | CP-172, CP-177, CP-178, CP-180 |
| D-104 | CP-191 |
| D-105 | CP-183, CP-184 |
| D-106 | CP-186, CP-187, CP-817, CP-822 |
| D-107 | CP-101, CP-188, CP-189, CP-197 |
| D-108 | CP-188, CP-189, CP-197 |
| D-109 | CP-191 |
| D-110 | CP-200, CP-201 |
| D-111 | CP-205, CP-206, CP-818, CP-823 |
| D-112 | CP-204, CP-207, CP-209, CP-215, CP-216 |
| D-113 | CP-202, CP-203, CP-214 |
| D-114 | CP-207, CP-208, CP-209 |
| D-115 | CP-222, CP-223, CP-819, CP-823 |
| D-116 | CP-218, CP-219 |
| D-117 | CP-221, CP-225, CP-226 |
| D-118 | CP-224, CP-227, CP-231 |
| D-119 | CP-224, CP-228 |
| D-120 | CP-238, CP-239, CP-821 |
| D-121 | CP-235, CP-236 |
| D-122 | CP-241, CP-242 |
| D-123 | CP-246 |
| D-124 | CP-240, CP-247 |
| D-125 | CP-240, CP-247 |
| D-126 | CP-243, CP-245 |
| D-127 | CP-235, CP-237 |
| D-129 | CP-257, CP-258, CP-259, CP-820 |
| D-131 | CP-250, CP-251 |
| D-132 | CP-250, CP-252 |
| D-133 | CP-254, CP-255 |
| D-134 | CP-256 |
| D-135 | CP-260, CP-267 |
| D-136 | CP-260, CP-261, CP-267 |
| D-137 | CP-268 |
| D-138 | CP-253, CP-263, CP-264, CP-1683, CP-1684 |
| D-139 | CP-275, CP-276, CP-277 |
| D-140 | CP-271, CP-272 |
| D-141 | CP-275, CP-276 |
| D-142 | CP-273, CP-274 |
| D-143 | CP-277 |
| D-144 | CP-279 |
| D-145 | CP-278, CP-280 |
| D-146 | CP-278, CP-280 |
| D-155 | CP-463 |
| D-157 | CP-461, CP-462 |
| D-159 | CP-457, CP-458, CP-460 |
| D-160 | CP-458, CP-460, CP-463, CP-464 |
| D-166 | CP-455, CP-1327 |
| D-179 | CP-202, CP-203, CP-207, CP-209 |
| D-216 | CP-100, CP-101, CP-102, CP-111 |
| D-217 | CP-101, CP-102, CP-492, CP-1335 |
| D-223 | CP-111, CP-1331 |
| D-234 | CP-476 |
| D-235 | CP-461, CP-462, CP-464, CP-472 |
| D-236 | CP-1329 |
| D-237 | CP-451, CP-455 |
| D-238 | CP-457, CP-458, CP-459, CP-460, CP-485 |
| D-239 | CP-461, CP-462 |
| D-240 | CP-463, CP-464, CP-465, CP-480, CP-485, CP-489 |
| D-241 | CP-451, CP-452 |
| D-244 | CP-457, CP-458, CP-459, CP-460, CP-466, CP-478, CP-488 |
| D-246 | CP-479, CP-488 |
| D-248 | CP-461, CP-472 |
| D-250 | CP-477, CP-478, CP-479, CP-480, CP-486 |
| D-252 | CP-480, CP-1331 |
| D-253 | CP-491 |
| D-256 | CP-483 |
| D-257 | CP-268, CP-484, CP-488 |
| D-258 | CP-268, CP-485, CP-486, CP-487, CP-489, CP-494 |
| D-259 | CP-268, CP-490, CP-491, CP-492, CP-494 |
| D-260 | CP-494 |
| D-282 | CP-553, CP-554 |
| D-290 | CP-553, CP-554, CP-557 |
| D-291 | CP-553, CP-555, CP-556 |
| D-292 | CP-557 |
| D-371 | CP-737 |
| D-374 | CP-737 |
| D-417 | CP-486 |
| D-418 | CP-817, CP-818, CP-819, CP-820, CP-821, CP-822, CP-823, CP-824 |
| D-419 | CP-159, CP-165, CP-166, CP-167, CP-168, CP-169, CP-174, CP-175, CP-824 |
| D-420 | CP-822, CP-823 |
| D-421 | CP-187, CP-206, CP-223, CP-239, CP-259, CP-817, CP-818, CP-819, CP-820, CP-821 |
| D-531 | CP-1029, CP-1030 |
| D-535 | CP-1029, CP-1030 |
| D-577 | CP-555 |
| D-699 | CP-1304, CP-1305, CP-1306, CP-1307 |
| D-716 | CP-490, CP-491, CP-492, CP-1330 |
| D-729 | CP-449, CP-451, CP-452, CP-455, CP-457, CP-458, CP-459, CP-460, CP-461, CP-462, CP-463, CP-464, CP-465, CP-466, CP-472, CP-477, CP-478, CP-480, CP-484, CP-485, CP-486, CP-487, CP-489 |
| D-730 | CP-453, CP-479, CP-488 |
| D-731 | CP-449, CP-451, CP-452, CP-455, CP-456, CP-457, CP-458, CP-459, CP-460, CP-461, CP-462, CP-463, CP-464, CP-465, CP-466, CP-472, CP-477, CP-478, CP-480, CP-484, CP-485, CP-486, CP-487, CP-489, CP-1327 |
| D-732 | CP-450, CP-479, CP-488, CP-1326 |
| D-734 | CP-100, CP-476, CP-483, CP-1330, CP-1331 |
| D-735 | CP-1329, CP-1333 |
| D-740 | CP-100, CP-101, CP-102, CP-111, CP-1333, CP-1334, CP-1335, CP-1336 |
| D-741 | CP-1335 |
| D-909 | CP-172 |
| D-910 | CP-1631, CP-1634, CP-1635; CP-1632 (en PRUEBAS_inventario_modelos.md) |
| D-911 | CP-1632 (en PRUEBAS_inventario_modelos.md) |
| D-942 | CP-1683, CP-1684, CP-1685 |
| D-947 | CP-1698, CP-1699, CP-1700 |
| D-1296 | CP-2263 |
| D-1297 (en docs/general/pruebas/PRUEBAS_general.md) | CP-2267 |
| D-1301 (en PRUEBAS_ventas_modelos.md) | CP-737 |
| D-1314 | CP-2294 |

D-289 (el botón del historial) no está en la tabla: su único caso, CP-552, se quitó en la limpieza porque solo controlaba la posición del botón, que es estética (D-909).

---

## 6. Cambios a realizar en la documentación del TF

| Documento | Cambio | Decisión |
|---|---|---|
| CO-11, CO-15, CO-19, CO-23 y sus DSS y DSD | `solicitarBajaCategoria(nombre)` (y las de marca, modelo y tamaño) pasan a recibir el id: el nombre no identifica a una subcategoría. | D-81 |
| DSD CO-11 | `obtenerCategoria(nombre)` → por id. | D-81 |
| DSD CO-11 | Agregar la verificación de subcategorías activas, que CU-08 y CO-11 exigen y el DSD no muestra. | D-17 |
| CU-07 a CU-14 ("notifica la operación") | Aclarar que se notifica al usuario que la realizó si se hizo o no con éxito (RNF-10), y que el gerente la recibe además en "Auditoría". | D-79 |
| CU-07 a CU-14 (precondición) | "con el rol de Gerente o Empleado" → "con un rol que tenga el permiso de la operación" (RF-20, RF-21). | D-80 |
| CU-02, CU-05, CO-04, CO-08 y sus DSS y DSD | Quitar la cantidad en stock de los datos que se modifican. | D-179 |
| CU-01 | Postcondición y excepciones | Si el producto es expirable, una vez registrado, y si tiene stock, se inicia la carga obligatoria de sus lotes (CU-91); después se solicita el alta de su descuento por expiración (CU-90), primero del empaquetado y después de su fraccionado. Si esa solicitud falla, o el usuario la cancela, el producto queda registrado sin descuento; si falla el pedido de la carga, queda con sus unidades por cargar. | D-216, D-217, D-740, D-741 |
| CU-25 | Postcondición | Si el fraccionado tiene descuento por expiración, al terminar se inicia la carga de sus lotes (CU-91), con la propuesta generada a partir de los lotes del paquete, si la hay. | D-259 |
