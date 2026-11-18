# Pruebas — Fase roja 1 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de usuarios: el modelo del usuario y los permisos desde la base (pasos 1 y 2 del plan, juntos, D-559) |
| **Pruebas** | Todas las del proyecto. Nuevas: `apps/usuarios/tests/` (`ayudantes.py`, `conftest.py`, `test_models.py`, `test_servicios.py` reescrito, `test_menu.py`), CP-1083 a CP-1134; en roles, CP-1058 completo y CP-1121 a CP-1125; en inventario, CP-1134 y CP-555 modificado. Reescritas (D-578): las pruebas de los otros módulos que creaban usuarios con el rol provisorio de texto |
| **Documento de pruebas** | [PRUEBAS_usuarios_modelos.md](PRUEBAS_usuarios_modelos.md) (D-559 a D-580); en roles, D-573 |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (09/11/2026). |
| **Comando** | `pytest`, en dos partes (todo menos ventas, y ventas), en una copia del proyecto igual a él, sin detenerse cuando un archivo no se puede cargar |

---

## 1. Ejecución

| Resultado | Todo menos ventas | Ventas | Total |
|---|---|---|---|
| Fallan (`F` y `E`) | 940 | 684 | **1624** |
| Pasan | 768 | 51 | **819** |
| Omitidas | 6 | 0 | 6 |

Un archivo, `apps/usuarios/tests/test_servicios.py`, no se puede cargar: se cuenta como un solo error, aunque tiene todas las pruebas de los permisos.

## 2. Por qué fallan

| Causa | Ejecuciones | Por qué |
|---|---|---|
| Los usuarios de las pruebas | 1534 | El ayudante `crear_usuario` (D-579) crea los usuarios con los datos del modelo relacional (`nombre_usuario`, `dni_usuario`, `correo_usuario`…), que el usuario todavía no tiene: `TypeError: Usuario() got unexpected keyword arguments`. Son todas las pruebas, de todos los módulos, que necesitan un usuario. |
| El registro | 38 | `Usuario.registrar` no existe. |
| Los permisos desde la base | 1 (el archivo) | `es_gerente` no existe en `apps/usuarios/servicios.py`. |
| El rol Empleado (D-573) | 4 | `es_empleado` no existe (2); el Empleado todavía se puede dar de baja y eliminar (`DID NOT RAISE`, 2). |
| El gerente inicial | 1 | `create_superuser` todavía pide el correo con el nombre anterior. |

Todas fallan por lo que falta implementar.

**Lo que pasa, y por qué está bien:** las 819 pruebas que no usan usuarios (los modelos de inventario, descuentos, ventas y clientes, entre otras) no dependen de este cambio. Las 6 omitidas son las de siempre.

Black reacomodó algunas líneas de las pruebas reescritas, sin cambiar lo que hacen.
