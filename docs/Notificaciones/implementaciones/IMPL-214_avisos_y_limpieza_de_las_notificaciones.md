# IMPL-214: los avisos de los casos de uso y la limpieza de las notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones (los avisos de los casos de uso y las notificaciones viejas) |
| **Tipo de cambio** | Pasos 5 y 6 del plan del módulo, hechos juntos a pedido del autor: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (23/11/2026): las respuestas 1149 a 1157; el documento, la sección 1.14 y la nota de D-1242 (1158); las pruebas y sus nombres (1159); la implementación (1160); la programación de la tarea en `base.py`, hecha por el autor (1161). |
| **Decisiones** | D-1270 a D-1275 ([PRUEBAS_notificaciones_avisos_y_limpieza.md](../pruebas/PRUEBAS_notificaciones_avisos_y_limpieza.md)) |
| **Pruebas** | CP-2239 a CP-2243 |

---

## 1. Qué se resolvió

- **Los casos de uso que &quot;notifican&quot;.** Se revisaron los 71 del TF que mencionan una notificación. Casi todos ya tenían su anuncio. Cambian dos:
  - los correos no enviados de una consulta llevan a quien la hizo, y le llegan a él y al gerente;
  - el correo no enviado de una cancelación automática le llega a todos.

  Lo que el TF dice que se notifica y no se notifica (el historial de descuentos, el correo no enviado en la baja y la reactivación, las sesiones, el envío de promociones, etc.) quedó anotado en la sección 1.14 de los cambios pendientes.
- **Las notificaciones viejas.** Una tarea diaria, a las 00:15, borra las notificaciones de 30 días o más, leídas o no, con todas sus copias. No deja log ni notificación.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/notificaciones/tasks.py` | Nuevo: `borrar_notificaciones_viejas`. |
| `apps/notificaciones/destinatarios.py` | &quot;Correo no enviado&quot;: todos; &quot;Correos de consulta no enviados&quot;: quien la hizo y el gerente. |
| `apps/proveedores/tasks.py` | El aviso de los correos no enviados lleva a quien hizo la consulta. |
| `config/settings/base.py` | La tarea programada todos los días a las 00:15 (cambio hecho por el autor). |
| Pruebas | Nuevo: `apps/notificaciones/tests/test_limpieza.py`. En `test_destinatarios.py`, las dos reglas y dos pruebas; en `apps/proveedores/tests/test_vistas_consulta_manual.py`, CP-1616 (el aviso con el usuario). |
| Documentos | Nuevo: [PRUEBAS_notificaciones_avisos_y_limpieza.md](../pruebas/PRUEBAS_notificaciones_avisos_y_limpieza.md), con D-1270 a D-1275 y CP-2239 a CP-2243. Nota en D-1242 (un mes son 30 días). En `Extras/Cambios_pendientes_documentacion3.md`, ocho filas de casos de uso en la sección 1.14 y la de RNF-10 con los 30 días. |

## 3. Registros

- [Pruebas_FRoja_Notificaciones_5.md](../pruebas/Pruebas_FRoja_Notificaciones_5.md): la prueba de la limpieza no carga; 4 fallan.
- [Pruebas_FVerde_Notificaciones_5.md](../pruebas/Pruebas_FVerde_Notificaciones_5.md): suite completa, 4159 pasan, ninguna falla y ninguna omitida.
- [Pruebas_Mutacion_Notificaciones_5.md](../pruebas/Pruebas_Mutacion_Notificaciones_5.md): 9 de 9 detectados.

## 4. Pendiente

- **Paso 7:** el admin de las notificaciones (que tampoco permita borrarlas a mano, D-1242).
- **En el servidor (paso 9):** reiniciar el proceso de las tareas programadas (Celery beat) para que tome la tarea nueva.
