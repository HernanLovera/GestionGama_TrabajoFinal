# Pruebas — Fase roja 21 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos: paso 15, herramientas (tarea diaria, admin y datos de ejemplo) |
| **Pruebas** | `apps/descuentos/tests/test_tareas.py` (CP-520 a CP-527), `test_admin.py` (CP-528 a CP-531) y `test_comandos.py` (CP-532 a CP-536) |
| **Documento de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) (secciones 20 a 22; D-275 a D-281) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_19.md](Pruebas_FVerde_Descuentos_19.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

En una copia del proyecto se agregó como pieza vacía la tarea `revisar_descuentos`, que no hace nada. Lo demás quedó como estaba: la tarea anterior programada a las 3 de la mañana (que llama a un método que ya no existe), el admin de descuentos vacío, poblar_descuentos con los nombres anteriores de los campos y poblar_inventario sin productos expirables.

## 2. Resultado

| Dato (casos del paso) | Cantidad |
|---|---|
| Casos ejecutados | 24 |
| Pasaron | 5 |
| Fallaron | 19 |
| Omitidos | 0 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-520 | `test_esta_programada_a_las_cero_horas` | FALLÓ | `assert 0 == 1` |
| CP-521 | `test_quita_los_lotes_vencidos_y_lo_anuncia` | FALLÓ | `AssertionError: assert [(Decimal('10...'20.00'), 60)] == [(Decimal('20'), 60)]` |
| CP-522 | `test_un_lote_que_entra_en_la_anticipacion` | FALLÓ | `AssertionError: assert 'Inactivo' == Descuento.Est...scuento.ACTIVO` |
| CP-523 | `test_sin_cambios_no_se_anuncia_nada` | PASÓ | — |
| CP-524 | `test_los_dados_de_baja_no_se_procesan` | PASÓ | — |
| CP-525 | `test_bajo_el_umbral_se_inicia_la_reposicion` | FALLÓ | `AssertionError: assert Decimal('30.00') == Decimal('5')` |
| CP-526 | `test_descuentos_por_plazo_que_entran_o_salen_de_vigencia[dado_de_baja]` | PASÓ | — |
| CP-526 | `test_descuentos_por_plazo_que_entran_o_salen_de_vigencia[desactivado]` | PASÓ | — |
| CP-526 | `test_descuentos_por_plazo_que_entran_o_salen_de_vigencia[empieza]` | FALLÓ | `AssertionError: assert [] == [{'usuario': ...': True, ...}]` |
| CP-526 | `test_descuentos_por_plazo_que_entran_o_salen_de_vigencia[en_curso]` | PASÓ | — |
| CP-526 | `test_descuentos_por_plazo_que_entran_o_salen_de_vigencia[termina]` | FALLÓ | `AssertionError: assert [] == [{'usuario': ...': True, ...}]` |
| CP-527 | `test_una_falla_no_frena_a_los_demas` | FALLÓ | `AssertionError: assert [(Decimal('2....'10.00'), 60)] == [(Decimal('10'), 60)]` |
| CP-528 | `test_nada_se_borra_ni_se_agrega_desde_el_admin[DescPorExpiracion]` | FALLÓ | `KeyError: <class 'apps.descuentos.models.DescPorExpiracion'>` |
| CP-528 | `test_nada_se_borra_ni_se_agrega_desde_el_admin[DescPorPlazo]` | FALLÓ | `KeyError: <class 'apps.descuentos.models.DescPorPlazo'>` |
| CP-528 | `test_nada_se_borra_ni_se_agrega_desde_el_admin[Lote]` | FALLÓ | `KeyError: <class 'apps.descuentos.models.Lote'>` |
| CP-529 | `test_los_lotes_solo_se_consultan` | FALLÓ | `KeyError: <class 'apps.descuentos.models.Lote'>` |
| CP-530 | `test_en_la_modificacion_solo_se_editan_el_nombre_y_el_porcentaje[DescPorExpiracion-editables1]` | FALLÓ | `KeyError: <class 'apps.descuentos.models.DescPorExpiracion'>` |
| CP-530 | `test_en_la_modificacion_solo_se_editan_el_nombre_y_el_porcentaje[DescPorPlazo-editables0]` | FALLÓ | `KeyError: <class 'apps.descuentos.models.DescPorPlazo'>` |
| CP-531 | `test_la_baja_usa_la_operacion_del_modelo` | FALLÓ | `KeyError: <class 'apps.descuentos.models.DescPorPlazo'>` |
| CP-532 | `test_poblar_inventario_marca_los_expirables_y_algunos_dados_de_baja` | FALLÓ | `assert set()` |
| CP-533 | `test_poblar_descuentos_por_plazo` | FALLÓ | `failed on setup with "django.core.exceptions.FieldError: Cannot resolve keyword 'activo' into field. Choices are: baja, …` |
| CP-534 | `test_poblar_descuentos_por_expiracion` | FALLÓ | `failed on setup with "django.core.exceptions.FieldError: Cannot resolve keyword 'activo' into field. Choices are: baja, …` |
| CP-535 | `test_repetir_no_duplica_y_limpiar_vuelve_a_cargar` | FALLÓ | `failed on setup with "django.core.exceptions.FieldError: Cannot resolve keyword 'activo' into field. Choices are: baja, …` |
| CP-536 | `test_limpiar_el_inventario_borra_tambien_los_descuentos` | FALLÓ | `failed on setup with "django.core.exceptions.FieldError: Cannot resolve keyword 'activo' into field. Choices are: baja, …` |

Todas las fallas se deben a la regla del caso: la tarea vacía no quita lotes, no recalcula estados, no inicia la reposición ni anuncia, y no está programada a las 00:00; el admin no tiene nada registrado; poblar_descuentos falla con un campo que ya no existe (`activo`) y poblar_inventario no marca expirables ni deja productos dados de baja.

Pasan los casos de lo que no debe ocurrir: sin cambios no se anuncia nada (CP-523), los dados de baja no se procesan (CP-524) y los plazos en curso, desactivados o dados de baja no se anuncian (CP-526). Sus reglas se verifican además con la mutación.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_20.md`).
