# Pruebas — Fase roja 6 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios: modificar los roles de un usuario (paso 7) |
| **Pruebas** | CP-1242 a CP-1253 (`apps/usuarios/tests/test_modificar_roles.py`) y CP-1191 (`apps/usuarios/tests/test_usuarios.py`, con lo esperado corregido por D-650) |
| **Documento de pruebas** | [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) (D-650 a D-657) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |
| **Comando** | `pytest` de esos archivos, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 16 |
| Pasan | 27 (las demás de la pantalla de usuarios) |

## 2. Por qué fallan

| Motivo | Ejecuciones |
|---|---|
| No existen las direcciones de la modificación de los roles (`usuarios:editar_roles`, `buscar_roles`, `confirmar_roles` y `aplicar_roles`) | 14 |
| Los usuarios activos todavía no tienen el botón "Modificar roles" (CP-1242) | 1 |
| El usuario gerente todavía tiene el botón de modificar (CP-1191, lo esperado cambió con D-650) | 1 |

Falta implementar todo lo del paso.
