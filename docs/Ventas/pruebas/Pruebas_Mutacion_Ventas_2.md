# Pruebas: verificación por mutación, Ventas, ejecución 2

| | |
|---|---|
| **Fecha** | 27/10/2026 |
| **Módulo** | Gestión de ventas: paso 1, modelo |
| **Pruebas** | `apps/ventas/tests/test_models.py` (CP-558 a CP-590) |
| **Fase verde** | [Pruebas_FVerde_Ventas_2.md](Pruebas_FVerde_Ventas_2.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Ventas_1.md](Pruebas_Mutacion_Ventas_1.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

El mismo de la verificación 1, con las mismas 86 mutaciones sobre `apps/ventas/models.py`, ahora con CP-589 y CP-590. La única diferencia está en M06: la condición que mutaba ya no existe, porque el autor aprobó quitarla por redundante. M06 ahora rompe otra parte de la misma restricción: la base acepta una venta anulada sin razón.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | la base acepta cualquier método de pago | CP-588 | `test_opciones_invalidas_de_la_venta[metodo_tarjeta]`, `test_opciones_invalidas_de_la_venta[metodo_vacio]` | Detectada |
| M02 | la base acepta cualquier estado de la venta | CP-588 | `test_opciones_invalidas_de_la_venta[estado_pendiente]`, `test_opciones_invalidas_de_la_venta[estado_vacio]` | Detectada |
| M03 | la base acepta cualquier razón de anulación | CP-588 | `test_opciones_invalidas_de_la_venta[razon_reembolso]`, `test_razon_y_notas_en_la_base[anulada_razon_vacia]` | Detectada |
| M04 | la base acepta importes negativos en la venta | CP-562 | `test_importe_negativo_en_la_base[descuento_total]`, `test_importe_negativo_en_la_base[ganancia]` y 3 más | Detectada |
| M05 | la base no controla la razón y las notas según el estado | CP-563 | `test_razon_y_notas_en_la_base[anulada_sin_razon]`, `test_razon_y_notas_en_la_base[exitosa_con_notas]` y 1 más | Detectada |
| M06 | la base acepta una venta anulada sin razón | CP-563 | `test_razon_y_notas_en_la_base[anulada_sin_razon]` | Detectada |
| M07 | la base no controla el total de la venta | CP-586 | `test_total_distinto_de_subtotal_menos_descuento[5000]`, `test_total_distinto_de_subtotal_menos_descuento[899,99]` y 1 más | Detectada |
| M08 | la base acepta ganancia y pérdida a la vez | CP-587 | `test_ganancia_y_perdida_invalidas[ganancia_y_perdida]` | Detectada |
| M09 | la regla de la venta anulada usa «y» en lugar de «o» | CP-587 | `test_el_mas_alto_mas_uno`, `test_codigo_de_venta_invalido[ VTA-00000001]` y 201 más | Detectada |
| M10 | la base acepta una venta anulada con ganancia | CP-587 | `test_ganancia_y_perdida_invalidas[anulada_con_ganancia]` | Detectada |
| M11 | la base acepta una devolución con pérdida | CP-587 | `test_ganancia_y_perdida_invalidas[devolucion_con_perdida]` | Detectada |
| M12 | la base acepta un código de venta sin formato | CP-582 | `test_codigo_de_venta_invalido[ VTA-00000001]`, `test_codigo_de_venta_invalido[RVA-00000001]` y 6 más | Detectada |
| M13 | la validación acepta un salto de línea al final del código de venta | CP-582 | `test_codigo_de_venta_invalido[VTA-00000001\n]` | Detectada |
| M14 | la validación acepta algo antes del código de venta | CP-582 | `test_codigo_de_venta_invalido[ VTA-00000001]` | Detectada |
| M15 | la validación no exige la razón en una venta anulada | CP-563 | `test_razon_y_notas_segun_el_estado[anulada_razon_vacia]`, `test_razon_y_notas_segun_el_estado[anulada_sin_razon]` | Detectada |
| M16 | la validación acepta razón en una venta exitosa | CP-563 | `test_razon_y_notas_segun_el_estado[exitosa_con_razon]` | Detectada |
| M17 | la validación acepta notas en una venta exitosa | CP-563 | `test_razon_y_notas_segun_el_estado[exitosa_con_notas]` | Detectada |
| M18 | la validación no controla el total de la venta | CP-586 | `test_total_distinto_de_subtotal_menos_descuento[5000]`, `test_total_distinto_de_subtotal_menos_descuento[899,99]` y 1 más | Detectada |
| M19 | la validación acepta ganancia y pérdida a la vez | CP-587 | `test_ganancia_y_perdida_invalidas[ganancia_y_perdida]` | Detectada |
| M20 | la validación acepta una venta anulada con ganancia | CP-587 | `test_ganancia_y_perdida_invalidas[anulada_con_ganancia]` | Detectada |
| M21 | la validación acepta una devolución con pérdida | CP-587 | `test_ganancia_y_perdida_invalidas[devolucion_con_perdida]` | Detectada |
| M22 | ganancia y pérdida a la vez se informa en la ganancia | CP-587 | `test_ganancia_y_perdida_invalidas[ganancia_y_perdida]` | Detectada |
| M23 | el importe negativo de la venta no se valida | CP-562 | `test_descuento_y_porcentaje_invalidos[reserva-verano_-1]`, `test_descuento_y_porcentaje_invalidos[venta-verano_-1]` y 6 más | Detectada |
| M24 | se puede borrar el cajero de una venta | CP-574 | `test_borrados` | Detectada |
| M25 | se puede borrar el cliente de una venta | CP-589 | `test_no_se_borra_el_cliente_de_una_venta` | Detectada |
| M26 | se puede borrar la reserva de una venta | CP-574 | `test_borrados` | Detectada |
| M27 | una reserva puede generar varias ventas | CP-565 | `test_una_venta_por_reserva` | Detectada |
| M28 | el código de la venta no es único | CP-564 | `test_codigo_unico` | Detectada |
| M29 | el código siguiente sale de la venta más reciente por fecha | CP-567 | `test_el_mas_alto_mas_uno` | Detectada |
| M30 | el código siguiente suma 2 | CP-567 | `test_el_mas_alto_mas_uno` | Detectada |
| M31 | el primer código es el 0 | CP-566 | `test_primer_codigo` | Detectada |
| M32 | la base acepta cualquier estado de la reserva | CP-588 | `test_estado_invalido_de_la_reserva[Exitosa]`, `test_estado_invalido_de_la_reserva[]` | Detectada |
| M33 | la base acepta un precio negativo en la reserva | CP-576 | `test_precio_negativo_en_la_base` | Detectada |
| M34 | la base acepta un código de reserva sin formato | CP-582 | `test_codigo_de_reserva_invalido[RVA-00000001\n]`, `test_codigo_de_reserva_invalido[RVA-0000001]` y 2 más | Detectada |
| M35 | la validación acepta un salto de línea al final del código de reserva | CP-582 | `test_codigo_de_reserva_invalido[RVA-00000001\n]` | Detectada |
| M36 | se puede borrar el cliente de una reserva | CP-578 | `test_borrados` | Detectada |
| M37 | el código de la reserva no es único | CP-576 | `test_codigo_unico` | Detectada |
| M38 | item de la reserva: la base acepta cualquier tipo de producto | CP-588 | `test_tipo_de_producto_invalido[reserva-Granel]`, `test_tipo_de_producto_invalido[reserva-]` | Detectada |
| M39 | item de la reserva: la base acepta cantidad 0 | CP-571 | `test_valores_invalidos_en_la_base[reserva-cantidad_0]` | Detectada |
| M40 | item de la reserva: la base no relaciona descuento y porcentaje | CP-585 | `test_descuento_y_porcentaje_invalidos[reserva-sin_descuento_20]`, `test_descuento_y_porcentaje_invalidos[reserva-verano_0]` y 1 más | Detectada |
| M41 | item de la reserva: la base acepta porcentaje 0 con descuento | CP-585 | `test_descuento_y_porcentaje_invalidos[reserva-verano_0]` | Detectada |
| M42 | item de la reserva: la base acepta importes negativos | CP-571 | `test_valores_invalidos_en_la_base[reserva-precio_unit]` | Detectada |
| M43 | item de la reserva: la base no controla el subtotal | CP-584 | `test_importes_que_no_cuadran_en_la_base[reserva-subtotal]`, `test_importes_que_no_cuadran_en_la_base[reserva-subtotal_redondeo]` | Detectada |
| M44 | item de la reserva: la base no controla el monto del descuento | CP-584 | `test_importes_que_no_cuadran_en_la_base[reserva-monto]`, `test_importes_que_no_cuadran_en_la_base[reserva-monto_redondeo]` | Detectada |
| M45 | item de la reserva: la base no controla el total | CP-584 | `test_importes_que_no_cuadran_en_la_base[reserva-total]`, `test_importes_que_no_cuadran_en_la_base[reserva-total_sin_restar]` | Detectada |
| M46 | item de la reserva: decimales en cualquier fraccionado | CP-572 | `test_decimales_invalidos[reserva-cable_fraccionado-1.5]` | Detectada |
| M47 | item de la reserva: decimales en cualquier producto por peso | CP-572 | `test_decimales_invalidos[reserva-cemento-1.5]` | Detectada |
| M48 | item de la reserva: la validación acepta porcentaje sin descuento | CP-585 | `test_descuento_y_porcentaje_invalidos[reserva-sin_descuento_20]` | Detectada |
| M49 | item de la reserva: la validación acepta porcentaje 0 con descuento | CP-585 | `test_descuento_y_porcentaje_invalidos[reserva-verano_0]` | Detectada |
| M50 | item de la reserva: el subtotal se redondea al par más cercano | CP-583 | `test_importes_que_cuadran[reserva-subtotal_redondeo]`, `test_importes_que_no_cuadran[reserva-subtotal_redondeo]` | Detectada |
| M51 | item de la reserva: el monto se redondea al par más cercano | CP-583 | `test_importes_que_cuadran[reserva-monto_redondeo]`, `test_importes_que_no_cuadran[reserva-monto_redondeo]` | Detectada |
| M52 | item de la reserva: la validación no controla el subtotal | CP-583 | `test_importes_que_no_cuadran[reserva-subtotal]`, `test_importes_que_no_cuadran[reserva-subtotal_redondeo]` | Detectada |
| M53 | item de la reserva: la validación no controla el monto | CP-583 | `test_importes_que_no_cuadran[reserva-monto]`, `test_importes_que_no_cuadran[reserva-monto_redondeo]` | Detectada |
| M54 | item de la reserva: la validación no controla el total | CP-583 | `test_importes_que_no_cuadran[reserva-total]`, `test_importes_que_no_cuadran[reserva-total_sin_restar]` | Detectada |
| M55 | item de la reserva: se puede borrar el producto | CP-578 | `test_borrados` | Detectada |
| M56 | item de la reserva: se puede borrar el descuento | CP-590 | `test_no_se_borra_el_descuento_de_un_item_de_reserva` | Detectada |
| M57 | item de la reserva: no se borra con su venta o su reserva | CP-578 | `test_borrados` | Detectada |
| M58 | item de la venta: la base acepta cualquier tipo de producto | CP-588 | `test_tipo_de_producto_invalido[venta-Granel]`, `test_tipo_de_producto_invalido[venta-]` | Detectada |
| M59 | item de la venta: la base acepta cantidad 0 | CP-571 | `test_valores_invalidos_en_la_base[venta-cantidad_0]` | Detectada |
| M60 | item de la venta: la base no relaciona descuento y porcentaje | CP-585 | `test_descuento_y_porcentaje_invalidos[venta-sin_descuento_20]`, `test_descuento_y_porcentaje_invalidos[venta-verano_0]` y 1 más | Detectada |
| M61 | item de la venta: la base acepta porcentaje 0 con descuento | CP-585 | `test_descuento_y_porcentaje_invalidos[venta-verano_0]` | Detectada |
| M62 | item de la venta: la base acepta importes negativos | CP-571 | `test_valores_invalidos_en_la_base[venta-precio_unit]` | Detectada |
| M63 | item de la venta: la base no controla el subtotal | CP-584 | `test_importes_que_no_cuadran_en_la_base[venta-subtotal]`, `test_importes_que_no_cuadran_en_la_base[venta-subtotal_redondeo]` | Detectada |
| M64 | item de la venta: la base no controla el monto del descuento | CP-584 | `test_importes_que_no_cuadran_en_la_base[venta-monto]`, `test_importes_que_no_cuadran_en_la_base[venta-monto_redondeo]` | Detectada |
| M65 | item de la venta: la base no controla el total | CP-584 | `test_importes_que_no_cuadran_en_la_base[venta-total]`, `test_importes_que_no_cuadran_en_la_base[venta-total_sin_restar]` | Detectada |
| M66 | item de la venta: decimales en cualquier fraccionado | CP-572 | `test_decimales_invalidos[venta-cable_fraccionado-1.5]` | Detectada |
| M67 | item de la venta: decimales en cualquier producto por peso | CP-572 | `test_decimales_invalidos[venta-cemento-1.5]` | Detectada |
| M68 | item de la venta: la validación acepta porcentaje sin descuento | CP-585 | `test_descuento_y_porcentaje_invalidos[venta-sin_descuento_20]` | Detectada |
| M69 | item de la venta: la validación acepta porcentaje 0 con descuento | CP-585 | `test_descuento_y_porcentaje_invalidos[venta-verano_0]` | Detectada |
| M70 | item de la venta: el subtotal se redondea al par más cercano | CP-583 | `test_importes_que_cuadran[venta-subtotal_redondeo]`, `test_importes_que_no_cuadran[venta-subtotal_redondeo]` | Detectada |
| M71 | item de la venta: el monto se redondea al par más cercano | CP-583 | `test_importes_que_cuadran[venta-monto_redondeo]`, `test_importes_que_no_cuadran[venta-monto_redondeo]` | Detectada |
| M72 | item de la venta: la validación no controla el subtotal | CP-583 | `test_importes_que_no_cuadran[venta-subtotal]`, `test_importes_que_no_cuadran[venta-subtotal_redondeo]` | Detectada |
| M73 | item de la venta: la validación no controla el monto | CP-583 | `test_importes_que_no_cuadran[venta-monto]`, `test_importes_que_no_cuadran[venta-monto_redondeo]` | Detectada |
| M74 | item de la venta: la validación no controla el total | CP-583 | `test_importes_que_no_cuadran[venta-total]`, `test_importes_que_no_cuadran[venta-total_sin_restar]` | Detectada |
| M75 | item de la venta: se puede borrar el producto | CP-574 | `test_borrados` | Detectada |
| M76 | item de la venta: se puede borrar el descuento | CP-574 | `test_borrados` | Detectada |
| M77 | item de la venta: no se borra con su venta o su reserva | CP-574 | `test_borrados` | Detectada |
| M78 | item de la venta: se puede borrar el item de la reserva | CP-589 | `test_no_se_borra_el_item_de_reserva_de_un_item_de_venta` | Detectada |
| M79 | item de la venta: un item de reserva genera varios items de venta | CP-573 | `test_un_item_de_venta_por_item_de_reserva` | Detectada |
| M80 | la cantidad 0 no se valida | CP-571, CP-580 | `test_datos_y_valores_invalidos[cambios15-cant_vendida]`, `test_valores_invalidos[reserva-cambios0-cantidad]` y 1 más | Detectada |
| M81 | historial: la base acepta cualquier tipo de descuento | CP-588 | `test_tipo_de_descuento_invalido[Temporada]`, `test_tipo_de_descuento_invalido[]` | Detectada |
| M82 | historial: la base acepta porcentajes fuera de 1 a 99 | CP-580 | `test_valores_invalidos_en_la_base[porcentaje_0]`, `test_valores_invalidos_en_la_base[porcentaje_100]` | Detectada |
| M83 | historial: la base acepta cantidad vendida 0 | CP-580 | `test_valores_invalidos_en_la_base[cantidad_0]` | Detectada |
| M84 | historial: la validación acepta porcentaje 0 | CP-580 | `test_datos_y_valores_invalidos[cambios13-porcentaje_desc]` | Detectada |
| M85 | historial: se puede borrar su descuento | CP-581 | `test_protege_su_descuento_y_su_venta` | Detectada |
| M86 | historial: se puede borrar su venta | CP-581 | `test_protege_su_descuento_y_su_venta` | Detectada |

**86 de 86 detectadas.** Cada una la detectó un caso de su regla.

## 3. Conclusión

Los huecos de la verificación 1 quedaron cubiertos:

- M25, el cliente de una venta, lo detecta CP-589 paso 1.
- M78, el item de la reserva de un item de la venta, lo detecta CP-589 paso 2.
- M56, el descuento de un item de la reserva, lo detecta CP-590.

No sobrevive ninguna mutación.
