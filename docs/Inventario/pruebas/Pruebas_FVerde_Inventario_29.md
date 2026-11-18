# Pruebas — Fase verde 29 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 5, modificación del umbral mínimo (CU-26) |
| **Pruebas** | Todas las del proyecto; detalle de los casos nuevos (CP-217 a CP-232) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (secciones 13 y 14) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_28.md](Pruebas_FRoja_Inventario_28.md) (fase roja del paso 5) |
| **Cambio previo a esta ejecución** | Implementación del paso 5 (IMPL-041), aprobada por el autor: `UmbralForm` (umbral vigente, tres errores del DSD), las cinco vistas del umbral (formulario, "Guardar" con confirmación, "Cancelar", "Confirmar" con la pregunta por la reposición y "Sí", que avisa a proveedores), `validar_pedido_de_umbral`, las URL `volver_umbral` e `iniciar_reposicion_desde_umbral`, el modal con sus tres estados y el botón del umbral según el permiso. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Todo el proyecto | Casos nuevos (CP-217 a CP-232) |
|---|---|---|
| Casos ejecutados | **600** | **35** |
| Pasaron (`.`) | **587** | **34** |
| Fallaron (`F`) | **0** | **0** |
| Con error en la preparación (`E`) | **0** | **0** |
| Omitidas (`s`) | **13** | **1** (CP-232, integración con proveedores) |
| Código de salida de pytest | **0** (`OK`: todas las pruebas ejecutadas pasaron) | |

**Interpretación.** Se completó el ciclo rojo → verde del paso 5. Pasan los 34 casos nuevos que se ejecutan, que en la fase roja fallaban por su regla, salvo el que verifica que algo no ocurra (su evidencia es la verificación por mutación). CP-232 se omite hasta que exista el módulo de proveedores, como las demás integraciones. Los casos anteriores no cambiaron. No hizo falta corregir ninguna prueba.

---

## 2. Tipos de error

No hubo pruebas con error.

---

## 3. Resultado por prueba (casos nuevos)

| CP | Título | Prueba (y datos del caso) | Código | Resultado |
|---|---|---|---|---|
| CP-217 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_umbral-post]` | `.` | PASÓ |
| CP-217 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_umbral-post]` | `.` | PASÓ |
| CP-217 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion[inventario:editar_umbral-get]` | `.` | PASÓ |
| CP-217 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion[inventario:iniciar_reposicion_desde_umbral-post]` | `.` | PASÓ |
| CP-217 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_umbral-post]` | `.` | PASÓ |
| CP-218 | Botón del umbral según el permiso | `test_boton_del_umbral_segun_el_permiso[False]` | `.` | PASÓ |
| CP-218 | Botón del umbral según el permiso | `test_boton_del_umbral_segun_el_permiso[True]` | `.` | PASÓ |
| CP-219 | Sin el permiso de modificar productos | `test_sin_el_permiso_de_modificar` | `.` | PASÓ |
| CP-220 | Formulario con el umbral vigente | `test_formulario_con_el_umbral_vigente` | `.` | PASÓ |
| CP-221 | Producto inexistente, dado de baja o fraccionado | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:aplicar_umbral-dado_de_baja]` | `.` | PASÓ |
| CP-221 | Producto inexistente, dado de baja o fraccionado | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:aplicar_umbral-fraccionado]` | `.` | PASÓ |
| CP-221 | Producto inexistente, dado de baja o fraccionado | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:aplicar_umbral-inexistente]` | `.` | PASÓ |
| CP-221 | Producto inexistente, dado de baja o fraccionado | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:confirmar_umbral-dado_de_baja]` | `.` | PASÓ |
| CP-221 | Producto inexistente, dado de baja o fraccionado | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:confirmar_umbral-fraccionado]` | `.` | PASÓ |
| CP-221 | Producto inexistente, dado de baja o fraccionado | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:confirmar_umbral-inexistente]` | `.` | PASÓ |
| CP-221 | Producto inexistente, dado de baja o fraccionado | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:editar_umbral-dado_de_baja]` | `.` | PASÓ |
| CP-221 | Producto inexistente, dado de baja o fraccionado | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:editar_umbral-fraccionado]` | `.` | PASÓ |
| CP-221 | Producto inexistente, dado de baja o fraccionado | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:editar_umbral-inexistente]` | `.` | PASÓ |
| CP-221 | Producto inexistente, dado de baja o fraccionado | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:iniciar_reposicion_desde_umbral-dado_de_baja]` | `.` | PASÓ |
| CP-221 | Producto inexistente, dado de baja o fraccionado | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:iniciar_reposicion_desde_umbral-fraccionado]` | `.` | PASÓ |
| CP-221 | Producto inexistente, dado de baja o fraccionado | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:iniciar_reposicion_desde_umbral-inexistente]` | `.` | PASÓ |
| CP-222 | "Guardar" pide confirmación sin modificar | `test_guardar_pide_confirmacion_sin_modificar` | `.` | PASÓ |
| CP-223 | "Cancelar" vuelve al formulario con el valor | `test_cancelar_vuelve_al_formulario_con_el_valor` | `.` | PASÓ |
| CP-224 | Confirmar sin quedar por debajo del umbral | `test_confirmar_sin_quedar_por_debajo_del_umbral` | `.` | PASÓ |
| CP-225 | Confirmar quedando por debajo: pregunta por la reposición | `test_confirmar_quedando_por_debajo_pregunta_por_la_reposicion` | `.` | PASÓ |
| CP-226 | "Sí" inicia la reposición y recarga | `test_si_inicia_la_reposicion_y_recarga` | `.` | PASÓ |
| CP-227 | Si falla el aviso a proveedores, el umbral se mantiene | `test_si_falla_el_aviso_a_proveedores_el_umbral_se_mantiene` | `.` | PASÓ |
| CP-228 | Un umbral inválido se informa en su campo | `test_un_umbral_invalido_se_informa_en_su_campo[-1]` | `.` | PASÓ |
| CP-228 | Un umbral inválido se informa en su campo | `test_un_umbral_invalido_se_informa_en_su_campo[2.5]` | `.` | PASÓ |
| CP-228 | Un umbral inválido se informa en su campo | `test_un_umbral_invalido_se_informa_en_su_campo[]` | `.` | PASÓ |
| CP-228 | Un umbral inválido se informa en su campo | `test_un_umbral_invalido_se_informa_en_su_campo[diez]` | `.` | PASÓ |
| CP-229 | El umbral 0 es válido | `test_el_umbral_cero_es_valido` | `.` | PASÓ |
| CP-230 | Al confirmar, un valor inválido | `test_al_confirmar_un_valor_invalido` | `.` | PASÓ |
| CP-231 | Falla inesperada al modificar el umbral | `test_falla_inesperada_al_modificar_el_umbral` | `.` | PASÓ |
| CP-232 | "Sí" inicia una consulta de reposición | `test_si_inicia_una_consulta_de_reposicion` | `s` | OMITIDA |

---

## 4. Próximo paso

Verificación por mutación del paso 5 (`Pruebas_Mutacion_Inventario_11.md`).
