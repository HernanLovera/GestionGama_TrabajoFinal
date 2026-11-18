# Pruebas — Fase roja 5 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 27/10/2026 |
| **Módulo** | Gestión de ventas: paso 2, armar y registrar la venta |
| **Pruebas** | `apps/ventas/tests/test_registro.py` (CP-605 a CP-627) |
| **Documento de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-330 a D-338) |
| **Ejecución anterior** | [Pruebas_FVerde_Ventas_2.md](Pruebas_FVerde_Ventas_2.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Método

Las pruebas nuevas corrieron en el proyecto, que todavía no tiene las operaciones de armar y registrar la venta.

**Ejecución:** `pytest apps/ventas/tests/test_registro.py --create-db`.

## 2. Resultado

| Dato | Valor |
|---|---|
| Casos ejecutados | **50** (23 CP) |
| Fallaron | **50** |
| Pasaron | **0** |

Todas fallan con `AttributeError: type object 'Venta' has no attribute 'armar'`: la operación no existe todavía. Para ver cada prueba fallar por lo que exige y no por la falta de la operación, la fase roja 6 corre sobre una copia con un esqueleto.
