# Pruebas — Fase verde 7 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de descuentos: paso 6, activar y desactivar un descuento por plazo |
| **Pruebas** | Todas las del proyecto; detalle de CP-398 a CP-407 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_8.md](Pruebas_FRoja_Descuentos_8.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-058): la vista `cambiar_estado_plazo`, el permiso `descuentos.act_desac_descuento` y los botones de activar y desactivar según el permiso. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **977** |
| Pasaron (`.`) | **968** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **9** |

## 2. Casos del paso 6

| CP | Caso | Resultado |
|---|---|---|
| CP-398 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:activar_plazo]` | PASÓ |
| CP-398 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:desactivar_plazo]` | PASÓ |
| CP-399 | `test_botones_segun_el_permiso[False]` | PASÓ |
| CP-399 | `test_botones_segun_el_permiso[True]` | PASÓ |
| CP-400 | `test_sin_el_permiso[descuentos:activar_plazo]` | PASÓ |
| CP-400 | `test_sin_el_permiso[descuentos:desactivar_plazo]` | PASÓ |
| CP-401 | `test_solo_se_puede_presionar_el_boton_que_corresponde[False]` | PASÓ |
| CP-401 | `test_solo_se_puede_presionar_el_boton_que_corresponde[True]` | PASÓ |
| CP-402 | `test_desactivar_un_descuento_activo` | PASÓ |
| CP-403 | `test_activar_un_descuento_cuyo_plazo_incluye_hoy` | PASÓ |
| CP-404 | `test_activar_un_descuento_cuyo_plazo_todavia_no_empieza` | PASÓ |
| CP-405 | `test_descuento_que_no_existe[descuentos:activar_plazo-dado_de_baja]` | PASÓ |
| CP-405 | `test_descuento_que_no_existe[descuentos:activar_plazo-inexistente]` | PASÓ |
| CP-405 | `test_descuento_que_no_existe[descuentos:activar_plazo-por_expiracion]` | PASÓ |
| CP-405 | `test_descuento_que_no_existe[descuentos:desactivar_plazo-dado_de_baja]` | PASÓ |
| CP-405 | `test_descuento_que_no_existe[descuentos:desactivar_plazo-inexistente]` | PASÓ |
| CP-405 | `test_descuento_que_no_existe[descuentos:desactivar_plazo-por_expiracion]` | PASÓ |
| CP-406 | `test_el_descuento_ya_tiene_ese_estado[descuentos:activar_plazo-Activo-ya est\xe1 activo]` | PASÓ |
| CP-406 | `test_el_descuento_ya_tiene_ese_estado[descuentos:desactivar_plazo-Inactivo-ya est\xe1 inactivo]` | PASÓ |
| CP-407 | `test_falla_inesperada[descuentos:activar_plazo-Activaci\xf3n de descuento por plazo-no se pudo activar]` | PASÓ |
| CP-407 | `test_falla_inesperada[descuentos:desactivar_plazo-Desactivaci\xf3n de descuento por plazo-no se pudo desactivar]` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 8 pasan. El resto del proyecto no cambió.
