from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render

from apps.inventario.models import formatear_decimal
from apps.usuarios.servicios import tiene_permiso

from ..models import HistorialDescuento

ENTRADAS_POR_PAGINA = 10
PLANTILLA_HISTORIAL = "ventas/partials/_modal_historial_descuentos.html"
# Ventana común del sistema: informa por qué no se puede seguir y solo ofrece cerrarla.
PLANTILLA_AVISO = "partials/_modal_aviso.html"


@login_required
def historial_descuentos(request):
    """
    El botón "Consultar historial de descuentos": todas las entradas del
    historial, desde la más reciente, de a 10 por página.

    Es una consulta de solo lectura y no se anuncia.
    """
    if not tiene_permiso(request.user, "ventas.ver_ventas"):
        return render(request, PLANTILLA_AVISO, {"aviso": "No tiene acceso a las ventas."})

    entradas = Paginator(
        HistorialDescuento.objects.select_related("venta").order_by("-fecha_hora_registro", "-pk"),
        ENTRADAS_POR_PAGINA,
    ).get_page(request.GET.get("page"))
    for entrada in entradas:
        entrada.cantidad_texto = formatear_decimal(entrada.cant_vendida)
    return render(request, PLANTILLA_HISTORIAL, {"entradas": entradas})
