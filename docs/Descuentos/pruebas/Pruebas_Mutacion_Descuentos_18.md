# Pruebas: verificación por mutación, Descuentos, ejecución 18

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos: paso 13, modificar descuento por expiración |
| **Pruebas** | `apps/descuentos/tests/test_vistas_lotes.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_18.md](Pruebas_FVerde_Descuentos_18.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_17.md](Pruebas_Mutacion_Descuentos_17.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en las vistas, el servicio o la plantilla) y se corrieron las pruebas del paso. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | el formulario no pide la sesión | CP-495 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M02 | "Guardar" no pide la sesión | CP-495 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M03 | "Cancelar" no pide la sesión | CP-495 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M04 | "Confirmar" no pide la sesión | CP-495 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M05 | la modificación no controla el permiso | CP-497 | `test_sin_el_permiso_de_modificar` | Detectada |
| M06 | el botón aparece sin el permiso | CP-496 | `test_boton_de_modificar_segun_el_permiso` | Detectada |
| M07 | el empleado no tiene el permiso | CP-496 | `test_boton_de_modificar_segun_el_permiso`, `test_cancelar_vuelve_al_formulario_con_los_cambios`, `test_confirmar_modifica_el_descuento`, `test_descuento_que_no_se_puede_modificar`, `test_falla_inesperada_al_modificar`, `test_formulario_con_sus_datos_actuales`, `test_guardar_pide_confirmacion_sin_modificar`, `test_si_cambia_el_estado_se_avisa`, `test_un_dato_invalido_se_informa_en_su_campo`, `test_valores_limite_validos` | Detectada |
| M08 | se admite un descuento dado de baja | CP-499 | `test_descuento_que_no_se_puede_modificar` | Detectada |
| M09 | un descuento que no se puede modificar avisa otra cosa | CP-499 | `test_descuento_que_no_se_puede_modificar` | Detectada |
| M10 | el formulario no muestra los días actuales | CP-498 | `test_formulario_con_sus_datos_actuales` | Detectada |
| M11 | el formulario no muestra el código del producto | CP-498 | `test_formulario_con_sus_datos_actuales` | Detectada |
| M12 | la confirmación no nombra el descuento | CP-500 | `test_guardar_pide_confirmacion_sin_modificar` | Detectada |
| M13 | "Cancelar" vuelve al formulario vacío | CP-501 | `test_cancelar_vuelve_al_formulario_con_los_cambios` | Detectada |
| M14 | el anuncio lleva otro nombre de operación | CP-502, CP-506 | `test_confirmar_modifica_el_descuento`, `test_falla_inesperada_al_modificar` | Detectada |
| M15 | el mensaje no avisa que pasa a aplicarse | CP-503 | `test_si_cambia_el_estado_se_avisa` | Detectada |
| M16 | el mensaje no avisa que deja de aplicarse | CP-503 | `test_si_cambia_el_estado_se_avisa` | Detectada |
| M17 | se avisa un cambio de estado aunque no cambie | CP-502 | `test_confirmar_modifica_el_descuento` | Detectada |
| M18 | la falla inesperada no se informa | CP-506 | `test_falla_inesperada_al_modificar` | Detectada |

**18 de 18 detectadas.**

## 3. Conclusión

Todas las reglas del paso 13 quedan detectadas por un caso de su propia regla: la sesión y el permiso (CP-495 a CP-497), el descuento que no se puede modificar (CP-499), el formulario y la confirmación (CP-498, CP-500 y CP-501) y la modificación, con su anuncio, sus avisos de cambio de estado y la falla inesperada (CP-502, CP-503 y CP-506).
