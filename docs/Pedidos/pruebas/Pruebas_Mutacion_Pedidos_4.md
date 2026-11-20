# Pruebas — Mutación 4 — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Alcance** | Paso 4, consultar un pedido (D-1016 y D-1017): la vista `ver_pedido`, la ventana y el botón "Ver" de la tabla |
| **Pruebas** | Para cada mutante: `apps/pedidos/tests/test_vistas_ver_pedido.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Pedidos_3.md](Pruebas_Mutacion_Pedidos_3.md) |
| **Implementación** | [IMPL-176](../implementaciones/IMPL-176_consultar_pedido.md) |
| **Método** | 18 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren esas pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**18 de 18 detectados.** Ninguno sobrevive.

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| V01 | la ventana sin controlar el permiso | `pedidos.py` | Detectado (CP-1900) |
| V02 | la ventana con el permiso de realizar pedidos | `pedidos.py` | Detectado (CP-1899, CP-1900) |
| V03 | los productos por nombre | `pedidos.py` | Detectado (CP-1893, CP-1897, CP-1901) |
| V04 | el total sin el primer producto | `pedidos.py` | Detectado (CP-1893, CP-1901) |
| V05 | sin el aviso del pedido que no existe | `pedidos.py` | Detectado (CP-1900) |
| T01 | el automático muestra un usuario | `_modal_pedido.html` | Detectado (CP-1896) |
| T02 | sin la fecha de la llegada | `_modal_pedido.html` | Detectado (CP-1894) |
| T03 | la aclaración siempre | `_modal_pedido.html` | Detectado (CP-1895) |
| T04 | la razón muestra la aclaración | `_modal_pedido.html` | Detectado (CP-1895) |
| T05 | sin el botón Cerrar | `_modal_pedido.html` | Detectado (CP-1898, CP-1901) |
| T06 | el precio total sin formato | `_modal_pedido.html` | Detectado (CP-1893, CP-1897, CP-1901) |
| T07 | otra cantidad | `_modal_pedido.html` | Detectado (CP-1893, CP-1897, CP-1901) |
| T08 | Ver pide la pantalla y no el pedido | `_tabla_pedidos.html` | Detectado (CP-1899, CP-1901) |
| T09 | Ver no abre la ventana en su contenedor | `_tabla_pedidos.html` | Detectado (CP-1899) |
| T10 | la hora de la creación sin los minutos | `_modal_pedido.html` | Detectado (CP-1893, CP-1896) |
| T11 | sin el proveedor | `_modal_pedido.html` | Detectado (CP-1893) |
| T12 | el rechazado dice recibido | `_modal_pedido.html` | Detectado (CP-1895) |
| T13 | el total del pedido sin formato | `_modal_pedido.html` | Detectado (CP-1893, CP-1901) |
