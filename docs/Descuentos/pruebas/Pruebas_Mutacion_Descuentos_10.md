# Pruebas: verificación por mutación, Descuentos, ejecución 10

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de descuentos: paso 9, alta automática del descuento por expiración |
| **Pruebas** | `apps/descuentos/tests/test_vistas_alta_expiracion.py`, `apps/descuentos/tests/test_servicios.py` y `apps/inventario/tests/test_vistas_alta_producto.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_10.md](Pruebas_FVerde_Descuentos_10.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_9.md](Pruebas_Mutacion_Descuentos_9.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en el punto de contacto, el formulario, la vista o la ventana) y se corrieron las pruebas indicadas. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | DEP-07a no controla el permiso | CP-424 | `test_sin_el_permiso_no_hay_ventana` | Detectada |
| M02 | DEP-07a devuelve otra dirección | CP-424, CP-111 | `test_alta_de_un_expirable_con_el_modulo_real`, `test_con_el_permiso_devuelve_la_ventana_del_producto` | Detectada |
| M03 | el empleado no tiene el permiso de alta | CP-424 | `test_alta_de_un_expirable_con_el_modulo_real`, `test_cancelar_no_crea_el_descuento`, `test_con_el_permiso_devuelve_la_ventana_del_producto`, `test_confirmar_registra_el_descuento`, `test_despues_del_paquete_se_pide_el_del_fraccionado`, `test_falla_inesperada_al_registrar`, `test_fraccionado_que_ya_tiene_descuento`, `test_la_ventana_muestra_el_producto_y_el_formulario_vacio`, `test_producto_que_no_admite_el_alta`, `test_un_dato_invalido_se_informa_en_su_campo`, `test_valores_limite_validos` | Detectada |
| M04 | la ventana no pide la sesión | CP-423 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M05 | "Confirmar" no pide la sesión | CP-423 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M06 | "Cancelar" no pide la sesión | CP-423 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M07 | la ventana no controla el permiso | CP-425 | `test_sin_el_permiso_de_alta` | Detectada |
| M08 | se admite un producto dado de baja | CP-433 | `test_producto_que_no_admite_el_alta` | Detectada |
| M09 | se admite un producto no expirable | CP-433 | `test_producto_que_no_admite_el_alta` | Detectada |
| M10 | se admite un producto que ya tiene descuento | CP-433 | `test_producto_que_no_admite_el_alta` | Detectada |
| M11 | un aviso de producto con otro texto | CP-433 | `test_producto_que_no_admite_el_alta` | Detectada |
| M12 | el nombre no empieza vacío | CP-426 | `test_la_ventana_muestra_el_producto_y_el_formulario_vacio` | Detectada |
| M13 | la ventana no muestra el producto | CP-426 | `test_la_ventana_muestra_el_producto_y_el_formulario_vacio` | Detectada |
| M14 | la cruz cierra sin cancelar | CP-426 | `test_la_ventana_muestra_el_producto_y_el_formulario_vacio` | Detectada |
| M15 | un dato inválido cierra la ventana | CP-428 | `test_un_dato_invalido_se_informa_en_su_campo` | Detectada |
| M16 | el formulario admite 1 día de anticipación | CP-428 | — | **No detectada (equivalente)** |
| M17 | el anuncio lleva otro nombre de operación | CP-427, CP-434 | `test_confirmar_registra_el_descuento`, `test_falla_inesperada_al_registrar` | Detectada |
| M18 | el anuncio no lleva el nombre del descuento | CP-427, CP-434 | `test_confirmar_registra_el_descuento`, `test_falla_inesperada_al_registrar` | Detectada |
| M19 | el mensaje de éxito no nombra al descuento | CP-427, CP-431 | `test_confirmar_registra_el_descuento`, `test_despues_del_paquete_se_pide_el_del_fraccionado` | Detectada |
| M20 | la falla inesperada no se informa | CP-434 | `test_falla_inesperada_al_registrar` | Detectada |
| M21 | cancelar no informa que no se creó | CP-430, CP-431 | `test_cancelar_no_crea_el_descuento`, `test_despues_del_paquete_se_pide_el_del_fraccionado` | Detectada |
| M22 | después del paquete no se pide el del fraccionado | CP-431, CP-434 | `test_despues_del_paquete_se_pide_el_del_fraccionado`, `test_falla_inesperada_al_registrar` | Detectada |
| M23 | se pide el del fraccionado aunque ya tenga descuento | CP-432 | `test_fraccionado_que_ya_tiene_descuento` | Detectada |
| M24 | al terminar no se recarga la pantalla | CP-427, CP-429, CP-430 | `test_cancelar_no_crea_el_descuento`, `test_confirmar_registra_el_descuento`, `test_despues_del_paquete_se_pide_el_del_fraccionado`, `test_falla_inesperada_al_registrar`, `test_fraccionado_que_ya_tiene_descuento`, `test_valores_limite_validos` | Detectada |
| M25 | una falla inesperada no sigue con el fraccionado | CP-434 | `test_falla_inesperada_al_registrar` | Detectada |

**24 de 25 detectadas.**

## 3. Conclusión

Todas las reglas del paso 9 quedan detectadas por un caso de su propia regla, salvo M16, que el autor aceptó como **equivalente** (21/10/2026). Los días de anticipación se validan dos veces: en el formulario y en el modelo (D-153). Si el formulario acepta 1 día, el modelo lo rechaza al registrar y `agregar_errores` pone ese error en el mismo campo. La ventana sigue abierta y no se crea ni se anuncia nada, así que lo que ve el usuario es igual; solo cambia el texto del error. Es el mismo caso que M21 y M22 del paso 4 (doble validación).
