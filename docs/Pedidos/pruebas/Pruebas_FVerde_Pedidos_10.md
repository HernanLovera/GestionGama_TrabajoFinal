# Pruebas — Fase verde 10 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Las pruebas que simulaban pedidos y proveedores (D-1043), en inventario, proveedores, ventas y descuentos |
| **Pruebas** | Los casos de D-1043: los que dejan de simular, los que pasan a un pendiente real, los de la reposición y la eliminación de CP-1408, CP-1409, CP-1479, CP-1482, CP-94 y CP-1633 |
| **Ejecución anterior** | [Pruebas_FVerde_Pedidos_9.md](Pruebas_FVerde_Pedidos_9.md) |
| **Implementación** | [IMPL-183](../implementaciones/IMPL-183_pruebas_sin_simular_pedidos_ni_proveedores.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 680 a 686, 20/11/2026). Sin cambios en el código del sistema. |

---

## 1. Sin fase roja

Este paso no implementa nada: corrige pruebas para que usen los módulos reales de pedidos y proveedores en lugar de simuladores. Las pruebas corregidas pasan con el código que ya existía, así que no hay fase roja; la verificación de que ahora sí dependen de los módulos reales la hace la mutación de los puntos de contacto ([Pruebas_Mutacion_Pedidos_10.md](Pruebas_Mutacion_Pedidos_10.md)).

## 2. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2198 pasan, 1 omitida) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1594 pasan).

**3792 pasan, 0 fallan y 1 omitida (CP-281).** Son 8 menos que en la fase verde 9: las pruebas de los 6 casos eliminados (CP-94 y CP-1409 tenían dos variantes cada uno). Los hooks de pre-commit pasan.
