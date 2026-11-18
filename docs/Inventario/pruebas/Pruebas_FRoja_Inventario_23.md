# Pruebas — Fase roja 23 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): los filtros se actualizan sin recargar después del alta o la baja de una clasificación |
| **Pruebas** | CP-177 y CP-178 en `test_vistas_clasificaciones.py`; CP-179 y CP-180 en `test_vistas_inventario.py`: 18 casos |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_23.md](Pruebas_FVerde_Inventario_23.md) |
| **Cambios en el proyecto** | Se agregaron las pruebas, la sección 10 del documento de pruebas y la decisión D-103, con la aprobación del autor. |

Este documento incluye **solo las pruebas nuevas**.

---

## 1. Por qué se agregaron

El autor encontró que, después de dar de alta una clasificación, no aparecía en los filtros de la pantalla del inventario hasta recargar la página. Al aplicar un filtro, se actualizaba la categoría, pero no la marca, el modelo ni el tamaño. Según D-103, el alta o la baja que se realiza avisa a la pantalla, la pantalla vuelve a filtrar, y la respuesta al filtrar trae también la grilla de marca, modelo, estado y tamaño.

## 2. Ejecución

En el proyecto, sin nada de esto implementado. No hizo falta una copia, porque no había código anterior que vaciar: `pytest apps/inventario/tests/test_vistas_clasificaciones.py apps/inventario/tests/test_vistas_inventario.py -k "<las cuatro pruebas>" --create-db`.

| Dato | Valor |
|---|---|
| Casos ejecutados | **18** (4 CP) |
| Fallaron | **10**, todos por su regla (sección 4) |
| Pasaron | **8**: los de CP-178, que verifican que algo **no** ocurra |

## 3. Resultado por caso

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-177 | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[alta-categoria]` | FALLÓ | `assert None == 'clasificacionesActualizadas'` |
| CP-177 | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[alta-marca]` | FALLÓ | `assert None == 'clasificacionesActualizadas'` |
| CP-177 | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[alta-modelo]` | FALLÓ | `assert None == 'clasificacionesActualizadas'` |
| CP-177 | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[alta-tamano]` | FALLÓ | `assert None == 'clasificacionesActualizadas'` |
| CP-177 | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[baja-categoria]` | FALLÓ | `assert None == 'clasificacionesActualizadas'` |
| CP-177 | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[baja-marca]` | FALLÓ | `assert None == 'clasificacionesActualizadas'` |
| CP-177 | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[baja-modelo]` | FALLÓ | `assert None == 'clasificacionesActualizadas'` |
| CP-177 | `test_alta_o_baja_exitosa_avisa_a_la_pantalla[baja-tamano]` | FALLÓ | `assert None == 'clasificacionesActualizadas'` |
| CP-178 | `test_si_la_operacion_no_se_realiza_no_avisa[alta_invalida-categoria]` | PASÓ | — |
| CP-178 | `test_si_la_operacion_no_se_realiza_no_avisa[alta_invalida-marca]` | PASÓ | — |
| CP-178 | `test_si_la_operacion_no_se_realiza_no_avisa[alta_invalida-modelo]` | PASÓ | — |
| CP-178 | `test_si_la_operacion_no_se_realiza_no_avisa[alta_invalida-tamano]` | PASÓ | — |
| CP-178 | `test_si_la_operacion_no_se_realiza_no_avisa[baja_inexistente-categoria]` | PASÓ | — |
| CP-178 | `test_si_la_operacion_no_se_realiza_no_avisa[baja_inexistente-marca]` | PASÓ | — |
| CP-178 | `test_si_la_operacion_no_se_realiza_no_avisa[baja_inexistente-modelo]` | PASÓ | — |
| CP-178 | `test_si_la_operacion_no_se_realiza_no_avisa[baja_inexistente-tamano]` | PASÓ | — |
| CP-179 | `test_al_filtrar_se_reemplazan_marca_modelo_y_tamano` | FALLÓ | `assert None` |
| CP-180 | `test_la_pantalla_vuelve_a_filtrar_cuando_cambian_las_clasificaciones` | FALLÓ | `assert None` |

## 4. Análisis

| CP | Por qué falla (o pasa) |
|---|---|
| CP-177 | La respuesta del alta y de la baja no trae el encabezado `HX-Trigger`: no avisa a la pantalla. |
| CP-178 | Pasa: verifica que una operación que no se realiza **no** avise, y hoy ninguna avisa. Su evidencia será la verificación por mutación (avisar también cuando falla). |
| CP-179 | La respuesta al filtrar no trae la grilla `filtro-atributos`. |
| CP-180 | El formulario de filtros no escucha el aviso `clasificacionesActualizadas`. |

**Próximo paso:** presentar al autor la implementación y registrar `Pruebas_FVerde_Inventario_24.md`.
