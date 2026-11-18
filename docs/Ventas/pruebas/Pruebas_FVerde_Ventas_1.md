# Pruebas — Fase verde 1 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 27/10/2026 |
| **Módulo** | Gestión de ventas: paso 1, modelo |
| **Pruebas** | Todas las del proyecto; detalle de CP-558 a CP-588 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_3.md](Pruebas_FRoja_Ventas_3.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-080): la app `clientes` con la clase `Cliente`; las apps `ventas` y `clientes` activadas; los modelos `Venta`, `ItemVenta`, `Reserva`, `ItemReserva` y `HistorialDescuento` con sus reglas en la validación y en la base, y `siguiente_codigo`; la migración inicial de cada app (la anterior de ventas, nunca aplicada, se reemplazó). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1541** |
| Pasaron (`.`) | **1534** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

Además: los hooks de pre-commit (black, ruff y bandit) pasan; `makemigrations --check` no detecta cambios pendientes y `manage.py check` no informa problemas. Cobertura total del proyecto: 97 %.

## 2. Casos del paso 1

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-558 | `TestVenta::test_guarda_sus_datos` | PASÓ | — |
| CP-559 | `TestVenta::test_con_cliente` | PASÓ | — |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios0-cod_venta]` | PASÓ | — |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios1-usuario]` | PASÓ | — |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios2-fecha_hora]` | PASÓ | — |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios3-metodo_de_pago]` | PASÓ | — |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios4-estado]` | PASÓ | — |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios5-subtotal]` | PASÓ | — |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios6-descuento_total]` | PASÓ | — |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios7-precio_total]` | PASÓ | — |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios8-ganancia]` | PASÓ | — |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios9-perdida]` | PASÓ | — |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios10-cod_venta]` | PASÓ | — |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios11-comentario]` | PASÓ | — |
| CP-560 | `TestVenta::test_datos_obligatorios_y_largos[cambios12-notas_anulacion]` | PASÓ | — |
| CP-560 | `TestVenta::test_comentario_de_200` | PASÓ | — |
| CP-561 | `TestVenta::test_opciones_invalidas[cambios0-metodo_de_pago]` | PASÓ | — |
| CP-561 | `TestVenta::test_opciones_invalidas[cambios1-estado]` | PASÓ | — |
| CP-561 | `TestVenta::test_opciones_invalidas[cambios2-razon_anulacion]` | PASÓ | — |
| CP-561 | `TestVenta::test_opciones_validas` | PASÓ | — |
| CP-562 | `TestVenta::test_importe_negativo[subtotal]` | PASÓ | — |
| CP-562 | `TestVenta::test_importe_negativo[descuento_total]` | PASÓ | — |
| CP-562 | `TestVenta::test_importe_negativo[precio_total]` | PASÓ | — |
| CP-562 | `TestVenta::test_importe_negativo[ganancia]` | PASÓ | — |
| CP-562 | `TestVenta::test_importe_negativo[perdida]` | PASÓ | — |
| CP-562 | `TestVenta::test_importe_negativo_en_la_base[subtotal]` | PASÓ | — |
| CP-562 | `TestVenta::test_importe_negativo_en_la_base[descuento_total]` | PASÓ | — |
| CP-562 | `TestVenta::test_importe_negativo_en_la_base[precio_total]` | PASÓ | — |
| CP-562 | `TestVenta::test_importe_negativo_en_la_base[ganancia]` | PASÓ | — |
| CP-562 | `TestVenta::test_importe_negativo_en_la_base[perdida]` | PASÓ | — |
| CP-562 | `TestVenta::test_importes_en_cero` | PASÓ | — |
| CP-563 | `TestVenta::test_razon_y_notas_segun_el_estado[anulada_sin_razon]` | PASÓ | — |
| CP-563 | `TestVenta::test_razon_y_notas_segun_el_estado[anulada_razon_vacia]` | PASÓ | — |
| CP-563 | `TestVenta::test_razon_y_notas_segun_el_estado[exitosa_con_razon]` | PASÓ | — |
| CP-563 | `TestVenta::test_razon_y_notas_segun_el_estado[exitosa_con_notas]` | PASÓ | — |
| CP-563 | `TestVenta::test_razon_y_notas_en_la_base[anulada_sin_razon]` | PASÓ | — |
| CP-563 | `TestVenta::test_razon_y_notas_en_la_base[anulada_razon_vacia]` | PASÓ | — |
| CP-563 | `TestVenta::test_razon_y_notas_en_la_base[exitosa_con_razon]` | PASÓ | — |
| CP-563 | `TestVenta::test_razon_y_notas_en_la_base[exitosa_con_notas]` | PASÓ | — |
| CP-563 | `TestVenta::test_razon_notas_y_comentario_validos[devolucion_sin_notas]` | PASÓ | — |
| CP-563 | `TestVenta::test_razon_notas_y_comentario_validos[otro_con_notas_y_comentario]` | PASÓ | — |
| CP-563 | `TestVenta::test_razon_notas_y_comentario_validos[exitosa_con_comentario]` | PASÓ | — |
| CP-564 | `TestVenta::test_codigo_unico` | PASÓ | — |
| CP-565 | `TestVenta::test_una_venta_por_reserva` | PASÓ | — |
| CP-566 | `TestCodigoSiguiente::test_primer_codigo` | PASÓ | — |
| CP-567 | `TestCodigoSiguiente::test_el_mas_alto_mas_uno` | PASÓ | — |
| CP-568 | `TestRenglonDeVenta::test_guarda_sus_datos` | PASÓ | — |
| CP-568 | `TestRenglonDeVenta::test_nombre_de_100` | PASÓ | — |
| CP-569 | `TestReglasDeLosRenglones::test_sin_descuento[venta]` | PASÓ | — |
| CP-569 | `TestReglasDeLosRenglones::test_sin_descuento[reserva]` | PASÓ | — |
| CP-569 | `TestReglasDeLosRenglones::test_sin_descuento_no_queda_vacio[venta-porcentaje_desc]` | PASÓ | — |
| CP-569 | `TestReglasDeLosRenglones::test_sin_descuento_no_queda_vacio[venta-descuento_monto]` | PASÓ | — |
| CP-569 | `TestReglasDeLosRenglones::test_sin_descuento_no_queda_vacio[reserva-porcentaje_desc]` | PASÓ | — |
| CP-569 | `TestReglasDeLosRenglones::test_sin_descuento_no_queda_vacio[reserva-descuento_monto]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_sin_venta_o_sin_reserva[venta]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_sin_venta_o_sin_reserva[reserva]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[venta-cambios0-producto]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[venta-cambios1-cantidad]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[venta-cambios2-precio_unit]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[venta-cambios3-sub_total]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[venta-cambios4-precio_total]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[venta-cambios5-nombre_producto]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[venta-cambios6-cod_producto]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[venta-cambios7-tipo_producto]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[venta-cambios8-nombre_producto]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[venta-cambios9-cod_producto]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[venta-cambios10-tipo_producto]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[reserva-cambios0-producto]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[reserva-cambios1-cantidad]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[reserva-cambios2-precio_unit]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[reserva-cambios3-sub_total]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[reserva-cambios4-precio_total]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[reserva-cambios5-nombre_producto]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[reserva-cambios6-cod_producto]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[reserva-cambios7-tipo_producto]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[reserva-cambios8-nombre_producto]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[reserva-cambios9-cod_producto]` | PASÓ | — |
| CP-570 | `TestReglasDeLosRenglones::test_datos_obligatorios_y_largos[reserva-cambios10-tipo_producto]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos[venta-cambios0-cantidad]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos[venta-cambios1-cantidad]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos[venta-cambios2-porcentaje_desc]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos[venta-cambios3-porcentaje_desc]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos[venta-cambios4-precio_unit]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos[venta-cambios5-sub_total]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos[venta-cambios6-descuento_monto]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos[venta-cambios7-precio_total]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos[reserva-cambios0-cantidad]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos[reserva-cambios1-cantidad]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos[reserva-cambios2-porcentaje_desc]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos[reserva-cambios3-porcentaje_desc]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos[reserva-cambios4-precio_unit]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos[reserva-cambios5-sub_total]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos[reserva-cambios6-descuento_monto]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos[reserva-cambios7-precio_total]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos_en_la_base[venta-cantidad_0]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos_en_la_base[venta-cantidad_-1]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos_en_la_base[venta-precio_unit]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos_en_la_base[venta-sub_total]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos_en_la_base[venta-monto]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos_en_la_base[venta-precio_total]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos_en_la_base[reserva-cantidad_0]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos_en_la_base[reserva-cantidad_-1]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos_en_la_base[reserva-precio_unit]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos_en_la_base[reserva-sub_total]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos_en_la_base[reserva-monto]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_invalidos_en_la_base[reserva-precio_total]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_limite_validos[venta-cantidad_1]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_limite_validos[venta-importes_en_cero]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_limite_validos[reserva-cantidad_1]` | PASÓ | — |
| CP-571 | `TestReglasDeLosRenglones::test_valores_limite_validos[reserva-importes_en_cero]` | PASÓ | — |
| CP-572 | `TestReglasDeLosRenglones::test_decimales_invalidos[venta-tornillo-1.5]` | PASÓ | — |
| CP-572 | `TestReglasDeLosRenglones::test_decimales_invalidos[venta-cemento-1.5]` | PASÓ | — |
| CP-572 | `TestReglasDeLosRenglones::test_decimales_invalidos[venta-cable_fraccionado-1.5]` | PASÓ | — |
| CP-572 | `TestReglasDeLosRenglones::test_decimales_invalidos[venta-cemento_fraccionado-1.255]` | PASÓ | — |
| CP-572 | `TestReglasDeLosRenglones::test_decimales_invalidos[reserva-tornillo-1.5]` | PASÓ | — |
| CP-572 | `TestReglasDeLosRenglones::test_decimales_invalidos[reserva-cemento-1.5]` | PASÓ | — |
| CP-572 | `TestReglasDeLosRenglones::test_decimales_invalidos[reserva-cable_fraccionado-1.5]` | PASÓ | — |
| CP-572 | `TestReglasDeLosRenglones::test_decimales_invalidos[reserva-cemento_fraccionado-1.255]` | PASÓ | — |
| CP-572 | `TestReglasDeLosRenglones::test_decimales_validos[venta-tornillo-2]` | PASÓ | — |
| CP-572 | `TestReglasDeLosRenglones::test_decimales_validos[venta-cemento-2]` | PASÓ | — |
| CP-572 | `TestReglasDeLosRenglones::test_decimales_validos[venta-cemento_fraccionado-1.25]` | PASÓ | — |
| CP-572 | `TestReglasDeLosRenglones::test_decimales_validos[venta-cemento_fraccionado-2]` | PASÓ | — |
| CP-572 | `TestReglasDeLosRenglones::test_decimales_validos[reserva-tornillo-2]` | PASÓ | — |
| CP-572 | `TestReglasDeLosRenglones::test_decimales_validos[reserva-cemento-2]` | PASÓ | — |
| CP-572 | `TestReglasDeLosRenglones::test_decimales_validos[reserva-cemento_fraccionado-1.25]` | PASÓ | — |
| CP-572 | `TestReglasDeLosRenglones::test_decimales_validos[reserva-cemento_fraccionado-2]` | PASÓ | — |
| CP-573 | `TestRenglonDeVenta::test_un_renglon_de_venta_por_renglon_de_reserva` | PASÓ | — |
| CP-574 | `TestRenglonDeVenta::test_borrados` | PASÓ | — |
| CP-575 | `TestReserva::test_guarda_sus_datos` | PASÓ | — |
| CP-576 | `TestReserva::test_datos_y_opciones_invalidos[cambios0-cliente]` | PASÓ | — |
| CP-576 | `TestReserva::test_datos_y_opciones_invalidos[cambios1-cod_reserva]` | PASÓ | — |
| CP-576 | `TestReserva::test_datos_y_opciones_invalidos[cambios2-fecha_hora]` | PASÓ | — |
| CP-576 | `TestReserva::test_datos_y_opciones_invalidos[cambios3-precio_total]` | PASÓ | — |
| CP-576 | `TestReserva::test_datos_y_opciones_invalidos[cambios4-estado]` | PASÓ | — |
| CP-576 | `TestReserva::test_datos_y_opciones_invalidos[cambios5-estado]` | PASÓ | — |
| CP-576 | `TestReserva::test_datos_y_opciones_invalidos[cambios6-precio_total]` | PASÓ | — |
| CP-576 | `TestReserva::test_precio_negativo_en_la_base` | PASÓ | — |
| CP-576 | `TestReserva::test_codigo_unico` | PASÓ | — |
| CP-576 | `TestReserva::test_estados_validos` | PASÓ | — |
| CP-576 | `TestReserva::test_precio_cero` | PASÓ | — |
| CP-577 | `TestRenglonDeReserva::test_guarda_sus_datos` | PASÓ | — |
| CP-578 | `TestRenglonDeReserva::test_borrados` | PASÓ | — |
| CP-579 | `TestHistorialDeDescuentos::test_guarda_sus_datos` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios0-descuento]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios1-venta]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios2-nombre_descuento]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios3-fecha_hora_registro]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios4-tipo_descuento]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios5-nombre_producto]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios6-cod_producto]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios7-porcentaje_desc]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios8-cant_vendida]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios9-nombre_descuento]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios10-nombre_producto]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios11-cod_producto]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios12-tipo_descuento]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios13-porcentaje_desc]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios14-porcentaje_desc]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_datos_y_valores_invalidos[cambios15-cant_vendida]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_valores_invalidos_en_la_base[porcentaje_0]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_valores_invalidos_en_la_base[porcentaje_100]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_valores_invalidos_en_la_base[cantidad_0]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_porcentajes_limite_validos[1]` | PASÓ | — |
| CP-580 | `TestHistorialDeDescuentos::test_porcentajes_limite_validos[99]` | PASÓ | — |
| CP-581 | `TestHistorialDeDescuentos::test_protege_su_descuento_y_su_venta` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_invalido[hola]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_invalido[VTA-1]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_invalido[VTA-000000001]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_invalido[VTA-0000000A]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_invalido[vta-00000001]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_invalido[RVA-00000001]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_invalido[ VTA-00000001]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_invalido[VTA-00000001\n]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_reserva_invalido[hola]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_reserva_invalido[RVA-0000001]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_reserva_invalido[VTA-00000001]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_reserva_invalido[RVA-00000001\n]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_valido[VTA-00000001]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_venta_valido[VTA-99999999]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_reserva_valido[RVA-00000001]` | PASÓ | — |
| CP-582 | `TestFormatoDeLosCodigos::test_codigo_de_reserva_valido[RVA-99999999]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran[venta-subtotal]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran[venta-monto]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran[venta-total]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran[venta-total_sin_restar]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran[venta-subtotal_redondeo]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran[venta-monto_redondeo]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran[reserva-subtotal]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran[reserva-monto]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran[reserva-total]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran[reserva-total_sin_restar]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran[reserva-subtotal_redondeo]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran[reserva-monto_redondeo]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_cuadran[venta-con_verano]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_cuadran[venta-subtotal_redondeo]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_cuadran[venta-monto_redondeo]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_cuadran[reserva-con_verano]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_cuadran[reserva-subtotal_redondeo]` | PASÓ | — |
| CP-583 | `TestReglasDeLosRenglones::test_importes_que_cuadran[reserva-monto_redondeo]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran_en_la_base[venta-subtotal]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran_en_la_base[venta-monto]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran_en_la_base[venta-total]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran_en_la_base[venta-total_sin_restar]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran_en_la_base[venta-subtotal_redondeo]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran_en_la_base[venta-monto_redondeo]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran_en_la_base[reserva-subtotal]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran_en_la_base[reserva-monto]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran_en_la_base[reserva-total]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran_en_la_base[reserva-total_sin_restar]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran_en_la_base[reserva-subtotal_redondeo]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_no_cuadran_en_la_base[reserva-monto_redondeo]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_cuadran_en_la_base[venta-con_verano]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_cuadran_en_la_base[venta-subtotal_redondeo]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_cuadran_en_la_base[venta-monto_redondeo]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_cuadran_en_la_base[reserva-con_verano]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_cuadran_en_la_base[reserva-subtotal_redondeo]` | PASÓ | — |
| CP-584 | `TestReglasDeLosRenglones::test_importes_que_cuadran_en_la_base[reserva-monto_redondeo]` | PASÓ | — |
| CP-585 | `TestReglasDeLosRenglones::test_descuento_y_porcentaje_invalidos[venta-sin_descuento_20]` | PASÓ | — |
| CP-585 | `TestReglasDeLosRenglones::test_descuento_y_porcentaje_invalidos[venta-verano_0]` | PASÓ | — |
| CP-585 | `TestReglasDeLosRenglones::test_descuento_y_porcentaje_invalidos[venta-verano_-1]` | PASÓ | — |
| CP-585 | `TestReglasDeLosRenglones::test_descuento_y_porcentaje_invalidos[venta-verano_100]` | PASÓ | — |
| CP-585 | `TestReglasDeLosRenglones::test_descuento_y_porcentaje_invalidos[reserva-sin_descuento_20]` | PASÓ | — |
| CP-585 | `TestReglasDeLosRenglones::test_descuento_y_porcentaje_invalidos[reserva-verano_0]` | PASÓ | — |
| CP-585 | `TestReglasDeLosRenglones::test_descuento_y_porcentaje_invalidos[reserva-verano_-1]` | PASÓ | — |
| CP-585 | `TestReglasDeLosRenglones::test_descuento_y_porcentaje_invalidos[reserva-verano_100]` | PASÓ | — |
| CP-585 | `TestReglasDeLosRenglones::test_porcentajes_limite_con_descuento[venta-verano_1]` | PASÓ | — |
| CP-585 | `TestReglasDeLosRenglones::test_porcentajes_limite_con_descuento[venta-verano_99]` | PASÓ | — |
| CP-585 | `TestReglasDeLosRenglones::test_porcentajes_limite_con_descuento[reserva-verano_1]` | PASÓ | — |
| CP-585 | `TestReglasDeLosRenglones::test_porcentajes_limite_con_descuento[reserva-verano_99]` | PASÓ | — |
| CP-586 | `TestVenta::test_total_distinto_de_subtotal_menos_descuento[5000]` | PASÓ | — |
| CP-586 | `TestVenta::test_total_distinto_de_subtotal_menos_descuento[899,99]` | PASÓ | — |
| CP-586 | `TestVenta::test_total_distinto_de_subtotal_menos_descuento[sin_restar]` | PASÓ | — |
| CP-586 | `TestVenta::test_total_igual_a_subtotal_menos_descuento` | PASÓ | — |
| CP-587 | `TestVenta::test_ganancia_y_perdida_invalidas[ganancia_y_perdida]` | PASÓ | — |
| CP-587 | `TestVenta::test_ganancia_y_perdida_invalidas[anulada_con_ganancia]` | PASÓ | — |
| CP-587 | `TestVenta::test_ganancia_y_perdida_invalidas[devolucion_con_perdida]` | PASÓ | — |
| CP-587 | `TestVenta::test_ganancia_y_perdida_validas[exitosa_con_perdida]` | PASÓ | — |
| CP-587 | `TestVenta::test_ganancia_y_perdida_validas[exitosa_con_ganancia]` | PASÓ | — |
| CP-587 | `TestVenta::test_ganancia_y_perdida_validas[devolucion]` | PASÓ | — |
| CP-587 | `TestVenta::test_ganancia_y_perdida_validas[defectuosa]` | PASÓ | — |
| CP-587 | `TestVenta::test_ganancia_y_perdida_validas[otro]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_invalidas_de_la_venta[metodo_tarjeta]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_invalidas_de_la_venta[metodo_vacio]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_invalidas_de_la_venta[estado_pendiente]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_invalidas_de_la_venta[estado_vacio]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_invalidas_de_la_venta[razon_reembolso]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_validas_de_la_venta[mercado_pago]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_validas_de_la_venta[efectivo]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_validas_de_la_venta[exitosa]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_validas_de_la_venta[devolucion]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_validas_de_la_venta[defectuosa]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_opciones_validas_de_la_venta[otro]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_estado_invalido_de_la_reserva[Exitosa]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_estado_invalido_de_la_reserva[]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_estados_validos_de_la_reserva[Pendiente]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_estados_validos_de_la_reserva[Confirmada]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_estados_validos_de_la_reserva[Anulada]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipo_de_producto_invalido[venta-Granel]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipo_de_producto_invalido[venta-]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipo_de_producto_invalido[reserva-Granel]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipo_de_producto_invalido[reserva-]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipos_de_producto_validos[venta-Empaquetado]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipos_de_producto_validos[venta-Fraccionado]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipos_de_producto_validos[reserva-Empaquetado]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipos_de_producto_validos[reserva-Fraccionado]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipo_de_descuento_invalido[Temporada]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipo_de_descuento_invalido[]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipos_de_descuento_validos[Plazo]` | PASÓ | — |
| CP-588 | `TestOpcionesEnLaBase::test_tipos_de_descuento_validos[Expiraci\xf3n]` | PASÓ | — |

**Interpretación.** Los 269 casos del paso 1 pasan, incluidos los 195 que fallaban en la fase roja 3. Las 7 omitidas son las mismas de las ejecuciones anteriores (ajenas a ventas). El resto del proyecto no cambió: 1265 casos anteriores pasan.
