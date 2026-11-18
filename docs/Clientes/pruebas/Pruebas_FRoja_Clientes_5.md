# Pruebas — Fase roja 5 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: el alta, la modificación y la baja con los correos (paso 3 del plan) |
| **Pruebas** | `apps/clientes/tests/test_vistas_abm.py` (CP-863 a CP-889) |
| **Documento de pruebas** | [PRUEBAS_clientes_pantallas.md](PRUEBAS_clientes_pantallas.md) (D-441 a D-453) |
| **Ejecución anterior** | [Pruebas_Mutacion_Clientes_4.md](Pruebas_Mutacion_Clientes_4.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (07/11/2026). |

---

## 1. Ejecución

En el proyecto:

| Resultado | Ejecuciones |
|---|---|
| Fallan | 38 |
| Pasan | 0 |

## 2. Por qué fallan

Las 38 fallan porque todavía no existen las direcciones del alta, la modificación y la baja (`NoReverseMatch`): las ventanas no están implementadas.

Todas fallan por lo que falta implementar. Black (el del hook del proyecto) reacomodó algunas líneas largas de las pruebas.
