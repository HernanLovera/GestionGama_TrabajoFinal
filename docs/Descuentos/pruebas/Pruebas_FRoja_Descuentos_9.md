# Pruebas — Fase roja 9 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de descuentos: paso 7, baja de descuento por plazo (CU-89) |
| **Pruebas** | `apps/descuentos/tests/test_vistas_baja_plazo.py` (CP-408 a CP-415) |
| **Documento de pruebas** | [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) (secciones 11 y 12) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_7.md](Pruebas_FVerde_Descuentos_7.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

La baja ya tenía una implementación anterior (con los nombres del modelo viejo y la baja física). Para ver cada prueba fallar por su regla, en una copia se vaciaron sus vistas (incluido su control de sesión): devuelven una respuesta vacía.

Al aprobar la implementación, el autor renombró las vistas y sus URL a `baja_plazo` y `aplicar_baja_plazo` (D-210); se ajustaron los nombres en las pruebas y esta ejecución se repitió con ellos.

## 2. Resultado

| Dato | Cantidad |
|---|---|
| Casos ejecutados | 16 |
| Pasaron | 1 |
| Fallaron | 15 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-408 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:aplicar_baja_plazo-post]` | FALLÓ | `assert 200 == 302` |
| CP-408 | `test_sin_sesion_se_pide_iniciar_sesion[descuentos:baja_plazo-get]` | FALLÓ | `assert 200 == 302` |
| CP-409 | `test_boton_de_baja_segun_el_permiso[False]` | FALLÓ | `assert ('/descuentos/plazo/4/baja/' in '\n<!doctype html>\n\n<html lang="es"\n data-tema="oscuro"\n data-url-tema="/tema…` |
| CP-409 | `test_boton_de_baja_segun_el_permiso[True]` | PASÓ | — |
| CP-410 | `test_sin_el_permiso_de_baja` | FALLÓ | `assert 'no tiene acceso' in ''` |
| CP-411 | `test_pedir_la_baja_muestra_la_confirmacion[dos-a 2 productos.]` | FALLÓ | `AssertionError: assert 'está seguro' in ''` |
| CP-411 | `test_pedir_la_baja_muestra_la_confirmacion[un_producto-a 1 producto.]` | FALLÓ | `AssertionError: assert 'está seguro' in ''` |
| CP-412 | `test_confirmar_da_de_baja_el_descuento` | FALLÓ | `assert None == 'true'` |
| CP-413 | `test_un_descuento_inactivo_tambien_se_da_de_baja` | FALLÓ | `assert False` |
| CP-414 | `test_descuento_que_no_se_puede_dar_de_baja[confirmar-dado_de_baja]` | FALLÓ | `assert 'no existe' in ''` |
| CP-414 | `test_descuento_que_no_se_puede_dar_de_baja[confirmar-inexistente]` | FALLÓ | `assert 'no existe' in ''` |
| CP-414 | `test_descuento_que_no_se_puede_dar_de_baja[confirmar-por_expiracion]` | FALLÓ | `assert 'no existe' in ''` |
| CP-414 | `test_descuento_que_no_se_puede_dar_de_baja[pedir-dado_de_baja]` | FALLÓ | `assert 'no existe' in ''` |
| CP-414 | `test_descuento_que_no_se_puede_dar_de_baja[pedir-inexistente]` | FALLÓ | `assert 'no existe' in ''` |
| CP-414 | `test_descuento_que_no_se_puede_dar_de_baja[pedir-por_expiracion]` | FALLÓ | `assert 'no existe' in ''` |
| CP-415 | `test_falla_inesperada_al_dar_de_baja` | FALLÓ | `assert None == 'true'` |

El caso que pasa lo hace sin la implementación nueva: el botón de baja con el permiso (la pantalla lo mostraba siempre; el caso sin el permiso sí falla). Su regla queda verificada por la mutación (M03).

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_8.md`).
