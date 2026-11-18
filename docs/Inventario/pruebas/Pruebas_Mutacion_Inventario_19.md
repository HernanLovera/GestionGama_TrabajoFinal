# Pruebas: verificación por mutación, Inventario, ejecución 19

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de inventario: el pedido del descuento por expiración en el alta (DEP-07a, D-216 a D-218) |
| **Pruebas** | `apps/inventario/tests/test_vistas_alta_producto.py` y `apps/inventario/tests/test_models.py` |
| **Fase verde** | [Pruebas_FVerde_Inventario_37.md](Pruebas_FVerde_Inventario_37.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_18.md](Pruebas_Mutacion_Inventario_18.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en la vista del alta o en el alta del modelo) y se corrieron las pruebas indicadas. Una mutación está detectada si algún caso que pasaba antes falla. Incluye las reglas de "no ocurre" que pasaban en la fase roja 36 (M03 y M04, de CP-101).

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | el alta del modelo vuelve a avisar a descuentos | CP-100, CP-102 | 28 casos, entre ellos `test_aumento_de_stock_solicita_cargar_lotes`, `test_baja_da_de_baja_su_descuento_por_expiracion`, `test_confirmar_un_expirable_abre_la_ventana_del_descuento` | Detectada |
| M02 | un expirable no pide su descuento | CP-100, CP-101, CP-102 | `test_confirmar_un_expirable_abre_la_ventana_del_descuento`, `test_cuando_no_se_pide_el_descuento`, `test_falla_del_modulo_de_descuentos_despues_del_alta` | Detectada |
| M03 | un producto no expirable también pide el descuento | CP-101 | `test_cuando_no_se_pide_el_descuento` | Detectada |
| M04 | se pide el descuento aunque el alta haya fallado | CP-101 | `test_cuando_no_se_pide_el_descuento`, `test_falla_inesperada_al_registrar` | Detectada |
| M05 | el descuento no se pide con el usuario | CP-100 | `test_confirmar_un_expirable_abre_la_ventana_del_descuento` | Detectada |
| M06 | inventario pide también el descuento del fraccionado | CP-100 | `test_confirmar_un_expirable_abre_la_ventana_del_descuento` | Detectada |
| M07 | la respuesta no lleva a la ventana del descuento | CP-100 | `test_confirmar_un_expirable_abre_la_ventana_del_descuento` | Detectada |
| M08 | sin ventana (sin el permiso) igual se redirige | CP-101 | `test_cuando_no_se_pide_el_descuento` | Detectada |
| M09 | una falla de descuentos deshace el alta | CP-102 | `test_falla_del_modulo_de_descuentos_despues_del_alta` | Detectada |
| M10 | la falla de descuentos no se avisa | CP-102 | `test_falla_del_modulo_de_descuentos_despues_del_alta` | Detectada |
| M11 | con ventana no se guarda el mensaje de éxito del alta | CP-100 | `test_confirmar_un_expirable_abre_la_ventana_del_descuento`, `test_cuando_no_se_pide_el_descuento` | Detectada |

**11 de 11 detectadas.**

## 3. Conclusión

Todas las reglas de la corrección quedan detectadas por un caso de su propia regla.
