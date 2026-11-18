# Pruebas — Fase verde 5 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 20/10/2026 |
| **Módulo** | Gestión de descuentos: paso 4, alta de descuento por plazo |
| **Pruebas** | Todas las del proyecto; detalle de CP-370 a CP-385 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_6.md](Pruebas_FRoja_Descuentos_6.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-055): el formulario `DescPorPlazoForm`, las vistas del alta y la de seleccionar un producto, sus plantillas, el permiso `descuentos.alta_descuento_plazo` y los mensajes arriba de la lista de descuentos. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **924** |
| Pasaron (`.`) | **915** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **9** |

## 2. Casos del paso 4

| CP | Caso | Resultado |
|---|---|---|
| CP-370 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:agregar_plazo-get]` | PASÓ |
| CP-370 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:aplicar_plazo-post]` | PASÓ |
| CP-370 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:buscar_producto_plazo-get]` | PASÓ |
| CP-370 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:confirmar_plazo-post]` | PASÓ |
| CP-370 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:seleccionar_producto_plazo-post]` | PASÓ |
| CP-370 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:volver_plazo-post]` | PASÓ |
| CP-371 | `test_boton_de_alta_segun_el_permiso[False]` | PASÓ |
| CP-371 | `test_boton_de_alta_segun_el_permiso[True]` | PASÓ |
| CP-372 | `test_sin_el_permiso_de_alta` | PASÓ |
| CP-373 | `test_formulario_vacio` | PASÓ |
| CP-374 | `test_buscar_productos[-esperados4]` | PASÓ |
| CP-374 | `test_buscar_productos[TORNILLOS-esperados1]` | PASÓ |
| CP-374 | `test_buscar_productos[cemento-esperados3]` | PASÓ |
| CP-374 | `test_buscar_productos[tor00-esperados2]` | PASÓ |
| CP-374 | `test_buscar_productos[tornillos-esperados0]` | PASÓ |
| CP-375 | `test_hasta_ocho_sugerencias` | PASÓ |
| CP-376 | `test_seleccionar_agrega_el_producto_a_la_lista` | PASÓ |
| CP-377 | `test_seleccionar_un_producto_que_no_existe[dado_de_baja]` | PASÓ |
| CP-377 | `test_seleccionar_un_producto_que_no_existe[inexistente]` | PASÓ |
| CP-378 | `test_seleccionar_un_producto_que_ya_esta_en_la_lista` | PASÓ |
| CP-379 | `test_guardar_pide_confirmacion_sin_registrar` | PASÓ |
| CP-380 | `test_cancelar_vuelve_al_formulario_con_los_datos` | PASÓ |
| CP-381 | `test_confirmar_registra_el_descuento` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios0-nombre_desc]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios1-nombre_desc]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios10-fecha_inicio]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios11-fecha_inicio]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios12-fecha_inicio]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios13-fecha_inicio]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios14-fecha_inicio]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios15-fecha_inicio]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios16-fecha_finalizacion]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios17-fecha_finalizacion]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios18-productos]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios2-porcentaje_desc]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios3-porcentaje_desc]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios4-porcentaje_desc]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios5-porcentaje_desc]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios6-porcentaje_desc]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios7-fecha_inicio]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios8-fecha_inicio]` | PASÓ |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios9-fecha_inicio]` | PASÓ |
| CP-383 | `test_valores_limite_validos[cambios0-guardado0]` | PASÓ |
| CP-383 | `test_valores_limite_validos[cambios1-guardado1]` | PASÓ |
| CP-383 | `test_valores_limite_validos[cambios2-guardado2]` | PASÓ |
| CP-383 | `test_valores_limite_validos[cambios3-guardado3]` | PASÓ |
| CP-383 | `test_valores_limite_validos[cambios4-guardado4]` | PASÓ |
| CP-383 | `test_valores_limite_validos[cambios5-guardado5]` | PASÓ |
| CP-383 | `test_valores_limite_validos[cambios6-guardado6]` | PASÓ |
| CP-384 | `test_al_confirmar_un_producto_ya_no_es_valido[dado_de_baja]` | PASÓ |
| CP-384 | `test_al_confirmar_un_producto_ya_no_es_valido[inexistente]` | PASÓ |
| CP-385 | `test_falla_inesperada_al_registrar` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 6 pasan. El resto del proyecto no cambió.
