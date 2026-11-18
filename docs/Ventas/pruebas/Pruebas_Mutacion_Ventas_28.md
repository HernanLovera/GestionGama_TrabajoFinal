# Pruebas — Mutación 28 — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: confirmar una reserva con efectivo (paso 10c) |
| **Código mutado** | `apps/ventas/models.py` (`Reserva.controlar_estado`, `controlar_stock`, `controlar_confirmacion`, `confirmar` y `Venta.guardar_venta`), `apps/descuentos/models.py` (`DescPorExpiracion.descontar_del_lote`), `apps/ventas/forms.py` (`ConfirmarReservaForm`), `apps/ventas/views/reservas.py`, `apps/usuarios/servicios.py` (el permiso), `_tabla_reservas.html` y `_modal_confirmar_reserva.html` |
| **Pruebas** | `test_confirmar_reserva.py`, `test_vistas_confirmar_reserva.py`, `test_vistas_cancelar_reserva.py` y `test_vistas_reservas.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Ventas_28.md](Pruebas_FVerde_Ventas_28.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas del paso hasta la primera falla y se restaura. Tres copias en paralelo, cada una con su propia base de pruebas. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **95** |
| Detectados | **66** |
| Sobreviven | **29** (25 huecos y 4 equivalentes) |

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| M01 no controla la anulada | Detectado | CP-969 |
| M02 no controla la confirmada | Detectado | CP-969 |
| M03 no controla el stock del producto | Detectado | CP-967 |
| M04 el stock justo no alcanza | Sobrevive | — |
| M05 no suma los items del mismo producto | Sobrevive | — |
| M06 no controla el lote | Detectado | CP-967 |
| M07 el lote justo no alcanza | Detectado | CP-971 |
| M08 el lote de cualquier fecha | Detectado | CP-967 |
| M09 el lote que no existe alcanza | Sobrevive | — |
| M10 otro mensaje de stock | Detectado | CP-967 |
| M11 otro renglón del producto | Detectado | CP-967 |
| M12 otro renglón del lote | Detectado | CP-967 |
| M13 no relee la reserva | Sobrevive | — |
| M14 no controla la obsoleta | Detectado | CP-968 |
| M15 no cancela la obsoleta | Detectado | CP-968 |
| M16 otro mensaje de la obsoleta | Detectado | CP-968 |
| M17 no controla el stock antes | Detectado | CP-977 |
| M18 obsoleta con la fecha de hoy | Sobrevive | — |
| M19 no controla antes de bloquear | Detectado | CP-968 |
| M20 sin transacción | Detectado | CP-970 |
| M21 no bloquea los productos | Sobrevive | — |
| M22 no bloquea la reserva | Detectado | CP-970 |
| M23 bloquea la reserva antes | Sobrevive | — |
| M24 no vuelve a controlar el estado | Detectado | CP-970 |
| M25 no vuelve a controlar el stock | Sobrevive | — |
| M26 sin el item de la reserva | Detectado | CP-965 |
| M27 sin el descuento | Detectado | CP-965 |
| M28 recalcula el precio | Detectado | CP-965 |
| M29 sin el porcentaje | Detectado | CP-965 |
| M30 sin el cliente | Detectado | CP-965 |
| M31 sin la reserva | Detectado | CP-965 |
| M32 guardar_venta ignora el cliente | Detectado | CP-965 |
| M33 guardar_venta ignora la reserva | Detectado | CP-965 |
| M34 con comentario | Detectado | CP-965 |
| M35 no descuenta el stock | Detectado | CP-965 |
| M36 no suma el stock del mismo producto | Sobrevive | — |
| M37 el stock ajusta los lotes | Detectado | CP-966 |
| M38 el item con lote no sale de su lote | Detectado | CP-966 |
| M39 los demás no descuentan lotes | Sobrevive | — |
| M40 no la deja confirmada | Detectado | CP-965 |
| M41 no revisa las otras reservas | Detectado | CP-971 |
| M42 no relee al final | Sobrevive | — |
| D01 el lote justo no se elimina | Detectado | CP-971 |
| D02 no descuenta del lote | Detectado | CP-966 |
| D03 no actualiza el estado | Sobrevive | — |
| D04 no bloquea el lote | Sobrevive | — |
| D05 el lote que vence primero | Detectado | CP-966 |
| F01 otro mensaje sin método | Sobrevive | — |
| F02 otro mensaje del método inválido | Detectado | CP-975 |
| F03 acepta Mercado Pago | Detectado | CP-975 |
| F04 la casilla no es obligatoria | Detectado | CP-976 |
| F05 otro mensaje de la casilla | Detectado | CP-976 |
| F06 siempre pide la casilla | Detectado | CP-975 |
| V01 sin el permiso | Detectado | CP-978 |
| V02 otro mensaje del permiso | Detectado | CP-978 |
| V03 los pasos no controlan la confirmación | Detectado | CP-977 |
| V04 la ventana no controla la confirmación | Detectado | CP-977 |
| V05 Aceptar no controla la confirmación | Sobrevive | — |
| V06 Volver no controla la confirmación | Sobrevive | — |
| V07 Confirmar cobro no controla la confirmación | Sobrevive | — |
| V08 Aceptar sigue con el método inválido | Detectado | CP-975 |
| V09 Aceptar no pasa al cobro | Detectado | CP-975 |
| V10 Volver vuelve al cobro | Detectado | CP-975 |
| V11 Volver sin rearmar el formulario | Sobrevive | — |
| V12 Confirmar cobro sin la casilla | Detectado | CP-976 |
| V13 el método inválido vuelve al cobro | Detectado | CP-980 |
| V14 sin la casilla vuelve al método | Detectado | CP-976 |
| V15 el error del modelo como falla | Sobrevive | — |
| V16 sin el anuncio de la falla | Sobrevive | — |
| V17 otro mensaje de la falla | Detectado | CP-979 |
| V18 otro detalle del éxito | Detectado | CP-976 |
| V19 el éxito anunciado como falla | Detectado | CP-976 |
| V20 otra operación en el éxito | Detectado | CP-976 |
| V21 otra operación en la falla | Detectado | CP-979 |
| V22 otro mensaje del éxito | Detectado | CP-976 |
| V23 sin el registro de la falla | Sobrevive | — |
| V24 sin recargar | Detectado | CP-976 |
| V25 sin la cantidad como texto | Detectado | CP-974 |
| U01 solo el gerente | Detectado | CP-973 |
| T01 los botones sin el permiso | Detectado | CP-973 |
| T02 Confirmar sin su ventana | Detectado | CP-973 |
| P01 Mercado Pago habilitado | Detectado | CP-974 |
| P02 Efectivo sin elegir | Detectado | CP-974 |
| P03 la casilla con otro nombre | Sobrevive | — |
| P04 Confirmar cobro habilitado | Sobrevive | — |
| P05 la casilla no habilita | Sobrevive | — |
| P06 Confirmar cobro a otro paso | Sobrevive | — |
| P07 Aceptar a otro paso | Sobrevive | — |
| P08 Volver a otro paso | Sobrevive | — |
| P09 el cobro sin el método | Sobrevive | — |
| P10 sin el error del método | Detectado | CP-975 |
| P11 sin el error de la casilla | Detectado | CP-976 |
| P12 Confirmar cobro se puede repetir | Sobrevive | — |
| P13 sin el detalle de la reserva | Detectado | CP-974 |
| P14 Cancelar no cierra | Detectado | CP-974 |

## 2. Los mutantes que sobreviven

### 2.1 Huecos

| Mutante | Qué cambia | Análisis |
|---|---|---|
| M25 no vuelve a controlar el stock | Después de bloquear, la confirmación no vuelve a controlar el stock. | **Hueco, el más importante.** Las pruebas cambian el stock antes de confirmar, y el control previo ya lo detecta. Si el stock cambia entre el control previo y el bloqueo (otra venta simultánea), se vendería stock que ya no existe. |
| M21 no bloquea los productos | La confirmación no bloquea los productos. | **Hueco.** Ninguna prueba confirma mientras otra operación tiene bloqueado el producto. |
| M23 bloquea la reserva antes | Bloquea la reserva antes que los productos. | **Hueco.** Ninguna prueba verifica el orden de los bloqueos (D-498), que evita que dos operaciones se traben entre sí. |
| D04 no bloquea el lote | Descuenta del lote sin bloquearlo. | **Hueco.** Ninguna prueba modifica el lote al mismo tiempo: sin el bloqueo, la confirmación descontaría de lo leído antes y pisaría el cambio. |
| M13 no relee la reserva | El control previo no vuelve a leer la reserva de la base. | **Hueco.** Ninguna prueba confirma con una reserva leída antes y cancelada después. Si además quedó obsoleta, informaría que se canceló por el descuento en vez de que ya estaba anulada. |
| M18 obsoleta con la fecha de hoy | Controla si la reserva quedó obsoleta con la fecha de hoy y no con la de la confirmación. | **Hueco.** Todas las pruebas confirman con la fecha de hoy. |
| M36 no suma el stock del mismo producto | Al descontar el stock, cuenta solo el último item de cada producto. | **Hueco.** CP-971 confirma RVA-00000002 (dos items de LAT004) pero no verifica el stock que queda. |
| M39 los demás no descuentan lotes | Un item sin lote no descuenta de los lotes del producto. | **Hueco.** Ninguna prueba confirma una reserva por plazo de un producto con lotes (D-303 permite los dos descuentos). |
| M42 no relee al final | La reserva con la que se confirma no queda "Confirmada" en memoria. | **Hueco.** Las pruebas leen el estado de la base, nunca de la reserva con la que se confirmó. |
| D03 no actualiza el estado | Al terminarse los lotes, el descuento por expiración no actualiza su estado. | **Hueco.** Ninguna prueba termina los lotes en la anticipación. |
| F01 otro mensaje sin método | Cambia el mensaje cuando falta el método de pago. | **Hueco.** Ninguna prueba envía Aceptar sin método. |
| V05 Aceptar no controla la confirmación | Aceptar no vuelve a controlar el stock ni si la reserva quedó obsoleta. | **Hueco.** Ninguna prueba cambia la reserva con la ventana abierta y toca Aceptar. |
| V06 Volver no controla la confirmación | Lo mismo con Volver. | **Hueco.** |
| V15 el error del modelo como falla | El rechazo del modelo al registrar se trata como una falla inesperada. | **Hueco.** Ninguna prueba llega a ese rechazo (línea 235 de la vista, sin cubrir): la vista controla antes lo mismo. Si la reserva cambia entre los dos controles, se mostraría "No se pudo confirmar la reserva. Intente nuevamente." y se anunciaría una falla. |
| V16 sin el anuncio de la falla | El anuncio de la falla pierde su detalle. | **Hueco.** CP-979 no verifica el detalle del anuncio. |
| V23 sin el registro de la falla | La falla inesperada no queda en el registro del sistema. | **Hueco.** Ninguna prueba lo verifica. |
| M04 el stock justo no alcanza | Rechaza la confirmación cuando el stock es justo lo pedido. | **Hueco** (en el primer análisis se lo tomó por equivalente, por error: el razonamiento de los lotes vale solo para los productos con lotes). Ninguna prueba confirma un producto sin lotes con el stock justo, por ejemplo RVA-00000001 con TOR001 en 2. |
| P03, P04, P05, P06, P07, P08, P09, P12 | En la ventana: el nombre de la casilla, "Confirmar cobro" deshabilitado al abrirse y habilitado por la casilla, la dirección de cada botón, el método oculto en el paso del cobro y el bloqueo del botón al tocarlo. | **Huecos.** Las pruebas envían los pedidos armados a mano, sin leer de la ventana qué envía cada botón. La prueba del botón deshabilitado encontraba la palabra en otro atributo (`hx-disabled-elt`). |

### 2.2 Equivalentes

| Mutante | Por qué no se puede detectar |
|---|---|
| M05 no suma los items del mismo producto | Los lotes de un producto suman exactamente su stock (`asociar_lotes`) y una reserva tiene items de un solo descuento. Dos items del mismo producto solo existen en una reserva por expiración, y cada uno ya se controla contra su lote. |
| M09 el lote que no existe alcanza | Ver la mutación 29: todo lo que elimina un lote revisa las reservas y cancela en ese momento las que lo usaban, y la confirmación controla el estado antes que el stock. |
| V07 Confirmar cobro no controla la confirmación | El modelo hace los mismos controles al registrar, y el aviso sale igual. |
| V11 Volver sin rearmar el formulario | Con el formulario válido la ventana del método se ve igual. Por decisión del autor se quitaron esas dos líneas del código. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/primera10c/`).
