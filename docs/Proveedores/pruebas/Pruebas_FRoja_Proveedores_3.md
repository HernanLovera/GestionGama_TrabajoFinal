# Pruebas — Fase roja 3 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: paso 2, la pantalla de proveedores (D-798 a D-808) |
| **Pruebas** | `apps/proveedores/tests/test_vistas_proveedores.py` (CP-1439 a CP-1455) |
| **Documento de pruebas** | [PRUEBAS_proveedores_pantallas.md](PRUEBAS_proveedores_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FVerde_Proveedores_2.md](Pruebas_FVerde_Proveedores_2.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documento, aprobados por el autor (14/11/2026). |

---

## 1. Ejecución

En el proyecto, sin cambios en el código: `pytest apps/proveedores/tests/test_vistas_proveedores.py`.

## 2. Resultado

| Dato | Valor |
|---|---|
| Ejecuciones | **27** (17 CP) |
| Fallaron | **27** |
| Pasaron | 0 |

**Interpretación.** Todas fallan con `NoReverseMatch`: la dirección `proveedores:proveedores` no existe (la app de proveedores no tiene direcciones ni vistas). Para ver cada caso fallar por su regla, la fase roja 4 se hace en una copia con la dirección y una vista vacía.

**Próximo paso:** [Pruebas_FRoja_Proveedores_4.md](Pruebas_FRoja_Proveedores_4.md).
