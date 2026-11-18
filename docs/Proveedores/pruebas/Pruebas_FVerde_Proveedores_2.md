# Pruebas — Fase verde 2 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: paso 1, el modelo del módulo |
| **Pruebas** | `apps/proveedores/tests/test_models.py` (CP-1386 a CP-1410) y `apps/proveedores/tests/test_tablas.py` (CP-1411 a CP-1438) |
| **Documento de pruebas** | [PRUEBAS_proveedores_modelos.md](PRUEBAS_proveedores_modelos.md) |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_1.md](Pruebas_Mutacion_Proveedores_1.md) |
| **Cambios en el proyecto** | CP-1438 rehecho en ocho casos (D-797), aprobado por el autor (14/11/2026). Solo cambian las pruebas. |

---

## 1. Ejecución

En el proyecto: `pytest apps/proveedores --create-db`.

## 2. Resumen

| Dato | Valor |
|---|---|
| Ejecuciones | **169** (53 CP) |
| Pasan | **169** |
| Fallan | 0 |

Respecto de la [fase verde 1](Pruebas_FVerde_Proveedores_1.md), CP-1438 pasa de una ejecución a ocho. El código no cambió: el resto de la suite sigue como en la fase verde 1.

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1386 | `TestAltaDeProveedor::test_alta_con_datos_validos` | PASÓ | — |
| CP-1387 | `TestAltaDeProveedor::test_alta_sin_telefono_ni_direccion[solo-espacios]` | PASÓ | — |
| CP-1387 | `TestAltaDeProveedor::test_alta_sin_telefono_ni_direccion[vacios]` | PASÓ | — |
| CP-1388 | `TestAltaDeProveedor::test_se_quitan_los_espacios_de_los_extremos` | PASÓ | — |
| CP-1389 | `TestAltaDeProveedor::test_dato_obligatorio[solo-espacios-correo]` | PASÓ | — |
| CP-1389 | `TestAltaDeProveedor::test_dato_obligatorio[solo-espacios-nombre]` | PASÓ | — |
| CP-1389 | `TestAltaDeProveedor::test_dato_obligatorio[vacio-correo]` | PASÓ | — |
| CP-1389 | `TestAltaDeProveedor::test_dato_obligatorio[vacio-nombre]` | PASÓ | — |
| CP-1390 | `TestAltaDeProveedor::test_largo_maximo_del_nombre` | PASÓ | — |
| CP-1390 | `TestAltaDeProveedor::test_nombres_admitidos` | PASÓ | — |
| CP-1391 | `TestAltaDeProveedor::test_telefono_invalido[+543874123456]` | PASÓ | — |
| CP-1391 | `TestAltaDeProveedor::test_telefono_invalido[387 4123456]` | PASÓ | — |
| CP-1391 | `TestAltaDeProveedor::test_telefono_invalido[387-4123456]` | PASÓ | — |
| CP-1391 | `TestAltaDeProveedor::test_telefono_invalido[387412345678901234567]` | PASÓ | — |
| CP-1391 | `TestAltaDeProveedor::test_telefono_invalido[387412345]` | PASÓ | — |
| CP-1391 | `TestAltaDeProveedor::test_telefono_invalido[5438741234567890]` | PASÓ | — |
| CP-1391 | `TestAltaDeProveedor::test_telefono_invalido[\u0663\u0668\u0667\u0664\u0661\u0662\u0663\u0664\u0665\u0666]` | PASÓ | — |
| CP-1391 | `TestAltaDeProveedor::test_telefono_valido` | PASÓ | — |
| CP-1392 | `TestAltaDeProveedor::test_correos_validos` | PASÓ | — |
| CP-1393 | `TestAltaDeProveedor::test_correo_invalido[@perez.com.ar]` | PASÓ | — |
| CP-1393 | `TestAltaDeProveedor::test_correo_invalido[ventas perez@perez.com.ar]` | PASÓ | — |
| CP-1393 | `TestAltaDeProveedor::test_correo_invalido[ventas@[192.168.0.1]]` | PASÓ | — |
| CP-1393 | `TestAltaDeProveedor::test_correo_invalido[ventas@]` | PASÓ | — |
| CP-1393 | `TestAltaDeProveedor::test_correo_invalido[ventas@localhost]` | PASÓ | — |
| CP-1393 | `TestAltaDeProveedor::test_correo_invalido[ventas@pe\nrez.com.ar]` | PASÓ | — |
| CP-1393 | `TestAltaDeProveedor::test_correo_invalido[ventas@perez]` | PASÓ | — |
| CP-1393 | `TestAltaDeProveedor::test_correo_invalido[ventasperez.com.ar]` | PASÓ | — |
| CP-1393 | `TestAltaDeProveedor::test_largo_maximo_del_correo` | PASÓ | — |
| CP-1394 | `TestAltaDeProveedor::test_largo_maximo_de_la_direccion` | PASÓ | — |
| CP-1395 | `TestAltaDeProveedor::test_varios_errores_a_la_vez` | PASÓ | — |
| CP-1396 | `TestAltaDeProveedor::test_correo_repetido[ ventas@perez.com.ar -Ya existe un proveedor con ese correo: "Distribuidora P\xe9rez S.R.L.".]` | PASÓ | — |
| CP-1396 | `TestAltaDeProveedor::test_correo_repetido[Pedidos@Gomez.com-Ya existe un proveedor con ese correo: "Ferretera G\xf3mez" (dado de baja).]` | PASÓ | — |
| CP-1396 | `TestAltaDeProveedor::test_correo_repetido[VENTAS@Perez.com.AR-Ya existe un proveedor con ese correo: "Distribuidora P\xe9rez S.R.L.".]` | PASÓ | — |
| CP-1396 | `TestAltaDeProveedor::test_correo_repetido[pedidos@gomez.com-Ya existe un proveedor con ese correo: "Ferretera G\xf3mez" (dado de baja).]` | PASÓ | — |
| CP-1396 | `TestAltaDeProveedor::test_correo_repetido[ventas@perez.com.ar-Ya existe un proveedor con ese correo: "Distribuidora P\xe9rez S.R.L.".]` | PASÓ | — |
| CP-1397 | `TestAltaDeProveedor::test_nombre_telefono_y_direccion_repetidos` | PASÓ | — |
| CP-1398 | `TestAltasSimultaneas::test_dos_altas_con_el_mismo_correo` | PASÓ | — |
| CP-1399 | `TestModificacionDeProveedor::test_modificar_con_datos_validos` | PASÓ | — |
| CP-1400 | `TestModificacionDeProveedor::test_quitar_telefono_y_direccion` | PASÓ | — |
| CP-1401 | `TestModificacionDeProveedor::test_modificar_con_datos_invalidos[direccion-ddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd-La direcci\xf3n no puede superar los 80 caracteres.]` | PASÓ | — |
| CP-1401 | `TestModificacionDeProveedor::test_modificar_con_datos_invalidos[nombre--El nombre es obligatorio.]` | PASÓ | — |
| CP-1401 | `TestModificacionDeProveedor::test_modificar_con_datos_invalidos[nombre-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa-El nombre no puede superar los 50 caracteres.]` | PASÓ | — |
| CP-1401 | `TestModificacionDeProveedor::test_modificar_con_datos_invalidos[telefono-387-412-El tel\xe9fono debe tener entre 10 y 15 d\xedgitos, sin espacios ni guiones.]` | PASÓ | — |
| CP-1401 | `TestModificacionDeProveedor::test_modificar_con_datos_invalidos[telefono-387412345678901234567-El tel\xe9fono debe tener entre 10 y 15 d\xedgitos, sin espacios ni guiones.]` | PASÓ | — |
| CP-1402 | `TestModificacionDeProveedor::test_no_se_modifica_un_proveedor_dado_de_baja` | PASÓ | — |
| CP-1403 | `TestBajaDeProveedor::test_consultas_pendientes_del_proveedor` | PASÓ | — |
| CP-1404 | `TestBajaDeProveedor::test_dar_de_baja_un_proveedor` | PASÓ | — |
| CP-1405 | `TestBajaDeProveedor::test_la_baja_se_rechaza_con_pedidos_pendientes` | PASÓ | — |
| CP-1406 | `TestBajaDeProveedor::test_la_baja_se_rechaza_con_consultas_pendientes` | PASÓ | — |
| CP-1407 | `TestBajaDeProveedor::test_la_baja_se_rechaza_con_pedidos_y_consultas_pendientes` | PASÓ | — |
| CP-1408 | `TestBajaDeProveedor::test_dar_de_baja_un_proveedor_ya_dado_de_baja` | PASÓ | — |
| CP-1409 | `TestOperacionesSimultaneas::test_la_segunda_operacion_espera_y_ve_la_baja[baja]` | PASÓ | — |
| CP-1409 | `TestOperacionesSimultaneas::test_la_segunda_operacion_espera_y_ve_la_baja[modificacion]` | PASÓ | — |
| CP-1410 | `TestIntegridad::test_el_correo_es_unico_en_la_base[VENTAS@PEREZ.COM.AR]` | PASÓ | — |
| CP-1410 | `TestIntegridad::test_el_correo_es_unico_en_la_base[ventas@perez.com.ar]` | PASÓ | — |
| CP-1410 | `TestIntegridad::test_nombre_y_telefono_no_son_unicos_en_la_base` | PASÓ | — |
| CP-1411 | `TestConsulta::test_guarda_sus_datos` | PASÓ | — |
| CP-1411 | `TestConsulta::test_guarda_una_automatica` | PASÓ | — |
| CP-1412 | `TestConsulta::test_datos_obligatorios_y_largos[cambios0-cod_consulta]` | PASÓ | — |
| CP-1412 | `TestConsulta::test_datos_obligatorios_y_largos[cambios1-fecha_hora_creacion]` | PASÓ | — |
| CP-1412 | `TestConsulta::test_datos_obligatorios_y_largos[cambios2-fecha_hora_expiracion]` | PASÓ | — |
| CP-1412 | `TestConsulta::test_datos_obligatorios_y_largos[cambios3-estado]` | PASÓ | — |
| CP-1412 | `TestConsulta::test_datos_obligatorios_y_largos[cambios4-cod_consulta]` | PASÓ | — |
| CP-1412 | `TestConsulta::test_datos_obligatorios_y_largos[cambios5-mensaje]` | PASÓ | — |
| CP-1412 | `TestConsulta::test_mensaje_de_200` | PASÓ | — |
| CP-1413 | `TestConsulta::test_codigo_invalido[CON-000000001]` | PASÓ | — |
| CP-1413 | `TestConsulta::test_codigo_invalido[CON-0000000A]` | PASÓ | — |
| CP-1413 | `TestConsulta::test_codigo_invalido[CON-1]` | PASÓ | — |
| CP-1413 | `TestConsulta::test_codigo_invalido[PED-00000001]` | PASÓ | — |
| CP-1413 | `TestConsulta::test_codigo_invalido[con-00000001]` | PASÓ | — |
| CP-1413 | `TestConsulta::test_codigo_invalido[hola]` | PASÓ | — |
| CP-1413 | `TestConsulta::test_codigo_valido[CON-00000001]` | PASÓ | — |
| CP-1413 | `TestConsulta::test_codigo_valido[CON-99999999]` | PASÓ | — |
| CP-1414 | `TestConsulta::test_codigo_unico` | PASÓ | — |
| CP-1415 | `TestConsulta::test_la_automatica_no_tiene_usuario` | PASÓ | — |
| CP-1415 | `TestConsulta::test_la_manual_tiene_usuario` | PASÓ | — |
| CP-1416 | `TestConsulta::test_la_automatica_no_tiene_mensaje` | PASÓ | — |
| CP-1416 | `TestConsulta::test_la_manual_tiene_mensaje` | PASÓ | — |
| CP-1417 | `TestConsulta::test_vencimiento_a_las_48_horas` | PASÓ | — |
| CP-1417 | `TestConsulta::test_vencimiento_distinto_de_48_horas[47h59]` | PASÓ | — |
| CP-1417 | `TestConsulta::test_vencimiento_distinto_de_48_horas[48h01]` | PASÓ | — |
| CP-1417 | `TestConsulta::test_vencimiento_distinto_de_48_horas[sin_plazo]` | PASÓ | — |
| CP-1418 | `TestConsulta::test_estado_invalido[Cancelada]` | PASÓ | — |
| CP-1418 | `TestConsulta::test_estado_invalido[Respondida]` | PASÓ | — |
| CP-1418 | `TestConsulta::test_estados_validos[Finalizada]` | PASÓ | — |
| CP-1418 | `TestConsulta::test_estados_validos[Pendiente]` | PASÓ | — |
| CP-1419 | `TestRespuestaProveedor::test_guarda_sus_datos` | PASÓ | — |
| CP-1419 | `TestRespuestaProveedor::test_guarda_una_no_enviada` | PASÓ | — |
| CP-1419 | `TestRespuestaProveedor::test_guarda_una_respondida` | PASÓ | — |
| CP-1419 | `TestRespuestaProveedor::test_guarda_una_respondida_sin_oferta` | PASÓ | — |
| CP-1420 | `TestRespuestaProveedor::test_datos_obligatorios_y_largos[cambios0-proveedor]` | PASÓ | — |
| CP-1420 | `TestRespuestaProveedor::test_datos_obligatorios_y_largos[cambios1-consulta]` | PASÓ | — |
| CP-1420 | `TestRespuestaProveedor::test_datos_obligatorios_y_largos[cambios2-estado]` | PASÓ | — |
| CP-1420 | `TestRespuestaProveedor::test_datos_obligatorios_y_largos[cambios3-codigo_enlace]` | PASÓ | — |
| CP-1420 | `TestRespuestaProveedor::test_datos_obligatorios_y_largos[cambios4-codigo_enlace]` | PASÓ | — |
| CP-1421 | `TestRespuestaProveedor::test_un_proveedor_por_consulta` | PASÓ | — |
| CP-1422 | `TestRespuestaProveedor::test_codigo_del_enlace_unico` | PASÓ | — |
| CP-1423 | `TestRespuestaProveedor::test_datos_segun_el_estado[pendiente_con_fecha]` | PASÓ | — |
| CP-1423 | `TestRespuestaProveedor::test_datos_segun_el_estado[pendiente_con_precio]` | PASÓ | — |
| CP-1423 | `TestRespuestaProveedor::test_datos_segun_el_estado[respondida_sin_fecha]` | PASÓ | — |
| CP-1424 | `TestRespuestaProveedor::test_estado_invalido[Finalizada]` | PASÓ | — |
| CP-1424 | `TestRespuestaProveedor::test_estado_invalido[Rechazada]` | PASÓ | — |
| CP-1424 | `TestRespuestaProveedor::test_estados_validos[pendiente]` | PASÓ | — |
| CP-1424 | `TestRespuestaProveedor::test_estados_validos[respondida]` | PASÓ | — |
| CP-1425 | `TestRespuestaProveedor::test_precio_total_invalido[-0.01]` | PASÓ | — |
| CP-1425 | `TestRespuestaProveedor::test_precio_total_invalido[100000000.00]` | PASÓ | — |
| CP-1425 | `TestRespuestaProveedor::test_precio_total_invalido[1500.001]` | PASÓ | — |
| CP-1425 | `TestRespuestaProveedor::test_precio_total_maximo` | PASÓ | — |
| CP-1425 | `TestRespuestaProveedor::test_precio_total_negativo_en_la_base` | PASÓ | — |
| CP-1426 | `TestItemConsulta::test_guarda_sus_datos` | PASÓ | — |
| CP-1426 | `TestItemConsulta::test_guarda_uno_disponible` | PASÓ | — |
| CP-1426 | `TestItemConsulta::test_guarda_uno_no_disponible` | PASÓ | — |
| CP-1427 | `TestItemConsulta::test_datos_obligatorios[cambios0-respuesta]` | PASÓ | — |
| CP-1427 | `TestItemConsulta::test_datos_obligatorios[cambios1-producto]` | PASÓ | — |
| CP-1427 | `TestItemConsulta::test_datos_obligatorios[cambios2-cant_solicitada]` | PASÓ | — |
| CP-1428 | `TestItemConsulta::test_cantidad_con_decimales` | PASÓ | — |
| CP-1428 | `TestItemConsulta::test_cantidad_invalida[-1]` | PASÓ | — |
| CP-1428 | `TestItemConsulta::test_cantidad_invalida[0]` | PASÓ | — |
| CP-1428 | `TestItemConsulta::test_cantidad_minima` | PASÓ | — |
| CP-1429 | `TestItemConsulta::test_un_producto_por_respuesta` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precio_con_decimales_o_largo_invalido[mas_del_maximo]` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precio_con_decimales_o_largo_invalido[tres_decimales]` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precios_segun_la_disponibilidad[disponible_precio_total_negativo]` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precios_segun_la_disponibilidad[disponible_precio_unit_cero]` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precios_segun_la_disponibilidad[disponible_sin_precio_total]` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precios_segun_la_disponibilidad[disponible_sin_precio_unit]` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precios_segun_la_disponibilidad[no_disponible_con_precios]` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precios_segun_la_disponibilidad[sin_responder_con_precio_total]` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precios_segun_la_disponibilidad[sin_responder_con_precio_unit]` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precios_validos[disponible]` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precios_validos[limites]` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precios_validos[no_disponible]` | PASÓ | — |
| CP-1430 | `TestItemConsulta::test_precios_validos[sin_responder]` | PASÓ | — |
| CP-1431 | `TestCatalogoDePrecios::test_guarda_sus_datos` | PASÓ | — |
| CP-1431 | `TestCatalogoDePrecios::test_un_catalogo_por_proveedor` | PASÓ | — |
| CP-1432 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos[cambios0-catalogo]` | PASÓ | — |
| CP-1432 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos[cambios1-cod_producto]` | PASÓ | — |
| CP-1432 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos[cambios2-precio_compra]` | PASÓ | — |
| CP-1432 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos[cambios3-cod_producto]` | PASÓ | — |
| CP-1432 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos[cambios4-nombre_producto]` | PASÓ | — |
| CP-1432 | `TestCatalogoDePrecios::test_item_guarda_sus_datos` | PASÓ | — |
| CP-1432 | `TestCatalogoDePrecios::test_item_largos_maximos_y_sin_nombre` | PASÓ | — |
| CP-1432 | `TestCatalogoDePrecios::test_item_sin_precio_en_la_base` | PASÓ | — |
| CP-1433 | `TestCatalogoDePrecios::test_item_precio_invalido[-0.01]` | PASÓ | — |
| CP-1433 | `TestCatalogoDePrecios::test_item_precio_invalido[100000000.00]` | PASÓ | — |
| CP-1433 | `TestCatalogoDePrecios::test_item_precio_invalido[950.001]` | PASÓ | — |
| CP-1433 | `TestCatalogoDePrecios::test_item_precio_negativo_en_la_base` | PASÓ | — |
| CP-1433 | `TestCatalogoDePrecios::test_item_precios_limite_validos[0.00]` | PASÓ | — |
| CP-1433 | `TestCatalogoDePrecios::test_item_precios_limite_validos[99999999.99]` | PASÓ | — |
| CP-1434 | `TestCatalogoDePrecios::test_codigo_unico_en_cada_catalogo` | PASÓ | — |
| CP-1435 | `TestArchivoDelCatalogo::test_guarda_sus_datos` | PASÓ | — |
| CP-1436 | `TestArchivoDelCatalogo::test_datos_obligatorios_y_largos[cambios0-proveedor]` | PASÓ | — |
| CP-1436 | `TestArchivoDelCatalogo::test_datos_obligatorios_y_largos[cambios1-archivo]` | PASÓ | — |
| CP-1436 | `TestArchivoDelCatalogo::test_datos_obligatorios_y_largos[cambios2-nombre_archivo]` | PASÓ | — |
| CP-1436 | `TestArchivoDelCatalogo::test_datos_obligatorios_y_largos[cambios3-hash_sha256]` | PASÓ | — |
| CP-1436 | `TestArchivoDelCatalogo::test_datos_obligatorios_y_largos[cambios4-fecha_subida]` | PASÓ | — |
| CP-1436 | `TestArchivoDelCatalogo::test_datos_obligatorios_y_largos[cambios5-archivo]` | PASÓ | — |
| CP-1436 | `TestArchivoDelCatalogo::test_datos_obligatorios_y_largos[cambios6-nombre_archivo]` | PASÓ | — |
| CP-1436 | `TestArchivoDelCatalogo::test_datos_obligatorios_y_largos[cambios7-hash_sha256]` | PASÓ | — |
| CP-1436 | `TestArchivoDelCatalogo::test_largos_maximos` | PASÓ | — |
| CP-1437 | `TestArchivoDelCatalogo::test_un_solo_archivo_mas_reciente_por_proveedor` | PASÓ | — |
| CP-1438 | `TestBorrados::test_no_se_borra_lo_que_esta_referenciado[catalogo_de_un_item]` | PASÓ | — |
| CP-1438 | `TestBorrados::test_no_se_borra_lo_que_esta_referenciado[consulta_de_una_respuesta]` | PASÓ | — |
| CP-1438 | `TestBorrados::test_no_se_borra_lo_que_esta_referenciado[producto_de_un_item]` | PASÓ | — |
| CP-1438 | `TestBorrados::test_no_se_borra_lo_que_esta_referenciado[proveedor_de_un_archivo]` | PASÓ | — |
| CP-1438 | `TestBorrados::test_no_se_borra_lo_que_esta_referenciado[proveedor_de_un_catalogo]` | PASÓ | — |
| CP-1438 | `TestBorrados::test_no_se_borra_lo_que_esta_referenciado[proveedor_de_una_respuesta]` | PASÓ | — |
| CP-1438 | `TestBorrados::test_no_se_borra_lo_que_esta_referenciado[respuesta_de_un_item]` | PASÓ | — |
| CP-1438 | `TestBorrados::test_no_se_borra_lo_que_esta_referenciado[usuario_de_una_consulta]` | PASÓ | — |
