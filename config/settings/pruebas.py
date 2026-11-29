"""
Configuración para las pruebas automáticas.

Toma todo de la de desarrollo y evita que las pruebas usen los servicios
reales: las tareas de Celery se ejecutan en el momento, dentro de la propia
prueba (con la base de prueba y el correo en memoria), y nunca llegan al Redis
del que toma las tareas el worker.
"""

from .development import *  # noqa: F401,F403

# Las tareas se ejecutan en el momento, en el mismo proceso de la prueba.
CELERY_TASK_ALWAYS_EAGER = True

# Si algo intentara mandar una tarea o guardar un resultado afuera, quedaría en
# memoria y no llegaría al Redis real.
CELERY_BROKER_URL = "memory://"
CELERY_RESULT_BACKEND = "cache+memory://"

# Las contraseñas de los usuarios de prueba se cifran con un algoritmo rápido: el
# sistema real usa el algoritmo seguro de Django, que a propósito es lento.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

# Las pruebas nunca se conectan a Mercado Pago: sin token, aunque el .env lo
# tenga. Las que prueban Mercado Pago real ponen uno de prueba y simulan sus
# respuestas. Vacío no es una contraseña: es la falta de token.
MERCADOPAGO_ACCESS_TOKEN = ""  # nosec B105

# Los intentos de inicio de sesión que cuentan las pruebas quedan en memoria y
# no llegan al Redis real.
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
