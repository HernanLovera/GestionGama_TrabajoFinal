# Pruebas — Fase verde 31 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 6, modificación de la fórmula de cálculo (CU-23 y CU-24) |
| **Pruebas** | Todas las del proyecto; detalle de los casos nuevos (CP-233 a CP-247) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 15) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_30.md](Pruebas_FRoja_Inventario_30.md) |
| **Cambio previo a esta ejecución** | La implementación del paso 6, aprobada por el autor (IMPL-043): vistas de la fórmula, `FormulaForm`, el permiso `inventario.modificar_formula`, la URL `volver_formula`, la expresión con coma decimal, `detalle_falla` en `ejecutar_operacion` y la eliminación del bloqueo durante el recálculo. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **632** |
| Pasaron (`.`) | **619** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **13** (las integraciones con módulos todavía no implementados) |
| Código de salida de pytest | **0** (`OK`: todas las pruebas ejecutadas pasaron) |

## 2. Resultado de los casos nuevos

| CP | Prueba (y datos del caso) | Código | Resultado |
|---|---|---|---|
| CP-233 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_formula-post]` | `.` | PASÓ |
| CP-233 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_formula-post]` | `.` | PASÓ |
| CP-233 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:modificar_formula-get]` | `.` | PASÓ |
| CP-233 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_formula-post]` | `.` | PASÓ |
| CP-234 | `test_permiso_de_modificar_la_formula[cajero-False]` | `.` | PASÓ |
| CP-234 | `test_permiso_de_modificar_la_formula[empleado-False]` | `.` | PASÓ |
| CP-234 | `test_permiso_de_modificar_la_formula[gerente-True]` | `.` | PASÓ |
| CP-235 | `test_boton_de_la_formula_segun_el_permiso[empleado]` | `.` | PASÓ |
| CP-235 | `test_boton_de_la_formula_segun_el_permiso[gerente]` | `.` | PASÓ |
| CP-236 | `test_sin_el_permiso_de_modificar_la_formula` | `.` | PASÓ |
| CP-237 | `test_formulario_con_los_parametros_vigentes` | `.` | PASÓ |
| CP-238 | `test_guardar_muestra_la_nueva_expresion_y_pide_la_contrasena` | `.` | PASÓ |
| CP-239 | `test_cancelar_vuelve_al_formulario_con_los_parametros` | `.` | PASÓ |
| CP-240 | `test_confirmar_con_la_contrasena_correcta` | `.` | PASÓ |
| CP-241 | `test_contrasena_incorrecta_no_aplica_y_la_vuelve_a_pedir[]` | `.` | PASÓ |
| CP-241 | `test_contrasena_incorrecta_no_aplica_y_la_vuelve_a_pedir[otra-clave]` | `.` | PASÓ |
| CP-242 | `test_sin_limite_de_intentos` | `.` | PASÓ |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[-40-iva]` | `.` | PASÓ |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[0-40-iva]` | `.` | PASÓ |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10--5-ganancia]` | `.` | PASÓ |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10--ganancia]` | `.` | PASÓ |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10-0-ganancia]` | `.` | PASÓ |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10-4.5-ganancia]` | `.` | PASÓ |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10.5-40-iva]` | `.` | PASÓ |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[100-40-iva]` | `.` | PASÓ |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[diez-40-iva]` | `.` | PASÓ |
| CP-244 | `test_valores_limite_validos[1-1]` | `.` | PASÓ |
| CP-244 | `test_valores_limite_validos[99-1]` | `.` | PASÓ |
| CP-245 | `test_al_confirmar_un_parametro_invalido` | `.` | PASÓ |
| CP-246 | `test_un_precio_de_venta_superior_al_maximo` | `.` | PASÓ |
| CP-247 | `test_falla_inesperada_al_modificar_la_formula` | `.` | PASÓ |

**Interpretación.** Los 31 casos nuevos, que en la copia de la fase roja 30 fallaban por su regla (salvo los 2 que verifican que algo no ocurra), pasan con la implementación. No hizo falta corregir ninguna prueba. Las pruebas de los pasos anteriores siguen pasando sin el bloqueo durante el recálculo.
