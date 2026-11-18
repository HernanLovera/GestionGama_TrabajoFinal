# Pruebas — Fase roja 28 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 5, modificación del umbral mínimo (CU-26) |
| **Pruebas** | `apps/inventario/tests/test_vistas_umbral.py`: los 34 casos nuevos que se ejecutan (CP-217 a CP-231) y CP-232, omitido (integración con proveedores) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (secciones 13 y 14) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_28.md](Pruebas_FVerde_Inventario_28.md) |
| **Cambios en el proyecto** | Se agregaron las pruebas, las secciones 13 y 14 del documento de pruebas y las decisiones D-115 a D-119, con la aprobación del autor. El estado inicial se reprodujo en una copia. |

Este documento incluye **solo las pruebas nuevas**.

> **Por qué se hizo sobre una copia.** El umbral ya tenía una implementación anterior (tres vistas y el botón del detalle). Para ver cada prueba fallar como al empezar con TDD, esas piezas se vaciaron en una copia, igual que en las fases rojas anteriores. Las vistas y URL de "Cancelar" y de "Sí", que no existían, se agregaron vacías en la copia.

---

## 1. Objetivo y método

**Estado inicial del paso 5.** Lo que ejercitan las pruebas nuevas, sin implementar:

| Pieza | Qué es | Dónde | Estado |
|---|---|---|---|
| P1 | Vistas del umbral | `views/umbral.py: editar_umbral, confirmar_umbral, aplicar_umbral` | Implementación anterior **vaciada en la copia** (incluido su control de sesión): devuelven una respuesta vacía. |
| P2 | Botón del umbral en el detalle del producto | `_tabla_productos.html` | Botón anterior **quitado en la copia** (se mostraba siempre, sin consultar el permiso). |
| P3 | "Cancelar" y "Sí" a la pregunta por la reposición | `views/umbral.py: volver_umbral, iniciar_reposicion_desde_umbral, y sus URL` | No existían (D-115, D-117). Se agregaron **vacías en la copia**, para que las pruebas fallen por su regla y no por la dirección faltante. El punto de contacto con proveedores (`iniciar_reposicion_automatica`, que ya existe) queda importado en `views/umbral.py`, donde lo simulan las pruebas. |

Se mantienen los modelos (con su operación `modificar_umbral`, ya probada), el permiso `inventario.modificar_producto` (paso 4) y la pantalla del inventario.

**Ejecución** (en la copia, con su propia base de prueba `test_gamagestion_roja28`): `pytest apps/inventario/tests/test_vistas_umbral.py --no-migrations --create-db`.

---

## 2. Resumen

| Dato | Valor |
|---|---|
| Casos nuevos ejecutados | **34** (15 CP; CP-232 se omite hasta que exista el módulo de proveedores) |
| Fallaron | **33**, todos por su regla (sección 5.1) |
| Pasaron | **1**: verifica que algo **no** ocurra (sección 5.2) |

---

## 3. Resultado por caso de prueba (estado inicial)

| CP | Caso | Piezas de su regla | Resultado | Error obtenido |
|---|---|---|---|---|
| CP-217 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_umbral-post]` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 200 == 302` |
| CP-217 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_umbral-post]` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 200 == 302` |
| CP-217 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:editar_umbral-get]` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 200 == 302` |
| CP-217 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:iniciar_reposicion_desde_umbral-post]` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 200 == 302` |
| CP-217 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_umbral-post]` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 200 == 302` |
| CP-218 | `test_boton_del_umbral_segun_el_permiso[False]` | Botón del umbral en el detalle del producto | PASÓ | — |
| CP-218 | `test_boton_del_umbral_segun_el_permiso[True]` | Botón del umbral en el detalle del producto | FALLÓ | `assert ('/inventario/productos/6/umbral/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n …` |
| CP-219 | `test_sin_el_permiso_de_modificar` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 'no tiene acceso' in ''` |
| CP-220 | `test_formulario_con_el_umbral_vigente` | Vistas del umbral | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:aplicar_umbral-dado_de_baja]` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 'no existe' in ''` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:aplicar_umbral-fraccionado]` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 'no existe' in ''` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:aplicar_umbral-inexistente]` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 'no existe' in ''` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:confirmar_umbral-dado_de_baja]` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 'no existe' in ''` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:confirmar_umbral-fraccionado]` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 'no existe' in ''` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:confirmar_umbral-inexistente]` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 'no existe' in ''` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:editar_umbral-dado_de_baja]` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 'no existe' in ''` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:editar_umbral-fraccionado]` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 'no existe' in ''` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:editar_umbral-inexistente]` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 'no existe' in ''` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:iniciar_reposicion_desde_umbral-dado_de_baja]` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 'no existe' in ''` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:iniciar_reposicion_desde_umbral-fraccionado]` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 'no existe' in ''` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:iniciar_reposicion_desde_umbral-inexistente]` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert 'no existe' in ''` |
| CP-222 | `test_guardar_pide_confirmacion_sin_modificar` | Vistas del umbral | FALLÓ | `AssertionError`: assert 'está seguro' in '' |
| CP-223 | `test_cancelar_vuelve_al_formulario_con_el_valor` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-224 | `test_confirmar_sin_quedar_por_debajo_del_umbral` | Vistas del umbral | FALLÓ | `assert None == 'true'` |
| CP-225 | `test_confirmar_quedando_por_debajo_pregunta_por_la_reposicion` | Vistas del umbral | FALLÓ | `AssertionError`: assert 'desea iniciar la reposición' in '' |
| CP-226 | `test_si_inicia_la_reposicion_y_recarga` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert None == 'true'` |
| CP-227 | `test_si_falla_el_aviso_a_proveedores_el_umbral_se_mantiene` | Vistas del umbral, "Cancelar" y "Sí" a la pregunta por la reposición | FALLÓ | `assert None == 'true'` |
| CP-228 | `test_un_umbral_invalido_se_informa_en_su_campo[-1]` | Vistas del umbral | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-228 | `test_un_umbral_invalido_se_informa_en_su_campo[2.5]` | Vistas del umbral | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-228 | `test_un_umbral_invalido_se_informa_en_su_campo[]` | Vistas del umbral | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-228 | `test_un_umbral_invalido_se_informa_en_su_campo[diez]` | Vistas del umbral | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-229 | `test_el_umbral_cero_es_valido` | Vistas del umbral | FALLÓ | `assert 'está seguro' in ''` |
| CP-230 | `test_al_confirmar_un_valor_invalido` | Vistas del umbral | FALLÓ | `TypeError`: 'NoneType' object is not subscriptable |
| CP-231 | `test_falla_inesperada_al_modificar_el_umbral` | Vistas del umbral | FALLÓ | `assert None == 'true'` |

---

## 4. Ejecución contra la implementación anterior

En el proyecto, sin vaciar nada: pasan **11 de 34**. Los demás fallan o dan error en la preparación por motivos que no son su regla: las direcciones de "Cancelar" y de "Sí" no existían, y la vista anterior no usa el punto de contacto con proveedores, así que no se lo puede simular donde lo usa la pantalla. Por eso hacía falta el estado inicial.

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-217 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_umbral-post]` | PASÓ | — |
| CP-217 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_umbral-post]` | PASÓ | — |
| CP-217 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:editar_umbral-get]` | PASÓ | — |
| CP-217 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:iniciar_reposicion_desde_umbral-post]` | FALLÓ | `NoReverseMatch`: Reverse for 'iniciar_reposicion_desde_umbral' not found. 'iniciar_reposicion_desde_umbral' is not a valid view function or pattern name. |
| CP-217 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_umbral-post]` | FALLÓ | `NoReverseMatch`: Reverse for 'volver_umbral' not found. 'volver_umbral' is not a valid view function or pattern name. |
| CP-218 | `test_boton_del_umbral_segun_el_permiso[False]` | FALLÓ | `assert ('/inventario/productos/7/umbral/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n …` |
| CP-218 | `test_boton_del_umbral_segun_el_permiso[True]` | PASÓ | — |
| CP-219 | `test_sin_el_permiso_de_modificar` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |
| CP-220 | `test_formulario_con_el_umbral_vigente` | PASÓ | — |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:aplicar_umbral-dado_de_baja]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:aplicar_umbral-fraccionado]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:aplicar_umbral-inexistente]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:confirmar_umbral-dado_de_baja]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:confirmar_umbral-fraccionado]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:confirmar_umbral-inexistente]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:editar_umbral-dado_de_baja]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:editar_umbral-fraccionado]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:editar_umbral-inexistente]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:iniciar_reposicion_desde_umbral-dado_de_baja]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:iniciar_reposicion_desde_umbral-fraccionado]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:iniciar_reposicion_desde_umbral-inexistente]` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |
| CP-222 | `test_guardar_pide_confirmacion_sin_modificar` | FALLÓ | `assert '&quot;caja de tornillos 6x40&quot;' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angos…` |
| CP-223 | `test_cancelar_vuelve_al_formulario_con_el_valor` | FALLÓ | `NoReverseMatch`: Reverse for 'volver_umbral' not found. 'volver_umbral' is not a valid view function or pattern name. |
| CP-224 | `test_confirmar_sin_quedar_por_debajo_del_umbral` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |
| CP-225 | `test_confirmar_quedando_por_debajo_pregunta_por_la_reposicion` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |
| CP-226 | `test_si_inicia_la_reposicion_y_recarga` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |
| CP-227 | `test_si_falla_el_aviso_a_proveedores_el_umbral_se_mantiene` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |
| CP-228 | `test_un_umbral_invalido_se_informa_en_su_campo[-1]` | PASÓ | — |
| CP-228 | `test_un_umbral_invalido_se_informa_en_su_campo[2.5]` | PASÓ | — |
| CP-228 | `test_un_umbral_invalido_se_informa_en_su_campo[]` | PASÓ | — |
| CP-228 | `test_un_umbral_invalido_se_informa_en_su_campo[diez]` | PASÓ | — |
| CP-229 | `test_el_umbral_cero_es_valido` | PASÓ | — |
| CP-230 | `test_al_confirmar_un_valor_invalido` | PASÓ | — |
| CP-231 | `test_falla_inesperada_al_modificar_el_umbral` | ERROR (preparación) | `failed on setup with "AttributeError: <module 'apps.inventario.views.umbral' from 'C:\\Users\\herna\\OneDrive\\Desktop\\GamaGestion\\Gestion…` |

---

## 5. Análisis

### 5.1 Los casos que fallan, fallan por su regla

Con las vistas vaciadas, cada pedido devuelve una página vacía: no hay control de sesión (CP-217) ni de permiso (CP-219), ni formulario con el umbral vigente (CP-220), ni aviso de que el producto no existe (CP-221), ni confirmación (CP-222), ni vuelta con el valor (CP-223), ni modificación con su recarga, su anuncio y su mensaje (CP-224, CP-229, CP-231), ni pregunta por la reposición (CP-225), ni aviso a proveedores (CP-226, CP-227), ni errores en su campo (CP-228, CP-230). El botón del umbral no está (CP-218, con permiso).

### 5.2 Casos que pasan sin la funcionalidad

| Caso | Por qué pasa | Evidencia pendiente |
|---|---|---|
| `test_boton_del_umbral_segun_el_permiso[False]` (CP-218) | Verifica que algo **no** ocurra: sin el permiso, el botón del umbral no aparece; sin botón, tampoco aparece. | Verificación por mutación. |

**Próximo paso:** presentar al autor la implementación del paso 5 y registrar `Pruebas_FVerde_Inventario_29.md`.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `roja28/vaciar.py`, `roja28/inicial.xml` (estado inicial), `roja28/actual.xml` (implementación anterior) y `roja28/generar_reporte.py`.
