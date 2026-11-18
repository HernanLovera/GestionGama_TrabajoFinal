# Pruebas — Fase verde 16 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: la confirmación del correo del registro |
| **Pruebas** | Todas las del proyecto; detalle de CP-1282, CP-1283 y CP-1289 |
| **Ejecución anterior** | [Pruebas_Mutacion_Usuarios_19.md](Pruebas_Mutacion_Usuarios_19.md) |
| **Cambio previo a esta ejecución** | Las comprobaciones agregadas por la mutación 18 (CP-1282 paso 5, CP-1283 paso 2 y CP-1289), aprobadas por el autor. Sin cambios en el sistema. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2704** |
| Pasaron (`.`) | **2696** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) |
| Omitidas (`s`) | **6** |

`manage.py check` sin problemas y `makemigrations --check` sin cambios pendientes.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1282 (con el paso 5) | PASÓ |
| CP-1283 (con el registro que sigue confirmado) | PASÓ |
| CP-1289 (sin el texto de lo que sigue) | PASÓ |

**Interpretación.** El mismo resultado que la fase verde 15: las comprobaciones nuevas no cambian la cantidad de casos, y el sistema ya las cumplía.
