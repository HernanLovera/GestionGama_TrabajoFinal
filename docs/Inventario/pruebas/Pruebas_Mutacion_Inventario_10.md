# Pruebas: verificación por mutación, Inventario, ejecución 10

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 4, modificación de productos (CU-02 y CU-05) |
| **Pruebas** | Los 48 casos nuevos (CP-198 a CP-216) que pasan en la [fase verde 28](Pruebas_FVerde_Inventario_28.md) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 12) |
| **Fase roja** | [Pruebas_FRoja_Inventario_27.md](Pruebas_FRoja_Inventario_27.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_9.md](Pruebas_Mutacion_Inventario_9.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Objetivo y método

Mismo método que las verificaciones anteriores:
1. Copia del proyecto con su propia base de prueba (`test_gamagestion_mutacion10`). Línea base: **73 casos pasan** en los dos archivos de pruebas (`test_vistas_modificar_producto.py` y `test_servicios.py`), entre ellos los 48 nuevos.
2. Cada mutación rompe una sola regla de la implementación del paso 4: en las vistas, en los formularios, en el permiso, en la búsqueda del producto o en la tabla. Las reglas del formulario que se escriben igual que en el de alta se rompen en los dos formularios a la vez; como solo se corren las pruebas de la modificación, eso no cambia el resultado.
3. Se corrieron las pruebas de los dos archivos y se registró qué casos pasaron a fallar. Después se restauró la copia.
4. Para cada caso se buscó al menos una mutación de su propia regla que lo haga fallar.

Al cruzar los resultados del primer catálogo (M01 a M50) quedó un caso sin una mutación de su regla: el stock entero de un fraccionado por unidades (válido). Se agregó M51.

**Comando por mutación** (en la copia): `pytest apps/inventario/tests/test_vistas_modificar_producto.py apps/usuarios/tests/test_servicios.py --no-migrations --create-db`

---

## 2. Resumen

| Dato | Valor |
|---|---|
| Mutaciones ejecutadas | **51** |
| Detectadas | **51** |
| No detectadas | **0** |
| Casos verificados | **48** (19 CP) |
| Casos que fallan con una mutación de su propia regla | **48** |

---

## 3. Resultado por caso de prueba

| CP | Caso | Mutaciones de su regla que lo hacen fallar | Error obtenido (ejemplo) | Otras |
|---|---|---|---|---|
| CP-198 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_edicion_producto-post]` | M04 | M04: `assert 200 == 302` | 0 |
| CP-198 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_edicion_producto-post]` | M02 | M02: `assert 200 == 302` | 0 |
| CP-198 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:editar_producto-get]` | M01 | M01: `assert 200 == 302` | 0 |
| CP-198 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_edicion_producto-post]` | M03 | M03: `assert 200 == 302` | 0 |
| CP-199 | `test_permiso_de_modificar_producto[cajero-False]` | M07 | M07: `AssertionError`: assert True is False | 0 |
| CP-199 | `test_permiso_de_modificar_producto[empleado-True]` | M05 | M05: `AssertionError`: assert False is True | 0 |
| CP-199 | `test_permiso_de_modificar_producto[gerente-True]` | M06 | M06: `AssertionError`: assert False is True | 0 |
| CP-200 | `test_boton_de_modificar_segun_el_permiso[False]` | M08 | M08: `assert ('/inventario/productos/6/editar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n …` | 0 |
| CP-200 | `test_boton_de_modificar_segun_el_permiso[True]` | M09 | M09: `assert ('/inventario/productos/5/editar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n …` | 1 |
| CP-201 | `test_sin_el_permiso_de_modificar` | M10, M11 | M10: `assert 'no tiene acceso' in '\n\n<div class="modal-fondo">\n <div class="modal-caja" role="dialog" aria-modal="true"\n aria-labelledby=...">…` | 0 |
| CP-202 | `test_formulario_del_empaquetado_con_sus_datos_actuales` | M14, M15, M16, M17, M18 | M15: `assert False` | 1 |
| CP-203 | `test_formulario_del_fraccionado_con_sus_datos_actuales` | M19 | M19: `AssertionError`: assert None == 'Caja de clavos 2 pulgadas - a granel' | 1 |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_edicion_producto-dado_de_baja]` | M12, M13 | M12: `assert 'no existe' in ''` | 1 |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_edicion_producto-inexistente]` | M13 | M13: `NoReverseMatch`: Reverse for 'confirmar_edicion_producto' with arguments '('',)' not found. 1 pattern(s) tried: ['inventario/productos/(?P<pk>[0-9]+)/editar/… | 1 |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:confirmar_edicion_producto-dado_de_baja]` | M12, M13 | M12: `assert 'no existe' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"...…` | 1 |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:confirmar_edicion_producto-inexistente]` | M13 | M13: `NoReverseMatch`: Reverse for 'confirmar_edicion_producto' with arguments '('',)' not found. 1 pattern(s) tried: ['inventario/productos/(?P<pk>[0-9]+)/editar/… | 1 |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:editar_producto-dado_de_baja]` | M12, M13 | M12: `assert 'no existe' in '\n\n<div class="modal-fondo">\n <div class="modal-caja" role="dialog" aria-modal="true"\n aria-labelledby=...">cancel…` | 1 |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:editar_producto-inexistente]` | M13 | M13: `NoReverseMatch`: Reverse for 'confirmar_edicion_producto' with arguments '('',)' not found. 1 pattern(s) tried: ['inventario/productos/(?P<pk>[0-9]+)/editar/… | 1 |
| CP-205 | `test_guardar_pide_confirmacion_sin_modificar` | M20 | M20: `assert '&quot;caja de tornillos 6x40&quot;' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angos…` | 1 |
| CP-206 | `test_cancelar_vuelve_al_formulario_con_los_cambios` | M22 | M22: `AssertionError`: assert 'Caja de tornillos 6x40' == 'Caja de tornillos 8x50' | 1 |
| CP-207 | `test_confirmar_modifica_el_empaquetado` | M23, M24, M25, M26 | M24: `assert 'producto &quot;caja de tornillos 8x50&quot; modificado con éxito' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n da…` | 1 |
| CP-208 | `test_modificar_un_empaquetado_actualiza_su_fraccionado` | M26 | M26: `AssertionError`: assert [{'usuario': ...': True, ...}] == [{'usuario': ...': True, ...}] | 1 |
| CP-209 | `test_confirmar_modifica_el_fraccionado` | M23, M24, M25, M26 | M24: `assert 'producto &quot;clavos sueltos&quot; modificado con éxito' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-t…` | 2 |
| CP-210 | `test_stock_del_fraccionado_segun_la_medicion[fraccionado-2-True]` | M51 | M51: `assert ('está seguro' in '\n\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angosta" role="dialog" aria-modal="true"\n ...">…` | 1 |
| CP-210 | `test_stock_del_fraccionado_segun_la_medicion[fraccionado-2.5-False]` | M48 | M48: `assert ('está seguro' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"…` | 2 |
| CP-210 | `test_stock_del_fraccionado_segun_la_medicion[fraccionado_por_peso-2.55-True]` | M49 | M49: `assert ('está seguro' in '\n\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angosta" role="dialog" aria-modal="true"\n ...">…` | 1 |
| CP-210 | `test_stock_del_fraccionado_segun_la_medicion[fraccionado_por_peso-2.555-False]` | M50 | M50: `assert ('está seguro' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"…` | 2 |
| CP-211 | `test_precio_de_compra_cero_es_valido` | M39 | M39: `AssertionError`: assert (Decimal('1000.00') == 0) | 1 |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios0-nombre]` | M21, M31 | M31: `KeyError`: 'form' | 1 |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios1-marca]` | M21, M32 | M32: `KeyError`: 'form' | 1 |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios10-cant_reposicion]` | M21, M42 | M42: `KeyError`: 'form' | 1 |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios2-cant_stock]` | M21, M33 | M33: `KeyError`: 'form' | 1 |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios3-cant_stock]` | M21, M34 | M34: `KeyError`: 'form' | 1 |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios4-cant_stock]` | M21, M35 | M35: `KeyError`: 'form' | 1 |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios5-precio_compra]` | M21, M36 | M36: `TypeError`: '<' not supported between instances of 'NoneType' and 'int' | 1 |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios6-precio_compra]` | M21, M38 | M38: `KeyError`: 'form' | 1 |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios7-precio_compra]` | M21, M37 | M37: `KeyError`: 'form' | 1 |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios8-precio_compra]` | M21, M40 | M40: `KeyError`: 'form' | 1 |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios9-cant_reposicion]` | M21, M41 | M41: `KeyError`: 'form' | 1 |
| CP-213 | `test_un_dato_invalido_del_fraccionado_se_informa_en_su_campo[cambios0-nombre]` | M21, M45 | M45: `KeyError`: 'form' | 1 |
| CP-213 | `test_un_dato_invalido_del_fraccionado_se_informa_en_su_campo[cambios1-cant_stock]` | M21, M46 | M46: `TypeError`: '<' not supported between instances of 'NoneType' and 'int' | 1 |
| CP-213 | `test_un_dato_invalido_del_fraccionado_se_informa_en_su_campo[cambios2-cant_stock]` | M21, M47 | M47: `KeyError`: 'form' | 1 |
| CP-214 | `test_largo_del_nombre[fraccionado-100-True]` | M44 | M44: `assert ('está seguro' in '\n\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angosta" role="dialog" aria-modal="true"\n ...">…` | 2 |
| CP-214 | `test_largo_del_nombre[fraccionado-101-False]` | M43 | M43: `assert ('está seguro' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"…` | 2 |
| CP-214 | `test_largo_del_nombre[paquete-89-True]` | M30 | M30: `assert ('está seguro' in '\n\n<div class="modal-fondo">\n <div class="modal-caja" role="dialog" aria-modal="true"\n aria-labelledby=...">can…` | 1 |
| CP-214 | `test_largo_del_nombre[paquete-90-False]` | M29 | M29: `assert ('está seguro' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"…` | 2 |
| CP-215 | `test_al_confirmar_los_datos_ya_no_son_validos` | M28 | M28: `assert 'HX-Refresh' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Refresh': 'true', 'X-Frame-Options': 'DENY', 'Content-Length': '…` | 2 |
| CP-216 | `test_falla_inesperada_al_modificar` | M23, M26, M27 | M27: `assert 'no se pudo' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <meta char...to) {\n i…` | 2 |

---

## 4. Resultado por mutación

| Mutación | Regla alterada | Archivo | CP que deberían detectarla | CP que la detectaron | Resultado | Error (en un CP esperado, si lo hubo) |
|---|---|---|---|---|---|---|
| M01 | el formulario de modificación no exige sesión | `productos.py` | CP-198 | CP-198 (1 caso) | Detectada | CP-198: `assert 200 == 302` |
| M02 | "Guardar" no exige sesión | `productos.py` | CP-198 | CP-198 (1 caso) | Detectada | CP-198: `assert 200 == 302` |
| M03 | "Cancelar" no exige sesión | `productos.py` | CP-198 | CP-198 (1 caso) | Detectada | CP-198: `assert 200 == 302` |
| M04 | "Confirmar" no exige sesión | `productos.py` | CP-198 | CP-198 (1 caso) | Detectada | CP-198: `assert 200 == 302` |
| M05 | el empleado no tiene el permiso de modificar | `servicios.py` | CP-199 | CP-199, CP-200, CP-202, CP-203, CP-204, CP-205, CP-206, CP-207, CP-208, CP-209, CP-210, CP-211, CP-212, CP-213, CP-214, CP-215, CP-216 (40 casos) | Detectada | CP-199: `AssertionError`: assert False is True |
| M06 | el gerente no tiene el permiso de modificar | `servicios.py` | CP-199 | CP-199 (1 caso) | Detectada | CP-199: `AssertionError`: assert False is True |
| M07 | un rol sin el permiso puede modificar | `servicios.py` | CP-199 | CP-199 (1 caso) | Detectada | CP-199: `AssertionError`: assert True is False |
| M08 | el botón de modificar se muestra sin el permiso | `_tabla_productos.html` | CP-200 | CP-200 (1 caso) | Detectada | CP-200: `assert ('/inventario/productos/6/editar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n …` |
| M09 | el botón de modificar no se muestra con el permiso | `_tabla_productos.html` | CP-200 | CP-200 (1 caso) | Detectada | CP-200: `assert ('/inventario/productos/5/editar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n …` |
| M10 | la modificación no controla el permiso | `productos.py` | CP-201 | CP-201 (1 caso) | Detectada | CP-201: `assert 'no tiene acceso' in '\n\n<div class="modal-fondo">\n <div class="modal-caja" role="dialog" aria-modal="true"\n aria-labelledby=...">…` |
| M11 | sin el permiso no se informa la falta de acceso | `productos.py` | CP-201 | CP-201 (1 caso) | Detectada | CP-201: `NoReverseMatch`: Reverse for 'confirmar_edicion_producto' with arguments '('',)' not found. 1 pattern(s) tried: ['inventario/productos/(?P<pk>[0-9]+)/editar/… |
| M12 | un producto dado de baja se puede modificar | `comunes.py` | CP-204 | CP-204 (3 casos) | Detectada | CP-204: `assert 'no existe' in ''` |
| M13 | no se informa que el producto no existe | `productos.py` | CP-204 | CP-204 (6 casos) | Detectada | CP-204: `NoReverseMatch`: Reverse for 'confirmar_edicion_producto' with arguments '('',)' not found. 1 pattern(s) tried: ['inventario/productos/(?P<pk>[0-9]+)/editar/… |
| M14 | la marca ofrece las dadas de baja | `forms.py` | CP-202 | CP-202, CP-215 (2 casos) | Detectada | CP-202: `assert {<Marca: Bahc...Marca: Vieja>} == {<Marca: Bahco>}` |
| M15 | la categoría ofrece las dadas de baja | `forms.py` | CP-202 | CP-202 (1 caso) | Detectada | CP-202: `assert False` |
| M16 | el modelo ofrece los dados de baja | `forms.py` | CP-202 | CP-202 (1 caso) | Detectada | CP-202: `assert {<Modelo: B64...Modelo: Z900>} == {<Modelo: B640>}` |
| M17 | el tamaño ofrece los dados de baja | `forms.py` | CP-202 | CP-202 (1 caso) | Detectada | CP-202: `assert {<Tamano: 6x4...ano: Gigante>} == {<Tamano: 6x40 mm>}` |
| M18 | el formulario del empaquetado no trae el nombre actual | `forms.py` | CP-202 | CP-202 (1 caso) | Detectada | CP-202: `AssertionError`: assert '' == 'Caja de tornillos 6x40' |
| M19 | el formulario del fraccionado no trae sus datos actuales | `forms.py` | CP-203 | CP-203 (1 caso) | Detectada | CP-203: `AssertionError`: assert None == 'Caja de clavos 2 pulgadas - a granel' |
| M20 | la confirmación nombra el nombre nuevo y no el actual | `productos.py` | CP-205 | CP-205 (1 caso) | Detectada | CP-205: `assert '&quot;caja de tornillos 6x40&quot;' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angos…` |
| M21 | "Guardar" pide la confirmación aunque haya errores | `productos.py` | CP-212, CP-213 | CP-210, CP-212, CP-213, CP-214 (18 casos) | Detectada | CP-212: `KeyError`: 'form' |
| M22 | "Cancelar" no conserva los cambios | `productos.py` | CP-206 | CP-206 (1 caso) | Detectada | CP-206: `AssertionError`: assert 'Caja de tornillos 6x40' == 'Caja de tornillos 8x50' |
| M23 | "Confirmar" no recarga la pantalla | `productos.py` | CP-207, CP-209, CP-216 | CP-207, CP-209, CP-216 (3 casos) | Detectada | CP-207: `assert None == 'true'` |
| M24 | el mensaje de éxito no nombra el producto | `productos.py` | CP-207, CP-209 | CP-207, CP-209 (2 casos) | Detectada | CP-207: `assert 'producto &quot;caja de tornillos 8x50&quot; modificado con éxito' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n da…` |
| M25 | el anuncio nombra el nombre anterior | `productos.py` | CP-207, CP-209 | CP-207, CP-209, CP-216 (3 casos) | Detectada | CP-207: `AssertionError`: assert [{'usuario': ...': True, ...}] == [{'usuario': ...': True, ...}] |
| M26 | la operación se anuncia con otro nombre | `productos.py` | CP-207, CP-208, CP-209, CP-216 | CP-207, CP-208, CP-209, CP-216 (4 casos) | Detectada | CP-207: `AssertionError`: assert [{'usuario': ...': True, ...}] == [{'usuario': ...': True, ...}] |
| M27 | la falla inesperada no se informa | `productos.py` | CP-216 | CP-216 (1 caso) | Detectada | CP-216: `assert 'no se pudo' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <meta char...to) {\n i…` |
| M28 | si al confirmar los datos ya no son válidos, se recarga en lugar de volver al formulario | `productos.py` | CP-215 | CP-215 (1 caso) | Detectada | CP-215: `assert 'HX-Refresh' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Refresh': 'true', 'X-Frame-Options': 'DENY', 'Content-Length': '…` |
| M29 | el nombre admite 90 caracteres | `forms.py` | CP-214 | CP-214 (1 caso) | Detectada | CP-214: `assert ('está seguro' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"…` |
| M30 | el nombre admite solo 88 caracteres | `forms.py` | CP-214 | CP-214 (1 caso) | Detectada | CP-214: `assert ('está seguro' in '\n\n<div class="modal-fondo">\n <div class="modal-caja" role="dialog" aria-modal="true"\n aria-labelledby=...">can…` |
| M31 | el nombre no es obligatorio | `forms.py` | CP-212 | CP-212 (1 caso) | Detectada | CP-212: `KeyError`: 'form' |
| M32 | la marca no es obligatoria | `forms.py` | CP-212 | CP-212 (1 caso) | Detectada | CP-212: `KeyError`: 'form' |
| M33 | el stock no es obligatorio | `forms.py` | CP-212 | CP-212 (1 caso) | Detectada | CP-212: `KeyError`: 'form' |
| M34 | el stock acepta negativos | `forms.py` | CP-212 | CP-212 (1 caso) | Detectada | CP-212: `KeyError`: 'form' |
| M35 | el stock acepta decimales | `forms.py` | CP-212 | CP-212 (1 caso) | Detectada | CP-212: `KeyError`: 'form' |
| M36 | el precio de compra no es obligatorio | `forms.py` | CP-212 | CP-212 (1 caso) | Detectada | CP-212: `TypeError`: '<' not supported between instances of 'NoneType' and 'int' |
| M37 | el precio de compra acepta tres decimales | `forms.py` | CP-212 | CP-212 (1 caso) | Detectada | CP-212: `KeyError`: 'form' |
| M38 | el precio de compra acepta negativos | `forms.py` | CP-212 | CP-212 (1 caso) | Detectada | CP-212: `KeyError`: 'form' |
| M39 | el precio de compra no acepta 0 | `forms.py` | CP-211 | CP-211 (1 caso) | Detectada | CP-211: `AssertionError`: assert (Decimal('1000.00') == 0) |
| M40 | el formulario no controla el precio de venta máximo | `forms.py` | CP-212 | CP-212 (1 caso) | Detectada | CP-212: `KeyError`: 'form' |
| M41 | la reposición no es obligatoria | `forms.py` | CP-212 | CP-212 (1 caso) | Detectada | CP-212: `KeyError`: 'form' |
| M42 | la reposición acepta cero | `forms.py` | CP-212 | CP-212 (1 caso) | Detectada | CP-212: `KeyError`: 'form' |
| M43 | el nombre del fraccionado admite 101 caracteres | `forms.py` | CP-214 | CP-214 (1 caso) | Detectada | CP-214: `assert ('está seguro' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"…` |
| M44 | el nombre del fraccionado admite solo 99 caracteres | `forms.py` | CP-214 | CP-214 (1 caso) | Detectada | CP-214: `assert ('está seguro' in '\n\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angosta" role="dialog" aria-modal="true"\n ...">…` |
| M45 | el nombre del fraccionado no es obligatorio | `forms.py` | CP-213 | CP-213 (1 caso) | Detectada | CP-213: `KeyError`: 'form' |
| M46 | el stock del fraccionado no es obligatorio | `forms.py` | CP-213 | CP-213 (1 caso) | Detectada | CP-213: `TypeError`: '<' not supported between instances of 'NoneType' and 'int' |
| M47 | el stock del fraccionado acepta negativos | `forms.py` | CP-213 | CP-213 (1 caso) | Detectada | CP-213: `KeyError`: 'form' |
| M48 | el stock por unidades acepta decimales | `forms.py` | CP-210 | CP-210 (1 caso) | Detectada | CP-210: `assert ('está seguro' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"…` |
| M49 | el stock por peso no acepta decimales | `forms.py` | CP-210 | CP-210 (1 caso) | Detectada | CP-210: `assert ('está seguro' in '\n\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angosta" role="dialog" aria-modal="true"\n ...">…` |
| M50 | el stock por peso acepta tres decimales | `forms.py` | CP-210 | CP-210 (1 caso) | Detectada | CP-210: `assert ('está seguro' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"…` |
| M51 | el stock por unidades rechaza también los enteros | `forms.py` | CP-210 | CP-209, CP-210, CP-214 (3 casos) | Detectada | CP-210: `assert ('está seguro' in '\n\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angosta" role="dialog" aria-modal="true"\n ...">…` |

---

## 5. Hallazgos

- **Todos los casos fallan por su propia regla**, incluidos los 2 que en la fase roja pasaban porque verifican que algo no ocurra: CP-199 con el cajero (M07: un rol sin el permiso puede modificar) y CP-200 sin el permiso (M08: el botón se muestra sin el permiso).
- **No quedan reglas sin un caso que las verifique:** se detectan todas las mutaciones.

---

## 6. Conclusión

- **Los 48 casos nuevos fallan cuando se rompe la regla que verifican.** Con la fase roja 27, cada caso tiene las dos evidencias.
- **Se detectan las 51 mutaciones.**

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `mutacion10/catalogo.py` (M01 a M51), `mutacion10/ejecutar.py`, `mutacion10/res_MNN.xml` y `mutacion10/resultados.json`.
