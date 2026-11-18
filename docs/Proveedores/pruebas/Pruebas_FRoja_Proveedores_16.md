# Pruebas — Fase roja 16 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Módulo** | Gestión de proveedores: paso 12, el gráfico de precios y aplicar el precio de compra (D-870 a D-880); el método de inventario (D-879) y la descripción del permiso (roles) |
| **Pruebas** | `apps/proveedores/tests/test_vistas_grafico.py` (CP-1554 a CP-1578), `apps/inventario/tests/test_models.py` (CP-1548 a CP-1552) y `apps/roles/tests/test_models.py` (CP-1553 y CP-1032) |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_9.md](Pruebas_Mutacion_Proveedores_9.md) |
| **Cambios en el proyecto** | Solo las pruebas y sus documentos (proveedores, inventario y roles), aprobados por el autor (15/11/2026). |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Ejecuciones del paso | **36** |
| Fallaron | **36** |
| Pasaron | **0** |

Fallan por lo que falta: no existen las direcciones del gráfico (`NoReverseMatch`), el método `aplicar_precio_compra` de inventario ni la migración que cambia la descripción del permiso (CP-1553; CP-1032 espera la descripción nueva).

**Próximo paso:** [Pruebas_FRoja_Proveedores_17.md](Pruebas_FRoja_Proveedores_17.md), en una copia con las piezas vacías.

## 2. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1032 | `TestPermisosYRolesIniciales::test_los_permisos_del_sistema` | FALLÓ | `AssertionError: assert {'clientes.al...e baja.', ...} == {'inventario....marcas.', ...}` |
| CP-1548 | `TestAplicarPrecioDeCompra::test_solo_el_precio` | FALLÓ | `AttributeError: 'ProductoEmpaquetado' object has no attribute 'aplicar_precio_compra'` |
| CP-1549 | `TestAplicarPrecioDeCompra::test_el_fraccionado_se_recalcula` | FALLÓ | `AttributeError: 'ProductoEmpaquetado' object has no attribute 'aplicar_precio_compra'` |
| CP-1550 | `TestAplicarPrecioDeCompra::test_con_el_nombre` | FALLÓ | `AttributeError: 'ProductoEmpaquetado' object has no attribute 'aplicar_precio_compra'` |
| CP-1551 | `TestAplicarPrecioDeCompra::test_un_producto_dado_de_baja` | FALLÓ | `AttributeError: 'ProductoEmpaquetado' object has no attribute 'aplicar_precio_compra'` |
| CP-1552 | `TestAplicarPrecioDeCompra::test_si_algo_falla_no_cambia_nada` | FALLÓ | `AttributeError: 'ProductoEmpaquetado' object has no attribute 'aplicar_precio_compra'` |
| CP-1553 | `TestMigracionDeLaDescripcionDeVerProveedores::test_la_descripcion_incluye_el_grafico_de_precios` | FALLÓ | `AssertionError: assert 'Permite ingr...sponibilidad.' == 'Permite ingr...o de precios.'` |
| CP-1554 | `TestLaPestanaDelGrafico::test_la_pantalla` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'grafico' not found. 'grafico' is not a valid view function or patter` |
| CP-1555 | `TestLaPestanaDelGrafico::test_sin_permiso_y_sin_sesion` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'grafico' not found. 'grafico' is not a valid view function or patter` |
| CP-1556 | `TestLaBusqueda::test_por_nombre` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'sugerencias_grafico' not found. 'sugerencias_grafico' is not a valid` |
| CP-1557 | `TestLaBusqueda::test_por_codigo` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'sugerencias_grafico' not found. 'sugerencias_grafico' is not a valid` |
| CP-1558 | `TestLaBusqueda::test_hasta_diez_sugerencias` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'sugerencias_grafico' not found. 'sugerencias_grafico' is not a valid` |
| CP-1559 | `TestLaBusqueda::test_sin_texto_o_sin_coincidencias` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'sugerencias_grafico' not found. 'sugerencias_grafico' is not a valid` |
| CP-1560 | `TestLaBusqueda::test_un_criterio_que_no_se_puede_validar` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'sugerencias_grafico' not found. 'sugerencias_grafico' is not a valid` |
| CP-1561 | `TestElGrafico::test_el_grafico_de_la_imagen` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'grafico' not found. 'grafico' is not a valid view function or patter` |
| CP-1562 | `TestElGrafico::test_lo_que_no_entra_en_el_grafico` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'grafico' not found. 'grafico' is not a valid view function or patter` |
| CP-1563 | `TestElGrafico::test_una_unica_oferta` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'grafico' not found. 'grafico' is not a valid view function or patter` |
| CP-1564 | `TestElGrafico::test_empates` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'grafico' not found. 'grafico' is not a valid view function or patter` |
| CP-1565 | `TestElGrafico::test_sin_ofertas` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'grafico' not found. 'grafico' is not a valid view function or patter` |
| CP-1566 | `TestElGrafico::test_un_producto_que_no_se_puede_comparar` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'grafico' not found. 'grafico' is not a valid view function or patter` |
| CP-1567 | `TestElGrafico::test_los_botones_segun_el_permiso` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'grafico' not found. 'grafico' is not a valid view function or patter` |
| CP-1568 | `TestLaConfirmacion::test_la_ventana` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_precio' not found. 'confirmar_precio' is not a valid view ` |
| CP-1569 | `TestLaConfirmacion::test_con_un_fraccionado` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_precio' not found. 'confirmar_precio' is not a valid view ` |
| CP-1570 | `TestLaConfirmacion::test_avisos_en_lugar_de_la_casilla[igual]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_precio' not found. 'confirmar_precio' is not a valid view ` |
| CP-1570 | `TestLaConfirmacion::test_avisos_en_lugar_de_la_casilla[vacio]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_precio' not found. 'confirmar_precio' is not a valid view ` |
| CP-1570 | `TestLaConfirmacion::test_avisos_en_lugar_de_la_casilla[mas_de_89]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_precio' not found. 'confirmar_precio' is not a valid view ` |
| CP-1571 | `TestLaConfirmacion::test_una_oferta_o_un_producto_que_no_sirven` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'confirmar_precio' not found. 'confirmar_precio' is not a valid view ` |
| CP-1572 | `TestAplicarElPrecio::test_solo_el_precio` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_precio' not found. 'aplicar_precio' is not a valid view func` |
| CP-1573 | `TestAplicarElPrecio::test_con_el_nombre` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_precio' not found. 'aplicar_precio' is not a valid view func` |
| CP-1574 | `TestAplicarElPrecio::test_la_casilla_sin_un_nombre_que_se_pueda_usar[igual]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_precio' not found. 'aplicar_precio' is not a valid view func` |
| CP-1574 | `TestAplicarElPrecio::test_la_casilla_sin_un_nombre_que_se_pueda_usar[vacio]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_precio' not found. 'aplicar_precio' is not a valid view func` |
| CP-1574 | `TestAplicarElPrecio::test_la_casilla_sin_un_nombre_que_se_pueda_usar[largo]` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_precio' not found. 'aplicar_precio' is not a valid view func` |
| CP-1575 | `TestAplicarElPrecio::test_la_oferta_cambio_al_aceptar` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_precio' not found. 'aplicar_precio' is not a valid view func` |
| CP-1576 | `TestAplicarElPrecio::test_el_producto_se_dio_de_baja` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_precio' not found. 'aplicar_precio' is not a valid view func` |
| CP-1577 | `TestAplicarElPrecio::test_el_precio_de_venta_superaria_el_maximo` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_precio' not found. 'aplicar_precio' is not a valid view func` |
| CP-1578 | `TestAplicarElPrecio::test_una_falla_inesperada` | FALLÓ | `django.urls.exceptions.NoReverseMatch: Reverse for 'aplicar_precio' not found. 'aplicar_precio' is not a valid view func` |
