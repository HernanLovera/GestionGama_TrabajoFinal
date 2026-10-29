import json
import uuid
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core import signing
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import render
from django.utils.formats import number_format
from django.views.decorators.http import require_POST

from apps.comun.operaciones import ejecutar_operacion
from apps.inventario.models import formatear_decimal
from apps.usuarios.servicios import tiene_permiso

from ..models import ItemVenta, Venta

PLANTILLA_CARGA = "ventas/partials/_modal_registrar_venta.html"
PLANTILLA_CONFIRMACION = "ventas/partials/_modal_confirmar_venta.html"
PLANTILLA_CANCELAR = "ventas/partials/_modal_cancelar_venta.html"
# Ventana común del sistema: informa por qué no se puede seguir y solo ofrece cerrarla.
PLANTILLA_AVISO = "partials/_modal_aviso.html"

# El comprobante que se confirma viaja firmado por el servidor.
FIRMA = "ventas.cobro"

# Los datos de cada item que viajan en el comprobante firmado: los que se
# comparan al registrar.
CAMPOS = (
    "producto_id",
    "descuento_id",
    "nombre_producto",
    "cod_producto",
    "tipo_producto",
    "cantidad",
    "precio_unit",
    "porcentaje_desc",
    "sub_total",
    "descuento_monto",
    "precio_total",
)


def leer_cargas(texto):
    """
    Lo cargado que reenvía la ventana: una lista de pares [código, cantidad],
    con la cantidad como texto. Devuelve la lista de pares (código, Decimal), o
    None si no tiene ese formato (llegó roto o alterado).
    """
    try:
        datos = json.loads(texto or "[]")
    except ValueError:
        return None
    if not isinstance(datos, list):
        return None
    cargas = []
    for renglon in datos:
        if not (
            isinstance(renglon, list)
            and len(renglon) == 2
            and all(isinstance(dato, str) for dato in renglon)
        ):
            return None
        try:
            cantidad = Decimal(renglon[1])
        except InvalidOperation:
            return None
        if not cantidad.is_finite():
            return None
        cargas.append((renglon[0], cantidad))
    return cargas


def ventana_de_carga(request, cargas, errores=(), aviso=None):
    """
    La ventana de la carga con lo cargado armado de nuevo. Si lo cargado ya no
    se puede armar (por ejemplo, otro vendió el stock), muestra esos errores.
    """
    venta, items = None, []
    errores = list(errores)
    if cargas:
        try:
            venta, items = Venta.armar(cargas)
        except ValidationError as error:
            # Sin repetir el error que ya se informa (por ejemplo, el de stock).
            errores += [mensaje for mensaje in error.messages if mensaje not in errores]
    for item in items:
        item.cantidad_texto = formatear_decimal(item.cantidad)
    return render(
        request,
        PLANTILLA_CARGA,
        {
            "cargas": json.dumps([[codigo, str(cantidad)] for codigo, cantidad in cargas]),
            "hay_cargas": bool(cargas),
            "venta": venta,
            "items": items,
            "metodo_de_pago": request.POST.get("metodo_de_pago", "Efectivo"),
            "comentario": request.POST.get("comentario", ""),
            "errores": errores,
            "aviso": aviso,
        },
    )


def ventana_de_confirmacion(request, cargas, metodo_de_pago, comentario, errores=(), aviso=None):
    """
    La confirmación del cobro: arma la venta, genera la clave de cobro y firma
    el comprobante que se va a registrar.
    """
    venta, items = Venta.armar(cargas)
    texto_cargas = json.dumps([[codigo, str(cantidad)] for codigo, cantidad in cargas])
    comprobante = signing.dumps(
        {
            "clave_cobro": str(uuid.uuid4()),
            "metodo_de_pago": metodo_de_pago,
            "comentario": comentario,
            "cargas": texto_cargas,
            "items": [{campo: str(getattr(item, campo)) for campo in CAMPOS} for item in items],
        },
        salt=FIRMA,
    )
    for item in items:
        item.cantidad_texto = formatear_decimal(item.cantidad)
    return render(
        request,
        PLANTILLA_CONFIRMACION,
        {
            "venta": venta,
            "items": items,
            "cargas": texto_cargas,
            "metodo_de_pago": metodo_de_pago,
            "comentario": comentario,
            "comprobante": comprobante,
            "errores": list(errores),
            "aviso": aviso,
        },
    )


def sin_acceso(request):
    return render(request, PLANTILLA_AVISO, {"aviso": "No tiene acceso para registrar ventas."})


ROTO = "No se pudo leer la venta en curso. Cárguela de nuevo."


@login_required
def registrar_venta(request):
    """El botón "Registrar venta": la ventana de la carga, vacía."""
    if not tiene_permiso(request.user, "ventas.registrar_venta"):
        return sin_acceso(request)
    return ventana_de_carga(request, [])


@login_required
@require_POST
def agregar_producto(request):
    """
    "Agregar" (o Enter en el código, que es lo que hace el escáner): suma la
    cantidad al producto. Si no se puede agregar, informa el error y lo cargado
    antes queda igual.
    """
    if not tiene_permiso(request.user, "ventas.registrar_venta"):
        return sin_acceso(request)
    cargas = leer_cargas(request.POST.get("cargas"))
    if cargas is None:
        return ventana_de_carga(request, [], aviso=ROTO)

    codigo = request.POST.get("codigo", "").strip()
    if not codigo:
        return ventana_de_carga(request, cargas, ["Ingrese el código del producto."])
    try:
        cantidad = Decimal(request.POST.get("cantidad", "").replace(",", "."))
    except InvalidOperation:
        return ventana_de_carga(request, cargas, ["La cantidad debe ser un número."])

    nuevas = dict(cargas)
    nuevas[codigo] = nuevas.get(codigo, Decimal("0")) + cantidad
    try:
        # Primero lo que se agrega, solo (el producto y la cantidad: sumada a
        # lo cargado, una cantidad inválida podría pasar inadvertida), y después
        # todo junto, por el stock.
        Venta.armar([(codigo, cantidad)])
        Venta.armar(list(nuevas.items()))
    except ValidationError as error:
        return ventana_de_carga(request, cargas, error.messages)
    return ventana_de_carga(request, list(nuevas.items()))


@login_required
@require_POST
def quitar_producto(request):
    """El botón de un renglón: quita el producto completo, aunque esté en dos renglones."""
    if not tiene_permiso(request.user, "ventas.registrar_venta"):
        return sin_acceso(request)
    cargas = leer_cargas(request.POST.get("cargas"))
    if cargas is None:
        return ventana_de_carga(request, [], aviso=ROTO)
    codigo = request.POST.get("codigo", "")
    return ventana_de_carga(request, [carga for carga in cargas if carga[0] != codigo])


@login_required
@require_POST
def confirmar_venta(request):
    """
    "Confirmar venta": controla lo cargado, el método de pago y el comentario.
    Si está todo bien, muestra la confirmación del cobro; si no, vuelve a la
    carga con los errores.
    """
    if not tiene_permiso(request.user, "ventas.registrar_venta"):
        return sin_acceso(request)
    cargas = leer_cargas(request.POST.get("cargas"))
    if cargas is None:
        return ventana_de_carga(request, [], aviso=ROTO)

    metodo_de_pago = request.POST.get("metodo_de_pago", "")
    comentario = request.POST.get("comentario", "")
    errores = []
    if not cargas:
        errores.append("Cargue al menos un producto.")
    if metodo_de_pago == Venta.MetodoPago.MERCADO_PAGO:
        errores.append("Mercado Pago todavía no está disponible.")
    elif metodo_de_pago not in Venta.MetodoPago.values:
        errores.append("Seleccione un método de pago.")
    if len(comentario) > 200:
        errores.append("El comentario admite hasta 200 caracteres.")
    if errores:
        return ventana_de_carga(request, cargas, errores)

    try:
        return ventana_de_confirmacion(request, cargas, metodo_de_pago, comentario)
    except ValidationError as error:
        return ventana_de_carga(request, cargas, error.messages)


@login_required
@require_POST
def volver_venta(request):
    """ "Volver" (desde la confirmación o desde cancelar): regresa a la carga."""
    if not tiene_permiso(request.user, "ventas.registrar_venta"):
        return sin_acceso(request)
    cargas = leer_cargas(request.POST.get("cargas"))
    if cargas is None:
        return ventana_de_carga(request, [], aviso=ROTO)
    return ventana_de_carga(request, cargas)


@login_required
@require_POST
def cancelar_venta(request):
    """ "Cancelar" con productos cargados: pregunta, porque se van a perder."""
    if not tiene_permiso(request.user, "ventas.registrar_venta"):
        return sin_acceso(request)
    cargas = leer_cargas(request.POST.get("cargas"))
    if cargas is None:
        return ventana_de_carga(request, [], aviso=ROTO)
    return render(
        request,
        PLANTILLA_CANCELAR,
        {
            "cargas": json.dumps([[codigo, str(cantidad)] for codigo, cantidad in cargas]),
            "metodo_de_pago": request.POST.get("metodo_de_pago", "Efectivo"),
            "comentario": request.POST.get("comentario", ""),
        },
    )


@login_required
@require_POST
def cobrar_venta(request):
    """
    Confirmar el cobro: registra la venta del comprobante firmado. Exige la
    casilla del cobro. Si la venta cambió, muestra el comprobante nuevo; si ya
    no se puede armar, vuelve a la carga con el error. El mismo cobro enviado
    dos veces registra una sola venta.
    """
    if not tiene_permiso(request.user, "ventas.registrar_venta"):
        return sin_acceso(request)
    firmado = request.POST.get("comprobante", "")
    try:
        # El comprobante vence a la hora de mostrarse la confirmación.
        datos = signing.loads(firmado, salt=FIRMA, max_age=3600)
    except signing.SignatureExpired:
        datos = signing.loads(firmado, salt=FIRMA)
        return ventana_de_carga(
            request,
            leer_cargas(datos["cargas"]) or [],
            aviso="La confirmación venció. Confírmela de nuevo.",
        )
    except signing.BadSignature:
        return ventana_de_carga(request, [], aviso=ROTO)

    cargas = leer_cargas(datos["cargas"]) or []
    metodo_de_pago, comentario = datos["metodo_de_pago"], datos["comentario"]
    clave_cobro = uuid.UUID(datos["clave_cobro"])

    # El mismo cobro ya registrado (un doble clic): no se vuelve a registrar ni
    # a anunciar; el primer pedido ya dejó el mensaje de éxito.
    if Venta.objects.filter(clave_cobro=clave_cobro).exists():
        respuesta = HttpResponse()
        respuesta["HX-Refresh"] = "true"
        return respuesta

    if not request.POST.get("cobro_efectuado"):
        return ventana_de_confirmacion(
            request, cargas, metodo_de_pago, comentario, ["Confirme que el cobro fue efectuado."]
        )

    items = [
        ItemVenta(
            producto_id=int(item["producto_id"]),
            descuento_id=None if item["descuento_id"] == "None" else int(item["descuento_id"]),
            nombre_producto=item["nombre_producto"],
            cod_producto=item["cod_producto"],
            tipo_producto=item["tipo_producto"],
            cantidad=Decimal(item["cantidad"]),
            precio_unit=Decimal(item["precio_unit"]),
            porcentaje_desc=int(item["porcentaje_desc"]),
            sub_total=Decimal(item["sub_total"]),
            descuento_monto=Decimal(item["descuento_monto"]),
            precio_total=Decimal(item["precio_total"]),
        )
        for item in datos["items"]
    ]
    total = sum((item.precio_total for item in items), Decimal("0"))
    detalle = f"Total $ {number_format(total, 2, force_grouping=True)} en efectivo"
    try:
        venta = ejecutar_operacion(
            request.user,
            "Registro de venta",
            detalle,
            Venta.registrar,
            request.user,
            items,
            metodo_de_pago,
            comentario,
            clave_cobro=clave_cobro,
        )
    except ValidationError as error:
        # La venta cambió: un error general con su código. Los errores de un
        # producto (por ejemplo, el stock) vienen por su código de producto.
        if not hasattr(error, "error_dict") and [e.code for e in error.error_list] == [
            "venta_cambiada"
        ]:
            try:
                return ventana_de_confirmacion(
                    request, cargas, metodo_de_pago, comentario, aviso=error.messages[0]
                )
            except ValidationError as cambio:
                return ventana_de_carga(request, cargas, cambio.messages)
        return ventana_de_carga(request, cargas, error.messages)
    except Exception:
        messages.error(request, "No se pudo registrar la venta. Intente nuevamente.")
    else:
        messages.success(request, f"Venta {venta.cod_venta} registrada con éxito.")

    # HX-Refresh le pide a HTMX que recargue la pantalla, que muestra el
    # mensaje arriba de la lista.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta
