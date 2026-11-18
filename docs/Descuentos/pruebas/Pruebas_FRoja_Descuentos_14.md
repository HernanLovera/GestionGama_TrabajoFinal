# Pruebas — Fase roja 14 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos: paso 11b, ver y modificar los lotes (CU-97 y CU-91 a mano) |
| **Pruebas** | `apps/descuentos/tests/test_vistas_lotes.py` (CP-449 a CP-466) |
| **Documento de pruebas** | [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) (sección 16) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_12.md](Pruebas_FVerde_Descuentos_12.md); antes, la corrección general de la sesión ([Pruebas_FVerde_General_1.md](../../general/pruebas/Pruebas_FVerde_General_1.md)) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

La gestión de lotes ya tenía una implementación anterior (`gestionar_lotes`, `confirmar_lotes`, `volver_lotes` y `aplicar_lotes`, con la lista armada en el navegador). En una copia se agregaron como piezas vacías las URL nuevas (`ver_lotes`, `modificar_lotes`, `agregar_lote` y `quitar_lote`) y se vació `aplicar_lotes`: devuelven una respuesta vacía, sin control de sesión. La pestaña por expiración se dejó como estaba: su botón "Ver (N)" abre la gestión anterior y no tiene el aviso de unidades por cargar.

## 2. Resultado

| Dato (casos del paso) | Cantidad |
|---|---|
| Casos ejecutados | 40 |
| Pasaron | 2 |
| Fallaron | 38 |
| Omitidos | 0 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-449 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:agregar_lote-post]` | FALLÓ | `assert 200 == 302` |
| CP-449 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:aplicar_lotes-post]` | FALLÓ | `assert 200 == 302` |
| CP-449 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:modificar_lotes-get]` | FALLÓ | `assert 200 == 302` |
| CP-449 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:quitar_lote-post]` | FALLÓ | `assert 200 == 302` |
| CP-449 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:ver_lotes-get]` | FALLÓ | `assert 200 == 302` |
| CP-450 | `test_sin_el_permiso_de_ver_los_descuentos` | FALLÓ | `AssertionError: assert 'no tiene acceso' in ''` |
| CP-451 | `test_boton_modificar_lotes_segun_el_permiso[False]` | PASÓ | — |
| CP-451 | `test_boton_modificar_lotes_segun_el_permiso[True]` | FALLÓ | `AssertionError: assert ('/descuentos/expiracion/7/lotes/modificar/' in '') is True` |
| CP-452 | `test_sin_el_permiso_de_cargar_lotes` | FALLÓ | `assert 'no tiene acceso' in ''` |
| CP-453 | `test_descuento_que_no_admite_los_lotes[dado_de_baja]` | FALLÓ | `assert 'no existe' in ''` |
| CP-453 | `test_descuento_que_no_admite_los_lotes[inexistente]` | FALLÓ | `assert 'no existe' in ''` |
| CP-453 | `test_descuento_que_no_admite_los_lotes[por_plazo]` | FALLÓ | `assert 'no existe' in ''` |
| CP-454 | `test_sin_unidades_por_cargar_no_hay_aviso` | PASÓ | — |
| CP-454 | `test_ver_cuenta_los_lotes_y_avisa_lo_que_falta_cargar` | FALLÓ | `assert '/descuentos/expiracion/16/lotes/ver/' in ' <!doctype html> <html lang="es" data-tema="oscuro" data-url-tema="/te…` |
| CP-455 | `test_muestra_el_producto_y_sus_lotes` | FALLÓ | `AssertionError: latex interior 4 l` |
| CP-456 | `test_sin_lotes_cargados` | FALLÓ | `AssertionError: assert 'no tiene lotes cargados' in ''` |
| CP-457 | `test_la_ventana_empieza_con_los_lotes_guardados` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-458 | `test_agregar_suma_el_lote_a_la_lista` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-459 | `test_agregar_con_una_fecha_que_ya_esta_suma_las_cantidades` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-460 | `test_quitar_saca_el_lote_de_la_lista[guardado]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-460 | `test_quitar_saca_el_lote_de_la_lista[nuevo]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-460 | `test_quitar_un_lote_que_no_esta_no_cambia_la_lista` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[-1-9-cantidad]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[-9-cantidad]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[0-9-cantidad]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[2.5-9-cantidad]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[21-9-cantidad]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[5--1-fecha]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[5--fecha]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[5-2027-01-31-fecha]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[5-31/02/2027-fecha]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-461 | `test_un_lote_invalido_se_informa_en_su_campo[abc-9-cantidad]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-462 | `test_valores_limite_validos[hoy]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-462 | `test_valores_limite_validos[peso_con_decimales]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-463 | `test_confirmar_guarda_los_lotes` | FALLÓ | `AssertionError: assert [(Decimal('30...026, 12, 21))] == [(Decimal('20...026, 12, 21))]` |
| CP-464 | `test_confirmar_una_lista_que_no_se_puede_guardar[faltan]` | FALLÓ | `assert 'faltan cargar 20 unidades' in ''` |
| CP-464 | `test_confirmar_una_lista_que_no_se_puede_guardar[sobran]` | FALLÓ | `assert 'sobran' in ''` |
| CP-464 | `test_confirmar_una_lista_que_no_se_puede_guardar[vencido]` | FALLÓ | `assert 'anterior a hoy' in ''` |
| CP-465 | `test_falla_inesperada_al_guardar` | FALLÓ | `AssertionError: assert [] == [{'usuario': ...: False, ...}]` |
| CP-466 | `test_sin_la_lista_de_la_ventana` | FALLÓ | `assert 'vuelva a abrir' in ''` |

Los dos casos que pasan lo hacen sin la implementación nueva: son de "no ocurre" o de lo que ya existía. Sin el permiso de cargar lotes no aparece "Modificar lotes" (CP-451; la ventana vacía no tiene nada), y con todas las unidades cargadas la tabla muestra "Ver (2)" sin aviso (CP-454; la tabla anterior ya contaba los lotes). Sus casos complementarios (con el permiso, con unidades por cargar) sí fallan, y las reglas se verifican además con la mutación.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_13.md`).
