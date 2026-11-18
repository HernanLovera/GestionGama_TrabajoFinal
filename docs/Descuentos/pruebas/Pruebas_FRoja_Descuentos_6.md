# Pruebas — Fase roja 6 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 20/10/2026 |
| **Módulo** | Gestión de descuentos: paso 4, alta de descuento por plazo (CU-87) |
| **Pruebas** | `apps/descuentos/tests/test_vistas_alta_plazo.py` (CP-370 a CP-385) |
| **Documento de pruebas** | [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) (secciones 4 a 6) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_4.md](Pruebas_FVerde_Descuentos_4.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

El alta ya tenía una implementación anterior (con los nombres del modelo viejo). Para ver cada prueba fallar por su regla, en una copia se vaciaron sus vistas (`agregar_plazo`, `buscar_producto_plazo`, `confirmar_plazo`, `volver_plazo` y `aplicar_plazo`, incluido su control de sesión) y se agregó vacía la nueva `seleccionar_producto_plazo` (D-195): devuelven una respuesta vacía.

Al implementar apareció un error en la ayuda de las pruebas `formulario()`: su parámetro se llamaba igual que el dato `productos`, y el caso "sin productos" no podía armarse. Se le cambió el nombre (no cambia qué se prueba) y esta ejecución se repitió con la prueba corregida.

## 2. Resultado

| Dato | Cantidad |
|---|---|
| Casos ejecutados | 52 |
| Pasaron | 2 |
| Fallaron | 50 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-370 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:agregar_plazo-get]` | FALLÓ | `assert 200 == 302` |
| CP-370 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:aplicar_plazo-post]` | FALLÓ | `assert 200 == 302` |
| CP-370 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:buscar_producto_plazo-get]` | FALLÓ | `assert 200 == 302` |
| CP-370 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:confirmar_plazo-post]` | FALLÓ | `assert 200 == 302` |
| CP-370 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:seleccionar_producto_plazo-post]` | FALLÓ | `assert 200 == 302` |
| CP-370 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:volver_plazo-post]` | FALLÓ | `assert 200 == 302` |
| CP-371 | `test_boton_de_alta_segun_el_permiso[False]` | FALLÓ | `assert ('/descuentos/plazo/agregar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tem…` |
| CP-371 | `test_boton_de_alta_segun_el_permiso[True]` | PASÓ | — |
| CP-372 | `test_sin_el_permiso_de_alta` | FALLÓ | `AssertionError: assert 'no tiene acceso' in ''` |
| CP-373 | `test_formulario_vacio` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-374 | `test_buscar_productos[-esperados4]` | PASÓ | — |
| CP-374 | `test_buscar_productos[TORNILLOS-esperados1]` | FALLÓ | `AssertionError: assert set() == {'tor001', 'tor002'}` |
| CP-374 | `test_buscar_productos[cemento-esperados3]` | FALLÓ | `AssertionError: assert set() == {'cem001', 'cem001f'}` |
| CP-374 | `test_buscar_productos[tor00-esperados2]` | FALLÓ | `AssertionError: assert set() == {'tor001', 'tor002'}` |
| CP-374 | `test_buscar_productos[tornillos-esperados0]` | FALLÓ | `AssertionError: assert set() == {'tor001', 'tor002'}` |
| CP-375 | `test_hasta_ocho_sugerencias` | FALLÓ | `AssertionError: assert 0 == 8` |
| CP-376 | `test_seleccionar_agrega_el_producto_a_la_lista` | FALLÓ | `assert [] == [37]` |
| CP-377 | `test_seleccionar_un_producto_que_no_existe[dado_de_baja]` | FALLÓ | `assert 'no existe' in ''` |
| CP-377 | `test_seleccionar_un_producto_que_no_existe[inexistente]` | FALLÓ | `assert 'no existe' in ''` |
| CP-378 | `test_seleccionar_un_producto_que_ya_esta_en_la_lista` | FALLÓ | `assert 'ya está en la lista' in ''` |
| CP-379 | `test_guardar_pide_confirmacion_sin_registrar` | FALLÓ | `AssertionError: assert 'está seguro' in ''` |
| CP-380 | `test_cancelar_vuelve_al_formulario_con_los_datos` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-381 | `test_confirmar_registra_el_descuento` | FALLÓ | `assert None == 'true'` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios0-nombre_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios1-nombre_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios10-fecha_inicio]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios11-fecha_inicio]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios12-fecha_inicio]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios13-fecha_inicio]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios14-fecha_inicio]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios15-fecha_inicio]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios16-fecha_finalizacion]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios17-fecha_finalizacion]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios18-productos]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios2-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios3-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios4-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios5-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios6-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios7-fecha_inicio]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios8-fecha_inicio]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-382 | `test_un_dato_invalido_se_informa_en_su_campo[cambios9-fecha_inicio]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-383 | `test_valores_limite_validos[cambios0-guardado0]` | FALLÓ | `assert 'está seguro' in ''` |
| CP-383 | `test_valores_limite_validos[cambios1-guardado1]` | FALLÓ | `assert 'está seguro' in ''` |
| CP-383 | `test_valores_limite_validos[cambios2-guardado2]` | FALLÓ | `assert 'está seguro' in ''` |
| CP-383 | `test_valores_limite_validos[cambios3-guardado3]` | FALLÓ | `assert 'está seguro' in ''` |
| CP-383 | `test_valores_limite_validos[cambios4-guardado4]` | FALLÓ | `assert 'está seguro' in ''` |
| CP-383 | `test_valores_limite_validos[cambios5-guardado5]` | FALLÓ | `assert 'está seguro' in ''` |
| CP-383 | `test_valores_limite_validos[cambios6-guardado6]` | FALLÓ | `assert 'está seguro' in ''` |
| CP-384 | `test_al_confirmar_un_producto_ya_no_es_valido[dado_de_baja]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-384 | `test_al_confirmar_un_producto_ya_no_es_valido[inexistente]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-385 | `test_falla_inesperada_al_registrar` | FALLÓ | `assert None == 'true'` |

Los dos casos que pasan lo hacen sin la implementación nueva: el botón "Agregar desc." con el permiso (la pantalla anterior lo mostraba siempre; el caso sin el permiso sí falla) y la búsqueda sin texto (una vista vacía no sugiere nada). Sus reglas quedan verificadas por la mutación (M05 y M10).

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_5.md`).
