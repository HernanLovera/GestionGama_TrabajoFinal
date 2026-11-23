# Pruebas — Fase roja 6 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría: paso 2e, los logs de proveedores y de pedidos (D-1167 a D-1175) |
| **Pruebas** | CP-2115 a CP-2126 (`apps/proveedores/tests/test_auditoria.py`), CP-2127 a CP-2132 (`apps/pedidos/tests/test_auditoria.py`) y CP-2133, un paso en cada uno de `apps/descuentos/tests/test_auditoria.py`, `apps/ventas/tests/test_auditoria.py` y `apps/usuarios/tests/test_auditoria.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Auditoria_5.md](Pruebas_FVerde_Auditoria_5.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_auditoria_proveedores_pedidos.md](PRUEBAS_auditoria_proveedores_pedidos.md)), la lista de las operaciones con el cierre de las consultas ([PRUEBAS_auditoria_modelos.md](PRUEBAS_auditoria_modelos.md)) y la fila de la sección 1.13 de `Extras/Cambios_pendientes_documentacion3.md`, aprobados por el autor (respuestas 968 a 978, 22/11/2026). Las pruebas y sus nombres, con dos correcciones del documento (los nombres de las filas del catálogo, que se vinculan por el nombre del producto, y la hora del reloj de los casos, las 10:00), aprobados (respuesta 979). |

---

## 1. Ejecución

En el proyecto, creando la base de prueba: `pytest` de los cinco archivos de las pruebas. El hook black pasa sin cambiar ningún archivo. Las líneas &quot;ERROR&quot; de la salida (&quot;No se pudo revisar el descuento…&quot;, &quot;No se pudo cancelar la reserva…&quot;, &quot;No se pudo vencer el registro…&quot;) son las fallas que provoca a propósito CP-2133, no fallas de la corrida.

**22 fallan y 36 pasan**, como se esperaba: fallan las 22 nuevas y pasan las que ya estaban en los archivos de los pasos anteriores.

## 2. Detalle

| Prueba | Resultado | Motivo |
|---|---|---|
| CP-2115, CP-2116, CP-2120 | falla | El alta, la modificación, la baja y la aplicación del precio de compra dejan su log sin instancias (desde el paso 2a); el catálogo cargado en el alta no deja log. |
| CP-2117 a CP-2119 | falla | El catálogo, por correo o a mano, no deja log; si el log falla, el catálogo por correo se carga igual y la falla no se anuncia. |
| CP-2121, CP-2122 | falla | La consulta manual y la reposición automática no dejan log; si el log de la reposición falla, la consulta queda igual y no se anuncia. |
| CP-2123 a CP-2126 | falla | La respuesta, el cierre y la finalización de una consulta no dejan log; si el log de la respuesta falla, la respuesta queda igual. |
| CP-2127 a CP-2130 | falla | Los pedidos no dejan log; si el log falla, el pedido y su correo quedan igual. |
| CP-2131, CP-2132 | falla | La llegada y el rechazo dejan su log sin instancias (desde el paso 2a). |
| CP-2133 (pasos 1 a 3) | falla | Las fallas de las tareas de los pasos anteriores quedan solo en el registro del servidor: no se anuncian. |
| Las de los pasos anteriores (36 pruebas) | pasan | Sin cambios. |
