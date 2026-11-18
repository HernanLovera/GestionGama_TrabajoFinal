# Pruebas — Fase roja 34 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 8, baja de productos (CU-03 y CU-06) |
| **Pruebas** | `apps/inventario/tests/test_vistas_baja_producto.py` (CP-269, CP-271 a CP-280) y `apps/usuarios/tests/test_servicios.py` (CP-270): los 24 casos nuevos que se ejecutan; CP-281 se omite (integración con los demás módulos) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (secciones 18 y 19) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_34.md](Pruebas_FVerde_Inventario_34.md) |
| **Cambios en el proyecto** | Se agregaron las pruebas, las secciones 18 y 19 del documento de pruebas y las decisiones D-139 a D-146, con la aprobación del autor. El estado inicial se reprodujo en una copia. |

Este documento incluye **solo las pruebas nuevas**.

> **Por qué se hizo sobre una copia.** La baja ya tenía una implementación anterior (dos vistas y el botón de la tabla). Para ver cada prueba fallar como al empezar con TDD, esas piezas se vaciaron en una copia, igual que en las fases rojas anteriores; el punto de contacto nuevo DEP-10 se agregó vacío.

---

## 1. Objetivo y método

**Estado inicial del paso 8.** Lo que ejercitan las pruebas nuevas, sin implementar:

| Pieza | Qué es | Dónde | Estado |
|---|---|---|---|
| P1 | Vistas de la baja | `views/productos.py: eliminar_producto, aplicar_eliminar` | Implementación anterior **vaciada en la copia** (incluido su control de sesión): devuelven una respuesta vacía. Los puntos de contacto que consulta la pantalla (DEP-01 a DEP-03 y DEP-10) quedan importados, para que las pruebas los simulen donde los usa la pantalla. |
| P2 | Botón de baja | `_tabla_productos.html` | Botón anterior **quitado en la copia** (se mostraba siempre en los empaquetados, sin consultar el permiso). |
| P3 | Descuentos que dejan de aplicarse | `apps/descuentos/servicios.py: descuentos_del_producto (DEP-10)` | No existía (D-141). Se agregó **vacía en la copia** (devuelve una lista vacía). |
| P4 | Permiso de dar de baja | `apps/usuarios/servicios.py: inventario.baja_producto` | No existía (D-140): sin agregar nada, ningún rol lo tiene. |

Se mantienen los modelos (con su operación `dar_baja()`, ya probada, que controla los pendientes y avisa a descuentos) y la pantalla del inventario.

**Ejecución** (en la copia, con su propia base de prueba `test_gamagestion_roja34`): `pytest apps/inventario/tests/test_vistas_baja_producto.py apps/usuarios/tests/test_servicios.py::TestTienePermiso::test_permiso_de_baja_de_producto --no-migrations --create-db`.

---

## 2. Resumen

| Dato | Valor |
|---|---|
| Casos nuevos ejecutados | **24** (12 CP; CP-281 se omite hasta implementar los demás módulos) |
| Fallaron | **22**, todos por su regla (sección 5.1) |
| Pasaron | **2**: verifican que algo **no** ocurra (sección 5.2) |

---

## 3. Resultado por caso de prueba (estado inicial)

| CP | Caso | Piezas de su regla | Resultado | Error obtenido |
|---|---|---|---|---|
| CP-269 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_eliminar-post]` | Vistas de la baja | FALLÓ | `assert 200 == 302` |
| CP-269 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:eliminar_producto-get]` | Vistas de la baja | FALLÓ | `assert 200 == 302` |
| CP-270 | `test_permiso_de_baja_de_producto[cajero-False]` | Permiso de dar de baja | PASÓ | — |
| CP-270 | `test_permiso_de_baja_de_producto[empleado-True]` | Permiso de dar de baja | FALLÓ | `AssertionError`: assert False is True |
| CP-270 | `test_permiso_de_baja_de_producto[gerente-True]` | Permiso de dar de baja | FALLÓ | `AssertionError`: assert False is True |
| CP-271 | `test_boton_de_baja_segun_el_permiso[False]` | Botón de baja | PASÓ | — |
| CP-271 | `test_boton_de_baja_segun_el_permiso[True]` | Botón de baja | FALLÓ | `assert ('/inventario/productos/3/eliminar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\…` |
| CP-272 | `test_sin_el_permiso_de_baja` | Vistas de la baja | FALLÓ | `assert 'no tiene acceso' in ''` |
| CP-273 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_eliminar-post-dado_de_baja]` | Vistas de la baja | FALLÓ | `assert 'el producto no existe' in ''` |
| CP-273 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_eliminar-post-inexistente]` | Vistas de la baja | FALLÓ | `assert 'el producto no existe' in ''` |
| CP-273 | `test_producto_inexistente_o_dado_de_baja[inventario:eliminar_producto-get-dado_de_baja]` | Vistas de la baja | FALLÓ | `assert 'el producto no existe' in ''` |
| CP-273 | `test_producto_inexistente_o_dado_de_baja[inventario:eliminar_producto-get-inexistente]` | Vistas de la baja | FALLÓ | `assert 'el producto no existe' in ''` |
| CP-274 | `test_un_fraccionado_no_se_da_de_baja_sin_su_paquete[inventario:aplicar_eliminar-post]` | Vistas de la baja | FALLÓ | `assert 'no se puede dar de baja un producto fraccionado sin su empaquetado de origen' in ''` |
| CP-274 | `test_un_fraccionado_no_se_da_de_baja_sin_su_paquete[inventario:eliminar_producto-get]` | Vistas de la baja | FALLÓ | `assert 'no se puede dar de baja un producto fraccionado sin su empaquetado de origen' in ''` |
| CP-275 | `test_pedir_la_baja_muestra_la_confirmacion` | Vistas de la baja, Descuentos que dejan de aplicarse | FALLÓ | `AssertionError`: assert 'está seguro de que quiere dar de baja &quot;caja de clavos 2 pulgadas&quot;' in '' |
| CP-276 | `test_confirmacion_sin_fraccionado_ni_descuentos` | Vistas de la baja | FALLÓ | `AssertionError`: assert 'está seguro' in '' |
| CP-277 | `test_lo_que_impide_la_baja_se_informa_al_pedirla[consulta-paquete-consulta de disponibilidad pendiente]` | Vistas de la baja | FALLÓ | `AssertionError`: assert 'consulta de disponibilidad pendiente' in '' |
| CP-277 | `test_lo_que_impide_la_baja_se_informa_al_pedirla[pedido-paquete-pedido pendiente]` | Vistas de la baja | FALLÓ | `AssertionError`: assert 'pedido pendiente' in '' |
| CP-277 | `test_lo_que_impide_la_baja_se_informa_al_pedirla[reserva-fraccionado-reserva pendiente]` | Vistas de la baja | FALLÓ | `AssertionError`: assert 'reserva pendiente' in '' |
| CP-277 | `test_lo_que_impide_la_baja_se_informa_al_pedirla[reserva-paquete-reserva pendiente]` | Vistas de la baja | FALLÓ | `AssertionError`: assert 'reserva pendiente' in '' |
| CP-278 | `test_confirmar_da_de_baja[False-Caja de tornillos 6x40-producto &quot;caja de tornillos 6x40&quot; dado de baja con \xe9xito]` | Vistas de la baja | FALLÓ | `assert None == 'true'` |
| CP-278 | `test_confirmar_da_de_baja[True-Caja de clavos 2 pulgadas y Caja de clavos 2 pulgadas - a granel-productos &quot;caja de clavos 2 pulgadas&quot; y &quot;caja de clavos 2 pulgadas - a granel&quot; dados de baja con \xe9xito]` | Vistas de la baja | FALLÓ | `assert None == 'true'` |
| CP-279 | `test_lo_que_impide_la_baja_se_informa_al_confirmarla` | Vistas de la baja | FALLÓ | `assert 'pedido pendiente' in ''` |
| CP-280 | `test_falla_inesperada_al_dar_de_baja` | Vistas de la baja | FALLÓ | `assert None == 'true'` |

---

## 4. Ejecución contra la implementación anterior

En el proyecto, sin vaciar nada: pasan **4 de 24** (el control de sesión, el botón con el permiso, que se mostraba siempre, y el rol sin el permiso). Los demás fallan o dan error en la preparación: la pantalla anterior no consulta los pendientes ni los descuentos (los puntos de contacto no están donde los usaría la pantalla, y DEP-10 no existía); el botón se mostraba sin consultar el permiso; el permiso no existía.

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-269 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_eliminar-post]` | PASÓ | — |
| CP-269 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:eliminar_producto-get]` | PASÓ | — |
| CP-270 | `test_permiso_de_baja_de_producto[cajero-False]` | PASÓ | — |
| CP-270 | `test_permiso_de_baja_de_producto[empleado-True]` | FALLÓ | `AssertionError`: assert False is True |
| CP-270 | `test_permiso_de_baja_de_producto[gerente-True]` | FALLÓ | `AssertionError`: assert False is True |
| CP-271 | `test_boton_de_baja_segun_el_permiso[False]` | FALLÓ | `assert ('/inventario/productos/4/eliminar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\…` |
| CP-271 | `test_boton_de_baja_segun_el_permiso[True]` | PASÓ | — |
| CP-272 | `test_sin_el_permiso_de_baja` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.productos' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gest…` |
| CP-273 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_eliminar-post-dado_de_baja]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.productos' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gest…` |
| CP-273 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_eliminar-post-inexistente]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.productos' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gest…` |
| CP-273 | `test_producto_inexistente_o_dado_de_baja[inventario:eliminar_producto-get-dado_de_baja]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.productos' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gest…` |
| CP-273 | `test_producto_inexistente_o_dado_de_baja[inventario:eliminar_producto-get-inexistente]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.productos' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gest…` |
| CP-274 | `test_un_fraccionado_no_se_da_de_baja_sin_su_paquete[inventario:aplicar_eliminar-post]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.productos' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gest…` |
| CP-274 | `test_un_fraccionado_no_se_da_de_baja_sin_su_paquete[inventario:eliminar_producto-get]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.productos' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gest…` |
| CP-275 | `test_pedir_la_baja_muestra_la_confirmacion` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.productos' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gest…` |
| CP-276 | `test_confirmacion_sin_fraccionado_ni_descuentos` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.productos' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gest…` |
| CP-277 | `test_lo_que_impide_la_baja_se_informa_al_pedirla[consulta-paquete-consulta de disponibilidad pendiente]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.productos' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gest…` |
| CP-277 | `test_lo_que_impide_la_baja_se_informa_al_pedirla[pedido-paquete-pedido pendiente]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.productos' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gest…` |
| CP-277 | `test_lo_que_impide_la_baja_se_informa_al_pedirla[reserva-fraccionado-reserva pendiente]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.productos' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gest…` |
| CP-277 | `test_lo_que_impide_la_baja_se_informa_al_pedirla[reserva-paquete-reserva pendiente]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.productos' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gest…` |
| CP-278 | `test_confirmar_da_de_baja[False-Caja de tornillos 6x40-producto &quot;caja de tornillos 6x40&quot; dado de baja con \xe9xito]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.productos' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gest…` |
| CP-278 | `test_confirmar_da_de_baja[True-Caja de clavos 2 pulgadas y Caja de clavos 2 pulgadas - a granel-productos &quot;caja de clavos 2 pulgadas&quot; y &quot;caja de clavos 2 pulgadas - a granel&quot; dados de baja con \xe9xito]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.productos' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gest…` |
| CP-279 | `test_lo_que_impide_la_baja_se_informa_al_confirmarla` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.productos' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gest…` |
| CP-280 | `test_falla_inesperada_al_dar_de_baja` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.productos' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gest…` |

---

## 5. Análisis

### 5.1 Los casos que fallan, fallan por su regla

Con las vistas vaciadas, cada pedido devuelve una página vacía: no hay control de sesión (CP-269) ni de permiso (CP-272), ni aviso de que el producto no existe o de que un fraccionado no se da de baja solo (CP-273, CP-274), ni confirmación con el stock, los descuentos y el fraccionado (CP-275, CP-276), ni aviso de lo que impide la baja (CP-277, CP-279), ni baja con su anuncio, su recarga y su mensaje (CP-278, CP-280). El botón de baja no está (CP-271 con permiso). Nadie tiene el permiso de dar de baja (CP-270, gerente y empleado).

### 5.2 Casos que pasan sin la funcionalidad

| Caso | Por qué pasa | Evidencia pendiente |
|---|---|---|
| `test_permiso_de_baja_de_producto[cajero-False]` (CP-270) | Verifica que algo **no** ocurra: sin el permiso no hay botón, y un rol sin el permiso no lo tiene; sin implementar, tampoco. | Verificación por mutación. |
| `test_boton_de_baja_segun_el_permiso[False]` (CP-271) | Verifica que algo **no** ocurra: sin el permiso no hay botón, y un rol sin el permiso no lo tiene; sin implementar, tampoco. | Verificación por mutación. |

**Próximo paso:** presentar al autor la implementación del paso 8 y registrar `Pruebas_FVerde_Inventario_35.md`.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `roja34/vaciar.py`, `roja34/inicial.xml` (estado inicial), `roja34/actual.xml` (implementación anterior) y `roja34/generar_reporte.py`.
