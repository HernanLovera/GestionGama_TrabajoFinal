# Pruebas — Fase verde 1 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios: el modelo del usuario y los permisos desde la base (pasos 1 y 2 del plan, juntos, D-559) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1083 a CP-1134, de CP-1058 y CP-1121 a CP-1125 (roles) y de CP-555 (inventario, modificado) |
| **Ejecución anterior** | [Pruebas_FRoja_Usuarios_1.md](Pruebas_FRoja_Usuarios_1.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (09 y 10/11/2026): `apps/usuarios/models.py` (los datos del modelo relacional, el estado, la contraseña cifrada en `contrasena_usuario`, los roles y las operaciones), `managers.py` (el gerente inicial), `servicios.py` (los permisos y el gerente desde la base; `revocar_rol`), el filtro de plantilla `es_gerente` en `templatetags/permisos.py`, `es_empleado` y el rol Empleado protegido en `apps/roles/models.py`, el menú lateral y el panel de notificaciones, el nombre del cajero en ventas, el correo al gerente en clientes, el permiso del historial del producto y el cifrado rápido de las contraseñas en la configuración de pruebas. Las migraciones `0003_datos_del_modelo_relacional.py` y `0004_reglas_de_los_datos.py`, aplicadas en la base real con la autorización del autor, después de respaldarla (`respaldos/gamagestion_antes_usuarios_20261110.dump`); entre las dos se cargaron los datos del usuario gerente que dio el autor. |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2481** |
| Pasaron (`.`) | **2475** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes y los hooks de pre-commit pasan.

**En la copia aparecieron tres problemas, corregidos antes de aplicar:**
- Dos errores de la reescritura de las pruebas de ventas (D-578): un carácter invisible en `apps/ventas/tests/conftest.py` y un parámetro agregado a una fixture equivocada (`reposicion`, en `test_vistas_registro.py`). Lo que esas pruebas esperan no cambió.
- El usuario se mostraba como "Apellido, Nombre"; el caso del admin de ventas (D-354, el nombre completo del cajero) espera "Ana López": se muestra como "Nombre Apellido".
- Una corrida en la copia que cruzó la medianoche hizo fallar dos casos de los lotes que calculan sus fechas desde "hoy" (CP-485); corridos de nuevo, pasan. No tiene que ver con este cambio.

`apps/usuarios/models.py` queda con 99 % de cobertura en esta parte: sin ejecutar quedan la forma de mostrar el usuario (la prueban las pruebas de ventas, que corren en la otra parte) y el error de la base que se vuelve a lanzar si el registro se rechazara por otra causa que no sea un dato repetido.

## 2. Casos

| CP | Resultado |
|---|---|
| CP-1083 a CP-1134 (usuarios) | PASARON |
| CP-1058, CP-1121 a CP-1125 (roles) | PASARON |
| CP-555 (inventario, modificado por D-577) | PASÓ |
| Los casos de los otros módulos reescritos (D-578) | PASARON |

**Interpretación.** Pasan todas las pruebas que fallaban en la fase roja. Antes eran 2400 pasando y 7 omitidas; CP-1058 dejó de estar omitida y se suman las pruebas nuevas de usuarios y roles. Las 6 omitidas son las de siempre.
