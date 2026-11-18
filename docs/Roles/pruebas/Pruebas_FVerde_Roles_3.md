# Pruebas — Fase verde 3 (TDD) — Roles

| | |
|---|---|
| **Fecha** | 10 y 11/11/2026 |
| **Módulo** | Gestión de roles: el alta de un rol (paso 3) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1193 a CP-1203 |
| **Ejecución anterior** | [Pruebas_FRoja_Roles_2.md](Pruebas_FRoja_Roles_2.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor: ver IMPL-115. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2592** |
| Pasaron (`.`) | **2584** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado: ver la fase verde 3 de usuarios) |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes y los hooks de pre-commit pasan. La suite completa se corrió también después de corregir los `__init__.py` de las vistas de usuarios y de roles (mismo resultado).

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1193 a CP-1203 | PASARON |

**Interpretación.** Antes pasaban 2573; se suman los 11 casos nuevos.

**Después de la mutación 3** se agregó un paso a CP-1193 (el botón "Agregar rol" de la pantalla pide la ventana) y otro a CP-1199 (el Cancelar de la confirmación lleva a volver a la ventana). Se volvió a correr `test_alta_rol.py`: pasan los 11. Los demás archivos no cambiaron.
