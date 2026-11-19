# Pruebas — Fase roja 21 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 18/11/2026 |
| **Módulo** | Gestión de proveedores: el código del producto del proveedor y la comparación por nombre en los catálogos (D-952), y la ventana del catálogo con los dos códigos (D-953) |
| **Pruebas** | CP-1710 a CP-1721 (nuevos), en `test_tablas.py`, `test_catalogo.py`, `test_buzon.py` y `test_vistas_ver_catalogo.py`; los casos existentes adaptados al funcionamiento nuevo, en esos archivos y en `conftest.py`, `test_vistas_catalogo.py` y `test_vistas_grafico.py` |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_20.md](Pruebas_FRoja_Proveedores_20.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 373 a 403, 18/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/proveedores`.

## 2. Resumen

**60 fallan y 447 pasan.** Todas fallan por lo que falta implementar:

| Pruebas | Por qué fallan |
|---|---|
| CP-1710 a CP-1721 (las 12 nuevas) | No existen `cod_prod_prov`, la comparación por el código del proveedor, la vinculación por nombre, el aviso de las observaciones ni la migración `proveedores/0006`. |
| Las del item del catálogo (sección 8 y los borrados) | Los datos de un item llevan `cod_prod_prov`, que el modelo todavía no tiene. |
| Las de la lectura (CP-1485, CP-1491, CP-1492, CP-1579) | La lectura todavía pasa el código a mayúsculas, controla las letras y los números y rechaza los repetidos. |
| Las de la carga, la casilla, el alta y la modificación con el catálogo (CP-1495 a CP-1501, CP-1514, CP-1519, CP-1524, CP-1527) | La carga todavía quita las filas que no vienen y compara por el código del sistema. |
| La ventana del catálogo (CP-1537 a CP-1539) | Todavía muestra un solo código, ordenado por código. |
| El recorrido completo de un catálogo (CP-1630) | El catálogo de López se vincula por el nombre, que la carga todavía no hace. |

Las del gráfico pasan también con el código anterior: sus catálogos de ejemplo se vinculan antes por el nombre del inventario, y el código del archivo coincide con el del inventario.
