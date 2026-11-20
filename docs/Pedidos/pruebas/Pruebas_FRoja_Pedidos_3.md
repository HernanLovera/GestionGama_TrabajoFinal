# Pruebas — Fase roja 3 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos: paso 3, crear un pedido a mano (CU-101; D-1008 a D-1015) |
| **Pruebas** | CP-1871 a CP-1874 (`apps/pedidos/tests/test_models.py`, sección 7); CP-1875 a CP-1891 (`apps/pedidos/tests/test_vistas_crear_pedido.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_2.md](Pruebas_FRoja_Pedidos_2.md) |
| **Cambios en el proyecto** | Solo las pruebas, la fixture de los catálogos (`conftest.py`) y los documentos de pruebas, aprobados por el autor (respuestas 563 a 580, 19 y 20/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/pedidos`.

La primera ejecución dio además 8 errores en CP-1873: el parámetro `productos` de la prueba tenía el mismo nombre que la fixture de los productos y la reemplazaba. Se le cambió el nombre (`pedidos_filas`), sin cambiar lo que verifica, y se volvió a ejecutar.

## 2. Resumen

**75 fallan y 69 pasan.** Las que pasan son las de los pasos 1 y 2; las que fallan, todas por lo que falta implementar: realizar un pedido en el modelo y las ventanas de la creación.

## 3. Detalle

| Pruebas | Cuántas | Por qué |
|---|---|---|
| `test_models.py`: CP-1871 a CP-1874 | 11 | `Pedido` no tiene `realizar`. |
| `test_vistas_crear_pedido.py`: CP-1875 a CP-1891 | 64 | No existen las direcciones de las ventanas (`pedidos:nuevo_pedido`, `productos_pedido`, `buscar_producto_pedido`, `agregar_producto_pedido`, `confirmar_pedido`, `volver_pedido`, `cancelar_pedido` y `aplicar_pedido`); CP-1876, además, porque el botón "Crear pedido" todavía no pide nada. |
