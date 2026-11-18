# Pruebas — Fase verde 7 (TDD) — Roles

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de roles: la casilla de cada módulo en la ventana del alta y de la modificación (D-709) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1313 |
| **Ejecución anterior** | [Pruebas_FRoja_Roles_6.md](Pruebas_FRoja_Roles_6.md) |
| **Cambio previo a esta ejecución** | La casilla de cada módulo, las dos funciones de la ventana y el color del nombre del módulo: ver IMPL-136. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Resultado |
|---|---|
| Casos ejecutados | **2741** |
| Pasaron (`.`) | **2733** (1995 sin ventas y 738 de ventas) |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) |
| Omitidas (`s`) | **6** |

`manage.py check` sin problemas y `makemigrations --check` sin cambios pendientes.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1313, paso 1 (la ventana del alta) | PASÓ |
| CP-1313, paso 2 (la ventana de la modificación) | PASÓ |

**Interpretación.** Antes pasaban 2731; se suman las dos ejecuciones de CP-1313. Lo que pasa al hacer clic en las casillas lo verifica el autor en el navegador (D-709).
