from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render

from apps.usuarios.servicios import tiene_permiso

from ..models import Producto

PLANTILLA_HISTORIAL = "inventario/partials/_modal_historial.html"
# Ventana común del sistema: informa por qué no se puede seguir y solo ofrece cerrarla.
PLANTILLA_AVISO = "partials/_modal_aviso.html"


@login_required
def historial_producto(request, pk):
    """
    El botón del reloj de la fila: el historial de cambios del producto, desde
    la entrada más reciente, de a 10 por página.

    Es una consulta de solo lectura: pide el permiso de ver el inventario, no
    controla que el producto esté activo y no se anuncia.
    """
    if not tiene_permiso(request.user, "inventario.ver_inventario"):
        return render(request, PLANTILLA_AVISO, {"aviso": "No tiene acceso al inventario."})
    producto = Producto.objects.filter(pk=pk).first()
    if producto is None:
        return render(request, PLANTILLA_AVISO, {"aviso": "El producto no existe."})
    entradas = Paginator(producto.historial.order_by("-fecha_hora", "-pk"), 10).get_page(
        request.GET.get("page")
    )
    return render(request, PLANTILLA_HISTORIAL, {"producto": producto, "entradas": entradas})
