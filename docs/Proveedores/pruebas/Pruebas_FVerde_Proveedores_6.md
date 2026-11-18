# Pruebas — Fase verde 6 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: el nombre del item del catálogo, de hasta 100 caracteres (D-846) |
| **Pruebas** | CP-1432 (`test_tablas.py`), CP-1491 y CP-1494 (`test_catalogo.py`) |
| **Documento de pruebas** | [PRUEBAS_proveedores_modelos.md](PRUEBAS_proveedores_modelos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_9.md](Pruebas_FRoja_Proveedores_9.md) |
| **Cambios en el proyecto** | La implementación aprobada por el autor (14/11/2026): `max_length=100` en `ItemCatalogoPrecios.nombre_producto` y el límite de 100 en `catalogo.py`; la migración `proveedores.0002_nombre_del_item_del_catalogo`, aplicada con permiso del autor después del respaldo `respaldos/gamagestion_antes_nombre_item_catalogo_20261114.dump`. Detalle en IMPL-150. |

---

## 1. Ejecución

- La suite completa, en el proyecto, en dos partes por la memoria de la máquina (`--ignore=apps/ventas` y `apps/ventas`).
- Después de agregar CP-1494 paso 2 (por la [mutación 5](Pruebas_Mutacion_Proveedores_5.md)), de nuevo `pytest apps/proveedores`.

## 2. Resumen

| Ejecución | Pasan | Fallan | Omitidas |
|---|---|---|---|
| Suite completa, sin ventas | 2366 | 4 | 6 |
| Suite completa, ventas | 739 | 0 | 0 |
| **Suite completa** | **3105** | **4** | **6** |
| Proveedores, con CP-1494 paso 2 | 296 | 2 | 0 |

Las que fallan son las esperadas: CP-1443 y CP-1444 (las pestañas de los pasos 7 y 12, D-799) y CP-1148 y CP-1149 (el botón Pedidos). Respecto de la [fase verde 5](Pruebas_FVerde_Proveedores_5.md) (3094 pasan), suman las 11 pruebas agregadas por la mutación 4; CP-1494 paso 2 suma una más en proveedores.

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1432 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos` (5 ejecuciones) | PASÓ | — |
| CP-1432 | `TestCatalogoDePrecios::test_item_largos_maximos_y_sin_nombre` | PASÓ | — |
| CP-1491 | `TestLecturaDelCatalogo::test_los_problemas_de_cada_fila` | PASÓ | — |
| CP-1494 | `TestProcesamientoDelCatalogo::test_el_primer_catalogo` | PASÓ | — |
| CP-1494 | `TestProcesamientoDelCatalogo::test_un_nombre_de_cien_caracteres` | PASÓ | — |
