from django.http import HttpResponse
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme

from .descuentos import PESTANA_POR_DEFECTO, PESTANAS


def _redirigir_al_listado(pestana):
    """
    Cierra el modal que esté abierto y recarga el listado en la pestaña
    indicada.

    La cabecera HX-Redirect le dice a HTMX que haga una navegación
    completa en vez de reemplazar solo un fragmento. Se elige esta opción
    y no actualizar únicamente la tabla porque, tras un alta, también
    cambia el contador de descuentos.
    """
    if pestana not in PESTANAS:
        pestana = PESTANA_POR_DEFECTO

    destino = f"{reverse('descuentos:descuentos')}?pestana={pestana}"

    respuesta = HttpResponse(status=204)
    respuesta["HX-Redirect"] = destino
    return respuesta


def _volver_al_listado(request):
    """
    Cierra el modal que esté abierto y recarga el listado conservando los
    filtros que estaban aplicados.

    Se redirige a la URL desde la que vino el usuario, y no a la pantalla
    sin filtros: si estaba filtrando por descuentos activos y desactiva
    uno, la fila tiene que desaparecer del listado, y eso solo ocurre si
    el filtro sigue puesto.

    HTTP_REFERER puede faltar, así que como último recurso se cae al
    listado sin filtros.
    """
    referer = request.META.get("HTTP_REFERER")
    if referer and url_has_allowed_host_and_scheme(
        referer, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        destino = referer
    else:
        destino = reverse("descuentos:descuentos")

    respuesta = HttpResponse(status=204)
    respuesta["HX-Redirect"] = destino
    return respuesta
