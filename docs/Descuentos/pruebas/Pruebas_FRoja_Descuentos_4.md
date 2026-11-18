# Pruebas — Fase roja 4 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 19/10/2026 |
| **Módulo** | Gestión de descuentos: paso 2, puntos de contacto con inventario (DEP-04, DEP-07c, DEP-07d, DEP-10) |
| **Pruebas** | `apps/descuentos/tests/test_servicios.py` (CP-338 a CP-350), CP-351 en `apps/descuentos/tests/test_models.py`, y las integraciones CP-109, CP-124 y CP-127 de `apps/inventario/tests/test_models.py`, que dejan de estar omitidas |
| **Documento de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) (secciones 14 a 18) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_2.md](Pruebas_FVerde_Descuentos_2.md) |
| **Cambios en el proyecto** | Solo las pruebas, aprobadas por el autor. Los casos agregados después (ejecuciones 2 y 3) se vieron fallar en copias. |

---

## 1. Método

Los puntos de contacto existían solo como esqueleto (lanzan `NotImplementedError`, D-39) y el porcentaje vigente no tenía en cuenta la baja del producto. No hubo que vaciar nada: la primera ejecución se hizo en el proyecto.

Al verificar la implementación aparecieron dos casos nuevos, aprobados por el autor, que se vieron fallar en copias:

- **CP-338, producto ya marcado como dado de baja.** CP-109 mostró que la baja de un producto con descuento por expiración fallaba: inventario marca el producto antes de avisar a descuentos, y el descuento rechazaba guardarse con un producto dado de baja (D-177). Copia: la implementación de los puntos de contacto sin el cambio de `DescPorExpiracion.clean()`.
- **CP-349, descuento por expiración dado de baja.** La verificación por mutación mostró que ningún caso verificaba que DEP-10 no informara el descuento por expiración dado de baja (M11). Copia: la implementación con esa mutación aplicada.

## 2. Ejecución 1: en el proyecto

`pytest apps/descuentos/tests/test_servicios.py "apps/descuentos/tests/test_models.py::TestMejorDescuento::test_producto_dado_de_baja" apps/inventario/tests/test_models.py::TestIntegracionConOtrosModulos --no-migrations`

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-109 | `test_baja_da_de_baja_su_descuento_por_expiracion` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-04).` |
| CP-124 | `test_fraccionar_descuenta_lotes_y_propone_los_del_fraccionado[False-False]` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07c).` |
| CP-124 | `test_fraccionar_descuenta_lotes_y_propone_los_del_fraccionado[False-True]` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07c).` |
| CP-124 | `test_fraccionar_descuenta_lotes_y_propone_los_del_fraccionado[True-False]` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07c).` |
| CP-124 | `test_fraccionar_descuenta_lotes_y_propone_los_del_fraccionado[True-True]` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07c).` |
| CP-127 | `test_disminucion_de_stock_descuenta_de_los_lotes` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07d).` |
| CP-338 | `test_da_de_baja_su_descuento_por_expiracion` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-04).` |
| CP-339 | `test_conserva_los_descuentos_por_plazo` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-04).` |
| CP-340 | `test_sin_nada_que_dar_de_baja[expiracion_ya_dado_de_baja]` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-04).` |
| CP-340 | `test_sin_nada_que_dar_de_baja[sin_descuentos]` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-04).` |
| CP-341 | `test_descuenta_desde_el_que_vence_primero` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07d).` |
| CP-342 | `test_sin_descuento_vigente_no_hace_nada[dado_de_baja]` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07d).` |
| CP-342 | `test_sin_descuento_vigente_no_hace_nada[sin_descuento]` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07d).` |
| CP-343 | `test_mas_de_lo_cargado_descuenta_lo_cargado` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07d).` |
| CP-344 | `test_paquete_y_fraccionado_con_descuento` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07c).` |
| CP-345 | `test_solo_el_paquete_con_descuento` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07c).` |
| CP-346 | `test_solo_el_fraccionado_con_descuento` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07c).` |
| CP-347 | `test_ninguno_con_descuento` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07c).` |
| CP-348 | `test_paquete_con_menos_lotes_cargados` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-07c).` |
| CP-349 | `test_nombres_de_sus_descuentos` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-10).` |
| CP-350 | `test_sin_descuentos` | FALLÓ | `NotImplementedError: Módulo de descuentos no implementado (DEP-10).` |
| CP-351 | `test_producto_dado_de_baja` | FALLÓ | `assert 20 == 0` |

## 3. Ejecución 2: CP-338 con el producto ya dado de baja (copia)

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-109 | `test_baja_da_de_baja_su_descuento_por_expiracion` | FALLÓ | `django.core.exceptions.ValidationError: {'producto': ['El producto debe estar activo y ser expirable.']}` |
| CP-338 | `test_da_de_baja_su_descuento_por_expiracion[True]` | FALLÓ | `django.core.exceptions.ValidationError: {'producto': ['El producto debe estar activo y ser expirable.']}` |

## 4. Ejecución 3: CP-349 con el descuento por expiración dado de baja (copia)

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-349 | `test_nombres_de_sus_descuentos[False-esperado0]` | PASÓ | — |
| CP-349 | `test_nombres_de_sus_descuentos[True-esperado1]` | FALLÓ | `AssertionError: assert ['Invierno', ...miento latex'] == ['Invierno', 'Verano']` |
| CP-350 | `test_sin_descuentos` | PASÓ | — |

Todos los casos del paso 2 **fallan por su regla**: los puntos de contacto, por no estar implementados; CP-351, porque el producto dado de baja recibe el 20 %; el caso nuevo de CP-338 y CP-109, porque el descuento rechaza la baja (D-177); el caso nuevo de CP-349, porque informa el descuento dado de baja. Los casos que ya pasaban en cada copia siguen pasando.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_3.md`).
