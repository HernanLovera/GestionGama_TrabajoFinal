# Pruebas — Fase roja 10 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de descuentos: paso 8, consulta de descuento por plazo (CU-96) |
| **Pruebas** | `apps/descuentos/tests/test_vistas_consulta_plazo.py` (CP-416 a CP-422) y el caso nuevo de CP-411 en `apps/descuentos/tests/test_vistas_baja_plazo.py` |
| **Documento de pruebas** | [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) (secciones 12 y 13) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_8.md](Pruebas_FVerde_Descuentos_8.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

La consulta ya tenía una implementación anterior (`productos_plazo`). Para ver cada prueba fallar por su regla, en una copia se vació su vista (incluido su control de sesión): devuelve una respuesta vacía. La confirmación de la baja se dejó como estaba (contaba todos los productos), para ver fallar el caso nuevo de CP-411: un producto dado de baja ya no se cuenta (D-213).

Al aprobar la implementación, el autor renombró la vista y su URL a `ver_productos_plazo` (D-215); se ajustó el nombre en las pruebas y esta ejecución se repitió con él.

## 2. Resultado

Se corrieron los dos archivos de pruebas (26 casos: 18 pasan, 8 fallan); los casos de la baja que no son de CP-411 no cambian en este paso y pasan.

| Dato (casos del paso) | Cantidad |
|---|---|
| Casos ejecutados | 12 |
| Pasaron | 4 |
| Fallaron | 8 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-411 | `test_pedir_la_baja_muestra_la_confirmacion[dos-a 2 productos.]` | PASÓ | — |
| CP-411 | `test_pedir_la_baja_muestra_la_confirmacion[un_producto-a 1 producto.]` | PASÓ | — |
| CP-411 | `test_pedir_la_baja_muestra_la_confirmacion[uno_dado_de_baja-a 1 producto.]` | FALLÓ | `assert 'dejará de aplicarse a 1 producto.' in '\n\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angosta…` |
| CP-416 | `test_sin_sesion_se_pide_iniciar_sesion` | FALLÓ | `assert 200 == 302` |
| CP-417 | `test_sin_el_permiso_de_ver_los_descuentos` | FALLÓ | `AssertionError: assert 'no tiene acceso' in ''` |
| CP-418 | `test_ver_cuenta_todos_los_productos` | PASÓ | — |
| CP-419 | `test_muestra_el_descuento_y_sus_productos` | FALLÓ | `AssertionError: verano` |
| CP-420 | `test_un_producto_dado_de_baja_aparece_tachado` | FALLÓ | `TypeError: argument of type 'NoneType' is not iterable` |
| CP-421 | `test_descuento_que_no_se_puede_consultar[dado_de_baja]` | FALLÓ | `AssertionError: assert 'no existe' in ''` |
| CP-421 | `test_descuento_que_no_se_puede_consultar[inexistente]` | FALLÓ | `AssertionError: assert 'no existe' in ''` |
| CP-421 | `test_descuento_que_no_se_puede_consultar[por_expiracion]` | FALLÓ | `AssertionError: assert 'no existe' in ''` |
| CP-422 | `test_la_consulta_no_se_anuncia` | PASÓ | — |

Los casos del paso que pasan lo hacen sin la implementación nueva:

- CP-411 con todos los productos activos: la cuenta da lo mismo con el filtro o sin él; el caso con uno dado de baja sí falla.
- CP-418 ("Ver (N)" cuenta todos): la tabla ya contaba todos los productos. Su regla queda verificada por la mutación (M14).
- CP-422 (la consulta no se anuncia): una respuesta vacía tampoco anuncia nada. Es una regla de ausencia; se cumple en la fase verde.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_9.md`).
