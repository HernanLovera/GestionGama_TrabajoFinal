# Pruebas — Fase roja 35 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 19/10/2026 |
| **Módulo** | Gestión de inventario: el stock no se modifica a mano (D-179 a D-181) |
| **Pruebas** | `apps/inventario/tests/test_models.py` y `apps/inventario/tests/test_vistas_modificar_producto.py` |
| **Documentos de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md), [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_35.md](Pruebas_FVerde_Inventario_35.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor: CP-61, CP-64, CP-67, CP-76, CP-77, CP-96, CP-98, CP-103 a CP-105, CP-112, CP-126, CP-127, CP-202, CP-203, CP-206, CP-207, CP-209, CP-212 y CP-213 modificados; CP-66, CP-78 y CP-210 eliminados. |

---

## 1. Método

El código todavía permitía modificar el stock, así que no hizo falta vaciar nada: la ejecución se hizo en el proyecto.

**Ejecución:** `pytest apps/inventario/tests/test_models.py apps/inventario/tests/test_vistas_modificar_producto.py --no-migrations`

## 2. Resumen

| Dato | Cantidad |
|---|---|
| Casos ejecutados | 335 |
| Pasaron | 296 |
| Fallaron | 33 |
| Omitidos | 6 |

## 3. Casos modificados y casos que fallan

| CP | Caso | Tipo | Resultado | Error obtenido |
|---|---|---|---|---|
| CP-61 | `test_modifica_los_datos_permitidos` | modificado | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-62 | `test_recalcula_el_precio_de_venta` | sin cambios (usa la modificación) | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-63 | `test_propaga_los_cambios_al_fraccionado` | sin cambios (usa la modificación) | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-64 | `test_no_altera_los_datos_propios_del_fraccionado` | modificado | FALLÓ | `TypeError: ProductoFraccionado.modificar() missing 1 required positional argument: 'cant_stock'` |
| CP-65 | `test_precio_de_compra_vacio_o_cero` | sin cambios (usa la modificación) | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[cant_reposicion-0]` | modificado | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[cant_reposicion-None]` | modificado | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[categoria-None]` | modificado | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[marca-None]` | modificado | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[modelo-None]` | modificado | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[nombre-None]` | modificado | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[nombre-]` | modificado | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[nombre-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx]` | modificado | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[precio_compra-valor0]` | modificado | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[precio_compra-valor1]` | modificado | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[tamano-None]` | modificado | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-76 | `test_modifica_el_nombre` | modificado | FALLÓ | `TypeError: ProductoFraccionado.modificar() missing 1 required positional argument: 'cant_stock'` |
| CP-77 | `test_datos_invalidos[None]` | modificado | FALLÓ | `TypeError: ProductoFraccionado.modificar() missing 1 required positional argument: 'cant_stock'` |
| CP-77 | `test_datos_invalidos[]` | modificado | FALLÓ | `TypeError: ProductoFraccionado.modificar() missing 1 required positional argument: 'cant_stock'` |
| CP-96 | `test_fraccionar_bajo_el_umbral_inicia_la_reposicion[fraccionar]` | modificado | PASÓ | — |
| CP-96 | `test_fraccionar_bajo_el_umbral_inicia_la_reposicion[otro_proceso]` | modificado | PASÓ | — |
| CP-98 | `test_operaciones_que_no_inician_la_reposicion[alta]` | modificado | PASÓ | — |
| CP-98 | `test_operaciones_que_no_inician_la_reposicion[cambiar_formula]` | modificado | PASÓ | — |
| CP-98 | `test_operaciones_que_no_inician_la_reposicion[modificar_producto]` | modificado | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-98 | `test_operaciones_que_no_inician_la_reposicion[modificar_umbral]` | modificado | PASÓ | — |
| CP-103 | `test_aumento_de_stock_solicita_cargar_lotes[fraccionado]` | modificado | PASÓ | — |
| CP-103 | `test_aumento_de_stock_solicita_cargar_lotes[paquete]` | modificado | PASÓ | — |
| CP-104 | `test_disminucion_de_stock_descuenta_de_los_lotes[fraccionado]` | modificado | PASÓ | — |
| CP-104 | `test_disminucion_de_stock_descuenta_de_los_lotes[paquete]` | modificado | PASÓ | — |
| CP-105 | `test_operaciones_que_no_ajustan_lotes[alta]` | modificado | PASÓ | — |
| CP-105 | `test_operaciones_que_no_ajustan_lotes[fraccionar]` | modificado | PASÓ | — |
| CP-105 | `test_operaciones_que_no_ajustan_lotes[no_expirable]` | modificado | PASÓ | — |
| CP-105 | `test_operaciones_que_no_ajustan_lotes[sin_cambio_de_stock]` | modificado | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-112 | `test_aumento_de_stock_pide_cargar_lotes` | modificado | OMITIDA | — |
| CP-115 | `test_precio_de_venta_fuera_de_rango_al_modificar[precio0-True]` | sin cambios (usa la modificación) | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-115 | `test_precio_de_venta_fuera_de_rango_al_modificar[precio1-False]` | sin cambios (usa la modificación) | FALLÓ | `TypeError: ProductoEmpaquetado.modificar() missing 1 required keyword-only argument: 'cant_stock'` |
| CP-126 | `test_falla_del_aviso_deshace_el_cambio_de_stock[nuevo_stock0-apps.inventario.models.solicitar_carga_de_lotes]` | modificado | PASÓ | — |
| CP-126 | `test_falla_del_aviso_deshace_el_cambio_de_stock[nuevo_stock1-apps.inventario.models.descontar_unidades_de_lotes]` | modificado | PASÓ | — |
| CP-126 | `test_falla_del_aviso_deshace_el_cambio_de_stock_del_fraccionado[anterior0-nuevo0-apps.inventario.models.solicitar_carga_de_lotes]` | modificado | PASÓ | — |
| CP-126 | `test_falla_del_aviso_deshace_el_cambio_de_stock_del_fraccionado[anterior1-nuevo1-apps.inventario.models.descontar_unidades_de_lotes]` | modificado | PASÓ | — |
| CP-127 | `test_disminucion_de_stock_descuenta_de_los_lotes` | modificado | PASÓ | — |
| CP-202 | `test_formulario_del_empaquetado_con_sus_datos_actuales` | modificado | FALLÓ | `AssertionError: assert {'cant_reposi...'nombre', ...} == {'cant_reposi..._compra', ...}` |
| CP-203 | `test_formulario_del_fraccionado_con_sus_datos_actuales` | modificado | FALLÓ | `AssertionError: assert {'cant_stock', 'nombre'} == {'nombre'}` |
| CP-205 | `test_guardar_pide_confirmacion_sin_modificar` | sin cambios (usa la modificación) | FALLÓ | `assert 'está seguro' in '\n\n<div class="modal-fondo">\n <div class="modal-caja" role="dialog" aria-modal="true"\n aria-…` |
| CP-206 | `test_cancelar_vuelve_al_formulario_con_los_cambios` | modificado | PASÓ | — |
| CP-207 | `test_confirmar_modifica_el_empaquetado` | modificado | FALLÓ | `AssertionError: assert Decimal('35.00') == 40` |
| CP-208 | `test_modificar_un_empaquetado_actualiza_su_fraccionado` | sin cambios (usa la modificación) | FALLÓ | `assert <Marca: Bahco> == <Marca: Stanley>` |
| CP-209 | `test_confirmar_modifica_el_fraccionado` | modificado | FALLÓ | `AssertionError: assert Decimal('15.00') == 0` |
| CP-211 | `test_precio_de_compra_cero_es_valido` | sin cambios (usa la modificación) | FALLÓ | `AssertionError: assert (Decimal('1000.00') == 0)` |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios0-nombre]` | modificado | PASÓ | — |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios1-marca]` | modificado | PASÓ | — |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios2-precio_compra]` | modificado | PASÓ | — |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios3-precio_compra]` | modificado | PASÓ | — |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios4-precio_compra]` | modificado | PASÓ | — |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios5-precio_compra]` | modificado | PASÓ | — |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios6-cant_reposicion]` | modificado | PASÓ | — |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios7-cant_reposicion]` | modificado | PASÓ | — |
| CP-213 | `test_un_dato_invalido_del_fraccionado_se_informa_en_su_campo` | modificado | PASÓ | — |
| CP-214 | `test_largo_del_nombre[fraccionado-100-True]` | sin cambios (usa la modificación) | FALLÓ | `assert ('está seguro' in '\n\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angosta" role="dialog" aria-…` |
| CP-214 | `test_largo_del_nombre[paquete-89-True]` | sin cambios (usa la modificación) | FALLÓ | `assert ('está seguro' in '\n\n<div class="modal-fondo">\n <div class="modal-caja" role="dialog" aria-modal="true"\n aria…` |
| CP-216 | `test_falla_inesperada_al_modificar` | sin cambios (usa la modificación) | FALLÓ | `assert None == 'true'` |

**Interpretación.** Fallan por la regla nueva: la modificación del empaquetado todavía exige el stock (también fallan los casos de la modificación que no tocan el stock, CP-62, CP-63, CP-65 y CP-115, porque llaman a la misma operación), la del fraccionado todavía recibe nombre y stock, y los formularios todavía tienen el campo de stock. Los casos modificados que pasan (las reacciones al cambio de stock, CP-96, CP-103 a CP-105, CP-126 y CP-127, y los de la pantalla que ya no envían el stock) verifican reglas que el código ya cumplía con un proceso que cambia el stock (D-180).

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Inventario_36.md`).
