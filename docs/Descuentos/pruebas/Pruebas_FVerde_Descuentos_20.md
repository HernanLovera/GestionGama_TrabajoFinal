# Pruebas — Fase verde 20 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos: paso 15, herramientas |
| **Pruebas** | Todas las del proyecto; detalle de CP-520 a CP-536 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_21.md](Pruebas_FRoja_Descuentos_21.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-076). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1245** |
| Pasaron (`.`) | **1238** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

## 2. Casos del paso 15

| CP | Caso | Resultado |
|---|---|---|
| CP-520 | `test_esta_programada_a_las_cero_horas` | PASÓ |
| CP-521 | `test_quita_los_lotes_vencidos_y_lo_anuncia` | PASÓ |
| CP-522 | `test_un_lote_que_entra_en_la_anticipacion` | PASÓ |
| CP-523 | `test_sin_cambios_no_se_anuncia_nada` | PASÓ |
| CP-524 | `test_los_dados_de_baja_no_se_procesan` | PASÓ |
| CP-525 | `test_bajo_el_umbral_se_inicia_la_reposicion` | PASÓ |
| CP-526 | `test_descuentos_por_plazo_que_entran_o_salen_de_vigencia[dado_de_baja]` | PASÓ |
| CP-526 | `test_descuentos_por_plazo_que_entran_o_salen_de_vigencia[desactivado]` | PASÓ |
| CP-526 | `test_descuentos_por_plazo_que_entran_o_salen_de_vigencia[empieza]` | PASÓ |
| CP-526 | `test_descuentos_por_plazo_que_entran_o_salen_de_vigencia[en_curso]` | PASÓ |
| CP-526 | `test_descuentos_por_plazo_que_entran_o_salen_de_vigencia[termina]` | PASÓ |
| CP-527 | `test_una_falla_no_frena_a_los_demas` | PASÓ |
| CP-528 | `test_nada_se_borra_ni_se_agrega_desde_el_admin[DescPorExpiracion]` | PASÓ |
| CP-528 | `test_nada_se_borra_ni_se_agrega_desde_el_admin[DescPorPlazo]` | PASÓ |
| CP-528 | `test_nada_se_borra_ni_se_agrega_desde_el_admin[Lote]` | PASÓ |
| CP-529 | `test_los_lotes_solo_se_consultan` | PASÓ |
| CP-530 | `test_en_la_modificacion_solo_se_editan_el_nombre_y_el_porcentaje[DescPorExpiracion-editables1]` | PASÓ |
| CP-530 | `test_en_la_modificacion_solo_se_editan_el_nombre_y_el_porcentaje[DescPorPlazo-editables0]` | PASÓ |
| CP-531 | `test_la_baja_usa_la_operacion_del_modelo` | PASÓ |
| CP-532 | `test_poblar_inventario_marca_los_expirables_y_algunos_dados_de_baja` | PASÓ |
| CP-533 | `test_poblar_descuentos_por_plazo` | PASÓ |
| CP-534 | `test_poblar_descuentos_por_expiracion` | PASÓ |
| CP-535 | `test_repetir_no_duplica_y_limpiar_vuelve_a_cargar` | PASÓ |
| CP-536 | `test_limpiar_el_inventario_borra_tambien_los_descuentos` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 21 pasan. El resto del proyecto no cambió.
