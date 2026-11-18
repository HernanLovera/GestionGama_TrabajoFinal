# Pruebas — Mutación 8 — Usuarios

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios: la pantalla de usuarios (paso 5) y la de roles (paso 2 de roles) |
| **Pruebas** | `apps/usuarios/tests/test_usuarios.py` y `apps/roles/tests/test_vistas_roles.py` y `apps/usuarios/tests/test_menu.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Usuarios_7.md](Pruebas_Mutacion_Usuarios_7.md) |
| **Método** | El sobreviviente R11 y dos mutantes nuevos de las pestañas, con las comprobaciones corregidas (aprobado por el autor, 10/11/2026). |

---

## 1. Resultado

**3 de 3 detectados: en total, 42 de 42.**

| Mutante | Cambio | Prueba que lo detecta |
|---|---|---|
| R11 | La pestaña Usuarios de la pantalla de roles no lleva a ningún lado | CP-1071 |
| T14 (nuevo) | La pestaña Usuarios no se marca como activa | CP-1179 |
| R13 (nuevo) | La pestaña Roles no se marca como activa | CP-1073 |
