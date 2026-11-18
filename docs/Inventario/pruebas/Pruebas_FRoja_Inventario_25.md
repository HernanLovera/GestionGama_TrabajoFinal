# Pruebas — Fase roja 25 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 3, alta de producto empaquetado (CU-01) y de su fraccionado (CU-04) |
| **Pruebas** | `apps/inventario/tests/test_vistas_alta_producto.py` y CP-182 en `apps/usuarios/tests/test_servicios.py`: los 33 casos nuevos (CP-181 a CP-197) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 11) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_25.md](Pruebas_FVerde_Inventario_25.md) |
| **Cambios en el proyecto** | Se agregaron las pruebas, la sección 11 del documento de pruebas y las decisiones D-105 a D-109, con la aprobación del autor. El estado inicial se reprodujo en una copia. |

Este documento incluye **solo las pruebas nuevas**.

> **Por qué se hizo sobre una copia.** El alta ya tenía una implementación anterior (las cuatro vistas y el botón de la pantalla). Para ver cada prueba fallar como al empezar con TDD, esas piezas se vaciaron en una copia del proyecto, igual que en las fases rojas 19 y 20.

---

## 1. Objetivo y método

**Estado inicial del paso 3.** Lo que ejercitan las pruebas nuevas, sin implementar:

| Pieza | Qué es | Dónde | Estado |
|---|---|---|---|
| P1 | Vistas del alta | `views/productos.py: agregar_producto, confirmar_agregar, volver_agregar, aplicar_agregar` | Implementación anterior **vaciada en la copia** (incluido su control de sesión): devuelven una respuesta vacía. |
| P2 | Botón "Agregar producto" | `inventario.html` | Botón anterior **quitado en la copia** (se mostraba siempre, sin consultar el permiso). |
| P3 | Permiso `inventario.alta_producto` | `apps/usuarios/servicios.py` | Todavía no existe en los permisos provisorios: nadie lo tiene. |

Se mantienen las URL, los modelos (con su operación `crear`, ya probada) y la pantalla del inventario.

**Ejecución** (en la copia, con su propia base de prueba `test_gamagestion_roja25`): `pytest apps/inventario/tests/test_vistas_alta_producto.py apps/usuarios/tests/test_servicios.py --no-migrations --create-db`, considerando solo los casos nuevos.

---

## 2. Resumen

| Dato | Valor |
|---|---|
| Casos nuevos ejecutados | **33** (17 CP) |
| Fallaron | **31**, todos por su regla (sección 5.1) |
| Pasaron | **2**: verifican que algo **no** ocurra (sección 5.2) |

---

## 3. Resultado por caso de prueba (estado inicial)

| CP | Caso | Piezas de su regla | Resultado | Error obtenido |
|---|---|---|---|---|
| CP-181 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:agregar_producto-get]` | Vistas del alta | FALLÓ | `assert 200 == 302` |
| CP-181 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_agregar-post]` | Vistas del alta | FALLÓ | `assert 200 == 302` |
| CP-181 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_agregar-post]` | Vistas del alta | FALLÓ | `assert 200 == 302` |
| CP-181 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_agregar-post]` | Vistas del alta | FALLÓ | `assert 200 == 302` |
| CP-182 | `test_permiso_de_alta_de_producto[cajero-False]` | Permiso `inventario.alta_producto` | PASÓ | — |
| CP-182 | `test_permiso_de_alta_de_producto[empleado-True]` | Permiso `inventario.alta_producto` | FALLÓ | `AssertionError`: assert False is True |
| CP-182 | `test_permiso_de_alta_de_producto[gerente-True]` | Permiso `inventario.alta_producto` | FALLÓ | `AssertionError`: assert False is True |
| CP-183 | `test_boton_de_alta_segun_el_permiso[False]` | Botón "Agregar producto", Permiso `inventario.alta_producto` | PASÓ | — |
| CP-183 | `test_boton_de_alta_segun_el_permiso[True]` | Botón "Agregar producto", Permiso `inventario.alta_producto` | FALLÓ | `assert ('/inventario/productos/agregar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <…` |
| CP-184 | `test_sin_el_permiso_de_alta` | Vistas del alta, Permiso `inventario.alta_producto` | FALLÓ | `assert 'no tiene acceso' in ''` |
| CP-185 | `test_el_formulario_ofrece_las_clasificaciones_activas` | Vistas del alta | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-186 | `test_agregar_pide_confirmacion_sin_registrar` | Vistas del alta | FALLÓ | `AssertionError`: assert 'está seguro' in '' |
| CP-187 | `test_cancelar_vuelve_al_formulario_con_los_datos` | Vistas del alta | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-188 | `test_confirmar_registra_el_producto` | Vistas del alta | FALLÓ | `assert None == 'true'` |
| CP-189 | `test_confirmar_un_fraccionable_registra_los_dos_productos` | Vistas del alta | FALLÓ | `DoesNotExist`: ProductoFraccionado matching query does not exist. |
| CP-190 | `test_los_datos_opcionales_pueden_quedar_vacios` | Vistas del alta | FALLÓ | `DoesNotExist`: ProductoEmpaquetado matching query does not exist. |
| CP-191 | `test_los_codigos_se_convierten_a_mayusculas` | Vistas del alta | FALLÓ | `AssertionError`: assert False |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios0-nombre]` | Vistas del alta | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios1-cod_producto]` | Vistas del alta | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios2-cod_producto]` | Vistas del alta | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios3-marca]` | Vistas del alta | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios4-tipo_medicion]` | Vistas del alta | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios5-cant_paquete]` | Vistas del alta | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios6-precio_compra]` | Vistas del alta | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios7-umbral_minimo]` | Vistas del alta | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios8-cod_fraccionable]` | Vistas del alta | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-193 | `test_largo_del_nombre[89-True]` | Vistas del alta | FALLÓ | `assert ('está seguro' in '') is True` |
| CP-193 | `test_largo_del_nombre[90-False]` | Vistas del alta | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-194 | `test_codigo_repetido_informa_el_producto_que_lo_tiene[paquete-TOR001-caja de tornillos 6x40]` | Vistas del alta | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-194 | `test_codigo_repetido_informa_el_producto_que_lo_tiene[paquete_fraccionable-CLV001F-caja de clavos 2 pulgadas - a granel]` | Vistas del alta | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-195 | `test_codigo_del_fraccionado_repetido` | Vistas del alta | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-196 | `test_al_confirmar_los_datos_ya_no_son_validos` | Vistas del alta | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-197 | `test_falla_inesperada_al_registrar` | Vistas del alta | FALLÓ | `assert None == 'true'` |

---

## 4. Ejecución contra la implementación anterior

En el proyecto, sin vaciar nada: pasan **15 de 33**. La implementación anterior cumplía parte de lo que se pide (el control de sesión, varios errores de datos, la confirmación), pero no:
- el permiso de alta: el botón siempre se veía y los pedidos no lo controlaban;
- el nombre del producto en la confirmación;
- el campo `cod_fraccionable` (se llamaba `codigo_fraccionado`);
- el nombre y el modelo del producto con el código repetido;
- la recarga con el mensaje arriba de la lista y el anuncio de la operación.

Además, al confirmar un fraccionable fallaba, porque usaba una operación del modelo que ya no existe. Por eso hacía falta el estado inicial.

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-181 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:agregar_producto-get]` | PASÓ | — |
| CP-181 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_agregar-post]` | PASÓ | — |
| CP-181 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_agregar-post]` | PASÓ | — |
| CP-181 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_agregar-post]` | PASÓ | — |
| CP-182 | `test_permiso_de_alta_de_producto[cajero-False]` | PASÓ | — |
| CP-182 | `test_permiso_de_alta_de_producto[empleado-True]` | FALLÓ | `AssertionError`: assert False is True |
| CP-182 | `test_permiso_de_alta_de_producto[gerente-True]` | FALLÓ | `AssertionError`: assert False is True |
| CP-183 | `test_boton_de_alta_segun_el_permiso[False]` | FALLÓ | `assert ('/inventario/productos/agregar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <…` |
| CP-183 | `test_boton_de_alta_segun_el_permiso[True]` | PASÓ | — |
| CP-184 | `test_sin_el_permiso_de_alta` | FALLÓ | `assert 'no tiene acceso' in '\n\n\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-ancha" role="dialog" aria-modal="true"\n ..…` |
| CP-185 | `test_el_formulario_ofrece_las_clasificaciones_activas` | FALLÓ | `assert {<Categoria: ...oria: Viejas>} == {<Categoria: ...a: Tornillos>}` |
| CP-186 | `test_agregar_pide_confirmacion_sin_registrar` | FALLÓ | `assert '&quot;caja de tornillos 6x40&quot;' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angos…` |
| CP-187 | `test_cancelar_vuelve_al_formulario_con_los_datos` | FALLÓ | `KeyError`: "Key 'cod_fraccionable' not found in 'ProductoEmpaquetadoAltaForm'. Choices are: cant_paquete, cant_reposicion, cant_stock, categoria, cod_p… |
| CP-188 | `test_confirmar_registra_el_producto` | FALLÓ | `assert None == 'true'` |
| CP-189 | `test_confirmar_un_fraccionable_registra_los_dos_productos` | FALLÓ | `DoesNotExist`: ProductoFraccionado matching query does not exist. |
| CP-190 | `test_los_datos_opcionales_pueden_quedar_vacios` | FALLÓ | `DoesNotExist`: ProductoEmpaquetado matching query does not exist. |
| CP-191 | `test_los_codigos_se_convierten_a_mayusculas` | FALLÓ | `AssertionError`: assert False |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios0-nombre]` | PASÓ | — |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios1-cod_producto]` | PASÓ | — |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios2-cod_producto]` | PASÓ | — |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios3-marca]` | PASÓ | — |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios4-tipo_medicion]` | PASÓ | — |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios5-cant_paquete]` | PASÓ | — |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios6-precio_compra]` | PASÓ | — |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios7-umbral_minimo]` | PASÓ | — |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios8-cod_fraccionable]` | FALLÓ | `assert 'cod_fraccionable' in {'codigo_fraccionado': ['Ingrese el código del producto fraccionado.']}` |
| CP-193 | `test_largo_del_nombre[89-True]` | FALLÓ | `KeyError`: 'form' |
| CP-193 | `test_largo_del_nombre[90-False]` | FALLÓ | `assert ('está seguro' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"…` |
| CP-194 | `test_codigo_repetido_informa_el_producto_que_lo_tiene[paquete-TOR001-caja de tornillos 6x40]` | FALLÓ | `AssertionError`: assert ('caja de tornillos 6x40' in 'ya existe un producto con ese código.') |
| CP-194 | `test_codigo_repetido_informa_el_producto_que_lo_tiene[paquete_fraccionable-CLV001F-caja de clavos 2 pulgadas - a granel]` | FALLÓ | `AssertionError`: assert ('caja de clavos 2 pulgadas - a granel' in 'ya existe un producto con ese código.') |
| CP-195 | `test_codigo_del_fraccionado_repetido` | FALLÓ | `assert 'cod_fraccionable' in {'codigo_fraccionado': ['Ingrese el código del producto fraccionado.']}` |
| CP-196 | `test_al_confirmar_los_datos_ya_no_son_validos` | PASÓ | — |
| CP-197 | `test_falla_inesperada_al_registrar` | FALLÓ | `DatabaseError`: conexión perdida |

---

## 5. Análisis

### 5.1 Los casos que fallan, fallan por su regla

Con las vistas vaciadas, cada pedido del alta devuelve una página vacía: no hay control de sesión (CP-181), ni formulario con sus opciones (CP-185), ni confirmación (CP-186), ni vuelta con los datos (CP-187), ni registro (CP-188 a CP-191), ni errores en su campo (CP-192 a CP-196), ni manejo de la falla (CP-197). Las pruebas que miran el formulario fallan al buscarlo (`'NoneType' object is not subscriptable` o `KeyError: 'form'`), y las que miran la base, al no encontrar el producto. El permiso de alta no existe (CP-182, gerente y empleado), el botón no está (CP-183, con permiso), y sin permiso no se informa la falta de acceso (CP-184).

### 5.2 Casos que pasan sin la funcionalidad

| Caso | Por qué pasa | Evidencia pendiente |
|---|---|---|
| `test_permiso_de_alta_de_producto[cajero-False]` (CP-182) | Verifica que algo **no** ocurra: un rol sin el permiso no lo tiene; sin el permiso, nadie lo tiene. | Verificación por mutación. |
| `test_boton_de_alta_segun_el_permiso[False]` (CP-183) | Verifica que algo **no** ocurra: sin el permiso de alta, el botón no aparece; sin botón, tampoco aparece. | Verificación por mutación. |

**Próximo paso:** presentar al autor la implementación del paso 3 y registrar `Pruebas_FVerde_Inventario_26.md`.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `roja25/vaciar.py`, `roja25/inicial.xml` (estado inicial), `roja25/actual.xml` (implementación anterior) y `roja25/generar_reporte.py`.
