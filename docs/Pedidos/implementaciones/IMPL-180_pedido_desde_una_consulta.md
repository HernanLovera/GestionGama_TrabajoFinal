# IMPL-180: realizar un pedido desde una consulta

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos (el pedido desde una consulta de disponibilidad) |
| **Tipo de cambio** | Paso del plan del módulo (orden del 20/11): decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (20/11/2026): las respuestas 601 a 667, los documentos, las pruebas y la implementación |
| **Decisiones** | D-1030 y D-1031 ([PRUEBAS_pedidos_modelos.md](../pruebas/PRUEBAS_pedidos_modelos.md)); D-1032 a D-1035 ([PRUEBAS_pedidos_pantallas.md](../pruebas/PRUEBAS_pedidos_pantallas.md)) |
| **Pruebas** | CP-1923 a CP-1929 (`apps/pedidos/tests/test_models.py`, sección 8); CP-1930 a CP-1941 (`apps/pedidos/tests/test_vistas_pedido_desde_consulta.py`); la fixture `consultas` (`apps/pedidos/tests/conftest.py`) |
| **Documentación** | CU-34 (secuencia alternativa 3), CU-101, CU-41, RF-22, RF-23 |

---

## 1. Qué se resolvió

- **&quot;Realizar pedido&quot;** en cada oferta del análisis de una consulta respondida, con el permiso de realizar pedidos. Tocarlo no despliega el detalle de la fila.
- **La ventana &quot;Realizar pedido&quot;**, una versión aparte de la del paso 3: los productos que el proveedor ofreció, con el precio que respondió y la cantidad consultada, fijos (no se cambian ni se quitan), y el buscador del catálogo de ese proveedor para agregar otros (editables y quitables). La confirmación, cancelar y volver, como en el paso 3.
- **Al confirmar**, `Pedido.realizar_desde_consulta`: el pedido queda vinculado a la consulta, que pasa a Finalizada (de una consulta sale un solo pedido); lleva a la pantalla de pedidos con el mensaje y se anuncia &quot;Pedido de mercancía&quot; (con la consulta). Si el correo no sale, no queda nada y la pantalla se recarga con el aviso.
- **El correo** usa el código y el nombre del catálogo del proveedor si el producto está vinculado, solo el nombre si no; el código del inventario no va nunca. Cierra con &quot;Según su respuesta a la consulta CON-…&quot;.
- **&quot;Pedido realizado: PED-…&quot;** en el análisis y en &quot;Ver consulta&quot; de la consulta de la que salió.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/pedidos/models.py` | `Pedido.realizar_desde_consulta`. |
| `apps/pedidos/forms.py` | `exigir_un_producto` en `ProductosPedidoForm` (respuesta 662 a); `ProductosPedidoConsultaForm` (con `de_la_consulta`, 663) y `AgregarProductoPedidoConsultaForm`. |
| `apps/pedidos/views/desde_consulta.py`, `views/__init__.py` | Nuevo: las siete vistas, `respuesta_de` (665 a) y `ventana_de_productos_consulta` (664). |
| `apps/pedidos/urls.py` | Las siete direcciones bajo `pedidos/consulta/<id de la respuesta>/`. |
| `apps/pedidos/templates/pedidos/partials/` | Nuevas: `_modal_productos_pedido_consulta.html`, `_lista_productos_pedido_consulta.html`, `_sugerencias_pedido_consulta.html`, `_modal_confirmar_pedido_consulta.html` y `_modal_cancelar_pedido_consulta.html`. |
| `apps/proveedores/views/consultas.py` | El análisis pasa `puede_pedir` (consulta respondida y permiso de realizar pedidos). |
| `apps/proveedores/templates/proveedores/partials/_modal_respuestas_consulta.html`, `_modal_consulta.html` | El botón de cada oferta y la línea del pedido. |
| `apps/proveedores/templates/proveedores/consultas.html` | Carga también `pedidos.css`: las ventanas del pedido se abren sobre la pestaña de las consultas. |
| `static/css/pedidos.css` | `.btn-realizar-pedido`. |
| Pruebas | Nuevo: `test_vistas_pedido_desde_consulta.py`; la sección 8 de `test_models.py`; la fixture `consultas`. |
| Documentos | D-1030 a D-1035, CP-1923 a CP-1941 y el cambio al TF (CU-34 y CU-101) en `Cambios_pendientes_documentacion3.md`. |

## 3. Registros

- [Pruebas_FRoja_Pedidos_8.md](../pruebas/Pruebas_FRoja_Pedidos_8.md): 40 fallan, 192 pasan (CP-1929 corregida, respuesta 661).
- [Pruebas_FVerde_Pedidos_8.md](../pruebas/Pruebas_FVerde_Pedidos_8.md): la suite completa, 3779 pasan, ninguna falla, 3 omitidas; después, los pasos de la mutación.
- [Pruebas_Mutacion_Pedidos_8.md](../pruebas/Pruebas_Mutacion_Pedidos_8.md): 44 de 44 detectados.

## 4. Problemas y cambios durante el trabajo

- **Dónde van CP-1930 y CP-1940**: D-1035 los ponía en `test_vistas_consultas.py` de proveedores, cuyas fixtures se llaman como las de pedidos (`gerente` es ahí una sesión); se corrigió, con la aprobación del autor, a `test_vistas_pedido_desde_consulta.py`.
- **CP-1929** esperaba cualquier excepción y pasaba sin implementación; ahora espera la falla del servidor de correo (respuesta 661).
- **Los controles del proveedor y de los productos de la consulta** se quitaron: mientras la consulta está respondida no se pueden dar de baja (respuesta 658 a).
- **Mutación:** F02 y T06 sobrevivieron en la primera corrida; se agregaron CP-1934 paso 3 y la verificación en CP-1932 paso 1 (respuestas 666 y 667).

## 5. En el servidor

`collectstatic`, por `pedidos.css`. Sin migración.

## 6. Pendiente

- Probar en el navegador el pedido desde una consulta (con un producto que no esté en el catálogo del proveedor y uno agregado del catálogo) y ver el correo.
- La respuesta 652 (que el correo de la consulta también use el código del proveedor) queda para cuando el autor la decida.
- El siguiente paso del plan: la reposición automática (preguntas 610 a 617).
