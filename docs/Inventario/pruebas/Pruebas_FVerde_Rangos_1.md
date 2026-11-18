# Pruebas — Fase verde 1 (TDD) — Los números fuera de rango

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulos** | Inventario, descuentos y ventas: los números que se escriben, fuera del tope de la base (D-699 a D-703) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1304 a CP-1312 |
| **Ejecución anterior** | [Pruebas_FRoja_Rangos_1.md](Pruebas_FRoja_Rangos_1.md) |
| **Cambio previo a esta ejecución** | Los topes en los formularios y los mensajes en los modelos de inventario, descuentos y ventas, y las dos migraciones (sin cambios en las tablas): ver IMPL-131. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Resultado |
|---|---|
| Casos ejecutados | **2739** |
| Pasaron (`.`) | **2731** (1993 sin ventas y 738 de ventas) |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) |
| Omitidas (`s`) | **6** |

`manage.py check` sin problemas y `makemigrations --check` sin cambios pendientes.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1304 (el alta: precio, contenido, stock, umbral y reposición) | PASÓ (5 ejecuciones) |
| CP-1305 (la modificación: precio y reposición) | PASÓ (2 ejecuciones) |
| CP-1306 (la ventana del umbral) | PASÓ |
| CP-1307 (la ganancia) | PASÓ |
| CP-1308 (el modelo de inventario) | PASÓ |
| CP-1309 (el modelo de descuentos) | PASÓ |
| CP-1310 (el alta manual y la modificación por expiración) | PASÓ (2 ejecuciones) |
| CP-1311 (la cantidad y el total de la venta) | PASÓ |
| CP-1312 (lo cargado alterado) | PASÓ (2 ejecuciones) |

**Interpretación.** Las 16 ejecuciones que fallaban en la fase roja pasan, y no se rompió ninguna otra prueba. Después de la mutación, CP-1311 cambió la cantidad del paso 2 (de 60.000 a 50.000) para cerrar un hueco (ver [Pruebas_Mutacion_Rangos_1.md](Pruebas_Mutacion_Rangos_1.md)); con ese cambio, las 49 pruebas de `test_vistas_registro.py` pasan en el proyecto.
