# Pruebas — Fase verde 1 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 19/10/2026 |
| **Módulo** | Gestión de descuentos: paso 1, modelo |
| **Pruebas** | Todas las del proyecto; detalle de las del modelo de descuentos (CP-282 a CP-337) |
| **Documento de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_2.md](Pruebas_FRoja_Descuentos_2.md) |
| **Cambio previo a esta ejecución** | La implementación del modelo, aprobada por el autor (IMPL-050): `apps/descuentos/models.py` rehecho, las migraciones de descuentos 0002 (borra el modelo anterior, sin datos) y 0003 (crea el del modelo relacional), la migración 0005 de inventario (validador del código, pendiente desde D-104), el destrabe del código anterior (solo renombres) y la corrección aprobada de CP-282, CP-290 y CP-296 (comparan los productos por clave). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto, con las migraciones) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **834** |
| Pasaron (`.`) | **819** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **15** (las integraciones con módulos todavía no implementados) |
| Código de salida de pytest | **0** (`OK`: todas las pruebas ejecutadas pasaron) |

## 2. Resultado de las pruebas del modelo de descuentos

| CP | Prueba (y datos del caso) | Código | Resultado |
|---|---|---|---|
| CP-282 | `test_alta_valida` | `.` | PASÓ |
| CP-283 | `test_datos_obligatorios[cambio0-nombre_desc]` | `.` | PASÓ |
| CP-283 | `test_datos_obligatorios[cambio1-nombre_desc]` | `.` | PASÓ |
| CP-283 | `test_datos_obligatorios[cambio2-porcentaje_desc]` | `.` | PASÓ |
| CP-283 | `test_datos_obligatorios[cambio3-dia_inicio]` | `.` | PASÓ |
| CP-283 | `test_datos_obligatorios[cambio4-mes_inicio]` | `.` | PASÓ |
| CP-283 | `test_datos_obligatorios[cambio5-dia_finalizacion]` | `.` | PASÓ |
| CP-283 | `test_datos_obligatorios[cambio6-mes_finalizacion]` | `.` | PASÓ |
| CP-284 | `test_porcentaje_fuera_de_rango_o_no_entero[-5]` | `.` | PASÓ |
| CP-284 | `test_porcentaje_fuera_de_rango_o_no_entero[0]` | `.` | PASÓ |
| CP-284 | `test_porcentaje_fuera_de_rango_o_no_entero[100]` | `.` | PASÓ |
| CP-284 | `test_porcentaje_fuera_de_rango_o_no_entero[porcentaje2]` | `.` | PASÓ |
| CP-285 | `test_porcentaje_en_los_limites[1]` | `.` | PASÓ |
| CP-285 | `test_porcentaje_en_los_limites[99]` | `.` | PASÓ |
| CP-286 | `test_fechas_inexistentes[fechas0-dia_inicio]` | `.` | PASÓ |
| CP-286 | `test_fechas_inexistentes[fechas1-dia_inicio]` | `.` | PASÓ |
| CP-286 | `test_fechas_inexistentes[fechas2-dia_inicio]` | `.` | PASÓ |
| CP-286 | `test_fechas_inexistentes[fechas3-dia_inicio]` | `.` | PASÓ |
| CP-286 | `test_fechas_inexistentes[fechas4-mes_inicio]` | `.` | PASÓ |
| CP-286 | `test_fechas_inexistentes[fechas5-mes_inicio]` | `.` | PASÓ |
| CP-286 | `test_fechas_inexistentes[fechas6-dia_finalizacion]` | `.` | PASÓ |
| CP-286 | `test_fechas_inexistentes[fechas7-mes_finalizacion]` | `.` | PASÓ |
| CP-287 | `test_fechas_validas[fechas0]` | `.` | PASÓ |
| CP-287 | `test_fechas_validas[fechas1]` | `.` | PASÓ |
| CP-287 | `test_fechas_validas[fechas2]` | `.` | PASÓ |
| CP-287 | `test_fechas_validas[fechas3]` | `.` | PASÓ |
| CP-288 | `test_sin_productos` | `.` | PASÓ |
| CP-289 | `test_producto_dado_de_baja` | `.` | PASÓ |
| CP-290 | `test_modificacion_valida` | `.` | PASÓ |
| CP-291 | `test_datos_invalidos[-35-nombre_desc]` | `.` | PASÓ |
| CP-291 | `test_datos_invalidos[Verano-0-porcentaje_desc]` | `.` | PASÓ |
| CP-291 | `test_datos_invalidos[Verano-100-porcentaje_desc]` | `.` | PASÓ |
| CP-291 | `test_datos_invalidos[Verano-None-porcentaje_desc]` | `.` | PASÓ |
| CP-291 | `test_datos_invalidos[Verano-porcentaje4-porcentaje_desc]` | `.` | PASÓ |
| CP-292 | `test_dado_de_baja_no_se_modifica` | `.` | PASÓ |
| CP-293 | `test_desactivar_y_activar` | `.` | PASÓ |
| CP-294 | `test_activar_un_activo_o_desactivar_un_inactivo` | `.` | PASÓ |
| CP-295 | `test_dado_de_baja_no_cambia_de_estado[activar]` | `.` | PASÓ |
| CP-295 | `test_dado_de_baja_no_cambia_de_estado[desactivar]` | `.` | PASÓ |
| CP-296 | `test_baja_logica` | `.` | PASÓ |
| CP-297 | `test_ya_dado_de_baja` | `.` | PASÓ |
| CP-298 | `test_aplica_en_la_fecha[fechas0-dia0-True]` | `.` | PASÓ |
| CP-298 | `test_aplica_en_la_fecha[fechas1-dia1-True]` | `.` | PASÓ |
| CP-298 | `test_aplica_en_la_fecha[fechas2-dia2-False]` | `.` | PASÓ |
| CP-298 | `test_aplica_en_la_fecha[fechas3-dia3-False]` | `.` | PASÓ |
| CP-298 | `test_aplica_en_la_fecha[fechas4-dia4-True]` | `.` | PASÓ |
| CP-298 | `test_aplica_en_la_fecha[fechas5-dia5-True]` | `.` | PASÓ |
| CP-298 | `test_aplica_en_la_fecha[fechas6-dia6-True]` | `.` | PASÓ |
| CP-298 | `test_aplica_en_la_fecha[fechas7-dia7-False]` | `.` | PASÓ |
| CP-298 | `test_aplica_en_la_fecha[fechas8-dia8-False]` | `.` | PASÓ |
| CP-298 | `test_aplica_en_la_fecha[fechas9-dia9-False]` | `.` | PASÓ |
| CP-299 | `test_inactivo_o_dado_de_baja_no_aplica[dado_de_baja]` | `.` | PASÓ |
| CP-299 | `test_inactivo_o_dado_de_baja_no_aplica[inactivo]` | `.` | PASÓ |
| CP-300 | `test_alta_valida` | `.` | PASÓ |
| CP-301 | `test_fraccionado_expirable` | `.` | PASÓ |
| CP-302 | `test_datos_invalidos[-25-10-nombre_desc]` | `.` | PASÓ |
| CP-302 | `test_datos_invalidos[Vto-0-10-porcentaje_desc]` | `.` | PASÓ |
| CP-302 | `test_datos_invalidos[Vto-100-10-porcentaje_desc]` | `.` | PASÓ |
| CP-302 | `test_datos_invalidos[Vto-25-0-dias_anticipacion]` | `.` | PASÓ |
| CP-302 | `test_datos_invalidos[Vto-25-1-dias_anticipacion]` | `.` | PASÓ |
| CP-302 | `test_datos_invalidos[Vto-25-None-dias_anticipacion]` | `.` | PASÓ |
| CP-302 | `test_datos_invalidos[Vto-25-dias9-dias_anticipacion]` | `.` | PASÓ |
| CP-302 | `test_datos_invalidos[Vto-None-10-porcentaje_desc]` | `.` | PASÓ |
| CP-302 | `test_datos_invalidos[Vto-porcentaje5-10-porcentaje_desc]` | `.` | PASÓ |
| CP-302 | `test_datos_invalidos[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-25-10-nombre_desc]` | `.` | PASÓ |
| CP-303 | `test_dias_de_anticipacion_minimos` | `.` | PASÓ |
| CP-304 | `test_producto_no_admitido[dado_de_baja]` | `.` | PASÓ |
| CP-304 | `test_producto_no_admitido[no_expirable]` | `.` | PASÓ |
| CP-304 | `test_producto_no_admitido[sin_producto]` | `.` | PASÓ |
| CP-305 | `test_un_solo_descuento_vigente_por_producto` | `.` | PASÓ |
| CP-306 | `test_modificacion_valida` | `.` | PASÓ |
| CP-307 | `test_la_nueva_anticipacion_actualiza_el_estado` | `.` | PASÓ |
| CP-308 | `test_datos_invalidos[-25-10-nombre_desc]` | `.` | PASÓ |
| CP-308 | `test_datos_invalidos[Vto-100-10-porcentaje_desc]` | `.` | PASÓ |
| CP-308 | `test_datos_invalidos[Vto-25-1-dias_anticipacion]` | `.` | PASÓ |
| CP-308 | `test_datos_invalidos[Vto-25-None-dias_anticipacion]` | `.` | PASÓ |
| CP-309 | `test_dado_de_baja_no_se_modifica` | `.` | PASÓ |
| CP-310 | `test_baja_logica` | `.` | PASÓ |
| CP-311 | `test_ya_dado_de_baja` | `.` | PASÓ |
| CP-312 | `test_unidades_por_cargar` | `.` | PASÓ |
| CP-313 | `test_carga_valida` | `.` | PASÓ |
| CP-314 | `test_la_carga_reemplaza_los_lotes_anteriores` | `.` | PASÓ |
| CP-315 | `test_lote_invalido[lotes0-cant_unidades]` | `.` | PASÓ |
| CP-315 | `test_lote_invalido[lotes1-cant_unidades]` | `.` | PASÓ |
| CP-315 | `test_lote_invalido[lotes2-cant_unidades]` | `.` | PASÓ |
| CP-315 | `test_lote_invalido[lotes3-cant_unidades]` | `.` | PASÓ |
| CP-315 | `test_lote_invalido[lotes4-fecha_expiracion]` | `.` | PASÓ |
| CP-315 | `test_lote_invalido[lotes5-fecha_expiracion]` | `.` | PASÓ |
| CP-315 | `test_lote_invalido[lotes6-fecha_expiracion]` | `.` | PASÓ |
| CP-316 | `test_fecha_minima_manana` | `.` | PASÓ |
| CP-317 | `test_el_total_debe_ser_el_stock[lotes0]` | `.` | PASÓ |
| CP-317 | `test_el_total_debe_ser_el_stock[lotes1]` | `.` | PASÓ |
| CP-317 | `test_el_total_debe_ser_el_stock[lotes2]` | `.` | PASÓ |
| CP-318 | `test_si_falla_quedan_los_lotes_anteriores` | `.` | PASÓ |
| CP-319 | `test_fraccionado_por_peso_admite_decimales` | `.` | PASÓ |
| CP-320 | `test_empaquetado_por_peso_se_carga_en_paquetes_enteros` | `.` | PASÓ |
| CP-321 | `test_dado_de_baja_no_carga_lotes` | `.` | PASÓ |
| CP-322 | `test_actualizar_estado[vencimientos0-Activo]` | `.` | PASÓ |
| CP-322 | `test_actualizar_estado[vencimientos1-Activo]` | `.` | PASÓ |
| CP-322 | `test_actualizar_estado[vencimientos2-Inactivo]` | `.` | PASÓ |
| CP-322 | `test_actualizar_estado[vencimientos3-Activo]` | `.` | PASÓ |
| CP-322 | `test_actualizar_estado[vencimientos4-Inactivo]` | `.` | PASÓ |
| CP-323 | `test_descuenta_desde_el_que_vence_primero` | `.` | PASÓ |
| CP-324 | `test_cantidades[cantidad0-quedan0]` | `.` | PASÓ |
| CP-324 | `test_cantidades[cantidad1-quedan1]` | `.` | PASÓ |
| CP-324 | `test_cantidades[cantidad2-quedan2]` | `.` | PASÓ |
| CP-325 | `test_mas_de_lo_cargado` | `.` | PASÓ |
| CP-326 | `test_el_estado_se_actualiza` | `.` | PASÓ |
| CP-327 | `test_un_lote_por_cada_lote_descontado` | `.` | PASÓ |
| CP-328 | `test_quitar_lotes_vencidos` | `.` | PASÓ |
| CP-329 | `test_sin_lotes_vencidos_no_cambia_nada` | `.` | PASÓ |
| CP-330 | `test_sin_descuentos` | `.` | PASÓ |
| CP-331 | `test_plazo_vigente_y_fuera_de_rango` | `.` | PASÓ |
| CP-332 | `test_plazo_inactivo_o_dado_de_baja[dado_de_baja]` | `.` | PASÓ |
| CP-332 | `test_plazo_inactivo_o_dado_de_baja[inactivo]` | `.` | PASÓ |
| CP-333 | `test_expiracion_segun_sus_lotes` | `.` | PASÓ |
| CP-334 | `test_se_aplica_el_mayor` | `.` | PASÓ |
| CP-335 | `test_otro_producto_no_recibe_el_descuento` | `.` | PASÓ |
| CP-336 | `test_precio_con_descuento[precio_compra0-25-esperado0]` | `.` | PASÓ |
| CP-336 | `test_precio_con_descuento[precio_compra1-15-esperado1]` | `.` | PASÓ |
| CP-336 | `test_precio_con_descuento[precio_compra2-15-esperado2]` | `.` | PASÓ |
| CP-336 | `test_precio_con_descuento[precio_compra3-10-esperado3]` | `.` | PASÓ |
| CP-337 | `test_redondeo_comercial` | `.` | PASÓ |

**Interpretación.** Los 123 casos, que en la copia de la fase roja 2 fallaban todos por su regla, pasan con la implementación. Las pruebas de inventario siguen pasando con el modelo nuevo de descuentos y con el código anterior destrabado.

**Corrección de pruebas.** Al verificar la implementación en una copia, CP-282, CP-290 y CP-296 fallaban aunque los productos estaban bien asociados: comparaban los productos de la relación (que Django devuelve como `Producto`) con los fixtures (`ProductoEmpaquetado`), y Django considera distintos dos objetos de clases diferentes. Con la aprobación del autor, comparan por clave; el resultado esperado no cambió.
