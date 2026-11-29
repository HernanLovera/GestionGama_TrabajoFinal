"""
Confirmar y cancelar una reserva desde la pestaña de reservas — Gestión Gama.

Una dirección por paso, como la anulación de una venta:

    cancelar_reserva               GET   "Cancelar reserva": la ventana de la cancelación
    aplicar_cancelacion_reserva    POST  "Sí, cancelar": cancela la reserva
    confirmar_reserva              GET   "Confirmar": la ventana de la confirmación
    cobro_confirmacion_reserva     POST  "Aceptar": la confirmación del cobro
    volver_confirmacion_reserva    POST  "Volver": la ventana otra vez
    aplicar_confirmacion_reserva   POST  "Confirmar cobro": registra la venta
    estado_cobro_reserva           POST  Mercado Pago: la consulta del estado
    cancelar_cobro_reserva         POST  Mercado Pago: "Cancelar el cobro"
    simular_pago_reserva           POST  Mercado Pago: la pasarela simulada

La reserva es siempre la de la dirección, leída de la base; lo único que llega
del navegador son el método de pago y la casilla del cobro, controlados con
ConfirmarReservaForm, y la clave de la orden de Mercado Pago, controlada con
OrdenCajeroForm (solo la orden de esa reserva y de ese usuario).
"""

import json
import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from apps.clientes.servicios import notificar_cancelacion_reserva
from apps.comun.operaciones import ejecutar_operacion, operacion_realizada
from apps.inventario.models import formatear_decimal
from apps.usuarios.servicios import tiene_permiso

from ..auditoria import codigos, confirmar_con_logs, de_la_reserva, de_los_productos
from ..forms import ConfirmarReservaForm, OrdenCajeroForm, SimularPagoForm
from ..mercadopago import cancelar_en_mercadopago, qr_en_svg, revisar_en_mercadopago
from ..models import OrdenPago, Reserva, Venta
from ..pasarela import firmar_aviso
from .cobro import aviso_sin_registrar, procesar_aviso

PLANTILLA_CANCELAR_RESERVA = "ventas/partials/_modal_cancelar_reserva.html"
PLANTILLA_CONFIRMAR_RESERVA = "ventas/partials/_modal_confirmar_reserva.html"
# Ventana común del sistema: informa por qué no se puede seguir y solo ofrece cerrarla.
PLANTILLA_AVISO = "partials/_modal_aviso.html"


registro = logging.getLogger(__name__)


def reserva_a_gestionar(request, pk):
    """
    Controla lo que comparten los pedidos de la cancelación y de la
    confirmación: que el usuario tenga el permiso de gestionar las reservas y
    que la reserva exista, siga pendiente y no tenga un cobro con Mercado Pago
    en curso. Al cancelar o confirmar, el modelo lo vuelve a controlar.

    Devuelve la reserva y None, o None y la ventana de aviso que informa por
    qué no se puede seguir.
    """
    if not tiene_permiso(request.user, "ventas.gestionar_reservas"):
        aviso = "No tiene acceso para gestionar reservas."
    else:
        reserva = Reserva.objects.select_related("cliente").filter(pk=pk).first()
        if reserva is None:
            aviso = "La reserva no existe."
        else:
            try:
                reserva.controlar_estado()
            except ValidationError as error:
                aviso = " ".join(error.messages)
            else:
                return reserva, None
    return None, render(request, PLANTILLA_AVISO, {"aviso": aviso})


@login_required
@require_GET
def cancelar_reserva(request, pk):
    """
    El botón "Cancelar reserva" de la lista: abre la ventana con los datos de
    la reserva, sus productos y la pregunta de si está seguro. No modifica
    nada.
    """
    reserva, aviso = reserva_a_gestionar(request, pk)
    if aviso:
        return aviso

    items = list(reserva.items.order_by("pk"))
    # La cantidad sin ceros sobrantes: 2 y 2,5, no 2,00 y 2,50.
    for item in items:
        item.cantidad_texto = formatear_decimal(item.cantidad)
    return render(request, PLANTILLA_CANCELAR_RESERVA, {"reserva": reserva, "items": items})


@login_required
@require_POST
def aplicar_cancelacion_reserva(request, pk):
    """
    Botón "Sí, cancelar": cancela la reserva y anuncia la operación. Después
    recarga la pantalla, que muestra el mensaje arriba de la lista.

    Si en el medio otro usuario la canceló o la confirmó, lo informa en la
    ventana de aviso; ante una falla inesperada, recarga con el aviso de que
    no se pudo.
    """
    reserva, aviso = reserva_a_gestionar(request, pk)
    if aviso:
        return aviso

    try:
        ejecutar_operacion(
            request.user,
            "Cancelación de reserva",
            reserva.cod_reserva,
            reserva.cancelar,
            antes=lambda: de_la_reserva(reserva),
            despues=lambda _: de_la_reserva(reserva),
        )
    except ValidationError as error:
        return render(request, PLANTILLA_AVISO, {"aviso": " ".join(error.messages)})
    except Exception:
        messages.error(request, "No se pudo cancelar la reserva. Intente nuevamente.")
    else:
        messages.success(request, f"Reserva {reserva.cod_reserva} cancelada con éxito.")
        # El correo al cliente sale cuando se confirma la cancelación.
        notificar_cancelacion_reserva(reserva)

    # Recarga la pantalla de ventas (con la pestaña y los filtros que tenía),
    # que muestra el mensaje.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


# ---------------------------------------------------------------------------- confirmar


def ventana_de_confirmacion(request, reserva, form=None, con_cobro=False, aviso=None):
    """
    La ventana de la confirmación: el detalle de la reserva como su ventana de
    productos y, debajo, la elección del método de pago (Aceptar) o, con el
    cobro, la casilla de que el cobro fue efectuado (Confirmar cobro). El aviso,
    si lo hay, es el del cobro con Mercado Pago que no se pudo efectuar.
    """
    items = list(reserva.items.order_by("pk"))
    # La cantidad sin ceros sobrantes: 2 y 2,5, no 2,00 y 2,50.
    for item in items:
        item.cantidad_texto = formatear_decimal(item.cantidad)
    return render(
        request,
        PLANTILLA_CONFIRMAR_RESERVA,
        {
            "reserva": reserva,
            "items": items,
            "form": form or ConfirmarReservaForm(initial={"metodo_de_pago": "Efectivo"}),
            "con_cobro": con_cobro,
            "aviso": aviso,
        },
    )


def ventana_de_confirmacion_mp(request, reserva, orden, aviso=None):
    """
    La ventana del cobro con Mercado Pago: el detalle de la reserva y, en lugar
    de la casilla, el QR de la orden (el de Mercado Pago o, sin él, el
    simulado), que la ventana consulta cada 3 segundos. Con la pasarela
    simulada, los botones que simulan el resultado del pago. El aviso, si lo
    hay, es por qué no se pudo cancelar o simular.
    """
    items = list(reserva.items.order_by("pk"))
    # La cantidad sin ceros sobrantes: 2 y 2,5, no 2,00 y 2,50.
    for item in items:
        item.cantidad_texto = formatear_decimal(item.cantidad)
    return render(
        request,
        PLANTILLA_CONFIRMAR_RESERVA,
        {
            "reserva": reserva,
            "items": items,
            "orden": orden,
            "qr_svg": qr_en_svg(orden),
            "simulada": settings.PASARELA_SIMULADA,
            "aviso": aviso,
        },
    )


def resultado_del_cobro(request, orden, motivo=None):
    """
    Lo que se ve según el estado de la orden: mientras está pendiente, la
    ventana no cambia; si se aprobó, la pantalla se recarga con el éxito; si
    no, vuelve a la ventana de la confirmación (el método de pago), con el
    aviso del rechazo o del vencimiento, o sin aviso si se canceló. Al volver,
    la reserva se controla como al abrir la ventana.

    Si Mercado Pago confirmó el pago y la venta no se pudo registrar, vuelve a
    la ventana de la confirmación con ese aviso, sin volver a controlar la
    reserva: el cajero tiene que ver el aviso aunque la reserva ya no se pueda
    confirmar.
    """
    if orden.estado == OrdenPago.Estado.PENDIENTE:
        return HttpResponse(status=204)
    if orden.estado == OrdenPago.Estado.APROBADA:
        messages.success(
            request,
            f"Reserva {orden.reserva.cod_reserva} confirmada: venta {orden.venta.cod_venta} "
            "registrada con éxito.",
        )
        respuesta = HttpResponse()
        respuesta["HX-Refresh"] = "true"
        return respuesta
    if orden.estado == OrdenPago.Estado.SIN_REGISTRAR:
        reserva, aviso = reserva_a_gestionar(request, orden.reserva_id)
        if aviso:
            return aviso
        return ventana_de_confirmacion(request, reserva, aviso=aviso_sin_registrar(motivo))

    reserva, aviso = reserva_a_confirmar(request, orden.reserva_id)
    if aviso:
        return aviso
    avisos = {
        OrdenPago.Estado.RECHAZADA: "El pago fue rechazado. Reintente o elija otro método de pago.",
        OrdenPago.Estado.VENCIDA: (
            "El pago no se confirmó dentro del plazo. Reintente o elija otro método de pago."
        ),
    }
    return ventana_de_confirmacion(request, reserva, aviso=avisos.get(orden.estado))


def reserva_a_confirmar(request, pk):
    """
    Lo que comparten los pasos de la confirmación: el permiso, que la reserva
    exista y siga pendiente, y lo que impide confirmarla ahora (que haya quedado
    obsoleta, que entonces se cancela, o que no haya stock).

    Devuelve la reserva y None, o None y la ventana de aviso.
    """
    reserva, aviso = reserva_a_gestionar(request, pk)
    if aviso:
        return None, aviso
    try:
        reserva.controlar_confirmacion()
    except ValidationError as error:
        return None, render(request, PLANTILLA_AVISO, {"aviso": " ".join(error.messages)})
    return reserva, None


@login_required
@require_GET
def confirmar_reserva(request, pk):
    """
    El botón "Confirmar" de la lista: abre la ventana con el detalle de la
    reserva, tal como se registró, y la elección del método de pago. No
    modifica nada.

    Si el usuario ya tiene un cobro con Mercado Pago en curso de la reserva
    (por ejemplo, cerró la ventana sin cancelarlo), vuelve a la ventana de ese
    cobro.
    """
    if tiene_permiso(request.user, "ventas.gestionar_reservas"):
        OrdenPago.vencer_pendientes()
        orden = (
            OrdenPago.objects.select_related("reserva")
            .filter(reserva_id=pk, usuario=request.user, estado=OrdenPago.Estado.PENDIENTE)
            .first()
        )
        if orden is not None:
            return ventana_de_confirmacion_mp(request, orden.reserva, orden)

    reserva, aviso = reserva_a_confirmar(request, pk)
    if aviso:
        return aviso
    return ventana_de_confirmacion(request, reserva)


@login_required
@require_POST
def cobro_confirmacion_reserva(request, pk):
    """
    Botón "Aceptar": controla el método de pago. Con efectivo, muestra la
    confirmación del cobro, sin registrar nada; con Mercado Pago, crea la orden
    de pago y muestra la ventana del cobro. Si el método
    no se puede elegir, vuelve a la ventana con el error; si algo impide crear
    la orden, lo informa en la ventana de aviso; ante una falla inesperada,
    recarga con el aviso de que no se pudo.
    """
    reserva, aviso = reserva_a_confirmar(request, pk)
    if aviso:
        return aviso
    form = ConfirmarReservaForm(request.POST)
    if not form.is_valid():
        return ventana_de_confirmacion(request, reserva, form)
    if form.cleaned_data["metodo_de_pago"] != Venta.MetodoPago.MERCADO_PAGO:
        return ventana_de_confirmacion(request, reserva, form, con_cobro=True)

    try:
        orden = OrdenPago.crear_de_reserva(request.user, reserva)
    except ValidationError as error:
        if getattr(error, "code", None) == "orden_sin_mercadopago":
            # Mercado Pago no creó la orden: vuelve al método de pago con el aviso.
            return ventana_de_confirmacion(request, reserva, aviso=" ".join(error.messages))
        return render(request, PLANTILLA_AVISO, {"aviso": " ".join(error.messages)})
    except Exception as falla:
        registro.exception("No se pudo confirmar la reserva %s.", reserva.cod_reserva)
        operacion_realizada.send_robust(
            sender=None,
            usuario=request.user,
            operacion="Confirmación de reserva",
            detalle=reserva.cod_reserva,
            exito=False,
            error=str(falla),
        )
        messages.error(request, "No se pudo confirmar la reserva. Intente nuevamente.")
        respuesta = HttpResponse()
        respuesta["HX-Refresh"] = "true"
        return respuesta
    return ventana_de_confirmacion_mp(request, reserva, orden)


@login_required
@require_POST
def volver_confirmacion_reserva(request, pk):
    """Botón "Volver": la ventana de la confirmación, con el método elegido."""
    reserva, aviso = reserva_a_confirmar(request, pk)
    if aviso:
        return aviso
    form = ConfirmarReservaForm(request.POST)
    return ventana_de_confirmacion(request, reserva, form)


@login_required
@require_POST
def aplicar_confirmacion_reserva(request, pk):
    """
    Botón "Confirmar cobro": registra la venta de la reserva y la deja
    confirmada, anuncia la operación y recarga la pantalla con el mensaje. Sin
    la casilla del cobro, vuelve a pedirla; si algo lo impide, lo informa en la
    ventana de aviso; ante una falla inesperada, recarga con el aviso de que no
    se pudo.
    """
    reserva, aviso = reserva_a_confirmar(request, pk)
    if aviso:
        return aviso
    form = ConfirmarReservaForm(request.POST, con_cobro=True)
    if not form.is_valid():
        if form.has_error("metodo_de_pago"):
            return ventana_de_confirmacion(request, reserva, form)
        return ventana_de_confirmacion(request, reserva, form, con_cobro=True)

    metodo_de_pago = form.cleaned_data["metodo_de_pago"]
    try:
        # La confirmación y la venta dejan su log, juntos.
        venta = confirmar_con_logs(
            request.user,
            reserva,
            lambda: reserva.confirmar(request.user, metodo_de_pago),
            lambda: de_los_productos(codigos(reserva)),
        )
    except ValidationError as error:
        return render(request, PLANTILLA_AVISO, {"aviso": " ".join(error.messages)})
    except Exception as falla:
        registro.exception("No se pudo confirmar la reserva %s.", reserva.cod_reserva)
        operacion_realizada.send_robust(
            sender=None,
            usuario=request.user,
            operacion="Confirmación de reserva",
            detalle=reserva.cod_reserva,
            exito=False,
            error=str(falla),
        )
        messages.error(request, "No se pudo confirmar la reserva. Intente nuevamente.")
    else:
        operacion_realizada.send_robust(
            sender=None,
            usuario=request.user,
            operacion="Confirmación de reserva",
            detalle=f"{reserva.cod_reserva} (venta {venta.cod_venta})",
            exito=True,
            error=None,
        )
        messages.success(
            request,
            f"Reserva {reserva.cod_reserva} confirmada: venta {venta.cod_venta} "
            "registrada con éxito.",
        )
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


# ---------------------------------------------------------------------------- Mercado Pago


@login_required
@require_POST
def estado_cobro_reserva(request, pk):
    """La consulta de la ventana del cobro cada 3 segundos. Vence la orden si pasó su plazo."""
    if not tiene_permiso(request.user, "ventas.gestionar_reservas"):
        return render(
            request, PLANTILLA_AVISO, {"aviso": "No tiene acceso para gestionar reservas."}
        )
    form = OrdenCajeroForm(request.user, request.POST, reserva=pk)
    if not form.is_valid():
        return render(
            request, PLANTILLA_AVISO, {"aviso": "No se pudo leer el cobro de la reserva."}
        )
    orden = form.cleaned_data["orden"]
    OrdenPago.vencer_pendientes()
    orden.refresh_from_db()
    # Con Mercado Pago, se le pregunta: el pago se registra aunque el aviso del
    # webhook no llegue.
    motivo = None
    if orden.estado == OrdenPago.Estado.PENDIENTE:
        motivo = revisar_en_mercadopago(orden)
        orden.refresh_from_db()
    return resultado_del_cobro(request, orden, motivo)


@login_required
@require_POST
def cancelar_cobro_reserva(request, pk):
    """
    "Cancelar el cobro": cancela la orden y vuelve a la ventana de la
    confirmación. Con Mercado Pago, primero la cancela allá; si el cliente está
    pagando o Mercado Pago no responde, la ventana sigue en el cobro con el
    aviso.
    """
    if not tiene_permiso(request.user, "ventas.gestionar_reservas"):
        return render(
            request, PLANTILLA_AVISO, {"aviso": "No tiene acceso para gestionar reservas."}
        )
    form = OrdenCajeroForm(request.user, request.POST, reserva=pk)
    if not form.is_valid():
        return render(
            request, PLANTILLA_AVISO, {"aviso": "No se pudo leer el cobro de la reserva."}
        )
    orden = form.cleaned_data["orden"]
    aviso = cancelar_en_mercadopago(orden)
    if aviso:
        return ventana_de_confirmacion_mp(request, orden.reserva, orden, aviso)
    try:
        orden.terminar(OrdenPago.Estado.CANCELADA)
    except ValidationError:
        # Ya no estaba pendiente: se responde según cómo terminó.
        orden.refresh_from_db()
    return resultado_del_cobro(request, orden)


@login_required
@require_POST
def simular_pago_reserva(request, pk):
    """
    Los botones de la pasarela simulada: arman el aviso de la pasarela, lo
    firman y lo procesan igual que el webhook; después responden como la
    consulta del estado.
    """
    if not tiene_permiso(request.user, "ventas.gestionar_reservas"):
        return render(
            request, PLANTILLA_AVISO, {"aviso": "No tiene acceso para gestionar reservas."}
        )
    if not settings.PASARELA_SIMULADA:
        raise Http404
    form = SimularPagoForm(request.user, request.POST, reserva=pk)
    form.is_valid()
    if form.has_error("orden"):
        return render(
            request, PLANTILLA_AVISO, {"aviso": "No se pudo leer el cobro de la reserva."}
        )
    orden = form.cleaned_data["orden"]
    # Con Mercado Pago, primero se cancela allá: así nadie puede pagar el QR
    # de una orden cuyo resultado se simuló.
    aviso = cancelar_en_mercadopago(orden)
    if aviso:
        return ventana_de_confirmacion_mp(request, orden.reserva, orden, aviso)
    cuerpo = json.dumps(
        {"orden": str(orden.clave_cobro), "estado": form.resultado_elegido()}
    ).encode()
    codigo, sin_stock_mensaje = procesar_aviso(cuerpo, firmar_aviso(cuerpo))
    if codigo == 500:
        messages.error(
            request, sin_stock_mensaje or "No se pudo confirmar la reserva. Intente nuevamente."
        )
        respuesta = HttpResponse()
        respuesta["HX-Refresh"] = "true"
        return respuesta
    orden.refresh_from_db()
    return resultado_del_cobro(request, orden)
