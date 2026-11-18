# Pruebas — Fase roja 15 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos: corrección del paso 11b, la fecha del lote se elige en un calendario (D-248) |
| **Pruebas** | `apps/descuentos/tests/test_vistas_lotes.py` (CP-449 a CP-466 y CP-472) |
| **Documento de pruebas** | [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) (sección 16: D-248, CP-461 y CP-472) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_13.md](Pruebas_FVerde_Descuentos_13.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor: la ayuda que presiona "+" envía la fecha como AAAA-MM-DD, CP-461 cambia dos datos y se agrega CP-472. La ejecución se hizo en una copia. |

---

## 1. Método

La copia tiene el código del proyecto sin cambios: la ventana pide la fecha en un campo de texto (DD/MM/AAAA) y el formulario solo acepta ese formato. Corren todas las pruebas de los lotes, porque todas las que agregan un lote envían ahora la fecha como la envía el calendario.

## 2. Resultado

| Dato (casos del paso) | Cantidad |
|---|---|
| Casos ejecutados | 41 |
| Pasaron | 26 |
| Fallaron | 15 |
| Omitidos | 0 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-449 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:agregar_lote-post]` | PASÓ | — |
| CP-449 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:aplicar_lotes-post]` | PASÓ | — |
| CP-449 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:modificar_lotes-get]` | PASÓ | — |
| CP-449 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:quitar_lote-post]` | PASÓ | — |
| CP-449 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:ver_lotes-get]` | PASÓ | — |
| CP-450 | `test_sin_el_permiso_de_ver_los_descuentos` | PASÓ | — |
| CP-451 | `test_boton_modificar_lotes_segun_el_permiso[False]` | PASÓ | — |
| CP-451 | `test_boton_modificar_lotes_segun_el_permiso[True]` | PASÓ | — |
| CP-452 | `test_sin_el_permiso_de_cargar_lotes` | PASÓ | — |
| CP-453 | `test_descuento_que_no_admite_los_lotes[dado_de_baja]` | PASÓ | — |
| CP-453 | `test_descuento_que_no_admite_los_lotes[inexistente]` | PASÓ | — |
| CP-453 | `test_descuento_que_no_admite_los_lotes[por_plazo]` | PASÓ | — |
| CP-454 | `test_sin_unidades_por_cargar_no_hay_aviso` | PASÓ | — |
| CP-454 | `test_ver_cuenta_los_lotes_y_avisa_lo_que_falta_cargar` | PASÓ | — |
| CP-455 | `test_muestra_el_producto_y_sus_lotes` | PASÓ | — |
| CP-456 | `test_sin_lotes_cargados` | PASÓ | — |
| CP-457 | `test_la_ventana_empieza_con_los_lotes_guardados` | PASÓ | — |
| CP-458 | `test_agregar_suma_el_lote_a_la_lista` | FALLÓ | `AssertionError: assert [(Decimal('30...026, 12, 21))] == [(Decimal('5'...026, 12, 21))]` |
| CP-459 | `test_agregar_con_una_fecha_que_ya_esta_suma_las_cantidades` | FALLÓ | `AssertionError: assert [(Decimal('30...026, 12, 21))] == [(Decimal('35...026, 12, 21))]` |
| CP-460 | `test_quitar_saca_el_lote_de_la_lista[guardado]` | PASÓ | — |
| CP-460 | `test_quitar_saca_el_lote_de_la_lista[nuevo]` | PASÓ | — |
| CP-460 | `test_quitar_un_lote_que_no_esta_no_cambia_la_lista` | PASÓ | — |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[-1-9-cantidad]` | FALLÓ | `AssertionError: assert {'cantidad', 'fecha'} == {'cantidad'}` |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[-9-cantidad]` | FALLÓ | `AssertionError: assert {'cantidad', 'fecha'} == {'cantidad'}` |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[0-9-cantidad]` | FALLÓ | `AssertionError: assert {'cantidad', 'fecha'} == {'cantidad'}` |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[2.5-9-cantidad]` | FALLÓ | `AssertionError: assert {'cantidad', 'fecha'} == {'cantidad'}` |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[21-9-cantidad]` | FALLÓ | `AssertionError: assert {'cantidad', 'fecha'} == {'cantidad'}` |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[5--1-fecha]` | PASÓ | — |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[5--fecha]` | PASÓ | — |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[5-2027-02-31-fecha]` | PASÓ | — |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[5-31/01/2027-fecha]` | FALLÓ | `AssertionError: assert set() == {'fecha'}` |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[abc-9-cantidad]` | FALLÓ | `AssertionError: assert {'cantidad', 'fecha'} == {'cantidad'}` |
| CP-462 | `test_valores_limite_validos[hoy]` | FALLÓ | `assert not {'fecha': ['La fecha debe tener el formato DD/MM/AAAA.']}` |
| CP-462 | `test_valores_limite_validos[peso_con_decimales]` | FALLÓ | `assert not {'fecha': ['La fecha debe tener el formato DD/MM/AAAA.']}` |
| CP-463 | `test_confirmar_guarda_los_lotes` | FALLÓ | `AssertionError: assert [(Decimal('30...026, 12, 21))] == [(Decimal('20...026, 12, 21))]` |
| CP-464 | `test_confirmar_una_lista_que_no_se_puede_guardar[faltan]` | PASÓ | — |
| CP-464 | `test_confirmar_una_lista_que_no_se_puede_guardar[sobran]` | FALLÓ | `assert 'sobran' in ' <div class="modal-fondo" hx-headers=\'{"x-csrftoken": "jkith3lxptg6gzgcvr71ordw1vmldmighurexf3144y2…` |
| CP-464 | `test_confirmar_una_lista_que_no_se_puede_guardar[vencido]` | PASÓ | — |
| CP-465 | `test_falla_inesperada_al_guardar` | FALLÓ | `AssertionError: assert [] == [{'usuario': ...: False, ...}]` |
| CP-466 | `test_sin_la_lista_de_la_ventana` | PASÓ | — |
| CP-472 | `test_la_fecha_se_elige_en_un_calendario` | FALLÓ | `assert 'type="date"' in '<input type="text" name="fecha" id="id_fecha" value="" maxlength="10" placeholder="dd/mm/aaaa" …` |

Todas las fallas se deben a la regla nueva. Las de CP-458, CP-459, CP-461 (cantidades), CP-462, CP-463, CP-464 y CP-465 ocurren porque el formulario rechaza la fecha AAAA-MM-DD, que es la que envía el calendario: la lista no cambia, o la cantidad inválida se informa junto con un error de fecha que no debería estar. En CP-461, "31/01/2027" se acepta y debería rechazarse. En CP-472, el campo de la fecha es de texto y no un calendario. Los casos que pasan no agregan lotes, o esperan un error que el sistema anterior también da: una fecha vacía, inexistente o anterior a hoy.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_14.md`).
