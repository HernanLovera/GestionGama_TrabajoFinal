# Pruebas — Fase verde 17 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: el ingreso con Google (paso 10) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1291 a CP-1302 |
| **Ejecución anterior** | [Pruebas_FRoja_Usuarios_12.md](Pruebas_FRoja_Usuarios_12.md) |
| **Cambio previo a esta ejecución** | La columna `id_google_usuario`, el registro con Google en el modelo, la conexión con Google, las vistas, los formularios, las plantillas y la migración `0006_usuario_id_google` (aplicada también a la base real, con respaldo previo): ver IMPL-128. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2722** |
| Pasaron (`.`) | **2714** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado) |
| Omitidas (`s`) | **6** |

La implementación se verificó antes en una copia: `manage.py check` sin problemas, `makemigrations --check` sin cambios pendientes, los hooks de pre-commit pasan y la suite completa da el mismo resultado.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1291 a CP-1293 (el modelo, 8 ejecuciones) | PASÓ |
| CP-1294 a CP-1302 (las pantallas, 10 ejecuciones) | PASÓ |

**Interpretación.** Antes pasaban 2696; se suman las 18 ejecuciones del paso. Las pruebas del inicio de sesión y del registro siguen pasando con el botón y el pie nuevos.
