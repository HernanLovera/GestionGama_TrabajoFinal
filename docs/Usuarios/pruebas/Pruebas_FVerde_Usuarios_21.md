# Pruebas — Fase verde 21 (TDD) — CP-1126 con el permiso del precio en masa

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Módulo** | Usuarios: los permisos desde la base (CP-1126), con el permiso 41, `inventario.modificar_precio_en_masa` (D-1284). |
| **Pruebas** | CP-1126 (`apps/usuarios/tests/test_servicios.py::TestPermisosDesdeLaBase::test_los_permisos_del_gerente_y_del_empleado`) |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_20.md](Pruebas_FVerde_Usuarios_20.md) |
| **Cambios en el proyecto** | Aprobados por el autor (respuesta 1253, 24/11/2026): CP-1126 en [PRUEBAS_usuarios_modelos.md](PRUEBAS_usuarios_modelos.md) (41 permisos; el empleado tampoco tiene el del precio en masa; D-1284 en las referencias y la trazabilidad) y su prueba. Sin cambios en el código del sistema. |

---

## 1. Qué pasó

El CI del repositorio, que corre todas las pruebas, falló en CP-1126 (1 falla y 4206 pasan): la prueba esperaba 40 permisos y hay 41 desde IMPL-218. Al agregar el permiso solo se buscaron las pruebas que cuentan los permisos en el módulo de roles, y las fases de ese paso corrieron solo inventario, auditoría, notificaciones y roles. El sistema funcionaba bien: lo que había quedado viejo era lo esperado de la prueba. Además del conteo, la lista de los permisos que el empleado no tiene no incluía el nuevo, que es solo del gerente (D-1284).

## 2. Sin fase roja

La falla ya la mostró el CI; la corrección es de lo esperado, sin cambios en el código.

## 3. Ejecución

En el proyecto, creando la base de prueba, a pedido del autor solo usuarios y roles: `pytest apps/usuarios apps/roles --create-db`. Los hooks pasan.

## 4. Resumen

- **440 pasan y ninguna falla.**
