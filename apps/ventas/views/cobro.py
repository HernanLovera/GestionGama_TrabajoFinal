"""
El cobro con Mercado Pago — Gestión Gama.

Mientras el cliente paga, la ventana del cajero consulta el estado de la orden
cada 3 segundos. El resultado lo informa la pasarela llamando al webhook
(aviso_pasarela), que no tiene sesión: por eso cada aviso viene firmado. Con la
pasarela simulada, los botones de la simulación arman ese mismo aviso, firmado,
y lo procesan igual.
"""

import json
import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponse
from django.utils.formats import number_format
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from apps.comun.operaciones import ejecutar_operacion, operacion_realizada
from apps.usuarios.servicios import tiene_permiso

from ..auditoria import (
    antes_de_la_orden,
    confirmar_con_logs,
    despues_de_la_venta,
    fotos_de_la_venta,
)
from ..forms import AvisoPasarelaForm, OrdenCajeroForm, SimularPagoForm
from ..models import OrdenPago
from ..pasarela import firma_valida, firmar_aviso
from .registro import ROTO, sin_acceso, ventana_de_carga

registro = logging.getLogger(__name__)


def aprobar_y_anunciar(orden):
    """
    Aprueba la orden y anuncia la operación, a nombre de quien creó la orden:
    la de una venta común, como "Registro de venta" con el total; la de una
    reserva, como "Confirmación de reserva" con la reserva y la venta. Un
    rechazo (la orden ya no estaba pendiente o venció) no se anuncia; la falta
    de stock al aprobar y una falla inesperada se anuncian como no realizadas.
    Todos siguen hacia quien llamó.
    """
    if orden.reserva_id is None:
        total = number_format(orden.precio_total, 2, force_grouping=True)
        detalle = f"Total $ {total} con Mercado Pago"
        fotos = {}
        try:
            ejecutar_operacion(
                orden.usuario,
                "Registro de venta",
                detalle,
                orden.aprobar,
                antes=lambda: fotos_de_la_venta(fotos, antes_de_la_orden(orden)),
                despues=lambda venta: despues_de_la_venta(venta, fotos),
            )
        except ValidationError as error:
            if sin_stock(error):
                anunciar_falla(orden, "Registro de venta", detalle, error)
            raise
        return

    # El detalle del éxito lleva el código de la venta, que se conoce al final.
    cod_reserva = orden.reserva.cod_reserva
    try:
        # La confirmación y la venta dejan su log, juntos; los productos, como
        # estaban antes de crear la orden.
        venta = confirmar_con_logs(
            orden.usuario, orden.reserva, orden.aprobar, lambda: antes_de_la_orden(orden)
        )
    except ValidationError as error:
        if sin_stock(error):
            anunciar_falla(orden, "Confirmación de reserva", cod_reserva, error)
        raise
    except Exception as falla:
        registro.exception("No se pudo confirmar la reserva %s.", cod_reserva)
        operacion_realizada.send_robust(
            sender=None,
            usuario=orden.usuario,
            operacion="Confirmación de reserva",
            detalle=cod_reserva,
            exito=False,
            error=str(falla),
        )
        raise
    operacion_realizada.send_robust(
        sender=None,
        usuario=orden.usuario,
        operacion="Confirmación de reserva",
        detalle=f"{cod_reserva} (venta {venta.cod_venta})",
        exito=True,
        error=None,
    )


def sin_stock(error):
    """Si el rechazo de la aprobación es por falta de stock."""
    return any(e.code == "orden_sin_stock" for e in error.error_list)


def anunciar_falla(orden, operacion, detalle, error):
    """Anuncia la operación como no realizada, a nombre de quien creó la orden."""
    operacion_realizada.send_robust(
        sender=None,
        usuario=orden.usuario,
        operacion=operacion,
        detalle=detalle,
        exito=False,
        error=" ".join(error.messages),
    )


def procesar_aviso(cuerpo, firma):
    """
    Procesa un aviso de la pasarela: con la firma válida, aprueba o rechaza la
    orden. El monto y los productos salen siempre de la orden guardada, nunca
    del aviso.

    Devuelve el código de la respuesta y, si el pago no se pudo registrar por
    falta de stock, el mensaje del error (si no, None). El código es 403 si la
    firma no es válida, 400 si el aviso no tiene el formato esperado, 404 si la
    orden no existe, 500 si el registro falló de forma inesperada o por falta
    de stock (la pasarela reintenta) y 200 en los demás casos, también si la
    orden ya no estaba pendiente o venció (así la pasarela no lo reenvía).
    """
    if not firma_valida(cuerpo, firma):
        registro.warning("Aviso de la pasarela rechazado: la firma no es válida.")
        return 403, None
    try:
        datos = json.loads(cuerpo)
    except ValueError:
        return 400, None
    # Los datos del aviso se controlan con el formulario; los demás se ignoran.
    form = AvisoPasarelaForm(datos if isinstance(datos, dict) else {})
    if not form.is_valid():
        return 400, None
    estado = form.cleaned_data["estado"]
    orden = OrdenPago.objects.filter(clave_cobro=form.cleaned_data["orden"]).first()
    if orden is None:
        return 404, None

    try:
        if estado == "rechazado":
            orden.terminar(OrdenPago.Estado.RECHAZADA)
        else:
            aprobar_y_anunciar(orden)
    except ValidationError as error:
        if sin_stock(error):
            return 500, " ".join(error.messages)
        # Ya no estaba pendiente o venció: no se registra nada.
    except Exception:
        return 500, None
    return 200, None


def orden_del_cajero(request):
    """La orden de la clave recibida, si es del cajero; si no, None."""
    form = OrdenCajeroForm(request.user, request.POST)
    return form.cleaned_data["orden"] if form.is_valid() else None


def segun_el_estado(request, orden):
    """
    Lo que ve el cajero según el estado de la orden: mientras está pendiente, la
    ventana no cambia; si se aprobó, la pantalla se recarga con el éxito; si no,
    vuelve a la carga con lo cargado.
    """
    if orden.estado == OrdenPago.Estado.PENDIENTE:
        return HttpResponse(status=204)
    if orden.estado == OrdenPago.Estado.APROBADA:
        messages.success(request, f"Venta {orden.venta.cod_venta} registrada con éxito.")
        respuesta = HttpResponse()
        respuesta["HX-Refresh"] = "true"
        return respuesta
    avisos = {
        OrdenPago.Estado.RECHAZADA: "El pago fue rechazado. Reintente o elija otro método de pago.",
        OrdenPago.Estado.VENCIDA: (
            "El pago no se confirmó dentro del plazo. Reintente o elija otro método de pago."
        ),
    }
    return ventana_de_carga(
        request,
        orden.cargas_de_la_orden(),
        aviso=avisos.get(orden.estado),
        metodo_de_pago="Mercado Pago",
        comentario=orden.comentario or "",
    )


@login_required
@require_POST
def estado_cobro(request):
    """La consulta de la ventana cada 3 segundos. Vence la orden si pasó su plazo."""
    if not tiene_permiso(request.user, "ventas.registrar_venta"):
        return sin_acceso(request)
    orden = orden_del_cajero(request)
    if orden is None:
        return ventana_de_carga(request, [], aviso=ROTO)
    OrdenPago.vencer_pendientes()
    orden.refresh_from_db()
    return segun_el_estado(request, orden)


@login_required
@require_POST
def cancelar_cobro(request):
    """ "Cancelar el cobro": cancela la orden y vuelve a la carga con lo cargado."""
    if not tiene_permiso(request.user, "ventas.registrar_venta"):
        return sin_acceso(request)
    orden = orden_del_cajero(request)
    if orden is None:
        return ventana_de_carga(request, [], aviso=ROTO)
    try:
        orden.terminar(OrdenPago.Estado.CANCELADA)
    except ValidationError:
        # Ya no estaba pendiente: se responde según cómo terminó.
        orden.refresh_from_db()
    return segun_el_estado(request, orden)


@login_required
@require_POST
def simular_pago(request):
    """
    Los botones de la pasarela simulada: arman el aviso de la pasarela, lo
    firman y lo procesan igual que el webhook.
    """
    if not tiene_permiso(request.user, "ventas.registrar_venta"):
        return sin_acceso(request)
    if not settings.PASARELA_SIMULADA:
        raise Http404
    form = SimularPagoForm(request.user, request.POST)
    form.is_valid()
    if form.has_error("orden"):
        return ventana_de_carga(request, [], aviso=ROTO)
    orden = form.cleaned_data["orden"]
    resultado = form.resultado_elegido()
    cuerpo = json.dumps({"orden": str(orden.clave_cobro), "estado": resultado}).encode()
    codigo, sin_stock_mensaje = procesar_aviso(cuerpo, firmar_aviso(cuerpo))
    if codigo == 500:
        messages.error(
            request, sin_stock_mensaje or "No se pudo registrar la venta. Intente nuevamente."
        )
        respuesta = HttpResponse()
        respuesta["HX-Refresh"] = "true"
        return respuesta
    orden.refresh_from_db()
    return segun_el_estado(request, orden)


@csrf_exempt
@require_POST
def aviso_pasarela(request):
    """
    El webhook: la pasarela avisa el resultado del pago. No tiene sesión ni el
    token CSRF; en su lugar, el aviso viene firmado (encabezado X-Firma).
    """
    codigo, _ = procesar_aviso(request.body, request.headers.get("X-Firma"))
    return HttpResponse(status=codigo)
