# IMPL-086: punto de contacto "producto en reserva pendiente"

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas (servicios para otros módulos) |
| **Tipo de cambio** | Paso 5 del plan del módulo: pruebas nuevas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (28/10/2026): decisiones, pruebas e implementación |
| **Decisiones** | D-349 y D-350 (en [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)) |
| **Pruebas** | CP-655 y CP-656 (ventas, sección 13); CP-108 (inventario, habilitada) |
| **Documentación** | CU-03 paso 4; DEP-03; CO-100 y CU-93 (D-350) |

---

## 1. Qué se resolvió

- **DEP-03.** `producto_en_reserva_pendiente(producto)`, que inventario consulta antes de dar de baja un producto, ya no lanza `NotImplementedError`: responde si una reserva "Pendiente" tiene un item de ese producto. El paquete y su fraccionado se consultan por separado.
- **CO-100 / CU-93.** El punto de contacto "el descuento participó en ventas" no se implementa: servía para impedir dar de baja un descuento usado en ventas, y esa baja se permite siempre (D-163).

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-349 | Una reserva "Pendiente" con un item del producto; confirmadas y anuladas no cuentan; paquete y fraccionado por separado. El modelo se importa dentro de la función, como en los servicios de descuentos. Queda anotado para el módulo de clientes: evitar que se cree una reserva mientras se da de baja su producto. |
| D-350 | Sin el punto de contacto de CO-100: ningún módulo lo necesita desde D-163. |

Durante la revisión, el autor preguntó por una alternativa al import dentro de la función. Se evaluó la relación inversa del producto (`itemreserva_set`), que no necesita import, pero no permite usar el enum del estado y depende de un nombre que arma Django. Se eligió el import, que sigue el patrón de descuentos.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | Las 4 ejecuciones fallan con `NotImplementedError`. | [Pruebas_FRoja_Ventas_12.md](../pruebas/Pruebas_FRoja_Ventas_12.md) |
| Implementación | Verificada en una copia (1673 pasan) y aprobada, con la descripción sin referencias a la documentación. | — |
| Fase verde | **1673 pasan, 0 fallan, 6 omitidas** (CP-108 ya no se omite). | [Pruebas_FVerde_Ventas_9.md](../pruebas/Pruebas_FVerde_Ventas_9.md) |
| Mutación | **7 de 7 detectadas.** | [Pruebas_Mutacion_Ventas_9.md](../pruebas/Pruebas_Mutacion_Ventas_9.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/ventas/servicios.py` | `producto_en_reserva_pendiente` consulta los items de reservas pendientes del producto. La descripción del archivo ya no dice que la app de ventas está desactivada, y se quitaron las referencias a la documentación. |
| Pruebas | `apps/ventas/tests/test_servicios.py` (nuevo: sección 13); `apps/inventario/tests/test_models.py`: CP-108 sin la marca de omitida, con la reserva creada en la base y solo pedidos y proveedores simulados. |
| Documentación | D-349, D-350, la sección 13; CP-108 y DEP-03 en los documentos de inventario. |

Sin cambios en la base de datos: no hay migraciones.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1673 pasan, 0 fallan, 6 omitidas.** |
| Base real | No aplica: no hay migraciones. |
| Verificación manual | No aplica todavía: en el sistema real la baja de un producto también consulta pedidos y proveedores, que siguen sin implementarse. |
