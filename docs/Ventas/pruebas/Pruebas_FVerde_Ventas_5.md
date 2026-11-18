# Pruebas — Fase verde 5 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: historial de descuentos al registrar la venta (paso 3) |
| **Pruebas** | Todas las del proyecto; detalle de CP-637 a CP-643 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_8.md](Pruebas_FRoja_Ventas_8.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-084, D-343): `HistorialDescuento.registrar_entrada_desc(venta, items)` y su llamada desde `Venta.registrar`, en `apps/ventas/models.py`. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1651** |
| Pasaron (`.`) | **1644** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

Además: los hooks de pre-commit (black, ruff y bandit) pasan; `makemigrations --check` no detecta cambios pendientes y `manage.py check` no informa problemas. Cobertura de `apps/ventas/models.py`: 98 % (solo quedan sin ejecutar los `__str__`).

## 2. Casos de CP-637 a CP-643

| CP | Prueba | Resultado |
|---|---|---|
| CP-637 | `TestHistorialDeDescuentos::test_registra_la_entrada_con_sus_datos` | PASÓ |
| CP-638 | `TestHistorialDeDescuentos::test_un_producto_partido_registra_dos_entradas` | PASÓ |
| CP-639 | `TestHistorialDeDescuentos::test_solo_los_items_con_descuento_registran_entradas` | PASÓ |
| CP-640 | `TestHistorialDeDescuentos::test_una_entrada_por_item_con_la_misma_venta_y_fecha` | PASÓ |
| CP-641 | `TestHistorialDeDescuentos::test_la_entrada_conserva_los_datos` | PASÓ |
| CP-642 | `TestHistorialDeDescuentos::test_si_falla_el_historial_no_se_registra_la_venta` | PASÓ |
| CP-643 | `TestHistorialDeDescuentos::test_una_venta_cambiada_no_deja_entradas` | PASÓ |
| CP-643 | `TestHistorialDeDescuentos::test_una_venta_sin_stock_no_deja_entradas` | PASÓ |

**Interpretación.** Los 8 casos pasan: los 7 que fallaban en la fase roja y CP-643 paso 1, que ya pasaba y ahora verifica algo real (las ventas registradas sí dejan entradas). Las 7 omitidas son las mismas de las ejecuciones anteriores. El resto del proyecto sigue pasando.
