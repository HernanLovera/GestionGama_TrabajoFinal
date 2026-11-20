# Pruebas — Fase verde 1 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Módulo** | Gestión de pedidos: paso 1, el modelo (D-992 a D-999); en inventario, aumentar el stock de un empaquetado (D-1000) |
| **Pruebas** | CP-1834 a CP-1851; CP-106, CP-1853 y CP-1854 (inventario); CP-1852 (proveedores) |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_1.md](Pruebas_FRoja_Pedidos_1.md) |
| **Implementación** | [IMPL-172](../implementaciones/IMPL-172_modelo_de_pedidos.md) |
| **Cambios en el proyecto** | La implementación y la migración `pedidos/0001_modelo_de_pedidos`, aplicada en desarrollo con respaldo (`respaldos/gamagestion_antes_pedidos_20261119.dump`), aprobadas por el autor (19/11/2026). |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2196 pasan, 4 omitidas) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1380 pasan, 2 omitidas).

**3576 pasan, 0 fallan y 6 omitidas.** Pasan las nuevas que no cargaban o fallaban en la fase roja. Las omitidas bajan de 7 a 6: CP-106 dejó de estar omitido (respuesta 539). Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Las pruebas nuevas

| Archivo | Clase | Pruebas | Casos | Resultado |
|---|---|---|---|---|
| `apps/pedidos/tests/test_models.py` | `TestElPedido` | 22 (con sus variantes) | CP-1834 a CP-1839 | PASARON |
| `apps/pedidos/tests/test_models.py` | `TestLosProductosDelPedido` | 4 | CP-1840 a CP-1842 | PASARON |
| `apps/pedidos/tests/test_models.py` | `TestRecibir` | 4 | CP-1843 a CP-1845 | PASARON |
| `apps/pedidos/tests/test_models.py` | `TestRechazar` | 6 | CP-1846 a CP-1848 | PASARON |
| `apps/pedidos/tests/test_models.py` | `TestRecibirYRechazarALaVez` | 1 | CP-1849 | PASÓ |
| `apps/pedidos/tests/test_models.py` | `TestLosPuntosDeContacto` | 2 | CP-1850, CP-1851 | PASARON |
| `apps/inventario/tests/test_models.py` | `TestIntegracionConOtrosModulos` | `test_baja_con_pedido_pendiente` | CP-106 | PASÓ |
| `apps/inventario/tests/test_models.py` | `TestAumentarElStock` | 3 | CP-1853, CP-1854 | PASARON |
| `apps/proveedores/tests/test_models.py` | `TestLaBajaConUnPedidoReal` | 1 | CP-1852 | PASÓ |
