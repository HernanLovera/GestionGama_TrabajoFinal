# Pruebas — Fase verde 30 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 5, umbral mínimo. Caso límite de la pregunta por la reposición |
| **Pruebas** | Todas las del proyecto; detalle de CP-224 |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 13) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_29.md](Pruebas_FRoja_Inventario_29.md) |
| **Cambio previo a esta ejecución** | Ninguno en la implementación: la regla ya estaba implementada (IMPL-041). Solo se amplió CP-224 (IMPL-042). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **601** |
| Pasaron (`.`) | **588** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **13** |
| Código de salida de pytest | **0** (`OK`: todas las pruebas ejecutadas pasaron) |

## 2. Resultado de CP-224

| CP | Prueba (y datos del caso) | Código | Resultado |
|---|---|---|---|
| CP-224 | `test_confirmar_sin_quedar_por_debajo_del_umbral[30]` | `.` | PASÓ |
| CP-224 | `test_confirmar_sin_quedar_por_debajo_del_umbral[40]` | `.` | PASÓ |

**Interpretación.** El caso nuevo, que fallaba en la copia de la fase roja 29, pasa con la implementación del paso 5. El resto no cambió.
