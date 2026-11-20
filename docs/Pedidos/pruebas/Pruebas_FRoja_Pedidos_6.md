# Pruebas — Fase roja 6 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos: confirmar el rechazo (CU-104; D-1022 a D-1026) |
| **Pruebas** | CP-1911 a CP-1921 (`apps/pedidos/tests/test_vistas_rechazo.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_5.md](Pruebas_FRoja_Pedidos_5.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 626 a 634, 20/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/pedidos/tests/test_vistas_rechazo.py`.

## 2. Resumen

**17 fallan.** Todas por lo que falta implementar: el rechazo de un pedido.

## 3. Detalle

| Pruebas | Cuántas | Por qué |
|---|---|---|
| CP-1911 a CP-1920 | 16 | No existen las direcciones `pedidos:confirmar_rechazo` y `pedidos:aplicar_rechazo`. |
| CP-1921 | 1 | El botón "Rechazar pedido" de la pantalla todavía no pide nada. |
