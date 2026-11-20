# Pruebas — Fase roja 1 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Módulo** | Gestión de pedidos: paso 1, el modelo (D-992 a D-999); en inventario, aumentar el stock de un empaquetado (D-1000) |
| **Pruebas** | CP-1834 a CP-1851 (`apps/pedidos/tests/test_models.py`); CP-106, CP-1853 y CP-1854 (`apps/inventario/tests/test_models.py`); CP-1852 (`apps/proveedores/tests/test_models.py`) |
| **Ejecución anterior** | — (es la primera del módulo) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 520 a 541, 19/11/2026). Se borró `apps/pedidos/tests.py`, vacío (respuesta 537). |

---

## 1. Ejecución

En el proyecto: `pytest apps/pedidos` y `pytest apps/inventario/tests/test_models.py apps/proveedores/tests/test_models.py`.

## 2. Resumen

- **`apps/pedidos/tests` no carga:** el `conftest.py` no puede importar `Pedido` ni `ItemPedido`, que todavía no existen. Las 18 pruebas de CP-1834 a CP-1851 no llegan a correr.
- **En inventario y proveedores, 5 fallan y 431 pasan (2 omitidas).** Fallan las nuevas, todas por lo que falta implementar; las que pasan son las demás de los dos archivos.

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| `apps/pedidos/tests` (CP-1834 a CP-1851) | error al cargar | No existen `Pedido` ni `ItemPedido` en `apps/pedidos/models.py`. |
| `test_models.py::TestIntegracionConOtrosModulos::test_baja_con_pedido_pendiente` (inventario, CP-106) | falla | No existen `Pedido` ni `ItemPedido`. |
| `test_models.py::TestAumentarElStock::test_aumentar_el_stock_de_un_empaquetado` (inventario, CP-1853) | falla | `ProductoEmpaquetado` no tiene `aumentar_stock`. |
| `test_models.py::TestAumentarElStock::test_una_cantidad_que_no_es_mayor_a_cero[0]` (inventario, CP-1854) | falla | `ProductoEmpaquetado` no tiene `aumentar_stock`. |
| `test_models.py::TestAumentarElStock::test_una_cantidad_que_no_es_mayor_a_cero[-3]` (inventario, CP-1854) | falla | `ProductoEmpaquetado` no tiene `aumentar_stock`. |
| `test_models.py::TestLaBajaConUnPedidoReal::test_la_baja_del_proveedor_con_un_pedido_pendiente_real` (proveedores, CP-1852) | falla | No existen `Pedido` ni `ItemPedido`. |
