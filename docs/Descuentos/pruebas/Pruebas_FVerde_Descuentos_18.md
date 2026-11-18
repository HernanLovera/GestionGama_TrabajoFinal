# Pruebas — Fase verde 18 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos: paso 13, modificar descuento por expiración |
| **Pruebas** | Todas las del proyecto; detalle de CP-495 a CP-506 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_19.md](Pruebas_FRoja_Descuentos_19.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-074). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1197** |
| Pasaron (`.`) | **1190** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

## 2. Casos del paso 13

| CP | Caso | Resultado |
|---|---|---|
| CP-495 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:aplicar_editar_expiracion]` | PASÓ |
| CP-495 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:confirmar_editar_expiracion]` | PASÓ |
| CP-495 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:editar_expiracion]` | PASÓ |
| CP-495 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:volver_editar_expiracion]` | PASÓ |
| CP-496 | `test_boton_de_modificar_segun_el_permiso[False]` | PASÓ |
| CP-496 | `test_boton_de_modificar_segun_el_permiso[True]` | PASÓ |
| CP-497 | `test_sin_el_permiso_de_modificar` | PASÓ |
| CP-498 | `test_formulario_con_sus_datos_actuales` | PASÓ |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:aplicar_editar_expiracion-dado_de_baja]` | PASÓ |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:aplicar_editar_expiracion-inexistente]` | PASÓ |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:aplicar_editar_expiracion-por_plazo]` | PASÓ |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:confirmar_editar_expiracion-dado_de_baja]` | PASÓ |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:confirmar_editar_expiracion-inexistente]` | PASÓ |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:confirmar_editar_expiracion-por_plazo]` | PASÓ |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:editar_expiracion-dado_de_baja]` | PASÓ |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:editar_expiracion-inexistente]` | PASÓ |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:editar_expiracion-por_plazo]` | PASÓ |
| CP-500 | `test_guardar_pide_confirmacion_sin_modificar` | PASÓ |
| CP-501 | `test_cancelar_vuelve_al_formulario_con_los_cambios` | PASÓ |
| CP-502 | `test_confirmar_modifica_el_descuento` | PASÓ |
| CP-503 | `test_si_cambia_el_estado_se_avisa[deja_de_aplicarse]` | PASÓ |
| CP-503 | `test_si_cambia_el_estado_se_avisa[pasa_a_aplicarse]` | PASÓ |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios0-nombre_desc]` | PASÓ |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios1-nombre_desc]` | PASÓ |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios10-dias_anticipacion]` | PASÓ |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios2-porcentaje_desc]` | PASÓ |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios3-porcentaje_desc]` | PASÓ |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios4-porcentaje_desc]` | PASÓ |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios5-porcentaje_desc]` | PASÓ |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios6-porcentaje_desc]` | PASÓ |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios7-dias_anticipacion]` | PASÓ |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios8-dias_anticipacion]` | PASÓ |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios9-dias_anticipacion]` | PASÓ |
| CP-505 | `test_valores_limite_validos[cambios0-esperado0]` | PASÓ |
| CP-505 | `test_valores_limite_validos[cambios1-esperado1]` | PASÓ |
| CP-505 | `test_valores_limite_validos[cambios2-esperado2]` | PASÓ |
| CP-505 | `test_valores_limite_validos[cambios3-esperado3]` | PASÓ |
| CP-506 | `test_falla_inesperada_al_modificar` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 19 pasan. El resto del proyecto no cambió.
