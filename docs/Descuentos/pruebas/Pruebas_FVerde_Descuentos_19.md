# Pruebas — Fase verde 19 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos: paso 14, baja de descuento por expiración |
| **Pruebas** | Todas las del proyecto; detalle de CP-507 a CP-519 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_20.md](Pruebas_FRoja_Descuentos_20.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-075). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1221** |
| Pasaron (`.`) | **1214** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

## 2. Casos del paso 14

| CP | Caso | Resultado |
|---|---|---|
| CP-507 | `test_un_lote_vencido_no_se_elimina_ni_descuenta_stock` | PASÓ |
| CP-508 | `test_sus_lotes_no_se_descuentan` | PASÓ |
| CP-509 | `test_sus_lotes_no_afectan_al_sistema[aplicar]` | PASÓ |
| CP-509 | `test_sus_lotes_no_afectan_al_sistema[cargar]` | PASÓ |
| CP-509 | `test_sus_lotes_no_afectan_al_sistema[fraccionar]` | PASÓ |
| CP-509 | `test_sus_lotes_no_afectan_al_sistema[precio]` | PASÓ |
| CP-509 | `test_sus_lotes_no_afectan_al_sistema[vender]` | PASÓ |
| CP-510 | `test_un_descuento_nuevo_del_producto_no_cuenta_sus_lotes` | PASÓ |
| CP-511 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:aplicar_baja_expiracion-post]` | PASÓ |
| CP-511 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:baja_expiracion-get]` | PASÓ |
| CP-512 | `test_boton_de_baja_segun_el_permiso[False]` | PASÓ |
| CP-512 | `test_boton_de_baja_segun_el_permiso[True]` | PASÓ |
| CP-513 | `test_sin_el_permiso_de_baja` | PASÓ |
| CP-514 | `test_pedir_la_baja_muestra_la_confirmacion` | PASÓ |
| CP-515 | `test_confirmar_da_de_baja_el_descuento` | PASÓ |
| CP-516 | `test_un_descuento_inactivo_tambien_se_da_de_baja` | PASÓ |
| CP-517 | `test_descuento_que_no_se_puede_dar_de_baja[descuentos:aplicar_baja_expiracion-dado_de_baja]` | PASÓ |
| CP-517 | `test_descuento_que_no_se_puede_dar_de_baja[descuentos:aplicar_baja_expiracion-inexistente]` | PASÓ |
| CP-517 | `test_descuento_que_no_se_puede_dar_de_baja[descuentos:aplicar_baja_expiracion-por_plazo]` | PASÓ |
| CP-517 | `test_descuento_que_no_se_puede_dar_de_baja[descuentos:baja_expiracion-dado_de_baja]` | PASÓ |
| CP-517 | `test_descuento_que_no_se_puede_dar_de_baja[descuentos:baja_expiracion-inexistente]` | PASÓ |
| CP-517 | `test_descuento_que_no_se_puede_dar_de_baja[descuentos:baja_expiracion-por_plazo]` | PASÓ |
| CP-518 | `test_falla_inesperada_al_dar_de_baja` | PASÓ |
| CP-519 | `test_despues_de_la_baja_sus_lotes_no_cuentan` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 20 pasan. El resto del proyecto no cambió.
