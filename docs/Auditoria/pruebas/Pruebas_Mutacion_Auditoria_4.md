# Pruebas — Mutación 4 — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Alcance** | Los logs de ventas y de clientes (D-1152 a D-1158) |
| **Pruebas** | Para cada mutante: `apps/auditoria/tests/test_registro.py`, `apps/ventas/tests/test_auditoria.py` y `apps/clientes/tests/test_auditoria.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Auditoria_3.md](Pruebas_Mutacion_Auditoria_3.md) |
| **Implementación** | [IMPL-199](../implementaciones/IMPL-199_logs_de_ventas_y_clientes.md) |
| **Método** | 38 mutantes en una copia del proyecto igual a él: 18 sobre `apps/ventas/auditoria.py` (las instancias, el antes de la orden de Mercado Pago y la confirmación con sus dos logs), 7 sobre las vistas de ventas, 4 sobre las de clientes, 1 sobre `del_cliente`, 3 sobre la nueva reserva y 5 sobre las cancelaciones automáticas (`apps/ventas/servicios.py`). Cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. Estas pruebas no vacían la base de prueba, así que se reusa entre mutantes. |

---

## 1. Resultado

**35 de 38 detectados y 3 equivalentes.** En la primera corrida, 30: sobrevivieron R01, R06, R07, R10 y C03, casos posibles que las pruebas no ejercitaban, y se agregaron sus controles (respuestas 947 a 952); R02, K05 y G02 no cambian nada de lo que se ve.

| Mutante | Qué cambia | Resultado |
|---|---|---|
| R01 | los items con la referencia a la venta o la reserva | Detectado (CP-2080, CP-2087), con el control agregado (respuesta 950) |
| R02 | la venta sin leerla de la base | Equivalente (ver observaciones) |
| R03 | la reserva sin leerla de la base | Detectado (CP-2085) |
| R04 | el antes de la orden sin sumar el stock apartado | Detectado (CP-2081, CP-2085) |
| R05 | el antes de la orden sin sumar los lotes apartados | Detectado (CP-2081) |
| R06 | los lotes del antes sin ordenar | Detectado (CP-2081), con el control agregado (respuesta 947) |
| R07 | lo apartado de un producto sin acumular sus items | Detectado (CP-2081), con el control agregado (respuesta 947) |
| R08 | el segundo producto pisa al primero | Detectado (CP-2080, CP-2081) |
| R09 | los productos sin su nombre | Detectado (CP-2080) |
| R10 | los productos de una reserva al revés | Detectado (CP-2084), con el control agregado (respuesta 948) |
| R11 | el registro sin la instancia anterior | Detectado (CP-2080, CP-2081, CP-2084, CP-2085) |
| R12 | la venta de una pantalla sin la instancia anterior | Detectado (CP-2080, CP-2081) |
| C01 | la confirmación sin su log | Detectado (CP-2084, CP-2085) |
| C02 | la confirmación sin el log de la venta | Detectado (CP-2084, CP-2085, CP-2086) |
| C03 | el rechazo de la confirmación deshace lo guardado | Detectado (CP-2097), con el control agregado (respuesta 951) |
| C06 | la confirmación sin la transacción | Detectado (CP-2086) |
| G01 | la venta en efectivo sin el antes de los productos | Detectado (CP-2080) |
| G02 | los productos repetidos de la venta en efectivo | Equivalente (ver observaciones) |
| G03 | la venta con Mercado Pago con el stock ya descontado | Detectado (CP-2081) |
| G04 | la reserva con Mercado Pago sin el antes de los productos | Detectado (CP-2085) |
| G05 | la reserva en efectivo sin el antes de los productos | Detectado (CP-2084) |
| G06 | la anulación sin el antes | Detectado (CP-2083) |
| G07 | la cancelación de una reserva sin el antes | Detectado (CP-2087) |
| K01 | el alta de un cliente sin instancia | Detectado (CP-2090) |
| K02 | la modificación de un cliente sin el antes | Detectado (CP-2091) |
| K03 | la baja de un cliente sin el antes | Detectado (CP-2092) |
| K04 | la reactivación de un cliente sin el antes | Detectado (CP-2092) |
| K05 | el cliente sin leerlo de la base | Equivalente (ver observaciones) |
| N01 | la nueva reserva sin su log | Detectado (CP-2093, CP-2094) |
| N02 | el enlace tomado después de usarlo | Detectado (CP-2093) |
| N03 | el enlace sin su código | Detectado (CP-2093) |
| S01 | la cancelación por las 48 horas sin su log | Detectado (CP-2088, CP-2089) |
| S02 | la cancelación por un descuento obsoleto sin su log | Detectado (CP-2088) |
| S03 | la cancelación sin la transacción | Detectado (CP-2089) |
| S04 | la falla de un log corta la tarea | Detectado (CP-2089) |
| S05 | el antes de la cancelación tomado después | Detectado (CP-2088) |
| C04 | el antes de la reserva tomado después de confirmar | Detectado (CP-2084) |
| C05 | el antes de los productos tomado después de confirmar | Detectado (CP-2084) |

## 2. Observaciones

- **Equivalentes** (respuestas 949 y 951).
  - R02 (la venta sin releerla de la base) y K05 (el cliente sin releerlo): la anulación y las operaciones de los clientes guardan y releen el mismo objeto que tiene la vista.
  - G02 (los códigos de la venta en efectivo, repetidos): `de_los_productos` arma un diccionario por código, así que un código repetido queda una sola vez.
- **R06 y R07** (respuesta 947): LAT001 pasa a tener un lote del 25/11, con &quot;Liquidación látex&quot;, y la venta de CP-2080, CP-2081 y CP-2083 lleva 18 unidades, que se separan en dos items; con Mercado Pago, la orden se lleva el lote del 25/11 entero, que en el antes vuelve en su lugar.
- **R10** (respuesta 948): la reserva de CP-2084 tiene TOR001 y LAT001, que figuran como &quot;producto&quot; y &quot;producto 2&quot;, en el orden de sus items.
- **R01** (respuesta 950): CP-2080 y CP-2087 controlan que los items no repitan el código de su venta o su reserva.
- **C03** (respuestas 949 y 951): CP-2096, que se agregó para él, prueba el control que hace la pantalla antes de confirmar (la reserva obsoleta se cancela ahí) y no llega a la confirmación; se agregó CP-2097, el pago de una reserva fuera de plazo, que vence la orden dentro de la confirmación y la rechaza: el vencimiento queda guardado. Con CP-2097, C03 se detecta.
- Los casos y las pruebas se aprobaron en la respuesta 952. Con ellos, en el proyecto pasan las 31 pruebas de auditoría de ventas, de clientes y del registro; black pasa sin cambiar ningún archivo.
