# Pruebas — Mutación 8 — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Alcance** | Realizar un pedido desde una consulta (D-1030 a D-1035): la operación y su correo, los formularios, las vistas, las plantillas de la ventana y el botón y la línea del pedido en las ventanas de proveedores |
| **Pruebas** | Para cada mutante: `TestRealizarDesdeUnaConsulta` (`apps/pedidos/tests/test_models.py`), `apps/pedidos/tests/test_vistas_pedido_desde_consulta.py` y `apps/pedidos/tests/test_vistas_crear_pedido.py` (por el cambio en `ProductosPedidoForm`) |
| **Ejecución anterior** | [Pruebas_Mutacion_Pedidos_7.md](Pruebas_Mutacion_Pedidos_7.md) |
| **Implementación** | [IMPL-180](../implementaciones/IMPL-180_pedido_desde_una_consulta.md) |
| **Método** | 44 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren esas pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**44 de 44 detectados.** La primera corrida dejó dos sobrevivientes: F02 (la ventana de la consulta exigía agregar un producto: ninguna prueba aceptaba sin agregados) y T06 (la sugerencia agregaba con la dirección del paso 3: no se verificaba su dirección). Con las respuestas 666 y 667 del autor se agregaron CP-1934 paso 3 y la verificación en CP-1932 paso 1, y se volvieron a correr: detectados.

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| M01 | sin controlar el estado de la consulta | `models.py` | Detectado (CP-1927) |
| M02 | también los productos no disponibles | `models.py` | Detectado (CP-1923, CP-1924, CP-1925, CP-1927, CP-1928, CP-1929, CP-1935, CP-1937, CP-1938, CP-1940, CP-1941) |
| M03 | sin controlar la oferta | `models.py` | Detectado (CP-1928) |
| M04 | un agregado de otro catálogo | `models.py` | Detectado (CP-1926) |
| M05 | sin comparar el precio mostrado | `models.py` | Detectado (CP-1926) |
| M06 | un agregado de un producto de la consulta | `models.py` | Detectado (CP-1926) |
| M07 | el pedido sin la consulta | `models.py` | Detectado (CP-1923, CP-1935, CP-1940) |
| M08 | el precio del catálogo en vez del respondido | `models.py` | Detectado (CP-1923, CP-1924, CP-1925, CP-1941) |
| M09 | la consulta no queda finalizada | `models.py` | Detectado (CP-1923, CP-1927, CP-1935, CP-1937, CP-1940, CP-1941) |
| M10 | el correo con el código del inventario | `models.py` | Detectado (CP-1924) |
| M11 | el correo con el nombre del inventario aunque esté en el catálogo | `models.py` | Detectado (CP-1923, CP-1924, CP-1925) |
| M12 | el correo sin la línea de la consulta | `models.py` | Detectado (CP-1923, CP-1941) |
| M13 | la fila del catálogo de cualquier proveedor | `models.py` | Detectado (CP-1923, CP-1924, CP-1925) |
| F01 | el paso 3 sin exigir un producto | `forms.py` | Detectado (CP-1883) |
| F02 | la consulta exige un producto agregado | `forms.py` | Detectado (CP-1934), con CP-1934 paso 3, agregado después de la primera corrida (respuesta 666) |
| F03 | el proveedor de la pantalla | `forms.py` | Detectado (CP-1931, CP-1932, CP-1933, CP-1934, CP-1935, CP-1936, CP-1937, CP-1938, CP-1939, CP-1941) |
| F04 | el formulario no controla el estado | `forms.py` | Detectado (CP-1937, CP-1939) |
| F05 | el formulario no controla la oferta | `forms.py` | Detectado (CP-1939) |
| F06 | no quita el agregado que vino de la consulta | `forms.py` | Detectado (CP-1932) |
| F07 | también los no disponibles en la ventana | `forms.py` | Detectado (CP-1931, CP-1932, CP-1933, CP-1934, CP-1935, CP-1936, CP-1937, CP-1939, CP-1941) |
| V01 | la ventana sin controlar el permiso | `desde_consulta.py` | Detectado (CP-1939) |
| V02 | otro mensaje de una respuesta que no existe | `desde_consulta.py` | Detectado (CP-1939) |
| V03 | el anuncio sin la consulta | `desde_consulta.py` | Detectado (CP-1935, CP-1938) |
| V04 | el correo que falla no recarga la pantalla | `desde_consulta.py` | Detectado (CP-1938) |
| V05 | al terminar, no va a la pantalla de pedidos | `desde_consulta.py` | Detectado (CP-1935, CP-1941) |
| V06 | confirmar sin los productos de la consulta | `desde_consulta.py` | Detectado (CP-1934) |
| V07 | la búsqueda en el catálogo de la pantalla | `desde_consulta.py` | Detectado (CP-1932, CP-1941) |
| V08 | la falla del correo sin anunciar | `desde_consulta.py` | Detectado (CP-1938) |
| V09 | agregar sin controlar el permiso | `desde_consulta.py` | Detectado (CP-1939) |
| V10 | aplicar sin controlar el permiso | `desde_consulta.py` | Detectado (CP-1939) |
| V11 | el botón sin controlar el permiso | `consultas.py` | Detectado (CP-1930) |
| V12 | el botón también en una finalizada | `consultas.py` | Detectado (CP-1930, CP-1940) |
| T01 | la ventana sin el subtítulo de la consulta | `_modal_productos_pedido_consulta.html` | Detectado (CP-1931) |
| T02 | la cantidad de la consulta editable | `_lista_productos_pedido_consulta.html` | Detectado (CP-1931, CP-1932, CP-1933, CP-1934, CP-1936, CP-1937, CP-1941) |
| T03 | las filas de la consulta con el botón de quitar | `_lista_productos_pedido_consulta.html` | Detectado (CP-1931, CP-1932, CP-1933, CP-1934, CP-1936, CP-1937, CP-1941) |
| T04 | el contador sin los de la consulta | `_lista_productos_pedido_consulta.html` | Detectado (CP-1931, CP-1932, CP-1941) |
| T05 | el precio de la consulta: el total | `_lista_productos_pedido_consulta.html` | Detectado (CP-1931, CP-1932, CP-1933, CP-1934, CP-1936, CP-1937, CP-1941) |
| T06 | la sugerencia agrega en el paso 3 | `_sugerencias_pedido_consulta.html` | Detectado (CP-1932), con CP-1932 paso 1, agregado después de la primera corrida (respuesta 667) |
| T07 | Cancelar de la confirmación no vuelve | `_modal_confirmar_pedido_consulta.html` | Detectado (CP-1934) |
| T08 | Cancelar de la pregunta no vuelve | `_modal_cancelar_pedido_consulta.html` | Detectado (CP-1936) |
| T09 | el botón despliega el detalle | `_modal_respuestas_consulta.html` | Detectado (CP-1930) |
| T10 | el análisis sin el pedido | `_modal_respuestas_consulta.html` | Detectado (CP-1940) |
| T11 | Ver consulta sin el pedido | `_modal_consulta.html` | Detectado (CP-1940) |
| T12 | la X cierra sin preguntar | `_modal_productos_pedido_consulta.html` | Detectado (CP-1936) |
