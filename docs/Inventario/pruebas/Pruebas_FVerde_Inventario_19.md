# Pruebas — Fase verde 19 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 16/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 1, clasificaciones (CU-07 a CU-14), con el anuncio de operaciones (RNF-10) y los permisos (DEP-08) |
| **Pruebas** | Todas las del proyecto; detalle de los casos nuevos (CP-128 a CP-151) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_19.md](Pruebas_FRoja_Inventario_19.md) (fase roja del paso 1: los 102 casos nuevos fallan por su regla) |
| **Cambio previo a esta ejecución** | Implementación del paso 1 (IMPL-032): anuncio de operaciones (`ejecutar_operacion`), permisos provisorios (`tiene_permiso`), formularios, vistas, URL y plantillas de las clasificaciones, y el JavaScript del alta. Además, la corrección aprobada de CP-149 (caso "inexistente"). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Todo el proyecto | Casos nuevos (CP-128 a CP-151) |
|---|---|---|
| Casos ejecutados | **406** | **102** |
| Pasaron (`.`) | **394** | **102** |
| Fallaron (`F`) | **0** | **0** |
| Con error en la preparación (`E`) | **0** | **0** |
| Omitidas (`s`) | **12** | — |
| Código de salida de pytest | **0** (`OK`: todas las pruebas ejecutadas pasaron) | |

**Interpretación.** Se completó el ciclo rojo → verde del paso 1. Respecto de la fase roja 19:

- **Pasan los 102 casos nuevos**, que en la fase roja fallaban todos por su regla.
- **Los casos del modelo no cambiaron:** siguen pasando los 292 y se omiten las 12 integraciones con módulos todavía no implementados.
- Al implementar apareció un defecto en **CP-149** (caso "inexistente"): la prueba esperaba solo "Stanley" en la lista, pero "Bahco" sigue activa en ese caso. En la fase roja no se vio porque la prueba fallaba antes, en "no existe". Con la aprobación del autor, la lista esperada depende del caso; lo que verifica no cambió.

---

## 2. Tipos de error

No hubo pruebas con error.

---

## 3. Resultado por prueba (casos nuevos)

| CP | Título | Prueba (y datos del caso) | Código | Resultado |
|---|---|---|---|---|
| CP-128 | Una operación realizada se anuncia | `test_exito_devuelve_el_resultado_y_lo_anuncia` | `.` | PASÓ |
| CP-129 | Los datos inválidos no se anuncian | `test_datos_invalidos_no_se_anuncian` | `.` | PASÓ |
| CP-130 | Una falla inesperada se anuncia y se registra | `test_falla_inesperada_se_anuncia_y_se_registra` | `.` | PASÓ |
| CP-131 | Si falla quien escucha, la operación no se afecta | `test_si_el_oyente_falla_la_operacion_no_se_afecta` | `.` | PASÓ |
| CP-132 | Gerente y empleado gestionan las clasificaciones | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.alta_categoria]` | `.` | PASÓ |
| CP-132 | Gerente y empleado gestionan las clasificaciones | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.alta_marca]` | `.` | PASÓ |
| CP-132 | Gerente y empleado gestionan las clasificaciones | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.alta_modelo]` | `.` | PASÓ |
| CP-132 | Gerente y empleado gestionan las clasificaciones | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.alta_tamano]` | `.` | PASÓ |
| CP-132 | Gerente y empleado gestionan las clasificaciones | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.baja_categoria]` | `.` | PASÓ |
| CP-132 | Gerente y empleado gestionan las clasificaciones | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.baja_marca]` | `.` | PASÓ |
| CP-132 | Gerente y empleado gestionan las clasificaciones | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.baja_modelo]` | `.` | PASÓ |
| CP-132 | Gerente y empleado gestionan las clasificaciones | `test_gerente_y_empleado_gestionan_clasificaciones[empleado-inventario.baja_tamano]` | `.` | PASÓ |
| CP-132 | Gerente y empleado gestionan las clasificaciones | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.alta_categoria]` | `.` | PASÓ |
| CP-132 | Gerente y empleado gestionan las clasificaciones | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.alta_marca]` | `.` | PASÓ |
| CP-132 | Gerente y empleado gestionan las clasificaciones | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.alta_modelo]` | `.` | PASÓ |
| CP-132 | Gerente y empleado gestionan las clasificaciones | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.alta_tamano]` | `.` | PASÓ |
| CP-132 | Gerente y empleado gestionan las clasificaciones | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.baja_categoria]` | `.` | PASÓ |
| CP-132 | Gerente y empleado gestionan las clasificaciones | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.baja_marca]` | `.` | PASÓ |
| CP-132 | Gerente y empleado gestionan las clasificaciones | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.baja_modelo]` | `.` | PASÓ |
| CP-132 | Gerente y empleado gestionan las clasificaciones | `test_gerente_y_empleado_gestionan_clasificaciones[gerente-inventario.baja_tamano]` | `.` | PASÓ |
| CP-133 | Sin permiso | `test_sin_permiso[permiso_inexistente]` | `.` | PASÓ |
| CP-133 | Sin permiso | `test_sin_permiso[rol_sin_el_permiso]` | `.` | PASÓ |
| CP-133 | Sin permiso | `test_sin_permiso[sin_sesion]` | `.` | PASÓ |
| CP-134 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion[alta]` | `.` | PASÓ |
| CP-134 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion[confirmar_baja]` | `.` | PASÓ |
| CP-134 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion[lista]` | `.` | PASÓ |
| CP-134 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion[solicitar_baja]` | `.` | PASÓ |
| CP-135 | La lista se ve sin permisos de alta ni de baja | `test_la_lista_se_ve_sin_permisos[categoria]` | `.` | PASÓ |
| CP-135 | La lista se ve sin permisos de alta ni de baja | `test_la_lista_se_ve_sin_permisos[marca]` | `.` | PASÓ |
| CP-135 | La lista se ve sin permisos de alta ni de baja | `test_la_lista_se_ve_sin_permisos[modelo]` | `.` | PASÓ |
| CP-135 | La lista se ve sin permisos de alta ni de baja | `test_la_lista_se_ve_sin_permisos[tamano]` | `.` | PASÓ |
| CP-136 | Sin el permiso de la operación | `test_sin_el_permiso_de_la_operacion[alta-categoria]` | `.` | PASÓ |
| CP-136 | Sin el permiso de la operación | `test_sin_el_permiso_de_la_operacion[alta-marca]` | `.` | PASÓ |
| CP-136 | Sin el permiso de la operación | `test_sin_el_permiso_de_la_operacion[alta-modelo]` | `.` | PASÓ |
| CP-136 | Sin el permiso de la operación | `test_sin_el_permiso_de_la_operacion[alta-tamano]` | `.` | PASÓ |
| CP-136 | Sin el permiso de la operación | `test_sin_el_permiso_de_la_operacion[confirmar_baja-categoria]` | `.` | PASÓ |
| CP-136 | Sin el permiso de la operación | `test_sin_el_permiso_de_la_operacion[confirmar_baja-marca]` | `.` | PASÓ |
| CP-136 | Sin el permiso de la operación | `test_sin_el_permiso_de_la_operacion[confirmar_baja-modelo]` | `.` | PASÓ |
| CP-136 | Sin el permiso de la operación | `test_sin_el_permiso_de_la_operacion[confirmar_baja-tamano]` | `.` | PASÓ |
| CP-136 | Sin el permiso de la operación | `test_sin_el_permiso_de_la_operacion[solicitar_baja-categoria]` | `.` | PASÓ |
| CP-136 | Sin el permiso de la operación | `test_sin_el_permiso_de_la_operacion[solicitar_baja-marca]` | `.` | PASÓ |
| CP-136 | Sin el permiso de la operación | `test_sin_el_permiso_de_la_operacion[solicitar_baja-modelo]` | `.` | PASÓ |
| CP-136 | Sin el permiso de la operación | `test_sin_el_permiso_de_la_operacion[solicitar_baja-tamano]` | `.` | PASÓ |
| CP-137 | Presentar las clasificaciones activas | `test_presenta_las_clasificaciones_activas[categoria]` | `.` | PASÓ |
| CP-137 | Presentar las clasificaciones activas | `test_presenta_las_clasificaciones_activas[marca]` | `.` | PASÓ |
| CP-137 | Presentar las clasificaciones activas | `test_presenta_las_clasificaciones_activas[modelo]` | `.` | PASÓ |
| CP-137 | Presentar las clasificaciones activas | `test_presenta_las_clasificaciones_activas[tamano]` | `.` | PASÓ |
| CP-138 | La categoría principal se elige entre las activas | `test_la_categoria_padre_se_elige_entre_las_activas` | `.` | PASÓ |
| CP-139 | Alta válida | `test_alta_valida[categoria]` | `.` | PASÓ |
| CP-139 | Alta válida | `test_alta_valida[marca]` | `.` | PASÓ |
| CP-139 | Alta válida | `test_alta_valida[modelo]` | `.` | PASÓ |
| CP-139 | Alta válida | `test_alta_valida[tamano]` | `.` | PASÓ |
| CP-140 | Alta con un nombre inválido | `test_nombre_invalido[   -categoria]` | `.` | PASÓ |
| CP-140 | Alta con un nombre inválido | `test_nombre_invalido[   -marca]` | `.` | PASÓ |
| CP-140 | Alta con un nombre inválido | `test_nombre_invalido[   -modelo]` | `.` | PASÓ |
| CP-140 | Alta con un nombre inválido | `test_nombre_invalido[   -tamano]` | `.` | PASÓ |
| CP-140 | Alta con un nombre inválido | `test_nombre_invalido[-categoria]` | `.` | PASÓ |
| CP-140 | Alta con un nombre inválido | `test_nombre_invalido[-marca]` | `.` | PASÓ |
| CP-140 | Alta con un nombre inválido | `test_nombre_invalido[-modelo]` | `.` | PASÓ |
| CP-140 | Alta con un nombre inválido | `test_nombre_invalido[-tamano]` | `.` | PASÓ |
| CP-140 | Alta con un nombre inválido | `test_nombre_invalido[PINTURAS-categoria]` | `.` | PASÓ |
| CP-140 | Alta con un nombre inválido | `test_nombre_invalido[PINTURAS-marca]` | `.` | PASÓ |
| CP-140 | Alta con un nombre inválido | `test_nombre_invalido[PINTURAS-modelo]` | `.` | PASÓ |
| CP-140 | Alta con un nombre inválido | `test_nombre_invalido[PINTURAS-tamano]` | `.` | PASÓ |
| CP-140 | Alta con un nombre inválido | `test_nombre_invalido[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-categoria]` | `.` | PASÓ |
| CP-140 | Alta con un nombre inválido | `test_nombre_invalido[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-marca]` | `.` | PASÓ |
| CP-140 | Alta con un nombre inválido | `test_nombre_invalido[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-modelo]` | `.` | PASÓ |
| CP-140 | Alta con un nombre inválido | `test_nombre_invalido[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-tamano]` | `.` | PASÓ |
| CP-141 | Alta de una subcategoría | `test_alta_de_una_subcategoria` | `.` | PASÓ |
| CP-142 | Alta de una subcategoría inválida | `test_subcategoria_invalida[hermana_repetida-nombre]` | `.` | PASÓ |
| CP-142 | Alta de una subcategoría inválida | `test_subcategoria_invalida[igual_al_padre-nombre]` | `.` | PASÓ |
| CP-142 | Alta de una subcategoría inválida | `test_subcategoria_invalida[padre_dado_de_baja-padre]` | `.` | PASÓ |
| CP-142 | Alta de una subcategoría inválida | `test_subcategoria_invalida[padre_inexistente-padre]` | `.` | PASÓ |
| CP-142 | Alta de una subcategoría inválida | `test_subcategoria_invalida[tercer_nivel-padre]` | `.` | PASÓ |
| CP-143 | Falla inesperada en el alta | `test_falla_inesperada_en_el_alta[categoria]` | `.` | PASÓ |
| CP-143 | Falla inesperada en el alta | `test_falla_inesperada_en_el_alta[marca]` | `.` | PASÓ |
| CP-143 | Falla inesperada en el alta | `test_falla_inesperada_en_el_alta[modelo]` | `.` | PASÓ |
| CP-143 | Falla inesperada en el alta | `test_falla_inesperada_en_el_alta[tamano]` | `.` | PASÓ |
| CP-144 | Solicitar la baja pide confirmación | `test_solicitar_baja_pide_confirmacion[categoria]` | `.` | PASÓ |
| CP-144 | Solicitar la baja pide confirmación | `test_solicitar_baja_pide_confirmacion[marca]` | `.` | PASÓ |
| CP-144 | Solicitar la baja pide confirmación | `test_solicitar_baja_pide_confirmacion[modelo]` | `.` | PASÓ |
| CP-144 | Solicitar la baja pide confirmación | `test_solicitar_baja_pide_confirmacion[tamano]` | `.` | PASÓ |
| CP-145 | Solicitar la baja de una clasificación con productos activos | `test_solicitar_baja_con_productos_activos[categoria]` | `.` | PASÓ |
| CP-145 | Solicitar la baja de una clasificación con productos activos | `test_solicitar_baja_con_productos_activos[marca]` | `.` | PASÓ |
| CP-145 | Solicitar la baja de una clasificación con productos activos | `test_solicitar_baja_con_productos_activos[modelo]` | `.` | PASÓ |
| CP-145 | Solicitar la baja de una clasificación con productos activos | `test_solicitar_baja_con_productos_activos[tamano]` | `.` | PASÓ |
| CP-146 | Solicitar la baja de una categoría con subcategorías activas | `test_solicitar_baja_de_una_categoria_con_subcategorias` | `.` | PASÓ |
| CP-147 | Confirmar la baja | `test_confirmar_baja[categoria]` | `.` | PASÓ |
| CP-147 | Confirmar la baja | `test_confirmar_baja[marca]` | `.` | PASÓ |
| CP-147 | Confirmar la baja | `test_confirmar_baja[modelo]` | `.` | PASÓ |
| CP-147 | Confirmar la baja | `test_confirmar_baja[tamano]` | `.` | PASÓ |
| CP-148 | Confirmar la baja cuando se asignó un producto mientras tanto | `test_confirmar_baja_cuando_se_asigno_un_producto` | `.` | PASÓ |
| CP-149 | Baja de una clasificación inexistente o dada de baja | `test_clasificacion_inexistente_o_dada_de_baja[confirmar_baja-dada_de_baja]` | `.` | PASÓ |
| CP-149 | Baja de una clasificación inexistente o dada de baja | `test_clasificacion_inexistente_o_dada_de_baja[confirmar_baja-inexistente]` | `.` | PASÓ |
| CP-149 | Baja de una clasificación inexistente o dada de baja | `test_clasificacion_inexistente_o_dada_de_baja[solicitar_baja-dada_de_baja]` | `.` | PASÓ |
| CP-149 | Baja de una clasificación inexistente o dada de baja | `test_clasificacion_inexistente_o_dada_de_baja[solicitar_baja-inexistente]` | `.` | PASÓ |
| CP-150 | Falla inesperada en la baja | `test_falla_inesperada_en_la_baja[categoria]` | `.` | PASÓ |
| CP-150 | Falla inesperada en la baja | `test_falla_inesperada_en_la_baja[marca]` | `.` | PASÓ |
| CP-150 | Falla inesperada en la baja | `test_falla_inesperada_en_la_baja[modelo]` | `.` | PASÓ |
| CP-150 | Falla inesperada en la baja | `test_falla_inesperada_en_la_baja[tamano]` | `.` | PASÓ |
| CP-151 | Si falla la notificación, la operación se mantiene | `test_si_falla_la_notificacion_la_operacion_se_mantiene[alta]` | `.` | PASÓ |
| CP-151 | Si falla la notificación, la operación se mantiene | `test_si_falla_la_notificacion_la_operacion_se_mantiene[baja]` | `.` | PASÓ |

---

## 4. Próximo paso

Verificar por mutación los casos nuevos (`Pruebas_Mutacion_Inventario_3.md`): romper cada regla de la implementación y comprobar que falla el caso que la verifica. Después, el paso 2 (lista del inventario), con el acuerdo del autor.
