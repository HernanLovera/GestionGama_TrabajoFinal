# Pruebas: verificación por mutación, Descuentos, ejecución 7

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de descuentos: paso 6, activar y desactivar un descuento por plazo |
| **Pruebas** | `apps/descuentos/tests/test_vistas_estado_plazo.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_7.md](Pruebas_FVerde_Descuentos_7.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_6.md](Pruebas_Mutacion_Descuentos_6.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en la vista, el formulario o la pantalla) y se corrieron las pruebas de la activación y la desactivación. M19 quita la recarga en las dos vistas que la escriben igual (la modificación y la de este paso). Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | no se pide la sesión | CP-398 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M02 | no se controla el permiso | CP-400 | `test_sin_el_permiso` | Detectada |
| M03 | los botones aparecen sin el permiso | CP-399 | `test_botones_segun_el_permiso` | Detectada |
| M04 | sin el permiso no se avisa | CP-400 | `test_sin_el_permiso` | Detectada |
| M05 | "Activar" habilitado con el descuento activo | CP-401 | `test_solo_se_puede_presionar_el_boton_que_corresponde` | Detectada |
| M06 | "Desactivar" habilitado con el descuento inactivo | CP-401 | `test_solo_se_puede_presionar_el_boton_que_corresponde` | Detectada |
| M07 | activar desactiva | CP-403 | `test_activar_un_descuento_cuyo_plazo_incluye_hoy`, `test_activar_un_descuento_cuyo_plazo_todavia_no_empieza`, `test_el_descuento_ya_tiene_ese_estado`, `test_falla_inesperada` | Detectada |
| M08 | desactivar activa | CP-402 | `test_desactivar_un_descuento_activo`, `test_el_descuento_ya_tiene_ese_estado`, `test_falla_inesperada` | Detectada |
| M09 | el anuncio de la activación tiene otro nombre | CP-403, CP-407 | `test_activar_un_descuento_cuyo_plazo_incluye_hoy`, `test_falla_inesperada` | Detectada |
| M10 | se puede cambiar el estado de un descuento dado de baja | CP-405 | `test_descuento_que_no_existe` | Detectada |
| M11 | si el descuento no existe no se avisa | CP-405 | `test_descuento_que_no_existe` | Detectada |
| M12 | no se informa que el descuento ya tenía ese estado | CP-406 | `test_el_descuento_ya_tiene_ese_estado` | Detectada |
| M13 | no se informa el éxito | CP-402, CP-403 | `test_activar_un_descuento_cuyo_plazo_incluye_hoy`, `test_activar_un_descuento_cuyo_plazo_todavia_no_empieza`, `test_desactivar_un_descuento_activo` | Detectada |
| M14 | al activar no se informa que se aplica de inmediato | CP-403 | `test_activar_un_descuento_cuyo_plazo_incluye_hoy` | Detectada |
| M15 | al activar no se tiene en cuenta la fecha del día | CP-404 | `test_activar_un_descuento_cuyo_plazo_todavia_no_empieza` | Detectada |
| M16 | al activar se informa otra fecha de inicio | CP-404 | `test_activar_un_descuento_cuyo_plazo_todavia_no_empieza` | Detectada |
| M17 | no se informa la falla | CP-407 | `test_falla_inesperada` | Detectada |
| M18 | la falla al desactivar dice "activar" | CP-407 | `test_falla_inesperada` | Detectada |
| M19 | no se recarga la pantalla | CP-400, CP-402, CP-403, CP-405, CP-406, CP-407 | `test_activar_un_descuento_cuyo_plazo_incluye_hoy`, `test_desactivar_un_descuento_activo`, `test_descuento_que_no_existe`, `test_el_descuento_ya_tiene_ese_estado`, `test_falla_inesperada`, `test_sin_el_permiso` | Detectada |

**19 de 19 detectadas.**

## 3. Conclusión

Todas las reglas del paso 6 quedan detectadas por un caso de su propia regla.
