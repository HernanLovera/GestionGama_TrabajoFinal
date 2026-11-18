# IMPL-119: confirmar o rechazar un registro

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios |
| **Tipo de cambio** | Paso 6 del plan del módulo: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto: los botones de ícono, el nombre "Rechazar registro", las ventanas con los datos del solicitante, los mensajes, los textos de los correos (el asunto del rechazo, corregido), enviar el correo en el momento y avisar si falla, las decisiones y los casos, los nombres `*_solicitud` (después de que la fase roja mostró que `confirmar_registro` ya existía), las funciones `solicitud_a_gestionar` y `enviar_correo_al_solicitante`, las vistas, el estilo verde del botón, el bloque de mensajes de la pantalla, la implementación y el registro de C05 y R04 como no cubiertos |
| **Decisiones** | D-643 a D-649 (en [PRUEBAS_usuarios_pantallas.md](../pruebas/PRUEBAS_usuarios_pantallas.md)) |
| **Pruebas** | CP-1233 a CP-1241, nuevos |
| **Documentación** | CU-42, CO-48, CO-49, RF-18, RF-19 |

---

## 1. Qué se resolvió

- **Los usuarios pendientes** tienen en Acciones dos botones de ícono: "Confirmar registro" (tilde verde) y "Rechazar registro" (cruz roja). Los activos e inactivos no los tienen.
- **Cada botón abre la confirmación** con la pregunta ("¿Está seguro de que quiere confirmar el registro de María Gómez (35.987.654)?" o "…rechazar… Sus datos se descartarán.") y los datos del solicitante para revisarlos: nombre, apellido, DNI, teléfono, dirección y correo.
- **Confirmar** activa la cuenta con el rol Empleado, le envía al solicitante el correo "Tu cuenta en Gama está activa" (con la dirección del inicio de sesión), muestra "Usuario "María Gómez" dado de alta con éxito." y anuncia "Alta de usuario".
- **Rechazar** borra la cuenta (su DNI y su correo se pueden volver a usar), le envía el correo "Rechazo de solicitud en Gama", muestra "Registro de "María Gómez" rechazado." y anuncia "Rechazo de registro".
- **Los correos** salen en el momento; si fallan, la operación queda hecha y la pantalla avisa "No se pudo enviar el correo al usuario: debe ser notificado por otro medio."
- **Los que no se pueden**: un usuario que no está pendiente, uno que no existe y quien no es el gerente reciben la ventana de aviso, en los dos pasos.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-643 | Alcance y los botones (cambia el nombre "Cancelar registro" de D-611). |
| D-644 | La confirmación, con los datos del solicitante. |
| D-645 | Aceptar al confirmar. |
| D-646 | Aceptar al rechazar. |
| D-647 | Los correos al solicitante. |
| D-648 | Los registros que no se pueden confirmar ni rechazar. |
| D-649 | Nombres y cómo se prueba. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 9 fallan, ninguna pasa (después de corregir los nombres de las direcciones). | [Pruebas_FRoja_Usuarios_5.md](../pruebas/Pruebas_FRoja_Usuarios_5.md) |
| Fase verde 7 | **2627 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** | [Pruebas_FVerde_Usuarios_7.md](../pruebas/Pruebas_FVerde_Usuarios_7.md) |
| Mutación 9 | **27 de 29; C05 y R04 no cubiertos por decisión del autor.** | [Pruebas_Mutacion_Usuarios_9.md](../pruebas/Pruebas_Mutacion_Usuarios_9.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/usuarios/views/usuarios.py` | `solicitud_a_gestionar`, `enviar_correo_al_solicitante`, `confirmar_solicitud`, `aplicar_confirmar_solicitud`, `rechazar_solicitud` y `aplicar_rechazar_solicitud`. |
| `apps/usuarios/urls.py` | Las cuatro direcciones `usuarios/<id>/solicitud/…`. |
| `usuarios/usuarios.html` | Los mensajes de las operaciones, arriba de la lista (como en roles). |
| `usuarios/partials/_tabla_usuarios.html` | Los botones de los usuarios pendientes. |
| `static/css/usuarios.css` | El estilo verde del botón de confirmar (`.btn-icono.confirmar`). |

Las ventanas usan la confirmación común con su lista opcional (IMPL-117): sin plantillas nuevas. Sin cambios en la base de datos.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: los botones y sus colores; las ventanas con los datos; los mensajes; la llegada de los dos correos (y el enlace del de la cuenta activa); que el usuario confirmado pueda iniciar sesión. |

## 6. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/clientes/respaldo_usuarios6`.
- **C05 y R04 quedan sin prueba**, como B02 y V15 de roles, hasta que se decida hacer las de dos conexiones al mismo tiempo.
- **Cambios para el TF:** CU-42 (los botones, la confirmación con los datos, los mensajes, los correos y que rechazar borra la cuenta), en la sección 5 del documento de pruebas y en `Cambios_pendientes_documentacion.md`.
