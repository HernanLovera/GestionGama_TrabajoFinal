import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.http import HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from apps.comun.operaciones import ejecutar_operacion, operacion_realizada
from apps.usuarios.models import Usuario
from apps.usuarios.servicios import es_gerente, tiene_permiso

from ..auditoria import del_pedido
from ..forms import RechazoPedidoForm
from ..models import Pedido
from .crear import aviso

registro = logging.getLogger(__name__)

SIN_ACCESO = "No tiene acceso para confirmar pedidos."
PLANTILLA_RECHAZO = "pedidos/partials/_modal_rechazar_pedido.html"


@login_required
def confirmar_rechazo(request, pk):
    """
    Botón "Rechazar pedido": la ventana con el pedido, la razón y la
    aclaración. Todavía no cambia nada.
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
        PLANTILLA_RECHAZO,
        {
            "pedido": pedido,
            "items": pedido.items.select_related("producto").order_by("pk"),
            "form": RechazoPedidoForm(),
        },
    )


@login_required
@require_POST
def aplicar_rechazo(request, pk):
    """
    "Confirmar": rechaza el pedido con la razón y la aclaración, lo anuncia y
    recarga la pantalla con el mensaje. Si un producto del pedido sigue por
    debajo de su umbral, se lo avisa al gerente (solo a él) y le manda un
    correo en el momento; si el correo falla, el rechazo queda hecho y se avisa
    en la pantalla.
    """
    if not tiene_permiso(request.user, "pedidos.confirmar_pedido"):
        return aviso(request, SIN_ACCESO)
    pedido = Pedido.objects.select_related("proveedor").filter(pk=pk).first()
    if pedido is None:
        return aviso(request, "El pedido no existe.")
    form = RechazoPedidoForm(request.POST)
    if not form.is_valid():
        # La misma ventana, con lo elegido y escrito y sus errores.
        return render(
            request,
            PLANTILLA_RECHAZO,
            {
                "pedido": pedido,
                "items": pedido.items.select_related("producto").order_by("pk"),
                "form": form,
            },
        )

    razon = form.cleaned_data["razon"]
    try:
        ejecutar_operacion(
            request.user,
            "Rechazo de pedido",
            f"{pedido.cod_pedido} de {pedido.proveedor.nombre_proveedor}: {razon}",
            pedido.rechazar,
            razon,
            form.cleaned_data["aclaracion"],
            antes=lambda: del_pedido(pedido),
            despues=lambda _: del_pedido(pedido),
        )
    except ValidationError as error:
        # Otro usuario ya lo confirmó o lo rechazó.
        return aviso(request, error.messages[0])
    except Exception:
        messages.error(request, "No se pudo rechazar el pedido.")
        respuesta = HttpResponse()
        respuesta["HX-Refresh"] = "true"
        return respuesta

    messages.success(request, f"Pedido {pedido.cod_pedido} rechazado con éxito.")

    # La reposición no se concretó: los productos que siguen activos y por
    # debajo de su umbral mínimo (el criterio de la reposición).
    bajos = []
    for item in pedido.items.select_related("producto").order_by("pk"):
        producto = item.producto
        producto.refresh_from_db()
        if not producto.baja and producto.cant_stock < producto.umbral_minimo:
            bajos.append(f"{producto.nombre} ({producto.cod_producto})")
    if bajos:
        situacion = (
            f"{', '.join(bajos)} {'sigue' if len(bajos) == 1 else 'siguen'} por debajo de su "
            "umbral mínimo."
        )
        texto = f"El pedido {pedido.cod_pedido} fue rechazado: {situacion} Realice otro pedido."
        operacion_realizada.send_robust(
            sender=None,
            usuario=request.user,
            operacion="Reposición no concretada",
            detalle=texto,
            exito=True,
            error=None,
            solo_gerente=True,
        )
        gerente = next((u for u in Usuario.objects.all() if es_gerente(u)), None)
        if gerente is not None:
            try:
                send_mail(
                    f"Reposición no concretada: {pedido.cod_pedido}",
                    f"{texto}\n\n-Gama",
                    None,
                    [gerente.correo_usuario],
                )
            except Exception:
                registro.exception("No se pudo enviar el correo de la reposición no concretada.")
                messages.warning(request, f"No se pudo enviar el correo al gerente: {situacion}")

    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta
