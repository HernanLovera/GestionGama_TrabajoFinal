"""
Configuración del servidor.

Toma todo de la configuración base y ajusta lo propio de un sistema publicado
en internet: el dominio por el que se entra, el uso de HTTPS detrás de Nginx y
el registro de los errores.
"""

from decouple import Csv, config

from .base import *  # noqa: F403

# Los errores no se muestran en pantalla: el usuario ve una página genérica y el
# detalle queda registrado (ver LOGGING).
DEBUG = False

# Dominios por los que se acepta entrar al sistema, separados por comas, tomados
# del .env del servidor. Un pedido dirigido a otro nombre (o a la IP) se rechaza.
ALLOWED_HOSTS = config("HOSTS_EXTRA", cast=Csv())

# Nginx recibe la conexión cifrada y se la pasa a Django sin cifrar, avisando
# con este encabezado que el pedido original llegó por HTTPS. Sin esto, Django
# armaría las direcciones con http (por ejemplo, la de vuelta de Google).
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Quien entre por http es redirigido a https.
SECURE_SSL_REDIRECT = True

# Las cookies de la sesión y del token CSRF solo viajan cifradas.
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# El navegador recuerda durante una hora que el sitio es solo https.
SECURE_HSTS_SECONDS = 3600

# Incluye los subdominios (este dominio no tiene, así que no cambia nada).
SECURE_HSTS_INCLUDE_SUBDOMAINS = True

# La lista "preload" de los navegadores es solo para dominios propios: un
# subdominio de cloudapp.azure.com no puede inscribirse, así que no se avisa.
SILENCED_SYSTEM_CHECKS = ["security.W021"]

# Los pedidos llegan a través de Nginx: la dirección real de quien se conecta
# viene en el encabezado que agrega Nginx, no en la conexión.
DETRAS_DE_PROXY = True

# Los errores y advertencias se escriben en la salida del proceso, que systemd
# guarda y se consulta con journalctl.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"consola": {"class": "logging.StreamHandler", "level": "WARNING"}},
    "root": {"handlers": ["consola"], "level": "WARNING"},
}
