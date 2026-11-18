# Pruebas: verificación por mutación, Descuentos, ejecución 5

| | |
|---|---|
| **Fecha** | 20/10/2026 |
| **Módulo** | Gestión de descuentos: paso 4, alta de descuento por plazo |
| **Pruebas** | `apps/descuentos/tests/test_vistas_alta_plazo.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_5.md](Pruebas_FVerde_Descuentos_5.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_4.md](Pruebas_Mutacion_Descuentos_4.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en la vista, el formulario o la pantalla) y se corrieron las pruebas del alta. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | el formulario no pide la sesión | CP-370 | `test_sin_sesion_se_pide_iniciar_sesion` | Detectada |
| M02 | el formulario no controla el permiso | CP-372 | `test_sin_el_permiso_de_alta` | Detectada |
| M03 | seleccionar no controla el permiso | CP-372 | `test_sin_el_permiso_de_alta` | Detectada |
| M04 | confirmar no controla el permiso | CP-372 | `test_sin_el_permiso_de_alta` | Detectada |
| M05 | el botón de alta aparece sin el permiso | CP-371 | `test_boton_de_alta_segun_el_permiso` | Detectada |
| M06 | la búsqueda sugiere productos dados de baja | CP-374 | `test_buscar_productos` | Detectada |
| M07 | la búsqueda no busca por código | CP-374 | `test_buscar_productos` | Detectada |
| M08 | la búsqueda distingue mayúsculas | CP-374 | `test_buscar_productos`, `test_hasta_ocho_sugerencias` | Detectada |
| M09 | más de 8 sugerencias | CP-375 | `test_hasta_ocho_sugerencias` | Detectada |
| M10 | sin texto se sugiere todo | CP-374 | `test_buscar_productos` | Detectada |
| M11 | se puede seleccionar un producto dado de baja | CP-377 | `test_seleccionar_un_producto_que_no_existe` | Detectada |
| M12 | un producto se repite en la lista | CP-378 | `test_seleccionar_un_producto_que_ya_esta_en_la_lista` | Detectada |
| M13 | seleccionar no agrega el producto | CP-376 | `test_seleccionar_agrega_el_producto_a_la_lista` | Detectada |
| M14 | el formulario admite un nombre de 51 caracteres | CP-382 | `test_un_dato_invalido_se_informa_en_su_campo` | Detectada |
| M15 | el formulario admite el porcentaje 0 | CP-382 | `test_un_dato_invalido_se_informa_en_su_campo` | Detectada |
| M16 | el formulario admite el porcentaje 100 | CP-382 | `test_un_dato_invalido_se_informa_en_su_campo` | Detectada |
| M17 | la fecha admite "-" como separador | CP-382 | `test_un_dato_invalido_se_informa_en_su_campo` | Detectada |
| M18 | la fecha no exige un día y un mes que existan | CP-382 | `test_un_dato_invalido_se_informa_en_su_campo` | Detectada |
| M19 | la fecha no admite un solo dígito | CP-383 | `test_valores_limite_validos` | Detectada |
| M20 | el formulario admite el alta sin productos | CP-382 | `test_un_dato_invalido_se_informa_en_su_campo` | Detectada |
| M21 | el formulario admite productos dados de baja | CP-384 | — | **No detectada (equivalente)** |
| M22 | los errores del modelo al registrar no se muestran | CP-384 | — | **No detectada (equivalente)** |
| M23 | cancelar no conserva los datos | CP-380 | `test_cancelar_vuelve_al_formulario_con_los_datos` | Detectada |
| M24 | cancelar no conserva los productos | CP-380 | `test_cancelar_vuelve_al_formulario_con_los_datos` | Detectada |
| M25 | se registra con otra fecha de inicio | CP-381 | `test_valores_limite_validos` | Detectada |
| M26 | el anuncio tiene otro nombre de operación | CP-381 | `test_confirmar_registra_el_descuento`, `test_falla_inesperada_al_registrar` | Detectada |
| M27 | no se recarga la pantalla | CP-381, CP-385 | `test_confirmar_registra_el_descuento`, `test_falla_inesperada_al_registrar` | Detectada |
| M28 | no se informa el éxito | CP-381 | `test_confirmar_registra_el_descuento` | Detectada |
| M29 | no se informa la falla | CP-385 | `test_falla_inesperada_al_registrar` | Detectada |
| M30 | la pantalla no muestra los mensajes | CP-381, CP-385 | `test_confirmar_registra_el_descuento`, `test_falla_inesperada_al_registrar` | Detectada |

**28 de 30 detectadas.**

## 3. Mutaciones equivalentes (decisión del autor)

M21 y M22 rompen una de las dos validaciones de un producto dado de baja, que está duplicada a propósito (el formulario y el modelo la controlan): con una rota, la otra sigue rechazando el alta. El autor las aceptó como equivalentes, como CP-308 en el paso 1. La regla del modelo está probada en CP-289.

## 4. Fuera de la verificación

Quitar un producto de la lista del alta es solo de la pantalla (JavaScript, D-193): no tiene prueba automática y se revisa a mano.
