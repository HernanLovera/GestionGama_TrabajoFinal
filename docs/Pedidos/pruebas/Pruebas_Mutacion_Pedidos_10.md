# Pruebas — Mutación 10 — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Alcance** | Los puntos de contacto que las pruebas dejaron de simular (D-1043): `producto_en_pedido_pendiente` y `pedidos_pendientes_del_proveedor` (pedidos), `producto_en_consulta_pendiente` e `iniciar_reposicion_automatica` (proveedores) |
| **Pruebas** | Para cada mutante: las de la baja del proveedor (modelo y pantalla), las de la baja del producto con dependencias, de la reposición, de la ventana de la baja, del fraccionamiento, del umbral y de las tareas de inventario, las del registro de ventas y la reposición de la orden de pago, y las de los puntos de contacto de pedidos |
| **Ejecución anterior** | [Pruebas_Mutacion_Pedidos_9.md](Pruebas_Mutacion_Pedidos_9.md) |
| **Implementación** | [IMPL-183](../implementaciones/IMPL-183_pruebas_sin_simular_pedidos_ni_proveedores.md) |
| **Método** | 6 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia el funcionamiento real de un punto de contacto, se corren esas pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. Con los simuladores de antes, ninguno de estos cambios habría hecho fallar las pruebas de inventario, proveedores ni ventas. |

---

## 1. Resultado

**6 de 6 detectados.** S02 (contar también los pedidos ya finalizados) no lo detectaban las pruebas de la primera corrida; lo detecta CP-1850, de los puntos de contacto de pedidos, que se sumó a la corrida. Una primera ejecución se descartó: se corrieron dos a la vez por error sobre la misma copia y se pisaron; se volvió a correr una sola, con la copia verificada igual al proyecto.

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| S01 | producto_en_pedido_pendiente responde siempre que no | `apps/pedidos/servicios.py` | Detectado (CP-277, CP-279, CP-88) |
| S02 | producto_en_pedido_pendiente cuenta también los pedidos finalizados | `apps/pedidos/servicios.py` | Detectado (CP-1850), con las pruebas de los puntos de contacto de pedidos, agregadas a la corrida |
| S03 | pedidos_pendientes_del_proveedor no devuelve ninguno | `apps/pedidos/servicios.py` | Detectado (CP-1405, CP-1407, CP-1478) |
| S04 | producto_en_consulta_pendiente responde siempre que no | `apps/proveedores/servicios.py` | Detectado (CP-277, CP-89) |
| S05 | producto_en_consulta_pendiente responde siempre que sí | `apps/proveedores/servicios.py` | Detectado (CP-275, CP-276, CP-277, CP-278, CP-280, CP-90, CP-91, CP-92, CP-93) |
| S06 | iniciar_reposicion_automatica no hace nada | `apps/proveedores/servicios.py` | Detectado (CP-226, CP-232, CP-262, CP-525, CP-622, CP-716, CP-96) |
