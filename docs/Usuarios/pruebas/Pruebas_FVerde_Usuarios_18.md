# Pruebas — Fase verde 18 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: el ingreso con Google (paso 10) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1292, CP-1297 y CP-1299 |
| **Ejecución anterior** | [Pruebas_Mutacion_Usuarios_21.md](Pruebas_Mutacion_Usuarios_21.md) |
| **Cambio previo a esta ejecución** | Las comprobaciones agregadas por la mutación 20 (CP-1292 paso 7, CP-1297 pasos 6 y 7, CP-1299 paso 4), aprobadas por el autor. Sin cambios en el sistema. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2722** |
| Pasaron (`.`) | **2714** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) |
| Omitidas (`s`) | **6** |

`manage.py check` sin problemas.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1292 (con el paso 7) | PASÓ |
| CP-1297 (con los pasos 6 y 7) | PASÓ |
| CP-1299 (con el paso 4) | PASÓ |

**Interpretación.** El mismo resultado que la fase verde 17: las comprobaciones nuevas no cambian la cantidad de casos, y el sistema ya las cumplía.
