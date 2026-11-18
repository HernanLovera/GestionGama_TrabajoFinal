# Pruebas — Mutación 30 — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: confirmar una reserva con Mercado Pago (paso 10d) |
| **Código mutado** | `apps/ventas/models.py` (`Reserva.controlar_estado`, `orden_pendiente`, `cancelar`, `registrar_venta`, `apartar_stock`; `OrdenPago.crear_de_reserva` y `aprobar`), `apps/ventas/servicios.py` (la revisión de las reservas), `apps/ventas/forms.py` (`ConfirmarReservaForm` y `OrdenCajeroForm`), `apps/ventas/views/cobro.py` (`aprobar_y_anunciar`), `apps/ventas/views/reservas.py` y `_modal_confirmar_reserva.html` |
| **Pruebas** | `test_cobro_reserva.py`, `test_vistas_cobro_reserva.py`, `test_confirmar_reserva.py`, `test_vistas_confirmar_reserva.py`, `test_vistas_cancelar_reserva.py`, `test_vistas_cobro.py`, `test_orden_pago.py` y `test_cancelacion_automatica.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Ventas_30.md](Pruebas_FVerde_Ventas_30.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas hasta la primera falla y se restaura. Tres copias en paralelo, cada una con su propia base de pruebas. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **77** |
| Detectados | **63** |
| Sobreviven | **14** (13 huecos y 1 equivalente) |

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| R01 no vence antes de controlar | Detectado | CP-992 |
| R02 no controla el cobro en curso | Detectado | CP-992 |
| R03 otro mensaje del cobro en curso | Detectado | CP-992 |
| R04 cualquier orden traba la reserva | Detectado | CP-992 |
| R05 cancelar no controla el estado | Detectado | CP-992 |
| R06 registrar_venta no confirma la reserva | Detectado | CP-992 |
| R07 registrar_venta sin el cliente | Detectado | CP-994 |
| R08 no guarda el lote de expiración apartado | Detectado | CP-990 |
| R09 no guarda los otros lotes apartados | Sobrevive | — |
| O01 no controla antes de bloquear | Detectado | CP-991 |
| O02 no bloquea los productos | Sobrevive | — |
| O03 no bloquea la reserva | Sobrevive | — |
| O04 no vuelve a controlar el estado | Sobrevive | — |
| O05 no vuelve a controlar el stock | Sobrevive | — |
| O06 otro total | Detectado | CP-990 |
| O07 sin la reserva | Detectado | CP-990 |
| O08 no guarda lo apartado | Detectado | CP-990 |
| O09 no aparta el stock | Detectado | CP-990 |
| O10 otro plazo | Detectado | CP-990 |
| O11 sin los items | Detectado | CP-990 |
| A01 no bloquea la reserva al aprobar | Sobrevive | — |
| A02 la orden de una reserva como venta común | Detectado | CP-994 |
| A03 otro método al aprobar | Detectado | CP-994 |
| A04 otra clave de cobro | Detectado | CP-994 |
| S01 la revisión no saltea el cobro en curso | Detectado | CP-993 |
| F01 Aceptar no acepta Mercado Pago | Detectado | CP-1000 |
| F02 la casilla acepta Mercado Pago | Detectado | CP-980 |
| F03 la orden de cualquier reserva | Detectado | CP-1005 |
| F04 la orden de cualquier usuario | Detectado | CP-756 |
| C01 la reserva se anuncia como venta común | Detectado | CP-1001 |
| C02 otra operación en el éxito | Detectado | CP-1001 |
| C03 otro detalle del éxito | Detectado | CP-1001 |
| C04 la falla anunciada como éxito | Detectado | CP-1006 |
| C05 la falla no sigue | Detectado | CP-1006 |
| C06 sin el registro de la falla | Sobrevive | — |
| C07 el rechazo anunciado como falla | Sobrevive | — |
| V01 la gestión no controla el estado | Detectado | CP-1004 |
| V02 Confirmar no vuelve al cobro | Detectado | CP-1004 |
| V03 Confirmar vuelve al cobro de otro usuario | Detectado | CP-1004 |
| V04 Confirmar no vence antes | Sobrevive | — |
| V05 Confirmar vuelve al cobro sin el permiso | Sobrevive | — |
| V06 Aceptar con Mercado Pago pide la casilla | Detectado | CP-1000 |
| V07 Aceptar con efectivo crea la orden | Detectado | CP-975 |
| V08 el rechazo al crear como falla | Sobrevive | — |
| V09 la falla al crear anunciada como éxito | Detectado | CP-1006 |
| V10 la falla al crear no recarga | Detectado | CP-1006 |
| V11 pendiente cambia la ventana | Detectado | CP-1001 |
| V12 otro mensaje del éxito | Detectado | CP-1001 |
| V13 aprobada no recarga | Detectado | CP-1001 |
| V14 al volver no controla la reserva | Sobrevive | — |
| V15 otro aviso del rechazo | Detectado | CP-1002 |
| V16 otro aviso del vencimiento | Detectado | CP-1002 |
| V17 sin el aviso del cobro | Detectado | CP-1002 |
| V18 la consulta no vence | Detectado | CP-1002 |
| V19 la consulta sin el permiso | Detectado | CP-1005 |
| V20 cancelar sin el permiso | Detectado | CP-1005 |
| V21 simular sin el permiso | Detectado | CP-1005 |
| V22 la consulta de cualquier reserva | Detectado | CP-1005 |
| V23 cancelar de cualquier reserva | Detectado | CP-1005 |
| V24 simular de cualquier reserva | Detectado | CP-1005 |
| V25 cancelar rechaza la orden | Detectado | CP-750 |
| V26 simular sin la pasarela simulada | Detectado | CP-1005 |
| V27 la falla al simular sin mensaje | Detectado | CP-1006 |
| V28 simular siempre aprueba | Detectado | CP-1002 |
| V29 los botones de la simulación siempre | Sobrevive | — |
| P01 Mercado Pago deshabilitado | Detectado | CP-741 |
| P02 la consulta a otro paso | Detectado | CP-1000 |
| P03 la consulta sin la clave | Detectado | CP-1000 |
| P04 la consulta con la pantalla de carga | Detectado | CP-1000 |
| P05 otra frecuencia | Detectado | CP-1000 |
| P06 sin el total | Detectado | CP-1000 |
| P07 sin la hora del vencimiento | Detectado | CP-1000 |
| P08 aprobado simula rechazo | Detectado | CP-1000 |
| P09 la simulación a otro paso | Detectado | CP-1000 |
| P10 cancelar el cobro a otro paso | Detectado | CP-1000 |
| P11 sin el aviso | Detectado | CP-1002 |
| P12 los botones de la simulación siempre | Sobrevive | — |

## 2. Los mutantes que sobreviven

### 2.1 Huecos

| Mutante | Qué cambia | Análisis |
|---|---|---|
| R09 no guarda los otros lotes apartados | La orden no guarda lo que aparta de los lotes un item sin descuento por expiración. | **Hueco.** Ninguna prueba crea la orden de una reserva por plazo de un producto con lotes: si la orden no se aprueba, el stock vuelve, pero el lote no. |
| O02 no bloquea los productos | Crear la orden no bloquea los productos. | **Hueco.** Ninguna prueba crea la orden mientras otra operación tiene bloqueado el producto. |
| O03 no bloquea la reserva | Crear la orden no bloquea la reserva. | **Hueco.** Ninguna prueba crea la orden mientras se cancela la reserva: se crearía la orden de una reserva anulada. |
| O04 no vuelve a controlar el estado | Después de bloquear, no vuelve a controlar el estado. | **Hueco.** El mismo caso: la cancelación que termina mientras la creación espera. |
| O05 no vuelve a controlar el stock | Después de bloquear, no vuelve a controlar el stock. | **Hueco.** Ninguna prueba cambia el stock entre el control previo y el bloqueo (D-514). |
| C06 sin el registro de la falla | La falla inesperada al aprobar por el webhook no queda en el registro del sistema. | **Hueco.** CP-1006 no lo verifica. |
| C07 el rechazo anunciado como falla | Un aviso repetido de una orden de reserva se anuncia como falla. | **Hueco.** Ninguna prueba de pantallas envía dos veces el aviso aprobado de una orden de reserva (línea 57 de `cobro.py`, sin cubrir). |
| V04 Confirmar no vence antes | Confirmar busca el cobro propio sin vencer antes las órdenes pasadas de plazo. | **Hueco.** Ninguna prueba toca Confirmar con la orden propia pasada de plazo: abriría el cobro de una orden vencida. |
| V05 Confirmar vuelve al cobro sin el permiso | Confirmar abre el cobro propio aunque el usuario ya no tenga el permiso. | **Hueco de seguridad.** Ninguna prueba toca Confirmar sin el permiso con una orden propia pendiente. |
| V08 el rechazo al crear como falla | El rechazo del modelo al crear la orden se informa como una falla inesperada. | **Hueco.** Ninguna prueba llega a ese rechazo (línea 285 de la vista, sin cubrir): la reserva tiene que cambiar entre el control de la pantalla y la creación (D-514). |
| V14 al volver no controla la reserva | Al volver después del rechazo, no se controla la reserva. | **Hueco.** Ninguna prueba rechaza el pago cuando la reserva ya quedó obsoleta (línea 206 de la vista, sin cubrir): mostraría el método de pago de una reserva que no se puede confirmar. |
| V29 y P12, los botones de la simulación siempre | La ventana del cobro muestra los botones de la simulación aunque la pasarela no sea la simulada. | **Hueco.** Ninguna prueba abre la ventana del cobro con la pasarela no simulada (D-522). |

### 2.2 Equivalente

| Mutante | Por qué no se puede detectar |
|---|---|
| A01 no bloquea la reserva al aprobar | Mientras la orden está pendiente, ninguna otra operación cambia la reserva (D-518): una cancelación que la bloquea al mismo tiempo encuentra la orden todavía pendiente y se rechaza. Además, guardar el estado de la reserva la bloquea de todas formas. El bloqueo se conserva porque deja explícito el orden de los bloqueos. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/primera10d/`).
