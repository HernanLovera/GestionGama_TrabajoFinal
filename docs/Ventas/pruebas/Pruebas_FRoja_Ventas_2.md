# Pruebas — Fase roja 2 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 26/10/2026 |
| **Módulo** | Gestión de ventas: paso 1, modelo |
| **Pruebas** | `apps/ventas/tests/test_models.py` (CP-558 a CP-581) |
| **Documento de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_1.md](Pruebas_FRoja_Ventas_1.md) |
| **Cambios en el proyecto** | **Ninguno.** El estado inicial se armó en una copia. |

---

## 1. Método

En una copia del proyecto:

- se creó la app `clientes` con la clase `Cliente` (D-314) y se activaron las apps `ventas` y `clientes`;
- se borró la migración anterior de ventas (`0001_initial.py`, nunca aplicada);
- `apps/ventas/models.py` se reemplazó por un **esqueleto**: las cinco clases con los atributos del modelo relacional y sus tipos (D-293), sin ninguna regla: todo opcional, textos sin el largo del modelo, sin opciones, validaciones ni restricciones, relaciones que se borran en cascada y `siguiente_codigo` vacía (devuelve `None`);
- se generaron las migraciones de las dos apps.

Es el estado inicial de TDD: las pruebas encuentran lo que tienen que ejercitar, pero nada de lo que exigen.

**Ejecución** (en la copia): `pytest apps/ventas/tests --create-db`.

## 2. Resumen

| Dato | Valor |
|---|---|
| Casos ejecutados | **114** (24 CP) |
| Fallaron | **94** |
| Pasaron | **20** |

**Las 20 que pasan** verifican que una tabla guarde los datos que recibe o que se acepten datos válidos; el esqueleto ya tiene los atributos, así que no tienen nada que fallar. Los CP-558, CP-559, CP-568, CP-575 y CP-579 pasan enteros por eso. Una sola prueba de rechazo pasa: `test_decimales_invalidos[cemento_fraccionado-1.255]` (CP-572 paso 4), porque la columna ya tiene dos decimales, que es su tipo en el modelo relacional; las otras tres cantidades con decimales de CP-572 fallan.

**Las 94 que fallan** lo hacen por la regla que falta: la validación no informa el error (`DID NOT RAISE ValidationError`), la base acepta el dato (`DID NOT RAISE IntegrityError`), el borrado no se impide (`DID NOT RAISE ProtectedError`) o el código siguiente no existe (`None`). Ninguna falla por un error de las pruebas.

**Corrección de las pruebas antes de esta ejecución.** En una primera ejecución, tres pruebas parametrizadas (CP-560, CP-576 y CP-580) fallaban por un error de la prueba: al pasar `usuario=None`, `cliente=None`, `descuento=None` o `venta=None` a la función que arma los datos válidos, el dato llegaba dos veces (`TypeError: got multiple values for argument`). Se corrigió armando los datos válidos y aplicando los cambios después; no cambia lo que verifican.

## 3. Resultado por caso de prueba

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
| CP-562 | `TestVenta::test_importe_negativo_en_la_base` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-562 | `TestVenta::test_importes_en_cero` | PASÓ | — |
| CP-563 | `TestVenta::test_razon_y_notas_segun_el_estado[cambios0-razon_anulacion]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-563 | `TestVenta::test_razon_y_notas_segun_el_estado[cambios1-razon_anulacion]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-563 | `TestVenta::test_razon_y_notas_segun_el_estado[cambios2-notas_anulacion]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-563 | `TestVenta::test_razon_y_notas_en_la_base[cambios0]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-563 | `TestVenta::test_razon_y_notas_en_la_base[cambios1]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-563 | `TestVenta::test_razon_notas_y_comentario_validos` | PASÓ | — |
| CP-564 | `TestVenta::test_codigo_unico` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-565 | `TestVenta::test_una_venta_por_reserva` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-566 | `TestCodigoSiguiente::test_primer_codigo` | FALLÓ | `AssertionError: assert None == 'VTA-00000001'` |
| CP-567 | `TestCodigoSiguiente::test_el_mas_alto_mas_uno` | FALLÓ | `AssertionError: assert None == 'VTA-00000005'` |
| CP-568 | `TestRenglonDeVenta::test_guarda_sus_datos` | PASÓ | — |
| CP-568 | `TestRenglonDeVenta::test_nombre_de_100` | PASÓ | — |
| CP-569 | `TestRenglonDeVenta::test_sin_descuento` | PASÓ | — |
| CP-569 | `TestRenglonDeVenta::test_sin_descuento_no_queda_vacio[porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-569 | `TestRenglonDeVenta::test_sin_descuento_no_queda_vacio[descuento_monto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestRenglonDeVenta::test_datos_obligatorios_y_largos[cambios0-venta]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestRenglonDeVenta::test_datos_obligatorios_y_largos[cambios1-producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestRenglonDeVenta::test_datos_obligatorios_y_largos[cambios2-cantidad]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestRenglonDeVenta::test_datos_obligatorios_y_largos[cambios3-precio_unit]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestRenglonDeVenta::test_datos_obligatorios_y_largos[cambios4-sub_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestRenglonDeVenta::test_datos_obligatorios_y_largos[cambios5-precio_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestRenglonDeVenta::test_datos_obligatorios_y_largos[cambios6-nombre_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestRenglonDeVenta::test_datos_obligatorios_y_largos[cambios7-cod_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestRenglonDeVenta::test_datos_obligatorios_y_largos[cambios8-tipo_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestRenglonDeVenta::test_datos_obligatorios_y_largos[cambios9-nombre_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestRenglonDeVenta::test_datos_obligatorios_y_largos[cambios10-cod_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-570 | `TestRenglonDeVenta::test_datos_obligatorios_y_largos[cambios11-tipo_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestRenglonDeVenta::test_valores_invalidos[cambios0-cantidad]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestRenglonDeVenta::test_valores_invalidos[cambios1-cantidad]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestRenglonDeVenta::test_valores_invalidos[cambios2-porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestRenglonDeVenta::test_valores_invalidos[cambios3-porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestRenglonDeVenta::test_valores_invalidos[cambios4-precio_unit]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestRenglonDeVenta::test_valores_invalidos[cambios5-sub_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestRenglonDeVenta::test_valores_invalidos[cambios6-descuento_monto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestRenglonDeVenta::test_valores_invalidos[cambios7-precio_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-571 | `TestRenglonDeVenta::test_valores_invalidos_en_la_base[cambios0]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-571 | `TestRenglonDeVenta::test_valores_invalidos_en_la_base[cambios1]` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-571 | `TestRenglonDeVenta::test_valores_limite_validos` | PASÓ | — |
| CP-572 | `TestRenglonDeVenta::test_decimales_invalidos[tornillo-1.5]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-572 | `TestRenglonDeVenta::test_decimales_invalidos[cemento-1.5]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-572 | `TestRenglonDeVenta::test_decimales_invalidos[cable_fraccionado-1.5]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-572 | `TestRenglonDeVenta::test_decimales_invalidos[cemento_fraccionado-1.255]` | PASÓ | — |
| CP-572 | `TestRenglonDeVenta::test_decimales_validos[tornillo-2]` | PASÓ | — |
| CP-572 | `TestRenglonDeVenta::test_decimales_validos[cemento-2]` | PASÓ | — |
| CP-572 | `TestRenglonDeVenta::test_decimales_validos[cemento_fraccionado-1.25]` | PASÓ | — |
| CP-572 | `TestRenglonDeVenta::test_decimales_validos[cemento_fraccionado-2]` | PASÓ | — |
| CP-573 | `TestRenglonDeVenta::test_un_renglon_de_venta_por_renglon_de_reserva` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-574 | `TestRenglonDeVenta::test_borrados` | FALLÓ | `Failed: DID NOT RAISE ProtectedError` |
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
| CP-577 | `TestRenglonDeReserva::test_guarda_sus_datos` | PASÓ | — |
| CP-577 | `TestRenglonDeReserva::test_valores_invalidos[cambios0-nombre_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-577 | `TestRenglonDeReserva::test_valores_invalidos[cambios1-cantidad]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-577 | `TestRenglonDeReserva::test_valores_invalidos[cambios2-porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-577 | `TestRenglonDeReserva::test_valores_invalidos[cambios3-precio_total]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-577 | `TestRenglonDeReserva::test_valores_invalidos[cambios4-cantidad]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-577 | `TestRenglonDeReserva::test_cantidad_cero_en_la_base` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-578 | `TestRenglonDeReserva::test_borrados` | FALLÓ | `Failed: DID NOT RAISE ProtectedError` |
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
| CP-580 | `TestHistorialDeDescuentos::test_porcentaje_cero_en_la_base` | FALLÓ | `Failed: DID NOT RAISE IntegrityError` |
| CP-580 | `TestHistorialDeDescuentos::test_porcentajes_limite_validos` | PASÓ | — |
| CP-581 | `TestHistorialDeDescuentos::test_protege_su_descuento_y_su_venta` | FALLÓ | `Failed: DID NOT RAISE ProtectedError` |

**Próximo paso:** la implementación del modelo (fase verde), a aprobar por el autor.
