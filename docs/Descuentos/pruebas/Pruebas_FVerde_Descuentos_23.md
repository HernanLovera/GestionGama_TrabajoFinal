# Pruebas — Fase verde 23 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de descuentos: la carga de lotes con ventas simultáneas |
| **Pruebas** | Todas las del proyecto; detalle de CP-629 a CP-631 |
| **Ejecución anterior** | [Pruebas_FRoja_Descuentos_24.md](Pruebas_FRoja_Descuentos_24.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-083, D-340 y D-341): `asociar_lotes` bloquea el producto y lee su stock de la base dentro de su transacción (`apps/descuentos/models.py`); `fraccionar` bloquea el paquete y su fraccionado y lee su stock de la base (`apps/inventario/models.py`). Se aplicaron juntas. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1643** |
| Pasaron (`.`) | **1636** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

Además: los hooks de pre-commit (black, ruff y bandit) pasan; `makemigrations --check` no detecta cambios pendientes y `manage.py check` no informa problemas. Cobertura de `apps/descuentos/models.py`: 99 %; de `apps/inventario/models.py`: 98 % (las líneas sin ejecutar no son de este cambio).

## 2. Casos de CP-629 a CP-631

| CP | Prueba | Resultado |
|---|---|---|
| CP-629 | `TestCargaDeLotesConVentas::test_la_carga_espera_a_la_venta_y_se_rechaza` | PASÓ |
| CP-630 | `TestCargaDeLotesConVentas::test_la_venta_espera_a_la_carga` | PASÓ |
| CP-631 | `TestCargaDeLotesConVentas::test_la_carga_compara_con_el_stock_de_la_base` | PASÓ |

**Interpretación.** Los 3 casos pasan, y los 3 fallaban en la fase roja. Las 7 omitidas son las mismas de las ejecuciones anteriores. El resto del proyecto sigue pasando. Corrió junto con la fase verde 42 de inventario ([Pruebas_FVerde_Inventario_42.md](../../Inventario/pruebas/Pruebas_FVerde_Inventario_42.md)).
