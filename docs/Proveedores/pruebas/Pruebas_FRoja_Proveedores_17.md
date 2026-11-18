# Pruebas — Fase roja 17 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Módulo** | Gestión de proveedores: paso 12, el gráfico de precios y aplicar el precio de compra (D-870 a D-880) |
| **Pruebas** | Las de la [fase roja 16](Pruebas_FRoja_Proveedores_16.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_16.md](Pruebas_FRoja_Proveedores_16.md) |
| **Cambios en el proyecto** | **Ninguno.** El estado inicial se armó en una copia. |

---

## 1. Método

En una copia del proyecto, las piezas vacías: las cuatro direcciones del gráfico existen, pero sus vistas responden vacío; `aplicar_precio_compra` no hace nada; la migración `roles.0007` existe sin cambiar nada; las pestañas siguen como estaban.

## 2. Resumen

| Dato | Valor |
|---|---|
| Ejecuciones del paso | **36** |
| Fallaron | **35** |
| Pasaron | **1** |

**Las que fallan** lo hacen por lo que falta: la pantalla, las recomendaciones, el gráfico, la confirmación y aplicar no muestran ni hacen nada; el método no cambia el precio ni el nombre; la descripción del permiso no cambia. Ninguna falla por un error de las pruebas.

**La que pasa, y por qué está bien:** CP-1562 (lo que no entra en el gráfico) verifica que ciertos proveedores no aparezcan, y la pieza vacía no muestra nada. Se cubre en la mutación.

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1032 | `TestPermisosYRolesIniciales::test_los_permisos_del_sistema` | FALLÓ | `AssertionError: assert {'clientes.al...e baja.', ...} == {'inventario....marcas.', ...}` |
| CP-1548 | `TestAplicarPrecioDeCompra::test_solo_el_precio` | FALLÓ | `AssertionError: assert Decimal('1000.00') == Decimal('705.31')` |
| CP-1549 | `TestAplicarPrecioDeCompra::test_el_fraccionado_se_recalcula` | FALLÓ | `AssertionError: assert Decimal('2240.00') == Decimal('2016.00')` |
| CP-1550 | `TestAplicarPrecioDeCompra::test_con_el_nombre` | FALLÓ | `AssertionError: assert 'Caja de clavos 2 pulgadas' == 'Caja de clav...is 2 pulgadas'` |
| CP-1551 | `TestAplicarPrecioDeCompra::test_un_producto_dado_de_baja` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1552 | `TestAplicarPrecioDeCompra::test_si_algo_falla_no_cambia_nada` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1553 | `TestMigracionDeLaDescripcionDeVerProveedores::test_la_descripcion_incluye_el_grafico_de_precios` | FALLÓ | `AssertionError: assert 'Permite ingr...sponibilidad.' == 'Permite ingr...o de precios.'` |
| CP-1554 | `TestLaPestanaDelGrafico::test_la_pantalla` | FALLÓ | `KeyError: '/proveedores/grafico/'` |
| CP-1555 | `TestLaPestanaDelGrafico::test_sin_permiso_y_sin_sesion` | FALLÓ | `assert 'no tiene acceso' in ''` |
| CP-1556 | `TestLaBusqueda::test_por_nombre` | FALLÓ | `AssertionError: assert [] == ['martillo ca...ero · mar001']` |
| CP-1557 | `TestLaBusqueda::test_por_codigo` | FALLÓ | `AssertionError: assert [] == ['caja de cla...das · clv001']` |
| CP-1558 | `TestLaBusqueda::test_hasta_diez_sugerencias` | FALLÓ | `AssertionError: assert [] == ['tornillo 01... tor006', ...]` |
| CP-1559 | `TestLaBusqueda::test_sin_texto_o_sin_coincidencias` | FALLÓ | `assert 'no se encontraron productos.' in ''` |
| CP-1560 | `TestLaBusqueda::test_un_criterio_que_no_se_puede_validar` | FALLÓ | `AssertionError: assert [] == ['martillo ca...ero · mar001']` |
| CP-1561 | `TestElGrafico::test_el_grafico_de_la_imagen` | FALLÓ | `AssertionError: assert 'viendo: martillo carpintero · mar001' in ''` |
| CP-1562 | `TestElGrafico::test_lo_que_no_entra_en_el_grafico` | PASÓ | — |
| CP-1563 | `TestElGrafico::test_una_unica_oferta` | FALLÓ | `AssertionError: assert 'única oferta: proveedor 1 · $ 950,00' in ''` |
| CP-1564 | `TestElGrafico::test_empates` | FALLÓ | `AssertionError: assert 'mejor oferta: proveedor 3 · $ 705,31' in ''` |
| CP-1565 | `TestElGrafico::test_sin_ofertas` | FALLÓ | `assert 'viendo: pinza universal · pin001' in ''` |
| CP-1566 | `TestElGrafico::test_un_producto_que_no_se_puede_comparar` | FALLÓ | `AssertionError: 38` |
| CP-1567 | `TestElGrafico::test_los_botones_segun_el_permiso` | FALLÓ | `AssertionError: falta el botón Aplicar precio de la oferta` |
| CP-1568 | `TestLaConfirmacion::test_la_ventana` | FALLÓ | `AssertionError: assert '¿está seguro de que quiere aplicar el precio de compra de proveedor 3 a martillo carpintero (mar` |
| CP-1569 | `TestLaConfirmacion::test_con_un_fraccionado` | FALLÓ | `AssertionError: assert 'precio de venta nuevo: $ 2.128,00' in ''` |
| CP-1570 | `TestLaConfirmacion::test_avisos_en_lugar_de_la_casilla[igual]` | FALLÓ | `assert 'el nombre del producto ya es igual al del catálogo' in ''` |
| CP-1570 | `TestLaConfirmacion::test_avisos_en_lugar_de_la_casilla[vacio]` | FALLÓ | `assert 'el nombre del producto en el catálogo está vacío' in ''` |
| CP-1570 | `TestLaConfirmacion::test_avisos_en_lugar_de_la_casilla[mas_de_89]` | FALLÓ | `assert 'el nombre del producto en el catálogo supera los 89 caracteres.' in ''` |
| CP-1571 | `TestLaConfirmacion::test_una_oferta_o_un_producto_que_no_sirven` | FALLÓ | `AssertionError: 69` |
| CP-1572 | `TestAplicarElPrecio::test_solo_el_precio` | FALLÓ | `assert False` |
| CP-1573 | `TestAplicarElPrecio::test_con_el_nombre` | FALLÓ | `assert False` |
| CP-1574 | `TestAplicarElPrecio::test_la_casilla_sin_un_nombre_que_se_pueda_usar[igual]` | FALLÓ | `assert False` |
| CP-1574 | `TestAplicarElPrecio::test_la_casilla_sin_un_nombre_que_se_pueda_usar[vacio]` | FALLÓ | `assert False` |
| CP-1574 | `TestAplicarElPrecio::test_la_casilla_sin_un_nombre_que_se_pueda_usar[largo]` | FALLÓ | `assert False` |
| CP-1575 | `TestAplicarElPrecio::test_la_oferta_cambio_al_aceptar` | FALLÓ | `assert 'la oferta cambió: vuelva a consultar el gráfico.' in ''` |
| CP-1576 | `TestAplicarElPrecio::test_el_producto_se_dio_de_baja` | FALLÓ | `assert 'el producto está dado de baja.' in ''` |
| CP-1577 | `TestAplicarElPrecio::test_el_precio_de_venta_superaria_el_maximo` | FALLÓ | `assert 'con la fórmula vigente, el precio de venta superaría el máximo permitido (9.999.999.999,99).' in ''` |
| CP-1578 | `TestAplicarElPrecio::test_una_falla_inesperada` | FALLÓ | `assert False` |
