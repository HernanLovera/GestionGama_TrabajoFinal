# Pruebas — Fase roja 10 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: anular la venta (paso 4) |
| **Pruebas** | `apps/ventas/tests/test_registro.py`, clase `TestAnularLaVenta` (CP-645 a CP-653) |
| **Documento de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-346 a D-348, sección 12) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_6.md](Pruebas_Mutacion_Ventas_6.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

La venta todavía no se puede anular (CU-77). El autor aprobó `venta.anular(razon_anulacion, notas_anulacion, fecha)`, que bloquea la venta y la vuelve a leer antes de anularla (D-346, D-347).

## 2. Ejecución

`pytest apps/ventas/tests/test_registro.py`, con el código actual.

| Dato | Valor |
|---|---|
| Casos nuevos ejecutados | **19** (9 CP) |
| Fallaron | **19** |
| Pasaron | **0** |
| Casos anteriores del archivo | 60, todos pasan |

| CP | Fallan |
|---|---|
| CP-645 | 1 |
| CP-646 | 2 |
| CP-647 | 2 |
| CP-648 | 4 |
| CP-649 | 1 |
| CP-650 | 6 |
| CP-651 | 1 |
| CP-652 | 1 |
| CP-653 | 1 |

Todas fallan con `AttributeError: 'Venta' object has no attribute 'anular'`: la operación no existe. Ninguna falla por un error de las pruebas.
