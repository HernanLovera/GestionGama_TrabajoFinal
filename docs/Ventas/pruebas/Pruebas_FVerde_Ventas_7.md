# Pruebas — Fase verde 7 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: anular la venta (paso 4) |
| **Pruebas** | Todas las del proyecto; detalle de CP-645 a CP-653 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_10.md](Pruebas_FRoja_Ventas_10.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-085, D-346 y D-347): `Venta.anular(razon_anulacion, notas_anulacion, fecha)` en `apps/ventas/models.py`. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1671** |
| Pasaron (`.`) | **1664** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

Además: los hooks de pre-commit (black, ruff y bandit) pasan; `makemigrations --check` no detecta cambios pendientes y `manage.py check` no informa problemas. Cobertura de `apps/ventas/models.py`: 98 % (solo quedan sin ejecutar los `__str__`).

## 2. Casos de CP-645 a CP-653

| CP | Prueba | Resultado |
|---|---|---|
| CP-645 | `TestAnularLaVenta::test_anular_por_devolucion` | PASÓ |
| CP-646 | `TestAnularLaVenta::test_anular_con_perdida[Mercadería defectuosa]` | PASÓ |
| CP-646 | `TestAnularLaVenta::test_anular_con_perdida[Otro]` | PASÓ |
| CP-647 | `TestAnularLaVenta::test_anular_una_venta_con_perdida[Otro-perdida0]` | PASÓ |
| CP-647 | `TestAnularLaVenta::test_anular_una_venta_con_perdida[Devolución-perdida1]` | PASÓ |
| CP-648 | `TestAnularLaVenta::test_dentro_del_plazo[dia0]` | PASÓ |
| CP-648 | `TestAnularLaVenta::test_dentro_del_plazo[dia1]` | PASÓ |
| CP-648 | `TestAnularLaVenta::test_fuera_del_plazo` | PASÓ |
| CP-648 | `TestAnularLaVenta::test_el_plazo_se_cuenta_desde_la_fecha_local` | PASÓ |
| CP-649 | `TestAnularLaVenta::test_una_venta_anulada_no_se_anula_de_nuevo` | PASÓ |
| CP-650 | `TestAnularLaVenta::test_razon_invalida[None]` | PASÓ |
| CP-650 | `TestAnularLaVenta::test_razon_invalida[]` | PASÓ |
| CP-650 | `TestAnularLaVenta::test_razon_invalida[Reembolso]` | PASÓ |
| CP-650 | `TestAnularLaVenta::test_notas_demasiado_largas` | PASÓ |
| CP-650 | `TestAnularLaVenta::test_notas_vacias_y_limite[-None]` | PASÓ |
| CP-650 | `TestAnularLaVenta::test_notas_vacias_y_limite[xxx…-xxx…]` (200 caracteres) | PASÓ |
| CP-651 | `TestAnularLaVenta::test_anular_no_cambia_el_resto` | PASÓ |
| CP-652 | `TestAnularLaVenta::test_dos_anulaciones_simultaneas` | PASÓ |
| CP-653 | `TestAnularLaVenta::test_anular_con_una_venta_leida_antes` | PASÓ |

**Interpretación.** Los 19 casos pasan, y los 19 fallaban en la fase roja. Las 7 omitidas son las mismas de las ejecuciones anteriores. El resto del proyecto sigue pasando.
