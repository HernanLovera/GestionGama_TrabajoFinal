# Pruebas — Fase verde 3 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 19/10/2026 |
| **Módulo** | Gestión de descuentos: paso 2, puntos de contacto con inventario |
| **Pruebas** | Todas las del proyecto; detalle de CP-338 a CP-351 y de CP-109, CP-124 y CP-127 |
| **Documento de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_4.md](Pruebas_FRoja_Descuentos_4.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-052): DEP-04, DEP-07c, DEP-07d y DEP-10 en `apps/descuentos/servicios.py`; en el modelo, el porcentaje vigente de un producto dado de baja es 0 y el producto de un descuento dado de baja no se controla. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **853** |
| Pasaron (`.`) | **844** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **9** |

Las omitidas bajan de 15 a 9: CP-109, CP-124 (4 casos) y CP-127 se ejecutan con los dos módulos reales. Las 9 que quedan esperan los módulos de pedidos, proveedores y ventas, y el alta del descuento al dar de alta un expirable (DEP-07a, DEP-07b).

## 2. Resultado de los casos del paso 2

| CP | Caso | Resultado | Error |
|---|---|---|---|
| CP-109 | `test_baja_da_de_baja_su_descuento_por_expiracion` | PASÓ | — |
| CP-124 | `test_fraccionar_descuenta_lotes_y_propone_los_del_fraccionado[False-False]` | PASÓ | — |
| CP-124 | `test_fraccionar_descuenta_lotes_y_propone_los_del_fraccionado[False-True]` | PASÓ | — |
| CP-124 | `test_fraccionar_descuenta_lotes_y_propone_los_del_fraccionado[True-False]` | PASÓ | — |
| CP-124 | `test_fraccionar_descuenta_lotes_y_propone_los_del_fraccionado[True-True]` | PASÓ | — |
| CP-127 | `test_disminucion_de_stock_descuenta_de_los_lotes` | PASÓ | — |
| CP-338 | `test_da_de_baja_su_descuento_por_expiracion[False]` | PASÓ | — |
| CP-338 | `test_da_de_baja_su_descuento_por_expiracion[True]` | PASÓ | — |
| CP-339 | `test_conserva_los_descuentos_por_plazo` | PASÓ | — |
| CP-340 | `test_sin_nada_que_dar_de_baja[expiracion_ya_dado_de_baja]` | PASÓ | — |
| CP-340 | `test_sin_nada_que_dar_de_baja[sin_descuentos]` | PASÓ | — |
| CP-341 | `test_descuenta_desde_el_que_vence_primero` | PASÓ | — |
| CP-342 | `test_sin_descuento_vigente_no_hace_nada[dado_de_baja]` | PASÓ | — |
| CP-342 | `test_sin_descuento_vigente_no_hace_nada[sin_descuento]` | PASÓ | — |
| CP-343 | `test_mas_de_lo_cargado_descuenta_lo_cargado` | PASÓ | — |
| CP-344 | `test_paquete_y_fraccionado_con_descuento` | PASÓ | — |
| CP-345 | `test_solo_el_paquete_con_descuento` | PASÓ | — |
| CP-346 | `test_solo_el_fraccionado_con_descuento` | PASÓ | — |
| CP-347 | `test_ninguno_con_descuento` | PASÓ | — |
| CP-348 | `test_paquete_con_menos_lotes_cargados` | PASÓ | — |
| CP-349 | `test_nombres_de_sus_descuentos[False-esperado0]` | PASÓ | — |
| CP-349 | `test_nombres_de_sus_descuentos[True-esperado1]` | PASÓ | — |
| CP-350 | `test_sin_descuentos` | PASÓ | — |
| CP-351 | `test_producto_dado_de_baja` | PASÓ | — |

**Interpretación.** Todos los casos que fallaban en la fase roja 4 pasan. El resto del proyecto no cambió.
