# Pruebas — Fase verde 27 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 3, alta de producto. Cobertura de los hallazgos de la verificación por mutación 8 |
| **Pruebas** | Todas las del proyecto; detalle de los casos nuevos de CP-184 y CP-192 |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 11) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_26.md](Pruebas_FRoja_Inventario_26.md) |
| **Cambio previo a esta ejecución** | Ninguno en la implementación: las reglas ya estaban implementadas (IMPL-038). Solo se agregaron los casos (IMPL-039). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Todo el proyecto | Casos nuevos |
|---|---|---|
| Casos ejecutados | **517** | **7** |
| Pasaron (`.`) | **505** | **7** |
| Fallaron (`F`) | **0** | **0** |
| Omitidas (`s`) | **12** | — |
| Código de salida de pytest | **0** (`OK`: todas las pruebas ejecutadas pasaron) | |

**Interpretación.** Con la implementación del paso 3, pasan los 7 casos que fallaban en la copia de la fase roja 26. El resto no cambió.

## 2. Resultado por prueba (casos nuevos)

| CP | Prueba (y datos del caso) | Código | Resultado |
|---|---|---|---|
| CP-184 | `test_sin_el_permiso_de_alta` | `.` | PASÓ |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios9-cod_fraccionable]` | `.` | PASÓ |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios10-cod_fraccionable]` | `.` | PASÓ |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios11-cant_paquete]` | `.` | PASÓ |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios12-precio_compra]` | `.` | PASÓ |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios13-cant_reposicion]` | `.` | PASÓ |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios14-cant_stock]` | `.` | PASÓ |

**Próximo paso:** repetir las siete mutaciones con los casos nuevos (`Pruebas_Mutacion_Inventario_9.md`).
