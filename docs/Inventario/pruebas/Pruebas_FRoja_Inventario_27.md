# Pruebas — Fase roja 27 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 4, modificación de productos (CU-02 y CU-05) |
| **Pruebas** | `apps/inventario/tests/test_vistas_modificar_producto.py` y CP-199 en `apps/usuarios/tests/test_servicios.py`: los 48 casos nuevos (CP-198 a CP-216) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 12) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_27.md](Pruebas_FVerde_Inventario_27.md) |
| **Cambios en el proyecto** | Se agregaron las pruebas, la sección 12 del documento de pruebas y las decisiones D-110 a D-114, con la aprobación del autor. El estado inicial se reprodujo en una copia. |

Este documento incluye **solo las pruebas nuevas**.

> **Por qué se hizo sobre una copia.** La modificación ya tenía una implementación anterior (tres vistas y el botón de cada fila). Para ver cada prueba fallar como al empezar con TDD, esas piezas se vaciaron en una copia, igual que en las fases rojas 19, 20 y 25. La vista y la URL de "Cancelar", que no existían, se agregaron vacías en la copia.

---

## 1. Objetivo y método

**Estado inicial del paso 4.** Lo que ejercitan las pruebas nuevas, sin implementar:

| Pieza | Qué es | Dónde | Estado |
|---|---|---|---|
| P1 | Vistas de la modificación | `views/productos.py: editar_producto, confirmar_edicion_producto, aplicar_edicion_producto` | Implementación anterior **vaciada en la copia** (incluido su control de sesión): devuelven una respuesta vacía. |
| P2 | Botón de modificar de cada producto | `_tabla_productos.html` | Botón anterior **quitado en la copia** (se mostraba siempre, sin consultar el permiso). |
| P3 | Permiso `inventario.modificar_producto` | `apps/usuarios/servicios.py` | Todavía no existe en los permisos provisorios: nadie lo tiene. |
| P4 | "Cancelar" en la confirmación | `views/productos.py: volver_edicion_producto, y su URL` | No existía (D-111). Se agregó **vacía en la copia**, para que las pruebas fallen por su regla y no por la dirección faltante. |

Se mantienen los modelos (con su operación `modificar`, ya probada) y la pantalla del inventario.

**Ejecución** (en la copia, con su propia base de prueba `test_gamagestion_roja27`): `pytest apps/inventario/tests/test_vistas_modificar_producto.py apps/usuarios/tests/test_servicios.py::TestTienePermiso::test_permiso_de_modificar_producto --no-migrations --create-db`.

---

## 2. Resumen

| Dato | Valor |
|---|---|
| Casos nuevos ejecutados | **48** (19 CP) |
| Fallaron | **46**, todos por su regla (sección 5.1) |
| Pasaron | **2**: verifican que algo **no** ocurra (sección 5.2) |

---

## 3. Resultado por caso de prueba (estado inicial)

| CP | Caso | Piezas de su regla | Resultado | Error obtenido |
|---|---|---|---|---|
| CP-198 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_edicion_producto-post]` | Vistas de la modificación | FALLÓ | `assert 200 == 302` |
| CP-198 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_edicion_producto-post]` | Vistas de la modificación | FALLÓ | `assert 200 == 302` |
| CP-198 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:editar_producto-get]` | Vistas de la modificación | FALLÓ | `assert 200 == 302` |
| CP-198 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_edicion_producto-post]` | Vistas de la modificación | FALLÓ | `assert 200 == 302` |
| CP-199 | `test_permiso_de_modificar_producto[cajero-False]` | Permiso `inventario.modificar_producto` | PASÓ | — |
| CP-199 | `test_permiso_de_modificar_producto[empleado-True]` | Permiso `inventario.modificar_producto` | FALLÓ | `AssertionError`: assert False is True |
| CP-199 | `test_permiso_de_modificar_producto[gerente-True]` | Permiso `inventario.modificar_producto` | FALLÓ | `AssertionError`: assert False is True |
| CP-200 | `test_boton_de_modificar_segun_el_permiso[False]` | Botón de modificar de cada producto, Permiso `inventario.modificar_producto` | PASÓ | — |
| CP-200 | `test_boton_de_modificar_segun_el_permiso[True]` | Botón de modificar de cada producto, Permiso `inventario.modificar_producto` | FALLÓ | `assert ('/inventario/productos/5/editar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n …` |
| CP-201 | `test_sin_el_permiso_de_modificar` | Vistas de la modificación, Permiso `inventario.modificar_producto`, "Cancelar" en la confirmación | FALLÓ | `assert 'no tiene acceso' in ''` |
| CP-202 | `test_formulario_del_empaquetado_con_sus_datos_actuales` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-203 | `test_formulario_del_fraccionado_con_sus_datos_actuales` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_edicion_producto-dado_de_baja]` | Vistas de la modificación | FALLÓ | `assert 'no existe' in ''` |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_edicion_producto-inexistente]` | Vistas de la modificación | FALLÓ | `assert 'no existe' in ''` |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:confirmar_edicion_producto-dado_de_baja]` | Vistas de la modificación | FALLÓ | `assert 'no existe' in ''` |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:confirmar_edicion_producto-inexistente]` | Vistas de la modificación | FALLÓ | `assert 'no existe' in ''` |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:editar_producto-dado_de_baja]` | Vistas de la modificación | FALLÓ | `assert 'no existe' in ''` |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:editar_producto-inexistente]` | Vistas de la modificación | FALLÓ | `assert 'no existe' in ''` |
| CP-205 | `test_guardar_pide_confirmacion_sin_modificar` | Vistas de la modificación | FALLÓ | `AssertionError`: assert 'está seguro' in '' |
| CP-206 | `test_cancelar_vuelve_al_formulario_con_los_cambios` | "Cancelar" en la confirmación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-207 | `test_confirmar_modifica_el_empaquetado` | Vistas de la modificación | FALLÓ | `assert None == 'true'` |
| CP-208 | `test_modificar_un_empaquetado_actualiza_su_fraccionado` | Vistas de la modificación | FALLÓ | `assert <Marca: Bahco> == <Marca: Stanley>` |
| CP-209 | `test_confirmar_modifica_el_fraccionado` | Vistas de la modificación | FALLÓ | `assert None == 'true'` |
| CP-210 | `test_stock_del_fraccionado_segun_la_medicion[fraccionado-2-True]` | Vistas de la modificación | FALLÓ | `assert ('está seguro' in '') is True` |
| CP-210 | `test_stock_del_fraccionado_segun_la_medicion[fraccionado-2.5-False]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-210 | `test_stock_del_fraccionado_segun_la_medicion[fraccionado_por_peso-2.55-True]` | Vistas de la modificación | FALLÓ | `assert ('está seguro' in '') is True` |
| CP-210 | `test_stock_del_fraccionado_segun_la_medicion[fraccionado_por_peso-2.555-False]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-211 | `test_precio_de_compra_cero_es_valido` | Vistas de la modificación | FALLÓ | `AssertionError`: assert (Decimal('1000.00') == 0) |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios0-nombre]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios1-marca]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios10-cant_reposicion]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios2-cant_stock]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios3-cant_stock]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios4-cant_stock]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios5-precio_compra]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios6-precio_compra]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios7-precio_compra]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios8-precio_compra]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios9-cant_reposicion]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-213 | `test_un_dato_invalido_del_fraccionado_se_informa_en_su_campo[cambios0-nombre]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-213 | `test_un_dato_invalido_del_fraccionado_se_informa_en_su_campo[cambios1-cant_stock]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-213 | `test_un_dato_invalido_del_fraccionado_se_informa_en_su_campo[cambios2-cant_stock]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-214 | `test_largo_del_nombre[fraccionado-100-True]` | Vistas de la modificación | FALLÓ | `assert ('está seguro' in '') is True` |
| CP-214 | `test_largo_del_nombre[fraccionado-101-False]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-214 | `test_largo_del_nombre[paquete-89-True]` | Vistas de la modificación | FALLÓ | `assert ('está seguro' in '') is True` |
| CP-214 | `test_largo_del_nombre[paquete-90-False]` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-215 | `test_al_confirmar_los_datos_ya_no_son_validos` | Vistas de la modificación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-216 | `test_falla_inesperada_al_modificar` | Vistas de la modificación | FALLÓ | `assert None == 'true'` |

---

## 4. Ejecución contra la implementación anterior

En el proyecto, sin vaciar nada: pasan **5 de 48** (el control de sesión de las tres vistas anteriores, el botón que siempre se veía y el cajero sin el permiso, que nadie tiene). La implementación anterior **no funciona con el modelo actual**: busca el producto con el campo `activo`, que ya no existe (el modelo usa `baja`), así que casi todos los casos fallan con el mismo `FieldError`, que no corresponde a su regla. Los que usan "Cancelar" fallan porque su dirección no existe. Por eso hacía falta el estado inicial.

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-198 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_edicion_producto-post]` | PASÓ | — |
| CP-198 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_edicion_producto-post]` | PASÓ | — |
| CP-198 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:editar_producto-get]` | PASÓ | — |
| CP-198 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_edicion_producto-post]` | FALLÓ | `NoReverseMatch`: Reverse for 'volver_edicion_producto' not found. 'volver_edicion_producto' is not a valid view function or pattern name. |
| CP-199 | `test_permiso_de_modificar_producto[cajero-False]` | PASÓ | — |
| CP-199 | `test_permiso_de_modificar_producto[empleado-True]` | FALLÓ | `AssertionError`: assert False is True |
| CP-199 | `test_permiso_de_modificar_producto[gerente-True]` | FALLÓ | `AssertionError`: assert False is True |
| CP-200 | `test_boton_de_modificar_segun_el_permiso[False]` | FALLÓ | `assert ('/inventario/productos/6/editar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n …` |
| CP-200 | `test_boton_de_modificar_segun_el_permiso[True]` | PASÓ | — |
| CP-201 | `test_sin_el_permiso_de_modificar` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-202 | `test_formulario_del_empaquetado_con_sus_datos_actuales` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-203 | `test_formulario_del_fraccionado_con_sus_datos_actuales` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_edicion_producto-dado_de_baja]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_edicion_producto-inexistente]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:confirmar_edicion_producto-dado_de_baja]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:confirmar_edicion_producto-inexistente]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:editar_producto-dado_de_baja]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-204 | `test_producto_inexistente_o_dado_de_baja[inventario:editar_producto-inexistente]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-205 | `test_guardar_pide_confirmacion_sin_modificar` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-206 | `test_cancelar_vuelve_al_formulario_con_los_cambios` | FALLÓ | `NoReverseMatch`: Reverse for 'volver_edicion_producto' not found. 'volver_edicion_producto' is not a valid view function or pattern name. |
| CP-207 | `test_confirmar_modifica_el_empaquetado` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-208 | `test_modificar_un_empaquetado_actualiza_su_fraccionado` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-209 | `test_confirmar_modifica_el_fraccionado` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-210 | `test_stock_del_fraccionado_segun_la_medicion[fraccionado-2-True]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-210 | `test_stock_del_fraccionado_segun_la_medicion[fraccionado-2.5-False]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-210 | `test_stock_del_fraccionado_segun_la_medicion[fraccionado_por_peso-2.55-True]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-210 | `test_stock_del_fraccionado_segun_la_medicion[fraccionado_por_peso-2.555-False]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-211 | `test_precio_de_compra_cero_es_valido` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios0-nombre]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios1-marca]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios10-cant_reposicion]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios2-cant_stock]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios3-cant_stock]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios4-cant_stock]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios5-precio_compra]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios6-precio_compra]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios7-precio_compra]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios8-precio_compra]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios9-cant_reposicion]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-213 | `test_un_dato_invalido_del_fraccionado_se_informa_en_su_campo[cambios0-nombre]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-213 | `test_un_dato_invalido_del_fraccionado_se_informa_en_su_campo[cambios1-cant_stock]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-213 | `test_un_dato_invalido_del_fraccionado_se_informa_en_su_campo[cambios2-cant_stock]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-214 | `test_largo_del_nombre[fraccionado-100-True]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-214 | `test_largo_del_nombre[fraccionado-101-False]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-214 | `test_largo_del_nombre[paquete-89-True]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-214 | `test_largo_del_nombre[paquete-90-False]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-215 | `test_al_confirmar_los_datos_ya_no_son_validos` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-216 | `test_falla_inesperada_al_modificar` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |

---

## 5. Análisis

### 5.1 Los casos que fallan, fallan por su regla

Con las vistas vaciadas, cada pedido devuelve una página vacía: no hay control de sesión (CP-198), ni formulario con los datos actuales (CP-202, CP-203, `'NoneType' object is not subscriptable`), ni aviso de que el producto no existe (CP-204), ni confirmación (CP-205), ni vuelta con los cambios (CP-206), ni modificación con su recarga, su anuncio y su mensaje (CP-207 a CP-211, CP-216), ni errores en su campo (CP-212 a CP-215). El permiso de modificar no existe (CP-199, gerente y empleado), el botón no está (CP-200, con permiso) y sin permiso no se informa la falta de acceso (CP-201).

### 5.2 Casos que pasan sin la funcionalidad

| Caso | Por qué pasa | Evidencia pendiente |
|---|---|---|
| `test_permiso_de_modificar_producto[cajero-False]` (CP-199) | Verifica que algo **no** ocurra: un rol sin el permiso no lo tiene; sin el permiso, nadie lo tiene. | Verificación por mutación. |
| `test_boton_de_modificar_segun_el_permiso[False]` (CP-200) | Verifica que algo **no** ocurra: sin el permiso de modificar, el botón no aparece; sin botón, tampoco aparece. | Verificación por mutación. |

**Próximo paso:** presentar al autor la implementación del paso 4 y registrar `Pruebas_FVerde_Inventario_28.md`.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `roja27/vaciar.py`, `roja27/inicial.xml` (estado inicial), `roja27/actual.xml` (implementación anterior) y `roja27/generar_reporte.py`.
