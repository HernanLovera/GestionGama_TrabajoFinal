# Pruebas — Fase verde 8 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios: modificar los roles de un usuario (paso 7) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1242 a CP-1253 y CP-1191 |
| **Ejecución anterior** | [Pruebas_FRoja_Usuarios_6.md](Pruebas_FRoja_Usuarios_6.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor: ver IMPL-120. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2650** |
| Pasaron (`.`) | **2642** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado: ver la fase verde 3 de usuarios) |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes, los hooks de pre-commit pasan y la suite completa da el mismo resultado.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1242 a CP-1253 | PASARON |
| CP-1191 (con lo esperado de D-650) | PASÓ |

**Interpretación.** Antes pasaban 2627; se suman 15 ejecuciones nuevas (los 12 casos; CP-1252 tiene cuatro variantes).

**Durante la implementación** se corrigió una ayuda de la prueba (`caja()`), que devolvía el texto de la caja con un espacio adelante: no cambió ningún valor esperado.

**Después de la mutación 10** se agregó un paso a CP-1244 (la búsqueda devuelve solo la tabla y la caja). Se volvió a correr `test_modificar_roles.py`: pasan los 15.
