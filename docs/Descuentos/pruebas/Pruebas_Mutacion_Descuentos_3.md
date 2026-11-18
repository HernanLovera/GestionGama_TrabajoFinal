# Pruebas: verificación por mutación, Descuentos, ejecución 3

| | |
|---|---|
| **Fecha** | 19/10/2026 |
| **Módulo** | Gestión de descuentos: paso 2, puntos de contacto con inventario |
| **Pruebas** | `apps/descuentos/tests/test_servicios.py`, `apps/descuentos/tests/test_models.py` y `apps/inventario/tests/test_models.py::TestIntegracionConOtrosModulos` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_3.md](Pruebas_FVerde_Descuentos_3.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_2.md](Pruebas_Mutacion_Descuentos_2.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia del proyecto se aplicó cada mutación por separado (una regla rota en `servicios.py` o en el modelo) y se corrieron las pruebas indicadas. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | el descuento por expiración no se da de baja | CP-338, CP-109 | `test_baja_da_de_baja_su_descuento_por_expiracion`, `test_da_de_baja_su_descuento_por_expiracion` | Detectada |
| M02 | se intenta dar de baja un descuento ya dado de baja | CP-340 | `test_sin_nada_que_dar_de_baja` | Detectada |
| M03 | el producto se quita de los descuentos por plazo | CP-339, CP-109 | `test_baja_da_de_baja_su_descuento_por_expiracion`, `test_conserva_los_descuentos_por_plazo` | Detectada |
| M04 | se descuentan los lotes de un descuento dado de baja | CP-342, CP-346 | `test_sin_descuento_vigente_no_hace_nada`, `test_solo_el_fraccionado_con_descuento` | Detectada |
| M05 | sin tope: se rechaza descontar más de lo cargado | CP-343, CP-348 | `test_mas_de_lo_cargado_descuenta_lo_cargado`, `test_paquete_con_menos_lotes_cargados` | Detectada |
| M06 | cuenta el descuento dado de baja del fraccionado | CP-345 | `test_solo_el_paquete_con_descuento` | Detectada |
| M07 | sin descuento del fraccionado responde lista vacía en lugar de nada | CP-345, CP-347, CP-124 | `test_fraccionar_descuenta_lotes_y_propone_los_del_fraccionado`, `test_ninguno_con_descuento`, `test_solo_el_paquete_con_descuento` | Detectada |
| M08 | no se descuentan los lotes del paquete | CP-344, CP-345, CP-348, CP-124 | `test_fraccionar_descuenta_lotes_y_propone_los_del_fraccionado`, `test_paquete_con_menos_lotes_cargados`, `test_paquete_y_fraccionado_con_descuento`, `test_solo_el_paquete_con_descuento` | Detectada |
| M09 | la propuesta no multiplica por el contenido del paquete | CP-344, CP-348, CP-124 | `test_fraccionar_descuenta_lotes_y_propone_los_del_fraccionado`, `test_paquete_con_menos_lotes_cargados`, `test_paquete_y_fraccionado_con_descuento` | Detectada |
| M10 | se informan los descuentos por plazo dados de baja | CP-349 | `test_nombres_de_sus_descuentos` | Detectada |
| M11 | se informa el descuento por expiración dado de baja | CP-349 | `test_nombres_de_sus_descuentos` | Detectada |
| M12 | los descuentos por plazo no se ordenan por nombre | CP-349 | `test_nombres_de_sus_descuentos` | Detectada |
| M13 | el de expiración va antes que los de plazo | CP-349 | `test_nombres_de_sus_descuentos` | Detectada |
| M14 | a un producto dado de baja se le aplican sus descuentos | CP-351 | `test_producto_dado_de_baja` | Detectada |
| M15 | el producto de un descuento dado de baja se sigue controlando | CP-338, CP-109 | `test_baja_da_de_baja_su_descuento_por_expiracion`, `test_da_de_baja_su_descuento_por_expiracion` | Detectada |

**15 de 15 detectadas.**

## 3. Hallazgo (decisión del autor)

En la primera corrida, M11 (DEP-10 informa el descuento por expiración dado de baja) no se detectaba: CP-349 tenía un descuento por plazo dado de baja, pero no uno por expiración. El autor aprobó agregarle a CP-349 ese caso; se lo vio fallar con la mutación ([fase roja 4](Pruebas_FRoja_Descuentos_4.md), ejecución 3) y la tabla de arriba muestra la corrida repetida de M10 a M13 con el caso agregado.

## 4. Conclusión

Todas las reglas del paso 2 quedan detectadas por un caso de su propia regla.
