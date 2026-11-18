# Pruebas — Fase verde 1 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: el modelo (paso 1 del plan, D-422) |
| **Pruebas** | Todas las del proyecto; detalle de CP-825 a CP-849 |
| **Ejecución anterior** | [Pruebas_FRoja_Clientes_1.md](Pruebas_FRoja_Clientes_1.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (07/11/2026) en `apps/clientes/models.py`: las reglas de cada dato con sus mensajes, el teléfono no único, el control del DNI repetido (`clean`) y las operaciones `crear`, `modificar`, `reservas_pendientes` y `dar_baja`. La migración `0002_reglas_del_cliente.py`, que en la base solo quita la unicidad del teléfono, aplicada también en la base real con la autorización del autor, después de respaldarla (`respaldos/gamagestion_antes_clientes_reglas_20261107.dump`, 37 tablas con datos; la base no tenía clientes). |
| **Comando** | `pytest` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2110** |
| Pasaron (`.`) | **2104** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes y los hooks de pre-commit pasan (black reacomodó el modelo y la migración). `apps/clientes/models.py` queda con 99 % de cobertura: la línea sin ejecutar vuelve a lanzar el error de la base si el alta se rechazara por otra causa que no sea el DNI repetido.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-825 a CP-849 | 69 | PASARON |

**Interpretación.** Pasan las 68 pruebas que fallaban en la fase roja y la que ya pasaba (CP-849, paso 1). El resto del proyecto sigue pasando: antes eran 2035; se suman las 69 de clientes. Las 6 omitidas son las mismas de las ejecuciones anteriores.
