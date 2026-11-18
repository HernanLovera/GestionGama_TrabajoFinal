# Pruebas — Fase verde 39 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 25/10/2026 |
| **Módulo** | Gestión de inventario: la ventana del historial de un producto |
| **Pruebas** | Todas las del proyecto; detalle de CP-551 a CP-557 |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_38.md](Pruebas_FRoja_Inventario_38.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-078). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1272** |
| Pasaron (`.`) | **1265** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

## 2. Casos de la ventana del historial

| CP | Caso | Resultado |
|---|---|---|
| CP-551 | `test_sin_sesion_se_pide_iniciar_sesion` | PASÓ |
| CP-552 | `test_boton_a_la_derecha_del_nombre_en_cada_fila` | PASÓ |
| CP-553 | `test_muestra_las_entradas_de_la_mas_reciente_a_la_mas_vieja` | PASÓ |
| CP-554 | `test_un_fraccionado_no_tiene_compra_umbral_ni_reposicion` | PASÓ |
| CP-555 | `test_es_de_solo_lectura_y_no_controla_mas_que_la_sesion[dado_de_baja]` | PASÓ |
| CP-555 | `test_es_de_solo_lectura_y_no_controla_mas_que_la_sesion[sin_permiso_de_inventario]` | PASÓ |
| CP-556 | `test_producto_inexistente` | PASÓ |
| CP-557 | `test_las_entradas_se_muestran_de_a_diez` | PASÓ |

**Interpretación.** Todos los casos que fallaban en la fase roja 38 pasan. El resto del proyecto no cambió.
