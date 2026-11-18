# Pruebas — Fase verde 17 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos: corrección del paso 11c-2, la propuesta con dos decimales |
| **Pruebas** | Todas las del proyecto; detalle de CP-493 y CP-494 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_18.md](Pruebas_FRoja_Descuentos_18.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-072). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1159** |
| Pasaron (`.`) | **1152** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

## 2. Casos de la corrección

| CP | Caso | Resultado |
|---|---|---|
| CP-493 | `test_la_propuesta_tiene_dos_decimales_como_mucho` | PASÓ |
| CP-494 | `test_un_lote_del_paquete_que_se_descuenta_entero[carga_todo]` | PASÓ |
| CP-494 | `test_un_lote_del_paquete_que_se_descuenta_entero[faltan_unidades]` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 18 pasan. El resto del proyecto no cambió.
