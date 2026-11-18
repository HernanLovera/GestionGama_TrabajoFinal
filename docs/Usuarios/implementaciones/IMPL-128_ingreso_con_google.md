# IMPL-128: El ingreso con Google

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios |
| **Tipo de cambio** | Paso 10 del plan del módulo (CU-48 y CU-49 secuencia alternativa 2): decisiones, pruebas, fase roja, implementación (fase verde), migración de la base real y verificación por mutación. Por ahora, para el entorno local (`http://localhost:8000`) |
| **Aprobado por** | Autor del proyecto: la conexión hecha con `requests` (sin bibliotecas que agreguen tablas), `id_google_usuario`, el alta directa como pendiente (sin la confirmación del correo), el botón y el enlace del inicio de sesión, el formulario (nombre y apellido corregibles, correo fijo), los rechazos y sus mensajes, la dirección de vuelta armada con la del pedido, los nombres (incluidos `VueltaDeGoogleForm` y `cancelar_registro_con_google`), la migración de la base real y las comprobaciones de la mutación 20 |
| **Decisiones** | D-690 a D-692 (en [PRUEBAS_usuarios_modelos.md](../pruebas/PRUEBAS_usuarios_modelos.md)) y D-693 a D-697 (en [PRUEBAS_usuarios_pantallas.md](../pruebas/PRUEBAS_usuarios_pantallas.md)) |
| **Pruebas** | CP-1291 a CP-1302, nuevos |
| **Documentación** | Modelo relacional (`id_google_usuario`), CU-48, CO-61 a CO-63 y CU-49, en la sección 5 de los documentos de pruebas y en `Cambios_pendientes_documentacion.md` |

---

## 1. Qué se resolvió

- **Registrarse con Google:** desde el enlace "registrate con Google" del inicio de sesión, la persona elige su cuenta en Google y vuelve a la pantalla "Registrarse con Google", con su nombre y su apellido (que puede corregir) y su correo (fijo). Completa el DNI, el teléfono y la dirección, confirma, y la cuenta queda pendiente, con el rol Empleado, vinculada a su cuenta de Google y sin contraseña propia. Se avisa al gerente como en cualquier registro.
- **Iniciar sesión con Google:** el botón de Google del inicio de sesión (que ya estaba, sin función) inicia la sesión de la cuenta vinculada, si está activa; si no, informa que está pendiente, dada de baja o que no hay una cuenta con esa cuenta de Google.
- **Los rechazos:** una cuenta de Google ya registrada, un correo que ya tiene una cuenta con contraseña (vincularlo queda para un paso posterior, desde Mi cuenta), la cancelación en Google, una vuelta alterada o repetida, un correo no verificado y Google sin responder.
- **Seguridad:** el código de la ida (`state`) es al azar, sirve una sola vez y se compara en el servidor; el correo y la cuenta de Google viven en la sesión del servidor, nunca en el formulario; el secreto de Google está solo en el `.env`.

## 2. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja 12 | Fallan las 18 ejecuciones nuevas; las demás de usuarios pasan. | [Pruebas_FRoja_Usuarios_12.md](../pruebas/Pruebas_FRoja_Usuarios_12.md) |
| Fase verde 17 | **2714 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** Con un esperado de CP-1294 corregido en la copia. | [Pruebas_FVerde_Usuarios_17.md](../pruebas/Pruebas_FVerde_Usuarios_17.md) |
| Mutación 20 | 28 de 32: G04, F03, F04 y V10 se cierran con comprobaciones nuevas. | [Pruebas_Mutacion_Usuarios_20.md](../pruebas/Pruebas_Mutacion_Usuarios_20.md) |
| Mutación 21 | **4 de 4; en total, 32 de 32.** | [Pruebas_Mutacion_Usuarios_21.md](../pruebas/Pruebas_Mutacion_Usuarios_21.md) |
| Fase verde 18 | **2714 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** | [Pruebas_FVerde_Usuarios_18.md](../pruebas/Pruebas_FVerde_Usuarios_18.md) |

## 3. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/usuarios/models.py` | `id_google_usuario`; `Usuario.validar_registro_con_google` y `Usuario.registrar_con_google`. |
| `apps/usuarios/migrations/0006_usuario_id_google.py` (nuevo) | La columna. **Aplicada a la base real**, con el respaldo `respaldos/gamagestion_antes_google_20261112.dump`. |
| `apps/usuarios/google.py` (nuevo) | La conexión con Google: `url_de_google` y `datos_de_google` (con `requests`, 10 segundos de espera). |
| `apps/usuarios/forms.py` | `VueltaDeGoogleForm` y `RegistroConGoogleForm`. |
| `apps/usuarios/views/google.py` (nuevo) y `views/__init__.py` | Las siete vistas del ingreso con Google. |
| `apps/usuarios/urls.py` | Las direcciones `google/...`. |
| `config/settings/base.py` | `GOOGLE_CLIENT_ID` y `GOOGLE_CLIENT_SECRET`, desde el `.env`. |
| `usuarios/login.html` | El botón de Google pasa a ser el enlace de iniciar sesión con Google; el pie con los dos registros. |
| `usuarios/registro_con_google.html` y `usuarios/partials/_modal_confirmar_registro_con_google.html` (nuevos) | La pantalla y la ventana de la confirmación, armadas a partir de las del registro. |
| Pruebas | `test_google.py` (nuevo) y `test_models.py`. |

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| Pautas de seguridad del autor | Lo que llega en la dirección de vuelta, con un formulario; los datos de Google, en la sesión; las acciones, por POST con CSRF; el secreto, en el `.env`. Sin violaciones. |
| `pytest` | Ver la sección 2. Google no participa: se simula. |
| Verificación manual | A cargo del autor, en `http://localhost:8000` (no por la IP): registrarse con Google, iniciar sesión antes y después de la aprobación del gerente, con una cuenta no registrada y cancelando en Google. |

## 5. Para tener en cuenta

- **El cliente de Google** (en Google Cloud Console, en modo "Prueba") tiene la dirección de vuelta `http://localhost:8000/google/vuelta/`; solo entran las cuentas cargadas como usuarios de prueba.
- **Al desplegar:** agregar la dirección `https://<dominio>/google/vuelta/` (o un cliente propio para el servidor), cargar el identificador y el secreto en el `.env` de la VM y, si se quiere que cualquiera se registre, publicar la app. No hace falta cambiar el código.
- **Pendiente para un paso posterior:** el botón "Vincular con Google" en Mi cuenta, para que una cuenta con contraseña entre también con Google.
- **El Cancelar de la pantalla** es un botón (envía un formulario por POST) con la clase del enlace Cancelar del registro: revisar que se vea igual.
- **Respaldos:** la base, en `respaldos/gamagestion_antes_google_20261112.dump`; los archivos, en `scratchpad/respaldo_google`.
