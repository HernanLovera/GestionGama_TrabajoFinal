# Pruebas — Fase verde 5 (TDD) — Roles

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de roles: la baja de un rol (paso 5) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1218 a CP-1225 |
| **Ejecución anterior** | [Pruebas_FRoja_Roles_4.md](Pruebas_FRoja_Roles_4.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor: ver IMPL-117. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2619** |
| Pasaron (`.`) | **2611** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado: ver la fase verde 3 de usuarios) |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes, los hooks de pre-commit pasan y la suite completa da el mismo resultado.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1218 a CP-1225 | PASARON |

**Interpretación.** Antes pasaban 2600; se suman 11 ejecuciones nuevas (los 8 casos; CP-1223 tiene cuatro variantes).
