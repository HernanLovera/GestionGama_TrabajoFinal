# Pruebas: verificación por mutación, Descuentos, ejecución 1

| | |
|---|---|
| **Fecha** | 19/10/2026 |
| **Módulo** | Gestión de descuentos: paso 1, modelo |
| **Pruebas** | `apps/descuentos/tests/test_models.py` (CP-282 a CP-337) |
| **Documento de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) |
| **Fase verde** | [Pruebas_FVerde_Descuentos_1.md](Pruebas_FVerde_Descuentos_1.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia del proyecto con el modelo implementado (base de prueba `test_gamagestion_mutacion_desc1`; línea base: 123 casos pasan), se aplicó cada mutación por separado sobre `apps/descuentos/models.py`: cada una rompe **una** regla. Una mutación se detecta si hace fallar al menos un caso que pasaba en la línea base. Las mutaciones M75 a M91 se agregaron después de la primera corrida, para las reglas cuyos casos no tenían una mutación propia; dos de ellas (M90 y M91) rompen la misma regla en los dos lugares donde se controla.

## 2. Resultado por mutación

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan (CP) | Resultado |
|---|---|---|---|---|
| M01 | el nombre admite más de 50 caracteres | CP-283, CP-302 | 2 (CP-283, CP-302) | Detectada |
| M02 | el porcentaje admite 0 | CP-284 | 3 (CP-284, CP-291, CP-302) | Detectada |
| M03 | el porcentaje admite 100 | CP-284 | 4 (CP-284, CP-291, CP-302, CP-308) | Detectada |
| M04 | el porcentaje no admite 1 | CP-285 | 1 (CP-285) | Detectada |
| M05 | el porcentaje no admite 99 | CP-285 | 1 (CP-285) | Detectada |
| M06 | los datos enteros admiten decimales | CP-284, CP-291, CP-302 | 4 (CP-284, CP-291, CP-302) | Detectada |
| M07 | los días de anticipación admiten decimales | CP-302 | 1 (CP-302) | Detectada |
| M08 | no se validan los datos antes de guardar | CP-283, CP-284, CP-286, CP-302 | 38 (CP-283, CP-284, CP-286, CP-291, CP-302, CP-304, CP-305, CP-308) | Detectada |
| M09 | el descuento por plazo se crea inactivo | CP-282 | 18 (CP-282, CP-293, CP-294, CP-295, CP-298, CP-299, CP-331, CP-332, CP-334, CP-336, CP-337) | Detectada |
| M10 | se admite un descuento por plazo sin productos | CP-288 | 1 (CP-288) | Detectada |
| M11 | se admite un producto dado de baja | CP-289 | 1 (CP-289) | Detectada |
| M12 | no se asocian los productos | CP-282, CP-331 | 10 (CP-282, CP-290, CP-296, CP-331, CP-334, CP-336, CP-337) | Detectada |
| M13 | no se controla el mes | CP-286 | 3 (CP-286) | Detectada |
| M14 | no se controla que el día exista en el mes | CP-286 | 5 (CP-286) | Detectada |
| M15 | el 29/02 no se admite (año no bisiesto) | CP-287 | 1 (CP-287) | Detectada |
| M16 | el error del día inexistente se informa en el mes | CP-286 | 5 (CP-286) | Detectada |
| M17 | no se controla la fecha de finalización | CP-286 | 2 (CP-286) | Detectada |
| M18 | un descuento por plazo dado de baja se puede modificar | CP-292 | 1 (CP-292) | Detectada |
| M19 | se puede activar un descuento activo | CP-294 | 1 (CP-294) | Detectada |
| M20 | se puede desactivar un descuento inactivo | CP-294 | 1 (CP-294) | Detectada |
| M21 | se puede activar un descuento dado de baja | CP-295 | 1 (CP-295) | Detectada |
| M22 | se puede desactivar un descuento dado de baja | CP-295 | 1 (CP-295) | Detectada |
| M23 | se puede volver a dar de baja | CP-297, CP-311 | 2 (CP-297, CP-311) | Detectada |
| M24 | activar no cambia el estado | CP-293 | 1 (CP-293) | Detectada |
| M25 | desactivar no cambia el estado | CP-293 | 4 (CP-293, CP-294, CP-299, CP-332) | Detectada |
| M26 | un descuento por plazo inactivo se aplica | CP-299, CP-332 | 2 (CP-299, CP-332) | Detectada |
| M27 | un descuento por plazo dado de baja se aplica | CP-299 | 1 (CP-299) | Detectada |
| M28 | el día de inicio queda fuera del rango | CP-298 | 1 (CP-298) | Detectada |
| M29 | el día de finalización queda fuera del rango | CP-298 | 1 (CP-298) | Detectada |
| M30 | un rango que cruza el fin de año no se aplica | CP-298 | 2 (CP-298) | Detectada |
| M31 | no se contempla el rango que cruza el fin de año | CP-298 | 2 (CP-298) | Detectada |
| M32 | el descuento por expiración se crea activo | CP-300 | 1 (CP-300) | Detectada |
| M33 | se admite un producto no expirable | CP-304 | 1 (CP-304) | Detectada |
| M34 | se admite un producto dado de baja | CP-304 | 1 (CP-304) | Detectada |
| M35 | un producto puede tener dos descuentos por expiración | CP-305 | 1 (CP-305) | Detectada |
| M36 | el descuento dado de baja sigue impidiendo uno nuevo | CP-305 | 1 (CP-305) | Detectada |
| M37 | se admite 1 día de anticipación | CP-302 | 2 (CP-302, CP-308) | Detectada |
| M38 | no se admiten 2 días de anticipación | CP-303 | 1 (CP-303) | Detectada |
| M39 | la nueva anticipación no actualiza el estado | CP-307 | 1 (CP-307) | Detectada |
| M40 | un descuento por expiración dado de baja se puede modificar | CP-309 | 1 (CP-309) | Detectada |
| M41 | un lote al que le faltan justo los días de anticipación no activa el descuento | CP-307, CP-322, CP-333 | 3 (CP-307, CP-322, CP-333) | Detectada |
| M42 | hace falta que todos los lotes estén por vencer | CP-322 | 3 (CP-313, CP-322, CP-326) | Detectada |
| M43 | un descuento por expiración dado de baja se sigue aplicando |  | 0 () | **No detectada** |
| M44 | el estado se calcula al revés | CP-313, CP-322 | 9 (CP-307, CP-313, CP-322, CP-326, CP-328) | Detectada |
| M45 | las unidades por cargar no descuentan lo cargado | CP-312 | 1 (CP-312) | Detectada |
| M46 | un descuento dado de baja carga lotes | CP-321 | 1 (CP-321) | Detectada |
| M47 | no se valida cada lote | CP-315, CP-319, CP-320 | 9 (CP-315, CP-319, CP-320) | Detectada |
| M48 | no se controla el total de los lotes | CP-317, CP-318 | 4 (CP-317, CP-318) | Detectada |
| M49 | se admiten menos unidades que el stock | CP-317 | 3 (CP-317, CP-318) | Detectada |
| M50 | se admiten más unidades que el stock | CP-317 | 1 (CP-317) | Detectada |
| M51 | la carga no reemplaza los lotes anteriores | CP-314 | 1 (CP-314) | Detectada |
| M52 | la carga no actualiza el estado | CP-313 | 2 (CP-313, CP-326) | Detectada |
| M53 | se descuenta desde el que vence último | CP-323 | 4 (CP-323, CP-324, CP-326) | Detectada |
| M54 | se puede descontar más de lo cargado | CP-325 | 1 (CP-325) | Detectada |
| M55 | un lote vaciado no se elimina | CP-323, CP-324 | 4 (CP-323, CP-324, CP-326) | Detectada |
| M56 | descontar no actualiza el estado | CP-326 | 1 (CP-326) | Detectada |
| M57 | la propuesta no multiplica por el contenido del paquete | CP-327 | 1 (CP-327) | Detectada |
| M58 | un lote no vence el día de su fecha | CP-328 | 1 (CP-328) | Detectada |
| M59 | los lotes vencidos no se eliminan | CP-328 | 1 (CP-328) | Detectada |
| M60 | las unidades vencidas no se descuentan del stock | CP-328 | 1 (CP-328) | Detectada |
| M61 | quitar lotes vencidos no actualiza el estado | CP-328 | 1 (CP-328) | Detectada |
| M62 | las unidades vencidas se vuelven a descontar de los lotes |  | 0 () | **No detectada** |
| M63 | un lote admite 0 unidades | CP-315 | 1 (CP-315) | Detectada |
| M64 | un lote admite decimales en cualquier producto | CP-315, CP-320 | 2 (CP-315, CP-320) | Detectada |
| M65 | un lote de un fraccionado por peso no admite decimales | CP-319 | 1 (CP-319) | Detectada |
| M66 | un lote puede vencer hoy | CP-315 | 1 (CP-315) | Detectada |
| M67 | un lote no puede vencer mañana | CP-316 | 1 (CP-316) | Detectada |
| M68 | un lote admite tres decimales | CP-319 | 2 (CP-319, CP-328) | Detectada |
| M69 | los descuentos por plazo no cuentan | CP-331, CP-334 | 7 (CP-331, CP-334, CP-336, CP-337) | Detectada |
| M70 | el descuento por expiración no cuenta | CP-333 | 1 (CP-333) | Detectada |
| M71 | se aplica el menor porcentaje | CP-334 | 1 (CP-334) | Detectada |
| M72 | el descuento por plazo cuenta para productos que no incluye | CP-335 | 1 (CP-335) | Detectada |
| M73 | el redondeo no es comercial | CP-337 | 1 (CP-337) | Detectada |
| M74 | el precio no aplica el porcentaje | CP-336 | 5 (CP-336, CP-337) | Detectada |
| M75 | se rechaza un rango que cruza el fin de año | CP-287 | 7 (CP-287, CP-298) | Detectada |
| M76 | se rechaza un rango de un solo día | CP-287 | 1 (CP-287) | Detectada |
| M77 | modificar el descuento por plazo no cambia el nombre | CP-290 | 2 (CP-290, CP-291) | Detectada |
| M78 | modificar el descuento por plazo no valida los datos | CP-291 | 5 (CP-291) | Detectada |
| M79 | la baja no marca el descuento como dado de baja | CP-296, CP-310 | 12 (CP-292, CP-295, CP-296, CP-297, CP-299, CP-305, CP-309, CP-310, CP-311, CP-321, CP-332) | Detectada |
| M80 | el descuento por plazo se aplica fuera de su rango | CP-298 | 3 (CP-298, CP-331) | Detectada |
| M81 | el rango que cruza el fin de año se aplica todo el año | CP-298 | 3 (CP-298) | Detectada |
| M82 | el descuento por plazo no se repite en otros años | CP-298 | 1 (CP-298) | Detectada |
| M83 | no se admite un fraccionado expirable | CP-301 | 3 (CP-301, CP-319, CP-327) | Detectada |
| M84 | se admite un descuento por expiración sin producto | CP-304 | 1 (CP-304) | Detectada |
| M85 | modificar el descuento por expiración no cambia el nombre | CP-306 | 2 (CP-306, CP-308) | Detectada |
| M86 | modificar el descuento por expiración no valida los datos | CP-308 | 1 (CP-308) | Detectada |
| M87 | el lote descontado en parte no guarda su nueva cantidad | CP-324 | 2 (CP-323, CP-324) | Detectada |
| M88 | se quitan lotes que todavía no vencieron | CP-329 | 2 (CP-328, CP-329) | Detectada |
| M89 | un producto sin descuentos tiene un porcentaje vigente | CP-330 | 6 (CP-330, CP-331, CP-332, CP-333, CP-335) | Detectada |
| M90 | un descuento por plazo dado de baja cuenta para el porcentaje vigente | CP-332 | 2 (CP-299, CP-332) | Detectada |
| M91 | un descuento por expiración dado de baja cuenta para el porcentaje vigente |  | 0 () | **No detectada** |

## 3. Cada caso falla con una mutación de su propia regla

| CP | Caso | Mutaciones de su regla que lo hacen fallar |
|---|---|---|
| CP-282 | `test_alta_valida` | M09, M12 |
| CP-283 | `test_datos_obligatorios[cambio0-nombre_desc]` | M08 |
| CP-283 | `test_datos_obligatorios[cambio1-nombre_desc]` | M01, M08 |
| CP-283 | `test_datos_obligatorios[cambio2-porcentaje_desc]` | M08 |
| CP-283 | `test_datos_obligatorios[cambio3-dia_inicio]` | M08 |
| CP-283 | `test_datos_obligatorios[cambio4-mes_inicio]` | M08 |
| CP-283 | `test_datos_obligatorios[cambio5-dia_finalizacion]` | M08 |
| CP-283 | `test_datos_obligatorios[cambio6-mes_finalizacion]` | M08 |
| CP-284 | `test_porcentaje_fuera_de_rango_o_no_entero[-5]` | M08 |
| CP-284 | `test_porcentaje_fuera_de_rango_o_no_entero[0]` | M02, M08 |
| CP-284 | `test_porcentaje_fuera_de_rango_o_no_entero[100]` | M03, M08 |
| CP-284 | `test_porcentaje_fuera_de_rango_o_no_entero[porcentaje2]` | M06 |
| CP-285 | `test_porcentaje_en_los_limites[1]` | M04 |
| CP-285 | `test_porcentaje_en_los_limites[99]` | M05 |
| CP-286 | `test_fechas_inexistentes[fechas0-dia_inicio]` | M08, M14, M16 |
| CP-286 | `test_fechas_inexistentes[fechas1-dia_inicio]` | M08, M14, M16 |
| CP-286 | `test_fechas_inexistentes[fechas2-dia_inicio]` | M08, M14, M16 |
| CP-286 | `test_fechas_inexistentes[fechas3-dia_inicio]` | M08, M14, M16 |
| CP-286 | `test_fechas_inexistentes[fechas4-mes_inicio]` | M08, M13 |
| CP-286 | `test_fechas_inexistentes[fechas5-mes_inicio]` | M08, M13 |
| CP-286 | `test_fechas_inexistentes[fechas6-dia_finalizacion]` | M08, M14, M16, M17 |
| CP-286 | `test_fechas_inexistentes[fechas7-mes_finalizacion]` | M08, M13, M17 |
| CP-287 | `test_fechas_validas[fechas0]` | M15 |
| CP-287 | `test_fechas_validas[fechas1]` | M75 |
| CP-287 | `test_fechas_validas[fechas2]` | M75 |
| CP-287 | `test_fechas_validas[fechas3]` | M76 |
| CP-288 | `test_sin_productos` | M10 |
| CP-289 | `test_producto_dado_de_baja` | M11 |
| CP-290 | `test_modificacion_valida` | M77 |
| CP-291 | `test_datos_invalidos[-35-nombre_desc]` | M78 |
| CP-291 | `test_datos_invalidos[Verano-0-porcentaje_desc]` | M78 |
| CP-291 | `test_datos_invalidos[Verano-100-porcentaje_desc]` | M78 |
| CP-291 | `test_datos_invalidos[Verano-None-porcentaje_desc]` | M78 |
| CP-291 | `test_datos_invalidos[Verano-porcentaje4-porcentaje_desc]` | M06, M78 |
| CP-292 | `test_dado_de_baja_no_se_modifica` | M18 |
| CP-293 | `test_desactivar_y_activar` | M24, M25 |
| CP-294 | `test_activar_un_activo_o_desactivar_un_inactivo` | M19, M20 |
| CP-295 | `test_dado_de_baja_no_cambia_de_estado[activar]` | M21 |
| CP-295 | `test_dado_de_baja_no_cambia_de_estado[desactivar]` | M22 |
| CP-296 | `test_baja_logica` | M79 |
| CP-297 | `test_ya_dado_de_baja` | M23 |
| CP-298 | `test_aplica_en_la_fecha[fechas0-dia0-True]` | M28 |
| CP-298 | `test_aplica_en_la_fecha[fechas1-dia1-True]` | M29 |
| CP-298 | `test_aplica_en_la_fecha[fechas2-dia2-False]` | M80 |
| CP-298 | `test_aplica_en_la_fecha[fechas3-dia3-False]` | M80 |
| CP-298 | `test_aplica_en_la_fecha[fechas4-dia4-True]` | M82 |
| CP-298 | `test_aplica_en_la_fecha[fechas5-dia5-True]` | M30, M31 |
| CP-298 | `test_aplica_en_la_fecha[fechas6-dia6-True]` | M30, M31 |
| CP-298 | `test_aplica_en_la_fecha[fechas7-dia7-False]` | M81 |
| CP-298 | `test_aplica_en_la_fecha[fechas8-dia8-False]` | M81 |
| CP-298 | `test_aplica_en_la_fecha[fechas9-dia9-False]` | M81 |
| CP-299 | `test_inactivo_o_dado_de_baja_no_aplica[dado_de_baja]` | M27 |
| CP-299 | `test_inactivo_o_dado_de_baja_no_aplica[inactivo]` | M26 |
| CP-300 | `test_alta_valida` | M32 |
| CP-301 | `test_fraccionado_expirable` | M83 |
| CP-302 | `test_datos_invalidos[-25-10-nombre_desc]` | M08 |
| CP-302 | `test_datos_invalidos[Vto-0-10-porcentaje_desc]` | M08 |
| CP-302 | `test_datos_invalidos[Vto-100-10-porcentaje_desc]` | M08 |
| CP-302 | `test_datos_invalidos[Vto-25-0-dias_anticipacion]` | M08 |
| CP-302 | `test_datos_invalidos[Vto-25-1-dias_anticipacion]` | M08, M37 |
| CP-302 | `test_datos_invalidos[Vto-25-None-dias_anticipacion]` | M08 |
| CP-302 | `test_datos_invalidos[Vto-25-dias9-dias_anticipacion]` | M06, M07 |
| CP-302 | `test_datos_invalidos[Vto-None-10-porcentaje_desc]` | M08 |
| CP-302 | `test_datos_invalidos[Vto-porcentaje5-10-porcentaje_desc]` | M06 |
| CP-302 | `test_datos_invalidos[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-25-10-nombre_desc]` | M01, M08 |
| CP-303 | `test_dias_de_anticipacion_minimos` | M38 |
| CP-304 | `test_producto_no_admitido[dado_de_baja]` | M34 |
| CP-304 | `test_producto_no_admitido[no_expirable]` | M33 |
| CP-304 | `test_producto_no_admitido[sin_producto]` | M84 |
| CP-305 | `test_un_solo_descuento_vigente_por_producto` | M35, M36 |
| CP-306 | `test_modificacion_valida` | M85 |
| CP-307 | `test_la_nueva_anticipacion_actualiza_el_estado` | M39, M41 |
| CP-308 | `test_datos_invalidos[-25-10-nombre_desc]` | — |
| CP-308 | `test_datos_invalidos[Vto-100-10-porcentaje_desc]` | — |
| CP-308 | `test_datos_invalidos[Vto-25-1-dias_anticipacion]` | — |
| CP-308 | `test_datos_invalidos[Vto-25-None-dias_anticipacion]` | M86 |
| CP-309 | `test_dado_de_baja_no_se_modifica` | M40 |
| CP-310 | `test_baja_logica` | M79 |
| CP-311 | `test_ya_dado_de_baja` | M23 |
| CP-312 | `test_unidades_por_cargar` | M45 |
| CP-313 | `test_carga_valida` | M44, M52 |
| CP-314 | `test_la_carga_reemplaza_los_lotes_anteriores` | M51 |
| CP-315 | `test_lote_invalido[lotes0-cant_unidades]` | M47, M63 |
| CP-315 | `test_lote_invalido[lotes1-cant_unidades]` | M47 |
| CP-315 | `test_lote_invalido[lotes2-cant_unidades]` | M47, M64 |
| CP-315 | `test_lote_invalido[lotes3-cant_unidades]` | M47 |
| CP-315 | `test_lote_invalido[lotes4-fecha_expiracion]` | M47, M66 |
| CP-315 | `test_lote_invalido[lotes5-fecha_expiracion]` | M47 |
| CP-315 | `test_lote_invalido[lotes6-fecha_expiracion]` | M47 |
| CP-316 | `test_fecha_minima_manana` | M67 |
| CP-317 | `test_el_total_debe_ser_el_stock[lotes0]` | M48, M49 |
| CP-317 | `test_el_total_debe_ser_el_stock[lotes1]` | M48, M50 |
| CP-317 | `test_el_total_debe_ser_el_stock[lotes2]` | M48, M49 |
| CP-318 | `test_si_falla_quedan_los_lotes_anteriores` | M48 |
| CP-319 | `test_fraccionado_por_peso_admite_decimales` | M47, M65, M68 |
| CP-320 | `test_empaquetado_por_peso_se_carga_en_paquetes_enteros` | M47, M64 |
| CP-321 | `test_dado_de_baja_no_carga_lotes` | M46 |
| CP-322 | `test_actualizar_estado[vencimientos0-Activo]` | M41, M44 |
| CP-322 | `test_actualizar_estado[vencimientos1-Activo]` | M44 |
| CP-322 | `test_actualizar_estado[vencimientos2-Inactivo]` | M44 |
| CP-322 | `test_actualizar_estado[vencimientos3-Activo]` | M42, M44 |
| CP-322 | `test_actualizar_estado[vencimientos4-Inactivo]` | M44 |
| CP-323 | `test_descuenta_desde_el_que_vence_primero` | M53, M55 |
| CP-324 | `test_cantidades[cantidad0-quedan0]` | M55 |
| CP-324 | `test_cantidades[cantidad1-quedan1]` | M87 |
| CP-324 | `test_cantidades[cantidad2-quedan2]` | M55 |
| CP-325 | `test_mas_de_lo_cargado` | M54 |
| CP-326 | `test_el_estado_se_actualiza` | M56 |
| CP-327 | `test_un_lote_por_cada_lote_descontado` | M57 |
| CP-328 | `test_quitar_lotes_vencidos` | M58, M59, M60, M61 |
| CP-329 | `test_sin_lotes_vencidos_no_cambia_nada` | M88 |
| CP-330 | `test_sin_descuentos` | M89 |
| CP-331 | `test_plazo_vigente_y_fuera_de_rango` | M12, M69 |
| CP-332 | `test_plazo_inactivo_o_dado_de_baja[dado_de_baja]` | M90 |
| CP-332 | `test_plazo_inactivo_o_dado_de_baja[inactivo]` | M26 |
| CP-333 | `test_expiracion_segun_sus_lotes` | M41, M70 |
| CP-334 | `test_se_aplica_el_mayor` | M69, M71 |
| CP-335 | `test_otro_producto_no_recibe_el_descuento` | M72 |
| CP-336 | `test_precio_con_descuento[precio_compra0-25-esperado0]` | M74 |
| CP-336 | `test_precio_con_descuento[precio_compra1-15-esperado1]` | M74 |
| CP-336 | `test_precio_con_descuento[precio_compra2-15-esperado2]` | M74 |
| CP-336 | `test_precio_con_descuento[precio_compra3-10-esperado3]` | M74 |
| CP-337 | `test_redondeo_comercial` | M73 |

## 4. Hallazgos (a decisión del autor)

| Mutación | Qué muestra |
|---|---|
| M43 y M91 | Ningún caso verifica que un descuento por **expiración** dado de baja deje de contar para el porcentaje vigente (para el de plazo lo verifica CP-332). |
| M62 | Ningún caso verifica que, al quitar los lotes vencidos, sus unidades no se vuelvan a descontar de los lotes (D-162): el aviso de inventario a descuentos (DEP-07d) está simulado y la prueba no controla si se llamó. |
| CP-308 (3 casos) | Equivalentes: la modificación del descuento por expiración valida los datos dos veces (al guardar y al actualizar el estado, que también guarda), así que quitar una sola validación no cambia el resultado. Solo el caso sin días de anticipación falla con M86. |

## 5. Conclusión

- **88 de 91 mutaciones detectadas.**
- **120 de 123 casos fallan con una mutación de su propia regla**; los tres que no son los de CP-308 de la sección 4.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `mutacion_desc1/catalogo.py`, `mutacion_desc1/catalogo_extra.py`, `mutacion_desc1/ejecutar.py`, `mutacion_desc1/base.xml`, `mutacion_desc1/res_M*.xml`, `mutacion_desc1/resultados.json` y `mutacion_desc1/generar_reporte.py`.
