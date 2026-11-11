"""
Middleware común a todo el sistema — Gestión Gama.
"""

from django.conf import settings
from django.shortcuts import resolve_url
from django.utils.cache import add_never_cache_headers
from django_htmx.http import HttpResponseClientRedirect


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
