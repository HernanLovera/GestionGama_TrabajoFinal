# IMPL-179: los pedidos en los pendientes del proveedor

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos (los pedidos en &quot;Ver pendientes&quot; del proveedor) |
| **Tipo de cambio** | Paso del plan del módulo (orden del 20/11): decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (20/11/2026): las respuestas 636 a 641, los documentos, las pruebas y la implementación |
| **Decisiones** | D-1027 a D-1029 ([PRUEBAS_pedidos_pantallas.md](../pruebas/PRUEBAS_pedidos_pantallas.md)); cambian D-775, D-985 y D-998 |
| **Pruebas** | CP-1851 (`apps/pedidos/tests/test_models.py`); CP-1405 y CP-1407 (`apps/proveedores/tests/test_models.py`); CP-1478 (`apps/proveedores/tests/test_vistas_abm.py`); CP-1814 a CP-1818, CP-1922 y el recorrido CP-1823 (`apps/proveedores/tests/test_vistas_proveedores.py`) |
| **Documentación** | CU-37, CU-105, RF-09, RF-10 |

---

## 1. Qué se resolvió

- **&quot;Pedidos pendientes&quot;**, en la ventana &quot;Ver pendientes&quot; del proveedor, pasa de la lista de códigos a una tabla como la de las consultas: Código, Fecha y hora de creación, Estado (la etiqueta &quot;Pendiente&quot;) y &quot;Ver&quot;, que abre la ventana del pedido. Ordenados por código.
- **&quot;Ver&quot; se muestra siempre**: la ventana del pedido controla su permiso en el servidor; sin el de ver pedidos, abre la ventana de aviso &quot;No tiene acceso a los pedidos.&quot;.
- **Confirmar la llegada y rechazar** siguen solo en la pantalla de pedidos.
- **El punto de contacto** `pedidos_pendientes_del_proveedor` devuelve los pedidos, no solo sus códigos; la baja del proveedor toma de ahí los códigos y su mensaje no cambia.
- **Las pruebas de la ventana y de la baja** ya no simulan pedidos: los guardan en la base.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/pedidos/servicios.py` | `pedidos_pendientes_del_proveedor` devuelve los pedidos pendientes, por código. |
| `apps/proveedores/models.py` | `controlar_estado`: los códigos de los pedidos pendientes, para el mensaje de la baja. |
| `apps/proveedores/templates/proveedores/partials/_modal_pendientes_proveedor.html` | La tabla de los pedidos pendientes. |
| `static/css/proveedores.css` | `.tag-pedido-pendiente` se suma a la regla de `.tag-consulta-pendiente` (el mismo color que en la pantalla de pedidos, cuyo CSS no se carga en proveedores). |
| Pruebas | `apps/pedidos/tests/test_models.py`, `apps/proveedores/tests/test_models.py`, `test_vistas_abm.py` y `test_vistas_proveedores.py`. |
| Documentos | D-1027 a D-1029; los casos de los dos módulos; el recorrido CP-1823 en `Casos_recorrido_por_CU.md`; el cambio al TF (CU-37) en `Cambios_pendientes_documentacion3.md`. |

## 3. Registros

- [Pruebas_FRoja_Pedidos_7.md](../pruebas/Pruebas_FRoja_Pedidos_7.md): 4 fallan, 219 pasan.
- [Pruebas_FVerde_Pedidos_7.md](../pruebas/Pruebas_FVerde_Pedidos_7.md): la suite completa, 3739 pasan, ninguna falla, 3 omitidas.
- [Pruebas_Mutacion_Pedidos_7.md](../pruebas/Pruebas_Mutacion_Pedidos_7.md): 11 de 11 detectados.

## 4. En el servidor

`collectstatic`, por `proveedores.css`. Sin migración.

## 5. Pendiente

- Probar la ventana en el navegador, con un proveedor con pedidos pendientes.
- El siguiente paso del plan: el pedido desde una consulta (preguntas 601 a 609).
