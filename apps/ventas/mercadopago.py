"""
Mercado Pago — Gestión Gama.

La conexión con la API de Mercado Pago para cobrar con el QR dinámico (API de
Orders) y lo que el sistema hace con lo que Mercado Pago responde.

Los pedidos se hacen con `requests`, con el token de MERCADOPAGO_ACCESS_TOKEN y
un tiempo máximo de 10 segundos. Una falla de conexión o una respuesta de
error se informa con FallaMercadoPago; si Mercado Pago no deja cancelar porque
el cliente está pagando, con ClientePagando.

Nada de lo que dice un aviso de Mercado Pago se cree: el estado de una orden
se le pregunta siempre a Mercado Pago con el token (revisar_en_mercadopago). Si
Mercado Pago dice que está pagada y la venta no se puede registrar, la orden
queda "Sin registrar" y se avisa una sola vez: el sistema no devuelve dinero.
"""

import logging
import uuid
from decimal import Decimal, InvalidOperation

import requests
import segno
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.formats import number_format

from apps.comun.operaciones import ejecutar_operacion

from .auditoria import de_la_orden
from .models import OrdenPago

API = "https://api.mercadopago.com"
TIEMPO_MAXIMO = 10

registro = logging.getLogger(__name__)


class FallaMercadoPago(Exception):
    """Mercado Pago no respondió o respondió con un error."""


class ClientePagando(FallaMercadoPago):
    """Mercado Pago no deja cancelar la orden: el cliente está pagando."""


def pedir_a_mercadopago(metodo, ruta, cuerpo=None, consulta=None, idempotencia=None):
    """
    Hace un pedido a la API de Mercado Pago y devuelve lo que respondió (el
    JSON, como diccionario). Una falla de conexión, un tiempo agotado o una
    respuesta de error se informan con FallaMercadoPago (o ClientePagando).
    """
    encabezados = {"Authorization": f"Bearer {settings.MERCADOPAGO_ACCESS_TOKEN}"}
    if idempotencia is not None:
        encabezados["X-Idempotency-Key"] = idempotencia
    try:
        respuesta = requests.request(
            metodo,
            f"{API}{ruta}",
            json=cuerpo,
            params=consulta,
            headers=encabezados,
            timeout=TIEMPO_MAXIMO,
        )
    except requests.RequestException as falla:
        raise FallaMercadoPago(f"Mercado Pago no respondió: {falla}") from falla
    try:
        datos = respuesta.json()
    except ValueError:
        datos = {}
    if respuesta.status_code >= 400:
        errores = datos.get("errors", []) if isinstance(datos, dict) else []
        codigos = [e.get("code") for e in errores if isinstance(e, dict)]
        if "instore_order_locked_error" in codigos:
            raise ClientePagando("El cliente está pagando.")
        raise FallaMercadoPago(f"Mercado Pago respondió {respuesta.status_code}: {codigos}")
    return datos if isinstance(datos, dict) else {}


def crear_orden(orden):
    """
    Crea en Mercado Pago la orden del QR dinámico, en la caja de
    MERCADOPAGO_CAJA, con el pago que se espera por el total, con la clave de
    cobro como referencia y como clave de idempotencia (si el pedido se repite,
    Mercado Pago no crea otra) y el mismo plazo de la orden del sistema.
    Devuelve el identificador y el texto del QR.
    """
    datos = pedir_a_mercadopago(
        "POST",
        "/v1/orders",
        cuerpo={
            "type": "qr",
            "total_amount": f"{orden.precio_total:.2f}",
            "external_reference": str(orden.clave_cobro),
            "expiration_time": f"PT{settings.MERCADOPAGO_PLAZO_MINUTOS}M",
            "config": {"qr": {"external_pos_id": settings.MERCADOPAGO_CAJA, "mode": "dynamic"}},
            # El pago que se espera, por el total: Mercado Pago lo exige.
            "transactions": {"payments": [{"amount": f"{orden.precio_total:.2f}"}]},
        },
        idempotencia=str(orden.clave_cobro),
    )
    identificador = datos.get("id")
    qr = (datos.get("type_response") or {}).get("qr_data")
    if not identificador or not qr:
        raise FallaMercadoPago("Mercado Pago no devolvió la orden con su QR.")
    return identificador, qr


def consultar_orden(id_mercadopago):
    """La orden, tal como la tiene Mercado Pago."""
    return pedir_a_mercadopago("GET", f"/v1/orders/{id_mercadopago}")


def cancelar_orden(id_mercadopago):
    """Cancela la orden en Mercado Pago: solo se puede mientras espera el pago."""
    return pedir_a_mercadopago(
        "POST", f"/v1/orders/{id_mercadopago}/cancel", idempotencia=str(uuid.uuid4())
    )


def qr_en_svg(orden):
    """El QR de la orden de Mercado Pago como imagen SVG, o None si no tiene."""
    if not orden.qr_mercadopago:
        return None
    return segno.make(orden.qr_mercadopago, micro=False).svg_inline(scale=4, border=2)


# ---------------------------------------------------------------------------- lo que responde


def en_mercadopago(orden):
    """Si la orden se creó en Mercado Pago y se le puede preguntar (hay token)."""
    return bool(orden.id_mercadopago and settings.MERCADOPAGO_ACCESS_TOKEN)


def revisar_en_mercadopago(orden):
    """
    Le pregunta a Mercado Pago por la orden y actúa según lo que responde:
    pagada, la aprueba (o la deja "Sin registrar" si la venta no se puede
    registrar); cancelada o vencida, la termina igual; esperando el pago, nada.
    Si la consulta falla, no cambia nada y queda en el log.

    Devuelve el motivo si en esta revisión la orden quedó "Sin registrar"; si
    no, None. Una falla inesperada al registrar la venta sigue hacia quien
    llamó.
    """
    if not en_mercadopago(orden):
        return None
    try:
        datos = consultar_orden(orden.id_mercadopago)
    except FallaMercadoPago:
        registro.warning(
            "No se pudo consultar en Mercado Pago la orden %s.",
            orden.id_mercadopago,
            exc_info=True,
        )
        return None
    return segun_mercadopago(orden, datos)


def segun_mercadopago(orden, datos):
    """Lo que se hace con la orden según su estado en Mercado Pago (ver revisar_en_mercadopago)."""
    estado = datos.get("status")
    if estado == "processed":
        return registrar_el_pago(orden, datos)
    terminada = {
        "canceled": OrdenPago.Estado.CANCELADA,
        "expired": OrdenPago.Estado.VENCIDA,
    }
    if estado in terminada:
        try:
            orden.terminar(terminada[estado])
        except ValidationError:
            # Ya no estaba pendiente: no se cambia nada.
            pass
    return None


def registrar_el_pago(orden, datos):
    """
    Mercado Pago dice que la orden está pagada: si su referencia y su monto son
    los de la orden, la aprueba con su anuncio. Si no coinciden, o la venta no
    se puede registrar (falta stock, o la orden ya no estaba pendiente), la
    orden queda "Sin registrar". Una orden ya aprobada o ya sin registrar no
    cambia: Mercado Pago avisa más de una vez y la ventana consulta cada 3
    segundos.
    """
    from .views.cobro import aprobar_y_anunciar

    orden.refresh_from_db()
    if orden.estado in (OrdenPago.Estado.APROBADA, OrdenPago.Estado.SIN_REGISTRAR):
        return None
    try:
        monto = Decimal(str(datos.get("total_amount")))
    except (InvalidOperation, ValueError):
        monto = None
    if datos.get("external_reference") != str(orden.clave_cobro) or monto != orden.precio_total:
        return dejar_sin_registrar(orden, "El pago de Mercado Pago no coincide con la orden.")
    try:
        aprobar_y_anunciar(orden, confirmado_por_mercadopago=True)
    except ValidationError as error:
        return dejar_sin_registrar(orden, " ".join(error.messages))
    return None


def dejar_sin_registrar(orden, motivo):
    """
    Deja la orden "Sin registrar" y anuncia "Pago sin registrar" (con su log), a
    nombre del cajero que la creó, con la orden de Mercado Pago, el monto y el
    motivo. Si otra revisión ya la dejó así o la aprobó, no hace nada.
    Devuelve el motivo, o None si no cambió nada.
    """

    def cambiar():
        with transaction.atomic():
            actual = OrdenPago.objects.select_for_update().get(pk=orden.pk)
            if actual.estado in (
                OrdenPago.Estado.APROBADA,
                OrdenPago.Estado.SIN_REGISTRAR,
            ):
                raise ValidationError("La orden ya no se puede dejar sin registrar.")
            actual.estado = OrdenPago.Estado.SIN_REGISTRAR
            actual.save()
            return actual

    total = number_format(orden.precio_total, 2, force_grouping=True)
    try:
        ejecutar_operacion(
            orden.usuario,
            "Pago sin registrar",
            f"Orden de Mercado Pago {orden.id_mercadopago} por $ {total}: {motivo}",
            cambiar,
            antes=lambda: de_la_orden(OrdenPago.objects.get(pk=orden.pk)),
            despues=lambda actual: de_la_orden(actual, motivo),
        )
    except ValidationError:
        return None
    orden.refresh_from_db()
    return motivo


def antes_de_vencer(orden):
    """
    Lo que se hace con una orden de Mercado Pago cuyo plazo terminó, antes de
    vencerla: se le pregunta su estado. Si está pagada, se aprueba (o queda
    "Sin registrar"); si está cancelada o vencida allá, se termina igual. Si
    sigue esperando el pago, se cancela allá (si no se puede, Mercado Pago la
    vence sola con su mismo plazo).

    Devuelve verdadero si la orden ya quedó resuelta; falso si hay que vencerla.
    """
    if not en_mercadopago(orden):
        return False
    try:
        datos = consultar_orden(orden.id_mercadopago)
    except FallaMercadoPago:
        registro.warning(
            "No se pudo consultar en Mercado Pago la orden %s antes de vencerla.",
            orden.id_mercadopago,
            exc_info=True,
        )
        return False
    if datos.get("status") in ("processed", "canceled", "expired"):
        segun_mercadopago(orden, datos)
        return True
    try:
        cancelar_orden(orden.id_mercadopago)
    except FallaMercadoPago:
        registro.warning(
            "No se pudo cancelar en Mercado Pago la orden %s al vencerla.",
            orden.id_mercadopago,
            exc_info=True,
        )
    return False


def cancelar_en_mercadopago(orden):
    """
    Antes de cancelar o de simular el resultado, cancela la orden en Mercado
    Pago. Devuelve None si se puede seguir (se canceló allá, o ya estaba pagada
    y se aprobó); si no, el aviso para el cajero: el cliente está pagando, o
    Mercado Pago no respondió.
    """
    if not en_mercadopago(orden):
        return None
    try:
        cancelar_orden(orden.id_mercadopago)
    except ClientePagando:
        return "El cliente está pagando. Espere el resultado."
    except FallaMercadoPago:
        registro.warning(
            "No se pudo cancelar en Mercado Pago la orden %s.",
            orden.id_mercadopago,
            exc_info=True,
        )
        # Puede que ya estuviera pagada: se le pregunta.
        revisar_en_mercadopago(orden)
        orden.refresh_from_db()
        if orden.estado == OrdenPago.Estado.PENDIENTE:
            return "No se pudo comunicar con Mercado Pago. Intente nuevamente."
    return None
