# Pruebas — Fase roja 19 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Módulo** | Gestión de proveedores: paso 7, la consulta de disponibilidad manual (CU-32; D-885 a D-899): la pestaña de las consultas, las ventanas, el registro, los correos en segundo plano y sus fallas; el estado Errónea y la cantidad máxima (modelo); el permiso nuevo (roles); la consulta pendiente real (inventario, CP-107) |
| **Pruebas** | `test_vistas_consultas.py` (CP-1580 a CP-1589), `test_vistas_consulta_manual.py` (CP-1590 a CP-1620), `test_tablas.py` (CP-1418, CP-1428), `test_vistas_proveedores.py` (CP-1445); roles `test_models.py` (CP-1032, CP-1033, CP-1067, CP-1621) y `test_admin.py` (CP-1061); usuarios `test_servicios.py` (CP-1126); inventario `test_models.py` (CP-107) |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_11.md](Pruebas_Mutacion_Proveedores_11.md) |
| **Cambios en el proyecto** | Solo las pruebas y sus documentos (proveedores, inventario, roles y usuarios), aprobados por el autor (15/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest` de los ocho archivos de pruebas (en inventario, solo `TestIntegracionConOtrosModulos`). Antes, las mismas pruebas se corrieron en una copia del proyecto para revisar que fallaran solo por lo que falta (sin errores de las pruebas).

## 2. Resumen

| Resultado | Ejecuciones del paso |
|---|---|
| Fallaron | **94** |
| Con error al preparar la prueba | **28** |
| Pasaron | **11** |

Fallan por lo que falta: no existen las direcciones de la pantalla y del flujo (`NoReverseMatch`), `Consulta.consultar`, la tarea de los correos ni el permiso `proveedores.realizar_consulta` (CP-1621, y los 37 permisos de CP-1032, CP-1033, CP-1061, CP-1067 y CP-1126); la base todavía no acepta el estado Errónea (las pruebas que lo guardan dan error al prepararse) ni controla la cantidad máxima (CP-1428); el botón &quot;Consulta de disponibilidad&quot; todavía se ve sin el permiso (CP-1589). Pasan las que todavía no dependen de nada nuevo: CP-1418 con los estados de antes, CP-1428 pasos 1 a 6 y 9 (el 100.000 ya se aceptaba; falla el 100.001), CP-1445 (ya no exige el botón) y CP-1033 (el Empleado no tiene el permiso nuevo, que todavía no existe).

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-107 | `TestIntegracionConOtrosModulos::test_baja_con_consulta_pendiente` | FALLÓ | `AttributeError: type object 'Consulta' has no attribute 'realizar'` |
| CP-1032 | `TestPermisosYRolesIniciales::test_los_permisos_del_sistema` | FALLÓ | `AssertionError: assert {'clientes.al...e baja.', ...} == {'inventario....marcas.', ...}` |
| CP-1033 | `TestPermisosYRolesIniciales::test_los_roles_iniciales` | PASÓ | — |
| CP-1061 | `TestAdminRoles::test_lo_que_no_se_hace_desde_el_admin_de_roles` | FALLÓ | `assert 36 == 37` |
| CP-1067 | `TestBajaDeRol::test_un_rol_que_no_es_el_de_gerente_se_borra_por_codigo` | FALLÓ | `assert 36 == 37` |
| CP-1126 | `TestPermisosDesdeLaBase::test_los_permisos_del_gerente_y_del_empleado` | FALLÓ | `AssertionError: assert 36 == 37` |
| CP-1418 paso 3 | `TestConsulta::test_estados_validos[Pendiente]` | PASÓ | — |
| CP-1418 paso 3 | `TestConsulta::test_estados_validos[Finalizada]` | PASÓ | — |
| CP-1418 paso 3 | `TestConsulta::test_estados_validos[Err\xf3nea]` | FALLÓ | `django.core.exceptions.ValidationError: {'estado': ["El valor 'Errónea' no es una opción válida."]}` |
| CP-1418 pasos 1 y 2 | `TestConsulta::test_estado_invalido[Respondida]` | PASÓ | — |
| CP-1418 pasos 1 y 2 | `TestConsulta::test_estado_invalido[Cancelada]` | PASÓ | — |
| CP-1428 paso 5 | `TestItemConsulta::test_cantidad_con_decimales` | PASÓ | — |
| CP-1428 pasos 1 a 4, 7 y 8 | `TestItemConsulta::test_cantidad_invalida[0]` | PASÓ | — |
| CP-1428 pasos 1 a 4, 7 y 8 | `TestItemConsulta::test_cantidad_invalida[-1]` | PASÓ | — |
| CP-1428 pasos 1 a 4, 7 y 8 | `TestItemConsulta::test_cantidad_invalida[100001]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1428 pasos 6 y 9 | `TestItemConsulta::test_cantidades_limite[1]` | PASÓ | — |
| CP-1428 pasos 6 y 9 | `TestItemConsulta::test_cantidades_limite[100000]` | PASÓ | — |
| CP-1445 | `TestLaPantalla::test_barra_y_columnas` | PASÓ | — |
| CP-1580 paso 1 | `TestElAcceso::test_sin_sesion` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'consultas' not found. 'consultas' is not a valid view func` |
| CP-1580 paso 2 | `TestElAcceso::test_sin_el_permiso_de_ver_los_proveedores` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1581 paso 1 | `TestLaPantalla::test_las_pestanas` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1581 paso 2 | `TestLaPantalla::test_la_barra_y_las_columnas` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1581 paso 3 | `TestLaPantalla::test_sin_el_boton_de_la_consulta` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1582 paso 1 | `TestLaLista::test_todas_de_la_mas_nueva_a_la_mas_vieja` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1582 pasos 2 a 4 | `TestLaLista::test_los_datos_de_cada_fila` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1583 paso 3 | `TestLaLista::test_total_en_singular[al_buscar]` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1583 paso 3 | `TestLaLista::test_total_en_singular[pantalla_completa]` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1583 pasos 1 y 2 | `TestLaLista::test_quince_por_pagina` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'consultas' not found. 'consultas' is not a valid view func` |
| CP-1584 paso 1 | `TestLaLista::test_sin_consultas` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'consultas' not found. 'consultas' is not a valid view func` |
| CP-1584 paso 2 | `TestLaLista::test_sin_resultados` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1585 paso 6 | `TestLaBusqueda::test_solo_la_tabla` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1585 pasos 1 a 5 | `TestLaBusqueda::test_por_codigo[parte]` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1585 pasos 1 a 5 | `TestLaBusqueda::test_por_codigo[minusculas]` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1585 pasos 1 a 5 | `TestLaBusqueda::test_por_codigo[espacios]` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1585 pasos 1 a 5 | `TestLaBusqueda::test_por_codigo[sin-texto]` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1585 pasos 1 a 5 | `TestLaBusqueda::test_por_codigo[otro-dato]` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1586 paso 5 | `TestLaBusqueda::test_codigo_y_estado_juntos` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1586 paso 6 | `TestLaBusqueda::test_las_paginas_llevan_los_filtros` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'consultas' not found. 'consultas' is not a valid view func` |
| CP-1586 pasos 1 a 4 | `TestLaBusqueda::test_por_estado[Pendiente-esperados0]` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1586 pasos 1 a 4 | `TestLaBusqueda::test_por_estado[Finalizada-esperados1]` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1586 pasos 1 a 4 | `TestLaBusqueda::test_por_estado[Err\xf3nea-esperados2]` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1586 pasos 1 a 4 | `TestLaBusqueda::test_por_estado[-esperados3]` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1587 | `TestLaBusqueda::test_valores_que_no_se_pueden_validar[busqueda-nula]` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1587 | `TestLaBusqueda::test_valores_que_no_se_pueden_validar[estado-desconocido]` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1587 | `TestLaBusqueda::test_valores_que_no_se_pueden_validar[estado-nulo]` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1588 | `TestLaBusqueda::test_ver_y_buscar_no_se_anuncian` | ERROR | `failed on setup with "django.db.utils.IntegrityError: el nuevo registro para la relación «proveedores_consulta` |
| CP-1589 paso 1 | `TestElBotonDeLaConsulta::test_con_el_permiso` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'nueva_consulta' not found. 'nueva_consulta' is not a valid` |
| CP-1589 paso 2 | `TestElBotonDeLaConsulta::test_sin_el_permiso` | FALLÓ | `assert not <re.Match object; span=(28672, 29211), match='<button type="button" class="btn btn-primario">\n>` |
| CP-1590 paso 7 | `TestElAcceso::test_sin_el_permiso_no_se_registra` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1590 paso 8 | `TestElAcceso::test_sin_sesion[proveedores:nueva_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'nueva_consulta' not found. 'nueva_consulta' is not a valid` |
| CP-1590 paso 8 | `TestElAcceso::test_sin_sesion[proveedores:productos_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'productos_consulta' not found. 'productos_consulta' is not` |
| CP-1590 paso 8 | `TestElAcceso::test_sin_sesion[proveedores:buscar_producto_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'buscar_producto_consulta' not found. 'buscar_producto_cons` |
| CP-1590 paso 8 | `TestElAcceso::test_sin_sesion[proveedores:agregar_producto_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'agregar_producto_consulta' not found. 'agregar_producto_co` |
| CP-1590 paso 8 | `TestElAcceso::test_sin_sesion[proveedores:confirmar_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1590 paso 8 | `TestElAcceso::test_sin_sesion[proveedores:volver_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'volver_consulta' not found. 'volver_consulta' is not a val` |
| CP-1590 paso 8 | `TestElAcceso::test_sin_sesion[proveedores:aplicar_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1590 pasos 1 a 6 | `TestElAcceso::test_sin_el_permiso_de_realizar_consultas[proveedores:nueva_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'nueva_consulta' not found. 'nueva_consulta' is not a valid` |
| CP-1590 pasos 1 a 6 | `TestElAcceso::test_sin_el_permiso_de_realizar_consultas[proveedores:productos_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'productos_consulta' not found. 'productos_consulta' is not` |
| CP-1590 pasos 1 a 6 | `TestElAcceso::test_sin_el_permiso_de_realizar_consultas[proveedores:buscar_producto_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'buscar_producto_consulta' not found. 'buscar_producto_cons` |
| CP-1590 pasos 1 a 6 | `TestElAcceso::test_sin_el_permiso_de_realizar_consultas[proveedores:agregar_producto_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'agregar_producto_consulta' not found. 'agregar_producto_co` |
| CP-1590 pasos 1 a 6 | `TestElAcceso::test_sin_el_permiso_de_realizar_consultas[proveedores:confirmar_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1590 pasos 1 a 6 | `TestElAcceso::test_sin_el_permiso_de_realizar_consultas[proveedores:volver_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'volver_consulta' not found. 'volver_consulta' is not a val` |
| CP-1591 | `TestLosProveedores::test_la_ventana` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'nueva_consulta' not found. 'nueva_consulta' is not a valid` |
| CP-1592 | `TestLosProveedores::test_sin_proveedores_activos` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'nueva_consulta' not found. 'nueva_consulta' is not a valid` |
| CP-1593 | `TestLosProveedores::test_sin_elegir_ninguno` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'productos_consulta' not found. 'productos_consulta' is not` |
| CP-1594 | `TestLosProveedores::test_un_proveedor_que_no_sirve[gomez]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'productos_consulta' not found. 'productos_consulta' is not` |
| CP-1594 | `TestLosProveedores::test_un_proveedor_que_no_sirve[inexistente]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'productos_consulta' not found. 'productos_consulta' is not` |
| CP-1594 | `TestLosProveedores::test_un_proveedor_que_no_sirve[texto]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'productos_consulta' not found. 'productos_consulta' is not` |
| CP-1595 | `TestLosProveedores::test_aceptar_abre_los_productos` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'productos_consulta' not found. 'productos_consulta' is not` |
| CP-1596 paso 4 | `TestElBuscador::test_cada_sugerencia_agrega_su_producto` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'buscar_producto_consulta' not found. 'buscar_producto_cons` |
| CP-1596 paso 5 | `TestElBuscador::test_hasta_diez_ordenadas_por_nombre` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'buscar_producto_consulta' not found. 'buscar_producto_cons` |
| CP-1596 pasos 1 a 3 | `TestElBuscador::test_por_nombre_o_codigo[nombre]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'buscar_producto_consulta' not found. 'buscar_producto_cons` |
| CP-1596 pasos 1 a 3 | `TestElBuscador::test_por_nombre_o_codigo[codigo]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'buscar_producto_consulta' not found. 'buscar_producto_cons` |
| CP-1596 pasos 1 a 3 | `TestElBuscador::test_por_nombre_o_codigo[espacios]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'buscar_producto_consulta' not found. 'buscar_producto_cons` |
| CP-1596 pasos 6 a 8 | `TestElBuscador::test_sin_texto_o_sin_coincidencias[   -escriba el nombre o el c\xf3digo del producto.]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'buscar_producto_consulta' not found. 'buscar_producto_cons` |
| CP-1596 pasos 6 a 8 | `TestElBuscador::test_sin_texto_o_sin_coincidencias[-escriba el nombre o el c\xf3digo del producto.]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'buscar_producto_consulta' not found. 'buscar_producto_cons` |
| CP-1596 pasos 6 a 8 | `TestElBuscador::test_sin_texto_o_sin_coincidencias[zzz-no se encontraron productos que coincidan con la b\xfasqueda.]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'buscar_producto_consulta' not found. 'buscar_producto_cons` |
| CP-1597 paso 1 | `TestLaLista::test_agregar_un_producto` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'agregar_producto_consulta' not found. 'agregar_producto_co` |
| CP-1597 paso 2 | `TestLaLista::test_agregar_otro_conserva_lo_escrito` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'agregar_producto_consulta' not found. 'agregar_producto_co` |
| CP-1598 | `TestLaLista::test_un_producto_repetido` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'agregar_producto_consulta' not found. 'agregar_producto_co` |
| CP-1599 | `TestLaLista::test_un_producto_que_no_sirve[MAR002]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'agregar_producto_consulta' not found. 'agregar_producto_co` |
| CP-1599 | `TestLaLista::test_un_producto_que_no_sirve[CLV001F]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'agregar_producto_consulta' not found. 'agregar_producto_co` |
| CP-1599 | `TestLaLista::test_un_producto_que_no_sirve[NOEXISTE]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'agregar_producto_consulta' not found. 'agregar_producto_co` |
| CP-1599 | `TestLaLista::test_un_producto_que_no_sirve[]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'agregar_producto_consulta' not found. 'agregar_producto_co` |
| CP-1600 | `TestLosDatos::test_sin_productos` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1601 pasos 1 a 6 | `TestLosDatos::test_una_cantidad_invalida[-la cantidad es obligatoria.]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1601 pasos 1 a 6 | `TestLosDatos::test_una_cantidad_invalida[0-la cantidad debe ser al menos 1.]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1601 pasos 1 a 6 | `TestLosDatos::test_una_cantidad_invalida[-3-la cantidad debe ser al menos 1.]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1601 pasos 1 a 6 | `TestLosDatos::test_una_cantidad_invalida[2.5-la cantidad debe ser un n\xfamero entero.]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1601 pasos 1 a 6 | `TestLosDatos::test_una_cantidad_invalida[diez-la cantidad debe ser un n\xfamero entero.]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1601 pasos 1 a 6 | `TestLosDatos::test_una_cantidad_invalida[100001-la cantidad no puede superar 100.000.]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1601 pasos 7 y 8 | `TestLosDatos::test_las_cantidades_limite[1]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1601 pasos 7 y 8 | `TestLosDatos::test_las_cantidades_limite[100000]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1602 paso 4 | `TestLosDatos::test_el_mensaje_limite` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1602 pasos 1 a 3 | `TestLosDatos::test_el_mensaje[vacio]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1602 pasos 1 a 3 | `TestLosDatos::test_el_mensaje[espacios]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1602 pasos 1 a 3 | `TestLosDatos::test_el_mensaje[largo]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1603 | `TestLosDatos::test_con_errores_se_conserva_todo` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1604 | `TestLaConfirmacion::test_la_ventana` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1605 | `TestLaConfirmacion::test_cancelar_vuelve_con_todo` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'volver_consulta' not found. 'volver_consulta' is not a val` |
| CP-1606 paso 5 | `TestLoQueDejaDeServir::test_un_proveedor_que_no_existe[proveedores:confirmar_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1606 paso 5 | `TestLoQueDejaDeServir::test_un_proveedor_que_no_existe[proveedores:volver_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'volver_consulta' not found. 'volver_consulta' is not a val` |
| CP-1606 paso 5 | `TestLoQueDejaDeServir::test_un_proveedor_que_no_existe[proveedores:aplicar_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1606 pasos 1 a 4 | `TestLoQueDejaDeServir::test_un_proveedor_dado_de_baja[proveedores:agregar_producto_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'agregar_producto_consulta' not found. 'agregar_producto_co` |
| CP-1606 pasos 1 a 4 | `TestLoQueDejaDeServir::test_un_proveedor_dado_de_baja[proveedores:confirmar_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1606 pasos 1 a 4 | `TestLoQueDejaDeServir::test_un_proveedor_dado_de_baja[proveedores:volver_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'volver_consulta' not found. 'volver_consulta' is not a val` |
| CP-1606 pasos 1 a 4 | `TestLoQueDejaDeServir::test_un_proveedor_dado_de_baja[proveedores:aplicar_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1607 paso 4 | `TestLoQueDejaDeServir::test_un_producto_que_no_existe[9999]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1607 paso 4 | `TestLoQueDejaDeServir::test_un_producto_que_no_existe[texto]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1607 paso 5 | `TestLoQueDejaDeServir::test_un_fraccionado` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1607 pasos 1 a 3 | `TestLoQueDejaDeServir::test_un_producto_dado_de_baja[proveedores:agregar_producto_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'agregar_producto_consulta' not found. 'agregar_producto_co` |
| CP-1607 pasos 1 a 3 | `TestLoQueDejaDeServir::test_un_producto_dado_de_baja[proveedores:confirmar_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_consulta' not found. 'confirmar_consulta' is not` |
| CP-1607 pasos 1 a 3 | `TestLoQueDejaDeServir::test_un_producto_dado_de_baja[proveedores:aplicar_consulta]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1608 paso 1 | `TestElRegistro::test_lo_que_queda_registrado` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1608 paso 2 | `TestElRegistro::test_lleva_a_la_pantalla_de_consultas` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1608 paso 3 | `TestElRegistro::test_el_anuncio` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1609 | `TestElRegistro::test_en_singular` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1610 | `TestElRegistro::test_el_codigo_siguiente` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1611 | `TestElRegistro::test_una_falla_inesperada` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1612 paso 3 | `TestLaBajaSimultanea::test_el_registro_espera_a_la_baja_del_producto` | FALLÓ | `assert False` |
| CP-1612 pasos 1 y 2 | `TestLaVerificacionAlRegistrar::test_consultar_vuelve_a_controlar` | FALLÓ | `AttributeError: type object 'Consulta' has no attribute 'realizar'` |
| CP-1613 paso 1 | `TestLosCorreos::test_un_correo_por_proveedor` | ERROR | `failed on setup with "django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplica` |
| CP-1613 paso 2 | `TestLosCorreos::test_el_enlace_de_cada_respuesta` | ERROR | `failed on setup with "django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplica` |
| CP-1613 paso 3 | `TestLosCorreos::test_el_codigo_se_genera_al_enviar` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1614 | `TestLosCorreos::test_una_sola_conexion` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1615 | `TestLosCorreos::test_el_codigo_no_queda_a_la_vista` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1616 | `TestLosCorreosQueFallan::test_falla_uno` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1617 | `TestLosCorreosQueFallan::test_fallan_todos` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1618 | `TestLosCorreosQueFallan::test_el_servidor_de_correo_no_responde` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1619 | `TestLosCorreosQueFallan::test_sin_gerente_activo` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplicar_consulta' is not a v` |
| CP-1620 paso 5 | `TestProductoEnConsultaPendiente::test_la_baja_del_producto` | ERROR | `failed on setup with "django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplica` |
| CP-1620 pasos 1 a 4 | `TestProductoEnConsultaPendiente::test_segun_el_estado_de_la_consulta` | ERROR | `failed on setup with "django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_consulta' not found. 'aplica` |
| CP-1621 | `TestMigracionDelPermisoDeRealizarConsultas::test_el_permiso_nuevo_lo_tiene_solo_el_gerente` | FALLÓ | `apps.roles.models.Permiso.DoesNotExist: Permiso matching query does not exist.` |
