# Pruebas — Fase roja 1 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: paso 1, el modelo del módulo (D-766, D-795) |
| **Pruebas** | `apps/proveedores/tests/test_models.py` (CP-1386 a CP-1410) y `apps/proveedores/tests/test_tablas.py` (CP-1411 a CP-1438), con `apps/proveedores/tests/conftest.py` |
| **Documento de pruebas** | [PRUEBAS_proveedores_modelos.md](PRUEBAS_proveedores_modelos.md) (D-766 a D-796) |
| **Ejecución anterior** | — (primera del módulo) |
| **Cambios en el proyecto** | Solo las pruebas y su documento, aprobados por el autor (14/11/2026). Se borró `apps/proveedores/tests.py` (el archivo vacío de `startapp`): las pruebas van en la carpeta `apps/proveedores/tests/`, como en los demás módulos. |

---

## 1. Ejecución

En el proyecto, sin cambios en el código: `pytest apps/proveedores`.

## 2. Resultado

| Dato | Valor |
|---|---|
| Casos ejecutados | **0** |
| Error | `ImportError: cannot import name 'Consulta' from 'apps.proveedores.models'` (al cargar `conftest.py`) |

**Interpretación.** La app de proveedores solo tiene el `models.py` vacío de `startapp`: las pruebas no pueden siquiera cargarse. Para ver cada caso fallar por su regla, la fase roja 2 se hace en una copia con el esqueleto del modelo, como en la fase roja 2 de ventas.

**Próximo paso:** [Pruebas_FRoja_Proveedores_2.md](Pruebas_FRoja_Proveedores_2.md).
