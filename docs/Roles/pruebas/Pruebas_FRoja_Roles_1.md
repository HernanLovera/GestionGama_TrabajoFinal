# Pruebas — Fase roja 1 (TDD) — Roles

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de roles: el modelo (paso 1 del plan, D-536) |
| **Pruebas** | `apps/roles/tests/test_models.py` (CP-1032 a CP-1060) y `apps/roles/tests/test_admin.py` (CP-1061 a CP-1065), con `apps/roles/tests/conftest.py` |
| **Documento de pruebas** | [PRUEBAS_roles_modelos.md](PRUEBAS_roles_modelos.md) (D-536 a D-549) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (09/11/2026). |
| **Comando** | `pytest apps/roles`, en una copia del proyecto igual a él, con su propia base de prueba |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan (no se pueden cargar) | 44 (una de ellas, CP-1058, quedará omitida hasta el módulo de usuarios) |
| Pasan | 0 |

Las 44 ejecuciones son las 37 pruebas con sus variantes: 39 del modelo y 5 del admin. CP-1065 se agregó a pedido del autor (09/11/2026), al encontrar que D-548 no tenía un caso para la búsqueda y el filtro del admin; su fase roja es la misma.

## 2. Por qué fallan

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| Todas | 44 | La app `apps.roles` todavía no existe: el conftest no puede importar `Rol` ni `Permiso` (`ModuleNotFoundError: No module named 'apps.roles.models'`), así que pytest no llega a cargar ninguna prueba. |

Todas fallan por lo que falta implementar: la app, los modelos, la migración con los permisos y los roles iniciales, las operaciones, el punto de contacto de usuarios y el admin.

**Lo que ya pasa:** nada. Ningún caso verifica algo que ya exista.

Black acepta las pruebas sin cambios.
