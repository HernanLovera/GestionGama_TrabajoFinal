# IMPL-223: La orden de pago que aparta de forma pasiva

| | |
|---|---|
| **Fecha** | 28/11/2026 |
| **Módulos** | Ventas, con inventario, descuentos, clientes y auditoría |
| **Tipo de cambio** | Pedido del autor, con TDD, en un solo paso: decisiones, casos, pruebas, fase roja, implementación con migración (fase verde) y mutación |
| **Aprobado por** | Autor del proyecto (27 y 28/11/2026): el pedido y las respuestas 1260 a 1268 (como la reserva: `ItemOrdenPago`; sin `lotes` ni `cargas`; `OrdenPago` e `ItemOrdenPago` al modelo relacional; `LoteOrdenPago`; aprobar como al confirmar una reserva; el mensaje con los cobros aparte; quitar CP-1021, y los pasos de devolver de CP-1315 y CP-1316); las decisiones D-1301 a D-1315 con sus nombres; los casos y las pruebas; la implementación, la corrección de CP-760, CP-1697 y CP-2284, los nombres nuevos y la migración (1269 a 1271); el caso CP-2295 y su prueba (1272) |
| **Decisiones** | D-1301 a D-1310 ([PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)), D-1311 y D-1312 ([PRUEBAS_ventas_pantallas.md](../pruebas/PRUEBAS_ventas_pantallas.md)), D-1313 ([PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md)), D-1314 ([PRUEBAS_inventario_pantallas.md](../../Inventario/pruebas/PRUEBAS_inventario_pantallas.md)) y D-1315 ([PRUEBAS_auditoria_ventas_clientes.md](../../Auditoria/pruebas/PRUEBAS_auditoria_ventas_clientes.md)); dejan de valer D-375 y D-715 |
| **Pruebas** | Nuevas: CP-2284 a CP-2295 (`apps/ventas/tests/test_orden_pasiva.py`). Cambiadas: las de la orden, la reserva con Mercado Pago, las pantallas del cobro, la auditoría, los lotes y el inventario (detalle en la fase roja 45). Quitadas: CP-738, CP-739 y CP-1021 |
| **Cambios al TF** | [Cambios_pendientes_documentacion4.md](../../../../Extras/Cambios_pendientes_documentacion4.md) |

---

## 1. Qué se resolvió

- **La orden de Mercado Pago aparta las unidades sin descontar el stock**, como la reserva: mientras se espera el pago, el stock no baja, pero esas unidades no se pueden vender, cobrar, fraccionar ni reservar desde el enlace. Los mensajes de falta de stock las nombran aparte ("… 2 en reserva y 1 en un cobro pendiente").
- **El stock se descuenta al aprobarse el pago**, y recién ahí se inicia la reposición automática si el stock queda bajo el umbral. Antes de descontar se controla el stock, como al confirmar una reserva: si falta (por ejemplo, venció un lote mientras se esperaba el pago), la aprobación se rechaza, se anuncia como no realizada y la orden sigue pendiente.
- **Rechazar, cancelar o vencer la orden no devuelve nada**: las unidades quedan libres. Vencer ya no necesita bloquear los productos.
- **La orden de una reserva no aparta nada aparte**: la reserva sigue contando como reservada mientras se espera el pago, aunque hayan pasado sus 48 horas.
- **Los items de la orden pasan a una tabla** (`ItemOrdenPago`), y de qué lote sale cada unidad con descuento por expiración, a `LoteOrdenPago`. Lo cargado se rearma desde los items al volver a la carga.
- **El log de la venta con Mercado Pago** muestra el stock que había al aprobarse el pago y el de después.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/ventas/models.py` | `OrdenPago` sin `cargas`, `items` ni `lotes`; `ItemOrdenPago` y `LoteOrdenPago`; `crear`, `crear_de_reserva`, `cargas_de_la_orden`, `controlar_stock`, `descontar_stock`, `aprobar`, `terminar` y `vencer_pendientes`; el mensaje de falta de stock de `Venta.armar`; `Reserva.apartar_stock` ya no devuelve lo descontado. |
| `apps/ventas/servicios.py` | `unidades_en_cobro` y `unidades_en_cobro_por_lote`; `producto_en_cobro_pendiente` con la tabla nueva; `items_reservados` cuenta las reservas con un cobro en curso; se quita `lotes_apartados`. |
| `apps/ventas/views/cobro.py` y `views/reservas.py` | Volver a la carga desde los items; la falta de stock al aprobar se anuncia y responde 500 (`sin_stock`, `anunciar_falla`); `procesar_aviso` devuelve el código y el mensaje. |
| `apps/ventas/auditoria.py`, `admin.py` y `tasks.py` | El stock de antes de aprobar; la orden con sus items y lotes en el admin; el comentario de la tarea. |
| `apps/ventas/migrations/0008_orden_pasiva.py` | Nueva. Aplicada en la base local con respaldo (`respaldos/gamagestion_antes_orden_pasiva_20261128.dump`); la base no tenía órdenes. |
| `apps/inventario/models.py`, `forms.py`, `views/productos.py` y `_modal_fraccionar.html` | `descontar_lotes` y `fraccionar` restan lo que está en cobro; `FraccionarForm.en_cobro` y `apartado`; se quita `devolver_a_lotes`. |
| `apps/descuentos/servicios.py` y `apps/clientes/models.py` | El reparto del descuento y el enlace restan lo que está en cobro. |
| Pruebas | `test_orden_pasiva.py` (nuevo) y los once archivos adaptados. |
| Documentos | Las decisiones, los casos y la trazabilidad de los seis documentos de pruebas; `Extras/Cambios_pendientes_documentacion4.md` (nuevo). |

## 3. Registros

- [Pruebas_FRoja_Ventas_45.md](../pruebas/Pruebas_FRoja_Ventas_45.md): dos archivos no cargan; 32 fallan y 550 pasan.
- [Pruebas_FVerde_Ventas_39.md](../pruebas/Pruebas_FVerde_Ventas_39.md): suite completa, 4225 pasan, ninguna falla y ninguna omitida.
- [Pruebas_Mutacion_Ventas_40.md](../pruebas/Pruebas_Mutacion_Ventas_40.md): 33 de 33 detectados (A07, con el caso nuevo CP-2295).

## 4. Para tener en cuenta

- **Al desplegar:** antes de aplicar la migración en el servidor, contar las órdenes de pago pendientes; si hay alguna, dejarla vencer con el código anterior, porque una orden creada con ese código ya descontó el stock. Las órdenes terminadas pierden el detalle de sus items (estaba en JSON); sus ventas no cambian.
- **La simulación con los dos botones se mantiene** aunque se integre Mercado Pago real (respuesta 1262).
- **La sección de caja blanca** del documento del modelo de ventas describe el código del 17/11 y no se rehízo.
- **Verificación manual:** a cargo del autor: con una venta en Mercado Pago pendiente, el inventario sigue mostrando el stock y otra venta del mismo producto informa lo que está en cobro; al simular el pago aprobado, el stock baja.
