# Pruebas — Fase roja 4 (TDD) — Roles

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de roles: la baja de un rol (paso 5) |
| **Pruebas** | CP-1218 a CP-1225 (`apps/roles/tests/test_baja_rol.py`) |
| **Documento de pruebas** | [PRUEBAS_roles_pantallas.md](PRUEBAS_roles_pantallas.md) (D-630 a D-636) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |
| **Comando** | `pytest` de ese archivo, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 11 |
| Pasan | 0 |

## 2. Por qué fallan

Todas fallan porque no existen las direcciones de la baja: `roles:baja_rol` (8) y `roles:aplicar_baja_rol` (3). Falta implementar todo lo del paso.

En CP-1225, el primer paso (Juan Pérez ve la pantalla de ventas con el rol Cajero) ya pasa: la prueba falla recién al pedir la baja.
