# Pruebas — Fase roja 16 (TDD) — Clientes (y usuarios y roles)

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulo** | La reactivación de clientes (CU-127) y de usuarios (CU-128), y el permiso de reactivar clientes |
| **Pruebas** | Todas las del proyecto; nuevas: las secciones de la reactivación en `apps/clientes/tests/test_models.py`, `test_admin.py` y `test_vistas_abm.py`, en `apps/usuarios/tests/test_models.py`, el archivo nuevo `apps/usuarios/tests/test_reactivar_usuario.py` y la migración del permiso en `apps/roles/tests/test_models.py`; cambian las que cuentan los permisos (32 en el sistema, 31 del Empleado) |
| **Documentos de pruebas** | [PRUEBAS_clientes_modelos.md](PRUEBAS_clientes_modelos.md) (D-744, D-745), [PRUEBAS_clientes_pantallas.md](PRUEBAS_clientes_pantallas.md) (D-746 a D-748), [PRUEBAS_usuarios_modelos.md](../../Usuarios/pruebas/PRUEBAS_usuarios_modelos.md) (D-749), [PRUEBAS_usuarios_pantallas.md](../../Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md) (D-750, D-751) y [PRUEBAS_roles_modelos.md](../../Roles/pruebas/PRUEBAS_roles_modelos.md) (D-752) |
| **Ejecución anterior** | [Pruebas_FRoja_Clientes_15.md](Pruebas_FRoja_Clientes_15.md) |
| **Cambios en el proyecto** | Solo los casos y las pruebas, aprobados por el autor (13/11/2026). El código del sistema no cambia. |
| **Comando** | `pytest`, en dos partes (todo menos ventas, y ventas), en una copia del proyecto |

---

## 1. Resultado

| Parte | Pasan | Fallan | Errores | Omitidas |
|---|---|---|---|---|
| Todo menos ventas | 2009 | 34 | 0 | 6 |
| Ventas | 739 | 0 | 0 | — |

## 2. Por qué fallan

| Causa | Cuántas | Qué falta |
|---|---|---|
| Clientes: no existe `reactivar()`, ni la acción del admin, ni las direcciones `clientes:reactivar_cliente` y `aplicar_reactivar_cliente` | 11 (CP-1337 a CP-1347) | La reactivación del cliente (D-744 a D-747). |
| Usuarios: no existe `reactivar()` ni las direcciones `usuarios:reactivar_usuario` y `aplicar_reactivar_usuario` | 13 (CP-1348 a CP-1360) | La reactivación del usuario (D-749, D-750). |
| Hay 31 permisos y no 32 | 6 (CP-1032, CP-1033, CP-1067, CP-1121, CP-1122 y CP-1126) y la prueba del admin de roles que cuenta los permisos | El permiso `clientes.reactivar_cliente` (D-752). |
| No existe la migración `0004_permiso_de_reactivar_clientes` | 1 (CP-1361) | La migración del permiso (D-752). |
| CP-1148 y CP-1149 (el botón Pedidos) | 2 | Fallan siempre: el módulo de pedidos no existe. |
