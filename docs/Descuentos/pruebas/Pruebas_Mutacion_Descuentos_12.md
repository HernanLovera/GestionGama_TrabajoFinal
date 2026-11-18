# Pruebas: verificación por mutación, Descuentos, ejecución 12

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos: paso 11a, pedido de la carga de lotes y vencimiento de los lotes |
| **Pruebas** | `apps/inventario/tests/test_models.py` y `apps/descuentos/tests/test_models.py` |
| **Fase verde** | [Pruebas_FVerde_Descuentos_12.md](Pruebas_FVerde_Descuentos_12.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Descuentos_11.md](Pruebas_Mutacion_Descuentos_11.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en el modelo de inventario o en el de descuentos) y se corrieron las pruebas de los dos modelos. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | el aumento del empaquetado vuelve a avisar a descuentos | CP-103 | `test_aumento_de_stock_deja_unidades_por_cargar` | Detectada |
| M02 | el aumento del fraccionado vuelve a avisar a descuentos | CP-103 | `test_aumento_de_stock_deja_unidades_por_cargar`, `test_disminucion_de_stock_descuenta_de_los_lotes` | Detectada |
| M03 | la disminución del empaquetado no descuenta de los lotes | CP-104, CP-126 | `test_disminucion_de_stock_descuenta_de_los_lotes`, `test_falla_del_aviso_deshace_el_cambio_de_stock` | Detectada |
| M04 | la disminución del fraccionado no descuenta de los lotes | CP-104, CP-126 | `test_disminucion_de_stock_descuenta_de_los_lotes`, `test_falla_del_aviso_deshace_el_cambio_de_stock_del_fraccionado` | Detectada |
| M05 | se admite un lote de fecha pasada | CP-315 | `test_lote_invalido` | Detectada |
| M06 | un lote que vence hoy se rechaza | CP-316 | `test_fecha_minima_hoy` | Detectada |
| M07 | el lote se elimina el mismo día de su fecha | CP-328 | `test_quitar_lotes_vencidos` | Detectada |
| M08 | los lotes vencidos no se eliminan | CP-328 | `test_quitar_lotes_vencidos` | Detectada |
| M09 | un lote vencido sigue contando para aplicar el descuento | CP-448 | `test_un_lote_vence_al_terminar_el_dia_de_su_fecha` | Detectada |
| M10 | el día del vencimiento el lote ya no cuenta | CP-448 | `test_un_lote_vence_al_terminar_el_dia_de_su_fecha` | Detectada |

**10 de 10 detectadas.**

## 3. Conclusión

Todas las reglas del paso 11a quedan detectadas por un caso de su propia regla.
