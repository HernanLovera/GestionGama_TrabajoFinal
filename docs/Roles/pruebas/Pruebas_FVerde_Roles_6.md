# Pruebas — Fase verde 6 (TDD) — Roles

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de roles: consultar los permisos y los usuarios de un rol (paso 6) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1226 a CP-1232 |
| **Ejecución anterior** | [Pruebas_FRoja_Roles_5.md](Pruebas_FRoja_Roles_5.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor: ver IMPL-118. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2626** |
| Pasaron (`.`) | **2618** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado: ver la fase verde 3 de usuarios) |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes, los hooks de pre-commit pasan y la suite completa da el mismo resultado.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1226 a CP-1232 | PASARON |

**Interpretación.** Antes pasaban 2611; se suman los 7 casos nuevos. Las pruebas del alta y de la modificación (CP-1193 a CP-1217) siguen pasando con el agrupamiento de los permisos separado en su propia función.
