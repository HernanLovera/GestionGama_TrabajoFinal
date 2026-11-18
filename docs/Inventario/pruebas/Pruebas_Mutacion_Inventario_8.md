# Pruebas: verificación por mutación, Inventario, ejecución 8

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 3, alta de producto empaquetado (CU-01) y de su fraccionado (CU-04) |
| **Pruebas** | Los 33 casos nuevos (CP-181 a CP-197) que pasan en la [fase verde 26](Pruebas_FVerde_Inventario_26.md) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 11) |
| **Fase roja** | [Pruebas_FRoja_Inventario_25.md](Pruebas_FRoja_Inventario_25.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_7.md](Pruebas_Mutacion_Inventario_7.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Objetivo y método

Mismo método que las verificaciones anteriores:
1. Copia del proyecto con su propia base de prueba (`test_gamagestion_mutacion8`). Línea base: **55 casos pasan** en los dos archivos de pruebas (`test_vistas_alta_producto.py` y `test_servicios.py`), entre ellos los 33 nuevos.
2. Cada mutación rompe una sola regla de la implementación del paso 3: en las vistas, en el formulario, en el permiso o en las plantillas.
3. Se corrieron las pruebas de los dos archivos y se registró qué casos pasaron a fallar. Después se restauró la copia.
4. Para cada caso se buscó al menos una mutación de su propia regla que lo haga fallar.

Al cruzar los resultados del primer catálogo (M01 a M49) quedaron dos casos sin una mutación de su regla: el nombre de 89 caracteres (válido) y "al confirmar, los datos ya no son válidos". Se agregaron M50 y M51.

Las mutaciones M12 y M44 a M49 rompen reglas que **ningún caso dice verificar**. Se incluyeron para saber si alguna prueba las cubre igual: la columna "CP que deberían detectarla" queda vacía.

**Comando por mutación** (en la copia): `pytest apps/inventario/tests/test_vistas_alta_producto.py apps/usuarios/tests/test_servicios.py --no-migrations --create-db`

---

## 2. Resumen

| Dato | Valor |
|---|---|
| Mutaciones ejecutadas | **51** |
| Detectadas | **44** |
| No detectadas | **7**: M12, M44, M45, M46, M47, M48, M49 (sección 5.2) |
| Casos verificados | **33** (17 CP) |
| Casos que fallan con una mutación de su propia regla | **33** |

---

## 3. Resultado por caso de prueba

| CP | Caso | Mutaciones de su regla que lo hacen fallar | Error obtenido (ejemplo) | Otras |
|---|---|---|---|---|
| CP-181 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:agregar_producto-get]` | M01 | M01: `assert 200 == 302` | 0 |
| CP-181 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_agregar-post]` | M04 | M04: `assert 200 == 302` | 0 |
| CP-181 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_agregar-post]` | M02 | M02: `assert 200 == 302` | 0 |
| CP-181 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_agregar-post]` | M03 | M03: `assert 200 == 302` | 0 |
| CP-182 | `test_permiso_de_alta_de_producto[cajero-False]` | M07 | M07: `AssertionError`: assert True is False | 0 |
| CP-182 | `test_permiso_de_alta_de_producto[empleado-True]` | M05 | M05: `AssertionError`: assert False is True | 0 |
| CP-182 | `test_permiso_de_alta_de_producto[gerente-True]` | M06 | M06: `AssertionError`: assert False is True | 0 |
| CP-183 | `test_boton_de_alta_segun_el_permiso[False]` | M08 | M08: `assert ('/inventario/productos/agregar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <…` | 0 |
| CP-183 | `test_boton_de_alta_segun_el_permiso[True]` | M09 | M09: `assert ('/inventario/productos/agregar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <…` | 1 |
| CP-184 | `test_sin_el_permiso_de_alta` | M10, M11, M13, M14 | M10: `assert 'no tiene acceso' in '\n\n\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-ancha" role="dialog" aria-modal="true"\n ..…` | 0 |
| CP-185 | `test_el_formulario_ofrece_las_clasificaciones_activas` | M15, M16, M17, M18 | M15: `assert {<Marca: Bahc...Marca: Vieja>} == {<Marca: Bahco>}` | 1 |
| CP-186 | `test_agregar_pide_confirmacion_sin_registrar` | M19 | M19: `assert '&quot;caja de tornillos 6x40&quot;' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angos…` | 1 |
| CP-187 | `test_cancelar_vuelve_al_formulario_con_los_datos` | M21 | M21: `AssertionError`: assert None == 'Caja de tornillos 6x40' | 1 |
| CP-188 | `test_confirmar_registra_el_producto` | M22, M23, M26, M27, M28 | M23: `assert 'producto &quot;caja de tornillos 6x40&quot; registrado con éxito' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n da…` | 1 |
| CP-189 | `test_confirmar_un_fraccionable_registra_los_dos_productos` | M24, M25, M26, M27 | M24: `assert 'productos &quot;caja de tornillos 6x40&quot; y &quot;caja de tornillos 6x40 - a granel&quot; registrados con éxito' in '\n<!doctype …` | 1 |
| CP-190 | `test_los_datos_opcionales_pueden_quedar_vacios` | M30 | M30: `DoesNotExist`: ProductoEmpaquetado matching query does not exist. | 1 |
| CP-191 | `test_los_codigos_se_convierten_a_mayusculas` | M31, M32 | M31: `AssertionError`: assert False | 1 |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios0-nombre]` | M20, M42 | M42: `KeyError`: 'form' | 1 |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios1-cod_producto]` | M20 | M20: `KeyError`: 'form' | 1 |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios2-cod_producto]` | M20, M34 | M34: `KeyError`: 'form' | 1 |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios3-marca]` | M20, M43 | M43: `KeyError`: 'form' | 1 |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios4-tipo_medicion]` | M20 | M20: `KeyError`: 'form' | 1 |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios5-cant_paquete]` | M20, M39 | M39: `KeyError`: 'form' | 1 |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios6-precio_compra]` | M20, M40 | M40: `KeyError`: 'form' | 1 |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios7-umbral_minimo]` | M20, M41 | M41: `KeyError`: 'form' | 1 |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios8-cod_fraccionable]` | M20, M38 | M38: `KeyError`: 'form' | 1 |
| CP-193 | `test_largo_del_nombre[89-True]` | M50 | M50: `assert ('está seguro' in '\n\n\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-ancha" role="dialog" aria-modal="true"\n ...e\…` | 1 |
| CP-193 | `test_largo_del_nombre[90-False]` | M33 | M33: `assert ('está seguro' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"…` | 2 |
| CP-194 | `test_codigo_repetido_informa_el_producto_que_lo_tiene[paquete-TOR001-caja de tornillos 6x40]` | M35, M36 | M35: `AssertionError`: assert ('caja de tornillos 6x40' in 'ya existe un producto con ese código.') | 2 |
| CP-194 | `test_codigo_repetido_informa_el_producto_que_lo_tiene[paquete_fraccionable-CLV001F-caja de clavos 2 pulgadas - a granel]` | M35, M36 | M35: `AssertionError`: assert ('caja de clavos 2 pulgadas - a granel' in 'ya existe un producto con ese código.') | 2 |
| CP-195 | `test_codigo_del_fraccionado_repetido` | M37 | M37: `KeyError`: 'form' | 2 |
| CP-196 | `test_al_confirmar_los_datos_ya_no_son_validos` | M51 | M51: `assert 'HX-Refresh' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Refresh': 'true', 'X-Frame-Options': 'DENY', 'Content-Length': '…` | 1 |
| CP-197 | `test_falla_inesperada_al_registrar` | M22, M26, M27, M28, M29 | M29: `assert 'no se pudo' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <meta char...to) {\n i…` | 1 |

---

## 4. Resultado por mutación

| Mutación | Regla alterada | Archivo | CP que deberían detectarla | CP que la detectaron | Resultado | Error (en un CP esperado, si lo hubo) |
|---|---|---|---|---|---|---|
| M01 | el formulario de alta no exige sesión | `productos.py` | CP-181 | CP-181 (1 caso) | Detectada | CP-181: `assert 200 == 302` |
| M02 | "Agregar" no exige sesión | `productos.py` | CP-181 | CP-181 (1 caso) | Detectada | CP-181: `assert 200 == 302` |
| M03 | "Cancelar" no exige sesión | `productos.py` | CP-181 | CP-181 (1 caso) | Detectada | CP-181: `assert 200 == 302` |
| M04 | "Confirmar" no exige sesión | `productos.py` | CP-181 | CP-181 (1 caso) | Detectada | CP-181: `assert 200 == 302` |
| M05 | el empleado no tiene el permiso de alta | `servicios.py` | CP-182 | CP-182, CP-183, CP-185, CP-186, CP-187, CP-188, CP-189, CP-190, CP-191, CP-192, CP-193, CP-194, CP-195, CP-196, CP-197 (25 casos) | Detectada | CP-182: `AssertionError`: assert False is True |
| M06 | el gerente no tiene el permiso de alta | `servicios.py` | CP-182 | CP-182 (1 caso) | Detectada | CP-182: `AssertionError`: assert False is True |
| M07 | un rol sin el permiso puede dar de alta | `servicios.py` | CP-182 | CP-182 (1 caso) | Detectada | CP-182: `AssertionError`: assert True is False |
| M08 | el botón de alta se muestra sin el permiso | `inventario.html` | CP-183 | CP-183 (1 caso) | Detectada | CP-183: `assert ('/inventario/productos/agregar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <…` |
| M09 | el botón de alta no se muestra con el permiso | `inventario.html` | CP-183 | CP-183 (1 caso) | Detectada | CP-183: `assert ('/inventario/productos/agregar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <…` |
| M10 | el formulario de alta no controla el permiso | `productos.py` | CP-184 | CP-184 (1 caso) | Detectada | CP-184: `assert 'no tiene acceso' in '\n\n\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-ancha" role="dialog" aria-modal="true"\n ..…` |
| M11 | "Agregar" no controla el permiso | `productos.py` | CP-184 | CP-184 (1 caso) | Detectada | CP-184: `assert 'no tiene acceso' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdial…` |
| M12 | "Cancelar" no controla el permiso | `productos.py` |  | — (0 casos) | **No detectada** | — |
| M13 | "Confirmar" no controla el permiso | `productos.py` | CP-184 | CP-184 (1 caso) | Detectada | CP-184: `assert 'no tiene acceso' in ''` |
| M14 | el modal no informa la falta de acceso | `_modal_agregar_producto.html` | CP-184 | CP-184 (1 caso) | Detectada | CP-184: `assert 'no tiene acceso' in '\n\n\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-ancha" role="dialog" aria-modal="true"\n ..…` |
| M15 | la marca ofrece las dadas de baja | `forms.py` | CP-185 | CP-185 (1 caso) | Detectada | CP-185: `assert {<Marca: Bahc...Marca: Vieja>} == {<Marca: Bahco>}` |
| M16 | la categoría ofrece solo las raíz | `forms.py` | CP-185 | CP-185 (1 caso) | Detectada | CP-185: `assert {<Categoria: Fijaciones>} == {<Categoria: ...a: Tornillos>}` |
| M17 | el modelo ofrece los dados de baja | `forms.py` | CP-185 | CP-185 (1 caso) | Detectada | CP-185: `assert {<Modelo: B64...Modelo: Z900>} == {<Modelo: B640>}` |
| M18 | el tamaño ofrece los dados de baja | `forms.py` | CP-185 | CP-185 (1 caso) | Detectada | CP-185: `assert {<Tamano: 6x4...ano: Gigante>} == {<Tamano: 6x40 mm>}` |
| M19 | la confirmación no nombra el producto | `productos.py` | CP-186 | CP-186 (1 caso) | Detectada | CP-186: `assert '&quot;caja de tornillos 6x40&quot;' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angos…` |
| M20 | "Agregar" pide la confirmación aunque haya errores | `productos.py` | CP-192 | CP-192, CP-193, CP-194, CP-195 (13 casos) | Detectada | CP-192: `KeyError`: 'form' |
| M21 | "Cancelar" no conserva los datos | `productos.py` | CP-187 | CP-187 (1 caso) | Detectada | CP-187: `AssertionError`: assert None == 'Caja de tornillos 6x40' |
| M22 | "Confirmar" no recarga la pantalla | `productos.py` | CP-188, CP-197 | CP-188, CP-197 (2 casos) | Detectada | CP-188: `assert None == 'true'` |
| M23 | el mensaje de éxito no se informa | `productos.py` | CP-188 | CP-188 (1 caso) | Detectada | CP-188: `assert 'producto &quot;caja de tornillos 6x40&quot; registrado con éxito' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n da…` |
| M24 | el mensaje de éxito de un fraccionable no nombra a los dos | `productos.py` | CP-189 | CP-189 (1 caso) | Detectada | CP-189: `assert 'productos &quot;caja de tornillos 6x40&quot; y &quot;caja de tornillos 6x40 - a granel&quot; registrados con éxito' in '\n<!doctype …` |
| M25 | el anuncio y el mensaje no nombran al fraccionado | `productos.py` | CP-189 | CP-189 (1 caso) | Detectada | CP-189: `AssertionError`: assert [{'usuario': ...': True, ...}] == [{'usuario': ...': True, ...}] |
| M26 | la operación se anuncia con otro nombre | `productos.py` | CP-188, CP-189, CP-197 | CP-188, CP-189, CP-197 (3 casos) | Detectada | CP-188: `AssertionError`: assert [{'usuario': ...': True, ...}] == [{'usuario': ...': True, ...}] |
| M27 | los mensajes no se muestran en la pantalla | `inventario.html` | CP-188, CP-189, CP-197 | CP-188, CP-189, CP-197 (3 casos) | Detectada | CP-188: `assert 'producto &quot;caja de tornillos 6x40&quot; registrado con éxito' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n da…` |
| M28 | los mensajes se muestran debajo de la lista | `inventario.html` | CP-188, CP-197 | CP-188, CP-197 (2 casos) | Detectada | CP-188: `assert 43953 < 34385` |
| M29 | la falla inesperada no se informa | `productos.py` | CP-197 | CP-197 (1 caso) | Detectada | CP-197: `assert 'no se pudo' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <meta char...to) {\n i…` |
| M30 | los datos opcionales son obligatorios | `forms.py` | CP-190 | CP-190 (1 caso) | Detectada | CP-190: `DoesNotExist`: ProductoEmpaquetado matching query does not exist. |
| M31 | el código no se pasa a mayúsculas | `forms.py` | CP-191 | CP-191 (1 caso) | Detectada | CP-191: `AssertionError`: assert False |
| M32 | el código del fraccionado no se pasa a mayúsculas | `forms.py` | CP-191 | CP-191 (1 caso) | Detectada | CP-191: `AssertionError`: assert False |
| M33 | el nombre admite 90 caracteres | `forms.py` | CP-193 | CP-193 (1 caso) | Detectada | CP-193: `assert ('está seguro' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"…` |
| M34 | el código acepta espacios | `forms.py` | CP-192 | CP-192 (1 caso) | Detectada | CP-192: `KeyError`: 'form' |
| M35 | el código repetido no nombra al producto que lo tiene | `forms.py` | CP-194 | CP-194 (2 casos) | Detectada | CP-194: `AssertionError`: assert ('caja de tornillos 6x40' in 'ya existe un producto con ese código.') |
| M36 | el formulario no controla el código repetido | `forms.py` | CP-194 | CP-194 (2 casos) | Detectada | CP-194: `KeyError`: 'form' |
| M37 | el formulario no controla el código del fraccionado repetido | `forms.py` | CP-195 | CP-195 (1 caso) | Detectada | CP-195: `KeyError`: 'form' |
| M38 | un fraccionable se acepta sin código de fraccionado | `forms.py` | CP-192 | CP-192 (1 caso) | Detectada | CP-192: `KeyError`: 'form' |
| M39 | el contenido por paquete acepta cero | `forms.py` | CP-192 | CP-192 (1 caso) | Detectada | CP-192: `KeyError`: 'form' |
| M40 | el precio de compra acepta negativos | `forms.py` | CP-192 | CP-192 (1 caso) | Detectada | CP-192: `KeyError`: 'form' |
| M41 | el umbral acepta decimales | `forms.py` | CP-192 | CP-192 (1 caso) | Detectada | CP-192: `KeyError`: 'form' |
| M42 | el nombre no es obligatorio | `forms.py` | CP-192 | CP-192 (1 caso) | Detectada | CP-192: `KeyError`: 'form' |
| M43 | la marca no es obligatoria | `forms.py` | CP-192 | CP-192 (1 caso) | Detectada | CP-192: `KeyError`: 'form' |
| M44 | el código del fraccionado puede ser igual al del paquete | `forms.py` |  | — (0 casos) | **No detectada** | — |
| M45 | se acepta un código de fraccionado en un producto no fraccionable | `forms.py` |  | — (0 casos) | **No detectada** | — |
| M46 | el contenido por unidades acepta decimales | `forms.py` |  | — (0 casos) | **No detectada** | — |
| M47 | el formulario no controla el precio de venta máximo | `forms.py` |  | — (0 casos) | **No detectada** | — |
| M48 | la reposición acepta cero | `forms.py` |  | — (0 casos) | **No detectada** | — |
| M49 | el stock acepta negativos | `forms.py` |  | — (0 casos) | **No detectada** | — |
| M50 | el nombre admite solo 88 caracteres | `forms.py` | CP-193 | CP-193 (1 caso) | Detectada | CP-193: `assert ('está seguro' in '\n\n\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-ancha" role="dialog" aria-modal="true"\n ...e\…` |
| M51 | si al confirmar los datos ya no son válidos, se recarga en lugar de volver al formulario | `productos.py` | CP-196 | CP-196 (1 caso) | Detectada | CP-196: `assert 'HX-Refresh' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Refresh': 'true', 'X-Frame-Options': 'DENY', 'Content-Length': '…` |

---

## 5. Hallazgos

### 5.1 Todos los casos fallan por su propia regla

Los 33 casos fallan con al menos una mutación de su propia regla, incluidos los 2 que en la fase roja pasaban porque verifican que algo no ocurra: CP-182 con el cajero (M07: un rol sin el permiso puede dar de alta) y CP-183 sin el permiso (M08: el botón se muestra sin el permiso).

### 5.2 Mutaciones no detectadas: reglas sin un caso que las verifique

| Mutación | Regla | Por qué no se detecta |
|---|---|---|
| M12 | "Cancelar" controla el permiso de alta. | CP-184 prueba sin el permiso el formulario, "Agregar" y "Confirmar", pero no "Cancelar". |
| M44 | El código del fraccionado debe ser distinto del código del paquete. | Ningún caso de la pantalla carga el mismo código en los dos. |
| M45 | No se carga un código de fraccionado en un producto no fraccionable (D-57). | Ningún caso de la pantalla lo prueba (el modelo sí: CP-113). |
| M46 | Si se mide por unidades, el contenido por paquete es entero. | Ningún caso de la pantalla lo prueba. |
| M47 | El precio de venta resultante no puede superar el máximo (D-59). | Ningún caso de la pantalla lo prueba (el modelo sí: CP-114). |
| M48 | La cantidad de reposición es mayor a cero. | Ningún caso de la pantalla lo prueba. |
| M49 | El stock no puede ser negativo. | Ningún caso de la pantalla lo prueba. |

Son reglas que el formulario valida por decisión del autor (todas las de CU-01 paso 6 y sus excepciones), pero para las que CP-192 tomó solo una muestra. El modelo las sigue controlando al registrar, así que no se puede registrar un producto que las incumpla; lo que no está verificado es que la pantalla las informe al presionar "Agregar". Quedan a decisión del autor.

---

## 6. Conclusión

- **Los 33 casos nuevos fallan cuando se rompe la regla que verifican.** Con la fase roja 25, cada caso tiene las dos evidencias.
- **44 de las 51 mutaciones se detectan.** Las 7 restantes muestran reglas del formulario (y el permiso de "Cancelar") que ningún caso verifica (sección 5.2).

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `mutacion8/catalogo.py` (M01 a M51), `mutacion8/ejecutar.py`, `mutacion8/res_MNN.xml` y `mutacion8/resultados.json`.
