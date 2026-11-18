# Pruebas: verificación por mutación, Descuentos, ejecución 20

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos: paso 15, herramientas |
| **Pruebas** | `apps/descuentos/tests/test_vistas_lotes.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_20.md](Pruebas_FVerde_Descuentos_20.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_19.md](Pruebas_Mutacion_Descuentos_19.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en las vistas, el servicio o la plantilla) y se corrieron las pruebas del paso. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | la tarea se programa a otra hora | CP-520 | `test_esta_programada_a_las_cero_horas` | Detectada |
| M02 | la tarea no quita los lotes vencidos | CP-521 | `test_bajo_el_umbral_se_inicia_la_reposicion`, `test_quita_los_lotes_vencidos_y_lo_anuncia`, `test_una_falla_no_frena_a_los_demas` | Detectada |
| M03 | el vencimiento se anuncia con otro nombre de operación | CP-521 | `test_quita_los_lotes_vencidos_y_lo_anuncia`, `test_una_falla_no_frena_a_los_demas` | Detectada |
| M04 | el anuncio lleva un usuario | CP-521 | `test_quita_los_lotes_vencidos_y_lo_anuncia`, `test_una_falla_no_frena_a_los_demas` | Detectada |
| M05 | sin lotes vencidos no se recalcula el estado | CP-522 | `test_un_lote_que_entra_en_la_anticipacion` | Detectada |
| M06 | no se anuncia el inicio de un descuento por expiración | CP-522 | `test_un_lote_que_entra_en_la_anticipacion` | Detectada |
| M07 | no se anuncia el fin de un descuento por expiración | CP-521 | `test_quita_los_lotes_vencidos_y_lo_anuncia` | Detectada |
| M08 | se anuncia el estado aunque no cambie | CP-523 | `test_sin_cambios_no_se_anuncia_nada` | Detectada |
| M09 | se procesan los dados de baja | CP-524 | `test_los_dados_de_baja_no_se_procesan` | Detectada |
| M10 | no se anuncia el inicio de un plazo | CP-526 | `test_descuentos_por_plazo_que_entran_o_salen_de_vigencia` | Detectada |
| M11 | no se anuncia el fin de un plazo | CP-526 | `test_descuentos_por_plazo_que_entran_o_salen_de_vigencia` | Detectada |
| M12 | se anuncia un plazo que sigue en curso | CP-526 | `test_descuentos_por_plazo_que_entran_o_salen_de_vigencia` | Detectada |
| M13 | una falla frena a los demás | CP-527 | `test_una_falla_no_frena_a_los_demas` | Detectada |
| M14 | el admin permite borrar descuentos | CP-528 | `test_nada_se_borra_ni_se_agrega_desde_el_admin` | Detectada |
| M15 | el admin permite modificar los lotes | CP-529 | `test_los_lotes_solo_se_consultan` | Detectada |
| M16 | el admin permite editar las fechas de un plazo | CP-530 | `test_en_la_modificacion_solo_se_editan_el_nombre_y_el_porcentaje` | Detectada |
| M17 | la acción de baja no informa el error del modelo | CP-531 | `test_la_baja_usa_la_operacion_del_modelo` | Detectada |
| M18 | el cemento no se marca como expirable | CP-532 | `test_poblar_inventario_marca_los_expirables_y_algunos_dados_de_baja` | Detectada |
| M19 | no quedan productos dados de baja | CP-532, CP-533 | `test_poblar_descuentos_por_plazo`, `test_poblar_inventario_marca_los_expirables_y_algunos_dados_de_baja` | Detectada |
| M20 | ningún plazo queda desactivado | CP-533 | `test_poblar_descuentos_por_plazo` | Detectada |
| M21 | ningún plazo tiene un producto dado de baja | CP-533 | `test_poblar_descuentos_por_plazo` | Detectada |
| M22 | todos los expirables tienen descuento | CP-534 | `test_poblar_descuentos_por_expiracion` | Detectada |
| M23 | ningún descuento por expiración queda activo | CP-534 | `test_poblar_descuentos_por_expiracion` | Detectada |
| M24 | ningún descuento queda con unidades sin cargar | CP-534 | `test_poblar_descuentos_por_expiracion` | Detectada |
| M25 | repetir el comando duplica los descuentos por expiración | CP-535 | `test_repetir_no_duplica_y_limpiar_vuelve_a_cargar` | Detectada |
| M26 | limpiar el inventario no borra los descuentos | CP-536 | `test_limpiar_el_inventario_borra_tambien_los_descuentos` | Detectada |

**26 de 26 detectadas.**

## 3. Conclusión

Todas las reglas del paso 15 quedan detectadas por un caso de su propia regla: el horario y lo que hace la tarea, con sus anuncios y la falla de un descuento (CP-520 a CP-527), el admin (CP-528 a CP-531) y los datos de ejemplo (CP-532 a CP-536). En la primera corrida M18 (el cemento no se marca como expirable) no se detectó: los 50 productos que crea poblar_inventario por defecto no incluían ninguna bolsa de cemento. Con la aprobación del autor, CP-532 pasó a crear todas las combinaciones del catálogo y a exigir que estén todas las líneas expirables; repetida la mutación completa, CP-532 la detecta.
