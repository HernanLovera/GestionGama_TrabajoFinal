# Pruebas — Fase roja 8 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos: realizar un pedido desde una consulta (CU-34 secuencia alternativa 3; D-1030 a D-1035) |
| **Pruebas** | CP-1923 a CP-1929 (`apps/pedidos/tests/test_models.py`, sección 8); CP-1930 a CP-1941 (`apps/pedidos/tests/test_vistas_pedido_desde_consulta.py`); la fixture `consultas` en `apps/pedidos/tests/conftest.py` |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_7.md](Pruebas_FRoja_Pedidos_7.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 601 a 660, 20/11/2026). D-1035 se corrigió antes de la fase roja, con la aprobación del autor: CP-1930 y CP-1940 van en `test_vistas_pedido_desde_consulta.py` (las fixtures de `test_vistas_consultas.py` tienen los mismos nombres que las de pedidos). |

---

## 1. Ejecución

En el proyecto: `pytest apps/pedidos/tests`.

## 2. Resumen

**40 fallan y 192 pasan.** Las que fallan, todas por lo que falta implementar; las de los pasos anteriores pasan.

En la primera corrida fallaron 39: CP-1929 pasaba sin implementación, porque esperaba cualquier excepción y atrapaba la de que la operación no existe. Con la autorización del autor (respuesta 661), espera la falla del servidor de correo (`SMTPException`); en la segunda corrida, falla.

## 3. Detalle

| Pruebas | Cuántas | Por qué |
|---|---|---|
| CP-1923 a CP-1929 | 10 | `Pedido` no tiene `realizar_desde_consulta`. |
| CP-1931 a CP-1939 y CP-1941 | 28 | No existen las direcciones `pedidos:pedido_desde_consulta`, `buscar_producto_pedido_consulta`, `agregar_producto_pedido_consulta`, `confirmar_pedido_consulta`, `volver_pedido_consulta`, `cancelar_pedido_consulta` y `aplicar_pedido_consulta` (CP-1941, además, porque el análisis no tiene el botón). |
| CP-1930 | 1 | El análisis no tiene el botón &quot;Realizar pedido&quot;. |
| CP-1940 | 1 | `Pedido` no tiene `realizar_desde_consulta` (con qué se arman sus datos). |
