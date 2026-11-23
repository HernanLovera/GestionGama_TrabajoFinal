from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from apps.comun.operaciones import ejecutar_operacion
from apps.inventario.servicios import solicitar_carga_de_lotes
from apps.usuarios.servicios import tiene_permiso

from ..auditoria import despues_de_la_llegada, fotos_de_la_llegada
from ..models import Pedido
from .crear import aviso

SIN_ACCESO = "No tiene acceso para confirmar pedidos."
PLANTILLA_LLEGADA = "pedidos/partials/_modal_confirmar_llegada.html"


@login_required
def confirmar_llegada(request, pk):
    """
    Botón "Confirmar llegada": pregunta si confirma la llegada del pedido, con
    sus productos y las cantidades que se les van a sumar. Todavía no cambia
    nada.
    """
    if not tiene_permiso(request.user, "pedidos.confirmar_pedido"):
        return aviso(request, SIN_ACCESO)
    pedido = Pedido.objects.select_related("proveedor").filter(pk=pk).first()
    if pedido is None:
        return aviso(request, "El pedido no existe.")
    if pedido.estado_pedido != Pedido.Estado.PENDIENTE:
        return aviso(request, "El pedido ya no está pendiente.")

    return render(
        request,
        PLANTILLA_LLEGADA,
        {"pedido": pedido, "items": pedido.items.select_related("producto").order_by("pk")},
    )


@login_required
@require_POST
def aplicar_llegada(request, pk):
    """
    "Confirmar": recibe el pedido (pasa a recibido y el stock de cada producto
    aumenta), lo anuncia y, si tiene productos que vencen, lleva a la carga de
    sus lotes, una ventana después de otra en el orden del pedido; después de
    la última (o sin productos que vencen), la pantalla se recarga con el
    mensaje. Sin el permiso de cargar lotes, avisa qué quedó por cargar.
    """
    if not tiene_permiso(request.user, "pedidos.confirmar_pedido"):
        return aviso(request, SIN_ACCESO)
    pedido = Pedido.objects.select_related("proveedor").filter(pk=pk).first()
    if pedido is None:
        return aviso(request, "El pedido no existe.")

    items = list(pedido.items.select_related("producto").order_by("pk"))
    cantidad = f"{len(items)} producto{'s' if len(items) != 1 else ''}"
    fotos = {}
    try:
        ejecutar_operacion(
            request.user,
            "Llegada de pedido",
            f"{pedido.cod_pedido} de {pedido.proveedor.nombre_proveedor}: {cantidad}",
            pedido.recibir,
            antes=lambda: fotos_de_la_llegada(pedido, fotos),
            despues=lambda _: despues_de_la_llegada(pedido, fotos),
        )
    except ValidationError as error:
        # Otro usuario ya lo confirmó o lo rechazó.
        return aviso(request, error.messages[0])
    except Exception:
        messages.error(request, "No se pudo confirmar la llegada del pedido.")
        respuesta = HttpResponse()
        respuesta["HX-Refresh"] = "true"
        return respuesta

    messages.success(request, f"Llegada del pedido {pedido.cod_pedido} confirmada con éxito.")
    # Las cargas de lotes se encadenan desde la última: cada una sigue con la
    # del producto siguiente al confirmarse.
    siguiente = None
    por_cargar = []
    for item in reversed(items):
        producto = item.producto
        if not producto.es_expirable:
            continue
        producto.refresh_from_db()
        carga = solicitar_carga_de_lotes(request, producto, al_terminar=siguiente)
        if carga:
            siguiente = carga
        elif producto.unidades_por_cargar() > 0:
            por_cargar.insert(0, producto.nombre)
    for nombre in por_cargar:
        messages.warning(
            request,
            f"Las unidades de {nombre} quedan por cargar en lotes: puede cargarlas desde la "
            "pantalla de inventario.",
        )

    if siguiente:
        # HTMX sigue la redirección y muestra la primera carga de lotes.
        return redirect(siguiente)
    # HX-Refresh le pide a HTMX que recargue la pantalla, que muestra el mensaje.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta
