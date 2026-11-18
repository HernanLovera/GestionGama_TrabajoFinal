# Pruebas — Fase verde 13 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Módulo** | Gestión de proveedores: paso 7, la consulta de disponibilidad manual (CU-32; D-885 a D-899) |
| **Pruebas** | `test_vistas_consultas.py` (CP-1580 a CP-1589), `test_vistas_consulta_manual.py` (CP-1590 a CP-1620), `test_tablas.py` (CP-1418, CP-1428), `test_vistas_proveedores.py` (CP-1443, CP-1445); roles (CP-1032, CP-1033, CP-1061, CP-1067, CP-1621); usuarios (CP-1126); inventario (CP-107) |
| **Documentos de pruebas** | [PRUEBAS_proveedores_pantallas.md](PRUEBAS_proveedores_pantallas.md) y [PRUEBAS_proveedores_modelos.md](PRUEBAS_proveedores_modelos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_19.md](Pruebas_FRoja_Proveedores_19.md) |
| **Cambios en el proyecto** | La implementación aprobada por el autor (15/11/2026): `Consulta.consultar` (con el nombre que pidió el autor), el estado Errónea y la cantidad máxima en el modelo; la tarea de los correos y el aviso al gerente; `producto_en_consulta_pendiente` real; las vistas, los formularios, las direcciones y las plantillas de la pestaña y de la consulta nueva; el botón con el permiso. Las migraciones `proveedores.0005_consulta_erronea_y_cantidad_maxima` y `roles.0008_permiso_de_realizar_consultas`, aplicadas con permiso del autor después del respaldo `respaldos/gamagestion_antes_consulta_manual_20261115.dump`. Detalle en IMPL-157. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes por la memoria de la máquina (`--ignore=apps/ventas` y `apps/ventas`). Antes, en una copia del proyecto, aparecieron dos problemas que se corrigieron antes de aplicar: la ventana de los proveedores reutilizaba la lista del formulario entre pedidos (implementación), y CP-1619 desactivaba al gerente con un dato que no existe (`is_active`); ahora lo hace con `baja` y el estado Inactivo, como exige la base (la preparación de la prueba; lo esperado no cambia).

## 2. Resumen

| Ejecución | Pasan | Fallan | Omitidas |
|---|---|---|---|
| Suite completa, sin ventas | 2566 | 0 | 7 |
| Suite completa, ventas | 739 | 0 | 0 |
| **Suite completa** | **3305** | **0** | **7** |

Con este paso pasa CP-1443 (la pestaña lleva a su pantalla) y CP-107 deja de estar omitida: ya no queda ninguna falla esperada. Siguen omitidas CP-106, CP-110, CP-112, CP-232, CP-281 (inventario: pedidos y la consulta automática) y CP-1148, CP-1149 (el botón Pedidos).

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado |
|---|---|---|
| CP-107 | `TestIntegracionConOtrosModulos::test_baja_con_consulta_pendiente` | PASÓ |
| CP-1032 | `TestPermisosYRolesIniciales::test_los_permisos_del_sistema` | PASÓ |
| CP-1033 | `TestPermisosYRolesIniciales::test_los_roles_iniciales` | PASÓ |
| CP-1061 | `TestAdminRoles::test_lo_que_no_se_hace_desde_el_admin_de_roles` | PASÓ |
| CP-1067 | `TestBajaDeRol::test_un_rol_que_no_es_el_de_gerente_se_borra_por_codigo` | PASÓ |
| CP-1126 | `TestPermisosDesdeLaBase::test_los_permisos_del_gerente_y_del_empleado` | PASÓ |
| CP-1418 paso 3 | `TestConsulta::test_estados_validos[Pendiente]` | PASÓ |
| CP-1418 paso 3 | `TestConsulta::test_estados_validos[Finalizada]` | PASÓ |
| CP-1418 paso 3 | `TestConsulta::test_estados_validos[Err\xf3nea]` | PASÓ |
| CP-1418 pasos 1 y 2 | `TestConsulta::test_estado_invalido[Respondida]` | PASÓ |
| CP-1418 pasos 1 y 2 | `TestConsulta::test_estado_invalido[Cancelada]` | PASÓ |
| CP-1428 paso 5 | `TestItemConsulta::test_cantidad_con_decimales` | PASÓ |
| CP-1428 pasos 1 a 4, 7 y 8 | `TestItemConsulta::test_cantidad_invalida[0]` | PASÓ |
| CP-1428 pasos 1 a 4, 7 y 8 | `TestItemConsulta::test_cantidad_invalida[-1]` | PASÓ |
| CP-1428 pasos 1 a 4, 7 y 8 | `TestItemConsulta::test_cantidad_invalida[100001]` | PASÓ |
| CP-1428 pasos 6 y 9 | `TestItemConsulta::test_cantidades_limite[1]` | PASÓ |
| CP-1428 pasos 6 y 9 | `TestItemConsulta::test_cantidades_limite[100000]` | PASÓ |
| CP-1443 | `TestLaPantalla::test_pestana_consultas_de_disponibilidad` | PASÓ |
| CP-1445 | `TestLaPantalla::test_barra_y_columnas` | PASÓ |
| CP-1580 paso 1 | `TestElAcceso::test_sin_sesion` | PASÓ |
| CP-1580 paso 2 | `TestElAcceso::test_sin_el_permiso_de_ver_los_proveedores` | PASÓ |
| CP-1581 paso 1 | `TestLaPantalla::test_las_pestanas` | PASÓ |
| CP-1581 paso 2 | `TestLaPantalla::test_la_barra_y_las_columnas` | PASÓ |
| CP-1581 paso 3 | `TestLaPantalla::test_sin_el_boton_de_la_consulta` | PASÓ |
| CP-1582 paso 1 | `TestLaLista::test_todas_de_la_mas_nueva_a_la_mas_vieja` | PASÓ |
| CP-1582 pasos 2 a 4 | `TestLaLista::test_los_datos_de_cada_fila` | PASÓ |
| CP-1583 paso 3 | `TestLaLista::test_total_en_singular[al_buscar]` | PASÓ |
| CP-1583 paso 3 | `TestLaLista::test_total_en_singular[pantalla_completa]` | PASÓ |
| CP-1583 pasos 1 y 2 | `TestLaLista::test_quince_por_pagina` | PASÓ |
| CP-1584 paso 1 | `TestLaLista::test_sin_consultas` | PASÓ |
| CP-1584 paso 2 | `TestLaLista::test_sin_resultados` | PASÓ |
| CP-1585 paso 6 | `TestLaBusqueda::test_solo_la_tabla` | PASÓ |
| CP-1585 pasos 1 a 5 | `TestLaBusqueda::test_por_codigo[parte]` | PASÓ |
| CP-1585 pasos 1 a 5 | `TestLaBusqueda::test_por_codigo[minusculas]` | PASÓ |
| CP-1585 pasos 1 a 5 | `TestLaBusqueda::test_por_codigo[espacios]` | PASÓ |
| CP-1585 pasos 1 a 5 | `TestLaBusqueda::test_por_codigo[sin-texto]` | PASÓ |
| CP-1585 pasos 1 a 5 | `TestLaBusqueda::test_por_codigo[otro-dato]` | PASÓ |
| CP-1586 paso 5 | `TestLaBusqueda::test_codigo_y_estado_juntos` | PASÓ |
| CP-1586 paso 6 | `TestLaBusqueda::test_las_paginas_llevan_los_filtros` | PASÓ |
| CP-1586 pasos 1 a 4 | `TestLaBusqueda::test_por_estado[Pendiente-esperados0]` | PASÓ |
| CP-1586 pasos 1 a 4 | `TestLaBusqueda::test_por_estado[Finalizada-esperados1]` | PASÓ |
| CP-1586 pasos 1 a 4 | `TestLaBusqueda::test_por_estado[Err\xf3nea-esperados2]` | PASÓ |
| CP-1586 pasos 1 a 4 | `TestLaBusqueda::test_por_estado[-esperados3]` | PASÓ |
| CP-1587 | `TestLaBusqueda::test_valores_que_no_se_pueden_validar[busqueda-nula]` | PASÓ |
| CP-1587 | `TestLaBusqueda::test_valores_que_no_se_pueden_validar[estado-desconocido]` | PASÓ |
| CP-1587 | `TestLaBusqueda::test_valores_que_no_se_pueden_validar[estado-nulo]` | PASÓ |
| CP-1588 | `TestLaBusqueda::test_ver_y_buscar_no_se_anuncian` | PASÓ |
| CP-1589 paso 1 | `TestElBotonDeLaConsulta::test_con_el_permiso` | PASÓ |
| CP-1589 paso 2 | `TestElBotonDeLaConsulta::test_sin_el_permiso` | PASÓ |
| CP-1590 paso 7 | `TestElAcceso::test_sin_el_permiso_no_se_registra` | PASÓ |
| CP-1590 paso 8 | `TestElAcceso::test_sin_sesion[proveedores:nueva_consulta]` | PASÓ |
| CP-1590 paso 8 | `TestElAcceso::test_sin_sesion[proveedores:productos_consulta]` | PASÓ |
| CP-1590 paso 8 | `TestElAcceso::test_sin_sesion[proveedores:buscar_producto_consulta]` | PASÓ |
| CP-1590 paso 8 | `TestElAcceso::test_sin_sesion[proveedores:agregar_producto_consulta]` | PASÓ |
| CP-1590 paso 8 | `TestElAcceso::test_sin_sesion[proveedores:confirmar_consulta]` | PASÓ |
| CP-1590 paso 8 | `TestElAcceso::test_sin_sesion[proveedores:volver_consulta]` | PASÓ |
| CP-1590 paso 8 | `TestElAcceso::test_sin_sesion[proveedores:aplicar_consulta]` | PASÓ |
| CP-1590 pasos 1 a 6 | `TestElAcceso::test_sin_el_permiso_de_realizar_consultas[proveedores:nueva_consulta]` | PASÓ |
| CP-1590 pasos 1 a 6 | `TestElAcceso::test_sin_el_permiso_de_realizar_consultas[proveedores:productos_consulta]` | PASÓ |
| CP-1590 pasos 1 a 6 | `TestElAcceso::test_sin_el_permiso_de_realizar_consultas[proveedores:buscar_producto_consulta]` | PASÓ |
| CP-1590 pasos 1 a 6 | `TestElAcceso::test_sin_el_permiso_de_realizar_consultas[proveedores:agregar_producto_consulta]` | PASÓ |
| CP-1590 pasos 1 a 6 | `TestElAcceso::test_sin_el_permiso_de_realizar_consultas[proveedores:confirmar_consulta]` | PASÓ |
| CP-1590 pasos 1 a 6 | `TestElAcceso::test_sin_el_permiso_de_realizar_consultas[proveedores:volver_consulta]` | PASÓ |
| CP-1591 | `TestLosProveedores::test_la_ventana` | PASÓ |
| CP-1592 | `TestLosProveedores::test_sin_proveedores_activos` | PASÓ |
| CP-1593 | `TestLosProveedores::test_sin_elegir_ninguno` | PASÓ |
| CP-1594 | `TestLosProveedores::test_un_proveedor_que_no_sirve[gomez]` | PASÓ |
| CP-1594 | `TestLosProveedores::test_un_proveedor_que_no_sirve[inexistente]` | PASÓ |
| CP-1594 | `TestLosProveedores::test_un_proveedor_que_no_sirve[texto]` | PASÓ |
| CP-1595 | `TestLosProveedores::test_aceptar_abre_los_productos` | PASÓ |
| CP-1596 paso 4 | `TestElBuscador::test_cada_sugerencia_agrega_su_producto` | PASÓ |
| CP-1596 paso 5 | `TestElBuscador::test_hasta_diez_ordenadas_por_nombre` | PASÓ |
| CP-1596 pasos 1 a 3 | `TestElBuscador::test_por_nombre_o_codigo[nombre]` | PASÓ |
| CP-1596 pasos 1 a 3 | `TestElBuscador::test_por_nombre_o_codigo[codigo]` | PASÓ |
| CP-1596 pasos 1 a 3 | `TestElBuscador::test_por_nombre_o_codigo[espacios]` | PASÓ |
| CP-1596 pasos 6 a 8 | `TestElBuscador::test_sin_texto_o_sin_coincidencias[   -escriba el nombre o el c\xf3digo del producto.]` | PASÓ |
| CP-1596 pasos 6 a 8 | `TestElBuscador::test_sin_texto_o_sin_coincidencias[-escriba el nombre o el c\xf3digo del producto.]` | PASÓ |
| CP-1596 pasos 6 a 8 | `TestElBuscador::test_sin_texto_o_sin_coincidencias[zzz-no se encontraron productos que coincidan con la b\xfasqueda.]` | PASÓ |
| CP-1597 paso 1 | `TestLaLista::test_agregar_un_producto` | PASÓ |
| CP-1597 paso 2 | `TestLaLista::test_agregar_otro_conserva_lo_escrito` | PASÓ |
| CP-1598 | `TestLaLista::test_un_producto_repetido` | PASÓ |
| CP-1599 | `TestLaLista::test_un_producto_que_no_sirve[MAR002]` | PASÓ |
| CP-1599 | `TestLaLista::test_un_producto_que_no_sirve[CLV001F]` | PASÓ |
| CP-1599 | `TestLaLista::test_un_producto_que_no_sirve[NOEXISTE]` | PASÓ |
| CP-1599 | `TestLaLista::test_un_producto_que_no_sirve[]` | PASÓ |
| CP-1600 | `TestLosDatos::test_sin_productos` | PASÓ |
| CP-1601 pasos 1 a 6 | `TestLosDatos::test_una_cantidad_invalida[-la cantidad es obligatoria.]` | PASÓ |
| CP-1601 pasos 1 a 6 | `TestLosDatos::test_una_cantidad_invalida[0-la cantidad debe ser al menos 1.]` | PASÓ |
| CP-1601 pasos 1 a 6 | `TestLosDatos::test_una_cantidad_invalida[-3-la cantidad debe ser al menos 1.]` | PASÓ |
| CP-1601 pasos 1 a 6 | `TestLosDatos::test_una_cantidad_invalida[2.5-la cantidad debe ser un n\xfamero entero.]` | PASÓ |
| CP-1601 pasos 1 a 6 | `TestLosDatos::test_una_cantidad_invalida[diez-la cantidad debe ser un n\xfamero entero.]` | PASÓ |
| CP-1601 pasos 1 a 6 | `TestLosDatos::test_una_cantidad_invalida[100001-la cantidad no puede superar 100.000.]` | PASÓ |
| CP-1601 pasos 7 y 8 | `TestLosDatos::test_las_cantidades_limite[1]` | PASÓ |
| CP-1601 pasos 7 y 8 | `TestLosDatos::test_las_cantidades_limite[100000]` | PASÓ |
| CP-1602 paso 4 | `TestLosDatos::test_el_mensaje_limite` | PASÓ |
| CP-1602 pasos 1 a 3 | `TestLosDatos::test_el_mensaje[vacio]` | PASÓ |
| CP-1602 pasos 1 a 3 | `TestLosDatos::test_el_mensaje[espacios]` | PASÓ |
| CP-1602 pasos 1 a 3 | `TestLosDatos::test_el_mensaje[largo]` | PASÓ |
| CP-1603 | `TestLosDatos::test_con_errores_se_conserva_todo` | PASÓ |
| CP-1604 | `TestLaConfirmacion::test_la_ventana` | PASÓ |
| CP-1605 | `TestLaConfirmacion::test_cancelar_vuelve_con_todo` | PASÓ |
| CP-1606 paso 5 | `TestLoQueDejaDeServir::test_un_proveedor_que_no_existe[proveedores:confirmar_consulta]` | PASÓ |
| CP-1606 paso 5 | `TestLoQueDejaDeServir::test_un_proveedor_que_no_existe[proveedores:volver_consulta]` | PASÓ |
| CP-1606 paso 5 | `TestLoQueDejaDeServir::test_un_proveedor_que_no_existe[proveedores:aplicar_consulta]` | PASÓ |
| CP-1606 pasos 1 a 4 | `TestLoQueDejaDeServir::test_un_proveedor_dado_de_baja[proveedores:agregar_producto_consulta]` | PASÓ |
| CP-1606 pasos 1 a 4 | `TestLoQueDejaDeServir::test_un_proveedor_dado_de_baja[proveedores:confirmar_consulta]` | PASÓ |
| CP-1606 pasos 1 a 4 | `TestLoQueDejaDeServir::test_un_proveedor_dado_de_baja[proveedores:volver_consulta]` | PASÓ |
| CP-1606 pasos 1 a 4 | `TestLoQueDejaDeServir::test_un_proveedor_dado_de_baja[proveedores:aplicar_consulta]` | PASÓ |
| CP-1607 paso 4 | `TestLoQueDejaDeServir::test_un_producto_que_no_existe[9999]` | PASÓ |
| CP-1607 paso 4 | `TestLoQueDejaDeServir::test_un_producto_que_no_existe[texto]` | PASÓ |
| CP-1607 paso 5 | `TestLoQueDejaDeServir::test_un_fraccionado` | PASÓ |
| CP-1607 pasos 1 a 3 | `TestLoQueDejaDeServir::test_un_producto_dado_de_baja[proveedores:agregar_producto_consulta]` | PASÓ |
| CP-1607 pasos 1 a 3 | `TestLoQueDejaDeServir::test_un_producto_dado_de_baja[proveedores:confirmar_consulta]` | PASÓ |
| CP-1607 pasos 1 a 3 | `TestLoQueDejaDeServir::test_un_producto_dado_de_baja[proveedores:aplicar_consulta]` | PASÓ |
| CP-1608 paso 1 | `TestElRegistro::test_lo_que_queda_registrado` | PASÓ |
| CP-1608 paso 2 | `TestElRegistro::test_lleva_a_la_pantalla_de_consultas` | PASÓ |
| CP-1608 paso 3 | `TestElRegistro::test_el_anuncio` | PASÓ |
| CP-1609 | `TestElRegistro::test_en_singular` | PASÓ |
| CP-1610 | `TestElRegistro::test_el_codigo_siguiente` | PASÓ |
| CP-1611 | `TestElRegistro::test_una_falla_inesperada` | PASÓ |
| CP-1612 paso 3 | `TestLaBajaSimultanea::test_el_registro_espera_a_la_baja_del_producto` | PASÓ |
| CP-1612 pasos 1 y 2 | `TestLaVerificacionAlRegistrar::test_consultar_vuelve_a_controlar` | PASÓ |
| CP-1613 paso 1 | `TestLosCorreos::test_un_correo_por_proveedor` | PASÓ |
| CP-1613 paso 2 | `TestLosCorreos::test_el_enlace_de_cada_respuesta` | PASÓ |
| CP-1613 paso 3 | `TestLosCorreos::test_el_codigo_se_genera_al_enviar` | PASÓ |
| CP-1614 | `TestLosCorreos::test_una_sola_conexion` | PASÓ |
| CP-1615 | `TestLosCorreos::test_el_codigo_no_queda_a_la_vista` | PASÓ |
| CP-1616 | `TestLosCorreosQueFallan::test_falla_uno` | PASÓ |
| CP-1617 | `TestLosCorreosQueFallan::test_fallan_todos` | PASÓ |
| CP-1618 | `TestLosCorreosQueFallan::test_el_servidor_de_correo_no_responde` | PASÓ |
| CP-1619 | `TestLosCorreosQueFallan::test_sin_gerente_activo` | PASÓ |
| CP-1620 paso 5 | `TestProductoEnConsultaPendiente::test_la_baja_del_producto` | PASÓ |
| CP-1620 pasos 1 a 4 | `TestProductoEnConsultaPendiente::test_segun_el_estado_de_la_consulta` | PASÓ |
| CP-1621 | `TestMigracionDelPermisoDeRealizarConsultas::test_el_permiso_nuevo_lo_tiene_solo_el_gerente` | PASÓ |
