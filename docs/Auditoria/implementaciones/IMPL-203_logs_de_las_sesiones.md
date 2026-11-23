# IMPL-203: los logs de los inicios y cierres de sesión

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría (paso 3): los logs de las sesiones |
| **Tipo de cambio** | Paso 3 del plan del módulo: decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (23/11/2026): las respuestas 991 a 996; el documento y la fila de los cambios pendientes (997); las pruebas y sus nombres (998); la implementación y sus nombres (999). |
| **Decisiones** | D-1182 a D-1187 ([PRUEBAS_auditoria_sesiones.md](../pruebas/PRUEBAS_auditoria_sesiones.md)) |
| **Pruebas** | CP-2139 a CP-2145 (`apps/usuarios/tests/test_auditoria_sesiones.py`); CP-2138, con las cuatro operaciones de sesión en su tabla |

---

## 1. Qué se resolvió

- **El inicio de sesión** deja su log, con el método (&quot;Correo y contraseña&quot; o &quot;Google&quot;) y el dispositivo. El log se registra antes de iniciar la sesión: si falla, no hay sesión y la pantalla lo avisa.
- **El bloqueo por intentos fallidos** deja su log, del sistema, con el dispositivo, el correo que se intentó usar, los intentos y hasta qué hora dura. Si el log falla, el dispositivo se bloquea igual y la falla se anuncia.
- **El cierre de sesión** deja su log, sin instancias. Si el log falla, la sesión se cierra igual y la falla se anuncia.
- **La sesión vencida** deja su log, del sistema, con la persona, su última actividad y su vencimiento. Si el log falla, la sesión no se borra (vencida, no sirve para entrar), la falla se anuncia y la corrida siguiente la registra.
- **Pendiente para el paso 4:** el filtro por usuario de la pantalla de logs, con la opción &quot;Sistema&quot; (D-1183).

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/usuarios/auditoria.py` | `registrar_inicio`, `registrar_bloqueo`, `registrar_cierre` y `registrar_vencida`. |
| `apps/usuarios/views/sesion.py` | El log del inicio con contraseña, antes de `login()`, y el del cierre, después de `logout()`; el registro del servidor `fallas`. |
| `apps/usuarios/views/google.py` | El log del inicio con Google, antes de `login()`. |
| `apps/usuarios/forms.py` | El log del bloqueo en `LoginForm`; el registro del servidor `fallas`. |
| `apps/usuarios/tasks.py` | El log de cada sesión vencida; la que falla no se borra. |
| Pruebas | Nueva: `apps/usuarios/tests/test_auditoria_sesiones.py` (7 pruebas). La tabla de CP-2138, con las cuatro operaciones de sesión. |
| Documentos | Nuevo: [PRUEBAS_auditoria_sesiones.md](../pruebas/PRUEBAS_auditoria_sesiones.md), con D-1182 a D-1187 y CP-2139 a CP-2145. En `Extras/Cambios_pendientes_documentacion3.md`, una fila más en la sección 1.13. |

## 3. Problemas al implementar

- **Una línea demasiado larga** en un docstring, marcada por ruff; se acortó.

## 4. Registros

- [Pruebas_FRoja_Auditoria_8.md](../pruebas/Pruebas_FRoja_Auditoria_8.md): 8 fallan, como se esperaba.
- [Pruebas_FVerde_Auditoria_8.md](../pruebas/Pruebas_FVerde_Auditoria_8.md): suite completa, 4036 pasan, 1 falla esperada (CP-2138, por el reporte de auditoría) y 1 omitida (CP-281, pendiente para después del módulo).
- [Pruebas_Mutacion_Auditoria_8.md](../pruebas/Pruebas_Mutacion_Auditoria_8.md): 14 de 14 detectados.

## 5. Pendiente

- **Paso 4:** la pantalla de logs (CU-63 a CU-67), con la opción &quot;Sistema&quot; en el filtro por usuario.
- **Paso 6:** el reporte de auditoría y su log, con su caso en la tabla de CP-2138, y la mutación de CP-2138.
- **Paso 8:** las acciones del admin de todos los módulos (D-1166).
