# Pruebas — Mutación 11 — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Alcance** | El admin de los pedidos y la limpieza del inventario (D-1044, D-1045) |
| **Pruebas** | Para cada mutante: `apps/pedidos/tests/test_admin.py` y `TestLimpiarElInventario` (`apps/proveedores/tests/test_comandos.py`) |
| **Ejecución anterior** | [Pruebas_Mutacion_Pedidos_10.md](Pruebas_Mutacion_Pedidos_10.md) |
| **Implementación** | [IMPL-184](../implementaciones/IMPL-184_admin_de_pedidos.md) |
| **Método** | 11 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren esas pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**11 de 11 detectados.** La primera corrida dejó A05 sobreviviente (sin el filtro de los automáticos, porque la prueba pedía el filtro por la dirección, que Django aplica aunque no esté en el costado); con la respuesta 692 del autor, CP-1956 paso 3 verifica también el costado y se volvió a correr: detectado.

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| A01 | se pueden agregar pedidos | `admin.py` | Detectado (CP-1955) |
| A02 | se pueden modificar pedidos | `admin.py` | Detectado (CP-1955, CP-1957) |
| A03 | se pueden borrar pedidos | `admin.py` | Detectado (CP-1955, CP-1956) |
| A04 | la búsqueda sin el proveedor | `admin.py` | Detectado (CP-1956) |
| A05 | sin el filtro de los automáticos | `admin.py` | Detectado (CP-1956), con CP-1956 paso 3, agregado después de la primera corrida (respuesta 692) |
| A06 | del más viejo al más nuevo | `admin.py` | Detectado (CP-1956) |
| A07 | los productos sin el precio total | `admin.py` | Detectado (CP-1957) |
| A08 | el detalle sin los productos | `admin.py` | Detectado (CP-1955, CP-1957) |
| A09 | la lista sin el usuario | `admin.py` | Detectado (CP-1956) |
| L01 | la limpieza no borra los pedidos | `poblar_inventario.py` | Detectado (CP-1958) |
| L02 | el resumen sin los pedidos | `poblar_inventario.py` | Detectado (CP-1958) |
