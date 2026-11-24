"""
Vistas del panel de notificaciones — Gestión Gama.

La lista de cada pestaña del panel (con "Ver más"), la ventana de cada
notificación, que la marca como leída, y la consulta periódica del punto de
aviso, que no renueva la sesión. Para todo usuario con sesión: cada uno ve
solo las notificaciones que le llegaron.
"""

from urllib.parse import urlencode

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from apps.comun.middleware import sin_renovar_sesion

from ..forms import FiltroNotificacionesForm
from ..models import UsuarioNotificacion
from ..servicios import pendientes

PLANTILLA_LISTA = "notificaciones/partials/_lista.html"
PLANTILLA_VENTANA = "notificaciones/partials/_ventana.html"
PLANTILLA_PUNTO = "notificaciones/partials/_punto.html"


@login_required
@require_GET
def lista(request):
    """Las notificaciones de una pestaña: las 50 más recientes, o las siguientes."""
    destinatarios, siguientes = FiltroNotificacionesForm(request.GET).pagina(request.user)
    ver_mas = siguientes and f"{reverse('notificaciones:lista')}?{urlencode(siguientes)}"
    return render(request, PLANTILLA_LISTA, {"destinatarios": destinatarios, "ver_mas": ver_mas})


@login_required
@require_POST
def abrir(request, pk):
    """
    La ventana con el mensaje completo de una notificación que le llegó al
    usuario, que queda leída en ese canal. La respuesta también actualiza la
    notificación en la lista, el punto y el número de "Gestión".
    """
    destinatario = get_object_or_404(
        UsuarioNotificacion.objects.select_related("notificacion"), pk=pk, usuario=request.user
    )
    destinatario.leida = True
    destinatario.save(update_fields=["leida"])
    return render(
        request,
        PLANTILLA_VENTANA,
        {"destinatario": destinatario, "pendientes": pendientes(request.user)},
    )


@sin_renovar_sesion
@login_required
@require_GET
def punto(request):
    """El punto de aviso y el número de "Gestión", para la consulta periódica."""
    return render(request, PLANTILLA_PUNTO, {"pendientes": pendientes(request.user)})
