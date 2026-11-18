# Pruebas — Fase verde 25 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (modelo): el código identificador solo admite letras mayúsculas y dígitos (D-104) |
| **Pruebas** | Todas las del proyecto; detalle de los casos ajustados (CP-39 y CP-58) |
| **Documento de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_24.md](Pruebas_FRoja_Inventario_24.md) |
| **Cambio previo a esta ejecución** | IMPL-037, aprobado por el autor: el validador del código (`validar_codigo`) admite solo `A-Z` y `0-9`. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Todo el proyecto | Casos ajustados (CP-39 y CP-58) |
|---|---|---|
| Casos ejecutados | **478** | **17** |
| Pasaron (`.`) | **466** | **17** |
| Fallaron (`F`) | **0** | **0** |
| Omitidas (`s`) | **12** | — |
| Código de salida de pytest | **0** (`OK`: todas las pruebas ejecutadas pasaron) | |

**Interpretación.** Pasan los 4 casos que fallaban en la fase roja 24 (los códigos con minúsculas ahora se rechazan). El resto no cambió.

---

## 2. Resultado por prueba (casos ajustados)

| CP | Título | Prueba (y datos del caso) | Código | Resultado |
|---|---|---|---|---|
| CP-39 | Formato del código identificador | `test_formato_del_codigo[ TOR001-False]` | `.` | PASÓ |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[-False]` | `.` | PASÓ |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[7791234567890-True]` | `.` | PASÓ |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[A1-True]` | `.` | PASÓ |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[TOR 001-False]` | `.` | PASÓ |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[TOR#01-False]` | `.` | PASÓ |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[TOR-001-False]` | `.` | PASÓ |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[TOR.01-False]` | `.` | PASÓ |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[TOR001-F-False]` | `.` | PASÓ |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[TOR001-True]` | `.` | PASÓ |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[Tor001-False]` | `.` | PASÓ |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[a1-False]` | `.` | PASÓ |
| CP-39 | Formato del código identificador | `test_formato_del_codigo[tor001-False]` | `.` | PASÓ |
| CP-58 | Formato del código del fraccionado | `test_formato_del_codigo_del_fraccionado[CLV 001F]` | `.` | PASÓ |
| CP-58 | Formato del código del fraccionado | `test_formato_del_codigo_del_fraccionado[CLV#1]` | `.` | PASÓ |
| CP-58 | Formato del código del fraccionado | `test_formato_del_codigo_del_fraccionado[CLV-001F]` | `.` | PASÓ |
| CP-58 | Formato del código del fraccionado | `test_formato_del_codigo_del_fraccionado[clv001f]` | `.` | PASÓ |

---

## 3. Próximo paso

Verificación por mutación de la regla (`Pruebas_Mutacion_Inventario_7.md`).
