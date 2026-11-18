# Pruebas — Fase verde 6 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios: la pantalla de usuarios (paso 5) y la de roles (paso 2 de roles) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1176 a CP-1191, CP-1069 a CP-1082 y CP-1192 |
| **Ejecución anterior** | [Pruebas_FRoja_Usuarios_4.md](Pruebas_FRoja_Usuarios_4.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (10/11/2026): ver IMPL-114. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2581** |
| Pasaron (`.`) | **2573** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, como desde la fase verde 3) |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes y los hooks de pre-commit pasan.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1176 a CP-1191 (usuarios) | PASARON |
| CP-1069 a CP-1082 y CP-1192 (roles) | PASARON |

**Interpretación.** Antes pasaban 2523; se suman los 50 casos nuevos.

**Después de la mutación 7** se corrigió dónde buscan las pestañas tres comprobaciones (CP-1071, CP-1073 y CP-1179): solo fuera del menú lateral. Se volvieron a correr los dos archivos: pasan los 50. Los demás archivos no cambiaron.
