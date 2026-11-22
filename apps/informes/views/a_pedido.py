"""
Vistas del informe a pedido — Gestión Gama.

"Generar informe" de la pantalla de informes: la ventana del período, la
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

from ..forms import PeriodoInformeForm
from ..tasks import MARCA_A_PEDIDO, generar_informe_a_pedido
from .informes import aviso

PLANTILLA_PERIODO = "informes/partials/_modal_periodo_informe.html"
PLANTILLA_CONFIRMAR = "informes/partials/_modal_confirmar_informe.html"


@login_required
def nuevo_informe(request):
    """Botón "Generar informe": la ventana del período, vacía."""
    if not es_gerente(request.user):
        return aviso(request, "No tiene acceso a los informes.")
    return render(request, PLANTILLA_PERIODO, {"form": PeriodoInformeForm()})


@login_required
@require_POST
def confirmar_informe(request):
    """
    "Aceptar" de la ventana del período: con los meses válidos, la
    confirmación; si no, la misma ventana con lo escrito y los errores.
    """
    if not es_gerente(request.user):
        return aviso(request, "No tiene acceso a los informes.")
    form = PeriodoInformeForm(request.POST)
    if not form.is_valid():
        return render(request, PLANTILLA_PERIODO, {"form": form})
    desde, hasta = form.meses_en_texto()
    return render(request, PLANTILLA_CONFIRMAR, {"form": form, "desde": desde, "hasta": hasta})


@login_required
@require_POST
def volver_informe(request):
    """ "Cancelar" de la confirmación: la ventana del período, con los meses escritos."""
    if not es_gerente(request.user):
        return aviso(request, "No tiene acceso a los informes.")
    form = PeriodoInformeForm(request.POST)
    form.is_valid()
    return render(request, PLANTILLA_PERIODO, {"form": form})


@login_required
@require_POST
def aplicar_informe(request):
    """
    "Confirmar": vuelve a controlar los meses y pide la generación en segundo
    plano, salvo que ya se esté generando un informe. La marca de la caché se
    pone acá y la quita la tarea; si la tarea no llega a terminar, vence sola a
    los 5 minutos. La pantalla se recarga con el mensaje: el informe llega por
    correo cuando está listo.
    """
    if not es_gerente(request.user):
        return aviso(request, "No tiene acceso a los informes.")
    form = PeriodoInformeForm(request.POST)
    if not form.is_valid():
        return render(request, PLANTILLA_PERIODO, {"form": form})
    # add() solo pone la marca si no está: dos pedidos a la vez no pasan los dos.
    if not cache.add(MARCA_A_PEDIDO, True, timeout=5 * 60):
        return aviso(
            request, "Ya se está generando un informe. Espere a que termine para pedir otro."
        )

    generar_informe_a_pedido.delay(
        form.cleaned_data["desde"].isoformat(),
        form.cleaned_data["hasta"].isoformat(),
        request.user.pk,
    )
    desde, hasta = form.meses_en_texto()
    messages.success(
        request,
        f"Se está generando el informe de {desde} a {hasta}. Cuando esté listo, le llegará por "
        "correo y aparecerá en esta lista.",
    )
    return HttpResponseClientRedirect(reverse("informes:informes"))
