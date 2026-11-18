# Pruebas — Fase verde 11 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Módulo** | Gestión de descuentos: paso 10, alta manual del descuento por expiración |
| **Pruebas** | Todas las del proyecto; detalle de CP-436 a CP-447 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_12.md](Pruebas_FRoja_Descuentos_12.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-064). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1071** |
| Pasaron (`.`) | **1061** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **10** |

## 2. Casos del paso 10

| CP | Caso | Resultado |
|---|---|---|
| CP-436 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:agregar_expiracion-get]` | PASÓ |
| CP-436 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:aplicar_expiracion-post]` | PASÓ |
| CP-437 | `test_boton_de_alta_segun_el_permiso[False]` | PASÓ |
| CP-437 | `test_boton_de_alta_segun_el_permiso[True]` | PASÓ |
| CP-438 | `test_sin_el_permiso_de_alta` | PASÓ |
| CP-439 | `test_la_ventana_ofrece_solo_los_productos_admitidos` | PASÓ |
| CP-440 | `test_sin_productos_admitidos` | PASÓ |
| CP-441 | `test_confirmar_registra_el_descuento` | PASÓ |
| CP-442 | `test_un_producto_con_su_descuento_dado_de_baja_admite_otro` | PASÓ |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios0-producto]` | PASÓ |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios1-nombre_desc]` | PASÓ |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios10-dias_anticipacion]` | PASÓ |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios11-dias_anticipacion]` | PASÓ |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios2-porcentaje_desc]` | PASÓ |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios3-dias_anticipacion]` | PASÓ |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios4-nombre_desc]` | PASÓ |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios5-porcentaje_desc]` | PASÓ |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios6-porcentaje_desc]` | PASÓ |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios7-porcentaje_desc]` | PASÓ |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios8-porcentaje_desc]` | PASÓ |
| CP-443 | `test_un_dato_invalido_se_informa_en_su_campo[cambios9-dias_anticipacion]` | PASÓ |
| CP-444 | `test_valores_limite_validos[cambios0]` | PASÓ |
| CP-444 | `test_valores_limite_validos[cambios1]` | PASÓ |
| CP-444 | `test_valores_limite_validos[cambios2]` | PASÓ |
| CP-444 | `test_valores_limite_validos[cambios3]` | PASÓ |
| CP-445 | `test_al_confirmar_el_producto_ya_no_se_admite[con_descuento]` | PASÓ |
| CP-445 | `test_al_confirmar_el_producto_ya_no_se_admite[dado_de_baja]` | PASÓ |
| CP-445 | `test_al_confirmar_el_producto_ya_no_se_admite[inexistente]` | PASÓ |
| CP-445 | `test_al_confirmar_el_producto_ya_no_se_admite[no_expirable]` | PASÓ |
| CP-446 | `test_falla_inesperada_al_registrar` | PASÓ |
| CP-447 | `test_con_stock_se_abre_la_carga_de_lotes` | OMITIDA |

**Interpretación.** Todos los casos que fallaban en la fase roja 12 pasan. CP-447 sigue omitida hasta el paso 11. El resto del proyecto no cambió.
