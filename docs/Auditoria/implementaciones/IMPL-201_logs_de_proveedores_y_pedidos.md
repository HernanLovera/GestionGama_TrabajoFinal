# IMPL-201: los logs de proveedores y de pedidos

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría (paso 2e): las instancias de los logs de proveedores y de pedidos, y el anuncio de las fallas de las operaciones automáticas |
| **Tipo de cambio** | Paso 2e del plan del módulo: decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (22/11/2026): las respuestas 968 a 977; el documento y los cambios en los otros dos archivos (978); las pruebas, sus nombres y dos correcciones del documento (979); la implementación, sus nombres, el cierre que falla y las correcciones de CP-2124 y CP-1529 (980); el control agregado tras la mutación (981). |
| **Decisiones** | D-1167 a D-1176 ([PRUEBAS_auditoria_proveedores_pedidos.md](../pruebas/PRUEBAS_auditoria_proveedores_pedidos.md)) |
| **Pruebas** | CP-2115 a CP-2126 y CP-2134 (`apps/proveedores/tests/test_auditoria.py`); CP-2127 a CP-2132 (`apps/pedidos/tests/test_auditoria.py`); CP-2133, en las pruebas de auditoría de descuentos, ventas y usuarios; CP-1529 corregida (`apps/proveedores/tests/test_buzon.py`) |

---

## 1. Qué se resolvió

- **Las operaciones de los proveedores** guardan el proveedor; la aplicación del precio de compra, el producto y su fraccionado como afectado, como la modificación de un producto.
- **El catálogo** guarda solo las filas que cambian, como estaban y como quedaron, y el nombre del archivo. El que se carga con el alta o la modificación del proveedor deja su propio log de &quot;Actualización de catálogo&quot;; el que llega por correo, del sistema.
- **Las consultas** guardan la consulta con sus proveedores y sus productos; la respuesta del proveedor, cada producto con su disponibilidad y su precio. El cierre automático deja su log, &quot;Cierre de consulta&quot;, una operación nueva de la lista (72); &quot;Consulta finalizada&quot; queda para el usuario.
- **Los pedidos** guardan el pedido con sus productos y, si sale de una consulta, la consulta como afectada; su log se registra antes de mandar el correo. La llegada muestra los productos que suman stock como afectados.
- **Si falla el log** de una operación sin usuario: la reposición no deshace la operación que la disparó; la respuesta del proveedor no se guarda y su página lo avisa; el catálogo por correo no se carga y se le avisa al gerente; el cierre de una consulta deja la consulta pendiente sin afectar la respuesta ya guardada.
- **Las operaciones automáticas que fallan** se anuncian como no realizadas, también las de los pasos anteriores (las cancelaciones automáticas, los descuentos por expiración, los vencimientos de registros); el anuncio le llegará a alguien con el módulo de notificaciones.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/auditoria/servicios.py` | `OPERACIONES` con &quot;Cierre de consulta&quot; (72). |
| `apps/proveedores/auditoria.py` | Nuevo: `del_proveedor`, `filas_del_catalogo`, `del_catalogo`, `de_la_consulta` y `de_la_respuesta`. |
| `apps/pedidos/auditoria.py` | Nuevo: `del_pedido`, `registrar_pedido`, `fotos_de_la_llegada` y `despues_de_la_llegada`. |
| `apps/proveedores/models.py` | Los logs de la carga del catálogo, la modificación manual, la consulta manual y la automática, la respuesta, el cierre y la finalización; `Consulta.cerrar_o_avisar`; el registro del servidor `registro`. |
| `apps/proveedores/servicios.py`, `buzon.py` | La reposición y el catálogo por correo que fallan, anunciados. |
| `apps/proveedores/views/proveedores.py`, `grafico.py` | El antes y el después del alta, la modificación y la baja; la aplicación del precio, con el fraccionado afectado. |
| `apps/pedidos/models.py` | Los logs de los dos pedidos, antes del correo. |
| `apps/pedidos/views/llegada.py`, `rechazo.py` | El antes y el después de la llegada, con los productos afectados, y del rechazo. |
| `apps/descuentos/tasks.py`, `apps/ventas/servicios.py`, `apps/usuarios/models.py` | Las fallas de las tareas, anunciadas. |
| Pruebas | Nuevas: `apps/proveedores/tests/test_auditoria.py` (14 pruebas) y `apps/pedidos/tests/test_auditoria.py` (6); CP-2133, una prueba en las de auditoría de descuentos, ventas y usuarios. Corregida: CP-1529. |
| Documentos | Nuevo: [PRUEBAS_auditoria_proveedores_pedidos.md](../pruebas/PRUEBAS_auditoria_proveedores_pedidos.md), con D-1167 a D-1176 y CP-2115 a CP-2134. Corregida: la lista de las operaciones ([PRUEBAS_auditoria_modelos.md](../pruebas/PRUEBAS_auditoria_modelos.md)). En `Extras/Cambios_pendientes_documentacion3.md`, una fila más en la sección 1.13. |

## 3. Problemas al implementar

- **Dos datos del documento.** Los nombres de las filas del catálogo no eran los del inventario, así que no se vinculaban; y la hora del reloj de varios casos no era la de las pruebas. Se corrigieron antes de la fase roja (respuesta 979).
- **CP-2124.** Esperaba ningún log, pero la consulta que arma como dato deja el suyo; se corrigió lo esperado (respuesta 980).
- **CP-1529.** Esa prueba anterior no esperaba el anuncio de la actualización fallida (D-1174); se corrigió lo esperado (respuesta 980).
- **El cierre que falla** llegaba hasta la página del proveedor; se agregó `cerrar_o_avisar` (D-1176, respuesta 980).
- **Dos líneas basura en las pruebas**, escritas por error al armarlas (CP-2095 del paso 2c y CP-2120 de este paso); se quitaron antes de presentarlas.

## 4. Registros

- [Pruebas_FRoja_Auditoria_6.md](../pruebas/Pruebas_FRoja_Auditoria_6.md): 22 fallan, como se esperaba, y 36 de los pasos anteriores pasan.
- [Pruebas_FVerde_Auditoria_6.md](../pruebas/Pruebas_FVerde_Auditoria_6.md): suite completa, 4025 pasan, 0 fallan y 1 omitida (CP-281, pendiente para después del módulo). Con CP-2134, agregado por la mutación, pasan las 20 pruebas de auditoría de proveedores y de pedidos.
- [Pruebas_Mutacion_Auditoria_6.md](../pruebas/Pruebas_Mutacion_Auditoria_6.md): 39 de 40 detectados y 1 equivalente.

## 5. Pendiente

- **Paso 2f:** informes y auditoría. Al cerrar el paso 2, una prueba que controle que cada una de las 72 operaciones tenga su log verificado.
- **Paso 8:** las acciones del admin de todos los módulos, que hoy no dejan log (D-1166).
