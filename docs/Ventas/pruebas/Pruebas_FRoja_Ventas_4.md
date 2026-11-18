# Pruebas — Fase roja 4 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 27/10/2026 |
| **Módulo** | Gestión de ventas: paso 1, modelo |
| **Pruebas** | `apps/ventas/tests/test_models.py` (CP-558 a CP-590) |
| **Documento de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_3.md](Pruebas_FRoja_Ventas_3.md) |
| **Cambios en el proyecto** | **Ninguno.** Se ejecutó en la copia de las fases rojas 2 y 3. |

---

## 1. Motivo

La verificación por mutación del paso 1 ([Pruebas_Mutacion_Ventas_1.md](Pruebas_Mutacion_Ventas_1.md)) mostró tres borrados de D-320 que ningún caso verificaba. El autor aprobó dos casos nuevos:

- **CP-589:** no se borran el cliente de una venta (sin reservas que lo protejan) ni el item de la reserva de un item de la venta.
- **CP-590:** no se borra el descuento de un item de la reserva.

Además, a pedido del autor, las pruebas y su documento dicen "item" en lugar de "renglón", también en los nombres de las clases, las funciones y los fixtures de las pruebas (por ejemplo, `TestItemDeVenta`, `nuevo_item`, `datos_item`). No cambia lo que verifica ningún caso. Los registros anteriores conservan los nombres con los que se ejecutaron.

## 2. Método

Igual que en las fases rojas 2 y 3: las pruebas se ejecutaron contra el **esqueleto** de la copia (las cinco clases con sus atributos y sin ninguna regla, con las relaciones que se borran en cascada).

**Ejecución** (en la copia): `pytest apps/ventas/tests --create-db`.

## 3. Resumen

| Dato | Valor |
|---|---|
| Casos ejecutados | **272** (33 CP) |
| Fallaron | **198** |
| Pasaron | **74** |

| Error obtenido | Casos |
|---|---|
| `DID NOT RAISE ValidationError` | 136 |
| `DID NOT RAISE IntegrityError` | 54 |
| `DID NOT RAISE ProtectedError` | 6 |
| `assert None == ...` (código siguiente) | 2 |

Los 3 casos nuevos fallan por su regla (`DID NOT RAISE ProtectedError`): en el esqueleto, borrar el cliente, el item de la reserva o el descuento no se impide. El resto da igual que en la fase roja 3. Ninguna prueba falla por un error propio.

## 4. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-558 | `TestVenta::test_guarda_sus_datos` | PASÓ | — |
| CP-559 | `TestVenta::test_con_cliente` | PASÓ | — |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios0-cod_venta]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios1-usuario]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios2-fecha_hora]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios3-metodo_de_pago]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios4-estado]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios5-subtotal]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios6-descuento_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios7-precio_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios8-ganancia]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios9-perdida]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios10-cod_venta]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios11-comentario]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios12-notas_anulacion]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-560 | `TestVenta::test_comentario_de_200` | PASÓ | — |
| CP-561 | `TestVenta::test_opciones_invalidas[cambios0-metodo_de_pago]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-561 | `TestVenta::test_opciones_invalidas[cambios1-estado]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-561 | `TestVenta::test_opciones_invalidas[cambios2-razon_anulacion]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-561 | `TestVenta::test_opciones_validas` | PASÓ | — |
| CP-562 | `TestVenta::test_importe_negativo[subtotal]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-562 | `TestVenta::test_importe_negativo[descuento_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-562 | `TestVenta::test_importe_negativo[precio_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-562 | `TestVenta::test_importe_negativo[ganancia]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-562 | `TestVenta::test_importe_negativo[perdida]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-562 | `TestVenta::test_importe_negativo_en_la_base[subtotal]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-562 | `TestVenta::test_importe_negativo_en_la_base[descuento_total]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-562 | `TestVenta::test_importe_negativo_en_la_base[precio_total]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-562 | `TestVenta::test_importe_negativo_en_la_base[ganancia]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-562 | `TestVenta::test_importe_negativo_en_la_base[perdida]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-562 | `TestVenta::test_importes_en_cero` | PASÓ | — |
| CP-563 | `TestVenta::test_razon_y_notas_segun_el_estado[anulada_sin_razon]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-563 | `TestVenta::test_razon_y_notas_segun_el_estado[anulada_razon_vacia]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-563 | `TestVenta::test_razon_y_notas_segun_el_estado[exitosa_con_razon]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-563 | `TestVenta::test_razon_y_notas_segun_el_estado[exitosa_con_notas]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-563 | `TestVenta::test_razon_y_notas_en_la_base[anulada_sin_razon]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-563 | `TestVenta::test_razon_y_notas_en_la_base[anulada_razon_vacia]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-563 | `TestVenta::test_razon_y_notas_en_la_base[exitosa_con_razon]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-563 | `TestVenta::test_razon_y_notas_en_la_base[exitosa_con_notas]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-563 | `TestVenta::test_razon_notas_y_comentario_validos[devolucion_sin_notas]` | PASÓ | — |
| CP-563 | `TestVenta::test_razon_notas_y_comentario_validos[otro_con_notas_y_comentario]` | PASÓ | — |
| CP-563 | `TestVenta::test_razon_notas_y_comentario_validos[exitosa_con_comentario]` | PASÓ | — |
| CP-564 | `TestVenta::test_codigo_unico` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-565 | `TestVenta::test_una_venta_por_reserva` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-566 | `TestCodigoSiguiente::test_primer_codigo` | FALLÓ | `AssertionError: assert None == 'VTA-00000001'` |
| CP-567 | `TestCodigoSiguiente::test_el_mas_alto_mas_uno` | FALLÓ | `AssertionError: assert None == 'VTA-00000005'` |
| CP-568 | `TestItemDeVenta::test_guarda_sus_datos` | PASÓ | — |
| CP-568 | `TestItemDeVenta::test_nombre_de_100` | PASÓ | — |
| CP-569 | `TestReglasDeLosItems::test_sin_descuento[venta]` | PASÓ | — |
| CP-569 | `TestReglasDeLosItems::test_sin_descuento[reserva]` | PASÓ | — |
| CP-569 | `TestReglasDeLosItems::test_sin_descuento_no_queda_vacio[venta-porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-569 | `TestReglasDeLosItems::test_sin_descuento_no_queda_vacio[venta-descuento_monto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-569 | `TestReglasDeLosItems::test_sin_descuento_no_queda_vacio[reserva-porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-569 | `TestReglasDeLosItems::test_sin_descuento_no_queda_vacio[reserva-descuento_monto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_sin_venta_o_sin_reserva[venta]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_sin_venta_o_sin_reserva[reserva]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[venta-cambios0-producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[venta-cambios1-cantidad]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[venta-cambios2-precio_unit]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[venta-cambios3-sub_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[venta-cambios4-precio_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[venta-cambios5-nombre_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[venta-cambios6-cod_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[venta-cambios7-tipo_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[venta-cambios8-nombre_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[venta-cambios9-cod_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[venta-cambios10-tipo_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[reserva-cambios0-producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[reserva-cambios1-cantidad]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[reserva-cambios2-precio_unit]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[reserva-cambios3-sub_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[reserva-cambios4-precio_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[reserva-cambios5-nombre_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[reserva-cambios6-cod_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[reserva-cambios7-tipo_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[reserva-cambios8-nombre_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[reserva-cambios9-cod_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestReglasDeLosItems::test_datos_obligatorios_y_largos[reserva-cambios10-tipo_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos[venta-cambios0-cantidad]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos[venta-cambios1-cantidad]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos[venta-cambios2-porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos[venta-cambios3-porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos[venta-cambios4-precio_unit]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos[venta-cambios5-sub_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos[venta-cambios6-descuento_monto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos[venta-cambios7-precio_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos[reserva-cambios0-cantidad]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos[reserva-cambios1-cantidad]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos[reserva-cambios2-porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos[reserva-cambios3-porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos[reserva-cambios4-precio_unit]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos[reserva-cambios5-sub_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos[reserva-cambios6-descuento_monto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos[reserva-cambios7-precio_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos_en_la_base[venta-cantidad_0]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos_en_la_base[venta-cantidad_-1]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos_en_la_base[venta-precio_unit]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos_en_la_base[venta-sub_total]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos_en_la_base[venta-monto]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos_en_la_base[venta-precio_total]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos_en_la_base[reserva-cantidad_0]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos_en_la_base[reserva-cantidad_-1]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos_en_la_base[reserva-precio_unit]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos_en_la_base[reserva-sub_total]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos_en_la_base[reserva-monto]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-571 | `TestReglasDeLosItems::test_valores_invalidos_en_la_base[reserva-precio_total]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-571 | `TestReglasDeLosItems::test_valores_limite_validos[venta-cantidad_1]` | PASÓ | — |
| CP-571 | `TestReglasDeLosItems::test_valores_limite_validos[venta-importes_en_cero]` | PASÓ | — |
| CP-571 | `TestReglasDeLosItems::test_valores_limite_validos[reserva-cantidad_1]` | PASÓ | — |
| CP-571 | `TestReglasDeLosItems::test_valores_limite_validos[reserva-importes_en_cero]` | PASÓ | — |
| CP-572 | `TestReglasDeLosItems::test_decimales_invalidos[venta-tornillo-1.5]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-572 | `TestReglasDeLosItems::test_decimales_invalidos[venta-cemento-1.5]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-572 | `TestReglasDeLosItems::test_decimales_invalidos[venta-cable_fraccionado-1.5]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-572 | `TestReglasDeLosItems::test_decimales_invalidos[venta-cemento_fraccionado-1.255]` | PASÓ | — |
| CP-572 | `TestReglasDeLosItems::test_decimales_invalidos[reserva-tornillo-1.5]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-572 | `TestReglasDeLosItems::test_decimales_invalidos[reserva-cemento-1.5]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-572 | `TestReglasDeLosItems::test_decimales_invalidos[reserva-cable_fraccionado-1.5]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-572 | `TestReglasDeLosItems::test_decimales_invalidos[reserva-cemento_fraccionado-1.255]` | PASÓ | — |
| CP-572 | `TestReglasDeLosItems::test_decimales_validos[venta-tornillo-2]` | PASÓ | — |
| CP-572 | `TestReglasDeLosItems::test_decimales_validos[venta-cemento-2]` | PASÓ | — |
| CP-572 | `TestReglasDeLosItems::test_decimales_validos[venta-cemento_fraccionado-1.25]` | PASÓ | — |
| CP-572 | `TestReglasDeLosItems::test_decimales_validos[venta-cemento_fraccionado-2]` | PASÓ | — |
| CP-572 | `TestReglasDeLosItems::test_decimales_validos[reserva-tornillo-2]` | PASÓ | — |
| CP-572 | `TestReglasDeLosItems::test_decimales_validos[reserva-cemento-2]` | PASÓ | — |
| CP-572 | `TestReglasDeLosItems::test_decimales_validos[reserva-cemento_fraccionado-1.25]` | PASÓ | — |
| CP-572 | `TestReglasDeLosItems::test_decimales_validos[reserva-cemento_fraccionado-2]` | PASÓ | — |
| CP-573 | `TestItemDeVenta::test_un_item_de_venta_por_item_de_reserva` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-574 | `TestItemDeVenta::test_borrados` | FALLÓ | `Failed: DID NOT RAISE ProtectedError` |
| CP-575 | `TestReserva::test_guarda_sus_datos` | PASÓ | — |
| CP-576 | `TestReserva::test_datos_y_opciones_invalidos[cambios0-cliente]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-576 | `TestReserva::test_datos_y_opciones_invalidos[cambios1-cod_reserva]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-576 | `TestReserva::test_datos_y_opciones_invalidos[cambios2-fecha_hora]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-576 | `TestReserva::test_datos_y_opciones_invalidos[cambios3-precio_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-576 | `TestReserva::test_datos_y_opciones_invalidos[cambios4-estado]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-576 | `TestReserva::test_datos_y_opciones_invalidos[cambios5-estado]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-576 | `TestReserva::test_datos_y_opciones_invalidos[cambios6-precio_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-576 | `TestReserva::test_precio_negativo_en_la_base` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-576 | `TestReserva::test_codigo_unico` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-576 | `TestReserva::test_estados_validos` | PASÓ | — |
| CP-576 | `TestReserva::test_precio_cero` | PASÓ | — |
| CP-577 | `TestItemDeReserva::test_guarda_sus_datos` | PASÓ | — |
| CP-578 | `TestItemDeReserva::test_borrados` | FALLÓ | `Failed: DID NOT RAISE ProtectedError` |
| CP-579 | `TestHistorialDeDescuentos::test_guarda_sus_datos` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios0-descuento]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios1-venta]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios2-nombre_descuento]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios3-fecha_hora_registro]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios4-tipo_descuento]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios5-nombre_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios6-cod_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios7-porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios8-cant_vendida]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios9-nombre_descuento]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios10-nombre_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios11-cod_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios12-tipo_descuento]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios13-porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios14-porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios15-cant_vendida]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-580 | `TestHistorialDeDescuentos::test_valores_invalidos_en_la_base[porcentaje_0]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-580 | `TestHistorialDeDescuentos::test_valores_invalidos_en_la_base[porcentaje_100]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-580 | `TestHistorialDeDescuentos::test_valores_invalidos_en_la_base[cantidad_0]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-580 | `TestHistorialDeDescuentos::test_porcentajes_limite_validos[1]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_porcentajes_limite_validos[99]` | PASÓ | — |
| CP-581 | `TestHistorialDeDescuentos::test_protege_su_descuento_y_su_venta` | FALLÓ | `Failed: DID NOT RAISE ProtectedError` |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_invalido[hola]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_invalido[VTA-1]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_invalido[VTA-000000001]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_invalido[VTA-0000000A]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_invalido[vta-00000001]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_invalido[RVA-00000001]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_invalido[ VTA-00000001]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_invalido[VTA-00000001\n]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_reserva_invalido[hola]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_reserva_invalido[RVA-0000001]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_reserva_invalido[VTA-00000001]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_reserva_invalido[RVA-00000001\n]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_valido[VTA-00000001]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_valido[VTA-99999999]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_reserva_valido[RVA-00000001]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_reserva_valido[RVA-99999999]` | PASÓ | — |
| CP-583 | `TestReglasDeLosItems::test_importes_que_no_cuadran[venta-subtotal]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-583 | `TestReglasDeLosItems::test_importes_que_no_cuadran[venta-monto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-583 | `TestReglasDeLosItems::test_importes_que_no_cuadran[venta-total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-583 | `TestReglasDeLosItems::test_importes_que_no_cuadran[venta-total_sin_restar]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-583 | `TestReglasDeLosItems::test_importes_que_no_cuadran[venta-subtotal_redondeo]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-583 | `TestReglasDeLosItems::test_importes_que_no_cuadran[venta-monto_redondeo]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-583 | `TestReglasDeLosItems::test_importes_que_no_cuadran[reserva-subtotal]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-583 | `TestReglasDeLosItems::test_importes_que_no_cuadran[reserva-monto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-583 | `TestReglasDeLosItems::test_importes_que_no_cuadran[reserva-total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-583 | `TestReglasDeLosItems::test_importes_que_no_cuadran[reserva-total_sin_restar]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-583 | `TestReglasDeLosItems::test_importes_que_no_cuadran[reserva-subtotal_redondeo]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-583 | `TestReglasDeLosItems::test_importes_que_no_cuadran[reserva-monto_redondeo]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-583 | `TestReglasDeLosItems::test_importes_que_cuadran[venta-con_verano]` | PASÓ | — |
| CP-583 | `TestReglasDeLosItems::test_importes_que_cuadran[venta-subtotal_redondeo]` | PASÓ | — |
| CP-583 | `TestReglasDeLosItems::test_importes_que_cuadran[venta-monto_redondeo]` | PASÓ | — |
| CP-583 | `TestReglasDeLosItems::test_importes_que_cuadran[reserva-con_verano]` | PASÓ | — |
| CP-583 | `TestReglasDeLosItems::test_importes_que_cuadran[reserva-subtotal_redondeo]` | PASÓ | — |
| CP-583 | `TestReglasDeLosItems::test_importes_que_cuadran[reserva-monto_redondeo]` | PASÓ | — |
| CP-584 | `TestReglasDeLosItems::test_importes_que_no_cuadran_en_la_base[venta-subtotal]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-584 | `TestReglasDeLosItems::test_importes_que_no_cuadran_en_la_base[venta-monto]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-584 | `TestReglasDeLosItems::test_importes_que_no_cuadran_en_la_base[venta-total]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-584 | `TestReglasDeLosItems::test_importes_que_no_cuadran_en_la_base[venta-total_sin_restar]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-584 | `TestReglasDeLosItems::test_importes_que_no_cuadran_en_la_base[venta-subtotal_redondeo]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-584 | `TestReglasDeLosItems::test_importes_que_no_cuadran_en_la_base[venta-monto_redondeo]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-584 | `TestReglasDeLosItems::test_importes_que_no_cuadran_en_la_base[reserva-subtotal]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-584 | `TestReglasDeLosItems::test_importes_que_no_cuadran_en_la_base[reserva-monto]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-584 | `TestReglasDeLosItems::test_importes_que_no_cuadran_en_la_base[reserva-total]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-584 | `TestReglasDeLosItems::test_importes_que_no_cuadran_en_la_base[reserva-total_sin_restar]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-584 | `TestReglasDeLosItems::test_importes_que_no_cuadran_en_la_base[reserva-subtotal_redondeo]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-584 | `TestReglasDeLosItems::test_importes_que_no_cuadran_en_la_base[reserva-monto_redondeo]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-584 | `TestReglasDeLosItems::test_importes_que_cuadran_en_la_base[venta-con_verano]` | PASÓ | — |
| CP-584 | `TestReglasDeLosItems::test_importes_que_cuadran_en_la_base[venta-subtotal_redondeo]` | PASÓ | — |
| CP-584 | `TestReglasDeLosItems::test_importes_que_cuadran_en_la_base[venta-monto_redondeo]` | PASÓ | — |
| CP-584 | `TestReglasDeLosItems::test_importes_que_cuadran_en_la_base[reserva-con_verano]` | PASÓ | — |
| CP-584 | `TestReglasDeLosItems::test_importes_que_cuadran_en_la_base[reserva-subtotal_redondeo]` | PASÓ | — |
| CP-584 | `TestReglasDeLosItems::test_importes_que_cuadran_en_la_base[reserva-monto_redondeo]` | PASÓ | — |
| CP-585 | `TestReglasDeLosItems::test_descuento_y_porcentaje_invalidos[venta-sin_descuento_20]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-585 | `TestReglasDeLosItems::test_descuento_y_porcentaje_invalidos[venta-verano_0]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-585 | `TestReglasDeLosItems::test_descuento_y_porcentaje_invalidos[venta-verano_-1]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-585 | `TestReglasDeLosItems::test_descuento_y_porcentaje_invalidos[venta-verano_100]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-585 | `TestReglasDeLosItems::test_descuento_y_porcentaje_invalidos[reserva-sin_descuento_20]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-585 | `TestReglasDeLosItems::test_descuento_y_porcentaje_invalidos[reserva-verano_0]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-585 | `TestReglasDeLosItems::test_descuento_y_porcentaje_invalidos[reserva-verano_-1]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-585 | `TestReglasDeLosItems::test_descuento_y_porcentaje_invalidos[reserva-verano_100]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-585 | `TestReglasDeLosItems::test_porcentajes_limite_con_descuento[venta-verano_1]` | PASÓ | — |
| CP-585 | `TestReglasDeLosItems::test_porcentajes_limite_con_descuento[venta-verano_99]` | PASÓ | — |
| CP-585 | `TestReglasDeLosItems::test_porcentajes_limite_con_descuento[reserva-verano_1]` | PASÓ | — |
| CP-585 | `TestReglasDeLosItems::test_porcentajes_limite_con_descuento[reserva-verano_99]` | PASÓ | — |
| CP-586 | `TestVenta::test_total_distinto_de_subtotal_menos_descuento[5000]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-586 | `TestVenta::test_total_distinto_de_subtotal_menos_descuento[899,99]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-586 | `TestVenta::test_total_distinto_de_subtotal_menos_descuento[sin_restar]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-586 | `TestVenta::test_total_igual_a_subtotal_menos_descuento` | PASÓ | — |
| CP-587 | `TestVenta::test_ganancia_y_perdida_invalidas[ganancia_y_perdida]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-587 | `TestVenta::test_ganancia_y_perdida_invalidas[anulada_con_ganancia]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-587 | `TestVenta::test_ganancia_y_perdida_invalidas[devolucion_con_perdida]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-587 | `TestVenta::test_ganancia_y_perdida_validas[exitosa_con_perdida]` | PASÓ | — |
| CP-587 | `TestVenta::test_ganancia_y_perdida_validas[exitosa_con_ganancia]` | PASÓ | — |
| CP-587 | `TestVenta::test_ganancia_y_perdida_validas[devolucion]` | PASÓ | — |
| CP-587 | `TestVenta::test_ganancia_y_perdida_validas[defectuosa]` | PASÓ | — |
| CP-587 | `TestVenta::test_ganancia_y_perdida_validas[otro]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_invalidas_de_la_venta[metodo_tarjeta]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_invalidas_de_la_venta[metodo_vacio]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_invalidas_de_la_venta[estado_pendiente]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_invalidas_de_la_venta[estado_vacio]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_invalidas_de_la_venta[razon_reembolso]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_validas_de_la_venta[mercado_pago]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_validas_de_la_venta[efectivo]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_validas_de_la_venta[exitosa]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_validas_de_la_venta[devolucion]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_validas_de_la_venta[defectuosa]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_validas_de_la_venta[otro]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_estado_invalido_de_la_reserva[Exitosa]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-588 | `TestOpcionesEnLaBase::test_estado_invalido_de_la_reserva[]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-588 | `TestOpcionesEnLaBase::test_estados_validos_de_la_reserva[Pendiente]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_estados_validos_de_la_reserva[Confirmada]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_estados_validos_de_la_reserva[Anulada]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipo_de_producto_invalido[venta-Granel]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-588 | `TestOpcionesEnLaBase::test_tipo_de_producto_invalido[venta-]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-588 | `TestOpcionesEnLaBase::test_tipo_de_producto_invalido[reserva-Granel]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-588 | `TestOpcionesEnLaBase::test_tipo_de_producto_invalido[reserva-]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-588 | `TestOpcionesEnLaBase::test_tipos_de_producto_validos[venta-Empaquetado]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipos_de_producto_validos[venta-Fraccionado]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipos_de_producto_validos[reserva-Empaquetado]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipos_de_producto_validos[reserva-Fraccionado]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipo_de_descuento_invalido[Temporada]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-588 | `TestOpcionesEnLaBase::test_tipo_de_descuento_invalido[]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-588 | `TestOpcionesEnLaBase::test_tipos_de_descuento_validos[Plazo]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipos_de_descuento_validos[Expiraci\xf3n]` | PASÓ | — |
| CP-589 | `TestItemDeVenta::test_no_se_borra_el_cliente_de_una_venta` | FALLÓ | `Failed: DID NOT RAISE ProtectedError` |
| CP-589 | `TestItemDeVenta::test_no_se_borra_el_item_de_reserva_de_un_item_de_venta` | FALLÓ | `Failed: DID NOT RAISE ProtectedError` |
| CP-590 | `TestItemDeReserva::test_no_se_borra_el_descuento_de_un_item_de_reserva` | FALLÓ | `Failed: DID NOT RAISE ProtectedError` |

**Próximo paso:** la fase verde, con la implementación ya aplicada (IMPL-080), que tiene esos borrados protegidos.
