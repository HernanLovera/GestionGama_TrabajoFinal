# Pruebas: verificación por mutación, Descuentos, ejecución 8

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de descuentos: paso 7, baja de descuento por plazo |
| **Pruebas** | `apps/descuentos/tests/test_vistas_baja_plazo.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_8.md](Pruebas_FVerde_Descuentos_8.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_7.md](Pruebas_Mutacion_Descuentos_7.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en la vista, el formulario o la pantalla) y se corrieron las pruebas de la baja. M08, M11, M12 y M16 rompen líneas que se escriben igual en la modificación (y M16 también en la activación): se rompen en todas. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | pedir la baja no pide la sesión | CP-408 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M02 | no se controla el permiso | CP-410 | `test_sin_el_permiso_de_baja` | Detectada |
| M03 | el botón de baja aparece sin el permiso | CP-409 | `test_boton_de_baja_segun_el_permiso` | Detectada |
| M04 | sin el permiso se avisa otra cosa | CP-410 | `test_sin_el_permiso_de_baja` | Detectada |
| M05 | la confirmación no nombra el descuento | CP-411 | `test_pedir_la_baja_muestra_la_confirmacion` | Detectada |
| M06 | la confirmación no dice a cuántos productos | CP-411 | `test_pedir_la_baja_muestra_la_confirmacion` | Detectada |
| M07 | la confirmación usa siempre el plural | CP-411 | `test_pedir_la_baja_muestra_la_confirmacion` | Detectada |
| M08 | la confirmación cuenta mal los productos | CP-411 | `test_pedir_la_baja_muestra_la_confirmacion` | Detectada |
| M09 | el botón Confirmar no pide la baja | CP-411 | `test_pedir_la_baja_muestra_la_confirmacion` | Detectada |
| M10 | confirmar no da de baja | CP-412, CP-413 | `test_confirmar_da_de_baja_el_descuento`, `test_un_descuento_inactivo_tambien_se_da_de_baja` | Detectada |
| M11 | se puede dar de baja un descuento ya dado de baja | CP-414 | `test_descuento_que_no_se_puede_dar_de_baja` | Detectada |
| M12 | si el descuento no existe se avisa otra cosa | CP-414 | `test_descuento_que_no_se_puede_dar_de_baja` | Detectada |
| M13 | el anuncio tiene otro nombre de operación | CP-412, CP-415 | `test_confirmar_da_de_baja_el_descuento`, `test_falla_inesperada_al_dar_de_baja` | Detectada |
| M14 | no se informa el éxito | CP-412 | `test_confirmar_da_de_baja_el_descuento` | Detectada |
| M15 | no se informa la falla | CP-415 | `test_falla_inesperada_al_dar_de_baja` | Detectada |
| M16 | no se recarga la pantalla | CP-412, CP-415 | `test_confirmar_da_de_baja_el_descuento`, `test_falla_inesperada_al_dar_de_baja` | Detectada |

**16 de 16 detectadas.**

## 3. Conclusión

Todas las reglas del paso 7 quedan detectadas por un caso de su propia regla.
