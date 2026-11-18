# Pruebas — Fase verde 8 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de descuentos: paso 7, baja de descuento por plazo |
| **Pruebas** | Todas las del proyecto; detalle de CP-408 a CP-415 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_9.md](Pruebas_FRoja_Descuentos_9.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-059): las vistas `baja_plazo` y `aplicar_baja_plazo` con `plazo_a_dar_de_baja`, la ventana de aviso común (`templates/partials/_modal_aviso.html`), el permiso `descuentos.baja_descuento_plazo` y el botón de baja según el permiso. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **993** |
| Pasaron (`.`) | **984** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **9** |

## 2. Casos del paso 7

| CP | Caso | Resultado |
|---|---|---|
| CP-408 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:aplicar_baja_plazo-post]` | PASÓ |
| CP-408 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:baja_plazo-get]` | PASÓ |
| CP-409 | `test_boton_de_baja_segun_el_permiso[False]` | PASÓ |
| CP-409 | `test_boton_de_baja_segun_el_permiso[True]` | PASÓ |
| CP-410 | `test_sin_el_permiso_de_baja` | PASÓ |
| CP-411 | `test_pedir_la_baja_muestra_la_confirmacion[dos-a 2 productos.]` | PASÓ |
| CP-411 | `test_pedir_la_baja_muestra_la_confirmacion[un_producto-a 1 producto.]` | PASÓ |
| CP-412 | `test_confirmar_da_de_baja_el_descuento` | PASÓ |
| CP-413 | `test_un_descuento_inactivo_tambien_se_da_de_baja` | PASÓ |
| CP-414 | `test_descuento_que_no_se_puede_dar_de_baja[confirmar-dado_de_baja]` | PASÓ |
| CP-414 | `test_descuento_que_no_se_puede_dar_de_baja[confirmar-inexistente]` | PASÓ |
| CP-414 | `test_descuento_que_no_se_puede_dar_de_baja[confirmar-por_expiracion]` | PASÓ |
| CP-414 | `test_descuento_que_no_se_puede_dar_de_baja[pedir-dado_de_baja]` | PASÓ |
| CP-414 | `test_descuento_que_no_se_puede_dar_de_baja[pedir-inexistente]` | PASÓ |
| CP-414 | `test_descuento_que_no_se_puede_dar_de_baja[pedir-por_expiracion]` | PASÓ |
| CP-415 | `test_falla_inesperada_al_dar_de_baja` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 9 pasan. El resto del proyecto no cambió.
