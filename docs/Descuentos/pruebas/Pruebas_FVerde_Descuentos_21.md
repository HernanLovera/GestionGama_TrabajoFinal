# Pruebas — Fase verde 21 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 27/10/2026 |
| **Módulo** | Gestión de descuentos: opciones controladas en la base |
| **Pruebas** | Todas las del proyecto; detalle de CP-592 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_22.md](Pruebas_FRoja_Descuentos_22.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-081, D-329): una restricción en la base para el estado del descuento (`estado_desc`), con la migración `0004_estado_en_la_base`. Se aplicó junto con la de inventario, a pedido del autor. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1565** |
| Pasaron (`.`) | **1558** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

Además: los hooks de pre-commit (black, ruff y bandit) pasan; `makemigrations --check` no detecta cambios pendientes y `manage.py check` no informa problemas.

## 2. Casos de CP-592

| Caso | Prueba | Resultado |
|---|---|---|
| CP-592 paso 1 | `test_la_base_rechaza_un_estado_invalido[Pausado]` | PASÓ |
| CP-592 paso 1 | `test_la_base_rechaza_un_estado_invalido[]` | PASÓ |
| CP-592 paso 2 | `test_la_base_acepta_cada_estado[Activo]` | PASÓ |
| CP-592 paso 2 | `test_la_base_acepta_cada_estado[Inactivo]` | PASÓ |

**Interpretación.** Los 4 casos de CP-592 pasan, incluidos los que fallaban en la fase roja. Las 7 omitidas son las mismas de las ejecuciones anteriores. El resto del proyecto no cambió.
