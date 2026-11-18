# IMPL-114: la pantalla de usuarios y la de roles

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios (y el paso 2 del módulo de roles) |
| **Tipo de cambio** | Paso 5 del plan de usuarios y paso 2 del plan de roles, juntos: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (10/11/2026): la captura de la pantalla, las decisiones y los casos de las dos pantallas, la revisión del borrador de roles, los botones sin funcionar en las dos pantallas y sus nombres, los textos nuevos, los archivos y las plantillas nuevas, la implementación y la corrección de las pruebas de las pestañas |
| **Decisiones** | D-603 a D-613 (en [PRUEBAS_usuarios_pantallas.md](../pruebas/PRUEBAS_usuarios_pantallas.md)); D-550 a D-558, revisadas (en [PRUEBAS_roles_pantallas.md](../../Roles/pruebas/PRUEBAS_roles_pantallas.md)) |
| **Pruebas** | CP-1176 a CP-1191 (usuarios); CP-1069 a CP-1082 y CP-1192 (roles), nuevos |
| **Documentación** | CU-51, CU-52, CU-53, CU-75; CO-64; RF-18, RF-21 |

---

## 1. Qué se resolvió

- **La pantalla de usuarios**, según la captura del autor, solo para el gerente: todos los usuarios (pendientes, activos y dados de baja), por apellido y nombre; la búsqueda por nombre o por DNI; el filtro por estado; 15 por página con el total; la fila que se despliega con la dirección y el correo; y la ventana con los roles del usuario (CU-53).
- **Los botones de cada usuario** según su estado: un activo, modificar y dar de baja (el gerente, solo modificar); un pendiente o inactivo, ninguno por ahora. Todavía no hacen nada: se implementan en los pasos 6 a 8.
- **La pantalla de roles**, solo para el gerente: los roles activos, por nombre, con la búsqueda; los botones (agregar, ver los permisos, ver los usuarios, modificar y dar de baja) todavía sin funcionar.
- **Las pestañas Usuarios y Roles**, y el botón "Usuarios" del menú, que lleva a la pantalla de usuarios y se marca activo en las dos.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-603 | Alcance: la pantalla de usuarios, con la de roles en el mismo paso. |
| D-604 | La pantalla, según la captura del autor. |
| D-605 | Todos los usuarios, por apellido y nombre; los datos y los estados (corrige CU-51 y CU-52). |
| D-606 | La búsqueda por nombre o por DNI, como en clientes. |
| D-607 | El filtro por estado. |
| D-608 | Paginación y total. |
| D-609 | Solo el gerente; el botón del menú. |
| D-610 | La ventana de los roles del usuario. |
| D-611 | Los botones según el estado, todavía sin funcionar. |
| D-612 | `FiltroUsuariosForm`. |
| D-613 | Nombres y cómo se prueba. |
| D-550 a D-558 | La pantalla de roles (borrador del 09/11/2026, revisado: sin lo provisorio y con los botones sin funcionar). |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 50 fallan, ninguna pasa. Se corrigió el ayudante que busca las filas y CP-1188. | [Pruebas_FRoja_Usuarios_4.md](../pruebas/Pruebas_FRoja_Usuarios_4.md) |
| Fase verde 6 | **2573 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** | [Pruebas_FVerde_Usuarios_6.md](../pruebas/Pruebas_FVerde_Usuarios_6.md) |
| Mutación 7 | 39 de 40. | [Pruebas_Mutacion_Usuarios_7.md](../pruebas/Pruebas_Mutacion_Usuarios_7.md) |
| Mutación 8 | **3 de 3: en total, 42 de 42.** | [Pruebas_Mutacion_Usuarios_8.md](../pruebas/Pruebas_Mutacion_Usuarios_8.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/usuarios/forms.py` | `FiltroUsuariosForm`. |
| `apps/usuarios/views/usuarios.py` (nuevo) | `usuarios` (la lista) y `roles_usuario` (la ventana). |
| `apps/usuarios/urls.py` y `views/__init__.py` | `/usuarios/` y `/usuarios/<id>/roles/`. |
| Plantillas de usuarios (nuevas) | `usuarios.html`, `partials/_tabla_usuarios.html`, `partials/_respuesta_filtrado.html` y `partials/_modal_roles_usuario.html`. |
| `apps/roles/` (nuevos) | `forms.py` (`FiltroRolesForm`), `urls.py`, `views/roles.py` y las plantillas `roles.html`, `partials/_tabla_roles.html` y `partials/_respuesta_filtrado.html`. |
| `config/urls.py` | `roles/`. |
| `templates/partials/sidebar.html` | El botón "Usuarios". |
| `static/css/usuarios.css` (nuevo) | Lo propio de las dos pantallas. |

Sin cambios en la base de datos.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: el aspecto de las dos pantallas; la búsqueda y el filtro mientras se escribe; la fila que se despliega; la ventana de los roles; las pestañas y el botón del menú. |

## 6. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/clientes/respaldo_usuarios5`.
- **Los botones sin funcionar** (usuarios: modificar y dar de baja; roles: agregar, ver los permisos, ver los usuarios, modificar y dar de baja) se implementan en sus pasos.
- **Cambios para el TF:** CU-51 y CU-52 (todos los usuarios y el filtro por estado), en la sección 5 del documento de pruebas y en `Cambios_pendientes_documentacion.md`.
