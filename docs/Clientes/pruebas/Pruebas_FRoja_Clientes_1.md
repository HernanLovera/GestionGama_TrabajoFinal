# Pruebas — Fase roja 1 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: el modelo (paso 1 del plan, D-422) |
| **Pruebas** | `apps/clientes/tests/test_models.py` (CP-825 a CP-849), con `apps/clientes/tests/conftest.py` |
| **Documento de pruebas** | [PRUEBAS_clientes_modelos.md](PRUEBAS_clientes_modelos.md) (D-422 a D-433) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (07/11/2026). |

---

## 1. Ejecución

En el proyecto:

| Resultado | Ejecuciones |
|---|---|
| Fallan | 68 |
| Pasan | 1 |

## 2. Por qué fallan

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| El alta (CP-825 a CP-838) y las que crean clientes con el alta | 52 | `Cliente.crear` no existe. |
| La modificación (CP-839 a CP-843) | 9 | `cliente.modificar` no existe. |
| La baja (CP-845 a CP-848; las dos de CP-848 empiezan con una baja) | 5 | `cliente.dar_baja` no existe. |
| Las reservas pendientes (CP-844) | 1 | `cliente.reservas_pendientes` no existe. |
| El teléfono no es único (CP-849, paso 2) | 1 | La base todavía tiene la restricción de unicidad del teléfono (D-423). |

Todas fallan por lo que falta implementar.

**Lo que ya pasa, y por qué está bien:** CP-849, paso 1 (el DNI es único en la base). La tabla ya tiene esa restricción desde el paso 1 de ventas (D-314); el caso verifica que se conserve.

Incluye el ajuste de CP-831 aprobado por el autor (07/11/2026): un DNI que empieza con 0 se rechaza (D-425). Black acepta las pruebas sin cambios.
