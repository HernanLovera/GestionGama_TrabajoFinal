# Pruebas — Fase roja 5 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos: confirmar la llegada (CU-103; D-1018 a D-1021) |
| **Pruebas** | CP-1902 a CP-1910 (`apps/pedidos/tests/test_vistas_llegada.py`); CP-112 (`apps/inventario/tests/test_models.py`, sin la omisión) |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_4.md](Pruebas_FRoja_Pedidos_4.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 618 a 624, 20/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/pedidos/tests/test_vistas_llegada.py apps/inventario/tests/test_models.py::TestIntegracionConOtrosModulos`.

## 2. Resumen

**13 fallan, 9 pasan y 1 omitida.** Las que pasan y la omitida son las demás pruebas de integración de inventario; las que fallan, todas por lo que falta implementar: la confirmación de la llegada.

## 3. Detalle

| Pruebas | Cuántas | Por qué |
|---|---|---|
| `test_vistas_llegada.py`: CP-1902 a CP-1909 | 11 | No existen las direcciones `pedidos:confirmar_llegada` y `pedidos:aplicar_llegada`. |
| `test_vistas_llegada.py`: CP-1910 | 1 | El botón "Confirmar llegada" de la pantalla todavía no pide nada. |
| `inventario/test_models.py`: CP-112 | 1 | No existe la dirección `pedidos:aplicar_llegada`. |
