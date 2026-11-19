# Pruebas — Mutación 19 — Proveedores

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Alcance** | Paso 11, los pendientes del proveedor y la ventana de la consulta (D-985 a D-987): las dos vistas, las dos ventanas y los rótulos y botones de las dos tablas |
| **Pruebas** | Para cada mutante: `test_vistas_proveedores.py` y `test_vistas_consultas.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_18.md](Pruebas_Mutacion_Proveedores_18.md) |
| **Implementación** | [IMPL-170](../implementaciones/IMPL-170_pendientes_y_ver_consulta.md) |
| **Método** | 28 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren esas pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**28 de 28 detectados.** Ninguno sobrevive.

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| P01 | los pendientes no controlan el permiso | `views/proveedores.py` | Detectado (CP-1818) |
| P02 | los pendientes no cierran las vencidas | `views/proveedores.py` | Detectado (CP-1817) |
| P03 | un proveedor dado de baja no existe | `views/proveedores.py` | Detectado (CP-1816) |
| P04 | todas las consultas del proveedor, también las finalizadas | `views/proveedores.py` | Detectado (CP-1814) |
| P05 | la respuesta de cualquier proveedor de la consulta | `views/proveedores.py` | Detectado (CP-1814, CP-1817, CP-1823) |
| P06 | no pide los pedidos pendientes | `views/proveedores.py` | Detectado (CP-1815) |
| P07 | el estado siempre Pendiente | `_modal_pendientes_proveedor.html` | Detectado (CP-1814, CP-1817) |
| P08 | el que no recibió el correo figura sin responder | `_modal_pendientes_proveedor.html` | Detectado (CP-1814) |
| P09 | la fecha de la respuesta es la de la consulta | `_modal_pendientes_proveedor.html` | Detectado (CP-1814, CP-1817, CP-1823) |
| P10 | Ver abre el análisis y no la consulta | `_modal_pendientes_proveedor.html` | Detectado (CP-1814, CP-1823) |
| P11 | sin el aviso de que no hay consultas pendientes | `_modal_pendientes_proveedor.html` | Detectado (CP-1815, CP-1816) |
| P12 | sin el aviso de que no hay pedidos pendientes | `_modal_pendientes_proveedor.html` | Detectado (CP-1814, CP-1816, CP-1823) |
| P13 | sin los pedidos pendientes | `_modal_pendientes_proveedor.html` | Detectado (CP-1815) |
| P14 | sin el botón Cerrar | `_modal_pendientes_proveedor.html` | Detectado (CP-1814) |
| C01 | la consulta no controla el permiso | `views/consultas.py` | Detectado (CP-1822) |
| C02 | la consulta no cierra las vencidas | `views/consultas.py` | Detectado (CP-1821) |
| C03 | los proveedores sin ordenar por nombre | `views/consultas.py` | Detectado (CP-1819) |
| C04 | los productos sin ordenar por nombre | `views/consultas.py` | Detectado (CP-1819, CP-1824) |
| C05 | la automática dice quién la hizo | `_modal_consulta.html` | Detectado (CP-1820) |
| C06 | la automática muestra el mensaje | `_modal_consulta.html` | Detectado (CP-1820) |
| C07 | el vencimiento es la creación | `_modal_consulta.html` | Detectado (CP-1819, CP-1820) |
| C08 | el que no recibió el correo figura sin responder | `_modal_consulta.html` | Detectado (CP-1819) |
| C09 | un botón más (el análisis) | `_modal_consulta.html` | Detectado (CP-1819, CP-1821) |
| C10 | sin la cantidad | `_modal_consulta.html` | Detectado (CP-1819, CP-1820, CP-1824) |
| T01 | el rótulo viejo de la columna de proveedores | `_tabla_proveedores.html` | Detectado (CP-1445) |
| T02 | Ver pendientes no abre la ventana | `_tabla_proveedores.html` | Detectado (CP-1446, CP-1823) |
| T03 | el rótulo viejo de la columna de consultas | `_tabla_consultas.html` | Detectado (CP-1581) |
| T04 | Ver consulta no abre la ventana | `_tabla_consultas.html` | Detectado (CP-1582, CP-1824) |
