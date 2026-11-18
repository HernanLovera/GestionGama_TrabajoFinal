# Pruebas — Fase verde 38 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 25/10/2026 |
| **Módulo** | Gestión de inventario: historial de cambios del producto |
| **Pruebas** | Todas las del proyecto; detalle de CP-537 a CP-549 |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_37.md](Pruebas_FRoja_Inventario_37.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-077). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1264** |
| Pasaron (`.`) | **1257** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

## 2. Casos del historial

| CP | Caso | Resultado |
|---|---|---|
| CP-537 | `test_el_alta_registra_el_estado_inicial` | PASÓ |
| CP-538 | `test_el_alta_de_un_fraccionable_registra_los_dos` | PASÓ |
| CP-539 | `test_modificar_registra_el_estado_nuevo[nombre]` | PASÓ |
| CP-539 | `test_modificar_registra_el_estado_nuevo[precio]` | PASÓ |
| CP-539 | `test_modificar_registra_el_estado_nuevo[reposicion]` | PASÓ |
| CP-540 | `test_modificar_una_clasificacion_registra_el_nombre` | PASÓ |
| CP-541 | `test_lo_que_hereda_el_fraccionado_tambien_se_registra[marca]` | PASÓ |
| CP-541 | `test_lo_que_hereda_el_fraccionado_tambien_se_registra[nombre]` | PASÓ |
| CP-541 | `test_lo_que_hereda_el_fraccionado_tambien_se_registra[precio]` | PASÓ |
| CP-541 | `test_lo_que_hereda_el_fraccionado_tambien_se_registra[reposicion]` | PASÓ |
| CP-542 | `test_modificar_sin_cambios_no_registra` | PASÓ |
| CP-543 | `test_modificar_el_umbral_registra` | PASÓ |
| CP-544 | `test_modificar_el_fraccionado_registra_solo_el_fraccionado` | PASÓ |
| CP-545 | `test_modificar_la_formula_registra_los_precios_que_cambian` | PASÓ |
| CP-546 | `test_el_stock_y_la_baja_no_se_registran` | PASÓ |
| CP-547 | `test_si_falla_el_registro_no_se_guarda_nada` | PASÓ |
| CP-548 | `test_la_baja_conserva_el_historial` | PASÓ |
| CP-549 | `test_poblar_inventario_registra_el_alta_de_cada_producto` | PASÓ |
| CP-550 | `test_el_historial_se_consulta_en_el_admin` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 37 pasan. El resto del proyecto no cambió.
