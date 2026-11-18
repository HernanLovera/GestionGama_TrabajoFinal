# Pruebas — Fase verde 36 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 19/10/2026 |
| **Módulo** | Gestión de inventario: el stock no se modifica a mano (D-179 a D-181) |
| **Pruebas** | Todas las del proyecto; detalle de los casos modificados |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_35.md](Pruebas_FRoja_Inventario_35.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-053): la modificación del empaquetado y del fraccionado ya no recibe el stock; los formularios y las plantillas de modificación pierden el campo; `save()` pierde `iniciar_reposicion`; el admin deja de solo lectura, al modificar, los datos que la pantalla no permite cambiar. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **835** |
| Pasaron (`.`) | **826** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **9** |

Hay menos casos que en la fase verde 3 de descuentos (844): se eliminaron CP-66, CP-78 y CP-210 y los casos de stock inválido de CP-67, CP-77, CP-212 y CP-213; CP-96 suma un caso.

## 2. Casos modificados

| CP | Caso | Resultado |
|---|---|---|
| CP-61 | `test_modifica_los_datos_permitidos` | PASÓ |
| CP-64 | `test_no_altera_los_datos_propios_del_fraccionado` | PASÓ |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[cant_reposicion-0]` | PASÓ |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[cant_reposicion-None]` | PASÓ |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[categoria-None]` | PASÓ |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[marca-None]` | PASÓ |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[modelo-None]` | PASÓ |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[nombre-None]` | PASÓ |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[nombre-]` | PASÓ |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[nombre-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx]` | PASÓ |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[precio_compra-valor0]` | PASÓ |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[precio_compra-valor1]` | PASÓ |
| CP-67 | `test_datos_invalidos_no_modifican_el_producto[tamano-None]` | PASÓ |
| CP-76 | `test_modifica_el_nombre` | PASÓ |
| CP-77 | `test_datos_invalidos[None]` | PASÓ |
| CP-77 | `test_datos_invalidos[]` | PASÓ |
| CP-96 | `test_fraccionar_bajo_el_umbral_inicia_la_reposicion[fraccionar]` | PASÓ |
| CP-96 | `test_fraccionar_bajo_el_umbral_inicia_la_reposicion[otro_proceso]` | PASÓ |
| CP-98 | `test_operaciones_que_no_inician_la_reposicion[alta]` | PASÓ |
| CP-98 | `test_operaciones_que_no_inician_la_reposicion[cambiar_formula]` | PASÓ |
| CP-98 | `test_operaciones_que_no_inician_la_reposicion[modificar_producto]` | PASÓ |
| CP-98 | `test_operaciones_que_no_inician_la_reposicion[modificar_umbral]` | PASÓ |
| CP-103 | `test_aumento_de_stock_solicita_cargar_lotes[fraccionado]` | PASÓ |
| CP-103 | `test_aumento_de_stock_solicita_cargar_lotes[paquete]` | PASÓ |
| CP-104 | `test_disminucion_de_stock_descuenta_de_los_lotes[fraccionado]` | PASÓ |
| CP-104 | `test_disminucion_de_stock_descuenta_de_los_lotes[paquete]` | PASÓ |
| CP-105 | `test_operaciones_que_no_ajustan_lotes[alta]` | PASÓ |
| CP-105 | `test_operaciones_que_no_ajustan_lotes[fraccionar]` | PASÓ |
| CP-105 | `test_operaciones_que_no_ajustan_lotes[no_expirable]` | PASÓ |
| CP-105 | `test_operaciones_que_no_ajustan_lotes[sin_cambio_de_stock]` | PASÓ |
| CP-112 | `test_aumento_de_stock_pide_cargar_lotes` | OMITIDA |
| CP-126 | `test_falla_del_aviso_deshace_el_cambio_de_stock[nuevo_stock0-apps.inventario.models.solicitar_carga_de_lotes]` | PASÓ |
| CP-126 | `test_falla_del_aviso_deshace_el_cambio_de_stock[nuevo_stock1-apps.inventario.models.descontar_unidades_de_lotes]` | PASÓ |
| CP-126 | `test_falla_del_aviso_deshace_el_cambio_de_stock_del_fraccionado[anterior0-nuevo0-apps.inventario.models.solicitar_carga_de_lotes]` | PASÓ |
| CP-126 | `test_falla_del_aviso_deshace_el_cambio_de_stock_del_fraccionado[anterior1-nuevo1-apps.inventario.models.descontar_unidades_de_lotes]` | PASÓ |
| CP-127 | `test_disminucion_de_stock_descuenta_de_los_lotes` | PASÓ |
| CP-202 | `test_formulario_del_empaquetado_con_sus_datos_actuales` | PASÓ |
| CP-203 | `test_formulario_del_fraccionado_con_sus_datos_actuales` | PASÓ |
| CP-206 | `test_cancelar_vuelve_al_formulario_con_los_cambios` | PASÓ |
| CP-207 | `test_confirmar_modifica_el_empaquetado` | PASÓ |
| CP-209 | `test_confirmar_modifica_el_fraccionado` | PASÓ |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios0-nombre]` | PASÓ |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios1-marca]` | PASÓ |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios2-precio_compra]` | PASÓ |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios3-precio_compra]` | PASÓ |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios4-precio_compra]` | PASÓ |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios5-precio_compra]` | PASÓ |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios6-cant_reposicion]` | PASÓ |
| CP-212 | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios7-cant_reposicion]` | PASÓ |
| CP-213 | `test_un_dato_invalido_del_fraccionado_se_informa_en_su_campo` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 35 pasan. El resto del proyecto no cambió.
