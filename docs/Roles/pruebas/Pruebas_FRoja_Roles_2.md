# Pruebas — Fase roja 2 (TDD) — Roles

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de roles: el alta de un rol (paso 3) |
| **Pruebas** | CP-1193 a CP-1203 (`apps/roles/tests/test_alta_rol.py`) |
| **Documento de pruebas** | [PRUEBAS_roles_pantallas.md](PRUEBAS_roles_pantallas.md) (D-614 a D-621) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |
| **Comando** | `pytest` de ese archivo, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 11 |
| Pasan | 0 |

## 2. Por qué fallan

Todas fallan porque no existen la ventana del alta ni sus pasos (`roles:agregar_rol`, `roles:confirmar_agregar_rol`, `roles:volver_agregar_rol` y `roles:aplicar_agregar_rol`): falta implementar todo lo del paso.

**Corrección del documento antes de implementar** (decisión del autor): la confirmación usa la ventana común del sistema, cuyo botón dice "Aceptar", y no "Confirmar"; se corrigieron D-617, D-618, D-621 y los casos.
