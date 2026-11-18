# Pruebas — Fase verde 28 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 4, modificación de productos (CU-02 y CU-05) |
| **Pruebas** | Todas las del proyecto; detalle de los casos nuevos (CP-198 a CP-216) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 12) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_27.md](Pruebas_FRoja_Inventario_27.md) (fase roja del paso 4) |
| **Cambio previo a esta ejecución** | Implementación del paso 4 (IMPL-040), aprobada por el autor: formularios de modificación del empaquetado y del fraccionado (solo los datos modificables, precargados, con todas sus validaciones), las cuatro vistas (formulario, "Guardar" con confirmación, "Cancelar" y "Confirmar"), la URL `volver_edicion_producto`, el permiso `inventario.modificar_producto`, el botón según el permiso y la corrección de piezas anteriores que no funcionaban con el modelo actual (`obtener_producto`, `TIPOS`, el modal del fraccionado). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Todo el proyecto | Casos nuevos (CP-198 a CP-216) |
|---|---|---|
| Casos ejecutados | **565** | **48** |
| Pasaron (`.`) | **553** | **48** |
| Fallaron (`F`) | **0** | **0** |
| Con error en la preparación (`E`) | **0** | **0** |
| Omitidas (`s`) | **12** | — |
| Código de salida de pytest | **0** (`OK`: todas las pruebas ejecutadas pasaron) | |

**Interpretación.** Se completó el ciclo rojo → verde del paso 4. Pasan los 48 casos nuevos, que en la fase roja fallaban por su regla, salvo los 2 que verifican que algo no ocurra (su evidencia es la verificación por mutación). Los casos anteriores no cambiaron. No hizo falta corregir ninguna prueba.

---

## 2. Tipos de error

No hubo pruebas con error.

---

## 3. Resultado por prueba (casos nuevos)

| CP | Título | Prueba (y datos del caso) | Código | Resultado |
|---|---|---|---|---|
| CP-198 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_edicion_producto-post]` | `.` | PASÓ |
| CP-198 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_edicion_producto-post]` | `.` | PASÓ |
| CP-198 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion[inventario:editar_producto-get]` | `.` | PASÓ |
| CP-198 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_edicion_producto-post]` | `.` | PASÓ |
| CP-199 | Gerente y empleado pueden modificar productos | `test_permiso_de_modificar_producto[cajero-False]` | `.` | PASÓ |
| CP-199 | Gerente y empleado pueden modificar productos | `test_permiso_de_modificar_producto[empleado-True]` | `.` | PASÓ |
| CP-199 | Gerente y empleado pueden modificar productos | `test_permiso_de_modificar_producto[gerente-True]` | `.` | PASÓ |
| CP-200 | Botón de modificar según el permiso | `test_boton_de_modificar_segun_el_permiso[False]` | `.` | PASÓ |
| CP-200 | Botón de modificar según el permiso | `test_boton_de_modificar_segun_el_permiso[True]` | `.` | PASÓ |
| CP-201 | Sin el permiso de modificar | `test_sin_el_permiso_de_modificar` | `.` | PASÓ |
| CP-202 | Formulario del empaquetado con sus datos actuales | `test_formulario_del_empaquetado_con_sus_datos_actuales` | `.` | PASÓ |
| CP-203 | Formulario del fraccionado con sus datos actuales | `test_formulario_del_fraccionado_con_sus_datos_actuales` | `.` | PASÓ |
| CP-204 | Producto inexistente o dado de baja | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_edicion_producto-dado_de_baja]` | `.` | PASÓ |
| CP-204 | Producto inexistente o dado de baja | `test_producto_inexistente_o_dado_de_baja[inventario:aplicar_edicion_producto-inexistente]` | `.` | PASÓ |
| CP-204 | Producto inexistente o dado de baja | `test_producto_inexistente_o_dado_de_baja[inventario:confirmar_edicion_producto-dado_de_baja]` | `.` | PASÓ |
| CP-204 | Producto inexistente o dado de baja | `test_producto_inexistente_o_dado_de_baja[inventario:confirmar_edicion_producto-inexistente]` | `.` | PASÓ |
| CP-204 | Producto inexistente o dado de baja | `test_producto_inexistente_o_dado_de_baja[inventario:editar_producto-dado_de_baja]` | `.` | PASÓ |
| CP-204 | Producto inexistente o dado de baja | `test_producto_inexistente_o_dado_de_baja[inventario:editar_producto-inexistente]` | `.` | PASÓ |
| CP-205 | "Guardar" pide confirmación sin modificar | `test_guardar_pide_confirmacion_sin_modificar` | `.` | PASÓ |
| CP-206 | "Cancelar" vuelve al formulario con los cambios | `test_cancelar_vuelve_al_formulario_con_los_cambios` | `.` | PASÓ |
| CP-207 | "Confirmar" modifica el empaquetado | `test_confirmar_modifica_el_empaquetado` | `.` | PASÓ |
| CP-208 | Modificar un empaquetado actualiza su fraccionado | `test_modificar_un_empaquetado_actualiza_su_fraccionado` | `.` | PASÓ |
| CP-209 | "Confirmar" modifica el fraccionado | `test_confirmar_modifica_el_fraccionado` | `.` | PASÓ |
| CP-210 | Stock del fraccionado según la medición | `test_stock_del_fraccionado_segun_la_medicion[fraccionado-2-True]` | `.` | PASÓ |
| CP-210 | Stock del fraccionado según la medición | `test_stock_del_fraccionado_segun_la_medicion[fraccionado-2.5-False]` | `.` | PASÓ |
| CP-210 | Stock del fraccionado según la medición | `test_stock_del_fraccionado_segun_la_medicion[fraccionado_por_peso-2.55-True]` | `.` | PASÓ |
| CP-210 | Stock del fraccionado según la medición | `test_stock_del_fraccionado_segun_la_medicion[fraccionado_por_peso-2.555-False]` | `.` | PASÓ |
| CP-211 | El precio de compra 0 es válido | `test_precio_de_compra_cero_es_valido` | `.` | PASÓ |
| CP-212 | Un dato inválido del empaquetado se informa en su campo | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios0-nombre]` | `.` | PASÓ |
| CP-212 | Un dato inválido del empaquetado se informa en su campo | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios1-marca]` | `.` | PASÓ |
| CP-212 | Un dato inválido del empaquetado se informa en su campo | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios10-cant_reposicion]` | `.` | PASÓ |
| CP-212 | Un dato inválido del empaquetado se informa en su campo | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios2-cant_stock]` | `.` | PASÓ |
| CP-212 | Un dato inválido del empaquetado se informa en su campo | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios3-cant_stock]` | `.` | PASÓ |
| CP-212 | Un dato inválido del empaquetado se informa en su campo | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios4-cant_stock]` | `.` | PASÓ |
| CP-212 | Un dato inválido del empaquetado se informa en su campo | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios5-precio_compra]` | `.` | PASÓ |
| CP-212 | Un dato inválido del empaquetado se informa en su campo | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios6-precio_compra]` | `.` | PASÓ |
| CP-212 | Un dato inválido del empaquetado se informa en su campo | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios7-precio_compra]` | `.` | PASÓ |
| CP-212 | Un dato inválido del empaquetado se informa en su campo | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios8-precio_compra]` | `.` | PASÓ |
| CP-212 | Un dato inválido del empaquetado se informa en su campo | `test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo[cambios9-cant_reposicion]` | `.` | PASÓ |
| CP-213 | Un dato inválido del fraccionado se informa en su campo | `test_un_dato_invalido_del_fraccionado_se_informa_en_su_campo[cambios0-nombre]` | `.` | PASÓ |
| CP-213 | Un dato inválido del fraccionado se informa en su campo | `test_un_dato_invalido_del_fraccionado_se_informa_en_su_campo[cambios1-cant_stock]` | `.` | PASÓ |
| CP-213 | Un dato inválido del fraccionado se informa en su campo | `test_un_dato_invalido_del_fraccionado_se_informa_en_su_campo[cambios2-cant_stock]` | `.` | PASÓ |
| CP-214 | Largo del nombre | `test_largo_del_nombre[fraccionado-100-True]` | `.` | PASÓ |
| CP-214 | Largo del nombre | `test_largo_del_nombre[fraccionado-101-False]` | `.` | PASÓ |
| CP-214 | Largo del nombre | `test_largo_del_nombre[paquete-89-True]` | `.` | PASÓ |
| CP-214 | Largo del nombre | `test_largo_del_nombre[paquete-90-False]` | `.` | PASÓ |
| CP-215 | Al confirmar, los datos ya no son válidos | `test_al_confirmar_los_datos_ya_no_son_validos` | `.` | PASÓ |
| CP-216 | Falla inesperada al modificar | `test_falla_inesperada_al_modificar` | `.` | PASÓ |

---

## 4. Próximo paso

Verificación por mutación del paso 4 (`Pruebas_Mutacion_Inventario_10.md`).
