# Pruebas — Fase verde 4 (TDD) — Roles

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de roles: la modificación de un rol (paso 4) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1204 a CP-1217 |
| **Ejecución anterior** | [Pruebas_FRoja_Roles_3.md](Pruebas_FRoja_Roles_3.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor: ver IMPL-116. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2608** |
| Pasaron (`.`) | **2600** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado: ver la fase verde 3 de usuarios) |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes y los hooks de pre-commit pasan.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1204 a CP-1206 | PASARON |
| CP-1207 a CP-1217 | PASARON |
| CP-1046 a CP-1050, CP-1056, CP-1066, CP-1124 y CP-1097 (pasan ahora los permisos) | PASARON |

**Interpretación.** Antes pasaban 2584; se suman 16 ejecuciones nuevas (los 14 casos, algunos con varias variantes).

**Después de la mutación 5** se agregó un paso a CP-1207 (el formulario de la ventana envía a la confirmación de la modificación) y se simplificó la línea de los permisos marcados. Se volvió a correr la suite completa: el mismo resultado.
