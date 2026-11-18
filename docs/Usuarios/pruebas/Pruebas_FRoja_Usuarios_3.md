# Pruebas — Fase roja 3 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios: el registro (paso 4) |
| **Pruebas** | CP-1163 a CP-1175 (`apps/usuarios/tests/test_registro.py`) |
| **Documento de pruebas** | [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) (D-594 a D-602) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (10/11/2026). |
| **Comando** | `pytest` de ese archivo, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 13 |
| Pasan | 0 |

## 2. Por qué fallan

Todas fallan porque no existen la pantalla del registro ni sus pasos (las direcciones `usuarios:registro`, `usuarios:confirmar_registro` y `usuarios:aplicar_registro`): falta implementar todo lo del paso.
