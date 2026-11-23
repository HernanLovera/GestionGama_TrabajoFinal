# IMPL-200: los logs de usuarios y de roles

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría (paso 2d): las instancias de los logs de usuarios y de roles |
| **Tipo de cambio** | Paso 2d del plan del módulo: decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (22/11/2026): las respuestas 953 a 961; el documento y la fila de los cambios pendientes (962); las pruebas y sus nombres (963); la implementación y sus nombres, con el nombre "fotos" (964, 965); el control agregado tras la mutación (966, 967). |
| **Decisiones** | D-1159 a D-1166 ([PRUEBAS_auditoria_usuarios_roles.md](../pruebas/PRUEBAS_auditoria_usuarios_roles.md)) |
| **Pruebas** | CP-2098 a CP-2110 y CP-2114 (`apps/usuarios/tests/test_auditoria.py`); CP-2111 a CP-2113 (`apps/roles/tests/test_auditoria.py`) |

---

## 1. Qué se resolvió

- **El registro de una cuenta** deja dos logs, del sistema: &quot;Solicitud de registro&quot;, al enviar el formulario (el registro sin confirmar, con la contraseña protegida), y &quot;Confirmación de correo&quot;, al abrir el enlace (el registro confirmado y la cuenta pendiente creada, juntos). El registro con Google deja solo la solicitud, que ya crea la cuenta pendiente.
- **Cada registro que vence** deja su log, en los tres lugares donde vence: la tarea de cada hora y el envío de un registro nuevo (ahora de a uno), el enlace abierto fuera de plazo y el registro con Google con el mismo correo. Si el log de un vencimiento de la tarea falla, ese registro queda como estaba y se sigue con los demás.
- **Si el log falla en el registro**, no queda nada: la solicitud muestra &quot;Hubo un problema y su solicitud de registro no pudo procesarse. Intente nuevamente.&quot; (con el formulario o con Google), y la confirmación, &quot;No se pudo confirmar el correo. Intente nuevamente.&quot;. Si lo que falla es el correo de la solicitud, sigue el mensaje de siempre.
- **Las operaciones de los usuarios** guardan el usuario con sus roles como renglones, sin el último inicio de sesión ni el tema. El rechazo de un registro, que borra la cuenta, guarda solo la cuenta como estaba antes.
- **Las operaciones de los roles** guardan el rol con sus permisos; la baja muestra a los usuarios que perdieron el rol, como afectados.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/usuarios/auditoria.py` | Nuevo: `FUERA_DEL_LOG`, `datos_del_usuario`, `del_usuario`, `del_registro` y `vencer_con_log`. |
| `apps/roles/auditoria.py` | Nuevo: `del_rol`, `fotos_de_la_baja` y `despues_de_la_baja`. |
| `apps/usuarios/models.py` | `Registro.confirmar` registra la confirmación o el vencimiento; `Registro.vencer`, de a uno con su log y el manejo de su falla; `Usuario.registrar_con_google` vence con su log el registro con el mismo correo; el registro del servidor `fallas`. |
| `apps/usuarios/views/registro.py` | La solicitud y su log antes del correo, con el mensaje de cada falla; la confirmación que falla, con su aviso. |
| `apps/usuarios/views/google.py` | La solicitud con Google y su log juntos, sin deshacer lo que otra operación dejó guardado ante un rechazo; la vinculación, con su antes y su después. |
| `apps/usuarios/views/usuarios.py`, `cuenta.py` | El antes y el después del alta, los roles, la baja, la reactivación y la modificación de Mi cuenta; el rechazo, solo el antes. |
| `apps/roles/views/roles.py` | El antes y el después del alta, la modificación y la baja, con sus usuarios afectados. |
| Pruebas | Nuevas: `apps/usuarios/tests/test_auditoria.py` (14 pruebas) y `apps/roles/tests/test_auditoria.py` (3). |
| Documentos | Nuevo: [PRUEBAS_auditoria_usuarios_roles.md](../pruebas/PRUEBAS_auditoria_usuarios_roles.md), con D-1159 a D-1166 y CP-2098 a CP-2114; en `Extras/Cambios_pendientes_documentacion3.md`, una fila más en la sección 1.13. |

## 3. Problemas al implementar

- **El usuario de la sesión.** La modificación desde Mi cuenta y la vinculación con Google fallaban: `request.user` llega envuelto en un objeto de Django y su tipo no es el modelo. Se lee el modelo con `usuario._meta.model`.
- **El rechazo dentro de la transacción.** La primera versión de la solicitud con Google deshacía, al rechazar, lo que otra operación había dejado guardado, y fallaba CP-1656, una prueba de usuarios anterior. Se corrigió con el mismo manejo de `ejecutar_operacion` (paso 2a): el rechazo sale de la transacción sin deshacerla.
- **Un texto de mutante que no coincidía.** R04 buscaba un texto que black había partido en dos líneas; se corrigió antes de correr la mutación.
- **Una barra invertida rota.** El script que escribe el registro de la mutación se armó con un heredoc, que partió un `\n`; se corrigió con el editor.

## 4. Registros

- [Pruebas_FRoja_Auditoria_5.md](../pruebas/Pruebas_FRoja_Auditoria_5.md): 16 fallan, como se esperaba.
- [Pruebas_FVerde_Auditoria_5.md](../pruebas/Pruebas_FVerde_Auditoria_5.md): suite completa, 4002 pasan, 0 fallan y 1 omitida (CP-281, pendiente para después del módulo). Con CP-2114, agregado por la mutación, pasan las 31 pruebas de auditoría de usuarios y roles y de Google.
- [Pruebas_Mutacion_Auditoria_5.md](../pruebas/Pruebas_Mutacion_Auditoria_5.md): 33 de 34 detectados y 1 equivalente.

## 5. Pendiente

- **Pasos 2e y 2f:** proveedores y pedidos; informes y auditoría. Al cerrar el paso 2, una prueba que controle que cada una de las 71 operaciones tenga su log verificado.
- **Paso 8:** las acciones del admin de todos los módulos, que hoy no dejan log (D-1166).
