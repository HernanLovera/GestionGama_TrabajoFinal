# Pruebas — Fase verde 23 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 1, clasificaciones. El mensaje de éxito nombra la clasificación entre comillas |
| **Pruebas** | Todas las del proyecto; detalle de los casos ajustados (CP-139 y CP-147) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_22.md](Pruebas_FRoja_Inventario_22.md) |
| **Cambio previo a esta ejecución** | IMPL-035, aprobado por el autor: en `views/clasificaciones.py`, los mensajes de éxito del alta y de la baja nombran la clasificación entre comillas. También los cambios de estilo (sin efecto en las pruebas). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Todo el proyecto | Casos ajustados |
|---|---|---|
| Casos ejecutados | **456** | **8** |
| Pasaron (`.`) | **444** | **8** |
| Fallaron (`F`) | **0** | **0** |
| Omitidas (`s`) | **12** | — |
| Código de salida de pytest | **0** (`OK`: todas las pruebas ejecutadas pasaron) | |

**Interpretación.** Pasan los 8 casos que fallaban en la fase roja 22. El resto no cambió: siguen pasando y se omiten las 12 integraciones con módulos todavía no implementados.

---

## 2. Resultado por prueba (casos ajustados)

| CP | Título | Prueba (y datos del caso) | Código | Resultado |
|---|---|---|---|---|
| CP-139 | Alta válida | `test_alta_valida[categoria]` | `.` | PASÓ |
| CP-139 | Alta válida | `test_alta_valida[marca]` | `.` | PASÓ |
| CP-139 | Alta válida | `test_alta_valida[modelo]` | `.` | PASÓ |
| CP-139 | Alta válida | `test_alta_valida[tamano]` | `.` | PASÓ |
| CP-147 | Confirmar la baja | `test_confirmar_baja[categoria]` | `.` | PASÓ |
| CP-147 | Confirmar la baja | `test_confirmar_baja[marca]` | `.` | PASÓ |
| CP-147 | Confirmar la baja | `test_confirmar_baja[modelo]` | `.` | PASÓ |
| CP-147 | Confirmar la baja | `test_confirmar_baja[tamano]` | `.` | PASÓ |

---

## 3. Próximo paso

Retomar el error de los filtros que no muestran una clasificación nueva sin recargar la página, con el acuerdo del autor.
