# Plan — Los lotes del producto

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulos** | Inventario (dueño de los lotes), descuentos, ventas y reservas |
| **Origen** | TF del 13/11/2026: CU-90, CU-91 y CU-119 (los lotes son del producto expirable) y las decisiones del autor del 13/11/2026 |
| **Decisiones** | D-710 a D-724 ([modelo de inventario](PRUEBAS_inventario_modelos.md)), D-725 a D-728 ([modelo de descuentos](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md)), D-729 a D-738 y D-740 a D-742 ([pantallas de inventario](PRUEBAS_inventario_pantallas.md)), D-739 y D-743 ([pantallas de descuentos](../../Descuentos/pruebas/PRUEBAS_descuentos_pantallas.md)) |
| **Estado** | **Plan terminado** (13/11/2026): los cinco pasos cerrados. |

## Qué cambia

Los lotes dejan de ser del descuento por expiración y pasan a ser del producto expirable (empaquetado o fraccionado), tenga o no descuento. Así el sistema sigue la expiración de las unidades aunque no se cree un descuento. El descuento por expiración funciona como siempre: conoce los lotes de su producto y se activa según la anticipación.

## Pasos

Cada paso sigue el flujo de siempre: decisiones y casos de prueba aprobados, fase roja, implementación en una copia, fase verde, mutación y registros.

| Paso | Qué | Estado |
|---|---|---|
| 1 | **Modelo y todo lo que no es pantalla.** `Lote` en inventario con su migración (D-722); las operaciones de lotes en el producto (D-711 a D-715); el punto de contacto `actualizar_descuento_expiracion` (D-717); la eliminación de los servicios de lotes de descuentos (D-716); ventas, reservas y Mercado Pago con los lotes del producto; la tarea diaria de los lotes (D-719) y la de descuentos (D-726); el alta del descuento con lotes (D-725); el admin (D-720, D-727) y los datos de ejemplo (D-721, D-727). Las pantallas de descuentos siguen funcionando, leyendo los lotes del producto del descuento. | **Cerrado** (13/11/2026, [IMPL-138](../implementaciones/IMPL-138_lotes_del_producto_paso_1.md)) |
| 2 | **La ventana de los lotes pasa a inventario** (ver, modificar, carga automática y propuesta). Se titula &quot;Lotes de {producto}&quot;; &quot;P. con descuento&quot; solo si el producto tiene un descuento por expiración no dado de baja. El &quot;Ver lotes&quot; de descuentos abre esa ventana. | **Cerrado** (13/11/2026, junto con los pasos 3 y 5, [IMPL-139](../implementaciones/IMPL-139_lotes_del_producto_paso_2.md)) |
| 3 | **La pantalla de inventario:** el botón &quot;Ver lotes&quot; a la derecha de la parte desplegable de los productos expirables, y el triángulo rojo (&quot;Faltan cargar N unidades&quot;) en la fila del producto, como en descuentos. | **Cerrado** (con el paso 2, [IMPL-139](../implementaciones/IMPL-139_lotes_del_producto_paso_2.md)) |
| 4 | **Los flujos:** al dar de alta un producto expirable con stock, primero la carga obligatoria de lotes y después la ventana del descuento. (Al fraccionar, la propuesta sin depender del descuento quedó hecha en el paso 2: el pedido de la carga ya no mira el descuento.) | **Cerrado** (13/11/2026, [IMPL-140](../implementaciones/IMPL-140_lotes_del_producto_paso_4.md)) |
| 5 | **Permisos:** ver los lotes con el permiso de ver el inventario; modificarlos con `inventario.cargar_lotes`, que reemplaza a `descuentos.cargar_lotes` (los roles que lo tenían reciben el nuevo). | **Cerrado** (con el paso 2, [IMPL-139](../implementaciones/IMPL-139_lotes_del_producto_paso_2.md)) |

## Decisiones del autor previas a los pasos (13/11/2026)

- El lote se asocia solo al producto (sin referencia al descuento).
- Al dar de baja el descuento, los lotes se mantienen; al dar de baja el producto, sus lotes quedan congelados.
- Las ventas y reservas siempre descuentan de los lotes; sin descuento, no se aplica ningún porcentaje.
- La documentación del TF y del modelo relacional que queda por cambiar está en `Cambios_pendiente_documentacion2.md` (sección 1.2).
