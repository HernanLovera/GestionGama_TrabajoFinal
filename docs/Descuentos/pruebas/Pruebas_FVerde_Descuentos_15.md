# Pruebas — Fase verde 15 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos: paso 11c-1, la carga automática de los lotes |
| **Pruebas** | Todas las del proyecto; detalle de los casos del paso 11c-1 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_16.md](Pruebas_FRoja_Descuentos_16.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-070). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1137** |
| Pasaron (`.`) | **1129** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **8** |

## 2. Casos del paso 11c-1

| CP | Caso | Resultado |
|---|---|---|
| CP-427 | `test_confirmar_registra_el_descuento` | PASÓ |
| CP-429 | `test_valores_limite_validos[cambios0]` | PASÓ |
| CP-429 | `test_valores_limite_validos[cambios1]` | PASÓ |
| CP-429 | `test_valores_limite_validos[cambios2]` | PASÓ |
| CP-429 | `test_valores_limite_validos[cambios3]` | PASÓ |
| CP-431 | `test_despues_del_paquete_se_pide_el_del_fraccionado[cancelar]` | PASÓ |
| CP-431 | `test_despues_del_paquete_se_pide_el_del_fraccionado[confirmar]` | PASÓ |
| CP-432 | `test_fraccionado_que_ya_tiene_descuento` | PASÓ |
| CP-435 | `test_con_stock_se_abre_la_carga_de_lotes` | PASÓ |
| CP-441 | `test_confirmar_registra_el_descuento` | PASÓ |
| CP-442 | `test_un_producto_con_su_descuento_dado_de_baja_admite_otro` | PASÓ |
| CP-444 | `test_valores_limite_validos[cambios0]` | PASÓ |
| CP-444 | `test_valores_limite_validos[cambios1]` | PASÓ |
| CP-444 | `test_valores_limite_validos[cambios2]` | PASÓ |
| CP-444 | `test_valores_limite_validos[cambios3]` | PASÓ |
| CP-447 | `test_con_stock_se_abre_la_carga_de_lotes[empaquetado]` | PASÓ |
| CP-447 | `test_con_stock_se_abre_la_carga_de_lotes[fraccionable]` | PASÓ |
| CP-476 | `test_con_unidades_por_cargar_devuelve_la_ventana` | PASÓ |
| CP-476 | `test_cuando_no_corresponde_no_hay_ventana[dado_de_baja]` | PASÓ |
| CP-476 | `test_cuando_no_corresponde_no_hay_ventana[sin_descuento]` | PASÓ |
| CP-476 | `test_cuando_no_corresponde_no_hay_ventana[sin_permiso]` | PASÓ |
| CP-476 | `test_cuando_no_corresponde_no_hay_ventana[todo_cargado]` | PASÓ |
| CP-477 | `test_la_ventana_automatica_no_se_puede_cerrar` | PASÓ |
| CP-478 | `test_la_ventana_sigue_siendo_automatica` | PASÓ |
| CP-479 | `test_acceso_a_la_carga_automatica[dado_de_baja]` | PASÓ |
| CP-479 | `test_acceso_a_la_carga_automatica[por_plazo]` | PASÓ |
| CP-479 | `test_acceso_a_la_carga_automatica[sin_permiso]` | PASÓ |
| CP-479 | `test_acceso_a_la_carga_automatica[sin_sesion]` | PASÓ |
| CP-480 | `test_confirmar_la_carga_automatica` | PASÓ |
| CP-481 | `test_sin_el_permiso_de_cargar_lotes_sigue_como_antes[empaquetado]` | PASÓ |
| CP-481 | `test_sin_el_permiso_de_cargar_lotes_sigue_como_antes[fraccionable]` | PASÓ |
| CP-482 | `test_sin_el_permiso_de_cargar_lotes_recarga` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 16 pasan. El resto del proyecto no cambió.
