"""
Vistas de generar el reporte de auditoría — Gestión Gama.

"Generar reporte" de la pestaña de reportes: la ventana del rango, la
confirmación y el pedido de la generación, que se hace en segundo plano. Una
dirección por paso. Solo para el gerente.
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django_htmx.http import HttpResponseClientRedirect

from apps.usuarios.servicios import es_gerente

from ..forms import PeriodoReporteForm
from ..tasks import MARCA_REPORTE, generar_reporte
from .logs import aviso
from .reportes import SIN_ACCESO_REPORTES

PLANTILLA_RANGO = "auditoria/partials/_modal_rango_reporte.html"
PLANTILLA_CONFIRMAR = "auditoria/partials/_modal_confirmar_reporte.html"


@login_required
def nuevo_reporte(request):
    """Botón "Generar reporte": la ventana del rango, vacía."""
    if not es_gerente(request.user):
        return aviso(request, SIN_ACCESO_REPORTES)
    return render(request, PLANTILLA_RANGO, {"form": PeriodoReporteForm()})


@login_required
@require_POST
def confirmar_reporte(request):
    """
    "Aceptar" de la ventana del rango: con las fechas válidas, la
    confirmación; si no, la misma ventana con lo elegido y los errores.
    """
    if not es_gerente(request.user):
        return aviso(request, SIN_ACCESO_REPORTES)
    form = PeriodoReporteForm(request.POST)
    if not form.is_valid():
        return render(request, PLANTILLA_RANGO, {"form": form})
    return render(request, PLANTILLA_CONFIRMAR, {"form": form})


@login_required
@require_POST
def volver_reporte(request):
    """ "Cancelar" de la confirmación: la ventana del rango, con las fechas elegidas."""
    if not es_gerente(request.user):
        return aviso(request, SIN_ACCESO_REPORTES)
    form = PeriodoReporteForm(request.POST)
    form.is_valid()
    return render(request, PLANTILLA_RANGO, {"form": form})


@login_required
@require_POST
def aplicar_reporte(request):
    """
    "Confirmar": vuelve a controlar las fechas y pide la generación en segundo
    plano, salvo que ya se esté generando un reporte. La marca de la caché se
    pone acá y la quita la tarea; si la tarea no llega a terminar, vence sola a
    los 5 minutos. La pestaña se recarga con el mensaje: el reporte llega por
    correo cuando está listo.
    """
    if not es_gerente(request.user):
        return aviso(request, SIN_ACCESO_REPORTES)
    form = PeriodoReporteForm(request.POST)
    if not form.is_valid():
        return render(request, PLANTILLA_RANGO, {"form": form})
    # add() solo pone la marca si no está: dos pedidos a la vez no pasan los dos.
    if not cache.add(MARCA_REPORTE, True, timeout=5 * 60):
        return aviso(
            request, "Ya se está generando un reporte. Espere a que termine para pedir otro."
        )

    desde, hasta = form.cleaned_data["fecha_inicio"], form.cleaned_data["fecha_finalizacion"]
    generar_reporte.delay(desde.isoformat(), hasta.isoformat(), request.user.pk)
    messages.success(
        request,
        f"Se está generando el reporte del {desde:%d/%m/%Y} al {hasta:%d/%m/%Y}. Cuando esté "
        "listo, le llegará por correo y aparecerá en esta lista.",
    )
    return HttpResponseClientRedirect(reverse("auditoria:reportes"))
