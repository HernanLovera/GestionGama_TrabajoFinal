# Pruebas — Fase roja 1 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 26/10/2026 |
| **Módulo** | Gestión de ventas: paso 1, modelo |
| **Pruebas** | `apps/ventas/tests/test_models.py` (CP-558 a CP-581) y `apps/ventas/tests/conftest.py` |
| **Documento de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) |
| **Ejecución anterior** | — (primera del módulo) |
| **Cambios en el proyecto** | Se agregaron las pruebas del modelo y su documento, con las decisiones D-293 a D-321, aprobadas por el autor. |

---

## 1. Ejecución

En el proyecto, sin cambios en el código: `pytest apps/ventas/tests --create-db`.

## 2. Resultado

| Dato | Valor |
|---|---|
| Casos ejecutados | **0** |
| Error | `ModuleNotFoundError: No module named 'apps.clientes'` (al cargar `conftest.py`) |

**Interpretación.** No existe la app de clientes (D-314), y la app de ventas está desactivada y tiene el modelo anterior: las pruebas no pueden siquiera cargarse. Para ver cada caso fallar por su regla, la fase roja 2 se hace en una copia con el esqueleto del modelo, como en la fase roja 2 de descuentos.

**Próximo paso:** [Pruebas_FRoja_Ventas_2.md](Pruebas_FRoja_Ventas_2.md).
