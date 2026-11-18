# Pruebas — Fase verde 42 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de inventario: fraccionamientos simultáneos con ventas |
| **Pruebas** | Todas las del proyecto; detalle de CP-632 a CP-636 |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_41.md](Pruebas_FRoja_Inventario_41.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-083, D-340 y D-341): `fraccionar` bloquea el paquete y su fraccionado, en el orden de su clave, y lee su stock de la base (`apps/inventario/models.py`); `asociar_lotes` bloquea el producto (`apps/descuentos/models.py`). Se aplicaron juntas. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1643** |
| Pasaron (`.`) | **1636** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

Además: los hooks de pre-commit (black, ruff y bandit) pasan; `makemigrations --check` no detecta cambios pendientes y `manage.py check` no informa problemas.

## 2. Casos de CP-632 a CP-636

| CP | Prueba | Resultado |
|---|---|---|
| CP-632 | `TestFraccionamientosConVentas::test_el_fraccionamiento_espera_a_la_venta_de_la_bolsa` | PASÓ |
| CP-633 | `TestFraccionamientosConVentas::test_el_fraccionamiento_espera_a_la_venta_del_fraccionado` | PASÓ |
| CP-634 | `TestFraccionamientosConVentas::test_el_fraccionamiento_se_rechaza_si_la_venta_dejo_menos_stock` | PASÓ |
| CP-635 | `TestFraccionamientosConVentas::test_la_venta_espera_al_fraccionamiento` | PASÓ |
| CP-636 | `TestFraccionamientosConVentas::test_el_fraccionamiento_usa_el_stock_de_la_base` | PASÓ |

**Interpretación.** Los 5 casos pasan: los 4 que fallaban en la fase roja y CP-635, que ya pasaba y se mantiene. Las 7 omitidas son las mismas de las ejecuciones anteriores. El resto del proyecto sigue pasando. Corrió junto con la fase verde 23 de descuentos ([Pruebas_FVerde_Descuentos_23.md](../../Descuentos/pruebas/Pruebas_FVerde_Descuentos_23.md)).
