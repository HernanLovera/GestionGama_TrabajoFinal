# IMPL-109: el modelo de roles y permisos

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de roles |
| **Tipo de cambio** | Paso 1 del plan del módulo: decisiones, pruebas, fase roja, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (09/11/2026): el plan, los nombres y las descripciones de los permisos, las decisiones y los casos, CP-1065, la implementación, la migración en la base real y los casos agregados por la mutación |
| **Decisiones** | D-536 a D-549 (en [PRUEBAS_roles_modelos.md](../pruebas/PRUEBAS_roles_modelos.md)) |
| **Pruebas** | CP-1032 a CP-1068, nuevos |
| **Documentación** | CU-70, CU-71, CU-72, CO-74 a CO-80, RF-20, RF-21, modelo relacional (`Rol`, `Permiso`, `Rol_Permiso`) |

---

## 1. Qué se resolvió

- **Los permisos pasan a estar en la base.** Los 31 permisos que ya usaban los módulos implementados, con los nombres de siempre y las descripciones del autor. Son fijos: los carga una migración y ninguna pantalla los crea, los modifica ni los borra.
- **Los roles iniciales.** Gerente, con el id 1 y todos los permisos, y Empleado, con el id 2 y todos menos el de modificar la fórmula de cálculo.
- **El rol y sus operaciones.** El alta, con al menos un permiso; la modificación, que cambia solo el nombre y la descripción; y la baja lógica, que le revoca el rol a los usuarios. El nombre no se repite entre los roles activos, sin distinguir mayúsculas.
- **El rol de gerente es intocable:** no se modifica, no se da de baja y no se elimina.
- **Lo que no cambia todavía:** los permisos se siguen controlando con la respuesta provisoria (`tiene_permiso`) y el usuario conserva su rol de texto, hasta el módulo de usuarios.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-536 | Plan del módulo. |
| D-537 | La app `apps/roles` y las tablas; las descripciones, de hasta 500 caracteres; el nombre del permiso, único (D-80). |
| D-538 | Los permisos son fijos, con las descripciones del autor. |
| D-539 | Los roles iniciales y el contador de los id. |
| D-540 | El rol de gerente se reconoce por su id (`es_gerente`). |
| D-541 | Los datos del rol. |
| D-542 | El nombre único entre los roles activos. |
| D-543 | Las operaciones `crear`, `modificar` y `dar_baja`. |
| D-544 | El estado del rol y las operaciones simultáneas. |
| D-545 | El rol de gerente es intocable; un rol común solo se borra por código. |
| D-546 | El punto de contacto `revocar_rol`, que por ahora no hace nada. |
| D-547 | Los mensajes. |
| D-548 | El admin de roles. |
| D-549 | Cómo se prueba. |

**Además, el autor decidió:**
- agregar CP-1065 (la búsqueda y el filtro del admin), que D-548 no tenía;
- que el mutante M08 (la modificación guarda todos los datos del rol) queda como sobreviviente explicado, porque es equivalente.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 44 ejecuciones: fallan todas, porque la app no existía. | [Pruebas_FRoja_Roles_1.md](../pruebas/Pruebas_FRoja_Roles_1.md) |
| Implementación | Verificada en una copia. CP-1062 falló la primera vez: el admin no controlaba el nombre repetido, porque no edita la baja. Se corrigió en el modelo. | — |
| Fase verde | **2397 pasan, 7 omitidas, ninguna falla.** | [Pruebas_FVerde_Roles_1.md](../pruebas/Pruebas_FVerde_Roles_1.md) |
| Mutación | **46 de 51.** 4 huecos y 1 equivalente. | [Pruebas_Mutacion_Roles_1.md](../pruebas/Pruebas_Mutacion_Roles_1.md) |
| Cierre | CP-1066, CP-1067 y CP-1068, nuevos, y un paso nuevo en CP-1052. Cada prueba falla con su mutante. | [Pruebas_Mutacion_Roles_2.md](../pruebas/Pruebas_Mutacion_Roles_2.md) |
| Fase verde | **2400 pasan, 7 omitidas, ninguna falla.** | [Pruebas_FVerde_Roles_2.md](../pruebas/Pruebas_FVerde_Roles_2.md) |
| Mutación | **50 de 51**; el que sobrevive, explicado. | [Pruebas_Mutacion_Roles_2.md](../pruebas/Pruebas_Mutacion_Roles_2.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/roles/` (nueva, con `startapp`) | `apps.py`; `models.py`, con `Permiso` y `Rol` (reglas, mensajes, la unicidad del nombre en la base, `crear`, `modificar`, `dar_baja`, `es_gerente` y el borrado que rechaza al gerente); `admin.py`, con el admin de roles y el de permisos. |
| `apps/roles/migrations/0001_initial.py` | Las tablas `Permiso`, `Rol` y la de la relación entre los dos. |
| `apps/roles/migrations/0002_datos_iniciales.py` | Los 31 permisos, los roles Gerente (id 1) y Empleado (id 2), y el contador de los id, que sigue en el 3. |
| `apps/usuarios/servicios.py` | El punto de contacto `revocar_rol(rol)`, que por ahora no hace nada. |
| `config/settings/base.py` | La app, en las apps instaladas. |
| Pruebas | **Nuevos:** `apps/roles/tests/` (`conftest.py`, `test_models.py`, `test_admin.py`). Ninguna prueba anterior cambió. |

**Base de datos:** las dos migraciones se aplicaron en la base real, con la autorización del autor, después de respaldarla (`respaldos/gamagestion_antes_roles_20261109.dump`). Quedaron los 31 permisos, el Gerente con 31 y el Empleado con 30.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: en el admin, ver los roles y los permisos; modificar el nombre y la descripción de un rol nuevo; comprobar que el Gerente solo se consulta y que no se puede agregar ni borrar. |

## 6. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/clientes/respaldo_roles1`.
- **Las pruebas con dos conexiones vacían la base al terminar.** Por eso no dependen de los datos de la migración. Va a importar más en el módulo de usuarios, cuando los permisos se lean de la base.
- **Cambios para el TF:** en la sección 5 del documento de pruebas y en `Cambios_pendientes_documentacion.md`.
- **Siguiente:** el paso 2, la pantalla principal con la lista de roles y la búsqueda por nombre (CU-75).
