# Pruebas — Fase verde 16 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos: paso 11c-2, la propuesta de lotes al fraccionar |
| **Pruebas** | Todas las del proyecto; detalle de los casos del paso 11c-2 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_17.md](Pruebas_FRoja_Descuentos_17.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-071). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1156** |
| Pasaron (`.`) | **1149** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

## 2. Casos del paso 11c-2

| CP | Caso | Resultado |
|---|---|---|
| CP-268 | `test_la_propuesta_de_lotes_abre_la_carga_de_lotes` | PASÓ |
| CP-483 | `test_con_una_propuesta_lleva_a_la_ventana_de_la_propuesta` | PASÓ |
| CP-483 | `test_sin_propuesta_lleva_a_la_carga` | PASÓ |
| CP-484 | `test_la_ventana_de_la_propuesta` | PASÓ |
| CP-485 | `test_aceptar_una_propuesta_que_carga_todo[misma_fecha]` | PASÓ |
| CP-485 | `test_aceptar_una_propuesta_que_carga_todo[otra_fecha]` | PASÓ |
| CP-486 | `test_aceptar_una_propuesta_que_no_carga_todo` | PASÓ |
| CP-487 | `test_cargar_a_mano` | PASÓ |
| CP-488 | `test_acceso_a_la_propuesta[dado_de_baja]` | PASÓ |
| CP-488 | `test_acceso_a_la_propuesta[sin_permiso]` | PASÓ |
| CP-488 | `test_acceso_a_la_propuesta[sin_propuesta]` | PASÓ |
| CP-488 | `test_acceso_a_la_propuesta[sin_sesion]` | PASÓ |
| CP-489 | `test_falla_inesperada_al_aceptar` | PASÓ |
| CP-490 | `test_si_el_fraccionado_tiene_descuento_se_pide_la_carga_de_lotes[con_propuesta]` | PASÓ |
| CP-490 | `test_si_el_fraccionado_tiene_descuento_se_pide_la_carga_de_lotes[sin_propuesta]` | PASÓ |
| CP-491 | `test_cuando_no_se_abre_la_carga_de_lotes[fraccionamiento_fallido]` | PASÓ |
| CP-491 | `test_cuando_no_se_abre_la_carga_de_lotes[no_expirable]` | PASÓ |
| CP-491 | `test_cuando_no_se_abre_la_carga_de_lotes[sin_carga]` | PASÓ |
| CP-491 | `test_cuando_no_se_abre_la_carga_de_lotes[sin_descuento]` | PASÓ |
| CP-492 | `test_falla_de_descuentos_al_pedir_la_carga` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 17 pasan. El resto del proyecto no cambió.
