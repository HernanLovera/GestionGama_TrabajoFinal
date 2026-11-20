# Pruebas — Fase roja 28 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de proveedores: paso 10a, la consulta automática (CU-35) y el tope de la cantidad de reposición (D-1036 a D-1039) |
| **Pruebas** | CP-1942 a CP-1947 (`apps/proveedores/tests/test_models.py`, sección 25); en inventario, CP-85, CP-110 y CP-1308 (`test_models.py`), CP-232 (`test_vistas_umbral.py`), CP-1304 (`test_vistas_alta_producto.py`) y CP-1305 (`test_vistas_modificar_producto.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_27.md](Pruebas_FRoja_Proveedores_27.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 610 a 617, 668 a 674, 20/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/proveedores/tests/test_models.py apps/inventario/tests/test_models.py apps/inventario/tests/test_vistas_umbral.py apps/inventario/tests/test_vistas_alta_producto.py apps/inventario/tests/test_vistas_modificar_producto.py`.

## 2. Resumen

**17 fallan y 585 pasan.** Las que fallan, todas por lo que falta implementar; ninguna prueba nueva pasa sin la implementación.

## 3. Detalle

| Pruebas | Cuántas | Por qué |
|---|---|---|
| CP-1942 a CP-1946 | 10 | `Consulta` no tiene `consulta_automatica`; el punto de contacto todavía lanza &quot;Módulo de proveedores no implementado (DEP-05).&quot;. |
| CP-1947 | 1 | El &quot;Sí&quot; de la ventana del umbral no registra ninguna consulta (el punto de contacto falla y la ventana lo deja en el registro): no sale ningún correo. |
| CP-110, CP-232 | 2 | Bajar del umbral (fraccionar o el &quot;Sí&quot; del umbral) no registra la consulta automática, por lo mismo. |
| CP-85 (paso 5), CP-1304 (paso 5), CP-1305 (paso 2), CP-1308 | 4 | La cantidad de reposición todavía acepta hasta 2.147.483.647: 100.001 se guarda, y el mensaje del tope es el anterior. |
