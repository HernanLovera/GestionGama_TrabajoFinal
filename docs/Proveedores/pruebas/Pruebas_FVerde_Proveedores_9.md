# Pruebas — Fase verde 9 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: paso 6, ver y descargar el catálogo (D-860 a D-868) |
| **Pruebas** | `apps/proveedores/tests/test_vistas_ver_catalogo.py` (CP-1537 a CP-1547) |
| **Documento de pruebas** | [PRUEBAS_proveedores_pantallas.md](PRUEBAS_proveedores_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_14.md](Pruebas_FRoja_Proveedores_14.md) |
| **Cambios en el proyecto** | La implementación aprobada por el autor (14/11/2026): las vistas `ver_catalogo` y `descargar_catalogo`, sus direcciones, la ventana `_modal_catalogo.html`, el botón &quot;Ver catálogo&quot; conectado y los estilos de la ventana. Sin migración. Detalle en IMPL-153. |

---

## 1. Ejecución

- En el proyecto: `pytest apps/proveedores`, y la suite completa en dos partes por la memoria de la máquina (`--ignore=apps/ventas` y `apps/ventas`).
- Después de los ajustes de D-868 (por la [mutación 8](Pruebas_Mutacion_Proveedores_8.md)), de nuevo `pytest apps/proveedores`.

## 2. Resumen

| Ejecución | Pasan | Fallan | Omitidas |
|---|---|---|---|
| Proveedores | 332 | 2 | 0 |
| Suite completa, sin ventas | 2405 | 2 | 8 |
| Suite completa, ventas | 739 | 0 | 0 |
| **Suite completa** | **3144** | **2** | **8** |
| Proveedores, con los ajustes de D-868 | 333 | 2 | 0 |

Las que fallan son las esperadas: CP-1443 y CP-1444 (las pestañas de los pasos 7 y 12, D-799). Desde esta ejecución, CP-1148 y CP-1149 (el botón Pedidos) se omiten hasta el módulo de pedidos, como las 6 de inventario que ya se omitían (pedido del autor, 14/11/2026). Respecto de la [fase verde 8](Pruebas_FVerde_Proveedores_8.md) (3131 pasan), suman las 13 ejecuciones del paso 6.

## 3. Resultado por caso de prueba (con los ajustes de D-868)

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1537 | `TestLaVentanaDelCatalogo::test_la_ventana_con_el_catalogo` | PASÓ | — |
| CP-1538 | `TestLaVentanaDelCatalogo::test_un_producto_y_sin_nombre` | PASÓ | — |
| CP-1539 | `TestLaVentanaDelCatalogo::test_se_muestra_el_catalogo_mas_reciente` | PASÓ | — |
| CP-1540 | `TestLaVentanaDelCatalogo::test_un_proveedor_sin_catalogo` | PASÓ | — |
| CP-1541 | `TestLaVentanaDelCatalogo::test_un_proveedor_dado_de_baja` | PASÓ | — |
| CP-1542 | `TestLaVentanaDelCatalogo::test_mil_productos_en_menos_de_5_segundos` | PASÓ | — |
| CP-1543 | `TestLaDescarga::test_descarga_el_archivo_mas_reciente` | PASÓ | — |
| CP-1543 paso 3 | `TestLaDescarga::test_se_descarga_con_el_nombre_original` | PASÓ | — |
| CP-1544 | `TestLaDescarga::test_el_archivo_ya_no_esta_en_el_disco` | PASÓ | — |
| CP-1544 paso 2 | `TestLaDescarga::test_un_proveedor_sin_catalogo_no_tiene_descarga` | PASÓ | — |
| CP-1545 | `TestElAccesoAlCatalogo::test_un_proveedor_que_no_existe` | PASÓ | — |
| CP-1546 | `TestElAccesoAlCatalogo::test_sin_el_permiso` | PASÓ | — |
| CP-1546 paso 3 | `TestElAccesoAlCatalogo::test_sin_sesion` | PASÓ | — |
| CP-1547 | `TestElBotonDeLaTabla::test_ver_catalogo_abre_la_ventana` | PASÓ | — |
