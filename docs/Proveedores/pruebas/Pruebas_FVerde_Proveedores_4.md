# Pruebas — Fase verde 4 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: paso 3, el alta, la modificación y la baja (D-809 a D-823) |
| **Pruebas** | `apps/proveedores/tests/test_vistas_abm.py` (CP-1457 a CP-1483) y `apps/roles/tests/test_models.py` (CP-1484); los ajustes de CP-1445, CP-1446, CP-1032, CP-1033, CP-1061, CP-1067 y CP-1126 |
| **Documento de pruebas** | [PRUEBAS_proveedores_pantallas.md](PRUEBAS_proveedores_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_6.md](Pruebas_FRoja_Proveedores_6.md) |
| **Cambios en el proyecto** | La implementación aprobada por el autor (14/11/2026) y la migración `roles.0006_permisos_de_proveedores`, aplicada con permiso del autor después del respaldo `respaldos/gamagestion_antes_permisos_abm_proveedores_20261114.dump`. Detalle en IMPL-148. |

---

## 1. Ejecución

- En el proyecto: `pytest apps/proveedores apps/roles apps/usuarios/tests/test_servicios.py`.
- La suite completa, en una copia del proyecto con el mismo código, en dos partes por la memoria de la máquina (`--ignore=apps/ventas` y `apps/ventas`).

## 2. Resumen

| Ejecución | Pasan | Fallan | Omitidas |
|---|---|---|---|
| Proveedores, roles y servicios de usuarios (en el proyecto) | 388 | 2 | 0 |
| Suite completa, sin ventas (en la copia) | 2300 | 4 | 6 |
| Suite completa, ventas (en la copia) | 739 | 0 | 0 |
| **Suite completa** | **3039** | **4** | **6** |

Las que fallan son las esperadas: CP-1443 y CP-1444 (las pestañas de los pasos 7 y 12, D-799) y CP-1148 y CP-1149 (el botón Pedidos). Respecto de la [fase verde 3](Pruebas_FVerde_Proveedores_3.md) (3003 pasan), suman las 35 ejecuciones de las ventanas y CP-1484; los casos ajustados siguen pasando.

## 3. Resultado por caso de prueba (los del paso)

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1457 | `TestAccesoOperacionesProveedores::test_sin_sesion_se_pide_iniciar_sesion` | PASÓ | — |
| CP-1458 | `TestAccesoOperacionesProveedores::test_botones_del_gerente_segun_el_estado` | PASÓ | — |
| CP-1458 | `TestAccesoOperacionesProveedores::test_el_empleado_no_ve_los_botones` | PASÓ | — |
| CP-1459 | `TestAccesoOperacionesProveedores::test_sin_el_permiso_se_informa_que_no_tiene_acceso` | PASÓ | — |
| CP-1460 | `TestAltaDeProveedor::test_el_formulario_del_alta` | PASÓ | — |
| CP-1461 | `TestAltaDeProveedor::test_aceptar_pide_la_confirmacion_sin_registrar` | PASÓ | — |
| CP-1462 | `TestAltaDeProveedor::test_la_confirmacion_lleva_los_datos_validados` | PASÓ | — |
| CP-1463 | `TestAltaDeProveedor::test_sin_telefono_ni_direccion` | PASÓ | — |
| CP-1464 | `TestAltaDeProveedor::test_cancelar_de_la_confirmacion_valida_los_datos` | PASÓ | — |
| CP-1465 | `TestAltaDeProveedor::test_aceptar_registra_y_anuncia` | PASÓ | — |
| CP-1466 | `TestAltaDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[correo_proveedor--El correo es obligatorio.]` | PASÓ | — |
| CP-1466 | `TestAltaDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[correo_proveedor-PEDIDOS@gomez.com-Ya existe un proveedor con ese correo: "Ferretera G\xf3mez" (dado de baja).]` | PASÓ | — |
| CP-1466 | `TestAltaDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[correo_proveedor-ventas@localhost-El correo debe tener el formato nombre@dominio.extensi\xf3n.]` | PASÓ | — |
| CP-1466 | `TestAltaDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[direccion_proveedor-ddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd-La direcci\xf3n no puede superar los 80 caracteres.]` | PASÓ | — |
| CP-1466 | `TestAltaDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[nombre_proveedor--El nombre es obligatorio.]` | PASÓ | — |
| CP-1466 | `TestAltaDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[telefono_proveedor-387-4123456-El tel\xe9fono debe tener entre 10 y 15 d\xedgitos, sin espacios ni guiones.]` | PASÓ | — |
| CP-1467 | `TestAltaDeProveedor::test_al_aceptar_los_datos_ya_no_son_validos` | PASÓ | — |
| CP-1468 | `TestAltaDeProveedor::test_falla_inesperada_al_registrar` | PASÓ | — |
| CP-1469 | `TestModificacionDeProveedor::test_el_formulario_con_los_datos_actuales` | PASÓ | — |
| CP-1470 | `TestModificacionDeProveedor::test_proveedor_inexistente_o_dado_de_baja` | PASÓ | — |
| CP-1471 | `TestModificacionDeProveedor::test_aceptar_pide_la_confirmacion` | PASÓ | — |
| CP-1472 | `TestModificacionDeProveedor::test_cancelar_de_la_confirmacion_valida_los_datos` | PASÓ | — |
| CP-1473 | `TestModificacionDeProveedor::test_aceptar_modifica_y_anuncia` | PASÓ | — |
| CP-1474 | `TestModificacionDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[nombre_proveedor-   -El nombre es obligatorio.]` | PASÓ | — |
| CP-1474 | `TestModificacionDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[nombre_proveedor-nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn-El nombre no puede superar los 50 caracteres.]` | PASÓ | — |
| CP-1474 | `TestModificacionDeProveedor::test_un_dato_invalido_se_informa_en_su_campo[telefono_proveedor-387412345-El tel\xe9fono debe tener entre 10 y 15 d\xedgitos, sin espacios ni guiones.]` | PASÓ | — |
| CP-1475 | `TestModificacionDeProveedor::test_al_aceptar_el_proveedor_ya_fue_dado_de_baja` | PASÓ | — |
| CP-1476 | `TestModificacionDeProveedor::test_falla_inesperada_al_modificar` | PASÓ | — |
| CP-1477 | `TestBajaDeProveedor::test_la_confirmacion_con_la_contrasena` | PASÓ | — |
| CP-1478 | `TestBajaDeProveedor::test_con_pendientes_se_avisa_sin_pedir_la_confirmacion` | PASÓ | — |
| CP-1479 | `TestBajaDeProveedor::test_la_contrasena_incorrecta_o_vacia` | PASÓ | — |
| CP-1480 | `TestBajaDeProveedor::test_aceptar_da_de_baja_y_anuncia` | PASÓ | — |
| CP-1481 | `TestBajaDeProveedor::test_lo_que_impide_la_baja_se_informa_al_aceptar` | PASÓ | — |
| CP-1482 | `TestBajaDeProveedor::test_falla_inesperada_al_dar_de_baja` | PASÓ | — |
| CP-1483 | `TestDatosAlteradosAlAceptar::test_aceptar_con_datos_alterados` | PASÓ | — |
| CP-1484 | `TestMigracionDeLosPermisosDeProveedores::test_los_permisos_nuevos_los_tiene_solo_el_gerente` | PASÓ | — |
