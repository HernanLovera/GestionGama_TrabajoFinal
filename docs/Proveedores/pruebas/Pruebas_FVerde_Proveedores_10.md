# Pruebas — Fase verde 10 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Módulo** | Gestión de proveedores: el nombre del item del catálogo, de hasta 300 caracteres (D-869) |
| **Pruebas** | CP-1432 (`test_tablas.py`), CP-1491 y CP-1494 (`test_catalogo.py`) |
| **Documento de pruebas** | [PRUEBAS_proveedores_modelos.md](PRUEBAS_proveedores_modelos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_15.md](Pruebas_FRoja_Proveedores_15.md) |
| **Cambios en el proyecto** | La implementación aprobada por el autor (15/11/2026): `max_length=300` en `ItemCatalogoPrecios.nombre_producto` y el límite de 300 en `catalogo.py`; la migración `proveedores.0003_nombre_del_item_de_300`, aplicada con permiso del autor después del respaldo `respaldos/gamagestion_antes_nombre_300_20261115.dump`. Detalle en IMPL-154. |

---

## 1. Ejecución

En el proyecto: `pytest apps/proveedores` y la suite completa, en dos partes por la memoria de la máquina (`--ignore=apps/ventas` y `apps/ventas`).

## 2. Resumen

| Ejecución | Pasan | Fallan | Omitidas |
|---|---|---|---|
| Proveedores | 333 | 2 | 0 |
| Suite completa, sin ventas | 2406 | 2 | 8 |
| Suite completa, ventas | 739 | 0 | 0 |
| **Suite completa** | **3145** | **2** | **8** |

Las que fallan son las esperadas: CP-1443 y CP-1444 (las pestañas de los pasos 7 y 12, D-799). Las 8 omitidas esperan el módulo de pedidos o las consultas de disponibilidad (las 6 de inventario, CP-1148 y CP-1149). Respecto de la [fase verde 9](Pruebas_FVerde_Proveedores_9.md) (3144 pasan), suma CP-1543 paso 3 (D-868).

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1432 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos` (5 ejecuciones) | PASÓ | — |
| CP-1432 | `TestCatalogoDePrecios::test_item_largos_maximos_y_sin_nombre` | PASÓ | — |
| CP-1491 | `TestLecturaDelCatalogo::test_los_problemas_de_cada_fila` | PASÓ | — |
| CP-1494 | `TestProcesamientoDelCatalogo::test_un_nombre_de_trescientos_caracteres` | PASÓ | — |
