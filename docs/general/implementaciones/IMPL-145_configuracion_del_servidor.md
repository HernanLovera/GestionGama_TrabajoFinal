# IMPL-145: La configuración del servidor y el bloqueo de 20 segundos

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulos** | Configuración del proyecto (`config/settings`), usuarios (el inicio de sesión) y dependencias |
| **Tipo de cambio** | Preparación del despliegue en Azure (máquina virtual Ubuntu con Nginx, Gunicorn, PostgreSQL y Redis), con TDD |
| **Aprobado por** | Autor del proyecto: la configuración del servidor (D-760 a D-764), el dispositivo detrás de Nginx con la opción a (D-762) y el límite de la conexión compartida, el bloqueo de 20 segundos y su mensaje (D-765), los nombres `HOSTS_EXTRA` (reutilizado) y `DETRAS_DE_PROXY`, quitar `MAILERS` de `base.py`, quitar `CSRF_TRUSTED_ORIGINS`, el requisito de comunicación cifrada para el TF, los casos CP-1377 a CP-1385 y los cambios de CP-1151, CP-1152 y CP-1162, el código de las pruebas y sus ayudas, el cierre de la mutación (CP-1377 paso 5 y `DEBUG` en la ayuda `produccion`, opción a) y dejar M14 sin prueba |
| **Decisiones** | D-760 a D-764 ([PRUEBAS_general.md](../pruebas/PRUEBAS_general.md)) y D-765 ([PRUEBAS_usuarios_pantallas.md](../../Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md)) |
| **Registros** | [Fase roja 5](../pruebas/Pruebas_FRoja_General_5.md), [fase verde 5](../pruebas/Pruebas_FVerde_General_5.md), [mutación 5](../pruebas/Pruebas_Mutacion_General_5.md) |

---

## 1. Qué se resolvió

- **El servidor acepta solo su dominio** (`HOSTS_EXTRA` del `.env` del servidor) y no muestra el detalle de los errores (`DEBUG = False`).
- **HTTPS detrás de Nginx:** Django sabe que el pedido llegó cifrado por el aviso de Nginx (`X-Forwarded-Proto`), redirige http a https, las cookies de la sesión y del token viajan solo cifradas, HSTS de una hora con los subdominios. La dirección de vuelta de Google sale con https.
- **El bloqueo por intentos fallidos no afecta a todos:** detrás de Nginx el dispositivo se reconoce por `X-Real-IP` (y, si faltara, por la conexión); en la PC el encabezado se ignora.
- **El bloqueo dura 20 segundos** en lugar de 5 minutos, con su mensaje.
- **Los errores y las advertencias del servidor quedan registrados** en la salida del proceso (journalctl); los mensajes informativos no.
- **Gunicorn** se agregó a las dependencias.

## 2. Qué se cambió

| Archivo | Cambio | Quién |
|---|---|---|
| `config/settings/production.py` | Reescrito: `DEBUG`, `ALLOWED_HOSTS` desde `HOSTS_EXTRA`, `SECURE_PROXY_SSL_HEADER`, `SECURE_SSL_REDIRECT`, cookies `Secure`, HSTS (3600, con subdominios), `SILENCED_SYSTEM_CHECKS` (W021), `DETRAS_DE_PROXY = True` y `LOGGING` (manejador de la consola con nivel WARNING). | El autor, a mano, con las indicaciones de esta sesión |
| `config/settings/base.py` | `DETRAS_DE_PROXY = False` al final; se quitó `MAILERS` (Django 6.0 no lo lee; en 6.1 reemplazaría el envío por SMTP). | El autor, a mano |
| `requirements.txt` | `gunicorn==23.0.0`. | El autor, a mano |
| `apps/usuarios/views/sesion.py` | `direccion_del_dispositivo` lee `X-Real-IP` con `DETRAS_DE_PROXY` (si falta, la conexión); import de `settings`. | Implementación aprobada |
| `apps/usuarios/forms.py` | El bloqueo dura 20 segundos; el mensaje y los comentarios. | Implementación aprobada |
| `deploy/` (nuevo) | Los archivos del servidor: `gama-web.service` (Gunicorn en 127.0.0.1:8000, 2 procesos con 2 hilos), `gama-celery.service` (el worker, una tarea por vez), `gama-beat.service` (las tareas programadas; una sola instancia) y `nginx-gestiongama` (el sitio, sin HTTPS hasta certbot, con los estáticos y los encabezados `Host`, `X-Real-IP`, `X-Forwarded-For` y `X-Forwarded-Proto`). Sin pruebas automáticas: se verifican al arrancar los servicios. | El autor, a mano, con el contenido indicado en esta sesión |
| Pruebas | `apps/comun/tests/test_produccion.py` (nuevo, CP-1377 a CP-1385) y `apps/usuarios/tests/test_sesion.py` (CP-1151, CP-1152, CP-1162). | Aprobadas |
| Documentos | D-760 a D-765, CP-1377 a CP-1385, CP-1151, CP-1152, CP-1162, trazabilidad y los cambios al TF (comunicación cifrada; el bloqueo de 20 segundos). | — |

## 3. Problemas y errores

- **Configuración antes que pruebas.** Los ajustes de `production.py`, `base.py` y `requirements.txt` los escribió el autor antes de las pruebas; la fase roja se corrió en una copia con esos archivos de configuración como estaban en el último commit.
- **`CSRF_TRUSTED_ORIGINS` innecesario.** Se había indicado que sin él Django rechazaría los formularios; al revisar Django (`django/middleware/csrf.py`) se vio que acepta los del mismo sitio. El autor lo quitó.
- **El registro escribía también lo informativo.** El `LOGGING` indicado al principio no filtraba los mensajes informativos de Django (su registro `django` deja pasar INFO); CP-1385 lo mostró en la fase roja y el autor agregó el nivel WARNING al manejador.
- **Formato fuera del proyecto.** Los hooks de pre-commit corridos sobre las propuestas en el scratchpad usaron el largo de línea 88 de black (no encontraban `pyproject.toml`) y partieron líneas ajenas al cambio en `forms.py` y `sesion.py`. El autor lo aceptó; al correr los hooks en el proyecto, black volvió a juntar las que entran en 100. Quedaron partidas, solo por formato, tres que terminan con coma (el `ValidationError` del bloqueo, el `add_error` del rol dado de baja y la lista `fields` de Mi cuenta).
- **La ayuda `produccion` no aplicaba `DEBUG`.** Aplicaba solo los ajustes distintos de los de `base.py`; un `DEBUG = True` en `production.py` no se notaba. Se corrigió en la mutación (ver la mutación 5).

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| `pytest` completo, en el proyecto (fase verde 5) | **2808 pasan, 2 fallan (CP-1148 y CP-1149, el botón Pedidos, esperado), 6 omitidas.** |
| Después del cierre de la mutación (`test_produccion.py` y `test_sesion.py`) | 49 pasan, 2 fallan (CP-1148 y CP-1149, esperado). |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. |
| `check --deploy` con `production.py` | Solo W009 (la `SECRET_KEY` de la PC; en el servidor se usa una nueva). |
| Mutación | 20 de 21 (M14 sin prueba, por decisión del autor). |

## 5. Pendiente para el despliegue

- El `.env` del servidor (indicado al autor; lo crea él en la máquina virtual).
- Instalar en el servidor los servicios de systemd y el sitio de Nginx de `deploy/` (las instrucciones están en cada archivo).
- El certificado HTTPS antes de arrancar Django (con `SECURE_SSL_REDIRECT` el sistema solo funciona con https).
- Google Cloud Console: la dirección de vuelta `https://<dominio>/google/vuelta/` y la publicación de la app.
- Prueba manual después de desplegar: fallar 5 veces y ver que el aviso al gerente muestre la dirección real y no 127.0.0.1.
