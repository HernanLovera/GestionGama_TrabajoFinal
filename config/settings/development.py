from decouple import Csv, config

from .base import *  # noqa: F403

DEBUG = True
ALLOWED_HOSTS = ["localhost", "127.0.0.1", *config("HOSTS_EXTRA", default="", cast=Csv())]

# En desarrollo conviene ver los errores de las tareas en la terminal en lugar
# de que Celery los capture y los registre silenciosamente.
CELERY_TASK_EAGER_PROPAGATES = True
