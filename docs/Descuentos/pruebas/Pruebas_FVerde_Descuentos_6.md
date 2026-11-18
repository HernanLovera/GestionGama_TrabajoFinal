# Pruebas — Fase verde 6 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 20/10/2026 |
| **Módulo** | Gestión de descuentos: paso 5, modificación de descuento por plazo |
| **Pruebas** | Todas las del proyecto; detalle de CP-386 a CP-397 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_7.md](Pruebas_FRoja_Descuentos_7.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-057): el formulario `DescPorPlazoModificarForm`, las vistas de la modificación con `plazo_a_modificar`, el modal de modificación, el permiso `descuentos.modificar_descuento_plazo` y el botón de modificar según el permiso. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **956** |
| Pasaron (`.`) | **947** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **9** |

## 2. Casos del paso 5

| CP | Caso | Resultado |
|---|---|---|
| CP-386 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:aplicar_editar_plazo]` | PASÓ |
| CP-386 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:confirmar_editar_plazo]` | PASÓ |
| CP-386 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:editar_plazo]` | PASÓ |
| CP-386 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:volver_editar_plazo]` | PASÓ |
| CP-387 | `test_boton_de_modificar_segun_el_permiso[False]` | PASÓ |
| CP-387 | `test_boton_de_modificar_segun_el_permiso[True]` | PASÓ |
| CP-388 | `test_sin_el_permiso_de_modificar` | PASÓ |
| CP-389 | `test_formulario_con_sus_datos_actuales` | PASÓ |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:aplicar_editar_plazo-dado_de_baja]` | PASÓ |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:aplicar_editar_plazo-inexistente]` | PASÓ |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:aplicar_editar_plazo-por_expiracion]` | PASÓ |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:confirmar_editar_plazo-dado_de_baja]` | PASÓ |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:confirmar_editar_plazo-inexistente]` | PASÓ |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:confirmar_editar_plazo-por_expiracion]` | PASÓ |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:editar_plazo-dado_de_baja]` | PASÓ |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:editar_plazo-inexistente]` | PASÓ |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:editar_plazo-por_expiracion]` | PASÓ |
| CP-391 | `test_guardar_pide_confirmacion_sin_modificar` | PASÓ |
| CP-392 | `test_cancelar_vuelve_al_formulario_con_los_cambios` | PASÓ |
| CP-393 | `test_confirmar_modifica_el_descuento` | PASÓ |
| CP-394 | `test_un_descuento_inactivo_se_modifica_y_sigue_inactivo` | PASÓ |
| CP-395 | `test_un_dato_invalido_se_informa_en_su_campo[cambios0-nombre_desc]` | PASÓ |
| CP-395 | `test_un_dato_invalido_se_informa_en_su_campo[cambios1-nombre_desc]` | PASÓ |
| CP-395 | `test_un_dato_invalido_se_informa_en_su_campo[cambios2-porcentaje_desc]` | PASÓ |
| CP-395 | `test_un_dato_invalido_se_informa_en_su_campo[cambios3-porcentaje_desc]` | PASÓ |
| CP-395 | `test_un_dato_invalido_se_informa_en_su_campo[cambios4-porcentaje_desc]` | PASÓ |
| CP-395 | `test_un_dato_invalido_se_informa_en_su_campo[cambios5-porcentaje_desc]` | PASÓ |
| CP-395 | `test_un_dato_invalido_se_informa_en_su_campo[cambios6-porcentaje_desc]` | PASÓ |
| CP-396 | `test_valores_limite_validos[cambios0-Verano 2027-1]` | PASÓ |
| CP-396 | `test_valores_limite_validos[cambios1-Verano 2027-99]` | PASÓ |
| CP-396 | `test_valores_limite_validos[cambios2-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-25]` | PASÓ |
| CP-397 | `test_falla_inesperada_al_modificar` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 7 pasan. El resto del proyecto no cambió.
