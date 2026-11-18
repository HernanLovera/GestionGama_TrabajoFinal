# IMPL-113: el registro de una cuenta

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios |
| **Tipo de cambio** | Paso 4 del plan del módulo: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (10/11/2026): el diseño de la pantalla, las decisiones y los casos, los nombres de los campos y el texto del botón del ojo, las direcciones de los pasos, separar los controles en `validar_registro` (opción A), la plantilla de la ventana y la hoja de estilos, la implementación (con el nombre `PLANTILLA_REGISTRO`), el paso agregado por la mutación y el mutante equivalente |
| **Decisiones** | D-594 a D-602 (en [PRUEBAS_usuarios_pantallas.md](../pruebas/PRUEBAS_usuarios_pantallas.md)) |
| **Pruebas** | CP-1163 a CP-1175, nuevos |
| **Documentación** | CU-47, RF-18, RF-19, CO-59, CO-60, DSS de CU-47 |

---

## 1. Qué se resolvió

- **La pantalla del registro**, según el diseño del autor, a la que se llega desde el enlace del inicio de sesión: los siete datos, la confirmación de la contraseña, el botón del ojo en las dos contraseñas, Registrar, Cancelar y "Cambiar tema".
- **Registrar controla todos los datos** con las reglas y los mensajes del usuario, más la confirmación de la contraseña, sin guardar nada. Con errores, cada uno debajo de su campo, y el formulario conserva lo escrito, menos las contraseñas.
- **La ventana de confirmación** pregunta y muestra los datos para revisarlos, sin la contraseña. Aceptar los vuelve a controlar y registra la cuenta pendiente, con el rol Empleado. Cancelar solo cierra la ventana.
- **Después de registrarse**, el solicitante va al inicio de sesión con el mensaje "Su registro quedó pendiente de confirmación. Le avisaremos por correo cuando el gerente lo apruebe."
- **El gerente recibe dos avisos:** la notificación del sistema y un correo con los datos del solicitante, que sale aparte. Si el correo falla, el registro queda hecho igual.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-594 | Alcance del paso 4. |
| D-595 | La pantalla, según el diseño del autor; los campos de `RegistroForm`. |
| D-596 | Registrar controla los datos y la confirmación de la contraseña. |
| D-597 | La ventana de confirmación, con los datos y sin la contraseña. |
| D-598 | Aceptar vuelve a controlar y registra; el mensaje al solicitante. |
| D-599 | Cancelar vuelve al inicio de sesión. |
| D-600 | La notificación y el correo al gerente; el correo, aparte, y si falla, el registro queda hecho. |
| D-601 | Con la sesión iniciada, a la primera pantalla. |
| D-602 | Cómo se prueba. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 13 fallan, ninguna pasa. | [Pruebas_FRoja_Usuarios_3.md](../pruebas/Pruebas_FRoja_Usuarios_3.md) |
| Fase verde 5 | **2523 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** | [Pruebas_FVerde_Usuarios_5.md](../pruebas/Pruebas_FVerde_Usuarios_5.md) |
| Mutación 5 | 28 de 30. | [Pruebas_Mutacion_Usuarios_5.md](../pruebas/Pruebas_Mutacion_Usuarios_5.md) |
| Mutación 6 | R05 detectado: **29 de 30, y K03 equivalente.** | [Pruebas_Mutacion_Usuarios_6.md](../pruebas/Pruebas_Mutacion_Usuarios_6.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/usuarios/models.py` | `Usuario.validar_registro`: los controles del registro, sin guardar. `registrar` lo usa y no cambió lo que hace. |
| `apps/usuarios/forms.py` | `RegistroForm`: los datos con los nombres del modelo relacional y la confirmación de la contraseña. |
| `apps/usuarios/views/registro.py` (nuevo) | `registro`, `confirmar_registro` y `aplicar_registro`. |
| `apps/usuarios/urls.py` y `views/__init__.py` | Las direcciones `registro`, `confirmar_registro` y `aplicar_registro`. |
| `apps/usuarios/tasks.py` | `avisar_registro`: el correo al gerente. |
| `apps/usuarios/views/sesion.py`, `login.html` y `static/css/login.css` | El enlace del registro y el mensaje del registro pendiente. |
| `usuarios/registro.html`, `usuarios/partials/_modal_confirmar_registro.html` y `static/css/registro.css` (nuevos) | La pantalla y la ventana. El botón del ojo usa el script común `static/js/password.js`. |

Sin cambios en la base de datos.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: el aspecto de la pantalla y de la ventana; los errores al presionar Registrar (reemplazan la tarjeta) y al presionar Aceptar (además cierran la ventana), por ejemplo registrando el mismo DNI desde dos pestañas; el botón del ojo; el correo al gerente (con el worker de Celery en marcha). |

## 6. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/clientes/respaldo_usuarios4`.
- **Cambios para el TF:** en la sección 5 del documento de pruebas y en `Cambios_pendientes_documentacion.md`.
