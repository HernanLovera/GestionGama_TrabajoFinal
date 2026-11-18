# Pruebas — Fase verde 5 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios: el registro (paso 4) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1163 a CP-1175 |
| **Ejecución anterior** | [Pruebas_FRoja_Usuarios_3.md](Pruebas_FRoja_Usuarios_3.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (10/11/2026): ver IMPL-113. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2531** |
| Pasaron (`.`) | **2523** |
| Fallaron (`F`) | **2** (CP-1148 y CP-1149, el botón Pedidos, como desde la fase verde 3) |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes y los hooks de pre-commit pasan.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1163 a CP-1175 | PASARON |

**Interpretación.** Antes pasaban 2510; se suman los 13 casos nuevos. Las pruebas del modelo del usuario (`test_models.py`) siguen pasando: separar los controles en `validar_registro` no cambió lo que hace `registrar`.

**Después de la mutación 5** se agregó un paso a CP-1167 (la confirmación que difiere solo en una mayúscula). Se volvió a correr `test_registro.py`: pasan los 13 casos. Los demás archivos no cambiaron.
