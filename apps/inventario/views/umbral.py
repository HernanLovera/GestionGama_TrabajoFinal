import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.comun.operaciones import ejecutar_operacion
from apps.proveedores.servicios import iniciar_reposicion_automatica
from apps.usuarios.servicios import tiene_permiso

from ..auditoria import datos_del_producto
from ..forms import UmbralForm
from .comunes import obtener_producto

PLANTILLA_UMBRAL = "inventario/partials/_modal_umbral.html"
PLANTILLA_CONFIRMAR = "inventario/partials/_modal_confirmar.html"

logger = logging.getLogger(__name__)


def validar_pedido_de_umbral(request, pk):
    """
    Controla lo que comparten los pedidos del umbral: que el usuario tenga el
    permiso de modificar productos (el umbral es un dato del producto) y que
    el producto exista, esté activo y sea un empaquetado (el fraccionado no
    tiene umbral).

    Devuelve el producto y None, o None y la respuesta que informa por qué no
    se puede seguir (el modal del umbral con el aviso).
    """
    if not tiene_permiso(request.user, "inventario.modificar_producto"):
        aviso = "No tiene acceso para modificar productos."
    else:
        producto = obtener_producto(pk)
        if producto is not None and not producto.es_fraccionado:
            return producto, None
        aviso = "El producto no existe."
    return None, render(request, PLANTILLA_UMBRAL, {"aviso": aviso})


@login_required
def editar_umbral(request, pk):
    """Muestra el formulario del umbral mínimo, con el valor vigente."""
    producto, aviso = validar_pedido_de_umbral(request, pk)
    if aviso:
        return aviso
    return render(
        request, PLANTILLA_UMBRAL, {"producto": producto, "form": UmbralForm(producto=producto)}
    )


@login_required
@require_POST
def confirmar_umbral(request, pk):
    """
    Botón "Guardar": valida el valor y, si está bien, pregunta si está seguro
    de modificar el umbral mínimo del producto. Todavía no modifica nada.
    """
    producto, aviso = validar_pedido_de_umbral(request, pk)
    if aviso:
        return aviso

    form = UmbralForm(request.POST, producto=producto)
    if not form.is_valid():
        return render(request, PLANTILLA_UMBRAL, {"producto": producto, "form": form})

    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": (
                "¿Está seguro de que quiere modificar el umbral mínimo de " f'"{producto.nombre}"?'
            ),
            "url_aplicar": reverse("inventario:aplicar_umbral", args=[pk]),
            "url_volver": reverse("inventario:volver_umbral", args=[pk]),
            # El valor validado viaja como campo oculto hasta la confirmación.
            "datos": [("umbral_minimo", form.cleaned_data["umbral_minimo"])],
        },
    )


@login_required
@require_POST
def volver_umbral(request, pk):
    """
    Botón "Cancelar" de la confirmación: vuelve al formulario con el valor que
    el usuario había cargado. El valor se vuelve a validar, porque viajó oculto
    y pudo cambiar: si es válido, el formulario lo muestra validado; si no, con
    el error.
    """
    producto, aviso = validar_pedido_de_umbral(request, pk)
    if aviso:
        return aviso
    form = UmbralForm(request.POST, producto=producto)
    if form.is_valid():
        form = UmbralForm(producto=producto, initial=form.cleaned_data)
    return render(request, PLANTILLA_UMBRAL, {"producto": producto, "form": form})


@login_required
@require_POST
def aplicar_umbral(request, pk):
    """
    Botón "Confirmar": guarda el umbral (el modelo recalcula el estado de
    stock) y anuncia la operación.

    Si el stock quedó por debajo del umbral nuevo, el modal pregunta si desea
    iniciar la reposición; si no, recarga la pantalla, que muestra el mensaje
    arriba de la lista. Si el valor no es válido, vuelve al formulario con el
    error; ante una falla inesperada, recarga con el aviso de que no se pudo.
    """
    producto, aviso = validar_pedido_de_umbral(request, pk)
    if aviso:
        return aviso

    form = UmbralForm(request.POST, producto=producto)
    if not form.is_valid():
        return render(request, PLANTILLA_UMBRAL, {"producto": producto, "form": form})

    try:
        ejecutar_operacion(
            request.user,
            "Modificación de umbral mínimo",
            producto.nombre,
            producto.modificar_umbral,
            form.cleaned_data["umbral_minimo"],
            antes=lambda: {"producto": datos_del_producto(producto)},
            despues=lambda _: {"producto": datos_del_producto(producto)},
        )
    except ValidationError as error:
        # Lo que informe el modelo al guardar, en su campo si lo tiene.
        errores = error.message_dict if hasattr(error, "error_dict") else {None: error.messages}
        for campo, mensajes in errores.items():
            for mensaje in mensajes:
                form.add_error(campo if campo in form.fields else None, mensaje)
        return render(request, PLANTILLA_UMBRAL, {"producto": producto, "form": form})
    except Exception:
        messages.error(request, "No se pudo modificar el umbral mínimo. Intente nuevamente.")
        # Recarga la pantalla del inventario (con sus filtros), que muestra el mensaje.
        respuesta = HttpResponse()
        respuesta["HX-Refresh"] = "true"
        return respuesta

    # El mensaje queda guardado y se muestra al recargar, después de la pregunta
    # si la hay.
    messages.success(request, f'Umbral mínimo de "{producto.nombre}" modificado con éxito.')
    if producto.cant_stock < producto.umbral_minimo:
        pregunta = (
            f'El stock de "{producto.nombre}" quedó por debajo del umbral mínimo. '
            "¿Desea iniciar la reposición?"
        )
        return render(
            request, PLANTILLA_UMBRAL, {"producto": producto, "preguntar_reposicion": pregunta}
        )
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


@login_required
@require_POST
def iniciar_reposicion_desde_umbral(request, pk):
    """
    Respuesta "Sí" a la pregunta por la reposición: le pide a proveedores que
    inicie la reposición automática del producto y recarga la pantalla, sin
    esperar a que termine. El proceso sigue en proveedores, que notifica a los
    usuarios su resultado (también si falla después).

    Si el aviso a proveedores falla en el momento, el umbral no se deshace: se
    registra en el log y la pantalla se recarga igual.
    """
    producto, aviso = validar_pedido_de_umbral(request, pk)
    if aviso:
        return aviso
    try:
        iniciar_reposicion_automatica(producto)
    except Exception:
        logger.exception("No se pudo pedir la reposición de %s.", producto.cod_producto)
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta
