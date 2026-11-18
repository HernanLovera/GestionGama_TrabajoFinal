# Pruebas — Fase verde 14 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos: corrección del paso 11b, la fecha del lote en un calendario |
| **Pruebas** | Todas las del proyecto; detalle de CP-449 a CP-466 y CP-472 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_15.md](Pruebas_FRoja_Descuentos_15.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-068). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1118** |
| Pasaron (`.`) | **1108** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **10** |

## 2. Casos de los lotes

| CP | Caso | Resultado |
|---|---|---|
| CP-449 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:agregar_lote-post]` | PASÓ |
| CP-449 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:aplicar_lotes-post]` | PASÓ |
| CP-449 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:modificar_lotes-get]` | PASÓ |
| CP-449 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:quitar_lote-post]` | PASÓ |
| CP-449 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:ver_lotes-get]` | PASÓ |
| CP-450 | `test_sin_el_permiso_de_ver_los_descuentos` | PASÓ |
| CP-451 | `test_boton_modificar_lotes_segun_el_permiso[False]` | PASÓ |
| CP-451 | `test_boton_modificar_lotes_segun_el_permiso[True]` | PASÓ |
| CP-452 | `test_sin_el_permiso_de_cargar_lotes` | PASÓ |
| CP-453 | `test_descuento_que_no_admite_los_lotes[dado_de_baja]` | PASÓ |
| CP-453 | `test_descuento_que_no_admite_los_lotes[inexistente]` | PASÓ |
| CP-453 | `test_descuento_que_no_admite_los_lotes[por_plazo]` | PASÓ |
| CP-454 | `test_sin_unidades_por_cargar_no_hay_aviso` | PASÓ |
| CP-454 | `test_ver_cuenta_los_lotes_y_avisa_lo_que_falta_cargar` | PASÓ |
| CP-455 | `test_muestra_el_producto_y_sus_lotes` | PASÓ |
| CP-456 | `test_sin_lotes_cargados` | PASÓ |
| CP-457 | `test_la_ventana_empieza_con_los_lotes_guardados` | PASÓ |
| CP-458 | `test_agregar_suma_el_lote_a_la_lista` | PASÓ |
| CP-459 | `test_agregar_con_una_fecha_que_ya_esta_suma_las_cantidades` | PASÓ |
| CP-460 | `test_quitar_saca_el_lote_de_la_lista[guardado]` | PASÓ |
| CP-460 | `test_quitar_saca_el_lote_de_la_lista[nuevo]` | PASÓ |
| CP-460 | `test_quitar_un_lote_que_no_esta_no_cambia_la_lista` | PASÓ |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[-1-9-cantidad]` | PASÓ |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[-9-cantidad]` | PASÓ |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[0-9-cantidad]` | PASÓ |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[2.5-9-cantidad]` | PASÓ |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[21-9-cantidad]` | PASÓ |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[5--1-fecha]` | PASÓ |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[5--fecha]` | PASÓ |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[5-2027-02-31-fecha]` | PASÓ |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[5-31/01/2027-fecha]` | PASÓ |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[abc-9-cantidad]` | PASÓ |
| CP-462 | `test_valores_limite_validos[hoy]` | PASÓ |
| CP-462 | `test_valores_limite_validos[peso_con_decimales]` | PASÓ |
| CP-463 | `test_confirmar_guarda_los_lotes` | PASÓ |
| CP-464 | `test_confirmar_una_lista_que_no_se_puede_guardar[faltan]` | PASÓ |
| CP-464 | `test_confirmar_una_lista_que_no_se_puede_guardar[sobran]` | PASÓ |
| CP-464 | `test_confirmar_una_lista_que_no_se_puede_guardar[vencido]` | PASÓ |
| CP-465 | `test_falla_inesperada_al_guardar` | PASÓ |
| CP-466 | `test_sin_la_lista_de_la_ventana` | PASÓ |
| CP-472 | `test_la_fecha_se_elige_en_un_calendario` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 15 pasan. El resto del proyecto no cambió.
