# Pruebas — Fase roja 1 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de descuentos: paso 1, modelo |
| **Pruebas** | `apps/descuentos/tests/test_models.py` (CP-282 a CP-337) y `apps/descuentos/tests/conftest.py` |
| **Documento de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) |
| **Ejecución anterior** | — (primera del módulo) |
| **Cambios en el proyecto** | Se agregaron las pruebas del modelo y su documento, con las decisiones D-147 a D-168, aprobadas por el autor. |

---

## 1. Ejecución

En el proyecto, sin cambios en el código: `pytest apps/descuentos/tests --create-db`.

## 2. Resultado

| Dato | Valor |
|---|---|
| Casos ejecutados | **0** |
| Error | `ImportError: cannot import name 'DescPorExpiracion' from 'apps.descuentos.models'` (al cargar `conftest.py`) |

**Interpretación.** El código anterior del módulo no tiene las clases del modelo relacional (`DescPorPlazo`, `DescPorExpiracion`, D-147): las pruebas no pueden siquiera cargarse. Para ver cada caso fallar por su regla, la fase roja 2 se hace en una copia con el esqueleto del modelo (las clases y los atributos, y las operaciones vacías), como en la fase roja 2 de inventario.

**Próximo paso:** [Pruebas_FRoja_Descuentos_2.md](Pruebas_FRoja_Descuentos_2.md).
