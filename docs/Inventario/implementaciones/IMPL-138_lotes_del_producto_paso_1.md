# IMPL-138: Los lotes del producto, paso 1

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulos** | Inventario, descuentos, ventas y reservas (y la preparación de las pruebas de clientes) |
| **Tipo de cambio** | Cambio de diseño pedido por el autor (TF del 13/11/2026: CU-90, CU-91 y CU-119), con TDD |
| **Aprobado por** | Autor del proyecto: el plan de 5 pasos, D-710 a D-728, los casos, los archivos nuevos de pruebas y de la tarea, los nombres (`cargar_lotes`, `devolver_a_lotes`, `actualizar_descuento_expiracion`, `revisar_lotes`, `_cargar_lotes`, las migraciones), el alta del descuento en una transacción, la línea en el log de la tarea, los casos extra reescritos (CP-125, CP-490 a CP-492, CP-519, CP-536, CP-728), los cierres de la mutación (CP-1315 paso 7, CP-1325, quitar el filtro de D06), el respaldo y la migración de la base real |
| **Plan** | [PLAN_lotes_del_producto.md](../pruebas/PLAN_lotes_del_producto.md), paso 1 |
| **Decisiones** | D-710 a D-724 (modelo de inventario), D-725 a D-728 (modelo de descuentos) |
| **Registros** | [Fase roja 45](../pruebas/Pruebas_FRoja_Inventario_45.md), [fase verde 47](../pruebas/Pruebas_FVerde_Inventario_47.md), [mutación 29](../pruebas/Pruebas_Mutacion_Inventario_29.md) |

---

## 1. Qué se resolvió

- **Los lotes son del producto expirable**, tenga o no descuento por expiración: el `Lote` pasa de descuentos a inventario, con la fecha única por producto. El descuento lee los lotes de su producto.
- **Las operaciones de los lotes viven en el producto:** cargar, descontar (hasta lo cargado, sin error), descontar de un lote, devolver y quitar los vencidos. Cada una que cambia lotes avisa a descuentos con el punto de contacto `actualizar_descuento_expiracion`, que recalcula el estado del descuento y, al cargar, pide la promoción si hay más unidades por vencer.
- **Un producto dado de baja congela sus lotes; un descuento dado de baja, no.**
- **Al fraccionar un expirable**, la propuesta de lotes del fraccionado se arma siempre (vacía si el paquete no tenía lotes cargados).
- **Un descuento nuevo** nace con su estado calculado con los lotes del producto (y pide la promoción si ya se aplica).
- **Ventas y reservas** descuentan y devuelven en los lotes del producto, tenga o no descuento.
- **La tarea diaria se divide:** descuentos a las 00:00 (estado, inicio y fin) y los lotes vencidos a las 00:05.
- **La base real:** los 6 lotes de los descuentos vigentes (88 unidades, 3 productos) pasaron a sus productos; los 2 lotes de descuentos dados de baja (7 unidades) se descartaron (D-722).

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/inventario/models.py` | `Lote` (con `validar`); en `Producto`, `unidades_por_cargar`, `cargar_lotes`, `descontar_lotes`, `descontar_del_lote`, `devolver_a_lotes` y `quitar_lotes_vencidos`; en `ProductoFraccionado`, `calcular_propuesta_lotes`; guardar y fraccionar usan las operaciones del producto. |
| `apps/inventario/migrations/0010_lote_del_producto.py` (nuevo) | Crea el lote de inventario y pasa los lotes de los descuentos vigentes. **Aplicada a la base real.** |
| `apps/descuentos/migrations/0007_lotes_del_producto.py` (nuevo) | Borra la tabla de los lotes del descuento. **Aplicada a la base real.** |
| `apps/inventario/tasks.py` (nuevo) y `config/settings/base.py` | La tarea `revisar_lotes`, a las 00:05. |
| `apps/inventario/admin.py` y `apps/descuentos/admin.py` | El admin de solo consulta de los lotes pasa a inventario. |
| `apps/inventario/management/commands/poblar_inventario.py` | Carga los lotes de los expirables con stock (`_cargar_lotes`). |
| `apps/descuentos/models.py` | Sin `Lote` ni las operaciones de lotes; lee los lotes del producto; el alta calcula el estado y pide la promoción. |
| `apps/descuentos/servicios.py` | `actualizar_descuento_expiracion` (DEP-11); se eliminan `descontar_lotes_por_fraccionamiento`, `descontar_unidades_de_lotes` y `devolver_unidades_a_lotes`. |
| `apps/descuentos/tasks.py` | La tarea ya no quita lotes. |
| `apps/descuentos/views/lotes.py` y `views/descuentos.py` | Leen y cargan los lotes del producto del descuento. |
| `apps/descuentos/management/commands/poblar_descuentos.py` | Ya no crea lotes: crea los descuentos sobre productos que los tienen. |
| `apps/ventas/models.py` y `apps/ventas/servicios.py` | Los lotes del producto en la venta, la confirmación de reservas, las órdenes de Mercado Pago y el control de las reservas. |
| Pruebas | `test_lotes.py` y `test_tareas.py` de inventario (nuevos); las reescritas y la preparación de las demás (D-723, D-728). |
| Documentos | D-710 a D-728, los casos, DEP-11 en las dependencias de inventario, el plan y `Cambios_pendiente_documentacion2.md`. |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| `pytest` completo, en el proyecto | **2741 pasan, 2 fallan (CP-1148 y CP-1149, el botón Pedidos, esperado), 6 omitidas.** |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. |
| Mutación | 51 de 51 (ver la mutación 29). |
| Verificación manual | A cargo del autor: en descuentos, "Ver lotes" y "Modificar lotes" de un descuento por expiración siguen funcionando con los lotes de su producto; dar de baja un descuento y crear otro para el mismo producto lo deja con los mismos lotes; fraccionar un expirable con lotes abre la propuesta. Las pantallas nuevas (los lotes en inventario) son de los pasos 2 a 5. |

## 4. Para tener en cuenta

- **Respaldo de la base antes de migrar:** `respaldos/gamagestion_antes_lotes_del_producto_20261113.dump`.
- **Respaldo de los archivos originales:** `scratchpad/respaldo_lotes_paso1/codigo`. Los de tres documentos (modelo de inventario, modelo de descuentos y dependencias de inventario) quedaron pisados por un error al regenerar los documentos; la versión anterior a este paso está en el historial de versiones de OneDrive.
- **Volver atrás la migración** no devuelve los lotes al descuento: la tabla nueva se borra.
- **Hasta el paso 4**, al dar de alta un producto expirable con stock se sigue pidiendo primero el descuento; la carga obligatoria de lotes antes del descuento es de ese paso.
