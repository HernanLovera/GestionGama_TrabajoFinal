# IMPL-135: La ventana del rol y la revisión de los modelos de roles y usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulos** | Roles y usuarios |
| **Tipo de cambio** | Corrección visual encontrada por el autor al recorrer las pantallas, sin pruebas nuevas (decisión del autor: es solo visual), y decisiones de documentación tras revisar los modelos contra el modelo relacional |
| **Aprobado por** | Autor del proyecto: quitar el encabezado de la tabla de permisos, agrandar los títulos "Permisos" y "Roles seleccionados" a 0.75rem, anotar en los cambios pendientes el nombre del rol y el correo del usuario, y documentar los valores por defecto y las columnas de Django sin agregarlas al modelo relacional |
| **Decisiones** | D-706 (roles), D-707 (usuarios) |
| **Pruebas** | Ninguna nueva ni modificada |

---

## 1. Qué se resolvió

- **La ventana del alta y la modificación de un rol:** la tabla de los permisos tenía una fila de encabezado ("Descripción") que no aportaba nada: cada módulo ya tiene su fila de título. Se quitó. El título "Permisos" era muy chico: pasó de 0.65rem a 0.75rem, el tamaño de las etiquetas de los formularios; como comparte la clase con "Roles seleccionados" (la ventana de los roles de un usuario), los dos quedan iguales.
- **La revisión de los modelos de roles y usuarios contra el modelo relacional:** coinciden, o los cubre una decisión que ya estaba en los cambios pendientes (D-537, D-560, D-561, D-570, D-680, D-690). Se agregaron a los cambios pendientes dos decisiones que no estaban: el nombre del rol, único entre los activos y sin distinguir mayúsculas (D-542), y el correo del usuario, único (D-563). Lo que no estaba en ninguna decisión se documentó: los valores por defecto (D-706 y D-707) y las columnas que agrega Django al usuario (`last_login`, `is_superuser`, `is_staff`, `groups` y `user_permissions`, en D-707), que no se agregan al modelo relacional.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/roles/templates/roles/partials/_modal_rol.html` | Sin el encabezado de la tabla de los permisos. |
| `static/css/usuarios.css` | `.rol-permisos-titulo` de 0.65rem a 0.75rem. |
| `docs/Roles/pruebas/PRUEBAS_roles_modelos.md` | D-706 y dos cambios en el modelo relacional (D-542, D-706). |
| `docs/Usuarios/pruebas/PRUEBAS_usuarios_modelos.md` | D-707 y dos cambios en el modelo relacional (D-563, D-707). |
| `Cambios_pendientes_documentacion.md` | Los cuatro cambios en el modelo relacional. |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Pruebas de roles y usuarios, en una copia | 387 pasan; 2 fallan (CP-1148 y CP-1149, el botón Pedidos, esperado). |
| Pruebas de roles, en el proyecto | 119 pasan. |
| Verificación manual | A cargo del autor: recargar con Ctrl+F5 y abrir el alta y la modificación de un rol, y los roles de un usuario. |

## 4. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/respaldo_d706_d707`.
