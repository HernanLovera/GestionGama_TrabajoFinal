# Pruebas — Fase verde 22 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 27/10/2026 |
| **Módulo** | Gestión de descuentos: reparto de las unidades entre los descuentos |
| **Pruebas** | Todas las del proyecto; detalle de CP-593 a CP-604 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_23.md](Pruebas_FRoja_Descuentos_23.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-082, D-330 a D-338): `repartir_en_descuentos` en `apps/descuentos/servicios.py`, sin las tres funciones anteriores; `Venta.armar` y `Venta.registrar` en `apps/ventas/models.py`; se borraron `views.py`, `urls.py` y las plantillas anteriores de ventas. Se aplicaron juntas. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1634** |
| Pasaron (`.`) | **1627** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

Además: los hooks de pre-commit (black, ruff y bandit) pasan; `makemigrations --check` no detecta cambios pendientes y `manage.py check` no informa problemas. Cobertura total del proyecto: 99 %; de `apps/descuentos/servicios.py`, 100 %; de `apps/ventas/models.py`, 98 % (solo quedan sin ejecutar los `__str__`).

## 2. Casos de CP-593 a CP-604

| CP | Prueba | Resultado |
|---|---|---|
| CP-593 | `TestRepartirEnDescuentos::test_sin_descuentos_una_parte_sin_descuento` | PASÓ |
| CP-594 | `TestRepartirEnDescuentos::test_plazos_que_no_se_aplican[dado_de_baja]` | PASÓ |
| CP-594 | `TestRepartirEnDescuentos::test_plazos_que_no_se_aplican[desactivado]` | PASÓ |
| CP-594 | `TestRepartirEnDescuentos::test_plazos_que_no_se_aplican[fuera_de_plazo]` | PASÓ |
| CP-594 | `TestRepartirEnDescuentos::test_plazos_que_no_se_aplican[producto_dado_de_baja]` | PASÓ |
| CP-595 | `TestRepartirEnDescuentos::test_un_plazo_vigente_alcanza_a_todas_las_unidades` | PASÓ |
| CP-596 | `TestRepartirEnDescuentos::test_entre_dos_plazos_se_aplica_el_de_mayor_porcentaje` | PASÓ |
| CP-597 | `TestRepartirEnDescuentos::test_con_el_mismo_porcentaje_se_aplica_el_creado_primero[Octubre]` | PASÓ |
| CP-597 | `TestRepartirEnDescuentos::test_con_el_mismo_porcentaje_se_aplica_el_creado_primero[Primavera]` | PASÓ |
| CP-598 | `TestRepartirEnDescuentos::test_el_resto_lleva_el_mejor_plazo` | PASÓ |
| CP-598 | `TestRepartirEnDescuentos::test_la_expiracion_alcanza_solo_a_los_lotes_por_vencer` | PASÓ |
| CP-598 | `TestRepartirEnDescuentos::test_menos_unidades_que_las_del_lote_por_vencer` | PASÓ |
| CP-599 | `TestRepartirEnDescuentos::test_todas_en_lotes_por_vencer_una_sola_parte` | PASÓ |
| CP-600 | `TestRepartirEnDescuentos::test_limites_de_la_anticipacion_y_lotes_vencidos` | PASÓ |
| CP-601 | `TestRepartirEnDescuentos::test_un_plazo_mayor_alcanza_a_todas_las_unidades` | PASÓ |
| CP-602 | `TestRepartirEnDescuentos::test_con_el_mismo_porcentaje_predomina_la_expiracion` | PASÓ |
| CP-603 | `TestRepartirEnDescuentos::test_expiracion_dada_de_baja_no_se_aplica` | PASÓ |
| CP-603 | `TestRepartirEnDescuentos::test_expiracion_sin_lotes_por_vencer_no_se_aplica` | PASÓ |
| CP-604 | `TestRepartirEnDescuentos::test_fraccionado_por_peso` | PASÓ |

**Interpretación.** Los 19 casos pasan, incluidos todos los que fallaban en la fase roja. Las 7 omitidas son las mismas de las ejecuciones anteriores. El resto del proyecto no cambió.
