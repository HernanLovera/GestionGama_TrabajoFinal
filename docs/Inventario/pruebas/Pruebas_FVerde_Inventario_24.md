# Pruebas — Fase verde 24 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): los filtros se actualizan sin recargar después del alta o la baja de una clasificación |
| **Pruebas** | Todas las del proyecto; detalle de los casos nuevos (CP-177 a CP-180) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_23.md](Pruebas_FRoja_Inventario_23.md) (fase roja de estas pruebas) |
| **Cambio previo a esta ejecución** | Implementación de D-103 (IMPL-036), aprobada por el autor: el alta y la baja que se realizan avisan con `HX-Trigger: clasificacionesActualizadas`; el formulario de filtros escucha el aviso y vuelve a filtrar; la grilla de marca, modelo, estado y tamaño pasa a `_filtro_atributos.html` y viaja también en la respuesta al filtrar. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Todo el proyecto | Casos nuevos (CP-177 a CP-180) |
|---|---|---|
| Casos ejecutados | **474** | **18** |
| Pasaron (`.`) | **462** | **18** |
| Fallaron (`F`) | **0** | **0** |
| Con error en la preparación (`E`) | **0** | **0** |
| Omitidas (`s`) | **12** | — |
| Código de salida de pytest | **0** (`OK`: todas las pruebas ejecutadas pasaron) | |

**Interpretación.** Se completó el ciclo rojo → verde de estas pruebas. Pasan los 10 casos que fallaban en la fase roja 23, y siguen pasando los 8 de CP-178 (verifican que algo no ocurra; su evidencia es la verificación por mutación). El resto no cambió.

---

## 2. Tipos de error

No hubo pruebas con error.

---

## 3. Resultado por prueba (casos nuevos)

| CP | Título | Prueba (y datos del caso) | Código | Resultado |
|---|---|---|---|---|
| CP-177 | El alta o la baja de una clasificación avisa a la pantalla | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[alta-categoria]` | `.` | PASÓ |
| CP-177 | El alta o la baja de una clasificación avisa a la pantalla | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[alta-marca]` | `.` | PASÓ |
| CP-177 | El alta o la baja de una clasificación avisa a la pantalla | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[alta-modelo]` | `.` | PASÓ |
| CP-177 | El alta o la baja de una clasificación avisa a la pantalla | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[alta-tamano]` | `.` | PASÓ |
| CP-177 | El alta o la baja de una clasificación avisa a la pantalla | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[baja-categoria]` | `.` | PASÓ |
| CP-177 | El alta o la baja de una clasificación avisa a la pantalla | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[baja-marca]` | `.` | PASÓ |
| CP-177 | El alta o la baja de una clasificación avisa a la pantalla | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[baja-modelo]` | `.` | PASÓ |
| CP-177 | El alta o la baja de una clasificación avisa a la pantalla | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[baja-tamano]` | `.` | PASÓ |
| CP-178 | Si la operación no se realiza, no avisa | `test_si_la_operacion_no_se_realiza_no_avisa[alta_invalida-categoria]` | `.` | PASÓ |
| CP-178 | Si la operación no se realiza, no avisa | `test_si_la_operacion_no_se_realiza_no_avisa[alta_invalida-marca]` | `.` | PASÓ |
| CP-178 | Si la operación no se realiza, no avisa | `test_si_la_operacion_no_se_realiza_no_avisa[alta_invalida-modelo]` | `.` | PASÓ |
| CP-178 | Si la operación no se realiza, no avisa | `test_si_la_operacion_no_se_realiza_no_avisa[alta_invalida-tamano]` | `.` | PASÓ |
| CP-178 | Si la operación no se realiza, no avisa | `test_si_la_operacion_no_se_realiza_no_avisa[baja_inexistente-categoria]` | `.` | PASÓ |
| CP-178 | Si la operación no se realiza, no avisa | `test_si_la_operacion_no_se_realiza_no_avisa[baja_inexistente-marca]` | `.` | PASÓ |
| CP-178 | Si la operación no se realiza, no avisa | `test_si_la_operacion_no_se_realiza_no_avisa[baja_inexistente-modelo]` | `.` | PASÓ |
| CP-178 | Si la operación no se realiza, no avisa | `test_si_la_operacion_no_se_realiza_no_avisa[baja_inexistente-tamano]` | `.` | PASÓ |
| CP-179 | Al filtrar se reemplazan marca, modelo y tamaño | `test_al_filtrar_se_reemplazan_marca_modelo_y_tamano` | `.` | PASÓ |
| CP-180 | La pantalla vuelve a filtrar cuando cambian las clasificaciones | `test_la_pantalla_vuelve_a_filtrar_cuando_cambian_las_clasificaciones` | `.` | PASÓ |

---

## 4. Próximo paso

Verificación por mutación de estas reglas (`Pruebas_Mutacion_Inventario_6.md`).
