# Pruebas — Fase roja 19 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos: paso 13, modificar descuento por expiración (CU-92) |
| **Pruebas** | `apps/descuentos/tests/test_vistas_modificar_expiracion.py` (CP-495 a CP-506) |
| **Documento de pruebas** | [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) (sección 19; D-262 a D-268) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_17.md](Pruebas_FVerde_Descuentos_17.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

La modificación del descuento por expiración ya tenía una implementación anterior a las pruebas. En una copia se vaciaron sus cuatro vistas (`editar_expiracion`, `confirmar_editar_expiracion`, `volver_editar_expiracion` y `aplicar_editar_expiracion`): devuelven una respuesta vacía, sin controlar la sesión. La pestaña por expiración se dejó como estaba.

## 2. Resultado

| Dato (casos del paso) | Cantidad |
|---|---|
| Casos ejecutados | 38 |
| Pasaron | 1 |
| Fallaron | 37 |
| Omitidos | 0 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-495 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:aplicar_editar_expiracion]` | FALLÓ | `assert 200 == 302` |
| CP-495 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:confirmar_editar_expiracion]` | FALLÓ | `assert 200 == 302` |
| CP-495 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:editar_expiracion]` | FALLÓ | `assert 200 == 302` |
| CP-495 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:volver_editar_expiracion]` | FALLÓ | `assert 200 == 302` |
| CP-496 | `test_boton_de_modificar_segun_el_permiso[False]` | FALLÓ | `assert ('/descuentos/expiracion/6/editar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema…` |
| CP-496 | `test_boton_de_modificar_segun_el_permiso[True]` | PASÓ | — |
| CP-497 | `test_sin_el_permiso_de_modificar` | FALLÓ | `assert 'no tiene acceso' in ''` |
| CP-498 | `test_formulario_con_sus_datos_actuales` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:aplicar_editar_expiracion-dado_de_baja]` | FALLÓ | `assert 'no existe' in ''` |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:aplicar_editar_expiracion-inexistente]` | FALLÓ | `assert 'no existe' in ''` |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:aplicar_editar_expiracion-por_plazo]` | FALLÓ | `assert 'no existe' in ''` |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:confirmar_editar_expiracion-dado_de_baja]` | FALLÓ | `assert 'no existe' in ''` |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:confirmar_editar_expiracion-inexistente]` | FALLÓ | `assert 'no existe' in ''` |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:confirmar_editar_expiracion-por_plazo]` | FALLÓ | `assert 'no existe' in ''` |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:editar_expiracion-dado_de_baja]` | FALLÓ | `assert 'no existe' in ''` |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:editar_expiracion-inexistente]` | FALLÓ | `assert 'no existe' in ''` |
| CP-499 | `test_descuento_que_no_se_puede_modificar[descuentos:editar_expiracion-por_plazo]` | FALLÓ | `assert 'no existe' in ''` |
| CP-500 | `test_guardar_pide_confirmacion_sin_modificar` | FALLÓ | `AssertionError: assert 'está seguro' in ''` |
| CP-501 | `test_cancelar_vuelve_al_formulario_con_los_cambios` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-502 | `test_confirmar_modifica_el_descuento` | FALLÓ | `assert None == 'true'` |
| CP-503 | `test_si_cambia_el_estado_se_avisa[deja_de_aplicarse]` | FALLÓ | `AssertionError: assert 'Activo' == Descuento.Est...uento.INACTIVO` |
| CP-503 | `test_si_cambia_el_estado_se_avisa[pasa_a_aplicarse]` | FALLÓ | `AssertionError: assert 'Inactivo' == Descuento.Est...scuento.ACTIVO` |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios0-nombre_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios1-nombre_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios10-dias_anticipacion]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios2-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios3-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios4-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios5-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios6-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios7-dias_anticipacion]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios8-dias_anticipacion]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-504 | `test_un_dato_invalido_se_informa_en_su_campo[cambios9-dias_anticipacion]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-505 | `test_valores_limite_validos[cambios0-esperado0]` | FALLÓ | `assert 'está seguro' in ''` |
| CP-505 | `test_valores_limite_validos[cambios1-esperado1]` | FALLÓ | `assert 'está seguro' in ''` |
| CP-505 | `test_valores_limite_validos[cambios2-esperado2]` | FALLÓ | `assert 'está seguro' in ''` |
| CP-505 | `test_valores_limite_validos[cambios3-esperado3]` | FALLÓ | `assert 'está seguro' in ''` |
| CP-506 | `test_falla_inesperada_al_modificar` | FALLÓ | `assert None == 'true'` |

Todas las fallas se deben a la regla del caso: las vistas vacías no piden la sesión ni el permiso, no muestran el formulario ni la confirmación, no informan que el descuento no existe, no modifican, no anuncian ni avisan el cambio de estado. El único caso que pasa es el botón de modificar con el permiso (CP-496): la pestaña ya lo tenía. Su complemento (sin el permiso, no aparece) falla, y la regla se verifica además con la mutación.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_18.md`).
