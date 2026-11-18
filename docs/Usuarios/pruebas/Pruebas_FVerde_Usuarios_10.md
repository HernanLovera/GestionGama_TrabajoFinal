# Pruebas — Fase verde 10 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios: Mi cuenta (paso 9) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1264 a CP-1275 |
| **Ejecución anterior** | [Pruebas_FRoja_Usuarios_8.md](Pruebas_FRoja_Usuarios_8.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor: ver IMPL-122. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2672** |
| Pasaron (`.`) | **2664** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado: ver la fase verde 3 de usuarios) |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes, los hooks de pre-commit pasan y la suite completa da el mismo resultado. También se revisó contra las pautas de seguridad del autor (los datos con el formulario, la cuenta de la sesión, los permisos en el servidor y los datos ocultos controlados otra vez): no viola ninguna.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1264 a CP-1275 | PASARON |

**Interpretación.** Antes pasaban 2652; se suman los 12 casos nuevos. Las pruebas del menú y de las pantallas sin pantallas y sin acceso siguen pasando con el nombre del usuario convertido en el botón de Mi cuenta.
