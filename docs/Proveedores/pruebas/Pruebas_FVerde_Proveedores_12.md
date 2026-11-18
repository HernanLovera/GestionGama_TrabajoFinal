# Pruebas — Fase verde 12 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Módulo** | Gestión de proveedores: el código del catálogo con solo letras y números (D-882), las recomendaciones como lista desplegable (D-883) y el recuadro del gráfico (D-884) |
| **Pruebas** | CP-1579 y CP-1432 (`test_catalogo.py`, `test_tablas.py`); CP-1554 y CP-1556 a CP-1560 (`test_vistas_grafico.py`) |
| **Documentos de pruebas** | [PRUEBAS_proveedores_modelos.md](PRUEBAS_proveedores_modelos.md) y [PRUEBAS_proveedores_pantallas.md](PRUEBAS_proveedores_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_18.md](Pruebas_FRoja_Proveedores_18.md) |
| **Cambios en el proyecto** | La implementación aprobada por el autor (15/11/2026): la regla del código en `catalogo.py` y en `ItemCatalogoPrecios`; la vista de las recomendaciones y las plantillas del gráfico (la lista desplegable y el recuadro); los estilos. La migración `proveedores.0004_codigo_del_item_del_catalogo` (sin cambios en la base), aplicada con permiso del autor después del respaldo `respaldos/gamagestion_antes_codigo_catalogo_20261115.dump`. Detalle en IMPL-156. |

---

## 1. Ejecución

En el proyecto: `pytest apps/proveedores` y la suite completa, en dos partes por la memoria de la máquina (`--ignore=apps/ventas` y `apps/ventas`).

## 2. Resumen

| Ejecución | Pasan | Fallan | Omitidas |
|---|---|---|---|
| Proveedores | 367 | 1 | 0 |
| Suite completa, sin ventas | 2446 | 1 | 8 |
| Suite completa, ventas | 739 | 0 | 0 |
| **Suite completa** | **3185** | **1** | **8** |

La que falla es la esperada: CP-1443 (la pestaña de las consultas de disponibilidad, paso 7). Respecto de la [fase verde 11](Pruebas_FVerde_Proveedores_11.md) (3181 pasan), suman CP-1579, CP-1432 paso 10 y los dos pasos de D-881.

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1432 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos` (6 ejecuciones, con el paso 10) | PASÓ | — |
| CP-1554 | `TestLaPestanaDelGrafico::test_la_pantalla` | PASÓ | — |
| CP-1556 | `TestLaBusqueda::test_por_nombre` | PASÓ | — |
| CP-1557 | `TestLaBusqueda::test_por_codigo` | PASÓ | — |
| CP-1558 | `TestLaBusqueda::test_hasta_diez_sugerencias` | PASÓ | — |
| CP-1559 | `TestLaBusqueda::test_sin_texto_o_sin_coincidencias` | PASÓ | — |
| CP-1560 | `TestLaBusqueda::test_un_criterio_que_no_se_puede_validar` | PASÓ | — |
| CP-1579 | `TestLecturaDelCatalogo::test_un_codigo_con_otros_simbolos` | PASÓ | — |
