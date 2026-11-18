# Pruebas — Fase roja 2 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de descuentos: paso 1, modelo |
| **Pruebas** | `apps/descuentos/tests/test_models.py` (CP-282 a CP-337) |
| **Documento de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_1.md](Pruebas_FRoja_Descuentos_1.md) |
| **Cambios en el proyecto** | **Ninguno.** El estado inicial se armó en una copia. |

---

## 1. Método

En una copia del proyecto, `apps/descuentos/models.py` se reemplazó por un **esqueleto**: las clases y los atributos del modelo relacional (D-147, D-148), sin ninguna regla (todo opcional, sin validaciones ni restricciones), y las operaciones de los DSD (D-168) vacías: devuelven `None`. Es el estado inicial de TDD: las pruebas encuentran lo que tienen que ejercitar, pero nada de lo que exigen.

**Ejecución** (en la copia, base de prueba `test_gamagestion_roja_desc2`): `pytest apps/descuentos/tests --no-migrations --create-db`.

## 2. Resumen

| Dato | Valor |
|---|---|
| Casos ejecutados | **123** (56 CP) |
| Fallaron | **123** (118 en la verificación y 5 en la preparación: los lotes de su fixture no se pueden cargar) |
| Pasaron | **0** |

## 3. Resultado por caso de prueba

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-282 | `test_alta_valida` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'refresh_from_db'` |
| CP-283 | `test_datos_obligatorios[cambio0-nombre_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-283 | `test_datos_obligatorios[cambio1-nombre_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-283 | `test_datos_obligatorios[cambio2-porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-283 | `test_datos_obligatorios[cambio3-dia_inicio]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-283 | `test_datos_obligatorios[cambio4-mes_inicio]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-283 | `test_datos_obligatorios[cambio5-dia_finalizacion]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-283 | `test_datos_obligatorios[cambio6-mes_finalizacion]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-284 | `test_porcentaje_fuera_de_rango_o_no_entero[-5]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-284 | `test_porcentaje_fuera_de_rango_o_no_entero[0]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-284 | `test_porcentaje_fuera_de_rango_o_no_entero[100]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-284 | `test_porcentaje_fuera_de_rango_o_no_entero[porcentaje2]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-285 | `test_porcentaje_en_los_limites[1]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'porcentaje_desc'` |
| CP-285 | `test_porcentaje_en_los_limites[99]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'porcentaje_desc'` |
| CP-286 | `test_fechas_inexistentes[fechas0-dia_inicio]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-286 | `test_fechas_inexistentes[fechas1-dia_inicio]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-286 | `test_fechas_inexistentes[fechas2-dia_inicio]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-286 | `test_fechas_inexistentes[fechas3-dia_inicio]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-286 | `test_fechas_inexistentes[fechas4-mes_inicio]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-286 | `test_fechas_inexistentes[fechas5-mes_inicio]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-286 | `test_fechas_inexistentes[fechas6-dia_finalizacion]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-286 | `test_fechas_inexistentes[fechas7-mes_finalizacion]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-287 | `test_fechas_validas[fechas0]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'pk'` |
| CP-287 | `test_fechas_validas[fechas1]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'pk'` |
| CP-287 | `test_fechas_validas[fechas2]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'pk'` |
| CP-287 | `test_fechas_validas[fechas3]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'pk'` |
| CP-288 | `test_sin_productos` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-289 | `test_producto_dado_de_baja` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-290 | `test_modificacion_valida` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'modificar'` |
| CP-291 | `test_datos_invalidos[-35-nombre_desc]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'modificar'` |
| CP-291 | `test_datos_invalidos[Verano-0-porcentaje_desc]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'modificar'` |
| CP-291 | `test_datos_invalidos[Verano-100-porcentaje_desc]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'modificar'` |
| CP-291 | `test_datos_invalidos[Verano-None-porcentaje_desc]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'modificar'` |
| CP-291 | `test_datos_invalidos[Verano-porcentaje4-porcentaje_desc]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'modificar'` |
| CP-292 | `test_dado_de_baja_no_se_modifica` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'dar_baja'` |
| CP-293 | `test_desactivar_y_activar` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'desactivar'` |
| CP-294 | `test_activar_un_activo_o_desactivar_un_inactivo` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'activar'` |
| CP-295 | `test_dado_de_baja_no_cambia_de_estado[activar]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'desactivar'` |
| CP-295 | `test_dado_de_baja_no_cambia_de_estado[desactivar]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'estado_desc'` |
| CP-296 | `test_baja_logica` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'dar_baja'` |
| CP-297 | `test_ya_dado_de_baja` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'dar_baja'` |
| CP-298 | `test_aplica_en_la_fecha[fechas0-dia0-True]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'aplica_en'` |
| CP-298 | `test_aplica_en_la_fecha[fechas1-dia1-True]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'aplica_en'` |
| CP-298 | `test_aplica_en_la_fecha[fechas2-dia2-False]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'aplica_en'` |
| CP-298 | `test_aplica_en_la_fecha[fechas3-dia3-False]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'aplica_en'` |
| CP-298 | `test_aplica_en_la_fecha[fechas4-dia4-True]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'aplica_en'` |
| CP-298 | `test_aplica_en_la_fecha[fechas5-dia5-True]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'aplica_en'` |
| CP-298 | `test_aplica_en_la_fecha[fechas6-dia6-True]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'aplica_en'` |
| CP-298 | `test_aplica_en_la_fecha[fechas7-dia7-False]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'aplica_en'` |
| CP-298 | `test_aplica_en_la_fecha[fechas8-dia8-False]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'aplica_en'` |
| CP-298 | `test_aplica_en_la_fecha[fechas9-dia9-False]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'aplica_en'` |
| CP-299 | `test_inactivo_o_dado_de_baja_no_aplica[dado_de_baja]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'dar_baja'` |
| CP-299 | `test_inactivo_o_dado_de_baja_no_aplica[inactivo]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'desactivar'` |
| CP-300 | `test_alta_valida` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'refresh_from_db'` |
| CP-301 | `test_fraccionado_expirable` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'producto'` |
| CP-302 | `test_datos_invalidos[-25-10-nombre_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-302 | `test_datos_invalidos[Vto-0-10-porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-302 | `test_datos_invalidos[Vto-100-10-porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-302 | `test_datos_invalidos[Vto-25-0-dias_anticipacion]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-302 | `test_datos_invalidos[Vto-25-1-dias_anticipacion]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-302 | `test_datos_invalidos[Vto-25-None-dias_anticipacion]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-302 | `test_datos_invalidos[Vto-25-dias9-dias_anticipacion]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-302 | `test_datos_invalidos[Vto-None-10-porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-302 | `test_datos_invalidos[Vto-porcentaje5-10-porcentaje_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-302 | `test_datos_invalidos[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-25-10-nombre_desc]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-303 | `test_dias_de_anticipacion_minimos` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'dias_anticipacion'` |
| CP-304 | `test_producto_no_admitido[dado_de_baja]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-304 | `test_producto_no_admitido[no_expirable]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-304 | `test_producto_no_admitido[sin_producto]` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-305 | `test_un_solo_descuento_vigente_por_producto` | FALLÓ | `Failed: DID NOT RAISE ValidationError` |
| CP-306 | `test_modificacion_valida` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'modificar'` |
| CP-307 | `test_la_nueva_anticipacion_actualiza_el_estado` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-308 | `test_datos_invalidos[-25-10-nombre_desc]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'modificar'` |
| CP-308 | `test_datos_invalidos[Vto-100-10-porcentaje_desc]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'modificar'` |
| CP-308 | `test_datos_invalidos[Vto-25-1-dias_anticipacion]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'modificar'` |
| CP-308 | `test_datos_invalidos[Vto-25-None-dias_anticipacion]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'modificar'` |
| CP-309 | `test_dado_de_baja_no_se_modifica` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'dar_baja'` |
| CP-310 | `test_baja_logica` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-311 | `test_ya_dado_de_baja` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'dar_baja'` |
| CP-312 | `test_unidades_por_cargar` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'unidades_por_cargar'` |
| CP-313 | `test_carga_valida` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-314 | `test_la_carga_reemplaza_los_lotes_anteriores` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-315 | `test_lote_invalido[lotes0-cant_unidades]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-315 | `test_lote_invalido[lotes1-cant_unidades]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-315 | `test_lote_invalido[lotes2-cant_unidades]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-315 | `test_lote_invalido[lotes3-cant_unidades]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-315 | `test_lote_invalido[lotes4-fecha_expiracion]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-315 | `test_lote_invalido[lotes5-fecha_expiracion]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-315 | `test_lote_invalido[lotes6-fecha_expiracion]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-316 | `test_fecha_minima_manana` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-317 | `test_el_total_debe_ser_el_stock[lotes0]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-317 | `test_el_total_debe_ser_el_stock[lotes1]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-317 | `test_el_total_debe_ser_el_stock[lotes2]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-318 | `test_si_falla_quedan_los_lotes_anteriores` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-319 | `test_fraccionado_por_peso_admite_decimales` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-320 | `test_empaquetado_por_peso_se_carga_en_paquetes_enteros` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-321 | `test_dado_de_baja_no_carga_lotes` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'dar_baja'` |
| CP-322 | `test_actualizar_estado[vencimientos0-Activo]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-322 | `test_actualizar_estado[vencimientos1-Activo]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-322 | `test_actualizar_estado[vencimientos2-Inactivo]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-322 | `test_actualizar_estado[vencimientos3-Activo]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-322 | `test_actualizar_estado[vencimientos4-Inactivo]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-323 | `test_descuenta_desde_el_que_vence_primero` | ERROR (preparación) | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'"` |
| CP-324 | `test_cantidades[cantidad0-quedan0]` | ERROR (preparación) | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'"` |
| CP-324 | `test_cantidades[cantidad1-quedan1]` | ERROR (preparación) | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'"` |
| CP-324 | `test_cantidades[cantidad2-quedan2]` | ERROR (preparación) | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'"` |
| CP-325 | `test_mas_de_lo_cargado` | ERROR (preparación) | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'"` |
| CP-326 | `test_el_estado_se_actualiza` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-327 | `test_un_lote_por_cada_lote_descontado` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'calcular_propuesta_lotes'` |
| CP-328 | `test_quitar_lotes_vencidos` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-329 | `test_sin_lotes_vencidos_no_cambia_nada` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-330 | `test_sin_descuentos` | FALLÓ | `assert None == 0` |
| CP-331 | `test_plazo_vigente_y_fuera_de_rango` | FALLÓ | `assert None == 20` |
| CP-332 | `test_plazo_inactivo_o_dado_de_baja[dado_de_baja]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'dar_baja'` |
| CP-332 | `test_plazo_inactivo_o_dado_de_baja[inactivo]` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'desactivar'` |
| CP-333 | `test_expiracion_segun_sus_lotes` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-334 | `test_se_aplica_el_mayor` | FALLÓ | `AttributeError: 'NoneType' object has no attribute 'asociar_lotes'` |
| CP-335 | `test_otro_producto_no_recibe_el_descuento` | FALLÓ | `assert None == 0` |
| CP-336 | `test_precio_con_descuento[precio_compra0-25-esperado0]` | FALLÓ | `AssertionError: assert None == Decimal('1680.00')` |
| CP-336 | `test_precio_con_descuento[precio_compra1-15-esperado1]` | FALLÓ | `AssertionError: assert None == Decimal('1049.37')` |
| CP-336 | `test_precio_con_descuento[precio_compra2-15-esperado2]` | FALLÓ | `AssertionError: assert None == Decimal('850.12')` |
| CP-336 | `test_precio_con_descuento[precio_compra3-10-esperado3]` | FALLÓ | `AssertionError: assert None == Decimal('1260.00')` |
| CP-337 | `test_redondeo_comercial` | FALLÓ | `AssertionError: assert None == Decimal('1120.05')` |

## 4. Análisis

Todos los casos fallan por su regla:

- **Las validaciones no existen** ("DID NOT RAISE ValidationError"): obligatorios, rangos, fechas inexistentes, productos, lotes inválidos, total de lotes, estados y bajas repetidas.
- **Las operaciones no hacen nada** (devuelven `None`): el alta no crea el descuento (de ahí los `'NoneType' object has no attribute …` de los casos que trabajan sobre el descuento creado), y la vigencia, el porcentaje vigente y el precio con descuento no responden.

Ningún caso pasa sin la funcionalidad.

**Próximo paso:** presentar al autor la implementación del modelo y registrar `Pruebas_FVerde_Descuentos_1.md`.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `roja_desc2/esqueleto_models.py`, `roja_desc2/inicial.xml` y `roja_desc2/generar_reportes.py`.
