# Pruebas: verificación por mutación, Inventario, ejecución 20

| | |
|---|---|
| **Fecha** | 25/10/2026 |
| **Módulo** | Gestión de inventario: historial de cambios del producto |
| **Pruebas** | `apps/descuentos/tests/test_vistas_lotes.py` |
| **Fase verde** | [Pruebas_FVerde_Inventario_38.md](Pruebas_FVerde_Inventario_38.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_19.md](Pruebas_Mutacion_Inventario_19.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en las vistas, el servicio o la plantilla) y se corrieron las pruebas del historial. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | el empaquetado no registra | CP-537, CP-539 | `test_el_alta_de_un_fraccionable_registra_los_dos`, `test_el_alta_registra_el_estado_inicial`, `test_el_historial_se_consulta_en_el_admin`, `test_el_stock_y_la_baja_no_se_registran`, `test_la_baja_conserva_el_historial`, `test_lo_que_hereda_el_fraccionado_tambien_se_registra`, `test_modificar_el_fraccionado_registra_solo_el_fraccionado`, `test_modificar_el_umbral_registra`, `test_modificar_la_formula_registra_los_precios_que_cambian`, `test_modificar_registra_el_estado_nuevo`, `test_modificar_sin_cambios_no_registra`, `test_modificar_una_clasificacion_registra_el_nombre`, `test_poblar_inventario_registra_el_alta_de_cada_producto`, `test_si_falla_el_registro_no_se_guarda_nada` | Detectada |
| M02 | el fraccionado no registra su alta ni su modificación | CP-538, CP-544 | `test_el_alta_de_un_fraccionable_registra_los_dos`, `test_lo_que_hereda_el_fraccionado_tambien_se_registra`, `test_modificar_el_fraccionado_registra_solo_el_fraccionado`, `test_modificar_la_formula_registra_los_precios_que_cambian`, `test_poblar_inventario_registra_el_alta_de_cada_producto` | Detectada |
| M03 | lo que hereda el fraccionado no se registra | CP-541, CP-545 | `test_lo_que_hereda_el_fraccionado_tambien_se_registra`, `test_modificar_la_formula_registra_los_precios_que_cambian` | Detectada |
| M04 | se registra aunque no cambie nada | CP-542, CP-546 | `test_el_stock_y_la_baja_no_se_registran`, `test_la_baja_conserva_el_historial`, `test_lo_que_hereda_el_fraccionado_tambien_se_registra`, `test_modificar_sin_cambios_no_registra` | Detectada |
| M05 | el nombre no forma parte del estado | CP-539 | `test_el_alta_de_un_fraccionable_registra_los_dos`, `test_el_alta_registra_el_estado_inicial`, `test_la_baja_conserva_el_historial`, `test_lo_que_hereda_el_fraccionado_tambien_se_registra`, `test_modificar_el_fraccionado_registra_solo_el_fraccionado`, `test_modificar_el_umbral_registra`, `test_modificar_registra_el_estado_nuevo`, `test_modificar_una_clasificacion_registra_el_nombre`, `test_si_falla_el_registro_no_se_guarda_nada` | Detectada |
| M06 | la clasificación no se guarda por su nombre | CP-537, CP-540 | `test_el_alta_de_un_fraccionable_registra_los_dos`, `test_el_alta_registra_el_estado_inicial`, `test_lo_que_hereda_el_fraccionado_tambien_se_registra`, `test_modificar_el_umbral_registra`, `test_modificar_registra_el_estado_nuevo`, `test_modificar_una_clasificacion_registra_el_nombre` | Detectada |
| M07 | el umbral no forma parte del estado | CP-543 | `test_el_alta_registra_el_estado_inicial`, `test_modificar_el_umbral_registra`, `test_modificar_registra_el_estado_nuevo`, `test_modificar_una_clasificacion_registra_el_nombre` | Detectada |
| M08 | el fraccionado guarda el precio de compra del paquete | CP-538 | `test_el_alta_de_un_fraccionable_registra_los_dos` | Detectada |
| M09 | el registro se hace fuera de la transacción del guardado | CP-547 | `test_si_falla_el_registro_no_se_guarda_nada` | Detectada |
| M10 | el historial no se borra con el producto | CP-549 | `test_poblar_inventario_registra_el_alta_de_cada_producto` | Detectada |
| M11 | el admin permite borrar entradas | CP-550 | `test_el_historial_se_consulta_en_el_admin` | Detectada |

**11 de 11 detectadas.**

## 3. Conclusión

Todas las reglas del historial quedan detectadas por un caso de su propia regla: quién registra (el empaquetado, el fraccionado y lo que este hereda), qué se registra y cuándo no (sin cambios, el stock y la baja), que la entrada se guarde en la misma operación, que se borre solo con el producto y que el admin no permita editarla.
