# IMPL-110: el modelo del usuario y los permisos desde la base

| | |
|---|---|
| **Fecha** | 09 y 10/11/2026 |
| **Módulo** | Gestión de usuarios (y una corrección del módulo de roles) |
| **Tipo de cambio** | Pasos 1 y 2 del plan del módulo, juntos: decisiones, pruebas, fase roja, implementación (fases verdes), migración de la base real y verificación por mutación |
| **Aprobado por** | Autor del proyecto (09 y 10/11/2026): el plan, las decisiones y los casos, juntar los pasos 1 y 2, los ayudantes de las pruebas, la reescritura de las pruebas de los otros módulos, el cifrado rápido en las pruebas, el filtro de plantilla `es_gerente`, la implementación, la migración de la base real con sus datos de gerente, y los casos agregados por la mutación |
| **Decisiones** | D-559 a D-572, D-574 a D-581 (en [PRUEBAS_usuarios_modelos.md](../pruebas/PRUEBAS_usuarios_modelos.md)); D-573 (en [PRUEBAS_roles_modelos.md](../../Roles/pruebas/PRUEBAS_roles_modelos.md)) |
| **Pruebas** | CP-1083 a CP-1135, nuevos; en roles, CP-1058 completo y CP-1121 a CP-1125, nuevos; en inventario, CP-555 modificado; reescritas las pruebas de los otros módulos que usaban el rol provisorio (D-578) |
| **Documentación** | CU-42 a CU-44, CU-46, CU-47, CU-49 (paso 6), CU-72; CO-49 a CO-53, CO-56 a CO-58, CO-60, CO-80; RF-18, RF-20, RF-21; RNF-13, RNF-14; modelo relacional (`Usuario`, `Usuario_Rol`) |

---

## 1. Qué se resolvió

- **El usuario tiene los datos del modelo relacional**: nombre, apellido, DNI, correo, teléfono y dirección, todos obligatorios y con sus reglas; el estado (Pendiente, Activo o Inactivo) y la baja, que la base mantiene coherentes; la contraseña cifrada; el tema (claro por defecto); y sus **roles reales**.
- **Las operaciones**: el registro (queda pendiente, con el rol Empleado), confirmar o rechazar el registro (el rechazo borra la cuenta), modificar los datos, modificar los roles (sin el de gerente ni roles dados de baja; al gerente no se le cambian) y la baja lógica (nunca del gerente). Todas bloquean y releen el usuario.
- **La contraseña** cumple las reglas de CU-47 y los controles de Django (no común, no parecida a los datos del usuario, no solo números).
- **El gerente inicial** se crea con el comando del superusuario, y hay uno solo.
- **Los permisos se leen de la base**: un usuario activo puede lo que permiten sus roles activos; el gerente es el usuario activo con el rol de gerente. Se eliminaron el rol de texto y la lista provisoria (D-80).
- **El rol Empleado** tampoco se da de baja ni se elimina (D-573); el registro lo reconoce por su id.
- **La baja de un rol** se lo quita de verdad a los usuarios (`revocar_rol`).
- **El historial del producto** pide el permiso de ver el inventario (D-577).
- **Las pruebas de todos los módulos** crean sus usuarios con roles reales (D-578), con los ayudantes `crear_usuario` y `rol_sin_permiso` (D-579).

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-559 | Plan del módulo (10 pasos; los pasos 1 y 2, juntos). |
| D-560 | Los datos con los nombres del modelo relacional; la contraseña cifrada en 128 caracteres. |
| D-561 | El estado; la baja pone Inactivo y la base lo controla. |
| D-562 | Las reglas de los datos, como en clientes. |
| D-563 | DNI y correo únicos; el correo distingue mayúsculas. |
| D-564 | La contraseña: reglas de CU-47 y controles de Django. |
| D-565 | Los roles del usuario y `modificar_roles`. |
| D-566 | Las operaciones. |
| D-567 | Bloquear y releer el usuario. |
| D-568 | El gerente inicial, uno solo. |
| D-569 | `revocar_rol` real. |
| D-570 | El tema, claro por defecto; el modo para daltónicos, más adelante. |
| D-571 | Los mensajes. |
| D-572 | Cómo se prueba. |
| D-573 | El rol Empleado no se da de baja ni se elimina (en roles). |
| D-574 | `tiene_permiso` desde la base. |
| D-575 | `es_gerente`. |
| D-576 | Se elimina lo provisorio; el menú y el correo usan al gerente real. |
| D-577 | El historial del producto pide el permiso de ver el inventario. |
| D-578 | La reescritura de las pruebas de los otros módulos. |
| D-579 | Los ayudantes de las pruebas. |
| D-580 | Un usuario sin roles no tiene permisos. |
| D-581 | La solicitud que un rechazo simultáneo borró. |

**Además, el autor decidió:** el cifrado rápido de las contraseñas solo en la configuración de las pruebas; el filtro de plantilla `es_gerente`; mostrar en el menú los roles del usuario separados por coma; el mutante E01 como sobreviviente explicado (equivalente).

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 1624 fallan (1534 por los usuarios de las pruebas, que todavía no se podían crear), 819 pasan. | [Pruebas_FRoja_Usuarios_1.md](../pruebas/Pruebas_FRoja_Usuarios_1.md) |
| Implementación | Verificada en una copia. Se corrigieron dos errores de la reescritura de las pruebas de ventas y la forma de mostrar el usuario ("Nombre Apellido"). | — |
| Base real | Migración 0003, carga de los datos del gerente dados por el autor, migración 0004. | — |
| Fase verde | **2475 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Usuarios_1.md](../pruebas/Pruebas_FVerde_Usuarios_1.md) |
| Mutación | **53 de 57.** 1 equivalente, 2 huecos y un problema real: confirmar o rechazar una solicitud que otro rechazo acababa de borrar terminaba en un error del sistema. | [Pruebas_Mutacion_Usuarios_1.md](../pruebas/Pruebas_Mutacion_Usuarios_1.md) |
| Cierre | D-581 y CP-1135, nuevos; CP-1103 y CP-1132, ampliados; la corrección del modelo. | [Pruebas_Mutacion_Usuarios_2.md](../pruebas/Pruebas_Mutacion_Usuarios_2.md) |
| Fase verde | **2477 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Usuarios_2.md](../pruebas/Pruebas_FVerde_Usuarios_2.md) |
| Mutación | **58 de 59**; el que sobrevive, equivalente. | [Pruebas_Mutacion_Usuarios_2.md](../pruebas/Pruebas_Mutacion_Usuarios_2.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/usuarios/models.py` | El usuario sobre la base mínima de Django (`AbstractBaseUser`), con los datos, las reglas, el estado, la contraseña en `contrasena_usuario`, los roles, el tema y las operaciones. |
| `apps/usuarios/managers.py` | `create_superuser`: el gerente inicial, uno solo. |
| `apps/usuarios/servicios.py` | `tiene_permiso` y `es_gerente` desde la base; `revocar_rol` real; sin la lista provisoria. |
| `apps/usuarios/templatetags/permisos.py` | El filtro `es_gerente`. |
| `apps/usuarios/migrations/0003_datos_del_modelo_relacional.py` y `0004_reglas_de_los_datos.py` | Los datos con sus nombres nuevos, el estado, la baja y los roles (el rol de texto pasa a los roles reales); después, las reglas y la coherencia entre el estado y la baja. |
| `apps/roles/models.py` | `es_empleado`; el Empleado no se da de baja ni se elimina. |
| `templates/partials/sidebar.html` y `notificaciones.html` | El grupo Administración y la pestaña Gestión, con `es_gerente`; el nombre y los roles del usuario. |
| Ventas (`views/ventas.py` y tres plantillas) | El nombre del cajero. |
| `apps/clientes/tasks.py` | El correo al usuario gerente. |
| `apps/inventario/views/historial.py` | El permiso de ver el inventario. |
| `config/settings/pruebas.py` | El cifrado rápido de las contraseñas en las pruebas. |
| Pruebas | **Nuevos:** `apps/usuarios/tests/` (`ayudantes.py`, `conftest.py`, `test_models.py`, `test_menu.py`; `test_servicios.py`, reescrito). **Reescritas:** la creación de usuarios en unos 40 archivos de los otros módulos (D-578). |

**Base de datos:** las dos migraciones se aplicaron en la base real con la autorización del autor, después de respaldarla (`respaldos/gamagestion_antes_usuarios_20261110.dump`). El usuario gerente quedó con los datos que dio el autor, activo, con el rol de gerente y su contraseña de siempre.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: iniciar sesión con su usuario; el menú muestra su nombre, "Gerente" y el grupo Administración; las pantallas de inventario, descuentos, ventas y clientes siguen funcionando. |

## 6. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/clientes/respaldo_usuarios1`.
- **Las pantallas de usuarios todavía no existen:** registrarse, confirmar, modificar, dar de baja y la cuenta propia son los pasos siguientes; el inicio de sesión todavía muestra el mismo mensaje para una cuenta pendiente o dada de baja (paso 3, CU-49).
- **Qué pasa cuando inicia sesión un usuario sin roles** lo define el autor en el paso del inicio de sesión.
- **El modo para daltónicos** queda pendiente (RNF-13).
- **Cambios para el TF:** en la sección 5 del documento de pruebas y en `Cambios_pendientes_documentacion.md`.
- **Siguiente:** el paso 3, el inicio y el cierre de sesión (CU-49, CU-50).
