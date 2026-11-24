# IMPL-215: el admin de las notificaciones y el recorrido de CU-118

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones (el admin y el recorrido) |
| **Tipo de cambio** | Pasos 7 y 8 del plan del módulo, hechos juntos a pedido del autor: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (23/11/2026): las respuestas 1162 a 1166; el documento y la fila del recorrido (1167); las pruebas y sus nombres (1168); la implementación y sus nombres (1169); las decisiones sobre los sobrevivientes de la mutación y el cambio de la prueba (1170 a 1173). |
| **Decisiones** | D-1276 a D-1278 ([PRUEBAS_notificaciones_admin_y_recorridos.md](../pruebas/PRUEBAS_notificaciones_admin_y_recorridos.md)) |
| **Pruebas** | CP-2244 (`apps/notificaciones/tests/test_admin.py`) y CP-2245 (`apps/notificaciones/tests/test_recorridos.py`) |

---

## 1. Qué se resolvió

- **El admin de las notificaciones, solo para ver.**
  - **La lista:** las notificaciones de la más reciente a la más antigua, con su número, fecha y hora, operación, quién la causó y si salió bien.
  - **Filtros y búsqueda:** se filtra por si salió bien y por la operación, y se busca en el mensaje.
  - **El detalle:** cada notificación muestra sus copias (usuario, canal y leída).
  - **Sin cambios:** nada se agrega, modifica ni borra. Usa la regla de solo consulta del admin de auditoría, y las copias no tienen una lista propia.
- **El recorrido de CU-118:**
  1. el punto con las notificaciones sin leer;
  2. la lista con sus filtros;
  3. abrir una notificación, que pasa a leída y hace bajar el punto;
  4. la pestaña &quot;Gestión&quot; del gerente.

  Se sumó a `Extras/Casos_recorrido_por_CU.md`. CU-116 y CU-117 no llevan recorrido.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/notificaciones/admin.py` | Nuevo: `NotificacionAdmin` y `UsuarioNotificacionInline`, con `SoloConsulta` de `apps.auditoria.admin`. |
| Pruebas | Nuevos: `apps/notificaciones/tests/test_admin.py` y `test_recorridos.py`. |
| Documentos | Nuevo: [PRUEBAS_notificaciones_admin_y_recorridos.md](../pruebas/PRUEBAS_notificaciones_admin_y_recorridos.md), con D-1276 a D-1278, CP-2244 y CP-2245. En `Extras/Casos_recorrido_por_CU.md`, CP-2245. |

## 3. Registros

- [Pruebas_FRoja_Notificaciones_6.md](../pruebas/Pruebas_FRoja_Notificaciones_6.md): falla CP-2244 (no había admin); CP-2245 pasa (el panel ya existía).
- [Pruebas_FVerde_Notificaciones_6.md](../pruebas/Pruebas_FVerde_Notificaciones_6.md): suite completa, 4161 pasan, ninguna falla y ninguna omitida.
- [Pruebas_Mutacion_Notificaciones_6.md](../pruebas/Pruebas_Mutacion_Notificaciones_6.md): 6 de 10 en la primera corrida; con la prueba reforzada, todos los detectables, y uno equivalente (A02).

## 4. Pendiente

- **Paso 9:** el despliegue del módulo en el servidor.
