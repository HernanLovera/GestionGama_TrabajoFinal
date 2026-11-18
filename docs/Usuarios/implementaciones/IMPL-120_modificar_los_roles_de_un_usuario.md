# IMPL-120: modificar los roles de un usuario

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios |
| **Tipo de cambio** | Paso 7 del plan del módulo: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto: el cambio de la documentación (solo el propio usuario modifica su información; el gerente solo asigna o revoca roles), la imagen de la ventana, el botón "Modificar roles" sin el usuario gerente, la búsqueda en el servidor, la caja de los roles seleccionados, la confirmación con la lista de roles, las decisiones y los casos, el formulario `RolesUsuarioForm`, las funciones `usuario_a_modificar_roles` y `ventana_de_roles`, las vistas, las dos plantillas nuevas, el estilo de la caja, la implementación, el paso agregado por la mutación y el registro de B06 como no cubierto |
| **Decisiones** | D-650 a D-657 (en [PRUEBAS_usuarios_pantallas.md](../pruebas/PRUEBAS_usuarios_pantallas.md)) |
| **Pruebas** | CP-1242 a CP-1253, nuevos; CP-1191, con lo esperado corregido |
| **Documentación** | CU-46, CO-56 a CO-58, RF-18, RF-20; cambia CU-43 |

---

## 1. Qué se resolvió

- **Cambio de la documentación:** la información de una cuenta la modifica solo el propio usuario, desde "Mi cuenta" (paso 9). El gerente ya no modifica los datos de otros: su botón solo asigna o revoca roles.
- **El botón "Modificar roles"** (lápiz) lo tienen los usuarios activos que no son el usuario gerente.
- **La ventana** "Modificar roles de Pedro Ruiz": la barra "Buscar rol", la tabla con los roles que se pueden asignar (sin el de gerente ni los dados de baja) y sus casillas, y la caja "Roles seleccionados" con los nombres de los marcados ("Ningún rol seleccionado." si no hay).
- **La búsqueda y el marcar o desmarcar** piden al servidor la tabla y la caja; los seleccionados que la búsqueda deja fuera viajan ocultos, así que Aceptar los envía todos.
- **Aceptar** pide la confirmación, con la lista de los roles que va a tener (o "El usuario quedará sin roles."); Cancelar vuelve a la ventana. Al aceptar, se modifican los roles, se muestra "Roles de "Pedro Ruiz" modificados con éxito." y se anuncia "Modificación de roles".
- **Lo que no se puede:** el formulario rechaza un rol que no existe, el de gerente y uno dado de baja; el usuario gerente, uno que no está activo, uno que no existe y quien no es el gerente reciben la ventana de aviso.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-650 | El cambio de la documentación y el botón "Modificar roles". |
| D-651 | La ventana. |
| D-652 | La búsqueda y la caja de los seleccionados. |
| D-653 | El formulario. |
| D-654 | La confirmación. |
| D-655 | Aceptar en la confirmación. |
| D-656 | Los usuarios cuyos roles no se modifican y el acceso. |
| D-657 | Nombres y cómo se prueba. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 16 fallan. | [Pruebas_FRoja_Usuarios_6.md](../pruebas/Pruebas_FRoja_Usuarios_6.md) |
| Fase verde 8 | **2642 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** | [Pruebas_FVerde_Usuarios_8.md](../pruebas/Pruebas_FVerde_Usuarios_8.md) |
| Mutación 10 | 34 de 36. | [Pruebas_Mutacion_Usuarios_10.md](../pruebas/Pruebas_Mutacion_Usuarios_10.md) |
| Mutación 11 | **35 de 36; B06 no cubierto por decisión del autor.** | [Pruebas_Mutacion_Usuarios_11.md](../pruebas/Pruebas_Mutacion_Usuarios_11.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/usuarios/forms.py` | `RolesUsuarioForm` (la búsqueda y los roles). |
| `apps/usuarios/views/usuarios.py` | `usuario_a_modificar_roles`, `ventana_de_roles`, `editar_roles`, `buscar_roles`, `confirmar_roles`, `volver_roles` y `aplicar_roles`. |
| `apps/usuarios/urls.py` | Las cinco direcciones `usuarios/<id>/roles/…`. |
| `usuarios/partials/_tabla_usuarios.html` | El botón "Modificar roles", sin el usuario gerente. |
| `usuarios/partials/_modal_editar_roles.html` (nueva) | La ventana. |
| `usuarios/partials/_roles_seleccionables.html` (nueva) | La tabla, los ocultos, la caja y los errores (lo que se reemplaza al buscar o marcar). |
| `static/css/usuarios.css` | El estilo de la caja (`.roles-seleccionados`). |

Sin cambios en la base de datos.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: el aspecto de la ventana y de la caja; que la búsqueda filtre al escribir y que marcar o desmarcar actualice la caja sin perder lo elegido; la confirmación; que el usuario modificado vea en el momento lo que sus roles le permiten. |

## 6. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/clientes/respaldo_usuarios7`.
- **B06 queda sin prueba**, como los anteriores de dos conexiones al mismo tiempo.
- **Cambios para el TF:** CU-43, CO-50, CO-51 y CU-46, en la sección 5 del documento de pruebas y en `Cambios_pendientes_documentacion.md`.
- **El paso 9 ("Mi cuenta")** absorbe la modificación de los datos propios (CU-43): ahí se decide qué datos puede cambiar cada usuario.
