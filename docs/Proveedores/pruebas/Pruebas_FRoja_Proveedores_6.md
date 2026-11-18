# Pruebas — Fase roja 6 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: paso 3, el alta, la modificación y la baja (D-809 a D-823) |
| **Pruebas** | `apps/proveedores/tests/test_vistas_abm.py` (CP-1457 a CP-1483) |
| **Documento de pruebas** | [PRUEBAS_proveedores_pantallas.md](PRUEBAS_proveedores_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_5.md](Pruebas_FRoja_Proveedores_5.md) |
| **Cambios en el proyecto** | **Ninguno.** El estado inicial se armó en una copia. |

---

## 1. Método

En una copia del proyecto, las piezas vacías: las diez direcciones de las operaciones (D-820) y sus vistas, que devuelven una página vacía, sin plantillas, formularios, permisos, control de la sesión ni botones.

**Ejecución** (en la copia, con una base de prueba propia): `pytest apps/proveedores/tests/test_vistas_abm.py --create-db`.

## 2. Resumen

| Dato | Valor |
|---|---|
| Ejecuciones | **35** (27 CP) |
| Fallaron | **35** |
| Pasaron | 0 |

Todas fallan por lo que falta: las vistas no piden la sesión ni controlan el permiso, no entregan el formulario (`'NoneType' object is not subscriptable`), no muestran ventanas, confirmaciones ni mensajes, no registran, modifican ni dan de baja, no anuncian y los botones de la lista no llevan a ninguna ventana. Ninguna falla por un error de las pruebas.

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1457 | `TestAccesoOperacionesProveedores::test_sin_sesion_se_pide_iniciar_sesion` | FALLÓ | `AssertionError: proveedores:agregar_proveedor` |
| CP-1458 | `TestAccesoOperacionesProveedores::test_botones_del_gerente_segun_el_estado` | FALLÓ | `assert 'hx-get="/proveedores/agregar_proveedor/"' in '\n<!doctype html>\n\n<html lang="es"\n      data-tema="claro"\n      data-url-tema="/tema/">\n<head>\n    ` |
| CP-1458 | `TestAccesoOperacionesProveedores::test_el_empleado_no_ve_los_botones` | FALLÓ | `assert 'agregar proveedor' not in '\n<!doctype...>\n</html>\n'` |
| CP-1459 | `TestAccesoOperacionesProveedores::test_sin_el_permiso_se_informa_que_no_tiene_acceso` | FALLÓ | `AssertionError: 0` |
| CP-1460 | `TestAltaDeProveedor::test_el_formulario_del_alta` | FALLÓ | `AssertionError: assert 'agregar proveedor' in ''` |
| CP-1461 | `TestAltaDeProveedor::test_aceptar_pide_la_confirmacion_sin_registrar` | FALLÓ | `AssertionError: assert '¿está seguro de que quiere dar de alta al proveedor distribuidora pérez s.r.l. (ventas@perez.com.ar)?' in ''` |
| CP-1462 | `TestAltaDeProveedor::test_la_confirmacion_lleva_los_datos_validados` | FALLÓ | `AssertionError: assert {} == {'nombre_prov...'3874123456']}` |
| CP-1463 | `TestAltaDeProveedor::test_sin_telefono_ni_direccion` | FALLÓ | `assert '¿está seguro de que quiere dar de alta al proveedor distribuidora pérez s.r.l. (ventas@perez.com.ar)?' in ''` |
| CP-1464 | `TestAltaDeProveedor::test_cancelar_de_la_confirmacion_valida_los_datos` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1465 | `TestAltaDeProveedor::test_aceptar_registra_y_anuncia` | FALLÓ | `assert False` |
| CP-1466 | `TestAltaDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[correo_proveedor--El correo es obligatorio.]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1466 | `TestAltaDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[correo_proveedor-PEDIDOS@gomez.com-Ya existe un proveedor con ese correo: "Ferretera G\xf3mez" (dado de baja).]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1466 | `TestAltaDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[correo_proveedor-ventas@localhost-El correo debe tener el formato nombre@dominio.extensi\xf3n.]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1466 | `TestAltaDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[direccion_proveedor-ddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd-La direcci\xf3n no puede superar los 80 caracteres.]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1466 | `TestAltaDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[nombre_proveedor--El nombre es obligatorio.]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1466 | `TestAltaDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[telefono_proveedor-387-4123456-El tel\xe9fono debe tener entre 10 y 15 d\xedgitos, sin espacios ni guiones.]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1467 | `TestAltaDeProveedor::test_al_aceptar_los_datos_ya_no_son_validos` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1468 | `TestAltaDeProveedor::test_falla_inesperada_al_registrar` | FALLÓ | `assert False` |
| CP-1469 | `TestModificacionDeProveedor::test_el_formulario_con_los_datos_actuales` | FALLÓ | `AssertionError: assert 'modificar proveedor' in ''` |
| CP-1470 | `TestModificacionDeProveedor::test_proveedor_inexistente_o_dado_de_baja` | FALLÓ | `AssertionError: (999999, 0)` |
| CP-1471 | `TestModificacionDeProveedor::test_aceptar_pide_la_confirmacion` | FALLÓ | `assert '¿está seguro de que quiere modificar al proveedor distribuidora pérez s.r.l. (ventas@perez.com.ar)?' in ''` |
| CP-1472 | `TestModificacionDeProveedor::test_cancelar_de_la_confirmacion_valida_los_datos` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1473 | `TestModificacionDeProveedor::test_aceptar_modifica_y_anuncia` | FALLÓ | `assert False` |
| CP-1474 | `TestModificacionDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[nombre_proveedor-   -El nombre es obligatorio.]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1474 | `TestModificacionDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[nombre_proveedor-nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn-El nombre no puede superar los 50 caracteres.]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1474 | `TestModificacionDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[telefono_proveedor-387412345-El tel\xe9fono debe tener entre 10 y 15 d\xedgitos, sin espacios ni guiones.]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1475 | `TestModificacionDeProveedor::test_al_aceptar_el_proveedor_ya_fue_dado_de_baja` | FALLÓ | `assert 'el proveedor ya está dado de baja.' in ''` |
| CP-1476 | `TestModificacionDeProveedor::test_falla_inesperada_al_modificar` | FALLÓ | `assert False` |
| CP-1477 | `TestBajaDeProveedor::test_la_confirmacion_con_la_contrasena` | FALLÓ | `AssertionError: assert '¿está seguro de que quiere dar de baja al proveedor distribuidora pérez s.r.l. (ventas@perez.com.ar)?' in ''` |
| CP-1478 | `TestBajaDeProveedor::test_con_pendientes_se_avisa_sin_pedir_la_confirmacion` | FALLÓ | `AssertionError: assert 'el proveedor tiene pedidos o consultas de disponibilidad pendientes: ped-00000007, con-00000004.' in ''` |
| CP-1479 | `TestBajaDeProveedor::test_la_contrasena_incorrecta_o_vacia` | FALLÓ | `AssertionError: Otra#2026` |
| CP-1480 | `TestBajaDeProveedor::test_aceptar_da_de_baja_y_anuncia` | FALLÓ | `assert False` |
| CP-1481 | `TestBajaDeProveedor::test_lo_que_impide_la_baja_se_informa_al_aceptar` | FALLÓ | `assert 'el proveedor tiene pedidos o consultas de disponibilidad pendientes: con-00000005.' in ''` |
| CP-1482 | `TestBajaDeProveedor::test_falla_inesperada_al_dar_de_baja` | FALLÓ | `assert False` |
| CP-1483 | `TestDatosAlteradosAlAceptar::test_aceptar_con_datos_alterados` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
