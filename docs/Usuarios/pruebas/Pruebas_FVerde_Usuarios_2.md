# Pruebas — Fase verde 2 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios: el modelo del usuario y los permisos desde la base, después de cerrar los huecos de la mutación 1 |
| **Pruebas** | Todas las del proyecto; detalle de CP-1135, CP-1103 y el paso 3 de CP-1132 |
| **Ejecución anterior** | [Pruebas_Mutacion_Usuarios_2.md](Pruebas_Mutacion_Usuarios_2.md) |
| **Cambio previo a esta ejecución** | La corrección aprobada por el autor (10/11/2026, D-581) en `apps/usuarios/models.py`: confirmar o rechazar una solicitud que un rechazo simultáneo borró informa La solicitud de registro ya no existe. Sin cambios en la base de datos. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2483** |
| Pasaron (`.`) | **2477** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-1135 | 2 | PASARON |
| CP-1103 (con espacios en todos los datos) | 1 | PASÓ |
| CP-1132, paso 3 | 1 (en la prueba de CP-1132) | PASÓ |

**Interpretación.** Antes eran 2475; se suman las 2 ejecuciones de CP-1135. Las 6 omitidas son las de siempre.
