# Pruebas — Fase verde 26 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 3, alta de producto empaquetado (CU-01) y de su fraccionado (CU-04) |
| **Pruebas** | Todas las del proyecto; detalle de los casos nuevos (CP-181 a CP-197) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 11) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_25.md](Pruebas_FRoja_Inventario_25.md) (fase roja del paso 3) |
| **Cambio previo a esta ejecución** | Implementación del paso 3 (IMPL-038), aprobada por el autor: formulario de alta que valida todas las reglas de CU-01 (mayúsculas en los códigos, nombre de hasta 89 caracteres, clasificaciones activas, código repetido con nombre y modelo), las cuatro vistas del alta (formulario, "Agregar" con confirmación, "Cancelar", "Confirmar"), el permiso `inventario.alta_producto`, el botón según el permiso y los mensajes arriba de la lista. También la corrección de CP-193 aprobada por el autor (ver el resumen). |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Todo el proyecto | Casos nuevos (CP-181 a CP-197) |
|---|---|---|
| Casos ejecutados | **511** | **33** |
| Pasaron (`.`) | **499** | **33** |
| Fallaron (`F`) | **0** | **0** |
| Con error en la preparación (`E`) | **0** | **0** |
| Omitidas (`s`) | **12** | — |
| Código de salida de pytest | **0** (`OK`: todas las pruebas ejecutadas pasaron) | |

**Interpretación.** Se completó el ciclo rojo → verde del paso 3. Respecto de la fase roja 25:

- **Pasan los 33 casos nuevos**, que en la fase roja fallaban por su regla, salvo los 2 que verifican que algo no ocurra (su evidencia es la verificación por mutación).
- **Los casos anteriores no cambiaron:** siguen pasando y se omiten las 12 integraciones con módulos todavía no implementados.
- Al implementar apareció un error en **CP-193**: con un nombre válido (89 caracteres), la prueba buscaba los errores del formulario, pero la respuesta es la confirmación, que no trae el formulario. En la fase roja no se vio porque fallaba antes. Con la aprobación del autor, el error del nombre se busca solo en el caso de 90 caracteres; lo que verifica no cambió.

---

## 2. Tipos de error

No hubo pruebas con error.

---

## 3. Resultado por prueba (casos nuevos)

| CP | Título | Prueba (y datos del caso) | Código | Resultado |
|---|---|---|---|---|
| CP-181 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion[inventario:agregar_producto-get]` | `.` | PASÓ |
| CP-181 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_agregar-post]` | `.` | PASÓ |
| CP-181 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_agregar-post]` | `.` | PASÓ |
| CP-181 | Sin sesión iniciada | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_agregar-post]` | `.` | PASÓ |
| CP-182 | Gerente y empleado pueden dar de alta productos | `test_permiso_de_alta_de_producto[cajero-False]` | `.` | PASÓ |
| CP-182 | Gerente y empleado pueden dar de alta productos | `test_permiso_de_alta_de_producto[empleado-True]` | `.` | PASÓ |
| CP-182 | Gerente y empleado pueden dar de alta productos | `test_permiso_de_alta_de_producto[gerente-True]` | `.` | PASÓ |
| CP-183 | Botón de alta según el permiso | `test_boton_de_alta_segun_el_permiso[False]` | `.` | PASÓ |
| CP-183 | Botón de alta según el permiso | `test_boton_de_alta_segun_el_permiso[True]` | `.` | PASÓ |
| CP-184 | Sin el permiso de alta | `test_sin_el_permiso_de_alta` | `.` | PASÓ |
| CP-185 | El formulario ofrece las clasificaciones activas | `test_el_formulario_ofrece_las_clasificaciones_activas` | `.` | PASÓ |
| CP-186 | "Agregar" pide confirmación sin registrar | `test_agregar_pide_confirmacion_sin_registrar` | `.` | PASÓ |
| CP-187 | "Cancelar" vuelve al formulario con los datos | `test_cancelar_vuelve_al_formulario_con_los_datos` | `.` | PASÓ |
| CP-188 | "Confirmar" registra el producto | `test_confirmar_registra_el_producto` | `.` | PASÓ |
| CP-189 | Confirmar un fraccionable registra los dos productos | `test_confirmar_un_fraccionable_registra_los_dos_productos` | `.` | PASÓ |
| CP-190 | Los datos opcionales pueden quedar vacíos | `test_los_datos_opcionales_pueden_quedar_vacios` | `.` | PASÓ |
| CP-191 | Los códigos se convierten a mayúsculas | `test_los_codigos_se_convierten_a_mayusculas` | `.` | PASÓ |
| CP-192 | Un dato inválido se informa en su campo | `test_un_dato_invalido_se_informa_en_su_campo[cambios0-nombre]` | `.` | PASÓ |
| CP-192 | Un dato inválido se informa en su campo | `test_un_dato_invalido_se_informa_en_su_campo[cambios1-cod_producto]` | `.` | PASÓ |
| CP-192 | Un dato inválido se informa en su campo | `test_un_dato_invalido_se_informa_en_su_campo[cambios2-cod_producto]` | `.` | PASÓ |
| CP-192 | Un dato inválido se informa en su campo | `test_un_dato_invalido_se_informa_en_su_campo[cambios3-marca]` | `.` | PASÓ |
| CP-192 | Un dato inválido se informa en su campo | `test_un_dato_invalido_se_informa_en_su_campo[cambios4-tipo_medicion]` | `.` | PASÓ |
| CP-192 | Un dato inválido se informa en su campo | `test_un_dato_invalido_se_informa_en_su_campo[cambios5-cant_paquete]` | `.` | PASÓ |
| CP-192 | Un dato inválido se informa en su campo | `test_un_dato_invalido_se_informa_en_su_campo[cambios6-precio_compra]` | `.` | PASÓ |
| CP-192 | Un dato inválido se informa en su campo | `test_un_dato_invalido_se_informa_en_su_campo[cambios7-umbral_minimo]` | `.` | PASÓ |
| CP-192 | Un dato inválido se informa en su campo | `test_un_dato_invalido_se_informa_en_su_campo[cambios8-cod_fraccionable]` | `.` | PASÓ |
| CP-193 | Largo del nombre | `test_largo_del_nombre[89-True]` | `.` | PASÓ |
| CP-193 | Largo del nombre | `test_largo_del_nombre[90-False]` | `.` | PASÓ |
| CP-194 | Código repetido | `test_codigo_repetido_informa_el_producto_que_lo_tiene[paquete-TOR001-caja de tornillos 6x40]` | `.` | PASÓ |
| CP-194 | Código repetido | `test_codigo_repetido_informa_el_producto_que_lo_tiene[paquete_fraccionable-CLV001F-caja de clavos 2 pulgadas - a granel]` | `.` | PASÓ |
| CP-195 | Código del fraccionado repetido | `test_codigo_del_fraccionado_repetido` | `.` | PASÓ |
| CP-196 | Al confirmar, los datos ya no son válidos | `test_al_confirmar_los_datos_ya_no_son_validos` | `.` | PASÓ |
| CP-197 | Falla inesperada al registrar | `test_falla_inesperada_al_registrar` | `.` | PASÓ |

---

## 4. Próximo paso

Verificación por mutación del paso 3 (`Pruebas_Mutacion_Inventario_8.md`).
