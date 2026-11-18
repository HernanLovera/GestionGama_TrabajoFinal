# IMPL-127: La confirmación del correo del registro

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios |
| **Tipo de cambio** | Pedido nuevo del autor (no estaba en la documentación del TF): decisiones, pruebas, fase roja, implementación (fase verde), migración de la base real y verificación por mutación |
| **Aprobado por** | Autor del proyecto: la tabla Registro con sus estados y `fecha_hora_registro`, la hora de vigencia, el rechazo de un DNI o correo con un registro sin confirmar (después de las cuentas existentes), el envío en el momento, los textos, la página propia del enlace sin botones y con los estilos copiados a un archivo propio, el mensaje de Aceptar con los mensajes de Django, los nombres, la eliminación de `Usuario.registrar`, la migración de la base real y las comprobaciones de la mutación 18 |
| **Decisiones** | D-680 a D-684 (en [PRUEBAS_usuarios_modelos.md](../pruebas/PRUEBAS_usuarios_modelos.md)) y D-685 a D-689 (en [PRUEBAS_usuarios_pantallas.md](../pruebas/PRUEBAS_usuarios_pantallas.md)); modifican D-566, D-597, D-598 y D-600 |
| **Pruebas** | CP-1281 a CP-1290, nuevos; CP-1169 a CP-1172, CP-1175 y CP-1278 modificados; CP-1096 reescrito; CP-1083 a CP-1097, CP-1100 y CP-1276 con la nueva preparación |
| **Documentación** | Modelo relacional (tabla Registro), CU-47, CO-60 y RF-19, en la sección 5 de los documentos de pruebas y en `Cambios_pendientes_documentacion.md` |

---

## 1. Qué se resolvió

- **Antes de dar de alta la cuenta, se confirma que el correo existe.** Al presionar Aceptar, el sistema guarda el registro como "Sin confirmar" y le envía en el momento al solicitante un correo con un enlace ("Confirmá tu correo en Gama"). Lleva al inicio de sesión con "Le enviamos un correo a … Diríjase a su correo y siga las instrucciones para completar el registro.". Si el correo no sale, no se guarda nada y el formulario lo informa.
- **El enlace** abre una página propia, sin menú ni botones. Si vale (dentro de una hora), da de alta la cuenta pendiente con el rol Empleado, el registro pasa a "Confirmado", se avisa al gerente (la notificación y el correo de siempre) y la página muestra "Su correo fue confirmado." y lo que sigue. Si no vale (alterado, vencido o ya usado), muestra "El enlace de confirmación no es válido o venció. Regístrese nuevamente.". Funciona igual con una sesión iniciada.
- **Un registro sin confirmar bloquea su DNI y su correo** ("Ya existe una cuenta pendiente de confirmación con ese DNI/correo."), después de controlar las cuentas existentes. Pasada la hora pasa a "Vencido" y deja de bloquear.
- **Los registros quedan como constancia** en la tabla Registro, también los vencidos. El gerente no los ve.
- **`Usuario.registrar` se eliminó:** la única forma de dar de alta una cuenta es confirmar un registro.

## 2. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja 11 | Los tres archivos de pruebas del registro no cargan (no existe `Registro`); los demás de usuarios pasan. | [Pruebas_FRoja_Usuarios_11.md](../pruebas/Pruebas_FRoja_Usuarios_11.md) |
| Fase verde 15 | **2696 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** Con un esperado de CP-1282 corregido en la copia. | [Pruebas_FVerde_Usuarios_15.md](../pruebas/Pruebas_FVerde_Usuarios_15.md) |
| Mutación 18 | 32 de 35: R05, C02 y E05 se cierran con comprobaciones nuevas. | [Pruebas_Mutacion_Usuarios_18.md](../pruebas/Pruebas_Mutacion_Usuarios_18.md) |
| Mutación 19 | **3 de 3; en total, 35 de 35.** | [Pruebas_Mutacion_Usuarios_19.md](../pruebas/Pruebas_Mutacion_Usuarios_19.md) |
| Fase verde 16 | **2696 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** | [Pruebas_FVerde_Usuarios_16.md](../pruebas/Pruebas_FVerde_Usuarios_16.md) |

## 3. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/usuarios/models.py` | `Registro` (los datos, la contraseña cifrada, `fecha_hora_registro`, el estado y las dos reglas de la base), con `clean()`, `validar_registro`, `registrar`, `codigo()`, `confirmar` y `vencer`. Se eliminó `Usuario.registrar`. |
| `apps/usuarios/migrations/0005_registro.py` (nuevo) | Crea la tabla. **Aplicada a la base real**, con el respaldo `respaldos/gamagestion_antes_registro_20261112.dump`. |
| `apps/usuarios/tasks.py` y `config/settings/base.py` | La tarea `vencer_registros`, cada 5 minutos. |
| `apps/usuarios/forms.py` | `RegistroForm` controla con `Registro.validar_registro`. |
| `apps/usuarios/views/registro.py` | Aceptar guarda el registro y envía el correo, juntos; la vista nueva `confirmar_correo`. |
| `apps/usuarios/urls.py` | `registro/correo/<codigo>/` (`usuarios:confirmar_correo`). |
| `usuarios/confirmacion_correo.html` y `static/css/confirmacion_correo.css` (nuevos) | La página del enlace y sus estilos, copiados de los de la página de reserva. |
| `usuarios/login.html` | Muestra los mensajes de Django. |
| `usuarios/registro.html` | Muestra arriba los errores que no son de un dato (el correo que no salió). |
| Pruebas | `test_models.py`, `test_registro.py`, `test_confirmar_registro.py`, `test_baja_usuario.py` y `test_modificar_roles.py`. |

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| Pautas de seguridad del autor | Los datos, desde `cleaned_data`; la contraseña viaja solo cifrada, del registro a la cuenta, y nunca va en el correo; el código del enlace está firmado. El enlace responde a GET y cambia datos, como todo enlace de confirmación por correo: lo protegen la firma, que sirve una sola vez y que vence en una hora. |
| `pytest` | Ver la sección 2. |
| Verificación manual | A cargo del autor: registrarse con un correo real, ver el mensaje en el inicio de sesión, abrir el enlace del correo (la página, la cuenta pendiente en la pantalla de usuarios y el aviso al gerente), abrirlo otra vez (el aviso de enlace inválido) y registrarse dos veces con el mismo DNI antes de confirmar. Con el `.env` de correo real, los correos salen de verdad. |

## 5. Para tener en cuenta

- **Respaldos:** la base, en `respaldos/gamagestion_antes_registro_20261112.dump`; los archivos, en `scratchpad/respaldo_registro_correo`.
- **La reactivación de cuentas dadas de baja** quedó para decidir más adelante (D-563 sin cambios).
- **Con Google (próximo paso):** si alguien entra con Google con el correo de un registro sin confirmar, ese enlace quedará rechazado y el registro vencido (D-682).
