# Pruebas — Fase roja 4 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría: paso 2c, los logs de ventas y de clientes (D-1152 a D-1158) |
| **Pruebas** | CP-2080 a CP-2089 (`apps/ventas/tests/test_auditoria.py`), CP-2090 a CP-2095 (`apps/clientes/tests/test_auditoria.py`); CP-2053 adaptada (`apps/auditoria/tests/test_registro.py`, D-1152) |
| **Ejecución anterior** | [Pruebas_FVerde_Auditoria_3.md](Pruebas_FVerde_Auditoria_3.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_auditoria_ventas_clientes.md](PRUEBAS_auditoria_ventas_clientes.md)) y las correcciones de D-1148 ([PRUEBAS_auditoria_inventario_descuentos.md](PRUEBAS_auditoria_inventario_descuentos.md)), de D-1141 y CP-2053 ([PRUEBAS_auditoria_registro.md](PRUEBAS_auditoria_registro.md)), de la lista de las operaciones ([PRUEBAS_auditoria_modelos.md](PRUEBAS_auditoria_modelos.md)) y la fila de la sección 1.13 de `Extras/Cambios_pendientes_documentacion3.md`, aprobados por el autor (respuestas 929 a 944, 22/11/2026). La corrección de CP-2088 y D-1157 (una venta no termina el lote de una reserva: la cancelación la dispara una modificación de lotes) y las pruebas, aprobadas (respuesta 945). |

---

## 1. Ejecución

En el proyecto, creando la base de prueba: `pytest apps/ventas/tests/test_auditoria.py apps/clientes/tests/test_auditoria.py apps/auditoria/tests/test_registro.py`. El hook black pasa sin cambiar ningún archivo.

**14 fallan y 15 pasan**, como se esperaba.

## 2. Detalle

| Prueba | Resultado | Motivo |
|---|---|---|
| CP-2080, CP-2083, CP-2087 | falla | El registro de la venta en efectivo, la anulación y la cancelación de una reserva dejan su log sin instancias (desde el paso 2a). |
| CP-2081, CP-2085 | falla | La venta con Mercado Pago deja su log sin instancias; la confirmación de una reserva con Mercado Pago no deja log. |
| CP-2084, CP-2086 | falla | La confirmación de una reserva en efectivo no deja log, ni el de la confirmación ni el de la venta. |
| CP-2088, CP-2089 | falla | Las cancelaciones automáticas no dejan log. |
| CP-2090 a CP-2092 | falla | Las operaciones de los clientes dejan su log sin instancias. |
| CP-2093, CP-2094 | falla | La nueva reserva no deja log; si el log falla, la reserva queda registrada igual. |
| CP-2082, CP-2095 | pasa | Las órdenes de pago y la notificación de promociones ya no dejan log. |
| `test_registro.py` (13 pruebas, con CP-2053 adaptada) | pasa | CP-2053 usa &quot;Cancelación automática de reserva&quot;, que sigue en la lista. |
