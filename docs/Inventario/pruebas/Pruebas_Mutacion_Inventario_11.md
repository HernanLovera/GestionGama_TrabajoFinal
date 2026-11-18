# Pruebas: verificación por mutación, Inventario, ejecución 11

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 5, modificación del umbral mínimo (CU-26) |
| **Pruebas** | Los 34 casos nuevos que se ejecutan (CP-217 a CP-231) y pasan en la [fase verde 29](Pruebas_FVerde_Inventario_29.md); CP-232 está omitido (integración con proveedores) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 13) |
| **Fase roja** | [Pruebas_FRoja_Inventario_28.md](Pruebas_FRoja_Inventario_28.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_10.md](Pruebas_Mutacion_Inventario_10.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Objetivo y método

Mismo método que las verificaciones anteriores:
1. Copia del proyecto con su propia base de prueba (`test_gamagestion_mutacion11`). Línea base: **34 casos pasan** en `test_vistas_umbral.py` (y CP-232 se omite).
2. Cada mutación rompe una sola regla de la implementación del paso 5: en las vistas del umbral, en el formulario, en la búsqueda del producto, en la tabla o en el modal.
3. Se corrieron las pruebas del umbral y se registró qué casos pasaron a fallar. Después se restauró la copia.
4. Para cada caso se buscó al menos una mutación de su propia regla que lo haga fallar.

La mutación M27 rompe una regla que **ningún caso dice verificar**: se incluyó para saber si alguna prueba la cubre igual.

**Comando por mutación** (en la copia): `pytest apps/inventario/tests/test_vistas_umbral.py --no-migrations --create-db`

---

## 2. Resumen

| Dato | Valor |
|---|---|
| Mutaciones ejecutadas | **36** |
| Detectadas | **35** |
| No detectadas | **1**: M27 (sección 5.2) |
| Casos verificados | **34** (15 CP) |
| Casos que fallan con una mutación de su propia regla | **34** |

---

## 3. Resultado por caso de prueba

| CP | Caso | Mutaciones de su regla que lo hacen fallar | Error obtenido (ejemplo) | Otras |
|---|---|---|---|---|
| CP-217 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_umbral-post]` | M04 | M04: `assert 200 == 302` | 0 |
| CP-217 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_umbral-post]` | M02 | M02: `assert 200 == 302` | 0 |
| CP-217 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:editar_umbral-get]` | M01 | M01: `assert 200 == 302` | 0 |
| CP-217 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:iniciar_reposicion_desde_umbral-post]` | M05 | M05: `assert 200 == 302` | 0 |
| CP-217 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_umbral-post]` | M03 | M03: `assert 200 == 302` | 0 |
| CP-218 | `test_boton_del_umbral_segun_el_permiso[False]` | M06 | M06: `assert ('/inventario/productos/7/umbral/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n …` | 0 |
| CP-218 | `test_boton_del_umbral_segun_el_permiso[True]` | M07 | M07: `assert ('/inventario/productos/6/umbral/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n …` | 0 |
| CP-219 | `test_sin_el_permiso_de_modificar` | M08, M09 | M08: `assert 'no tiene acceso' in '\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angosta" role="dialog" aria-modal="true"\n ..."…` | 0 |
| CP-220 | `test_formulario_con_el_umbral_vigente` | M13 | M13: `AssertionError`: assert 'None' == '10' | 0 |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:aplicar_umbral-dado_de_baja]` | M10, M12 | M10: `assert 'no existe' in '\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angosta" role="dialog" aria-modal="true"\n ...ad()">n…` | 0 |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:aplicar_umbral-fraccionado]` | M11, M12 | M11: `AttributeError`: 'ProductoFraccionado' object has no attribute 'umbral_minimo' | 0 |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:aplicar_umbral-inexistente]` | M12 | M12: `NoReverseMatch`: Reverse for 'confirmar_umbral' with arguments '('',)' not found. 1 pattern(s) tried: ['inventario/productos/(?P<pk>[0-9]+)/umbral/confirmar/… | 0 |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:confirmar_umbral-dado_de_baja]` | M10, M12 | M10: `assert 'no existe' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angosta" role="alertdialog"...…` | 0 |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:confirmar_umbral-fraccionado]` | M11, M12 | M11: `AttributeError`: 'ProductoFraccionado' object has no attribute 'umbral_minimo' | 0 |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:confirmar_umbral-inexistente]` | M12 | M12: `NoReverseMatch`: Reverse for 'confirmar_umbral' with arguments '('',)' not found. 1 pattern(s) tried: ['inventario/productos/(?P<pk>[0-9]+)/umbral/confirmar/… | 0 |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:editar_umbral-dado_de_baja]` | M10, M12 | M10: `assert 'no existe' in '\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angosta" role="dialog" aria-modal="true"\n ...">cance…` | 0 |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:editar_umbral-fraccionado]` | M11, M12 | M11: `AttributeError`: 'ProductoFraccionado' object has no attribute 'umbral_minimo' | 0 |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:editar_umbral-inexistente]` | M12 | M12: `NoReverseMatch`: Reverse for 'confirmar_umbral' with arguments '('',)' not found. 1 pattern(s) tried: ['inventario/productos/(?P<pk>[0-9]+)/umbral/confirmar/… | 0 |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:iniciar_reposicion_desde_umbral-dado_de_baja]` | M10, M12 | M10: `assert 'no existe' in ''` | 0 |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:iniciar_reposicion_desde_umbral-fraccionado]` | M11, M12 | M11: `assert 'no existe' in ''` | 0 |
| CP-221 | `test_producto_inexistente_dado_de_baja_o_fraccionado[inventario:iniciar_reposicion_desde_umbral-inexistente]` | M12 | M12: `NoReverseMatch`: Reverse for 'confirmar_umbral' with arguments '('',)' not found. 1 pattern(s) tried: ['inventario/productos/(?P<pk>[0-9]+)/umbral/confirmar/… | 0 |
| CP-222 | `test_guardar_pide_confirmacion_sin_modificar` | M14 | M14: `assert '&quot;caja de tornillos 6x40&quot;' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angos…` | 0 |
| CP-223 | `test_cancelar_vuelve_al_formulario_con_el_valor` | M16 | M16: `AssertionError`: assert '10' == '25' | 0 |
| CP-224 | `test_confirmar_sin_quedar_por_debajo_del_umbral` | M21, M22, M23, M24, M26 | M23: `assert None == 'true'` | 0 |
| CP-225 | `test_confirmar_quedando_por_debajo_pregunta_por_la_reposicion` | M24, M25, M28, M29, M30 | M25: `assert 'HX-Refresh' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Refresh': 'true', 'X-Frame-Options': 'DENY', 'Content-Length': '…` | 1 |
| CP-226 | `test_si_inicia_la_reposicion_y_recarga` | M34, M35 | M34: `AssertionError`: Expected 'iniciar_reposicion_automatica' to have been called once. Called 0 times. | 3 |
| CP-227 | `test_si_falla_el_aviso_a_proveedores_el_umbral_se_mantiene` | M35, M36 | M36: `RuntimeError`: proveedores no responde | 1 |
| CP-228 | `test_un_umbral_invalido_se_informa_en_su_campo[-1]` | M15, M17 | M17: `KeyError`: 'form' | 0 |
| CP-228 | `test_un_umbral_invalido_se_informa_en_su_campo[2.5]` | M15, M19 | M19: `KeyError`: 'form' | 0 |
| CP-228 | `test_un_umbral_invalido_se_informa_en_su_campo[]` | M15, M18 | M18: `KeyError`: 'form' | 0 |
| CP-228 | `test_un_umbral_invalido_se_informa_en_su_campo[diez]` | M15 | M15: `KeyError`: 'form' | 0 |
| CP-229 | `test_el_umbral_cero_es_valido` | M20 | M20: `assert 'está seguro' in '\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angosta" role="dialog" aria-modal="true"\n ...">can…` | 0 |
| CP-230 | `test_al_confirmar_un_valor_invalido` | M31 | M31: `assert 'HX-Refresh' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Refresh': 'true', 'X-Frame-Options': 'DENY', 'Content-Length': '…` | 0 |
| CP-231 | `test_falla_inesperada_al_modificar_el_umbral` | M21, M22, M32, M33 | M32: `assert 'no se pudo' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <meta char...to) {\n i…` | 0 |

---

## 4. Resultado por mutación

| Mutación | Regla alterada | Archivo | CP que deberían detectarla | CP que la detectaron | Resultado | Error (en un CP esperado, si lo hubo) |
|---|---|---|---|---|---|---|
| M01 | el formulario del umbral no exige sesión | `umbral.py` | CP-217 | CP-217 (1 caso) | Detectada | CP-217: `assert 200 == 302` |
| M02 | "Guardar" no exige sesión | `umbral.py` | CP-217 | CP-217 (1 caso) | Detectada | CP-217: `assert 200 == 302` |
| M03 | "Cancelar" no exige sesión | `umbral.py` | CP-217 | CP-217 (1 caso) | Detectada | CP-217: `assert 200 == 302` |
| M04 | "Confirmar" no exige sesión | `umbral.py` | CP-217 | CP-217 (1 caso) | Detectada | CP-217: `assert 200 == 302` |
| M05 | "Sí" no exige sesión | `umbral.py` | CP-217 | CP-217 (1 caso) | Detectada | CP-217: `assert 200 == 302` |
| M06 | el botón del umbral se muestra sin el permiso | `_tabla_productos.html` | CP-218 | CP-218 (1 caso) | Detectada | CP-218: `assert ('/inventario/productos/7/umbral/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n …` |
| M07 | el botón del umbral no se muestra con el permiso | `_tabla_productos.html` | CP-218 | CP-218 (1 caso) | Detectada | CP-218: `assert ('/inventario/productos/6/umbral/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n …` |
| M08 | los pedidos del umbral no controlan el permiso | `umbral.py` | CP-219 | CP-219 (1 caso) | Detectada | CP-219: `assert 'no tiene acceso' in '\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angosta" role="dialog" aria-modal="true"\n ..."…` |
| M09 | sin el permiso no se informa la falta de acceso | `umbral.py` | CP-219 | CP-219 (1 caso) | Detectada | CP-219: `NoReverseMatch`: Reverse for 'confirmar_umbral' with arguments '('',)' not found. 1 pattern(s) tried: ['inventario/productos/(?P<pk>[0-9]+)/umbral/confirmar/… |
| M10 | el umbral de un producto dado de baja se puede modificar | `comunes.py` | CP-221 | CP-221 (4 casos) | Detectada | CP-221: `assert 'no existe' in '\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angosta" role="dialog" aria-modal="true"\n ...ad()">n…` |
| M11 | el umbral de un fraccionado se puede modificar | `umbral.py` | CP-221 | CP-221 (4 casos) | Detectada | CP-221: `AttributeError`: 'ProductoFraccionado' object has no attribute 'umbral_minimo' |
| M12 | no se informa que el producto no existe | `umbral.py` | CP-221 | CP-221 (12 casos) | Detectada | CP-221: `NoReverseMatch`: Reverse for 'confirmar_umbral' with arguments '('',)' not found. 1 pattern(s) tried: ['inventario/productos/(?P<pk>[0-9]+)/umbral/confirmar/… |
| M13 | el formulario no trae el umbral vigente | `forms.py` | CP-220 | CP-220 (1 caso) | Detectada | CP-220: `AssertionError`: assert 'None' == '10' |
| M14 | la confirmación no nombra el producto | `umbral.py` | CP-222 | CP-222 (1 caso) | Detectada | CP-222: `assert '&quot;caja de tornillos 6x40&quot;' in '\n\n<div class="modal-fondo" id="modal-confirmar">\n <div class="modal-caja modal-caja-angos…` |
| M15 | "Guardar" pide la confirmación aunque el valor sea inválido | `umbral.py` | CP-228 | CP-228 (4 casos) | Detectada | CP-228: `KeyError`: 'form' |
| M16 | "Cancelar" no conserva el valor | `umbral.py` | CP-223 | CP-223 (1 caso) | Detectada | CP-223: `AssertionError`: assert '10' == '25' |
| M17 | el umbral acepta negativos | `forms.py` | CP-228 | CP-228 (1 caso) | Detectada | CP-228: `KeyError`: 'form' |
| M18 | el umbral no es obligatorio | `forms.py` | CP-228 | CP-228 (1 caso) | Detectada | CP-228: `KeyError`: 'form' |
| M19 | el umbral acepta decimales | `forms.py` | CP-228 | CP-228 (1 caso) | Detectada | CP-228: `KeyError`: 'form' |
| M20 | el umbral no acepta 0 | `forms.py` | CP-229 | CP-229 (1 caso) | Detectada | CP-229: `assert 'está seguro' in '\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angosta" role="dialog" aria-modal="true"\n ...">can…` |
| M21 | la operación no se anuncia | `umbral.py` | CP-224, CP-231 | CP-224, CP-225, CP-226, CP-231 (4 casos) | Detectada | CP-224: `AssertionError`: assert [] == [{'usuario': ...': True, ...}] |
| M22 | la operación se anuncia con otro nombre | `umbral.py` | CP-224, CP-231 | CP-224, CP-231 (2 casos) | Detectada | CP-224: `AssertionError`: assert [{'usuario': ...': True, ...}] == [{'usuario': ...': True, ...}] |
| M23 | sin pregunta, "Confirmar" no recarga la pantalla | `umbral.py` | CP-224 | CP-224 (1 caso) | Detectada | CP-224: `assert None == 'true'` |
| M24 | el mensaje de éxito no se informa | `umbral.py` | CP-224, CP-225 | CP-224, CP-225, CP-226, CP-227 (4 casos) | Detectada | CP-224: `assert 'umbral mínimo de &quot;caja de tornillos 6x40&quot; modificado con éxito' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscu…` |
| M25 | no se pregunta por la reposición aunque el stock quede por debajo | `umbral.py` | CP-225 | CP-225 (1 caso) | Detectada | CP-225: `assert 'HX-Refresh' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Refresh': 'true', 'X-Frame-Options': 'DENY', 'Content-Length': '…` |
| M26 | se pregunta por la reposición aunque el stock no quede por debajo | `umbral.py` | CP-224 | CP-224 (1 caso) | Detectada | CP-224: `assert None == 'true'` |
| M27 | se pregunta también cuando el stock es igual al umbral | `umbral.py` |  | — (0 casos) | **No detectada** | — |
| M28 | la pregunta no nombra el producto | `umbral.py` | CP-225 | CP-225 (1 caso) | Detectada | CP-225: `assert '&quot;caja de tornillos 6x40&quot;' in '\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angosta" role="dialog" aria-…` |
| M29 | la pregunta no ofrece el botón "Sí" | `_modal_umbral.html` | CP-225 | CP-225 (1 caso) | Detectada | CP-225: `assert '/inventario/productos/33/umbral/reponer/' in '\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angosta" role="dialog"…` |
| M30 | la reposición se pide al confirmar, sin preguntar | `umbral.py` | CP-225 | CP-225, CP-226 (2 casos) | Detectada | CP-225: `AssertionError`: Expected 'iniciar_reposicion_automatica' to not have been called. Called 1 times. |
| M31 | si al confirmar el valor es inválido, se recarga en lugar de volver al formulario | `umbral.py` | CP-230 | CP-230 (1 caso) | Detectada | CP-230: `assert 'HX-Refresh' not in {'Content-Type': 'text/html; charset=utf-8', 'HX-Refresh': 'true', 'X-Frame-Options': 'DENY', 'Content-Length': '…` |
| M32 | la falla inesperada no se informa | `umbral.py` | CP-231 | CP-231 (1 caso) | Detectada | CP-231: `assert 'no se pudo' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema/">\n<head>\n <meta char...to) {\n i…` |
| M33 | ante una falla inesperada no se recarga | `umbral.py` | CP-231 | CP-231 (1 caso) | Detectada | CP-231: `assert None == 'true'` |
| M34 | "Sí" no avisa a proveedores | `umbral.py` | CP-226 | CP-226 (1 caso) | Detectada | CP-226: `AssertionError`: Expected 'iniciar_reposicion_automatica' to have been called once. Called 0 times. |
| M35 | "Sí" no recarga la pantalla | `umbral.py` | CP-226, CP-227 | CP-226, CP-227 (2 casos) | Detectada | CP-226: `assert None == 'true'` |
| M36 | si falla el aviso a proveedores, el error no se contiene | `umbral.py` | CP-227 | CP-227 (1 caso) | Detectada | CP-227: `RuntimeError`: proveedores no responde |

---

## 5. Hallazgos

### 5.1 Todos los casos fallan por su propia regla

Los 34 casos que se ejecutan fallan con al menos una mutación de su propia regla, incluido CP-218 sin el permiso, que en la fase roja pasaba porque verifica que algo no ocurra (M06: el botón del umbral se muestra sin el permiso).

### 5.2 Mutación no detectada: el límite de la pregunta por la reposición

**M27 (se pregunta también cuando el stock es igual al umbral).** CU-26 pregunta por la reposición si el stock "quedó por debajo" del umbral nuevo, y el estado de stock considera "Stock ideal" un stock igual al umbral (D-11). Las pruebas usan umbral 30 y 50 con stock 40, así que ningún caso prueba el límite (umbral 40 con stock 40, que no debe preguntar). Queda a decisión del autor.

---

## 6. Conclusión

- **Los 34 casos que se ejecutan fallan cuando se rompe la regla que verifican.** Con la fase roja 28, cada caso tiene las dos evidencias.
- **35 de las 36 mutaciones se detectan.** La restante muestra el límite sin caso propio de la sección 5.2.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `mutacion11/catalogo.py` (M01 a M36), `mutacion11/ejecutar.py`, `mutacion11/res_MNN.xml` y `mutacion11/resultados.json`.
