# Pruebas — Fase roja 7 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 20/10/2026 |
| **Módulo** | Gestión de descuentos: paso 5, modificación de descuento por plazo (CU-88) |
| **Pruebas** | `apps/descuentos/tests/test_vistas_modificar_plazo.py` (CP-386 a CP-397) |
| **Documento de pruebas** | [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) (secciones 7 y 8) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_5.md](Pruebas_FVerde_Descuentos_5.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

La modificación ya tenía una implementación anterior (con los nombres del modelo viejo). Para ver cada prueba fallar por su regla, en una copia se vaciaron sus vistas (`editar_plazo`, `confirmar_editar_plazo`, `volver_editar_plazo` y `aplicar_editar_plazo`, incluido su control de sesión): devuelven una respuesta vacía.

## 2. Resultado

| Dato | Cantidad |
|---|---|
| Casos ejecutados | 32 |
| Pasaron | 1 |
| Fallaron | 31 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-386 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:aplicar_editar_plazo]` | FALLÓ | `assert 200 == 302` |
| CP-386 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:confirmar_editar_plazo]` | FALLÓ | `assert 200 == 302` |
| CP-386 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:editar_plazo]` | FALLÓ | `assert 200 == 302` |
| CP-386 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:volver_editar_plazo]` | FALLÓ | `assert 200 == 302` |
| CP-387 | `test_boton_de_modificar_segun_el_permiso[False]` | FALLÓ | `assert ('/descuentos/plazo/6/editar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/te…` |
| CP-387 | `test_boton_de_modificar_segun_el_permiso[True]` | PASÓ | — |
| CP-388 | `test_sin_el_permiso_de_modificar` | FALLÓ | `assert 'no tiene acceso' in ''` |
| CP-389 | `test_formulario_con_sus_datos_actuales` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:aplicar_editar_plazo-dado_de_baja]` | FALLÓ | `assert 'no existe' in ''` |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:aplicar_editar_plazo-inexistente]` | FALLÓ | `assert 'no existe' in ''` |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:aplicar_editar_plazo-por_expiracion]` | FALLÓ | `assert 'no existe' in ''` |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:confirmar_editar_plazo-dado_de_baja]` | FALLÓ | `assert 'no existe' in ''` |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:confirmar_editar_plazo-inexistente]` | FALLÓ | `assert 'no existe' in ''` |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:confirmar_editar_plazo-por_expiracion]` | FALLÓ | `assert 'no existe' in ''` |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:editar_plazo-dado_de_baja]` | FALLÓ | `assert 'no existe' in ''` |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:editar_plazo-inexistente]` | FALLÓ | `assert 'no existe' in ''` |
| CP-390 | `test_descuento_que_no_se_puede_modificar[descuentos:editar_plazo-por_expiracion]` | FALLÓ | `assert 'no existe' in ''` |
| CP-391 | `test_guardar_pide_confirmacion_sin_modificar` | FALLÓ | `AssertionError: assert 'está seguro' in ''` |
| CP-392 | `test_cancelar_vuelve_al_formulario_con_los_cambios` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-393 | `test_confirmar_modifica_el_descuento` | FALLÓ | `assert None == 'true'` |
| CP-394 | `test_un_descuento_inactivo_se_modifica_y_sigue_inactivo` | FALLÓ | `AssertionError: assert 'Verano' == 'Verano 2027'` |
| CP-395 | `test_un_dato_invalido_se_informa_en_su_campo[cambios0-nombre_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-395 | `test_un_dato_invalido_se_informa_en_su_campo[cambios1-nombre_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-395 | `test_un_dato_invalido_se_informa_en_su_campo[cambios2-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-395 | `test_un_dato_invalido_se_informa_en_su_campo[cambios3-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-395 | `test_un_dato_invalido_se_informa_en_su_campo[cambios4-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-395 | `test_un_dato_invalido_se_informa_en_su_campo[cambios5-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-395 | `test_un_dato_invalido_se_informa_en_su_campo[cambios6-porcentaje_desc]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-396 | `test_valores_limite_validos[cambios0-Verano 2027-1]` | FALLÓ | `assert 'está seguro' in ''` |
| CP-396 | `test_valores_limite_validos[cambios1-Verano 2027-99]` | FALLÓ | `assert 'está seguro' in ''` |
| CP-396 | `test_valores_limite_validos[cambios2-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-25]` | FALLÓ | `assert 'está seguro' in ''` |
| CP-397 | `test_falla_inesperada_al_modificar` | FALLÓ | `assert None == 'true'` |

El caso que pasa lo hace sin la implementación nueva: el botón de modificar con el permiso (la pantalla anterior lo mostraba siempre; el caso sin el permiso sí falla). Su regla queda verificada por la mutación (M03).

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_6.md`).
