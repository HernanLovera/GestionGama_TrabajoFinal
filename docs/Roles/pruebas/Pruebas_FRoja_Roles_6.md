# Pruebas — Fase roja 6 (TDD) — Roles

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de roles: la casilla de cada módulo en la ventana del alta y de la modificación |
| **Pruebas** | CP-1313 (`apps/roles/tests/test_alta_rol.py`, paso 1, y `apps/roles/tests/test_modificar_rol.py`, paso 2) |
| **Documento de pruebas** | [PRUEBAS_roles_pantallas.md](PRUEBAS_roles_pantallas.md) (D-709) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |
| **Comando** | `pytest -k CasillaDeCadaModulo` de esos dos archivos, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 2 |
| Pasan | 0 |

## 2. Por qué fallan

Las dos fallan en el primer módulo (Clientes): su fila de título no tiene la etiqueta con el nombre ni la casilla. Falta implementar todo lo de D-709.
