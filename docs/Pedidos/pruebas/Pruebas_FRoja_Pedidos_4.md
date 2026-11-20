# Pruebas — Fase roja 4 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos: paso 4, consultar un pedido (CU-105; D-1016 y D-1017) |
| **Pruebas** | CP-1893 a CP-1901 (`apps/pedidos/tests/test_vistas_ver_pedido.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_3.md](Pruebas_FRoja_Pedidos_3.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 593 a 600, 20/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/pedidos`.

## 2. Resumen

**12 fallan y 150 pasan.** Las que pasan son las de los pasos 1 a 3; las que fallan, todas por lo que falta implementar: la ventana del pedido.

## 3. Detalle

| Pruebas | Cuántas | Por qué |
|---|---|---|
| `test_vistas_ver_pedido.py`: CP-1893 a CP-1900 | 11 | No existe la dirección `pedidos:ver_pedido`. |
| `test_vistas_ver_pedido.py`: CP-1901 | 1 | El botón "Ver" de la pantalla todavía no pide nada. |
