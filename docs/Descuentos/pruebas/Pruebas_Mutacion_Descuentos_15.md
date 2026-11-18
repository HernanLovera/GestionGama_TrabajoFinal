# Pruebas: verificación por mutación, Descuentos, ejecución 15

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos: paso 11c-1, la carga automática de los lotes |
| **Pruebas** | `apps/descuentos/tests/test_vistas_lotes.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_15.md](Pruebas_FVerde_Descuentos_15.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_14.md](Pruebas_Mutacion_Descuentos_14.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en las vistas, el servicio o la plantilla) y se corrieron las pruebas del paso. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | DEP-07b no controla el permiso de cargar lotes | CP-476 | `test_cuando_no_corresponde_no_hay_ventana`, `test_sin_el_permiso_de_cargar_lotes_recarga`, `test_sin_el_permiso_de_cargar_lotes_sigue_como_antes` | Detectada |
| M02 | DEP-07b toma en cuenta un descuento dado de baja | CP-476 | `test_cuando_no_corresponde_no_hay_ventana`, `test_un_producto_con_su_descuento_dado_de_baja_admite_otro` | Detectada |
| M03 | DEP-07b pide la carga aunque no haya unidades por cargar | CP-476 | `test_cuando_no_corresponde_no_hay_ventana`, `test_despues_del_paquete_se_pide_el_del_fraccionado` | Detectada |
| M04 | DEP-07b devuelve la ventana manual | CP-476 | `test_con_stock_se_abre_la_carga_de_lotes`, `test_con_unidades_por_cargar_devuelve_la_ventana`, `test_confirmar_registra_el_descuento`, `test_despues_del_paquete_se_pide_el_del_fraccionado`, `test_fraccionado_que_ya_tiene_descuento`, `test_un_producto_con_su_descuento_dado_de_baja_admite_otro`, `test_valores_limite_validos` | Detectada |
| M05 | la carga automática se abre como la manual | CP-477 | `test_con_stock_se_abre_la_carga_de_lotes`, `test_la_ventana_automatica_no_se_puede_cerrar`, `test_la_ventana_sigue_siendo_automatica` | Detectada |
| M06 | la carga automática tiene "Cancelar" | CP-477 | `test_la_ventana_automatica_no_se_puede_cerrar`, `test_la_ventana_sigue_siendo_automatica` | Detectada |
| M07 | la carga automática no tiene la nota | CP-477 | `test_con_stock_se_abre_la_carga_de_lotes`, `test_la_ventana_automatica_no_se_puede_cerrar`, `test_la_ventana_sigue_siendo_automatica` | Detectada |
| M08 | después de "+" o "-" deja de ser automática | CP-478 | `test_la_ventana_sigue_siendo_automatica` | Detectada |
| M09 | la carga automática no pide la sesión | CP-479 | `test_acceso_a_la_carga_automatica` | Detectada |
| M10 | la carga automática pide otro permiso | CP-479 | `test_acceso_a_la_carga_automatica` | Detectada |
| M11 | "Modificar lotes" abre la ventana automática | CP-457 | `test_la_ventana_empieza_con_los_lotes_guardados` | Detectada |
| M12 | al confirmar la carga no se sigue con lo anotado | CP-431 | `test_despues_del_paquete_se_pide_el_del_fraccionado` | Detectada |
| M13 | la carga automática pierde lo anotado al abrirse | CP-431 | `test_despues_del_paquete_se_pide_el_del_fraccionado` | Detectada |
| M14 | el alta automática anota que se recarga en lugar del fraccionado | CP-431 | `test_despues_del_paquete_se_pide_el_del_fraccionado` | Detectada |
| M15 | el alta automática no pide la carga de lotes | CP-427, CP-429, CP-431, CP-432, CP-435 | `test_con_stock_se_abre_la_carga_de_lotes`, `test_confirmar_registra_el_descuento`, `test_despues_del_paquete_se_pide_el_del_fraccionado`, `test_fraccionado_que_ya_tiene_descuento`, `test_valores_limite_validos` | Detectada |
| M16 | el alta manual no pide la carga de lotes | CP-441, CP-442, CP-444, CP-447 | `test_con_stock_se_abre_la_carga_de_lotes`, `test_confirmar_registra_el_descuento`, `test_un_producto_con_su_descuento_dado_de_baja_admite_otro`, `test_valores_limite_validos` | Detectada |

**16 de 16 detectadas.**

## 3. Conclusión

Las 16 reglas del paso quedan detectadas por un caso de su propia regla: DEP-07b (CP-476), la ventana automática y su acceso (CP-477 a CP-479), que "Modificar lotes" siga siendo la ventana manual (CP-457), lo que sigue a la carga en el alta automática (CP-431) y que el alta automática y la manual pidan la carga (CP-427, CP-429, CP-431, CP-432, CP-435, CP-441, CP-442, CP-444 y CP-447). La notificación de las unidades sin cargar (D-254) queda para el módulo de notificaciones.
