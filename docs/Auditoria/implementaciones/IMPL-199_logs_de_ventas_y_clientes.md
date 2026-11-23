# IMPL-199: los logs de ventas y de clientes

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría (paso 2c): las instancias de los logs de ventas y de clientes |
| **Tipo de cambio** | Paso 2c del plan del módulo: decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (22/11/2026): las respuestas 929 a 943; el documento y los cambios en los otros cuatro (944); las pruebas, sus nombres y la corrección de CP-2088 y D-1157 (945); la implementación, sus nombres y la corrección de lo esperado en CP-2080 y CP-2093 (946); los controles agregados tras la mutación (947 a 952). |
| **Decisiones** | D-1152 a D-1158 ([PRUEBAS_auditoria_ventas_clientes.md](../pruebas/PRUEBAS_auditoria_ventas_clientes.md)) |
| **Pruebas** | CP-2080 a CP-2089, CP-2096 y CP-2097 (`apps/ventas/tests/test_auditoria.py`); CP-2090 a CP-2095 (`apps/clientes/tests/test_auditoria.py`); CP-2053 adaptada (`apps/auditoria/tests/test_registro.py`) |

---

## 1. Qué se resolvió

- **La lista de las operaciones queda en 71.** Salen &quot;Vencimiento de orden de pago&quot; y &quot;Notificación de promoción&quot;: una orden de Mercado Pago no deja log en ningún momento y la notificación solo envía correos.
- **El registro de una venta** guarda la venta con sus items y cada producto vendido como afectado, una sola vez aunque la venta lo separe en varios items: el stock, el estado del stock y, si es expirable, sus lotes.
- **La venta con Mercado Pago** muestra en el antes el stock de cada producto como estaba antes de crear la orden: el actual más lo apartado, con sus lotes (también uno que la orden se llevó entero, en su lugar). La orden ya guarda lo necesario: no hizo falta ningún dato nuevo.
- **La confirmación de una reserva** deja dos logs, &quot;Confirmación de reserva&quot; y &quot;Registro de venta&quot;, en la misma transacción, en efectivo y con Mercado Pago. Un rechazo (por ejemplo, el pago que llega fuera de plazo y vence la orden) no deshace lo que dejó guardado.
- **La anulación, la cancelación de una reserva y las operaciones de los clientes** guardan su antes y su después.
- **Cada cancelación automática** deja su log, del sistema, junto con la cancelación, también cuando la dispara otra operación; si el log falla, esa reserva sigue pendiente, la falla queda en el registro del servidor y se sigue con las demás.
- **La nueva reserva desde el enlace** deja su log, del sistema, con el enlace como afectado y su código protegido; si el log falla, la reserva no se registra y el enlace no se gasta.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/auditoria/servicios.py` | `OPERACIONES` sin el vencimiento de las órdenes ni la notificación de promociones (71). |
| `apps/ventas/auditoria.py` | Nuevo: `renglones`, `de_la_venta`, `de_la_reserva`, `de_los_productos`, `codigos`, `antes_de_la_orden`, `agregar_productos`, `del_registro`, `fotos_de_la_venta`, `despues_de_la_venta` y `confirmar_con_logs`. |
| `apps/clientes/auditoria.py` | Nuevo: `del_cliente` y `registrar_nueva_reserva`. |
| `apps/ventas/views/registro.py`, `cobro.py`, `reservas.py`, `anulacion.py` | El antes y el después de la venta (en efectivo y con Mercado Pago), la anulación y la cancelación; las dos confirmaciones de reserva, con `confirmar_con_logs`. |
| `apps/ventas/servicios.py` | Las dos cancelaciones automáticas, con su log y el manejo de su falla. |
| `apps/clientes/views/clientes.py` | El antes y el después del alta, la modificación, la baja y la reactivación. |
| `apps/clientes/models.py` | `EnlaceReserva.reservar` registra el log de la nueva reserva al final de su transacción. |
| Pruebas | Nuevas: `apps/ventas/tests/test_auditoria.py` (12 pruebas) y `apps/clientes/tests/test_auditoria.py` (6). Adaptada: CP-2053 en `apps/auditoria/tests/test_registro.py`. |
| Documentos | Nuevo: [PRUEBAS_auditoria_ventas_clientes.md](../pruebas/PRUEBAS_auditoria_ventas_clientes.md), con D-1152 a D-1158 y CP-2080 a CP-2097. Corregidos: D-1148 ([PRUEBAS_auditoria_inventario_descuentos.md](../pruebas/PRUEBAS_auditoria_inventario_descuentos.md)), D-1141 y CP-2053 ([PRUEBAS_auditoria_registro.md](../pruebas/PRUEBAS_auditoria_registro.md)) y la lista de las operaciones ([PRUEBAS_auditoria_modelos.md](../pruebas/PRUEBAS_auditoria_modelos.md)); en `Extras/Cambios_pendientes_documentacion3.md`, una fila más en la sección 1.13. |

## 3. Problemas al implementar

- **CP-2088 imposible como estaba.** Decía que una venta termina el lote de una reserva y la cancela; una venta nunca toma las unidades reservadas. La cancelación la dispara una modificación de lotes que quita el lote. Se corrigieron el caso y D-1157 antes de la fase roja (respuesta 945).
- **Lo esperado de CP-2080 y CP-2093.** Decían &quot;sin instancia anterior&quot;; los afectados figuran en las dos instancias. Se corrigió lo esperado, en la prueba y en el documento (respuesta 946).
- **Un script cortado.** El script que aplicó la implementación en la copia se detuvo en las vistas de clientes, con lo anterior ya aplicado; se corrigió y se aplicó solo lo que faltaba.
- **Un caso que no probaba lo que se buscaba.** CP-2096, agregado por la mutación, prueba el control de la pantalla antes de confirmar, no el rechazo dentro de la confirmación; para eso se agregó CP-2097 (respuesta 951).
- **Un número mal informado.** Al presentar la respuesta 952 se dijo &quot;34 detectados y 4 equivalentes&quot;; los correctos son 35 detectados y 3 equivalentes (R01 se detecta con su control). Se informó al autor al cerrar el paso.

## 4. Registros

- [Pruebas_FRoja_Auditoria_4.md](../pruebas/Pruebas_FRoja_Auditoria_4.md): 14 fallan y 15 pasan, como se esperaba.
- [Pruebas_FVerde_Auditoria_4.md](../pruebas/Pruebas_FVerde_Auditoria_4.md): suite completa, 3984 pasan, 0 fallan y 1 omitida (CP-281, pendiente para después del módulo). Con los controles de la respuesta 952 (CP-2096, CP-2097 y las pruebas ampliadas), pasan las 31 pruebas de auditoría de ventas, de clientes y del registro.
- [Pruebas_Mutacion_Auditoria_4.md](../pruebas/Pruebas_Mutacion_Auditoria_4.md): 35 de 38 detectados y 3 equivalentes.

## 5. Pendiente

- **Pasos 2d a 2f:** usuarios y roles; proveedores y pedidos; informes y auditoría. Al cerrar el paso 2, una prueba que controle que cada una de las 71 operaciones tenga su log verificado.
