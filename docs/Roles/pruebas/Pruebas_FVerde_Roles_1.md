# Pruebas — Fase verde 1 (TDD) — Roles

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de roles: el modelo (paso 1 del plan, D-536) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1032 a CP-1065 |
| **Ejecución anterior** | [Pruebas_FRoja_Roles_1.md](Pruebas_FRoja_Roles_1.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (09/11/2026): la app `apps/roles` (`apps.py`, `models.py` con `Permiso` y `Rol`, `admin.py`), sus migraciones `0001_initial.py` (las tablas) y `0002_datos_iniciales.py` (los 31 permisos, el rol Gerente con el id 1 y el Empleado con el id 2, y el contador de los id), el punto de contacto `revocar_rol` en `apps/usuarios/servicios.py` y la app en `config/settings/base.py`. Las migraciones se aplicaron también en la base real con la autorización del autor, después de respaldarla (`respaldos/gamagestion_antes_roles_20261109.dump`). |
| **Comando** | `pytest`, en dos partes: todo menos ventas, y ventas |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2404** |
| Pasaron (`.`) | **2397** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **7** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes y los hooks de pre-commit pasan (black reacomodó dos líneas de las pruebas, sin cambiar lo que hacen).

En la copia, CP-1062 falló la primera vez: al cambiar desde el admin el nombre de un rol por el de otro activo, el admin daba un error en lugar del mensaje. El admin no edita la baja, y Django no controla una restricción que usa un campo que el formulario no tiene. Se corrigió en el modelo: la unicidad del nombre siempre tiene en cuenta la baja.

`apps/roles/models.py` queda con 95 % de cobertura. Sin ejecutar quedan: el error de la base que se vuelve a lanzar si el alta se rechazara por otra causa que no sea el nombre repetido; el mismo control en la modificación, que ningún caso ejercita (dos modificaciones simultáneas al mismo nombre); y el borrado de un rol que no es el de gerente, que ningún caso ejercita. En la migración de datos, lo que la deshace.

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-1032 a CP-1057, CP-1059 a CP-1065 | 43 | PASARON |
| CP-1058 | 1 | OMITIDA (hasta el módulo de usuarios, D-546) |

**Interpretación.** Pasan las 43 pruebas que fallaban en la fase roja. El resto del proyecto sigue pasando: antes eran 2354; se suman las 43 de roles. Las omitidas son las 6 de las ejecuciones anteriores y CP-1058.
