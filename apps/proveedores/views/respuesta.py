"""
La página de la respuesta del proveedor: la que abre el enlace del correo de
la consulta de disponibilidad. No pide sesión: al proveedor lo identifica el
código del enlace, que se controla en cada paso.

El proveedor marca, de cada producto, si lo tiene disponible y, si lo tiene,
su precio unitario; el total lo calcula el sistema. Antes de registrar se pide
la confirmación. Cancelar no gasta el enlace.
"""

import logging
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from apps.comun.operaciones import operacion_realizada

from ..forms import RespuestaConsultaForm
from ..models import RespuestaProveedor
from .grafico import pesos

registro = logging.getLogger(__name__)

PLANTILLA_RESPUESTA = "proveedores/responder.html"
PLANTILLA_TABLA_RESPUESTA = "proveedores/partials/_tabla_respuesta.html"
PLANTILLA_MENSAJE_RESPUESTA = "proveedores/partials/_mensaje_respuesta.html"
PLANTILLA_CONFIRMAR = "inventario/partials/_modal_confirmar.html"


def productos_de(respuesta):
    """Los productos de la respuesta, en el orden de la consulta."""
    return list(respuesta.items.select_related("producto").order_by("pk"))


def pagina_de_respuesta(request, plantilla, contexto):
    """
    La página entera al abrirla; al usarla (pedido de HTMX), solo la parte que
    cambia, que reemplaza al panel de la página y cierra la confirmación si
    estaba abierta.
    """
    if not request.htmx:
        return render(request, PLANTILLA_RESPUESTA, {**contexto, "parte": plantilla})
    respuesta = render(request, plantilla, {**contexto, "cerrar_confirmacion": True})
    respuesta["HX-Retarget"] = "#respuesta"
    respuesta["HX-Reswap"] = "outerHTML"
    return respuesta


def mensaje_de_respuesta(request, mensaje, nombre=None, despues=""):
    """
    El panel con solo un mensaje: el del enlace, el de la respuesta registrada o
    el de Cancelar.
    """
    return pagina_de_respuesta(
        request,
        PLANTILLA_MENSAJE_RESPUESTA,
        {"mensaje": mensaje, "nombre": nombre, "despues": despues},
    )


def tabla_de_respuesta(request, codigo, respuesta, form, aviso_general=None):
    """
    El panel con la consulta y la tabla de sus productos. Con el formulario
    enviado, conserva lo marcado y los precios escritos, con sus errores; el
    total de cada fila se muestra solo si está marcada "Sí" y su precio se
    puede leer (si no, "—").
    """
    filas = []
    total = Decimal("0")
    for item in form.productos:
        codigo_producto = item.producto.cod_producto
        marca = form[f"disponible_{codigo_producto}"].value() if form.is_bound else None
        precio = (form[f"precio_{codigo_producto}"].value() or "") if form.is_bound else ""
        total_fila = None
        if marca == "si":
            try:
                unitario = Decimal(precio)
                if unitario.is_finite() and unitario > 0:
                    total_fila = unitario * item.cant_solicitada
            except InvalidOperation:
                pass
        if total_fila is not None:
            total += total_fila
        filas.append(
            {
                "codigo": codigo_producto,
                "producto": f"{item.producto.nombre} ({codigo_producto})",
                "cantidad": item.cant_solicitada,
                "marca": marca,
                "precio": precio,
                "total": pesos(total_fila) if total_fila is not None else "—",
                "errores": form.errors.get(f"disponible_{codigo_producto}", [])
                + form.errors.get(f"precio_{codigo_producto}", []),
            }
        )
    errores_generales = list(form.non_field_errors())
    if aviso_general:
        errores_generales.append(aviso_general)
    consulta = respuesta.consulta
    vence = timezone.localtime(consulta.fecha_hora_expiracion)
    return pagina_de_respuesta(
        request,
        PLANTILLA_TABLA_RESPUESTA,
        {
            "codigo": codigo,
            "cod_consulta": consulta.cod_consulta,
            "proveedor": respuesta.proveedor.nombre_proveedor,
            "mensaje": consulta.mensaje,
            "vence": f"{vence:%d/%m/%Y} a las {vence:%H:%M}",
            "filas": filas,
            "total": pesos(total),
            "errores_generales": errores_generales,
        },
    )


def anunciar(respuesta, exito, error=None):
    """Anuncia la respuesta del proveedor, sin usuario: la hace el proveedor."""
    operacion_realizada.send_robust(
        sender=None,
        usuario=None,
        operacion="Respuesta de consulta",
        detalle=f"{respuesta.consulta.cod_consulta} de {respuesta.proveedor.nombre_proveedor}",
        exito=exito,
        error=error,
    )


@require_GET
def responder_consulta(request, codigo):
    """
    Abre el enlace: muestra la consulta y la tabla de sus productos. Abrirla
    no registra ni gasta nada. Si el enlace no se puede usar, muestra solo por
    qué.
    """
    try:
        respuesta = RespuestaProveedor.abrir(codigo)
    except ValidationError as error:
        return mensaje_de_respuesta(request, error.messages[0])
    return tabla_de_respuesta(
        request, codigo, respuesta, RespuestaConsultaForm(productos_de(respuesta))
    )


@require_POST
def confirmar_respuesta(request, codigo):
    """
    Botón "Enviar respuesta": valida lo marcado y, si está bien, pregunta si
    está seguro de enviar la respuesta, con los productos disponibles y el
    total. Todavía no registra nada. Si algo no es válido, vuelve a mostrar la
    tabla con los errores.
    """
    try:
        respuesta = RespuestaProveedor.abrir(codigo)
    except ValidationError as error:
        return mensaje_de_respuesta(request, error.messages[0])

    productos = productos_de(respuesta)
    form = RespuestaConsultaForm(productos, request.POST)
    if not form.is_valid():
        return tabla_de_respuesta(request, codigo, respuesta, form)

    items = form.cleaned_data["items"]
    cantidades = {item.producto.cod_producto: item.cant_solicitada for item in productos}
    disponibles = {cod: precio for cod, (hay, precio) in items.items() if hay}
    if disponibles:
        total = sum(precio * cantidades[cod] for cod, precio in disponibles.items())
        detalle = (
            f"{len(disponibles)} de {len(productos)} productos disponibles — Total: {pesos(total)}"
        )
    else:
        detalle = "Sin productos disponibles"
    # Los datos validados viajan como campos ocultos hasta "Aceptar".
    datos = []
    for cod, (hay, precio) in items.items():
        datos.append((f"disponible_{cod}", "si" if hay else "no"))
        if hay:
            datos.append((f"precio_{cod}", f"{precio:.2f}"))
    confirmacion = render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": (
                "¿Estás seguro de que querés enviar la respuesta? Después no se puede modificar."
            ),
            "detalle": detalle,
            "url_aplicar": reverse("proveedores:aplicar_respuesta", args=[codigo]),
            "datos": datos,
            "mensaje_carga": "Registrando la respuesta",
        },
    )
    # La confirmación se abre sobre la tabla, en el contenedor de las ventanas.
    confirmacion["HX-Retarget"] = "#modal-contenedor"
    confirmacion["HX-Reswap"] = "innerHTML"
    return confirmacion


@require_POST
def aplicar_respuesta(request, codigo):
    """
    Botón "Aceptar" de la confirmación: vuelve a validar todo con los datos de
    este momento, registra la respuesta (que gasta el enlace) y la anuncia.
    Muestra el mensaje de la respuesta registrada.

    Si el enlace ya no se puede usar, muestra solo por qué; si los datos no son
    válidos, la tabla con los errores. Una falla inesperada no registra nada
    ni gasta el enlace: se informa en la tabla y se anuncia.
    """
    try:
        respuesta = RespuestaProveedor.abrir(codigo)
    except ValidationError as error:
        return mensaje_de_respuesta(request, error.messages[0])

    form = RespuestaConsultaForm(productos_de(respuesta), request.POST)
    if not form.is_valid():
        return tabla_de_respuesta(request, codigo, respuesta, form)

    try:
        RespuestaProveedor.responder(codigo, form.cleaned_data["items"])
    except ValidationError as error:
        if getattr(error, "code", None) == "enlace":
            return mensaje_de_respuesta(request, error.messages[0])
        return tabla_de_respuesta(
            request, codigo, respuesta, form, aviso_general=" ".join(error.messages)
        )
    except Exception as falla:
        registro.exception("No se pudo registrar la respuesta del enlace.")
        anunciar(respuesta, exito=False, error=str(falla))
        return tabla_de_respuesta(
            request,
            codigo,
            respuesta,
            form,
            aviso_general="No se pudo registrar la respuesta. Intentá nuevamente.",
        )

    anunciar(respuesta, exito=True)
    return mensaje_de_respuesta(
        request,
        f"Tu respuesta a la consulta {respuesta.consulta.cod_consulta} quedó registrada. Gracias.",
        nombre=respuesta.proveedor.nombre_proveedor,
        despues="Ya podés cerrar esta pestaña",
    )


@require_GET
def cancelar_respuesta(request, codigo):
    """
    Botón "Cancelar": no registra nada ni gasta el enlace (el sistema no puede
    saber cuándo el proveedor cierra la pestaña, así que gastarlo por cancelar
    no tendría sentido). Informa hasta cuándo se puede volver a usar.
    """
    try:
        respuesta = RespuestaProveedor.abrir(codigo)
    except ValidationError as error:
        return mensaje_de_respuesta(request, error.messages[0])
    vence = timezone.localtime(respuesta.consulta.fecha_hora_expiracion)
    return mensaje_de_respuesta(
        request,
        "No se envió ninguna respuesta. Podés volver a usar el enlace hasta el "
        f"{vence:%d/%m/%Y} a las {vence:%H:%M}.",
        despues="Ya podés cerrar esta pestaña",
    )
