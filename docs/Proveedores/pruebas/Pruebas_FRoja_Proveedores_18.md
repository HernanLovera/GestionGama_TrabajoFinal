# Pruebas — Fase roja 18 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Módulo** | Gestión de proveedores: el código del catálogo con solo letras y números (D-882), las recomendaciones como lista desplegable (D-883) y el recuadro del gráfico (D-884) |
| **Pruebas** | `test_catalogo.py` (CP-1579), `test_tablas.py` (CP-1432 paso 10) y `test_vistas_grafico.py` (CP-1554, CP-1556 a CP-1560) |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_10.md](Pruebas_Mutacion_Proveedores_10.md) |
| **Cambios en el proyecto** | Solo las pruebas y sus documentos, aprobados por el autor (15/11/2026). |

---

## 1. Método

Los problemas los encontró el autor al probar el sistema: el código del catálogo se guardaba con guiones y nunca coincidía en el gráfico; las recomendaciones no se veían como en el alta de descuentos por plazo; el gráfico no tenía recuadro. El código ya existe y es el estado de partida: una sola fase roja, en el proyecto.

**Ejecución:** `pytest apps/proveedores/tests/test_catalogo.py apps/proveedores/tests/test_tablas.py apps/proveedores/tests/test_vistas_grafico.py -k "<los casos del cambio>"`.

## 2. Resumen

Fallan las 8 ejecuciones del cambio, por la regla que falta: la lectura acepta códigos con otros símbolos, el modelo también, las recomendaciones no son una lista desplegable con el formato y los mensajes nuevos, y no hay recuadro ni texto inicial. Pasan las 5 de CP-1432 pasos 2 a 6, que no cambian.

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1579 | `TestLecturaDelCatalogo::test_un_codigo_con_otros_simbolos` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1432 pasos 2 a 6 y 10 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos[cambios0-catalogo]` | PASÓ | — |
| CP-1432 pasos 2 a 6 y 10 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos[cambios1-cod_producto]` | PASÓ | — |
| CP-1432 pasos 2 a 6 y 10 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos[cambios2-precio_compra]` | PASÓ | — |
| CP-1432 pasos 2 a 6 y 10 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos[cambios3-cod_producto]` | PASÓ | — |
| CP-1432 pasos 2 a 6 y 10 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos[cambios4-cod_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-1432 pasos 2 a 6 y 10 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos[cambios5-nombre_producto]` | PASÓ | — |
| CP-1554 | `TestLaPestanaDelGrafico::test_la_pantalla` | FALLÓ | `assert None` |
| CP-1556 | `TestLaBusqueda::test_por_nombre` | FALLÓ | `AssertionError: assert [] == ['martillo ca...ero – mar001']` |
| CP-1557 | `TestLaBusqueda::test_por_codigo` | FALLÓ | `AssertionError: assert [] == ['caja de cla...das – clv001']` |
| CP-1558 | `TestLaBusqueda::test_hasta_diez_sugerencias` | FALLÓ | `AssertionError: assert [] == ['tornillo 01... tor006', ...]` |
| CP-1559 | `TestLaBusqueda::test_sin_texto_o_sin_coincidencias` | FALLÓ | `assert 'escriba el nombre o el código del producto.' in ' '` |
| CP-1560 | `TestLaBusqueda::test_un_criterio_que_no_se_puede_validar` | FALLÓ | `AssertionError: assert [] == ['martillo ca...ero – mar001']` |
