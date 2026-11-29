import json
import uuid
from decimal import Decimal

from django.conf import settings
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

from ..auditoria import de_los_productos, despues_de_la_venta, fotos_de_la_venta
from ..forms import (
    FIRMA,
    ROTO,
    AgregarProductoForm,
    CargasForm,
    CobroForm,
    ConfirmarVentaForm,
    MetodoYComentarioForm,
    QuitarProductoForm,
    leer_cargas,
)
from ..mercadopago import qr_en_svg
from ..models import CAMPOS_ITEM, ItemVenta, OrdenPago, Venta

PLANTILLA_CARGA = "ventas/partials/_modal_registrar_venta.html"
PLANTILLA_CONFIRMACION = "ventas/partials/_modal_confirmar_venta.html"
PLANTILLA_CANCELAR = "ventas/partials/_modal_cancelar_venta.html"
# Ventana común del sistema: informa por qué no se puede seguir y solo ofrece cerrarla.
PLANTILLA_AVISO = "partials/_modal_aviso.html"


def ventana_de_carga(
    request,
    cargas,
    form_agregar_producto=None,
    form_confirmar_venta=None,
    errores=(),
    aviso=None,
    metodo_de_pago=None,
    comentario=None,
):
    """
    La ventana de la carga con lo cargado armado de nuevo y sus dos
    formularios. Si lo cargado ya no se puede armar (por ejemplo, otro vendió
    el stock) o el registro lo rechazó (los errores), el formulario de
    confirmar la venta lo informa en lo cargado. El método de pago y el
    comentario son los que se indiquen, ya controlados (por defecto, efectivo y
    sin comentario).
    """
    if form_agregar_producto is None:
        form_agregar_producto = AgregarProductoForm()
    texto_cargas = json.dumps([[codigo, str(cantidad)] for codigo, cantidad in cargas])
    venta, items, armada = None, [], True
    if cargas:
        try:
            venta, items = Venta.armar(cargas)
        except ValidationError:
            armada = False
    for item in items:
        item.cantidad_texto = formatear_decimal(item.cantidad)

    if form_confirmar_venta is None:
        datos = {
            "cargas": texto_cargas,
            "metodo_de_pago": metodo_de_pago or Venta.MetodoPago.EFECTIVO,
            "comentario": comentario or "",
        }
        if armada and not errores:
            form_confirmar_venta = ConfirmarVentaForm(initial=datos)
        else:
            # Controlarlo deja en lo cargado por qué ya no se puede armar; lo
            # que rechazó el registro se suma sin repetir lo que ya informa.
            form_confirmar_venta = ConfirmarVentaForm(datos)
            form_confirmar_venta.is_valid()
            informados = form_confirmar_venta.errors.get("cargas", [])
            for mensaje in errores:
                if mensaje not in informados:
                    form_confirmar_venta.add_error("cargas", mensaje)

    return render(
        request,
        PLANTILLA_CARGA,
        {
            "cargas": texto_cargas,
            "hay_cargas": bool(cargas),
            "venta": venta,
            "items": items,
            "form_agregar_producto": form_agregar_producto,
            "form_confirmar_venta": form_confirmar_venta,
            "aviso": aviso,
        },
    )


def ventana_de_cobro(request, orden, aviso=None):
    """
    La espera del pago con Mercado Pago: el resumen de la orden y el QR (el de
    Mercado Pago o, sin él, el simulado), con la consulta del estado cada 3
    segundos. El aviso, si lo hay, es por qué no se pudo cancelar o simular.
    """
    items = orden.items_de_la_orden()
    for item in items:
        item.cantidad_texto = formatear_decimal(item.cantidad)
    subtotal = sum((item.sub_total for item in items), Decimal("0"))
    return render(
        request,
        PLANTILLA_CONFIRMACION,
        {
            # Los importes de la orden, sin guardar: solo para mostrarlos.
            "venta": Venta(
                subtotal=subtotal,
                descuento_total=subtotal - orden.precio_total,
                precio_total=orden.precio_total,
            ),
            "items": items,
            "metodo_de_pago": Venta.MetodoPago.MERCADO_PAGO,
            "comentario": orden.comentario or "",
            "orden": orden,
            "qr_svg": qr_en_svg(orden),
            "simulada": settings.PASARELA_SIMULADA,
            "aviso": aviso,
        },
    )


def ventana_de_confirmacion(
    request, cargas, metodo_de_pago, comentario, form_cobro=None, aviso=None
):
    """
    La confirmación del cobro: arma la venta, genera la clave de cobro y firma
    el comprobante que se va a registrar. El formulario del cobro trae el
    error de la casilla, si se envió sin marcarla.
    """
    if form_cobro is None:
        form_cobro = CobroForm()
    venta, items = Venta.armar(cargas)
    texto_cargas = json.dumps([[codigo, str(cantidad)] for codigo, cantidad in cargas])
    comprobante = signing.dumps(
        {
            "clave_cobro": str(uuid.uuid4()),
            "metodo_de_pago": metodo_de_pago,
            "comentario": comentario,
            "cargas": texto_cargas,
            "items": [
                {campo: str(getattr(item, campo)) for campo in CAMPOS_ITEM} for item in items
            ],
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
            "form_cobro": form_cobro,
            "aviso": aviso,
        },
    )


def sin_acceso(request):
    return render(request, PLANTILLA_AVISO, {"aviso": "No tiene acceso para registrar ventas."})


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
    cantidad al producto. Si no se puede agregar, informa el error en su campo
    y lo cargado antes queda igual.
    """
    if not tiene_permiso(request.user, "ventas.registrar_venta"):
        return sin_acceso(request)
    form = AgregarProductoForm(request.POST)
    mostrados = MetodoYComentarioForm(request.POST).valores()
    if form.has_error("cargas", "rotas"):
        return ventana_de_carga(request, [], aviso=ROTO, **mostrados)
    if not form.is_valid():
        return ventana_de_carga(
            request, form.cleaned_data["cargas"], form_agregar_producto=form, **mostrados
        )
    return ventana_de_carga(request, form.cleaned_data["cargas"], **mostrados)


@login_required
@require_POST
def quitar_producto(request):
    """El botón de un renglón: quita el producto completo, aunque esté en dos renglones."""
    if not tiene_permiso(request.user, "ventas.registrar_venta"):
        return sin_acceso(request)
    form = QuitarProductoForm(request.POST)
    mostrados = MetodoYComentarioForm(request.POST).valores()
    if form.has_error("cargas"):
        return ventana_de_carga(request, [], aviso=ROTO, **mostrados)
    # Un código que no se pudo validar no quita nada.
    codigo = form.cleaned_data.get("codigo")
    cargas = [carga for carga in form.cleaned_data["cargas"] if carga[0] != codigo]
    return ventana_de_carga(request, cargas, **mostrados)


@login_required
@require_POST
def confirmar_venta(request):
    """
    "Confirmar venta": si lo cargado, el método de pago y el comentario están
    bien, muestra la confirmación del cobro (con Mercado Pago, crea la orden);
    si no, vuelve a la carga con cada error en su campo.
    """
    if not tiene_permiso(request.user, "ventas.registrar_venta"):
        return sin_acceso(request)
    form = ConfirmarVentaForm(request.POST)
    if form.has_error("cargas", "rotas"):
        return ventana_de_carga(request, [], aviso=ROTO)
    if not form.is_valid():
        # Un error en lo cargado lo saca de lo validado: se muestra lo cargado
        # que el formulario leyó y controló.
        return ventana_de_carga(request, form.cargas_leidas, form_confirmar_venta=form)

    cargas = form.cleaned_data["cargas"]
    metodo_de_pago = form.cleaned_data["metodo_de_pago"]
    comentario = form.cleaned_data["comentario"]
    try:
        if metodo_de_pago == Venta.MetodoPago.MERCADO_PAGO:
            # Con Mercado Pago, confirmar crea la orden de pago y aparta el stock.
            return ventana_de_cobro(request, OrdenPago.crear(request.user, cargas, comentario))
        return ventana_de_confirmacion(request, cargas, metodo_de_pago, comentario)
    except ValidationError as error:
        # Los errores de stock vienen por producto (sin lista): solo la falla de
        # Mercado Pago es un error suelto con su código.
        if getattr(error, "code", None) == "orden_sin_mercadopago":
            # Mercado Pago no creó la orden: vuelve a la carga con el aviso.
            return ventana_de_carga(
                request,
                cargas,
                aviso=" ".join(error.messages),
                metodo_de_pago=metodo_de_pago,
                comentario=comentario,
            )
        # Otro vendió el stock entre el control y la operación.
        for mensaje in error.messages:
            form.add_error("cargas", mensaje)
        return ventana_de_carga(request, cargas, form_confirmar_venta=form)


@login_required
@require_POST
def volver_venta(request):
    """ "Volver" (desde la confirmación o desde cancelar): regresa a la carga."""
    if not tiene_permiso(request.user, "ventas.registrar_venta"):
        return sin_acceso(request)
    form = CargasForm(request.POST)
    mostrados = MetodoYComentarioForm(request.POST).valores()
    if not form.is_valid():
        return ventana_de_carga(request, [], aviso=ROTO, **mostrados)
    return ventana_de_carga(request, form.cleaned_data["cargas"], **mostrados)


@login_required
@require_POST
def cancelar_venta(request):
    """ "Cancelar" con productos cargados: pregunta, porque se van a perder."""
    if not tiene_permiso(request.user, "ventas.registrar_venta"):
        return sin_acceso(request)
    form = CargasForm(request.POST)
    mostrados = MetodoYComentarioForm(request.POST).valores()
    if not form.is_valid():
        return ventana_de_carga(request, [], aviso=ROTO, **mostrados)
    cargas = form.cleaned_data["cargas"]
    return render(
        request,
        PLANTILLA_CANCELAR,
        {
            "cargas": json.dumps([[codigo, str(cantidad)] for codigo, cantidad in cargas]),
            **mostrados,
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
    form = CobroForm(request.POST)
    if form.has_error("comprobante", "rotas"):
        return ventana_de_carga(request, [], aviso=ROTO)
    if form.has_error("comprobante", "vencida"):
        # La firma es del servidor pero pasó la hora: se vuelve a la carga con
        # lo cargado y el comentario del comprobante, que el formulario guardó
        # aparte. El método es efectivo: el comprobante es solo de ese cobro.
        vencido = form.comprobante_vencido
        return ventana_de_carga(
            request,
            leer_cargas(vencido["cargas"]) or [],
            aviso=form.errors["comprobante"][0],
            comentario=vencido["comentario"],
        )

    datos = form.cleaned_data["comprobante"]
    cargas = leer_cargas(datos["cargas"]) or []
    metodo_de_pago, comentario = datos["metodo_de_pago"], datos["comentario"]
    clave_cobro = uuid.UUID(datos["clave_cobro"])

    # El mismo cobro ya registrado (un doble clic): no se vuelve a registrar ni
    # a anunciar; el primer pedido ya dejó el mensaje de éxito.
    if Venta.objects.filter(clave_cobro=clave_cobro).exists():
        respuesta = HttpResponse()
        respuesta["HX-Refresh"] = "true"
        return respuesta

    if not form.is_valid():
        return ventana_de_confirmacion(request, cargas, metodo_de_pago, comentario, form_cobro=form)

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
    vendidos = list(dict.fromkeys(item.cod_producto for item in items))
    fotos = {}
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
            antes=lambda: fotos_de_la_venta(fotos, de_los_productos(vendidos)),
            despues=lambda venta: despues_de_la_venta(venta, fotos),
        )
    except ValidationError as error:
        # La venta cambió: un error general con su código. Los errores de un
        # producto (por ejemplo, el stock) vienen por su código de producto y
        # se informan en lo cargado.
        if not hasattr(error, "error_dict") and [e.code for e in error.error_list] == [
            "venta_cambiada"
        ]:
            try:
                return ventana_de_confirmacion(
                    request, cargas, metodo_de_pago, comentario, aviso=error.messages[0]
                )
            except ValidationError as cambio:
                return ventana_de_carga(request, cargas, errores=cambio.messages)
        return ventana_de_carga(request, cargas, errores=error.messages)
    except Exception:
        messages.error(request, "No se pudo registrar la venta. Intente nuevamente.")
    else:
        messages.success(request, f"Venta {venta.cod_venta} registrada con éxito.")

    # HX-Refresh le pide a HTMX que recargue la pantalla, que muestra el
    # mensaje arriba de la lista.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta
