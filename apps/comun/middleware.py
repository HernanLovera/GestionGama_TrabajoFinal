"""
Middleware común a todo el sistema — Gestión Gama.
"""

from functools import wraps

from django.conf import settings
from django.contrib.sessions.middleware import SessionMiddleware
from django.shortcuts import resolve_url
from django.utils.cache import add_never_cache_headers
from django_htmx.http import HttpResponseClientRedirect


def sin_renovar_sesion(vista):
    """
    Marca una vista cuyos pedidos no cuentan como actividad del usuario: no
    renuevan la sesión (ver SesionMiddleware). Es para las consultas que la
    página hace sola, como la del punto de las notificaciones cada 10
    segundos: si la renovaran, una pestaña abierta mantendría la sesión para
    siempre en el equipo compartido del local.
    """

    @wraps(vista)
    def envuelta(request, *args, **kwargs):
        request.sin_renovar_sesion = True
        return vista(request, *args, **kwargs)

    return envuelta


class SesionMiddleware(SessionMiddleware):
    """
    El middleware de sesiones de Django, que en cada pedido guarda la sesión y
    así renueva su vencimiento (SESSION_SAVE_EVERY_REQUEST), salvo en los
    pedidos de las vistas marcadas con sin_renovar_sesion: en esos la sesión
    se lee (para saber quién es el usuario) pero no se guarda.
    """

    def process_response(self, request, response):
        if getattr(request, "sin_renovar_sesion", False):
            return response
        return super().process_response(request, response)


class SesionVencidaHtmxMiddleware:
    """
    Si un pedido de HTMX llega sin sesión (venció o se cerró en otra pestaña),
    lleva la página entera al inicio de sesión, con el aviso de sesión vencida.

    Sin esto, @login_required responde con una redirección normal: el navegador
    la sigue por su cuenta y HTMX coloca la pantalla de inicio de sesión
    completa donde iba su respuesta (dentro de una ventana, por ejemplo). En
    cambio, el encabezado HX-Redirect le indica a HTMX que navegue a esa
    dirección. Los pedidos que no son de HTMX siguen con la redirección normal.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        respuesta = self.get_response(request)
        inicio_de_sesion = resolve_url(settings.LOGIN_URL)
        if (
            request.htmx
            and not request.user.is_authenticated
            and respuesta.status_code == 302
            and respuesta.url.startswith(inicio_de_sesion)
        ):
            return HttpResponseClientRedirect(f"{inicio_de_sesion}?sesion_vencida=1")
        return respuesta


class SinCacheMiddleware:
    """
    Indica al navegador que no guarde ninguna pantalla del sistema
    (Cache-Control: no-store).

    El equipo del local es compartido: sin esto, después de cerrar la sesión
    el botón "Atrás" del navegador mostraría las pantallas guardadas, con sus
    datos. Así, el navegador vuelve a pedírselas al servidor, que sin sesión
    lleva al inicio de sesión. Los archivos estáticos (estilos, scripts,
    imágenes) no pasan por acá y se siguen guardando.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        respuesta = self.get_response(request)
        add_never_cache_headers(respuesta)
        return respuesta
