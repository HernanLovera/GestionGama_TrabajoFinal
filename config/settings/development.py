from decouple import Csv, config

from .base import *  # noqa: F403

DEBUG = True
ALLOWED_HOSTS = ["localhost", "127.0.0.1", *config("HOSTS_EXTRA", default="", cast=Csv())]

# En desarrollo conviene ver los errores de las tareas en la terminal en lugar
# de que Celery los capture y los registre silenciosamente.
CELERY_TASK_EAGER_PROPAGATES = True

# Descomentar esta línea para trabajar SIN worker ni Redis corriendo.
#
# Con ella, las tareas se ejecutan de inmediato dentro del propio proceso de
# Django, como si fueran llamadas normales. Es cómodo para desarrollar una
# pantalla sin levantar toda la infraestructura, pero engaña: no detecta
# problemas de serialización ni de conexión, y hace que una tarea larga vuelva a
# bloquear la petición.
#
# CELERY_TASK_ALWAYS_EAGER = True
