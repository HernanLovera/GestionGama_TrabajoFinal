# Pruebas — Fase roja 30 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 6, modificación de la fórmula de cálculo (CU-23 y CU-24) |
| **Pruebas** | `apps/inventario/tests/test_vistas_formula.py` (CP-233 y CP-235 a CP-247) y `apps/usuarios/tests/test_servicios.py` (CP-234): los 31 casos nuevos |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 15) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_30.md](Pruebas_FVerde_Inventario_30.md) |
| **Cambios en el proyecto** | Se agregaron las pruebas, la sección 15 del documento de pruebas y las decisiones D-120 a D-128, con la aprobación del autor. El estado inicial se reprodujo en una copia. |

Este documento incluye **solo las pruebas nuevas**.

> **Por qué se hizo sobre una copia.** La fórmula ya tenía una implementación anterior (tres vistas y el botón de la pantalla del inventario). Para ver cada prueba fallar como al empezar con TDD, esas piezas se vaciaron en una copia, igual que en las fases rojas anteriores. La vista y la URL de "Cancelar", que no existían, se agregaron vacías en la copia.

---

## 1. Objetivo y método

**Estado inicial del paso 6.** Lo que ejercitan las pruebas nuevas, sin implementar:

| Pieza | Qué es | Dónde | Estado |
|---|---|---|---|
| P1 | Vistas de la fórmula | `views/formula.py: modificar_formula, confirmar_formula, aplicar_formula` | Implementación anterior **vaciada en la copia** (incluido su control de sesión): devuelven una respuesta vacía. |
| P2 | Botón para modificar la fórmula | `inventario.html` | Botón anterior **quitado en la copia** (se mostraba siempre, sin consultar el permiso). |
| P3 | "Cancelar" en la confirmación | `views/formula.py: volver_formula, y su URL` | No existía (D-120). Se agregó **vacía en la copia**, para que las pruebas fallen por su regla y no por la dirección faltante. |
| P4 | Permiso de modificar la fórmula | `apps/usuarios/servicios.py: inventario.modificar_formula` | No existía (D-121): sin agregar nada, ningún rol lo tiene. |

Se mantienen los modelos (con su operación `FormulaCalculo.modificar`, que recalcula los precios y ya está probada) y la pantalla del inventario, que muestra la fórmula vigente con el formato anterior (factor con punto decimal).

**Ejecución** (en la copia, con su propia base de prueba `test_gamagestion_roja30`): `pytest apps/inventario/tests/test_vistas_formula.py apps/usuarios/tests/test_servicios.py::TestTienePermiso::test_permiso_de_modificar_la_formula --no-migrations --create-db`.

---

## 2. Resumen

| Dato | Valor |
|---|---|
| Casos nuevos ejecutados | **31** (15 CP) |
| Fallaron | **29**, todos por su regla (sección 5.1) |
| Pasaron | **2**: verifican que algo **no** ocurra (sección 5.2) |

---

## 3. Resultado por caso de prueba (estado inicial)

| CP | Caso | Piezas de su regla | Resultado | Error obtenido |
|---|---|---|---|---|
| CP-233 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_formula-post]` | Vistas de la fórmula, "Cancelar" en la confirmación | FALLÓ | `assert 200 == 302` |
| CP-233 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_formula-post]` | Vistas de la fórmula, "Cancelar" en la confirmación | FALLÓ | `assert 200 == 302` |
| CP-233 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:modificar_formula-get]` | Vistas de la fórmula, "Cancelar" en la confirmación | FALLÓ | `assert 200 == 302` |
| CP-233 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_formula-post]` | Vistas de la fórmula, "Cancelar" en la confirmación | FALLÓ | `assert 200 == 302` |
| CP-234 | `test_permiso_de_modificar_la_formula[cajero-False]` | Permiso de modificar la fórmula | PASÓ | — |
| CP-234 | `test_permiso_de_modificar_la_formula[empleado-False]` | Permiso de modificar la fórmula | PASÓ | — |
| CP-234 | `test_permiso_de_modificar_la_formula[gerente-True]` | Permiso de modificar la fórmula | FALLÓ | `AssertionError`: assert False is True |
| CP-235 | `test_boton_de_la_formula_segun_el_permiso[empleado]` | Botón para modificar la fórmula | FALLÓ | `assert '(100% + 21% + 103%) / 100 = 2,24' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n …` |
| CP-235 | `test_boton_de_la_formula_segun_el_permiso[gerente]` | Botón para modificar la fórmula | FALLÓ | `assert ('/inventario/formula/modificar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <…` |
| CP-236 | `test_sin_el_permiso_de_modificar_la_formula` | Vistas de la fórmula, "Cancelar" en la confirmación | FALLÓ | `assert 'no tiene acceso' in ''` |
| CP-237 | `test_formulario_con_los_parametros_vigentes` | Vistas de la fórmula | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-238 | `test_guardar_muestra_la_nueva_expresion_y_pide_la_contrasena` | Vistas de la fórmula | FALLÓ | `AssertionError`: assert '(100% + 10% + 40%) / 100 = 1,50' in '' |
| CP-239 | `test_cancelar_vuelve_al_formulario_con_los_parametros` | Vistas de la fórmula, "Cancelar" en la confirmación | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-240 | `test_confirmar_con_la_contrasena_correcta` | Vistas de la fórmula | FALLÓ | `assert None == 'true'` |
| CP-241 | `test_contrasena_incorrecta_no_aplica_y_la_vuelve_a_pedir[]` | Vistas de la fórmula | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-241 | `test_contrasena_incorrecta_no_aplica_y_la_vuelve_a_pedir[otra-clave]` | Vistas de la fórmula | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-242 | `test_sin_limite_de_intentos` | Vistas de la fórmula | FALLÓ | `assert None == 'true'` |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[-40-iva]` | Vistas de la fórmula | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[0-40-iva]` | Vistas de la fórmula | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10--5-ganancia]` | Vistas de la fórmula | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10--ganancia]` | Vistas de la fórmula | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10-0-ganancia]` | Vistas de la fórmula | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10-4.5-ganancia]` | Vistas de la fórmula | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10.5-40-iva]` | Vistas de la fórmula | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[100-40-iva]` | Vistas de la fórmula | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[diez-40-iva]` | Vistas de la fórmula | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-244 | `test_valores_limite_validos[1-1]` | Vistas de la fórmula | FALLÓ | `assert 'se modificarán los precios de todos los productos' in ''` |
| CP-244 | `test_valores_limite_validos[99-1]` | Vistas de la fórmula | FALLÓ | `assert 'se modificarán los precios de todos los productos' in ''` |
| CP-245 | `test_al_confirmar_un_parametro_invalido` | Vistas de la fórmula | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-246 | `test_un_precio_de_venta_superior_al_maximo` | Vistas de la fórmula | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-247 | `test_falla_inesperada_al_modificar_la_formula` | Vistas de la fórmula | FALLÓ | `assert None == 'true'` |

---

## 4. Ejecución contra la implementación anterior

En el proyecto, sin vaciar nada: pasan **15 de 31**. Pasan el control de sesión de tres pedidos, los errores de los parámetros en su campo y los dos roles sin el permiso. Fallan: la dirección de "Cancelar" no existía; el botón se mostraba también al empleado; la expresión se mostraba con punto decimal; la confirmación no tenía el aviso acordado ni la nueva expresión; al aplicar, llamaba a un método del modelo que ya no existe (`recalcular_todos_los_precios`); no anunciaba la operación, y no existía el permiso.

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-233 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_formula-post]` | PASÓ | — |
| CP-233 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_formula-post]` | PASÓ | — |
| CP-233 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:modificar_formula-get]` | PASÓ | — |
| CP-233 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_formula-post]` | FALLÓ | `NoReverseMatch`: Reverse for 'volver_formula' not found. 'volver_formula' is not a valid view function or pattern name. |
| CP-234 | `test_permiso_de_modificar_la_formula[cajero-False]` | PASÓ | — |
| CP-234 | `test_permiso_de_modificar_la_formula[empleado-False]` | PASÓ | — |
| CP-234 | `test_permiso_de_modificar_la_formula[gerente-True]` | FALLÓ | `AssertionError`: assert False is True |
| CP-235 | `test_boton_de_la_formula_segun_el_permiso[empleado]` | FALLÓ | `assert ('/inventario/formula/modificar/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <…` |
| CP-235 | `test_boton_de_la_formula_segun_el_permiso[gerente]` | FALLÓ | `assert '(100% + 21% + 103%) / 100 = 2,24' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n …` |
| CP-236 | `test_sin_el_permiso_de_modificar_la_formula` | FALLÓ | `NoReverseMatch`: Reverse for 'volver_formula' not found. 'volver_formula' is not a valid view function or pattern name. |
| CP-237 | `test_formulario_con_los_parametros_vigentes` | FALLÓ | `assert '(100% + 21% + 103%) / 100 = 2,24' in '\n\n<div class="modal-fondo" id="modal-formula">\n <div class="modal-caja" role="dialog" aria-…` |
| CP-238 | `test_guardar_muestra_la_nueva_expresion_y_pide_la_contrasena` | FALLÓ | `assert '(100% + 10% + 40%) / 100 = 1,50' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta"…` |
| CP-239 | `test_cancelar_vuelve_al_formulario_con_los_parametros` | FALLÓ | `NoReverseMatch`: Reverse for 'volver_formula' not found. 'volver_formula' is not a valid view function or pattern name. |
| CP-240 | `test_confirmar_con_la_contrasena_correcta` | FALLÓ | `AttributeError`: 'FormulaCalculo' object has no attribute 'recalcular_todos_los_precios' |
| CP-241 | `test_contrasena_incorrecta_no_aplica_y_la_vuelve_a_pedir[]` | FALLÓ | `assert 'se modificarán los precios de todos los productos' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja m…` |
| CP-241 | `test_contrasena_incorrecta_no_aplica_y_la_vuelve_a_pedir[otra-clave]` | FALLÓ | `assert 'se modificarán los precios de todos los productos' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja m…` |
| CP-242 | `test_sin_limite_de_intentos` | FALLÓ | `AttributeError`: 'FormulaCalculo' object has no attribute 'recalcular_todos_los_precios' |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[-40-iva]` | PASÓ | — |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[0-40-iva]` | PASÓ | — |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10--5-ganancia]` | PASÓ | — |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10--ganancia]` | PASÓ | — |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10-0-ganancia]` | PASÓ | — |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10-4.5-ganancia]` | PASÓ | — |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10.5-40-iva]` | PASÓ | — |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[100-40-iva]` | PASÓ | — |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[diez-40-iva]` | PASÓ | — |
| CP-244 | `test_valores_limite_validos[1-1]` | FALLÓ | `assert 'se modificarán los precios de todos los productos' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja m…` |
| CP-244 | `test_valores_limite_validos[99-1]` | FALLÓ | `assert 'se modificarán los precios de todos los productos' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja m…` |
| CP-245 | `test_al_confirmar_un_parametro_invalido` | PASÓ | — |
| CP-246 | `test_un_precio_de_venta_superior_al_maximo` | FALLÓ | `AttributeError`: 'FormulaCalculo' object has no attribute 'recalcular_todos_los_precios' |
| CP-247 | `test_falla_inesperada_al_modificar_la_formula` | FALLÓ | `DatabaseError`: conexión perdida |

---

## 5. Análisis

### 5.1 Los casos que fallan, fallan por su regla

Con las vistas vaciadas, cada pedido devuelve una página vacía: no hay control de sesión (CP-233) ni de permiso (CP-236), ni formulario con los parámetros vigentes (CP-237), ni confirmación con la nueva expresión, el aviso y la contraseña (CP-238, CP-244), ni vuelta con los parámetros (CP-239), ni verificación de la contraseña (CP-241, CP-242), ni aplicación con su recálculo, su anuncio, su recarga y su mensaje (CP-240, CP-247), ni errores en su campo (CP-243, CP-245, CP-246). El botón para modificar la fórmula no está, y la expresión vigente se muestra con el formato anterior (CP-235). Nadie tiene el permiso de modificar la fórmula (CP-234, gerente).

### 5.2 Casos que pasan sin la funcionalidad

| Caso | Por qué pasa | Evidencia pendiente |
|---|---|---|
| `test_permiso_de_modificar_la_formula[cajero-False]` (CP-234) | Verifica que algo **no** ocurra: ese rol no tiene el permiso de modificar la fórmula, y sin el permiso agregado ningún rol lo tiene. | Verificación por mutación. |
| `test_permiso_de_modificar_la_formula[empleado-False]` (CP-234) | Verifica que algo **no** ocurra: ese rol no tiene el permiso de modificar la fórmula, y sin el permiso agregado ningún rol lo tiene. | Verificación por mutación. |

**Próximo paso:** presentar al autor la implementación del paso 6 y registrar `Pruebas_FVerde_Inventario_31.md`.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `roja30/vaciar.py`, `roja30/inicial.xml` (estado inicial), `roja30/actual.xml` (implementación anterior) y `roja30/generar_reporte.py`.
