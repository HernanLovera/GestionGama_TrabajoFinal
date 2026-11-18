# Pruebas — Fase roja 31 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 7, fraccionamiento de productos (CU-25) |
| **Pruebas** | `apps/inventario/tests/test_vistas_fraccionar.py` (CP-248, CP-250 a CP-267) y `apps/usuarios/tests/test_servicios.py` (CP-249): los 50 casos nuevos que se ejecutan; CP-268 se omite (integración con descuentos) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (secciones 16 y 17) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_31.md](Pruebas_FVerde_Inventario_31.md) |
| **Cambios en el proyecto** | Se agregaron las pruebas, las secciones 16 y 17 del documento de pruebas y las decisiones D-129 a D-138, con la aprobación del autor. El estado inicial se reprodujo en una copia. |

Este documento incluye **solo las pruebas nuevas**.

> **Por qué se hizo sobre una copia.** El fraccionamiento ya tenía una implementación anterior (cuatro vistas y el botón en la fila del fraccionado). Para ver cada prueba fallar como al empezar con TDD, esas piezas se vaciaron en una copia, igual que en las fases rojas anteriores.

---

## 1. Objetivo y método

**Estado inicial del paso 7.** Lo que ejercitan las pruebas nuevas, sin implementar:

| Pieza | Qué es | Dónde | Estado |
|---|---|---|---|
| P1 | Vistas del fraccionamiento | `views/productos.py: fraccionar_producto, confirmar_fraccionar, volver_fraccionar, aplicar_fraccionar` | Implementación anterior **vaciada en la copia** (incluido su control de sesión): devuelven una respuesta vacía. Sus URL ya existían; ahora reciben el id del empaquetado (D-130). |
| P2 | Botón de fraccionar | `_tabla_productos.html` | Botón anterior **quitado en la copia** (se mostraba siempre en los fraccionados, sin consultar el permiso). |
| P3 | Permiso de fraccionar | `apps/usuarios/servicios.py: inventario.fraccionar_producto` | No existía (D-132): sin agregar nada, ningún rol lo tiene. |

Se mantienen los modelos (con su operación `fraccionar()`, ya probada, que también inicia la reposición automática al confirmarse) y la pantalla del inventario.

**Ejecución** (en la copia, con su propia base de prueba `test_gamagestion_roja31`): `pytest apps/inventario/tests/test_vistas_fraccionar.py apps/usuarios/tests/test_servicios.py::TestTienePermiso::test_permiso_de_fraccionar_producto --no-migrations --create-db`.

---

## 2. Resumen

| Dato | Valor |
|---|---|
| Casos nuevos ejecutados | **50** (20 CP; CP-268 se omite hasta adaptar el módulo de descuentos) |
| Fallaron | **48**, todos por su regla (sección 5.1) |
| Pasaron | **2**: verifican que algo **no** ocurra (sección 5.2) |

---

## 3. Resultado por caso de prueba (estado inicial)

| CP | Caso | Piezas de su regla | Resultado | Error obtenido |
|---|---|---|---|---|
| CP-248 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_fraccionar-post]` | Vistas del fraccionamiento | FALLÓ | `assert 200 == 302` |
| CP-248 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_fraccionar-post]` | Vistas del fraccionamiento | FALLÓ | `assert 200 == 302` |
| CP-248 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:fraccionar_producto-get]` | Vistas del fraccionamiento | FALLÓ | `assert 200 == 302` |
| CP-248 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_fraccionar-post]` | Vistas del fraccionamiento | FALLÓ | `assert 200 == 302` |
| CP-249 | `test_permiso_de_fraccionar_producto[cajero-False]` | Permiso de fraccionar | PASÓ | — |
| CP-249 | `test_permiso_de_fraccionar_producto[empleado-True]` | Permiso de fraccionar | FALLÓ | `AssertionError`: assert False is True |
| CP-249 | `test_permiso_de_fraccionar_producto[gerente-True]` | Permiso de fraccionar | FALLÓ | `AssertionError`: assert False is True |
| CP-250 | `test_boton_de_fraccionar_segun_el_permiso[False]` | Botón de fraccionar | PASÓ | — |
| CP-250 | `test_boton_de_fraccionar_segun_el_permiso[True]` | Botón de fraccionar | FALLÓ | `assert ('/inventario/productos/fraccionado/9/fraccionar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/te…` |
| CP-251 | `test_boton_de_fraccionar_solo_en_los_empaquetados_fraccionables` | Botón de fraccionar | FALLÓ | `assert 0 == 1` |
| CP-252 | `test_sin_el_permiso_de_fraccionar` | Vistas del fraccionamiento | FALLÓ | `assert 'no tiene acceso' in ''` |
| CP-253 | `test_formulario_con_los_datos_del_paquete[peso-textos1]` | Vistas del fraccionamiento | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-253 | `test_formulario_con_los_datos_del_paquete[unidades-textos0]` | Vistas del fraccionamiento | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_fraccionar-dado_de_baja]` | Vistas del fraccionamiento | FALLÓ | `assert 'el producto no existe' in ''` |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_fraccionar-inexistente]` | Vistas del fraccionamiento | FALLÓ | `assert 'el producto no existe' in ''` |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:confirmar_fraccionar-dado_de_baja]` | Vistas del fraccionamiento | FALLÓ | `assert 'el producto no existe' in ''` |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:confirmar_fraccionar-inexistente]` | Vistas del fraccionamiento | FALLÓ | `assert 'el producto no existe' in ''` |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:fraccionar_producto-dado_de_baja]` | Vistas del fraccionamiento | FALLÓ | `assert 'el producto no existe' in ''` |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:fraccionar_producto-inexistente]` | Vistas del fraccionamiento | FALLÓ | `assert 'el producto no existe' in ''` |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:volver_fraccionar-dado_de_baja]` | Vistas del fraccionamiento | FALLÓ | `assert 'el producto no existe' in ''` |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:volver_fraccionar-inexistente]` | Vistas del fraccionamiento | FALLÓ | `assert 'el producto no existe' in ''` |
| CP-255 | `test_producto_no_fraccionable[inventario:aplicar_fraccionar-fraccionado]` | Vistas del fraccionamiento | FALLÓ | `assert 'el producto es no fraccionable' in ''` |
| CP-255 | `test_producto_no_fraccionable[inventario:aplicar_fraccionar-no_fraccionable]` | Vistas del fraccionamiento | FALLÓ | `assert 'el producto es no fraccionable' in ''` |
| CP-255 | `test_producto_no_fraccionable[inventario:confirmar_fraccionar-fraccionado]` | Vistas del fraccionamiento | FALLÓ | `assert 'el producto es no fraccionable' in ''` |
| CP-255 | `test_producto_no_fraccionable[inventario:confirmar_fraccionar-no_fraccionable]` | Vistas del fraccionamiento | FALLÓ | `assert 'el producto es no fraccionable' in ''` |
| CP-255 | `test_producto_no_fraccionable[inventario:fraccionar_producto-fraccionado]` | Vistas del fraccionamiento | FALLÓ | `assert 'el producto es no fraccionable' in ''` |
| CP-255 | `test_producto_no_fraccionable[inventario:fraccionar_producto-no_fraccionable]` | Vistas del fraccionamiento | FALLÓ | `assert 'el producto es no fraccionable' in ''` |
| CP-255 | `test_producto_no_fraccionable[inventario:volver_fraccionar-fraccionado]` | Vistas del fraccionamiento | FALLÓ | `assert 'el producto es no fraccionable' in ''` |
| CP-255 | `test_producto_no_fraccionable[inventario:volver_fraccionar-no_fraccionable]` | Vistas del fraccionamiento | FALLÓ | `assert 'el producto es no fraccionable' in ''` |
| CP-256 | `test_sin_paquetes_disponibles[inventario:aplicar_fraccionar]` | Vistas del fraccionamiento | FALLÓ | `AssertionError`: assert 'no hay paquetes disponibles para fraccionar' in '' |
| CP-256 | `test_sin_paquetes_disponibles[inventario:confirmar_fraccionar]` | Vistas del fraccionamiento | FALLÓ | `AssertionError`: assert 'no hay paquetes disponibles para fraccionar' in '' |
| CP-256 | `test_sin_paquetes_disponibles[inventario:fraccionar_producto]` | Vistas del fraccionamiento | FALLÓ | `AssertionError`: assert 'no hay paquetes disponibles para fraccionar' in '' |
| CP-257 | `test_guardar_pide_confirmacion_sin_fraccionar` | Vistas del fraccionamiento | FALLÓ | `AssertionError`: assert 'está seguro' in '' |
| CP-258 | `test_advertencia_si_queda_por_debajo_del_umbral[30-False]` | Vistas del fraccionamiento | FALLÓ | `AssertionError`: assert 'está seguro' in '' |
| CP-258 | `test_advertencia_si_queda_por_debajo_del_umbral[31-True]` | Vistas del fraccionamiento | FALLÓ | `AssertionError`: assert 'está seguro' in '' |
| CP-259 | `test_cancelar_vuelve_al_formulario_con_la_cantidad` | Vistas del fraccionamiento | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-260 | `test_confirmar_fracciona[1-39-100-1 paquete de "Caja de clavos 2 pulgadas" \u2192 100 unidades de "Caja de clavos 2 pulgadas - a granel"-se fraccion\xf3 1 paquete de &quot;caja de clavos 2 pulgadas&quot; con \xe9xito]` | Vistas del fraccionamiento | FALLÓ | `assert None == 'true'` |
| CP-260 | `test_confirmar_fracciona[2-38-200-2 paquetes de "Caja de clavos 2 pulgadas" \u2192 200 unidades de "Caja de clavos 2 pulgadas - a granel"-se fraccionaron 2 paquetes de &quot;caja de clavos 2 pulgadas&quot; con \xe9xito]` | Vistas del fraccionamiento | FALLÓ | `assert None == 'true'` |
| CP-261 | `test_confirmar_un_producto_por_peso` | Vistas del fraccionamiento | FALLÓ | `AssertionError`: assert (Decimal('12....cimal('0.00')) == (Decimal('9'), Decimal('75')) |
| CP-262 | `test_confirmar_por_debajo_del_umbral_inicia_la_reposicion` | Vistas del fraccionamiento | FALLÓ | `assert None == 'true'` |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[-1]` | Vistas del fraccionamiento | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[0]` | Vistas del fraccionamiento | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[1.5]` | Vistas del fraccionamiento | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[]` | Vistas del fraccionamiento | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[dos]` | Vistas del fraccionamiento | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-264 | `test_una_cantidad_mayor_al_stock_informa_los_paquetes_disponibles` | Vistas del fraccionamiento | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-265 | `test_fraccionar_todo_el_stock` | Vistas del fraccionamiento | FALLÓ | `assert 'está seguro' in ''` |
| CP-266 | `test_al_confirmar_una_cantidad_invalida[0]` | Vistas del fraccionamiento | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-266 | `test_al_confirmar_una_cantidad_invalida[41]` | Vistas del fraccionamiento | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-267 | `test_falla_inesperada_al_fraccionar` | Vistas del fraccionamiento | FALLÓ | `assert None == 'true'` |

---

## 4. Ejecución contra la implementación anterior

En el proyecto, sin vaciar nada: pasan **6 de 50**: el control de sesión de los cuatro pedidos y los dos casos que verifican que algo no ocurra. Los demás fallan: las vistas anteriores buscan el producto por un atributo que ya no existe (`activo`) y reciben el id del fraccionado; el botón se mostraba sin consultar el permiso y llevaba al fraccionado; el permiso no existía.

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-248 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_fraccionar-post]` | PASÓ | — |
| CP-248 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_fraccionar-post]` | PASÓ | — |
| CP-248 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:fraccionar_producto-get]` | PASÓ | — |
| CP-248 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_fraccionar-post]` | PASÓ | — |
| CP-249 | `test_permiso_de_fraccionar_producto[cajero-False]` | PASÓ | — |
| CP-249 | `test_permiso_de_fraccionar_producto[empleado-True]` | FALLÓ | `AssertionError`: assert False is True |
| CP-249 | `test_permiso_de_fraccionar_producto[gerente-True]` | FALLÓ | `AssertionError`: assert False is True |
| CP-250 | `test_boton_de_fraccionar_segun_el_permiso[False]` | PASÓ | — |
| CP-250 | `test_boton_de_fraccionar_segun_el_permiso[True]` | FALLÓ | `assert ('/inventario/productos/fraccionado/9/fraccionar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/te…` |
| CP-251 | `test_boton_de_fraccionar_solo_en_los_empaquetados_fraccionables` | FALLÓ | `assert 0 == 1` |
| CP-252 | `test_sin_el_permiso_de_fraccionar` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-253 | `test_formulario_con_los_datos_del_paquete[peso-textos1]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-253 | `test_formulario_con_los_datos_del_paquete[unidades-textos0]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_fraccionar-dado_de_baja]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_fraccionar-inexistente]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:confirmar_fraccionar-dado_de_baja]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:confirmar_fraccionar-inexistente]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:fraccionar_producto-dado_de_baja]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:fraccionar_producto-inexistente]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:volver_fraccionar-dado_de_baja]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:volver_fraccionar-inexistente]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-255 | `test_producto_no_fraccionable[inventario:aplicar_fraccionar-fraccionado]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-255 | `test_producto_no_fraccionable[inventario:aplicar_fraccionar-no_fraccionable]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-255 | `test_producto_no_fraccionable[inventario:confirmar_fraccionar-fraccionado]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-255 | `test_producto_no_fraccionable[inventario:confirmar_fraccionar-no_fraccionable]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-255 | `test_producto_no_fraccionable[inventario:fraccionar_producto-fraccionado]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-255 | `test_producto_no_fraccionable[inventario:fraccionar_producto-no_fraccionable]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-255 | `test_producto_no_fraccionable[inventario:volver_fraccionar-fraccionado]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-255 | `test_producto_no_fraccionable[inventario:volver_fraccionar-no_fraccionable]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-256 | `test_sin_paquetes_disponibles[inventario:aplicar_fraccionar]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-256 | `test_sin_paquetes_disponibles[inventario:confirmar_fraccionar]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-256 | `test_sin_paquetes_disponibles[inventario:fraccionar_producto]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-257 | `test_guardar_pide_confirmacion_sin_fraccionar` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-258 | `test_advertencia_si_queda_por_debajo_del_umbral[30-False]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-258 | `test_advertencia_si_queda_por_debajo_del_umbral[31-True]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-259 | `test_cancelar_vuelve_al_formulario_con_la_cantidad` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-260 | `test_confirmar_fracciona[1-39-100-1 paquete de "Caja de clavos 2 pulgadas" \u2192 100 unidades de "Caja de clavos 2 pulgadas - a granel"-se fraccion\xf3 1 paquete de &quot;caja de clavos 2 pulgadas&quot; con \xe9xito]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-260 | `test_confirmar_fracciona[2-38-200-2 paquetes de "Caja de clavos 2 pulgadas" \u2192 200 unidades de "Caja de clavos 2 pulgadas - a granel"-se fraccionaron 2 paquetes de &quot;caja de clavos 2 pulgadas&quot; con \xe9xito]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-261 | `test_confirmar_un_producto_por_peso` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-262 | `test_confirmar_por_debajo_del_umbral_inicia_la_reposicion` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[-1]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[0]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[1.5]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[dos]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-264 | `test_una_cantidad_mayor_al_stock_informa_los_paquetes_disponibles` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-265 | `test_fraccionar_todo_el_stock` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-266 | `test_al_confirmar_una_cantidad_invalida[0]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-266 | `test_al_confirmar_una_cantidad_invalida[41]` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |
| CP-267 | `test_falla_inesperada_al_fraccionar` | FALLÓ | `FieldError`: Cannot resolve keyword 'activo' into field. Choices are: baja, cant_stock, categoria, categoria_id, cod_producto, descuento_expiracion, desc… |

---

## 5. Análisis

### 5.1 Los casos que fallan, fallan por su regla

Con las vistas vaciadas, cada pedido devuelve una página vacía: no hay control de sesión (CP-248) ni de permiso (CP-252), ni formulario con los datos del paquete (CP-253), ni aviso de que el producto no existe o es no fraccionable (CP-254, CP-255), ni de que no hay paquetes (CP-256), ni confirmación con su advertencia (CP-257, CP-258, CP-265), ni vuelta con la cantidad (CP-259), ni fraccionamiento con su anuncio, su recarga y su mensaje (CP-260 a CP-262, CP-267), ni errores en su campo (CP-263, CP-264, CP-266). El botón de fraccionar no está (CP-250 con permiso, CP-251). Nadie tiene el permiso de fraccionar (CP-249, gerente y empleado).

### 5.2 Casos que pasan sin la funcionalidad

| Caso | Por qué pasa | Evidencia pendiente |
|---|---|---|
| `test_permiso_de_fraccionar_producto[cajero-False]` (CP-249) | Verifica que algo **no** ocurra: sin el permiso no hay botón, y un rol sin el permiso no lo tiene; sin implementar, tampoco. | Verificación por mutación. |
| `test_boton_de_fraccionar_segun_el_permiso[False]` (CP-250) | Verifica que algo **no** ocurra: sin el permiso no hay botón, y un rol sin el permiso no lo tiene; sin implementar, tampoco. | Verificación por mutación. |

**Próximo paso:** presentar al autor la implementación del paso 7 y registrar `Pruebas_FVerde_Inventario_32.md`.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `roja31/vaciar.py`, `roja31/inicial.xml` (estado inicial), `roja31/actual.xml` (implementación anterior) y `roja31/generar_reporte.py`.
