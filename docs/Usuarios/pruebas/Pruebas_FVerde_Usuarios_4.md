# Pruebas — Fase verde 4 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios: inicio y cierre de sesión (paso 3) |
| **Pruebas** | Todas las del proyecto |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_3.md](Pruebas_FVerde_Usuarios_3.md) |
| **Cambio previo a esta ejecución** | Los casos que cierran los huecos de la mutación 3, aprobados por el autor (10/11/2026): CP-1142 y CP-1154 reforzados, CP-1157 con un paso más, CP-1161 y CP-1162 nuevos. Sin cambios en el código. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas (sin cambios desde la fase verde 3) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2518** |
| Pasaron (`.`) | **2510** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, como en la fase verde 3) |
| Omitidas (`s`) | **6** |

**Interpretación.** Los casos reforzados y los nuevos pasan sin cambiar el código: el sistema ya hacía lo que piden; faltaba comprobarlo.
