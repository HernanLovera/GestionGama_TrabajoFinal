# Pruebas — Fase verde 32 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 7, fraccionamiento de productos (CU-25) |
| **Pruebas** | Todas las del proyecto; detalle de los casos nuevos (CP-248 a CP-268) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (secciones 16 y 17) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_31.md](Pruebas_FRoja_Inventario_31.md) |
| **Cambio previo a esta ejecución** | La implementación del paso 7, aprobada por el autor (IMPL-044): vistas del fraccionamiento con `validar_operacion_fraccionar`, `FraccionarForm`, el permiso `inventario.fraccionar_producto`, el botón en los empaquetados fraccionables, las rutas con el id del empaquetado y `formatear_decimal` con coma decimal. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **683** |
| Pasaron (`.`) | **669** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **14** (las integraciones con módulos todavía no implementados) |
| Código de salida de pytest | **0** (`OK`: todas las pruebas ejecutadas pasaron) |

## 2. Resultado de los casos nuevos

| CP | Prueba (y datos del caso) | Código | Resultado |
|---|---|---|---|
| CP-248 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_fraccionar-post]` | `.` | PASÓ |
| CP-248 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_fraccionar-post]` | `.` | PASÓ |
| CP-248 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:fraccionar_producto-get]` | `.` | PASÓ |
| CP-248 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_fraccionar-post]` | `.` | PASÓ |
| CP-249 | `test_permiso_de_fraccionar_producto[cajero-False]` | `.` | PASÓ |
| CP-249 | `test_permiso_de_fraccionar_producto[empleado-True]` | `.` | PASÓ |
| CP-249 | `test_permiso_de_fraccionar_producto[gerente-True]` | `.` | PASÓ |
| CP-250 | `test_boton_de_fraccionar_segun_el_permiso[False]` | `.` | PASÓ |
| CP-250 | `test_boton_de_fraccionar_segun_el_permiso[True]` | `.` | PASÓ |
| CP-251 | `test_boton_de_fraccionar_solo_en_los_empaquetados_fraccionables` | `.` | PASÓ |
| CP-252 | `test_sin_el_permiso_de_fraccionar` | `.` | PASÓ |
| CP-253 | `test_formulario_con_los_datos_del_paquete[peso-textos1]` | `.` | PASÓ |
| CP-253 | `test_formulario_con_los_datos_del_paquete[unidades-textos0]` | `.` | PASÓ |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_fraccionar-dado_de_baja]` | `.` | PASÓ |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_fraccionar-inexistente]` | `.` | PASÓ |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:confirmar_fraccionar-dado_de_baja]` | `.` | PASÓ |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:confirmar_fraccionar-inexistente]` | `.` | PASÓ |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:fraccionar_producto-dado_de_baja]` | `.` | PASÓ |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:fraccionar_producto-inexistente]` | `.` | PASÓ |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:volver_fraccionar-dado_de_baja]` | `.` | PASÓ |
| CP-254 | `test_producto_inexistente_o_dado_de_baja[inventario:volver_fraccionar-inexistente]` | `.` | PASÓ |
| CP-255 | `test_producto_no_fraccionable[inventario:aplicar_fraccionar-fraccionado]` | `.` | PASÓ |
| CP-255 | `test_producto_no_fraccionable[inventario:aplicar_fraccionar-no_fraccionable]` | `.` | PASÓ |
| CP-255 | `test_producto_no_fraccionable[inventario:confirmar_fraccionar-fraccionado]` | `.` | PASÓ |
| CP-255 | `test_producto_no_fraccionable[inventario:confirmar_fraccionar-no_fraccionable]` | `.` | PASÓ |
| CP-255 | `test_producto_no_fraccionable[inventario:fraccionar_producto-fraccionado]` | `.` | PASÓ |
| CP-255 | `test_producto_no_fraccionable[inventario:fraccionar_producto-no_fraccionable]` | `.` | PASÓ |
| CP-255 | `test_producto_no_fraccionable[inventario:volver_fraccionar-fraccionado]` | `.` | PASÓ |
| CP-255 | `test_producto_no_fraccionable[inventario:volver_fraccionar-no_fraccionable]` | `.` | PASÓ |
| CP-256 | `test_sin_paquetes_disponibles[inventario:aplicar_fraccionar]` | `.` | PASÓ |
| CP-256 | `test_sin_paquetes_disponibles[inventario:confirmar_fraccionar]` | `.` | PASÓ |
| CP-256 | `test_sin_paquetes_disponibles[inventario:fraccionar_producto]` | `.` | PASÓ |
| CP-257 | `test_guardar_pide_confirmacion_sin_fraccionar` | `.` | PASÓ |
| CP-258 | `test_advertencia_si_queda_por_debajo_del_umbral[30-False]` | `.` | PASÓ |
| CP-258 | `test_advertencia_si_queda_por_debajo_del_umbral[31-True]` | `.` | PASÓ |
| CP-259 | `test_cancelar_vuelve_al_formulario_con_la_cantidad` | `.` | PASÓ |
| CP-260 | `test_confirmar_fracciona[1-39-100-1 paquete de "Caja de clavos 2 pulgadas" \u2192 100 unidades de "Caja de clavos 2 pulgadas - a granel"-se fraccion\xf3 1 paquete de &quot;caja de clavos 2 pulgadas&quot; con \xe9xito]` | `.` | PASÓ |
| CP-260 | `test_confirmar_fracciona[2-38-200-2 paquetes de "Caja de clavos 2 pulgadas" \u2192 200 unidades de "Caja de clavos 2 pulgadas - a granel"-se fraccionaron 2 paquetes de &quot;caja de clavos 2 pulgadas&quot; con \xe9xito]` | `.` | PASÓ |
| CP-261 | `test_confirmar_un_producto_por_peso` | `.` | PASÓ |
| CP-262 | `test_confirmar_por_debajo_del_umbral_inicia_la_reposicion` | `.` | PASÓ |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[-1]` | `.` | PASÓ |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[0]` | `.` | PASÓ |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[1.5]` | `.` | PASÓ |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[]` | `.` | PASÓ |
| CP-263 | `test_una_cantidad_invalida_se_informa_en_su_campo[dos]` | `.` | PASÓ |
| CP-264 | `test_una_cantidad_mayor_al_stock_informa_los_paquetes_disponibles` | `.` | PASÓ |
| CP-265 | `test_fraccionar_todo_el_stock` | `.` | PASÓ |
| CP-266 | `test_al_confirmar_una_cantidad_invalida[0]` | `.` | PASÓ |
| CP-266 | `test_al_confirmar_una_cantidad_invalida[41]` | `.` | PASÓ |
| CP-267 | `test_falla_inesperada_al_fraccionar` | `.` | PASÓ |
| CP-268 | `test_la_propuesta_de_lotes_abre_la_carga_de_lotes` | `s` | OMITIDA |

**Interpretación.** Los 51 casos nuevos, que en la copia de la fase roja 31 fallaban por su regla (salvo los 2 que verifican que algo no ocurra), pasan con la implementación; CP-268 sigue omitido hasta adaptar el módulo de descuentos. No hizo falta corregir ninguna prueba. Las pruebas de los pasos anteriores siguen pasando con `formatear_decimal` en coma decimal.
