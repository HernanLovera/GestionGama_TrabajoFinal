# Pruebas — Fase verde 20 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Módulo** | Gestión de proveedores: paso 11, los pendientes del proveedor y la ventana de la consulta (CU-37 y CU-41, D-985 a D-987) |
| **Pruebas** | CP-1814 a CP-1824 y los casos adaptados (CP-1445, CP-1446, CP-1581 paso 2 y CP-1582 pasos 2 a 4) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_26.md](Pruebas_FRoja_Proveedores_26.md) |
| **Implementación** | [IMPL-170](../implementaciones/IMPL-170_pendientes_y_ver_consulta.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (19/11/2026). Sin migración. Con ella se corrigieron en las pruebas CP-1818 y CP-1822 (el pedido sin sesión usaba el cliente que ya tenía la sesión del empleado; ahora usa uno nuevo, sin sesión), mostrado al autor en el diff. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2192 pasan, 5 omitidas) y `pytest apps/clientes apps/comun apps/pedidos apps/proveedores apps/roles apps/usuarios` (1331 pasan, 2 omitidas).

**3523 pasan, 0 fallan y 7 omitidas.** Pasan las 15 que fallaban en la fase roja; las omitidas son las de siempre. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Las pruebas nuevas y las adaptadas

| Archivo | Clase | Prueba | Resultado |
|---|---|---|---|
| `test_vistas_proveedores.py` | `TestLaPantalla` | `test_barra_y_columnas` (CP-1445) | PASÓ |
| `test_vistas_proveedores.py` | `TestLaPantalla` | `test_botones_de_cada_proveedor` (CP-1446) | PASÓ |
| `test_vistas_proveedores.py` | `TestLosPendientesDelProveedor` | `test_los_pendientes_del_proveedor` (CP-1814) | PASÓ |
| `test_vistas_proveedores.py` | `TestLosPendientesDelProveedor` | `test_con_pedidos_pendientes` (CP-1815) | PASÓ |
| `test_vistas_proveedores.py` | `TestLosPendientesDelProveedor` | `test_sin_nada_pendiente` (CP-1816) | PASÓ |
| `test_vistas_proveedores.py` | `TestLosPendientesDelProveedor` | `test_la_ventana_cierra_las_vencidas` (CP-1817) | PASÓ |
| `test_vistas_proveedores.py` | `TestLosPendientesDelProveedor` | `test_lo_que_no_se_puede_ver` (CP-1818) | PASÓ |
| `test_vistas_proveedores.py` | `TestElRecorridoDeLosPendientes` | `test_recorrido_completo_de_los_pendientes_de_un_proveedor` (CP-1823) | PASÓ |
| `test_vistas_consultas.py` | `TestLaPantalla` | `test_la_barra_y_las_columnas` (CP-1581) | PASÓ |
| `test_vistas_consultas.py` | `TestLaLista` | `test_los_datos_de_cada_fila` (CP-1582) | PASÓ |
| `test_vistas_consultas.py` | `TestLaVentanaDeLaConsulta` | `test_la_consulta_manual` (CP-1819) | PASÓ |
| `test_vistas_consultas.py` | `TestLaVentanaDeLaConsulta` | `test_la_consulta_automatica` (CP-1820) | PASÓ |
| `test_vistas_consultas.py` | `TestLaVentanaDeLaConsulta` | `test_la_ventana_cierra_las_vencidas` (CP-1821) | PASÓ |
| `test_vistas_consultas.py` | `TestLaVentanaDeLaConsulta` | `test_lo_que_no_se_puede_ver` (CP-1822) | PASÓ |
| `test_vistas_consultas.py` | `TestElRecorridoDeLaConsulta` | `test_recorrido_completo_de_la_consulta_de_una_consulta_de_disponibilidad` (CP-1824) | PASÓ |
