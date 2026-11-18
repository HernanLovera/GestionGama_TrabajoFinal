# Pruebas — Fase verde 35 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 8, baja de productos (CU-03 y CU-06) |
| **Pruebas** | Todas las del proyecto; detalle de los casos nuevos (CP-269 a CP-281) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (secciones 18 y 19) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_34.md](Pruebas_FRoja_Inventario_34.md) |
| **Cambio previo a esta ejecución** | La implementación del paso 8, aprobada por el autor (IMPL-047): vistas de la baja con `validar_operacion_baja`, el modal de aviso, el punto de contacto DEP-10 (`descuentos_del_producto`), el permiso `inventario.baja_producto` y el botón de baja solo con el permiso. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **711** |
| Pasaron (`.`) | **696** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **15** (las integraciones con módulos todavía no implementados) |
| Código de salida de pytest | **0** (`OK`: todas las pruebas ejecutadas pasaron) |

## 2. Resultado de los casos nuevos

| CP | Prueba (y datos del caso) | Código | Resultado |
|---|---|---|---|
| CP-269 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_eliminar-post]` | `.` | PASÓ |
| CP-269 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:eliminar_producto-get]` | `.` | PASÓ |
| CP-270 | `test_permiso_de_baja_de_producto[cajero-False]` | `.` | PASÓ |
| CP-270 | `test_permiso_de_baja_de_producto[empleado-True]` | `.` | PASÓ |
| CP-270 | `test_permiso_de_baja_de_producto[gerente-True]` | `.` | PASÓ |
| CP-271 | `test_boton_de_baja_segun_el_permiso[False]` | `.` | PASÓ |
| CP-271 | `test_boton_de_baja_segun_el_permiso[True]` | `.` | PASÓ |
| CP-272 | `test_sin_el_permiso_de_baja` | `.` | PASÓ |
| CP-273 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_eliminar-post-dado_de_baja]` | `.` | PASÓ |
| CP-273 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_eliminar-post-inexistente]` | `.` | PASÓ |
| CP-273 | `test_producto_inexistente_o_dado_de_baja[inventario:eliminar_producto-get-dado_de_baja]` | `.` | PASÓ |
| CP-273 | `test_producto_inexistente_o_dado_de_baja[inventario:eliminar_producto-get-inexistente]` | `.` | PASÓ |
| CP-274 | `test_un_fraccionado_no_se_da_de_baja_sin_su_paquete[inventario:aplicar_eliminar-post]` | `.` | PASÓ |
| CP-274 | `test_un_fraccionado_no_se_da_de_baja_sin_su_paquete[inventario:eliminar_producto-get]` | `.` | PASÓ |
| CP-275 | `test_pedir_la_baja_muestra_la_confirmacion` | `.` | PASÓ |
| CP-276 | `test_confirmacion_sin_fraccionado_ni_descuentos` | `.` | PASÓ |
| CP-277 | `test_lo_que_impide_la_baja_se_informa_al_pedirla[consulta-paquete-consulta de disponibilidad pendiente]` | `.` | PASÓ |
| CP-277 | `test_lo_que_impide_la_baja_se_informa_al_pedirla[pedido-paquete-pedido pendiente]` | `.` | PASÓ |
| CP-277 | `test_lo_que_impide_la_baja_se_informa_al_pedirla[reserva-fraccionado-reserva pendiente]` | `.` | PASÓ |
| CP-277 | `test_lo_que_impide_la_baja_se_informa_al_pedirla[reserva-paquete-reserva pendiente]` | `.` | PASÓ |
| CP-278 | `test_confirmar_da_de_baja[False-Caja de tornillos 6x40-producto &quot;caja de tornillos 6x40&quot; dado de baja con \xe9xito]` | `.` | PASÓ |
| CP-278 | `test_confirmar_da_de_baja[True-Caja de clavos 2 pulgadas y Caja de clavos 2 pulgadas - a granel-productos &quot;caja de clavos 2 pulgadas&quot; y &quot;caja de clavos 2 pulgadas - a granel&quot; dados de baja con \xe9xito]` | `.` | PASÓ |
| CP-279 | `test_lo_que_impide_la_baja_se_informa_al_confirmarla` | `.` | PASÓ |
| CP-280 | `test_falla_inesperada_al_dar_de_baja` | `.` | PASÓ |
| CP-281 | `test_baja_con_los_modulos_reales` | `s` | OMITIDA |

**Interpretación.** Los 25 casos nuevos, que en la copia de la fase roja 34 fallaban por su regla (salvo los 2 que verifican que algo no ocurra), pasan con la implementación; CP-281 sigue omitido hasta implementar los demás módulos. No hizo falta corregir ninguna prueba.
