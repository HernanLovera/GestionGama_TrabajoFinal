# Pruebas — Fase verde 9 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios: dar de baja un usuario (paso 8) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1254 a CP-1263 |
| **Ejecución anterior** | [Pruebas_FRoja_Usuarios_7.md](Pruebas_FRoja_Usuarios_7.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor: ver IMPL-121. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2660** |
| Pasaron (`.`) | **2652** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, esperado: ver la fase verde 3 de usuarios) |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes, los hooks de pre-commit pasan y la suite completa da el mismo resultado. Antes de aplicarla también se revisó contra las pautas de seguridad del autor (los datos con el formulario, los permisos en el servidor y nada oculto en qué confiar): no viola ninguna.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1254 a CP-1263 | PASARON |

**Interpretación.** Antes pasaban 2642; se suman los 10 casos nuevos. Las pruebas de la fórmula de inventario siguen pasando con la etiqueta "Confirmar contraseña:" corregida, y las del paso 6 con la función del correo renombrada.
