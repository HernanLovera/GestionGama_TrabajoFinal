"""
Anular una venta desde la pantalla — Gestión Gama.

Una dirección por paso, como fraccionar un producto:

    anular_venta          GET   el botón de la lista: la ventana de la anulación
    confirmar_anulacion   POST  "Aceptar": pide la confirmación
    volver_anulacion      POST  "Volver" de la confirmación: la ventana otra vez
    aplicar_anulacion     POST  "Sí, anular": anula la venta

La razón y las notas las controla AnularVentaForm: las vistas usan solo lo que
el formulario validó.
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from apps.comun.operaciones import ejecutar_operacion
from apps.inventario.models import formatear_decimal
from apps.usuarios.servicios import tiene_permiso

from ..auditoria import de_la_venta
from ..forms import AnularVentaForm
from ..models import Venta

PLANTILLA_ANULAR = "ventas/partials/_modal_anular_venta.html"
PLANTILLA_CONFIRMAR_ANULACION = "ventas/partials/_modal_confirmar_anulacion.html"
# Ventana común del sistema: informa por qué no se puede seguir y solo ofrece cerrarla.
PLANTILLA_AVISO = "partials/_modal_aviso.html"


def venta_a_anular(request, pk):
    """
    Controla lo que comparten los cuatro pedidos de la anulación: que el
    usuario tenga el permiso de anular ventas y que la venta exista, no esté
    anulada y tenga el plazo de anulación vigente. Al anular, el modelo lo
    vuelve a controlar.

    Devuelve la venta y None, o None y la ventana de aviso que informa por qué
    no se puede seguir.
    """
    if not tiene_permiso(request.user, "ventas.anular_venta"):
        aviso = "No tiene acceso para anular ventas."
    else:
        venta = Venta.objects.select_related("usuario", "cliente").filter(pk=pk).first()
        if venta is None:
            aviso = "La venta no existe."
        elif venta.estado == Venta.Estado.ANULADA:
            aviso = "La venta ya está anulada."
        elif not venta.plazo_anulacion_vigente():
            aviso = "El plazo de anulación se encuentra vencido."
        else:
            return venta, None
    return None, render(request, PLANTILLA_AVISO, {"aviso": aviso})


def ventana_de_anulacion(request, venta, form):
    """La ventana de la anulación: los datos de la venta, sus productos y el formulario."""
    items = list(venta.items.order_by("pk"))
    # La cantidad sin ceros sobrantes: 2 y 2,5, no 2,00 y 2,50.
    for item in items:
        item.cantidad_texto = formatear_decimal(item.cantidad)
    return render(request, PLANTILLA_ANULAR, {"venta": venta, "items": items, "form": form})


@login_required
@require_GET
def anular_venta(request, pk):
    """
    El botón de anular de la lista: abre la ventana de la anulación, con la
    razón sin elegir y las notas vacías. No modifica nada.
    """
    venta, aviso = venta_a_anular(request, pk)
    if aviso:
        return aviso
    return ventana_de_anulacion(request, venta, AnularVentaForm())


@login_required
@require_POST
def confirmar_anulacion(request, pk):
    """
    Botón "Aceptar": valida la razón y las notas y, si están bien, pregunta si
    está seguro de anular. Todavía no anula nada.

    Si algo no es válido, vuelve a mostrar la ventana con el error debajo del
    dato, sin que el usuario pierda lo que había elegido y escrito.
    """
    venta, aviso = venta_a_anular(request, pk)
    if aviso:
        return aviso

    form = AnularVentaForm(request.POST)
    if not form.is_valid():
        return ventana_de_anulacion(request, venta, form)

    return render(
        request,
        PLANTILLA_CONFIRMAR_ANULACION,
        {
            "venta": venta,
            # Lo validado viaja oculto hasta "Sí, anular" o "Volver".
            "datos": [
                ("razon_anulacion", form.cleaned_data["razon_anulacion"]),
                ("notas_anulacion", form.cleaned_data["notas_anulacion"]),
            ],
        },
    )


@login_required
@require_POST
def volver_anulacion(request, pk):
    """
    Botón "Volver" de la confirmación: vuelve a la ventana con la razón y las
    notas que se habían cargado, sin errores. Como cualquier dato recibido, se
    validan: si llegan alteradas, la ventana muestra el error debajo del dato.
    """
    venta, aviso = venta_a_anular(request, pk)
    if aviso:
        return aviso

    form = AnularVentaForm(request.POST)
    if form.is_valid():
        form = AnularVentaForm(initial=form.cleaned_data)
    return ventana_de_anulacion(request, venta, form)


@login_required
@require_POST
def aplicar_anulacion(request, pk):
    """
    Botón "Sí, anular": anula la venta con la razón y las notas validadas y la
    fecha de hoy, y anuncia la operación. Después recarga la pantalla, que
    muestra el mensaje arriba de la lista.

    Si los datos no son válidos, vuelve a la ventana con el error. Si en el
    medio otro usuario la anuló o el plazo venció, lo informa en la ventana de
    aviso; ante una falla inesperada, recarga con el aviso de que no se pudo.
    """
    venta, aviso = venta_a_anular(request, pk)
    if aviso:
        return aviso

    form = AnularVentaForm(request.POST)
    if not form.is_valid():
        return ventana_de_anulacion(request, venta, form)

    try:
        ejecutar_operacion(
            request.user,
            "Anulación de venta",
            venta.cod_venta,
            venta.anular,
            form.cleaned_data["razon_anulacion"],
            form.cleaned_data["notas_anulacion"],
            antes=lambda: de_la_venta(venta),
            despues=lambda _: de_la_venta(venta),
        )
    except ValidationError as error:
        return render(request, PLANTILLA_AVISO, {"aviso": " ".join(error.messages)})
    except Exception:
        messages.error(request, "No se pudo anular la venta. Intente nuevamente.")
    else:
        messages.success(request, f"Venta {venta.cod_venta} anulada con éxito.")

    # Recarga la pantalla de ventas (con sus filtros), que muestra el mensaje.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta
