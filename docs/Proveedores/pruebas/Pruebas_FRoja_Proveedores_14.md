# Pruebas — Fase roja 14 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: paso 6, ver y descargar el catálogo (D-860 a D-867) |
| **Pruebas** | `apps/proveedores/tests/test_vistas_ver_catalogo.py` (CP-1537 a CP-1547) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_13.md](Pruebas_FRoja_Proveedores_13.md) |
| **Cambios en el proyecto** | **Ninguno.** El estado inicial se armó en una copia. |

---

## 1. Método

En una copia del proyecto, las piezas vacías: las direcciones `proveedores:ver_catalogo` y `proveedores:descargar_catalogo` existen, pero sus vistas responden vacío (sin controlar la sesión ni el permiso); no hay ventana del catálogo y el botón &quot;Ver catálogo&quot; de la tabla no está conectado.

**Ejecución** (en la copia, con una base de prueba propia): `pytest apps/proveedores/tests/test_vistas_ver_catalogo.py --create-db`.

## 2. Resumen

| Dato | Valor |
|---|---|
| Ejecuciones | **13** (11 CP) |
| Fallaron | **13** |
| Pasaron | **0** |

**Las 13 fallan** por lo que falta: la ventana no muestra el proveedor, el archivo, la cantidad ni la lista; no se informa el proveedor sin catálogo ni el que no existe; la descarga no entrega el archivo ni responde &quot;no existe&quot;; no se controla el permiso ni la sesión; el botón de la tabla no abre la ventana. Ninguna falla por un error de las pruebas.

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1537 | `TestLaVentanaDelCatalogo::test_la_ventana_con_el_catalogo` | FALLÓ | `AssertionError: assert 'distribuidora pérez s.r.l.' in ''` |
| CP-1538 | `TestLaVentanaDelCatalogo::test_un_producto_y_sin_nombre` | FALLÓ | `assert '1 producto ' in ''` |
| CP-1539 | `TestLaVentanaDelCatalogo::test_se_muestra_el_catalogo_mas_reciente` | FALLÓ | `assert 'catálogo: lista_nueva.xlsx, subido el 12/11/2026 a las 12:30' in ''` |
| CP-1540 | `TestLaVentanaDelCatalogo::test_un_proveedor_sin_catalogo` | FALLÓ | `AssertionError: assert 'lópez herramientas' in ''` |
| CP-1541 | `TestLaVentanaDelCatalogo::test_un_proveedor_dado_de_baja` | FALLÓ | `assert 0 == 3` |
| CP-1542 | `TestLaVentanaDelCatalogo::test_mil_productos_en_menos_de_5_segundos` | FALLÓ | `assert '1000 productos' in ''` |
| CP-1543 | `TestLaDescarga::test_descarga_el_archivo_mas_reciente` | FALLÓ | `KeyError: 'content-disposition'` |
| CP-1544 | `TestLaDescarga::test_el_archivo_ya_no_esta_en_el_disco` | FALLÓ | `assert 200 == 404` |
| CP-1544 paso 2 | `TestLaDescarga::test_un_proveedor_sin_catalogo_no_tiene_descarga` | FALLÓ | `assert 200 == 404` |
| CP-1545 | `TestElAccesoAlCatalogo::test_un_proveedor_que_no_existe` | FALLÓ | `assert 'el proveedor no existe.' in ''` |
| CP-1546 | `TestElAccesoAlCatalogo::test_sin_el_permiso` | FALLÓ | `assert 'no tiene acceso a los proveedores.' in ''` |
| CP-1546 paso 3 | `TestElAccesoAlCatalogo::test_sin_sesion` | FALLÓ | `AttributeError: 'HttpResponse' object has no attribute 'url'` |
| CP-1547 | `TestElBotonDeLaTabla::test_ver_catalogo_abre_la_ventana` | FALLÓ | `AssertionError: el botón Ver catálogo no abre la ventana` |
