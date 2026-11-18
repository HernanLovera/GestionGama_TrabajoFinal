# Pruebas — Fase roja 3 (TDD) — Roles

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de roles: la modificación de un rol (paso 4) |
| **Pruebas** | CP-1204 a CP-1206 (`apps/roles/tests/test_models.py`), CP-1207 a CP-1217 (`apps/roles/tests/test_modificar_rol.py`) y las que ya llamaban a `modificar` y ahora le pasan los permisos (CP-1046 a CP-1050, CP-1056, CP-1066, CP-1124 y, en usuarios, CP-1097) |
| **Documento de pruebas** | [PRUEBAS_roles_modelos.md](PRUEBAS_roles_modelos.md) (D-622) y [PRUEBAS_roles_pantallas.md](PRUEBAS_roles_pantallas.md) (D-623 a D-629) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |
| **Comando** | `pytest` de las pruebas de roles y del modelo de usuarios, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 26 |
| Pasan | 109 |

## 2. Por qué fallan

| Motivo | Ejecuciones |
|---|---|
| `Rol.modificar` todavía no recibe los permisos (las pruebas del modelo) | 12 |
| Una prueba que ya llamaba a la modificación y ahora espera que se conserven los permisos | 1 |
| No existen las direcciones de la modificación (`roles:editar_rol`, `roles:confirmar_editar_rol`): CP-1207 a CP-1217 | 13 |

Falta implementar todo lo del paso. Las que pasan son las de los pasos anteriores, que no cambian.
