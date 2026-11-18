# Pruebas — Fase verde 3 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: paso 2, la pantalla de proveedores (D-798 a D-808) |
| **Pruebas** | `apps/proveedores/tests/test_vistas_proveedores.py` (CP-1439 a CP-1455) y `apps/roles/tests/test_models.py` (CP-1456) |
| **Documento de pruebas** | [PRUEBAS_proveedores_pantallas.md](PRUEBAS_proveedores_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_4.md](Pruebas_FRoja_Proveedores_4.md) |
| **Cambios en el proyecto** | La implementación aprobada por el autor (14/11/2026), la migración del permiso (aplicada con respaldo) y el ajuste de lo esperado en las pruebas de roles y usuarios, con CP-1456. Detalle en IMPL-147. |

---

## 1. Ejecución

En el proyecto: la suite completa, en dos partes por la memoria de la máquina (`--ignore=apps/ventas` y `apps/ventas`).

## 2. Resumen

| Ejecución | Pasan | Fallan | Omitidas |
|---|---|---|---|
| Suite completa, sin ventas | 2264 | 4 | 6 |
| Suite completa, ventas | 739 | 0 | 0 |
| **Suite completa** | **3003** | **4** | **6** |

Las 4 que fallan son las esperadas: CP-1443 y CP-1444 (las pestañas de las consultas de disponibilidad y del gráfico de precios, cuyas pantallas llegan en los pasos 7 y 12, D-799) y CP-1148 y CP-1149 (el botón Pedidos). Respecto de la fase verde 1 (2970 pasan) y la [fase verde 2](Pruebas_FVerde_Proveedores_2.md) (CP-1438 rehecho: 7 ejecuciones más), suman las 25 de la pantalla que pasan y CP-1456; las pruebas de roles y usuarios con lo esperado actualizado siguen pasando.

## 3. Resultado por caso de prueba (los del paso)

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1439 | `TestAccesoProveedores::test_sin_sesion_se_pide_iniciar_sesion` | PASÓ | — |
| CP-1440 | `TestAccesoProveedores::test_sin_el_permiso_de_ver_los_proveedores` | PASÓ | — |
| CP-1441 | `TestAccesoProveedores::test_boton_del_menu_segun_el_permiso[False]` | PASÓ | — |
| CP-1441 | `TestAccesoProveedores::test_boton_del_menu_segun_el_permiso[True]` | PASÓ | — |
| CP-1441 | `TestAccesoProveedores::test_el_boton_esta_en_la_seccion_operacion` | PASÓ | — |
| CP-1442 | `TestLaPantalla::test_pestana_proveedores_activa` | PASÓ | — |
| CP-1443 | `TestLaPantalla::test_pestana_consultas_de_disponibilidad` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'consultas' not found. 'consultas' is not a valid view function or pattern name.` |
| CP-1444 | `TestLaPantalla::test_pestana_grafico_de_precios` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'grafico' not found. 'grafico' is not a valid view function or pattern name.` |
| CP-1445 | `TestLaPantalla::test_barra_y_columnas` | PASÓ | — |
| CP-1446 | `TestLaPantalla::test_botones_de_cada_proveedor` | PASÓ | — |
| CP-1447 | `TestListaProveedores::test_todos_ordenados_por_nombre` | PASÓ | — |
| CP-1448 | `TestListaProveedores::test_datos_de_cada_proveedor` | PASÓ | — |
| CP-1448 | `TestListaProveedores::test_detalle_sin_direccion_ni_telefono` | PASÓ | — |
| CP-1449 | `TestListaProveedores::test_paginacion_y_total` | PASÓ | — |
| CP-1450 | `TestListaProveedores::test_total_en_singular[al_buscar]` | PASÓ | — |
| CP-1450 | `TestListaProveedores::test_total_en_singular[pantalla_completa]` | PASÓ | — |
| CP-1451 | `TestListaProveedores::test_sin_resultados` | PASÓ | — |
| CP-1452 | `TestBusquedaProveedores::test_buscar_por_nombre[  pinturas  -esperados4]` | PASÓ | — |
| CP-1452 | `TestBusquedaProveedores::test_buscar_por_nombre[-esperados5]` | PASÓ | — |
| CP-1452 | `TestBusquedaProveedores::test_buscar_por_nombre[P\xc9REZ-esperados1]` | PASÓ | — |
| CP-1452 | `TestBusquedaProveedores::test_buscar_por_nombre[era-esperados2]` | PASÓ | — |
| CP-1452 | `TestBusquedaProveedores::test_buscar_por_nombre[p\xe9rez-esperados0]` | PASÓ | — |
| CP-1452 | `TestBusquedaProveedores::test_buscar_por_nombre[perez-esperados3]` | PASÓ | — |
| CP-1453 | `TestBusquedaProveedores::test_busqueda_sin_boton` | PASÓ | — |
| CP-1454 | `TestBusquedaProveedores::test_las_consultas_no_se_anuncian` | PASÓ | — |
| CP-1455 | `TestBusquedaAlterada::test_los_enlaces_de_las_paginas_llevan_lo_validado` | PASÓ | — |
| CP-1455 | `TestBusquedaAlterada::test_una_busqueda_que_no_se_puede_validar` | PASÓ | — |
| CP-1456 | `TestMigracionDelPermisoDeVerProveedores::test_el_permiso_nuevo_lo_tienen_el_gerente_y_el_empleado` | PASÓ | — |
