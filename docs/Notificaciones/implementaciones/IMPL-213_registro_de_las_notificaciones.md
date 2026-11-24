# IMPL-213: el registro de las notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones (el registro) |
| **Tipo de cambio** | Paso 4 del plan del módulo: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (23/11/2026): las respuestas 1134 a 1141 y 1143; el documento y las notas de D-1266 (1142); las pruebas nuevas y los cambios en las de otros módulos (1144); la implementación y sus nombres (1145); las decisiones sobre los sobrevivientes de la mutación y sus cambios (1146 a 1148). |
| **Decisiones** | D-1262 a D-1269 ([PRUEBAS_notificaciones_registro.md](../pruebas/PRUEBAS_notificaciones_registro.md)) |
| **Pruebas** | CP-2228 a CP-2238 (`apps/notificaciones/tests/test_registro.py`) |

---

## 1. Qué se resolvió

- **Las notificaciones se crean de verdad.** El módulo escucha el anuncio de cada operación y, cuando la operación quedó guardada, crea su notificación y una copia para cada destinatario de la tabla (D-1255), sin leer.
- **El mensaje:** &quot;Operación: detalle (Nombre Apellido).&quot;.
  - Lo que hace el sistema va sin el nombre.
  - Las fallas empiezan con &quot;No se pudo completar: &quot;.
  - No se incluye el error técnico, y no se repite el punto si el detalle ya lo tiene.
- **Los resguardos:**
  - una operación que se deshace no deja notificación, y mientras su transacción no se confirma no hay ninguna;
  - si crear la notificación falla, la operación queda hecha y la falla va al registro del servidor;
  - una operación fuera de la tabla deja solo un aviso en ese registro.
- **El fin de `solo_gerente`:** ningún anuncio lo lleva, y a quién le llega cada notificación lo decide solo la tabla. Las decisiones que lo nombraban (D-463, D-590, D-600, D-1025) remiten a D-1266.
- **El punto al instante:** el botón &quot;Notificaciones&quot; vuelve a consultar el punto apenas termina cualquier otro pedido de la página. La notificación de una operación del propio usuario se ve enseguida.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/notificaciones/receptores.py` | Nuevo: `al_anunciar` (el receptor de la señal, que espera la confirmación de la transacción), `notificar`, `mensaje`, `nombre_de` y `registro`. |
| `apps/notificaciones/apps.py` | Carga el receptor al arrancar. |
| `templates/partials/notificaciones.html` | El botón consulta el punto también después de cada pedido de la página (`htmx:afterRequest`), salvo los suyos. |
| Anuncios de otros módulos | `solo_gerente` quitado de `apps/auditoria/tasks.py`, `apps/clientes/tasks.py` (y `anunciar` ya no recibe datos extra), `apps/informes/tasks.py`, `apps/pedidos/views/rechazo.py`, `apps/proveedores/tasks.py`, `apps/usuarios/forms.py`, `apps/usuarios/tasks.py`, `apps/usuarios/views/google.py`, `apps/usuarios/views/registro.py` y `apps/usuarios/views/sesion.py`. |
| Pruebas | Nuevo: `apps/notificaciones/tests/test_registro.py`. En 13 archivos de pruebas de auditoría, clientes, informes, pedidos, proveedores, usuarios y ventas se dejó de verificar `solo_gerente`. |
| Documentos | Nuevo: [PRUEBAS_notificaciones_registro.md](../pruebas/PRUEBAS_notificaciones_registro.md), con D-1262 a D-1269 y CP-2228 a CP-2238. Notas de D-1266 en `docs/Clientes/pruebas/PRUEBAS_clientes_modelos.md` (D-463), `docs/Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md` (D-590, D-600) y `docs/Pedidos/pruebas/PRUEBAS_pedidos_pantallas.md` (D-1025). |

## 3. Registros

- [Pruebas_FRoja_Notificaciones_4.md](../pruebas/Pruebas_FRoja_Notificaciones_4.md): 18 fallan y 474 pasan.
- [Pruebas_FVerde_Notificaciones_4.md](../pruebas/Pruebas_FVerde_Notificaciones_4.md): suite completa, 4154 pasan, ninguna falla y ninguna omitida.
- [Pruebas_Mutacion_Notificaciones_4.md](../pruebas/Pruebas_Mutacion_Notificaciones_4.md): 14 de 18 en la primera corrida; con las decisiones 1146 a 1148 y un mutante corregido, 18 de 18.

## 4. Pendiente

- **Paso 5:** los casos de uso que dicen que &quot;notifican&quot; algo que hoy no se anuncia.
- **En el servidor (paso 9):** el receptor se carga solo al reiniciar el servicio web y el de las tareas (Celery), que también anuncian operaciones.
