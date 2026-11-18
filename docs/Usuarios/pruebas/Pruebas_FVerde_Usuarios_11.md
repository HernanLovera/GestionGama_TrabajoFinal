# Pruebas — Fase verde 11 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios: Mi cuenta (paso 9) y el DNI y el teléfono demasiado largos (D-675) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1268, CP-1269 y CP-1276 |
| **Ejecución anterior** | [Pruebas_Mutacion_Usuarios_13.md](Pruebas_Mutacion_Usuarios_13.md) |
| **Cambio previo a esta ejecución** | Los pasos agregados a CP-1268 y CP-1269 y la corrección del modelo (`Usuario.clean_fields`), aprobados por el autor: ver IMPL-122. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2673** |
| Pasaron (`.`) | **2665** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) |
| Omitidas (`s`) | **6** |

La corrección se verificó antes en una copia: `manage.py check` sin problemas, `makemigrations --check` sin cambios (no toca la base), los hooks de pre-commit pasan y la suite completa da el mismo resultado.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1268 (con el paso 3) | PASÓ |
| CP-1269 (con los datos ocultos validados) | PASÓ |
| CP-1276 | PASÓ |

**Interpretación.** Antes pasaban 2664; se suma CP-1276. Las pruebas del registro siguen pasando: el cambio del modelo solo descarta el mensaje del tope cuando el formato ya falló.
