# Pruebas — Mutación 7 — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Alcance** | Los pedidos en los pendientes del proveedor (D-1027 a D-1029): el punto de contacto `pedidos_pendientes_del_proveedor`, la baja del proveedor que lo usa y la tabla de la ventana |
| **Pruebas** | Para cada mutante: `TestLosPuntosDeContacto` (`apps/pedidos/tests/test_models.py`); `TestBajaDeProveedor` y `TestLaBajaConUnPedidoReal` (`apps/proveedores/tests/test_models.py`); `TestBajaDeProveedor` (`apps/proveedores/tests/test_vistas_abm.py`); `TestLosPendientesDelProveedor` y `TestElRecorridoDeLosPendientes` (`apps/proveedores/tests/test_vistas_proveedores.py`) |
| **Ejecución anterior** | [Pruebas_Mutacion_Pedidos_6.md](Pruebas_Mutacion_Pedidos_6.md) |
| **Implementación** | [IMPL-179](../implementaciones/IMPL-179_pedidos_en_los_pendientes.md) |
| **Método** | 11 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren esas pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**11 de 11 detectados.**

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| S01 | también los pedidos ya finalizados | `servicios.py` | Detectado (CP-1815, CP-1851, CP-1852) |
| S02 | los pedidos de todos los proveedores | `servicios.py` | Detectado (CP-1815, CP-1851, CP-1852) |
| S03 | otro orden: del más nuevo al más viejo | `servicios.py` | Detectado (CP-1407, CP-1815, CP-1851) |
| M01 | la baja no informa los pedidos | `models.py` | Detectado (CP-1404, CP-1405, CP-1407, CP-1478, CP-1852) |
| T01 | la fecha sin la hora | `_modal_pendientes_proveedor.html` | Detectado (CP-1815, CP-1823, CP-1922) |
| T02 | sin la columna del estado | `_modal_pendientes_proveedor.html` | Detectado (CP-1815, CP-1823, CP-1922) |
| T03 | otro rótulo de la fecha | `_modal_pendientes_proveedor.html` | Detectado (CP-1815) |
| T04 | Ver abre la consulta y no el pedido | `_modal_pendientes_proveedor.html` | Detectado (CP-1815, CP-1823, CP-1922) |
| T05 | Ver sin destino en la ventana | `_modal_pendientes_proveedor.html` | Detectado (CP-1815) |
| T06 | sin el aviso de que no hay pedidos | `_modal_pendientes_proveedor.html` | Detectado (CP-1814, CP-1816) |
| T07 | el código sin mostrar | `_modal_pendientes_proveedor.html` | Detectado (CP-1815, CP-1823, CP-1922) |
