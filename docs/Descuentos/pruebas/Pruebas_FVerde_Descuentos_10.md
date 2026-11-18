# Pruebas — Fase verde 10 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de descuentos: paso 9, alta automática del descuento por expiración |
| **Pruebas** | Todas las del proyecto; detalle de CP-111 y CP-423 a CP-435 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_11.md](Pruebas_FRoja_Descuentos_11.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-062). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1040** |
| Pasaron (`.`) | **1031** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **9** |

## 2. Casos del paso 9

| CP | Caso | Resultado |
|---|---|---|
| CP-111 | `test_alta_de_un_expirable_con_el_modulo_real` | PASÓ |
| CP-423 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:alta_automatica_expiracion-get]` | PASÓ |
| CP-423 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:aplicar_alta_automatica_expiracion-post]` | PASÓ |
| CP-423 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:cancelar_alta_automatica_expiracion-post]` | PASÓ |
| CP-424 | `test_con_el_permiso_devuelve_la_ventana_del_producto[empleado]` | PASÓ |
| CP-424 | `test_con_el_permiso_devuelve_la_ventana_del_producto[gerente]` | PASÓ |
| CP-424 | `test_sin_el_permiso_no_hay_ventana` | PASÓ |
| CP-425 | `test_sin_el_permiso_de_alta` | PASÓ |
| CP-426 | `test_la_ventana_muestra_el_producto_y_el_formulario_vacio` | PASÓ |
| CP-427 | `test_confirmar_registra_el_descuento` | PASÓ |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios0-nombre_desc]` | PASÓ |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios1-porcentaje_desc]` | PASÓ |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios10-dias_anticipacion]` | PASÓ |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios2-dias_anticipacion]` | PASÓ |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios3-nombre_desc]` | PASÓ |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios4-porcentaje_desc]` | PASÓ |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios5-porcentaje_desc]` | PASÓ |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios6-porcentaje_desc]` | PASÓ |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios7-porcentaje_desc]` | PASÓ |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios8-dias_anticipacion]` | PASÓ |
| CP-428 | `test_un_dato_invalido_se_informa_en_su_campo[cambios9-dias_anticipacion]` | PASÓ |
| CP-429 | `test_valores_limite_validos[cambios0]` | PASÓ |
| CP-429 | `test_valores_limite_validos[cambios1]` | PASÓ |
| CP-429 | `test_valores_limite_validos[cambios2]` | PASÓ |
| CP-429 | `test_valores_limite_validos[cambios3]` | PASÓ |
| CP-430 | `test_cancelar_no_crea_el_descuento` | PASÓ |
| CP-431 | `test_despues_del_paquete_se_pide_el_del_fraccionado[cancelar]` | PASÓ |
| CP-431 | `test_despues_del_paquete_se_pide_el_del_fraccionado[confirmar]` | PASÓ |
| CP-432 | `test_fraccionado_que_ya_tiene_descuento` | PASÓ |
| CP-433 | `test_producto_que_no_admite_el_alta[con_descuento-ya tiene un descuento]` | PASÓ |
| CP-433 | `test_producto_que_no_admite_el_alta[dado_de_baja-no existe]` | PASÓ |
| CP-433 | `test_producto_que_no_admite_el_alta[inexistente-no existe]` | PASÓ |
| CP-433 | `test_producto_que_no_admite_el_alta[no_expirable-no es expirable]` | PASÓ |
| CP-434 | `test_falla_inesperada_al_registrar[empaquetado]` | PASÓ |
| CP-434 | `test_falla_inesperada_al_registrar[fraccionable]` | PASÓ |
| CP-435 | `test_con_stock_se_abre_la_carga_de_lotes` | OMITIDA |

**Interpretación.** Todos los casos que fallaban en la fase roja 11 pasan, incluida la integración CP-111, que deja de estar omitida. CP-435 (la carga de lotes al crear el descuento de un producto con stock) sigue omitida hasta el paso 11. El resto del proyecto no cambió.
