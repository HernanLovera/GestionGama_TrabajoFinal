# Pruebas — Fase roja 4 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: paso 2, la pantalla de proveedores (D-798 a D-808) |
| **Pruebas** | `apps/proveedores/tests/test_vistas_proveedores.py` (CP-1439 a CP-1455) |
| **Documento de pruebas** | [PRUEBAS_proveedores_pantallas.md](PRUEBAS_proveedores_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_3.md](Pruebas_FRoja_Proveedores_3.md) |
| **Cambios en el proyecto** | **Ninguno.** El estado inicial se armó en una copia. |

---

## 1. Método

En una copia del proyecto, las piezas vacías: la dirección `proveedores/` (`proveedores:proveedores`, en `apps/proveedores/urls.py` y en `config/urls.py`) y la vista `proveedores`, en `apps/proveedores/views/` (como los demás módulos), que devuelve una página vacía. Sin plantilla, sin permiso, sin control de la sesión y sin el botón del menú.

**Ejecución** (en la copia, con una base de prueba propia): `pytest apps/proveedores/tests/test_vistas_proveedores.py --create-db`.

## 2. Resumen

| Dato | Valor |
|---|---|
| Ejecuciones | **27** (17 CP) |
| Fallaron | **25** |
| Pasaron | **2** |

**Las 25 que fallan** lo hacen por lo que falta: la vista no pide la sesión (CP-1439), no controla el permiso (CP-1440), la página está vacía (sin menú, pestañas, barra, columnas, botones, filas ni detalle: CP-1441, CP-1442, CP-1445, CP-1446, CP-1448, CP-1450, CP-1453), no entrega la lista ni el total (`'NoneType' object is not subscriptable`: CP-1447, CP-1449, CP-1451, CP-1452, CP-1455) y no existen las pantallas de las otras dos pestañas (`NoReverseMatch`: CP-1443 y CP-1444, que seguirán fallando hasta los pasos 7 y 12, D-799).

**Las 2 que pasan, y por qué está bien:** son de &quot;no ocurre&quot;. CP-1441 paso 2 (sin el permiso no hay botón en el menú): la página vacía no tiene menú. CP-1454 (ver y buscar no se anuncian): la vista vacía no anuncia nada. Las dos se cubren en la mutación, con la pantalla implementada.

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1439 | `TestAccesoProveedores::test_sin_sesion_se_pide_iniciar_sesion` | FALLÓ | `assert 200 == 302` |
| CP-1440 | `TestAccesoProveedores::test_sin_el_permiso_de_ver_los_proveedores` | FALLÓ | `AssertionError: assert 'no tiene acceso' in ''` |
| CP-1441 | `TestAccesoProveedores::test_boton_del_menu_segun_el_permiso[False]` | PASÓ | — |
| CP-1441 | `TestAccesoProveedores::test_boton_del_menu_segun_el_permiso[True]` | FALLÓ | `assert ('data-etiqueta="proveedores"' in '') is True` |
| CP-1441 | `TestAccesoProveedores::test_el_boton_esta_en_la_seccion_operacion` | FALLÓ | `ValueError: substring not found` |
| CP-1442 | `TestLaPantalla::test_pestana_proveedores_activa` | FALLÓ | `assert None is not None` |
| CP-1443 | `TestLaPantalla::test_pestana_consultas_de_disponibilidad` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'consultas' not found. 'consultas' is not a valid view function or pattern name.` |
| CP-1444 | `TestLaPantalla::test_pestana_grafico_de_precios` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'grafico' not found. 'grafico' is not a valid view function or pattern name.` |
| CP-1445 | `TestLaPantalla::test_barra_y_columnas` | FALLÓ | `assert 'placeholder="buscar proveedor"' in ''` |
| CP-1446 | `TestLaPantalla::test_botones_de_cada_proveedor` | FALLÓ | `StopIteration` |
| CP-1447 | `TestListaProveedores::test_todos_ordenados_por_nombre` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1448 | `TestListaProveedores::test_datos_de_cada_proveedor` | FALLÓ | `StopIteration` |
| CP-1448 | `TestListaProveedores::test_detalle_sin_direccion_ni_telefono` | FALLÓ | `assert 'dirección — teléfono —' in ''` |
| CP-1449 | `TestListaProveedores::test_paginacion_y_total` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1450 | `TestListaProveedores::test_total_en_singular[al_buscar]` | FALLÓ | `AssertionError: assert '1 proveedor' in ''` |
| CP-1450 | `TestListaProveedores::test_total_en_singular[pantalla_completa]` | FALLÓ | `AssertionError: assert '1 proveedor' in ''` |
| CP-1451 | `TestListaProveedores::test_sin_resultados` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1452 | `TestBusquedaProveedores::test_buscar_por_nombre[  pinturas  -esperados4]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1452 | `TestBusquedaProveedores::test_buscar_por_nombre[-esperados5]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1452 | `TestBusquedaProveedores::test_buscar_por_nombre[P\xc9REZ-esperados1]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1452 | `TestBusquedaProveedores::test_buscar_por_nombre[era-esperados2]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1452 | `TestBusquedaProveedores::test_buscar_por_nombre[p\xe9rez-esperados0]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1452 | `TestBusquedaProveedores::test_buscar_por_nombre[perez-esperados3]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1453 | `TestBusquedaProveedores::test_busqueda_sin_boton` | FALLÓ | `assert 'name="q"' in ''` |
| CP-1454 | `TestBusquedaProveedores::test_las_consultas_no_se_anuncian` | PASÓ | — |
| CP-1455 | `TestBusquedaAlterada::test_los_enlaces_de_las_paginas_llevan_lo_validado` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-1455 | `TestBusquedaAlterada::test_una_busqueda_que_no_se_puede_validar` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
