# Pruebas — Fase roja 15 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Módulo** | Gestión de proveedores: el nombre del item del catálogo, de hasta 300 caracteres (D-869) |
| **Pruebas** | `apps/proveedores/tests/test_tablas.py` (CP-1432) y `apps/proveedores/tests/test_catalogo.py` (CP-1491 y CP-1494) |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_8.md](Pruebas_Mutacion_Proveedores_8.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documento, aprobados por el autor (15/11/2026): CP-1432 rechaza 301 caracteres y acepta 300 (antes, 101 y 100); CP-1491 lleva en la fila 5 un nombre de 301 y espera &quot;Fila 5: el nombre no puede superar los 300 caracteres.&quot;; CP-1494 paso 2 lee y guarda un nombre de 300 (antes, 100). |

---

## 1. Ejecución

En el proyecto: `pytest apps/proveedores/tests/test_tablas.py apps/proveedores/tests/test_catalogo.py -k "test_item_datos_obligatorios_y_largos or test_item_largos_maximos_y_sin_nombre or test_los_problemas_de_cada_fila or test_un_nombre_de_trescientos_caracteres"`.

## 2. Resumen

| Dato | Valor |
|---|---|
| Ejecuciones | **8** (3 CP) |
| Fallaron | **3** |
| Pasaron | **5** |

**Las 3 que fallan** lo hacen por la regla que falta: el modelo todavía limita el nombre a 100 caracteres (CP-1432 pasos 8 y 9), la lectura del archivo todavía informa el límite de 100 (CP-1491) y rechaza el nombre de 300 (CP-1494 paso 2).

**Las 5 que pasan, y por qué está bien:** son CP-1432 pasos 2 a 6 (los datos obligatorios y los largos de más). Un nombre de 301 caracteres se rechaza con el límite de 100 y con el de 300.

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado |
|---|---|---|
| CP-1432 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos` (5 ejecuciones) | PASÓ |
| CP-1432 | `TestCatalogoDePrecios::test_item_largos_maximos_y_sin_nombre` | FALLÓ |
| CP-1491 | `TestLecturaDelCatalogo::test_los_problemas_de_cada_fila` | FALLÓ |
| CP-1494 | `TestProcesamientoDelCatalogo::test_un_nombre_de_trescientos_caracteres` | FALLÓ |

**Próximo paso:** la implementación y la fase verde, con la migración `proveedores.0003`.
