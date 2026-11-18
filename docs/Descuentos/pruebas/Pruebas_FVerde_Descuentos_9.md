# Pruebas — Fase verde 9 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de descuentos: paso 8, consulta de descuento por plazo |
| **Pruebas** | Todas las del proyecto; detalle de CP-411 y CP-416 a CP-422 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_10.md](Pruebas_FRoja_Descuentos_10.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-060): la vista `ver_productos_plazo` (permiso, descuento por plazo no dado de baja, productos por nombre con su precio con descuento), la ventana de la consulta con los productos dados de baja tachados, y la confirmación de la baja que cuenta solo los productos que no están dados de baja. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1003** |
| Pasaron (`.`) | **994** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **9** |

## 2. Casos del paso 8

| CP | Caso | Resultado |
|---|---|---|
| CP-411 | `test_pedir_la_baja_muestra_la_confirmacion[dos-a 2 productos.]` | PASÓ |
| CP-411 | `test_pedir_la_baja_muestra_la_confirmacion[un_producto-a 1 producto.]` | PASÓ |
| CP-411 | `test_pedir_la_baja_muestra_la_confirmacion[uno_dado_de_baja-a 1 producto.]` | PASÓ |
| CP-416 | `test_sin_sesion_se_pide_iniciar_sesion` | PASÓ |
| CP-417 | `test_sin_el_permiso_de_ver_los_descuentos` | PASÓ |
| CP-418 | `test_ver_cuenta_todos_los_productos` | PASÓ |
| CP-419 | `test_muestra_el_descuento_y_sus_productos` | PASÓ |
| CP-420 | `test_un_producto_dado_de_baja_aparece_tachado` | PASÓ |
| CP-421 | `test_descuento_que_no_se_puede_consultar[dado_de_baja]` | PASÓ |
| CP-421 | `test_descuento_que_no_se_puede_consultar[inexistente]` | PASÓ |
| CP-421 | `test_descuento_que_no_se_puede_consultar[por_expiracion]` | PASÓ |
| CP-422 | `test_la_consulta_no_se_anuncia` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 10 pasan. El resto del proyecto no cambió.
