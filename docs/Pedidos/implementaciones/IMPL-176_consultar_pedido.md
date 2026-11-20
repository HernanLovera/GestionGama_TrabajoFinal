# IMPL-176: consultar un pedido (paso 4)

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos (consultar un pedido) |
| **Tipo de cambio** | Paso 4 del plan del módulo: decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (20/11/2026): las respuestas 593 a 600, los documentos, las pruebas y la implementación |
| **Decisiones** | D-1016 y D-1017 ([PRUEBAS_pedidos_pantallas.md](../pruebas/PRUEBAS_pedidos_pantallas.md)) |
| **Pruebas** | CP-1893 a CP-1901 (`apps/pedidos/tests/test_vistas_ver_pedido.py`); CP-1901 es el recorrido completo de CU-105 |
| **Documentación** | CU-105, CO-121, RF-22, RF-24 |

---

## 1. Qué se resolvió

- **El botón &quot;Ver&quot;** de cada fila de la pantalla (columna &quot;Contenido pedido&quot;) abre la ventana de su pedido.
- **La ventana**, como &quot;Ver consulta&quot; de proveedores: el código, el proveedor, cuándo y quién lo creó (o si es automático), el estado y, si terminó, cuándo llegó o se rechazó, con la razón y la aclaración; la tabla de los productos (Producto, Cantidad y Precio total), en el orden en que se cargaron, y el total. Solo se mira: la X y &quot;Cerrar&quot;.
- **El permiso** `pedidos.ver_pedidos`, en el servidor; un pedido que no existe se informa en la ventana de aviso. No se anuncia.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/pedidos/views/pedidos.py` | La vista `ver_pedido` (usa `aviso()` de `views/crear.py`, la de la respuesta 583). |
| `apps/pedidos/urls.py` | La dirección `pedidos/<id>/`. |
| `apps/pedidos/templates/pedidos/partials/_tabla_pedidos.html` | El botón &quot;Ver&quot; pide la ventana. |
| `apps/pedidos/templates/pedidos/partials/_modal_pedido.html` | Nueva: la ventana del pedido. |
| `static/css/pedidos.css` | Los estilos de la ventana. |
| Pruebas | Nuevo: `apps/pedidos/tests/test_vistas_ver_pedido.py`. |
| Documentos | D-1016, D-1017, CP-1893 a CP-1901, el recorrido CP-1901 en `Casos_recorrido_por_CU.md` y el cambio al TF (CU-105) en `Cambios_pendientes_documentacion3.md`. |

## 3. Registros

- [Pruebas_FRoja_Pedidos_4.md](../pruebas/Pruebas_FRoja_Pedidos_4.md): 12 fallan y 150 pasan.
- [Pruebas_FVerde_Pedidos_4.md](../pruebas/Pruebas_FVerde_Pedidos_4.md): la suite completa, 3707 pasan, ninguna falla, 4 omitidas.
- [Pruebas_Mutacion_Pedidos_4.md](../pruebas/Pruebas_Mutacion_Pedidos_4.md): 18 de 18 detectados.

## 4. Problemas y cambios durante el trabajo

- Ninguno en las pruebas ni en la implementación. En el documento de pantallas se quitó un separador repetido antes de la trazabilidad.

## 5. En el servidor

`collectstatic`, por `pedidos.css`. Sin migración.

## 6. Pendiente

- Revisar la ventana en el navegador (un pedido pendiente, uno recibido y uno rechazado).
- El paso 5 del plan: el pedido desde una consulta.
