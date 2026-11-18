# Pruebas — Fase roja 4 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios: la pantalla de usuarios (paso 5) y la de roles (paso 2 de roles) |
| **Pruebas** | CP-1176 a CP-1191 (usuarios) y CP-1069 a CP-1082 y CP-1192 (roles): `apps/usuarios/tests/test_usuarios.py` y `apps/roles/tests/test_vistas_roles.py` |
| **Documento de pruebas** | [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) (D-603 a D-613) y [PRUEBAS_roles_pantallas.md](../../Roles/pruebas/PRUEBAS_roles_pantallas.md) (D-550 a D-558) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (10/11/2026). |
| **Comando** | `pytest` de esos dos archivos, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 50 (34 de usuarios y 16 de roles) |
| Pasan | 0 |

## 2. Por qué fallan

Todas fallan porque no existen las pantallas ni sus direcciones (`usuarios:usuarios`, `usuarios:roles_usuario` y `roles:roles`): falta implementar todo lo del paso.

**Corrección de las pruebas antes de implementar.** El ayudante que busca la fila de un usuario o de un rol buscaba el nombre en toda la página, y el menú lateral muestra el nombre del gerente y su rol: ahora busca solo dentro de la tabla. En el documento, CP-1188 pasó de 15 a 16 usuarios "Rodolfo", porque con 15 no hay página 2. Lo que esperan los casos no cambió.
