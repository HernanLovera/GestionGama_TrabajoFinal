# IMPL-116: la modificación de un rol

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de roles |
| **Tipo de cambio** | Paso 4 del plan del módulo: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto: que la modificación también cambie los permisos (al menos uno), la misma ventana del alta con el título "Modificar rol" y los datos cargados, las decisiones y los casos, el caso agregado CP-1217 (quitar un permiso corta una operación en curso), repetir los controles del principio si el modelo informa un error (sin prueba de concurrencia por ahora), el nombre `aviso_rol`, las funciones `ventana_del_rol`, `rol_a_modificar` y `formulario_de_la_modificacion`, la implementación, el paso agregado por la mutación y la línea simplificada de los permisos marcados |
| **Decisiones** | D-622 (en [PRUEBAS_roles_modelos.md](../pruebas/PRUEBAS_roles_modelos.md)) y D-623 a D-629 (en [PRUEBAS_roles_pantallas.md](../pruebas/PRUEBAS_roles_pantallas.md)) |
| **Pruebas** | CP-1204 a CP-1217, nuevos; CP-1046 a CP-1050, CP-1056, CP-1066, CP-1124 y CP-1097 pasan ahora los permisos |
| **Documentación** | CU-71, CO-77, CO-78, RF-21 |

---

## 1. Qué se resolvió

- **La modificación también cambia los permisos**: `Rol.modificar(nombre_rol, descripcion, permisos)` deja el rol con exactamente los permisos recibidos, al menos uno ("El rol debe tener al menos un permiso.", junto con los demás errores). Como los permisos se leen de la base en cada pedido, el cambio se aplica en el momento a todos los usuarios con el rol. El admin conserva los permisos que el rol ya tiene.
- **El botón "Modificar rol"** abre la misma ventana del alta, con el título "Modificar rol", los datos actuales y los permisos del rol marcados.
- **Aceptar controla los datos** (su propio nombre no cuenta como repetido) y pide la confirmación con el nombre actual. **Aceptar en la confirmación** modifica, recarga la pantalla con "Rol "Vendedor" modificado con éxito." y anuncia "Modificación de rol". Si el modelo informa un error (otro tomó el nombre o el rol se dio de baja mientras tanto), se repiten los controles del principio y se informa lo que corresponda. Una falla inesperada: "No se pudo modificar el rol."
- **Los roles que no se modifican** (el de gerente, uno dado de baja, uno que no existe) y **solo el gerente**: la ventana de aviso, en cualquier paso.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-622 | La modificación también cambia los permisos. |
| D-623 | Alcance del paso 4. |
| D-624 | La ventana. |
| D-625 | Aceptar controla los datos y pide la confirmación. |
| D-626 | Aceptar en la confirmación modifica, recarga y anuncia; la falla inesperada. |
| D-627 | Los roles que no se modifican. |
| D-628 | Solo el gerente. |
| D-629 | Nombres y cómo se prueba. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 26 fallan. | [Pruebas_FRoja_Roles_3.md](../pruebas/Pruebas_FRoja_Roles_3.md) |
| Fase verde 4 | **2600 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** | [Pruebas_FVerde_Roles_4.md](../pruebas/Pruebas_FVerde_Roles_4.md) |
| Mutación 5 | 20 de 23. | [Pruebas_Mutacion_Roles_5.md](../pruebas/Pruebas_Mutacion_Roles_5.md) |
| Mutación 6 | **21 de 22 aplicables; V15 no cubierto por decisión del autor.** | [Pruebas_Mutacion_Roles_6.md](../pruebas/Pruebas_Mutacion_Roles_6.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/roles/models.py` | `modificar` recibe los permisos, controla que haya al menos uno y los guarda junto con lo demás. |
| `apps/roles/admin.py` | La modificación desde el admin conserva los permisos del rol. |
| `apps/roles/views/roles.py` | `ventana_del_rol` (la ventana común del alta y la modificación), `rol_a_modificar`, `formulario_de_la_modificacion`, `editar_rol`, `confirmar_editar_rol`, `volver_editar_rol` y `aplicar_editar_rol`. |
| `apps/roles/urls.py` | Las cuatro direcciones de la modificación. |
| `roles/partials/_modal_rol.html` | El título y la dirección de Aceptar vienen de la vista. |
| `roles/partials/_tabla_roles.html` | "Modificar rol" abre la ventana. |

Sin cambios en la base de datos.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: la ventana con los datos y los permisos marcados; los errores; la confirmación y su Cancelar; el mensaje con el nombre nuevo; que a un empleado le desaparezca lo que se le quitó. |

## 6. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/clientes/respaldo_roles4` (y `respaldo_roles4b`, antes de simplificar la línea de los permisos marcados).
- **V15 queda sin prueba** hasta que se decida hacer la de dos conexiones al mismo tiempo.
- **Cambios para el TF:** RF-21 y CU-71/CO-78 (la modificación incluye los permisos), en `Cambios_pendientes_documentacion.md`.
