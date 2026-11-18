# Pruebas: verificación por mutación, Descuentos, ejecución 11

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos: paso 10, alta manual del descuento por expiración |
| **Pruebas** | `apps/descuentos/tests/test_vistas_alta_manual_expiracion.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_11.md](Pruebas_FVerde_Descuentos_11.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_10.md](Pruebas_Mutacion_Descuentos_10.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en el formulario, la vista o la pantalla) y se corrieron las pruebas del alta manual. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | la ventana no pide la sesión | CP-436 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M02 | "Confirmar" no pide la sesión | CP-436 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M03 | el botón aparece sin el permiso | CP-437 | `test_boton_de_alta_segun_el_permiso` | Detectada |
| M04 | la ventana no controla el permiso | CP-438 | `test_sin_el_permiso_de_alta` | Detectada |
| M05 | "Confirmar" no controla el permiso | CP-438 | `test_sin_el_permiso_de_alta` | Detectada |
| M06 | se ofrecen productos dados de baja | CP-439, CP-445 | `test_la_ventana_ofrece_solo_los_productos_admitidos` | Detectada |
| M07 | se ofrecen productos no expirables | CP-439, CP-445 | `test_la_ventana_ofrece_solo_los_productos_admitidos`, `test_sin_productos_admitidos` | Detectada |
| M08 | se ofrecen productos que ya tienen descuento | CP-439, CP-445 | `test_la_ventana_ofrece_solo_los_productos_admitidos`, `test_sin_productos_admitidos` | Detectada |
| M09 | un descuento dado de baja cuenta como vigente | CP-439, CP-442 | `test_la_ventana_ofrece_solo_los_productos_admitidos`, `test_un_producto_con_su_descuento_dado_de_baja_admite_otro` | Detectada |
| M10 | los productos no se ordenan por nombre | CP-439 | `test_la_ventana_ofrece_solo_los_productos_admitidos` | Detectada |
| M11 | los productos no se muestran con su código | CP-439 | `test_la_ventana_ofrece_solo_los_productos_admitidos`, `test_un_producto_con_su_descuento_dado_de_baja_admite_otro` | Detectada |
| M12 | sin productos se muestra igual el formulario | CP-440 | `test_sin_productos_admitidos` | Detectada |
| M13 | sin producto se informa otro texto | CP-443 | `test_un_dato_invalido_se_informa_en_su_campo` | Detectada |
| M14 | un dato inválido cierra la ventana | CP-443, CP-445 | `test_al_confirmar_el_producto_ya_no_se_admite`, `test_un_dato_invalido_se_informa_en_su_campo` | Detectada |
| M15 | el formulario admite 1 día de anticipación | CP-443 | — | **No detectada (equivalente)** |
| M16 | el anuncio lleva otro nombre de operación | CP-441, CP-446 | `test_confirmar_registra_el_descuento`, `test_falla_inesperada_al_registrar` | Detectada |
| M17 | el mensaje de éxito no nombra al descuento | CP-441 | `test_confirmar_registra_el_descuento` | Detectada |
| M18 | la falla inesperada no se informa | CP-446 | `test_falla_inesperada_al_registrar` | Detectada |
| M19 | al confirmar no se recarga la pantalla | CP-441, CP-442, CP-444, CP-446 | `test_confirmar_registra_el_descuento`, `test_falla_inesperada_al_registrar`, `test_un_producto_con_su_descuento_dado_de_baja_admite_otro`, `test_valores_limite_validos` | Detectada |

**18 de 19 detectadas.**

## 3. Conclusión

Todas las reglas del paso 10 quedan detectadas por un caso de su propia regla, salvo M15, que el autor aceptó como **equivalente** (22/10/2026): los días de anticipación se validan en el formulario y en el modelo (D-153); si el formulario acepta 1 día, el modelo lo rechaza al registrar y el error queda en el mismo campo, con la ventana abierta y sin crear ni anunciar nada. Es el mismo caso que M16 del paso 9.

M06 a M08 (ofrecer productos dados de baja, no expirables o que ya tienen descuento) las detecta CP-439, que revisa el desplegable. CP-445 no las detecta por la misma doble validación: aunque el formulario acepte el producto, el modelo lo rechaza (D-154, D-164) y el error queda en el campo del producto.
