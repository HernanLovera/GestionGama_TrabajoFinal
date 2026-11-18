# Pruebas — Fase roja 7 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios: dar de baja un usuario (paso 8) |
| **Pruebas** | CP-1254 a CP-1263 (`apps/usuarios/tests/test_baja_usuario.py`) |
| **Documento de pruebas** | [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) (D-658 a D-665) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |
| **Comando** | `pytest` de ese archivo, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 10 |
| Pasan | 0 |

## 2. Por qué fallan

Todas fallan porque no existen las direcciones de la baja: `usuarios:baja_usuario` (5) y `usuarios:aplicar_baja_usuario` (5). Falta implementar todo lo del paso.
