# Pruebas — Fase verde 12 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: los avisos del inicio de sesión, con un formulario (D-676) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1277 |
| **Ejecución anterior** | [Pruebas_FRoja_Usuarios_9.md](Pruebas_FRoja_Usuarios_9.md) |
| **Cambio previo a esta ejecución** | `AvisosLoginForm` y la vista del inicio de sesión que lo usa, aprobados por el autor: ver IMPL-123. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2683** |
| Pasaron (`.`) | **2675** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) |
| Omitidas (`s`) | **6** |

La implementación se verificó antes en una copia: `manage.py check` sin problemas, `makemigrations --check` sin cambios (no toca la base), los hooks de pre-commit pasan y la suite completa da el mismo resultado.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1277 (pasos 1 a 6, 9 ejecuciones) | PASÓ |
| CP-1277 (paso 7) | PASÓ |

**Interpretación.** Antes pasaban 2665; se suman las 10 ejecuciones de CP-1277. Las pruebas de la sesión vencida (CP-470, CP-471) y del registro (CP-1169, CP-1171) siguen pasando: el sistema pone en la dirección los valores exactos que el formulario acepta.
