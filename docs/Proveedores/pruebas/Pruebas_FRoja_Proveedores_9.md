# Pruebas — Fase roja 9 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: el nombre del item del catálogo, de hasta 100 caracteres (D-846) |
| **Pruebas** | `apps/proveedores/tests/test_tablas.py` (CP-1432) y `apps/proveedores/tests/test_catalogo.py` (CP-1491) |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_4.md](Pruebas_Mutacion_Proveedores_4.md) |
| **Cambios en el proyecto** | Solo las pruebas y sus documentos, aprobados por el autor (14/11/2026): CP-1432 rechaza 101 caracteres y acepta 100 (antes, 51 y 50); CP-1491 lleva en la fila 5 un nombre de 101 y espera &quot;Fila 5: el nombre no puede superar los 100 caracteres.&quot;. |

---

## 1. Ejecución

En el proyecto: `pytest apps/proveedores/tests/test_tablas.py apps/proveedores/tests/test_catalogo.py -k "test_item_datos_obligatorios_y_largos or test_item_largos_maximos_y_sin_nombre or test_los_problemas_de_cada_fila"`.

## 2. Resumen

| Dato | Valor |
|---|---|
| Ejecuciones | **7** (2 CP) |
| Fallaron | **2** |
| Pasaron | **5** |

**Las 2 que fallan** lo hacen por la regla que falta: el modelo todavía limita el nombre a 50 caracteres (CP-1432 pasos 8 y 9: &quot;Asegúrese de que este valor tenga como máximo 50 caracteres (tiene 100).&quot;) y la lectura del archivo todavía informa el límite de 50 (CP-1491).

**Las 5 que pasan, y por qué está bien:** son CP-1432 pasos 2 a 6 (los datos obligatorios y los largos de más). Un nombre de 101 caracteres se rechaza con el límite de 50 y con el de 100: la prueba verifica el rechazo, que no cambia.

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1432 | `TestCatalogoDePrecios::test_item_datos_obligatorios_y_largos` (5 ejecuciones) | PASÓ | — |
| CP-1432 | `TestCatalogoDePrecios::test_item_largos_maximos_y_sin_nombre` | FALLÓ | `ValidationError`: el nombre de 100 caracteres supera el máximo de 50 |
| CP-1491 | `TestLecturaDelCatalogo::test_los_problemas_de_cada_fila` | FALLÓ | `AssertionError`: Fila 5: el nombre no puede superar los 50 caracteres. (se espera 100) |

**Próximo paso:** la implementación y la fase verde, con la migración `proveedores.0002`.
