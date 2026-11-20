# Dependencias externas en las pruebas de Inventario

| | |
|---|---|
| **Fecha** | 09/10/2026 |
| **Módulo** | Gestión de inventario (modelos) |
| **Documento de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) |
| **Estado** | Contratos y criterios aprobados; pruebas propuestas en el documento de pruebas (CP-88 a CP-112). Actualizado el 19/10/2026 con el paso 2 del plan de descuentos: DEP-04, DEP-07c, DEP-07d y DEP-10 tienen sus pruebas unitarias en [PRUEBAS_descuentos_modelos.md](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md) (CP-338 a CP-350) y se activan CP-109, CP-124 y CP-127 (D-169 a D-178) |

---

## 1. Enfoque

Algunas reglas de inventario dependen de módulos que todavía no están implementados. Para probarlas ya:

1. **Punto de contacto.** Cada dependencia es una función en `servicios.py` del **módulo al que pertenece**, con nombre, datos que recibe y lo que devuelve (su *contrato*). Por ahora solo lanza `NotImplementedError` (D-39).
2. **Esqueleto de app.** Si el módulo no existe, se crea la app de Django con solo ese `servicios.py` y se agrega a las apps instaladas. `ventas`: solo se agrega el archivo, sin activar la app. `descuentos`: las funciones se agregan a su `servicios.py`, separadas de lo anterior con un comentario (D-39).
3. **Simulador en la prueba.** Inventario importa la función y la prueba la reemplaza **donde se usa** (`apps.inventario.models.<función>`) por un simulador con la respuesta que necesita esa situación. Cada CP declara solo los simuladores que su situación requiere (D-40).
4. **Solo fronteras.** Se simula únicamente lo que pertenece a otro módulo; nunca piezas internas de inventario (D-43).

---

## 2. Decisiones del autor

| ID | Decisión |
|---|---|
| D-39 | Puntos de contacto en el `servicios.py` del módulo futuro; esqueletos de app donde no existan; `ventas` solo con el archivo; `descuentos` con las funciones separadas por un comentario. |
| D-40 | Cada CP declara sus simuladores con la respuesta que corresponde a su situación (por ejemplo, "tiene un pedido pendiente" para probar el rechazo; "no tiene nada pendiente" para probar la baja correcta). |
| D-41 | CU-25 (fraccionar): si el stock del paquete queda por debajo del umbral, la reposición se inicia **automáticamente**. CU-26 (modificar umbral): se le **pregunta** al usuario; esa pregunta es de la pantalla. |
| D-42 | Notificaciones (CU-116, CU-117) y auditoría (RNF-01) no se llaman ni se prueban desde inventario: se implementarán con sus módulos. |
| D-43 | Los simuladores se usan solo en las fronteras con otros módulos o servicios externos. |
| D-44 | Si un módulo consultado falla durante una baja, la baja no se realiza y no queda nada modificado. |
| D-45 | La contraseña del gerente (CO-27) la verifica `:Sistema` con el módulo de usuarios. `FormulaCalculo.modificar(iva, ganancia)` no cambia. Se prueba con la vista de la fórmula. |
| D-46 | CP-13 y CP-36 verifican solo el resultado (precio de venta 0), sin simular `FormulaCalculo.aplicar`. |
| D-47 | CU-02: si el usuario baja el stock por debajo del umbral al modificar el producto, por ahora no se inicia la reposición ni se pregunta. |
| D-48 | Si un módulo externo falla durante cualquier proceso (baja, fraccionamiento, aumento de stock), el proceso no se completa y no queda nada modificado. El alta ya no está incluida: una falla al pedir el descuento por expiración no deshace el producto (D-217, 21/10/2026). |
| D-49 | Dar de baja algo ya dado de baja se rechaza (la pantalla no lo ofrece). |
| D-50 | El fraccionado no se da de baja por separado de su paquete: si se intenta, se rechaza. |
| D-51 | DEP-01 y DEP-02 reciben solo productos empaquetados (a proveedores no se les piden fraccionados); DEP-03 también puede recibir el fraccionado. CU-27 no tiene relación con inventario. |
| D-52 | Cada dependencia tiene una prueba de integración completa sin simuladores, omitida hasta implementar el módulo correspondiente. |
| D-53 | Las condiciones propias de la reposición automática las revisa proveedores dentro de `iniciar_reposicion_automatica()`: no repetir si ya hay una consulta automática pendiente (CU-35 alternativa 2) y no iniciarla si ya hay un pedido pendiente del producto (CU-35 precondición). Inventario solo avisa. |
| D-679 | DEP-01 y DEP-02 devuelven `False` (provisorio) hasta implementar pedidos y proveedores, para que la baja funcione en el sistema real; ver D-679 en [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md). DEP-02 es real desde el paso 7 de proveedores (D-898) y DEP-01 desde el paso 1 de pedidos (IMPL-172, D-998). |

---

## 3. Contratos propuestos

| ID | Función | App (`servicios.py`) | Recibe | Devuelve | Documentación |
|---|---|---|---|---|---|
| DEP-01 | `producto_en_pedido_pendiente(producto)` | `pedidos` | Un producto **empaquetado** (D-51) | `True` si participa de algún pedido pendiente; si no, `False`. **Real desde el paso 1 de pedidos** (IMPL-172, D-998): responde según los pedidos pendientes. Antes era provisorio y devolvía siempre `False` (D-679) | CU-03 paso 4; DSD CO-05 |
| DEP-02 | `producto_en_consulta_pendiente(producto)` | `proveedores` (esqueleto nuevo) | Un producto **empaquetado** (D-51) | `True` si participa de alguna consulta de disponibilidad pendiente; si no, `False`. Implementada en el paso 7 de proveedores (D-898): `True` si es un item de alguna consulta con estado Pendiente (antes, provisoria, D-679) | CU-03 paso 4; DSD CO-05 |
| DEP-03 | `producto_en_reserva_pendiente(producto)` | `ventas` | Un producto (empaquetado o fraccionado) | `True` si participa de alguna reserva pendiente; si no, `False`. Implementado en el paso 5 de ventas: una reserva &quot;Pendiente&quot; con un item de ese producto (D-349, 28/10/2026) | CU-03 paso 4 |
| DEP-03b | `producto_en_cobro_pendiente(producto)` y `vencer_cobros_pendientes()` | `ventas` | Un producto (empaquetado o fraccionado); sin datos | `True` si está en una orden de Mercado Pago &quot;Pendiente&quot;; si no, `False`. `vencer_cobros_pendientes` vence las órdenes pasadas de plazo y devuelve su stock. Paso 8 de ventas (D-372, D-374, 28/10/2026) | CU-03 paso 4; RNF-17 |
| DEP-04 | `quitar_de_descuentos(producto)` | `descuentos` | Un producto que se está dando de baja (inventario ya lo marcó como dado de baja, D-177) | Nada. Da de baja (lógica, conservando sus lotes) el descuento por expiración del producto que no esté dado de baja. Los descuentos por plazo no se modifican: conservan al producto, que deja de recibirlos y se muestra tachado en su lista de productos (D-169, D-170, D-175, actualizado el 19/10/2026) | CU-03 postcondición; CU-06 paso 3; CU-93 |
| DEP-05 | `iniciar_reposicion_automatica(producto)` | `proveedores` | El empaquetado cuyo stock quedó bajo el umbral | Nada. Proveedores no la inicia si ya hay una consulta automática pendiente (CU-35 alternativa 2) o un pedido pendiente del producto (CU-35 precondición) (D-53) | RF-03; CU-25 alternativa 6; CU-35 |
| DEP-07a | `solicitar_descuento_expiracion(usuario, producto)` | `descuentos` | El usuario que dio de alta el producto y el **empaquetado** expirable recién registrado. La llama la **pantalla** del alta, después de registrar el producto; el modelo ya no avisa a descuentos | La dirección de la ventana del alta del descuento por expiración de ese producto, o `None` si el usuario no tiene el permiso de crearlo. Con una dirección, la pantalla lleva a esa ventana; con `None`, recarga. Descuentos pide después el del fraccionado. Si falla, el producto queda registrado y se avisa (D-216, D-217, actualizado el 21/10/2026). Implementado en el paso 9 de descuentos: controla el permiso `descuentos.alta_descuento_expiracion` (D-220, 21/10/2026) | CU-90; CU-119; RNF-05 |
| DEP-07b | `solicitar_carga_de_lotes(request, producto, propuesta=None)` | `descuentos` | El pedido de la pantalla (para que descuentos guarde en la sesión lo que necesita la ventana), el producto expirable cuyo stock aumentó y, al fraccionar, la propuesta de lotes de DEP-07c. La llama la **pantalla** que provocó el aumento (confirmar la llegada de un pedido, CU-103) o descuentos después de crear el descuento de un producto con stock o de fraccionar; el modelo de inventario ya no avisa al aumentar el stock: las unidades quedan por cargar | **Pasó a inventario (D-734, 13/11/2026):** `apps/inventario/servicios.py`, `solicitar_carga_de_lotes(request, producto, propuesta=None, al_terminar=None)`, sin depender del descuento. La dirección de la ventana de carga de lotes del producto, o `None` si no corresponde (sin descuento por expiración sin dar de baja, sin el permiso o sin unidades por cargar). Varios productos: ventanas en cadena (D-234; contrato con el pedido y la propuesta, D-251, 22/10/2026). Implementado en el paso 11c-1 de descuentos (CP-476); con la propuesta, en el 11c-2 (CP-483, D-256): la pantalla de fraccionar la llama con el fraccionado y la propuesta de DEP-07c (D-259, CP-490 a CP-492) | CU-91; RNF-05; RNF-07 |
| DEP-07d | `descontar_unidades_de_lotes(producto, cantidad)` | `descuentos` | Un producto expirable cuyo stock disminuyó, salvo por un fraccionamiento, y la cantidad en que disminuyó | **Eliminada (D-716, 13/11/2026):** los lotes son del producto; la disminución de stock usa `producto.descontar_lotes`. Los lotes descontados, como pares (fecha de vencimiento, cantidad); vacía si no descontó nada. Inventario no usa la respuesta (D-178). Descuenta esa cantidad de los lotes, desde el que vence primero; si el producto no tiene descuento por expiración (o está dado de baja), no hace nada. Si hubiera menos unidades cargadas, descuenta lo cargado y sigue (D-77, agregado el 14/10/2026; D-172, D-175) | CU-91; RNF-07 |
| DEP-07c | `descontar_lotes_por_fraccionamiento(paquete, cantidad_a_fraccionar)` | `descuentos` | Un empaquetado **expirable** que se acaba de fraccionar y la cantidad de paquetes fraccionados | **Eliminada (D-716, 13/11/2026):** los lotes son del producto; el fraccionamiento usa `paquete.descontar_lotes` y `fraccionado.calcular_propuesta_lotes`. `None` si el fraccionado no tiene descuento por expiración; `[]` si lo tiene pero no hay propuesta (carga manual); si no, la propuesta de lotes del fraccionado. Si el empaquetado tiene descuento por expiración, descuentos descuenta sus lotes desde el que vence primero; `[]` también si el empaquetado no tiene descuento. Los descuentos dados de baja no cuentan (D-71 a D-74, agregado el 14/10/2026; D-173, D-175) | CU-25 paso 6; CU-91; CO-29; DSD CO-29 |
| DEP-10 | `descuentos_del_producto(producto)` | `descuentos` | Un producto que se va a dar de baja | Los nombres de sus descuentos que no están dados de baja, activos o inactivos: primero los descuentos por plazo, por nombre, y después el de expiración (D-141, agregado en el paso 8 de inventario; D-174) | CU-03 paso 2 |
| DEP-11 | `actualizar_descuento_expiracion(producto, antes, fecha)` | `descuentos` | El producto cuyos lotes cambiaron; sus lotes de antes del cambio, como {fecha de vencimiento: unidades}, o `None`; y la fecha | Nada. Si el producto tiene un descuento por expiración no dado de baja, recalcula su estado y, con los lotes de antes, pide la notificación de la promoción si hay más unidades por vencer; sin descuento vigente, no hace nada. Si falla, la operación de lotes se deshace (D-717, 13/11/2026) | CU-91; RNF-05; RNF-06 |

DEP-06 (contraseña), DEP-08 (notificaciones) y DEP-09 (auditoría) quedan fuera de las pruebas de modelo (D-42, D-45).

---

## 4. Pruebas

El detalle de cada caso (precondición, pasos y resultado esperado) está en [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md), secciones 6.13 y 6.15 a 6.19.

| CP | Situación | Dependencia |
|---|---|---|
| CP-88 | Baja rechazada: pedido pendiente | DEP-01 |
| CP-89 | Baja rechazada: consulta de disponibilidad pendiente | DEP-02 |
| CP-90 | Baja rechazada: reserva pendiente del paquete | DEP-03 |
| CP-91 | Baja rechazada: reserva pendiente del fraccionado | DEP-03 |
| CP-92 | Baja correcta: a quién se consulta y aviso a descuentos | DEP-01 a DEP-04 |
| CP-93 | Falla de un módulo durante la baja | DEP-01 a DEP-04 |
| CP-94 | Baja de un producto ya dado de baja (D-49) | DEP-01 a DEP-04 (simulados sin pendientes) |
| CP-95 | Baja de una clasificación ya dada de baja (D-49) | — |
| CP-96 | Fraccionar bajo el umbral inicia la reposición | DEP-05 |
| CP-97 | Fraccionar sin quedar bajo el umbral no la inicia | DEP-05 |
| CP-96 | Otro proceso (por ejemplo, una venta) que deja el paquete bajo el umbral también la inicia (D-180) | DEP-05 |
| CP-98 | Alta, modificar umbral o producto y cambiar la fórmula no la inician | DEP-05 |
| CP-99 | Falla de la reposición al fraccionar | DEP-05 |
| CP-100 | La pantalla del alta de un expirable lleva a la ventana del descuento (en el documento de pantallas, D-218) | DEP-07a |
| CP-101 | Cuándo no se pide el descuento: no expirable, sin el permiso, alta fallida (pantallas) | DEP-07a |
| CP-102 | Falla del módulo de descuentos después del alta: el producto queda registrado (pantallas) | DEP-07a |
| CP-103 | Un aumento de stock de un expirable no avisa a descuentos: las unidades quedan por cargar (D-234) | — |
| CP-104 | Un proceso que disminuye el stock de un expirable descuenta de los lotes (D-180) | DEP-07d |
| CP-105 | Operaciones que no descuentan de los lotes por esta vía (sin cambio de stock, no expirable, alta, fraccionar) | DEP-07d |
| CP-126 | Si falla el descuento de lotes, la disminución de stock se deshace | DEP-07d |
| CP-127 | Integración: una disminución de stock descuenta de los lotes (activa desde el paso 2 de descuentos) | DEP-07d |
| CP-109 | Integración: la baja da de baja el descuento por expiración del producto (activa desde el paso 2 de descuentos; simula pedidos, proveedores y reservas) | DEP-04 |
| CP-108 | Integración con el módulo de ventas real (habilitada en el paso 5 de ventas, D-349) | DEP-03 |
| CP-106, CP-107, CP-110, CP-112 | Integración completa sin simuladores (**omitidas**, salvo CP-107, habilitada en el paso 7 de proveedores, D-898, y CP-106, habilitada en el paso 1 de pedidos, D-998; CP-112: la llegada de un pedido abre la carga de lotes) | DEP-01, DEP-02, DEP-05, DEP-07b |
| CP-111 | Integración: el alta de un expirable lleva a la ventana real de su descuento (en el documento de pantallas; **activa** desde el paso 9 de descuentos) | DEP-07a |
| CP-120 | Fraccionar un no expirable: no se avisa a descuentos | DEP-07c |
| CP-122 | Fraccionar un expirable avisa a descuentos y devuelve su respuesta tal cual | DEP-07c |
| CP-123 | Falla del módulo de descuentos al fraccionar | DEP-07c |
| CP-124 | Integración completa de fraccionar con descuentos (activa desde el paso 2 de descuentos) | DEP-07c |
| CP-490 a CP-492 | La pantalla de fraccionar pide la carga de lotes del fraccionado con la propuesta (en el documento de pantallas, D-259) | DEP-07b, DEP-07c |
| CP-268 | Integración: fraccionar abre la propuesta de lotes del fraccionado (en el documento de pantallas; **activa** desde el paso 11c-2 de descuentos) | DEP-07b, DEP-07c |
| CP-281 | Integración de la pantalla de baja con los módulos reales (**omitida**, en [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md)) | DEP-01 a DEP-04, DEP-10 |
| CP-338 a CP-350 | Pruebas unitarias de los puntos de contacto, en [PRUEBAS_descuentos_modelos.md](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md) | DEP-04, DEP-07c, DEP-07d, DEP-10 |
| CP-424 | Prueba unitaria de DEP-07a (dirección de la ventana o `None` según el permiso), en [PRUEBAS_descuentos_pantallas.md](../../Descuentos/pruebas/PRUEBAS_descuentos_pantallas.md) | DEP-07a |

Pruebas existentes que se modificaron: CP-13 y CP-36 (solo resultado, D-46); CP-22, CP-72, CP-81 y CP-82 (declaran sus simuladores); CP-83 (el fraccionado no se da de baja por separado, D-50).

---

## 5. Elementos revisados que no necesitan simulador

| Elemento | Motivo |
|---|---|
| Contraseña del gerente (CO-27) | La verifica `:Sistema`; se prueba con la vista de la fórmula (D-45). |
| Notificaciones y auditoría | Se implementan con sus módulos (D-42). |
| Aplicar precio de compra desde proveedores (CU-40, CO-46) | Es proveedores quien llama a inventario. |
| Descuento de stock por una venta (CU-76) y aumento por un pedido recibido (CU-103) | Son ventas y pedidos quienes llaman a inventario (un pedido recibido, con `ProductoEmpaquetado.aumentar_stock`, D-1000). |

---

## 6. Aclaraciones

Todas resueltas por el autor: D-48 (falla fuera de la baja), D-49 (baja de algo ya dado de baja), D-50 (baja del fraccionado por separado), D-51 (qué productos recibe cada dependencia) y D-52 (pruebas de integración omitidas). Los puntos de contacto de descuentos, en el paso 2 del plan de descuentos: D-169 a D-178.
