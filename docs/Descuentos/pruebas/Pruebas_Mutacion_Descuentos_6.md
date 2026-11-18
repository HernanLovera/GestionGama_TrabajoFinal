# Pruebas: verificación por mutación, Descuentos, ejecución 6

| | |
|---|---|
| **Fecha** | 20/10/2026 |
| **Módulo** | Gestión de descuentos: paso 5, modificación de descuento por plazo |
| **Pruebas** | `apps/descuentos/tests/test_vistas_modificar_plazo.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_6.md](Pruebas_FVerde_Descuentos_6.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_5.md](Pruebas_Mutacion_Descuentos_5.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en la vista, el formulario o la pantalla) y se corrieron las pruebas de la modificación. Las del formulario rompen la regla en los dos formularios (el alta y la modificación definen igual el nombre y el porcentaje). Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | el formulario no pide la sesión | CP-386 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M02 | no se controla el permiso | CP-388 | `test_sin_el_permiso_de_modificar` | Detectada |
| M03 | el botón de modificar aparece sin el permiso | CP-387 | `test_boton_de_modificar_segun_el_permiso` | Detectada |
| M04 | se puede modificar un descuento dado de baja | CP-390 | `test_descuento_que_no_se_puede_modificar` | Detectada |
| M05 | el formulario no muestra los valores actuales | CP-389 | `test_formulario_con_sus_datos_actuales` | Detectada |
| M06 | la información muestra otra fecha de inicio | CP-389 | `test_formulario_con_sus_datos_actuales` | Detectada |
| M07 | la información cuenta mal los productos | CP-389 | `test_formulario_con_sus_datos_actuales` | Detectada |
| M08 | el formulario admite un nombre vacío | CP-395 | `test_un_dato_invalido_se_informa_en_su_campo` | Detectada |
| M09 | el formulario admite un nombre de 51 caracteres | CP-395 | `test_un_dato_invalido_se_informa_en_su_campo` | Detectada |
| M10 | el formulario admite el porcentaje 0 | CP-395 | `test_un_dato_invalido_se_informa_en_su_campo` | Detectada |
| M11 | el formulario admite el porcentaje 100 | CP-395 | `test_un_dato_invalido_se_informa_en_su_campo` | Detectada |
| M12 | la confirmación nombra el descuento con el nombre nuevo | CP-391 | `test_guardar_pide_confirmacion_sin_modificar` | Detectada |
| M13 | cancelar no conserva los cambios | CP-392 | `test_cancelar_vuelve_al_formulario_con_los_cambios` | Detectada |
| M14 | el anuncio tiene otro nombre de operación | CP-393, CP-397 | `test_confirmar_modifica_el_descuento`, `test_falla_inesperada_al_modificar` | Detectada |
| M15 | no se recarga la pantalla | CP-393, CP-397 | `test_confirmar_modifica_el_descuento`, `test_falla_inesperada_al_modificar` | Detectada |
| M16 | no se informa el éxito | CP-393 | `test_confirmar_modifica_el_descuento` | Detectada |
| M17 | no se informa la falla | CP-397 | `test_falla_inesperada_al_modificar` | Detectada |
| M18 | los errores del modelo al guardar no se muestran |  | — | **No detectada (equivalente)** |

**17 de 18 detectadas.**

## 3. Mutaciones equivalentes (decisión del autor)

M18 quita la presentación en el formulario de los errores que informa el modelo al guardar. Ese camino no se alcanza: el formulario ya rechaza lo que el modelo podría rechazar, y `plazo_a_modificar` rechaza un descuento dado de baja antes de guardar; solo quedaría la baja por otro usuario entre esa comprobación y el guardado, en el mismo pedido. El autor la aceptó como equivalente, como M22 del paso 4.
