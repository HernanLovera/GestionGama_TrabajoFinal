# Pruebas — Fase roja 8 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de descuentos: paso 6, activar y desactivar un descuento por plazo (CU-98, CU-99) |
| **Pruebas** | `apps/descuentos/tests/test_vistas_estado_plazo.py` (CP-398 a CP-407) |
| **Documento de pruebas** | [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) (secciones 9 y 10) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_6.md](Pruebas_FVerde_Descuentos_6.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

La activación y la desactivación ya tenían una implementación anterior (con los nombres del modelo viejo). Para ver cada prueba fallar por su regla, en una copia se vació su vista (`cambiar_estado_plazo`, incluido su control de sesión): devuelve una respuesta vacía.

Al aprobar la implementación, el autor cambió el texto del mensaje al activar un descuento cuyo plazo incluye la fecha actual ("Comenzará a aplicarse inmediatamente.", D-202); se ajustó lo esperado en CP-403 y CP-404 y esta ejecución se repitió con las pruebas ajustadas.

## 2. Resultado

| Dato | Cantidad |
|---|---|
| Casos ejecutados | 21 |
| Pasaron | 3 |
| Fallaron | 18 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-398 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:activar_plazo]` | FALLÓ | `assert 200 == 302` |
| CP-398 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:desactivar_plazo]` | FALLÓ | `assert 200 == 302` |
| CP-399 | `test_botones_segun_el_permiso[False]` | FALLÓ | `assert ('<button type="button" class="btn-tabla btn-activar"\n disabled\n ... data-mensaje-carga="activando plazo"\n ari…` |
| CP-399 | `test_botones_segun_el_permiso[True]` | PASÓ | — |
| CP-400 | `test_sin_el_permiso[descuentos:activar_plazo]` | FALLÓ | `assert None == 'true'` |
| CP-400 | `test_sin_el_permiso[descuentos:desactivar_plazo]` | FALLÓ | `assert None == 'true'` |
| CP-401 | `test_solo_se_puede_presionar_el_boton_que_corresponde[False]` | PASÓ | — |
| CP-401 | `test_solo_se_puede_presionar_el_boton_que_corresponde[True]` | PASÓ | — |
| CP-402 | `test_desactivar_un_descuento_activo` | FALLÓ | `assert None == 'true'` |
| CP-403 | `test_activar_un_descuento_cuyo_plazo_incluye_hoy` | FALLÓ | `assert None == 'true'` |
| CP-404 | `test_activar_un_descuento_cuyo_plazo_todavia_no_empieza` | FALLÓ | `AssertionError: assert 'Inactivo' == Descuento.Est...scuento.ACTIVO` |
| CP-405 | `test_descuento_que_no_existe[descuentos:activar_plazo-dado_de_baja]` | FALLÓ | `assert None == 'true'` |
| CP-405 | `test_descuento_que_no_existe[descuentos:activar_plazo-inexistente]` | FALLÓ | `assert None == 'true'` |
| CP-405 | `test_descuento_que_no_existe[descuentos:activar_plazo-por_expiracion]` | FALLÓ | `assert None == 'true'` |
| CP-405 | `test_descuento_que_no_existe[descuentos:desactivar_plazo-dado_de_baja]` | FALLÓ | `assert None == 'true'` |
| CP-405 | `test_descuento_que_no_existe[descuentos:desactivar_plazo-inexistente]` | FALLÓ | `assert None == 'true'` |
| CP-405 | `test_descuento_que_no_existe[descuentos:desactivar_plazo-por_expiracion]` | FALLÓ | `assert None == 'true'` |
| CP-406 | `test_el_descuento_ya_tiene_ese_estado[descuentos:activar_plazo-Activo-ya est\xe1 activo]` | FALLÓ | `assert None == 'true'` |
| CP-406 | `test_el_descuento_ya_tiene_ese_estado[descuentos:desactivar_plazo-Inactivo-ya est\xe1 inactivo]` | FALLÓ | `assert None == 'true'` |
| CP-407 | `test_falla_inesperada[descuentos:activar_plazo-Activaci\xf3n de descuento por plazo-no se pudo activar]` | FALLÓ | `assert None == 'true'` |
| CP-407 | `test_falla_inesperada[descuentos:desactivar_plazo-Desactivaci\xf3n de descuento por plazo-no se pudo desactivar]` | FALLÓ | `assert None == 'true'` |

Los tres casos que pasan lo hacen sin la implementación nueva: los botones con el permiso (la pantalla los mostraba siempre; el caso sin el permiso sí falla) y el botón deshabilitado según el estado, que ya estaba en la tabla desde el paso 3. Sus reglas quedan verificadas por la mutación (M03, M05 y M06).

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_7.md`).
