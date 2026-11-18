# Pruebas — Fase roja 5 (TDD) — Roles

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de roles: consultar los permisos y los usuarios de un rol (paso 6) |
| **Pruebas** | CP-1226 a CP-1232 (`apps/roles/tests/test_consultas_rol.py`) |
| **Documento de pruebas** | [PRUEBAS_roles_pantallas.md](PRUEBAS_roles_pantallas.md) (D-637 a D-642) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |
| **Comando** | `pytest` de ese archivo, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 7 |
| Pasan | 0 |

## 2. Por qué fallan

Todas fallan porque no existen las direcciones de las consultas: `roles:ver_permisos` (4) y `roles:ver_usuarios` (3). Falta implementar todo lo del paso.
