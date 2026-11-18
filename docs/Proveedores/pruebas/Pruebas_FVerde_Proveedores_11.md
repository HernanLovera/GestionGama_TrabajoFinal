# Pruebas — Fase verde 11 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Módulo** | Gestión de proveedores: paso 12, el gráfico de precios y aplicar el precio de compra (D-870 a D-881); el método de inventario (D-879) y la descripción del permiso (roles) |
| **Pruebas** | `apps/proveedores/tests/test_vistas_grafico.py` (CP-1554 a CP-1578), `apps/inventario/tests/test_models.py` (CP-1548 a CP-1552), `apps/roles/tests/test_models.py` (CP-1553, CP-1032) y CP-1444 |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_17.md](Pruebas_FRoja_Proveedores_17.md) |
| **Cambios en el proyecto** | La implementación aprobada por el autor (15/11/2026): `ProductoEmpaquetado.aplicar_precio_compra`; los formularios, las vistas (`views/grafico.py`), las cuatro direcciones, las plantillas (con las pestañas compartidas) y los estilos del gráfico; la migración `roles.0007_descripcion_de_ver_proveedores`, aplicada con permiso del autor después del respaldo `respaldos/gamagestion_antes_grafico_20261115.dump`. Detalle en IMPL-155. |

---

## 1. Ejecución

- En el proyecto: `pytest apps/proveedores apps/inventario/tests/test_models.py apps/roles`, y la suite completa en dos partes por la memoria de la máquina (`--ignore=apps/ventas` y `apps/ventas`).
- Después de los pasos de D-881 (por la [mutación 10](Pruebas_Mutacion_Proveedores_10.md)), de nuevo los tres módulos.

## 2. Resumen

| Ejecución | Pasan | Fallan | Omitidas |
|---|---|---|---|
| Proveedores, modelo de inventario y roles | 822 | 1 | 4 |
| Suite completa, sin ventas | 2442 | 1 | 8 |
| Suite completa, ventas | 739 | 0 | 0 |
| **Suite completa** | **3181** | **1** | **8** |
| Proveedores, modelo de inventario y roles, con los pasos de D-881 | 824 | 1 | 4 |

La que falla es la esperada: CP-1443 (la pestaña de las consultas de disponibilidad, paso 7). **CP-1444 pasa**: la pestaña del gráfico lleva a su pantalla. Las 8 omitidas esperan el módulo de pedidos o las consultas de disponibilidad. Respecto de la [fase verde 10](Pruebas_FVerde_Proveedores_10.md) (3145 pasan), suman las 35 ejecuciones del paso y CP-1444.

## 3. Resultado por caso de prueba (con los pasos de D-881)

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1032 | `TestPermisosYRolesIniciales::test_los_permisos_del_sistema` | PASÓ | — |
| CP-1444 | `TestLaPantalla::test_pestana_grafico_de_precios` | PASÓ | — |
| CP-1548 | `TestAplicarPrecioDeCompra::test_solo_el_precio` | PASÓ | — |
| CP-1549 | `TestAplicarPrecioDeCompra::test_el_fraccionado_se_recalcula` | PASÓ | — |
| CP-1550 | `TestAplicarPrecioDeCompra::test_con_el_nombre` | PASÓ | — |
| CP-1551 | `TestAplicarPrecioDeCompra::test_un_producto_dado_de_baja` | PASÓ | — |
| CP-1552 | `TestAplicarPrecioDeCompra::test_si_algo_falla_no_cambia_nada` | PASÓ | — |
| CP-1553 | `TestMigracionDeLaDescripcionDeVerProveedores::test_la_descripcion_incluye_el_grafico_de_precios` | PASÓ | — |
| CP-1554 | `TestLaPestanaDelGrafico::test_la_pantalla` | PASÓ | — |
| CP-1555 | `TestLaPestanaDelGrafico::test_sin_permiso_y_sin_sesion` | PASÓ | — |
| CP-1555 paso 3 | `TestLaPestanaDelGrafico::test_sin_ver_los_proveedores_no_se_aplica` | PASÓ | — |
| CP-1556 | `TestLaBusqueda::test_por_nombre` | PASÓ | — |
| CP-1557 | `TestLaBusqueda::test_por_codigo` | PASÓ | — |
| CP-1558 | `TestLaBusqueda::test_hasta_diez_sugerencias` | PASÓ | — |
| CP-1559 | `TestLaBusqueda::test_sin_texto_o_sin_coincidencias` | PASÓ | — |
| CP-1560 | `TestLaBusqueda::test_un_criterio_que_no_se_puede_validar` | PASÓ | — |
| CP-1561 | `TestElGrafico::test_el_grafico_de_la_imagen` | PASÓ | — |
| CP-1562 | `TestElGrafico::test_lo_que_no_entra_en_el_grafico` | PASÓ | — |
| CP-1563 | `TestElGrafico::test_una_unica_oferta` | PASÓ | — |
| CP-1564 | `TestElGrafico::test_empates` | PASÓ | — |
| CP-1565 | `TestElGrafico::test_sin_ofertas` | PASÓ | — |
| CP-1566 | `TestElGrafico::test_un_producto_que_no_se_puede_comparar` | PASÓ | — |
| CP-1567 | `TestElGrafico::test_los_botones_segun_el_permiso` | PASÓ | — |
| CP-1568 | `TestLaConfirmacion::test_la_ventana` | PASÓ | — |
| CP-1569 | `TestLaConfirmacion::test_con_un_fraccionado` | PASÓ | — |
| CP-1570 | `TestLaConfirmacion::test_avisos_en_lugar_de_la_casilla[igual]` | PASÓ | — |
| CP-1570 | `TestLaConfirmacion::test_avisos_en_lugar_de_la_casilla[vacio]` | PASÓ | — |
| CP-1570 | `TestLaConfirmacion::test_avisos_en_lugar_de_la_casilla[mas_de_89]` | PASÓ | — |
| CP-1571 | `TestLaConfirmacion::test_una_oferta_o_un_producto_que_no_sirven` | PASÓ | — |
| CP-1572 | `TestAplicarElPrecio::test_solo_el_precio` | PASÓ | — |
| CP-1573 | `TestAplicarElPrecio::test_con_el_nombre` | PASÓ | — |
| CP-1574 | `TestAplicarElPrecio::test_la_casilla_sin_un_nombre_que_se_pueda_usar[igual]` | PASÓ | — |
| CP-1574 | `TestAplicarElPrecio::test_la_casilla_sin_un_nombre_que_se_pueda_usar[vacio]` | PASÓ | — |
| CP-1574 | `TestAplicarElPrecio::test_la_casilla_sin_un_nombre_que_se_pueda_usar[largo]` | PASÓ | — |
| CP-1575 | `TestAplicarElPrecio::test_la_oferta_cambio_al_aceptar` | PASÓ | — |
| CP-1576 | `TestAplicarElPrecio::test_el_producto_se_dio_de_baja` | PASÓ | — |
| CP-1576 paso 2 | `TestAplicarElPrecio::test_la_confirmacion_de_un_producto_dado_de_baja` | PASÓ | — |
| CP-1577 | `TestAplicarElPrecio::test_el_precio_de_venta_superaria_el_maximo` | PASÓ | — |
| CP-1578 | `TestAplicarElPrecio::test_una_falla_inesperada` | PASÓ | — |
