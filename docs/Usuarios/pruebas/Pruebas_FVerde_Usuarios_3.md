# Pruebas — Fase verde 3 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios: inicio y cierre de sesión (paso 3) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1141 a CP-1160 |
| **Ejecución anterior** | [Pruebas_FRoja_Usuarios_2.md](Pruebas_FRoja_Usuarios_2.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (10/11/2026): ver IMPL-112. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2516** |
| Pasaron (`.`) | **2508** |
| Fallaron (`F`) | **2** |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes y los hooks de pre-commit pasan.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1141 a CP-1147, CP-1150 a CP-1160 | PASARON |
| CP-1148, CP-1149 | FALLAN (esperado): el menú de la pantalla sin pantallas muestra el botón Pedidos |

**Las dos fallas esperadas.** El botón Pedidos sigue en el menú, sin permiso, hasta que se haga el módulo de pedidos, que lo pondrá detrás de su permiso (decisión del autor, 10/11/2026: no se oculta ahora). Sin esa comprobación, todo lo demás que esperan los dos casos se cumple (verificado en la copia).

**Interpretación.** Antes pasaban 2482; se suman los 26 casos nuevos que pasan. Las 6 omitidas son las de siempre.
