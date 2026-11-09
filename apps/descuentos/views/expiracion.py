from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.comun.operaciones import ejecutar_operacion
from apps.inventario.models import Producto
from apps.usuarios.servicios import tiene_permiso

from ..forms import DescPorExpiracionForm, DescPorExpiracionManualForm
from ..models import DescPorExpiracion
from ..servicios import solicitar_carga_de_lotes
from .lotes import anotar_al_terminar

PLANTILLA_ALTA_EXPIRACION = "descuentos/partials/_modal_agregar_expiracion.html"
PLANTILLA_CONFIRMAR_ACCION = "descuentos/partials/_modal_confirmar_accion.html"
PLANTILLA_EDITAR_EXPIRACION = "descuentos/partials/_modal_editar_expiracion.html"
PLANTILLA_ALTA_AUTOMATICA = "descuentos/partials/_modal_alta_automatica_expiracion.html"
# Ventana común del sistema: informa por qué no se puede seguir y solo ofrece cerrarla.
PLANTILLA_AVISO = "partials/_modal_aviso.html"


@login_required
def agregar_expiracion(request):
    """
    Botón "Agregar desc." de la pestaña por expiración: la ventana del alta
    manual, con los productos a los que se les puede asociar un descuento.
    Si no hay ninguno, la ventana solo lo informa.
    """
    if not tiene_permiso(request.user, "descuentos.alta_descuento_expiracion"):
        return render(
            request,
            PLANTILLA_AVISO,
            {"aviso": "No tiene acceso para crear descuentos por expiración."},
        )
    form = DescPorExpiracionManualForm()
    if not form.fields["producto"].queryset.exists():
        return render(
            request,
            PLANTILLA_AVISO,
            {"aviso": "No hay productos expirables sin descuento por expiración."},
        )
    return render(request, PLANTILLA_ALTA_EXPIRACION, {"form": form})


@login_required
@require_POST
def aplicar_expiracion(request):
    """
    Botón "Confirmar": registra el descuento, sin una confirmación previa, y
    anuncia la operación. Si un dato es inválido (también si el producto ya no
    admite un descuento), la ventana sigue abierta con el error en su campo.
    Después recarga la pantalla de descuentos, que muestra el mensaje.
    """
    if not tiene_permiso(request.user, "descuentos.alta_descuento_expiracion"):
        return render(
            request,
            PLANTILLA_AVISO,
            {"aviso": "No tiene acceso para crear descuentos por expiración."},
        )
    form = DescPorExpiracionManualForm(request.POST)
    if not form.is_valid():
        return render(request, PLANTILLA_ALTA_EXPIRACION, {"form": form})

    nombre = form.cleaned_data["nombre_desc"]
    try:
        descuento = ejecutar_operacion(
            request.user,
            "Alta de descuento por expiración",
            nombre,
            DescPorExpiracion.crear,
            **form.cleaned_data,
        )
    except ValidationError as error:
        form.agregar_errores(error)
        return render(request, PLANTILLA_ALTA_EXPIRACION, {"form": form})
    except Exception:
        messages.error(request, "No se pudo crear el descuento por expiración. Intente nuevamente.")
    else:
        messages.success(request, f'Descuento por expiración "{nombre}" creado con éxito.')
        # Si el producto tiene stock, sigue la carga de sus lotes; al
        # confirmarla se recarga la pantalla.
        carga = solicitar_carga_de_lotes(request, descuento.producto)
        if carga:
            anotar_al_terminar(request, descuento, None)
            return redirect(carga)

    # HX-Refresh le pide a HTMX que recargue la pantalla de descuentos, que
    # muestra el mensaje arriba de la lista.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


def expiracion_a_modificar(request, pk):
    """
    Controla lo que comparten los cuatro pedidos de la modificación: que el
    usuario tenga el permiso de modificar descuentos por expiración y que el
    descuento exista, sea por expiración y no esté dado de baja.

    Devuelve el descuento (con su producto) y None, o None y la respuesta que
    informa por qué no se puede seguir (el modal con el aviso).
    """
    if not tiene_permiso(request.user, "descuentos.modificar_descuento_expiracion"):
        aviso = "No tiene acceso para modificar descuentos por expiración."
    else:
        descuento = (
            DescPorExpiracion.objects.filter(pk=pk, baja=False).select_related("producto").first()
        )
        if descuento is not None:
            return descuento, None
        aviso = "El descuento no existe."
    return None, render(request, PLANTILLA_EDITAR_EXPIRACION, {"aviso": aviso})


@login_required
def editar_expiracion(request, pk):
    """
    Muestra el formulario de modificación con el nombre, el porcentaje y los
    días de anticipación actuales; el producto, como información.
    """
    descuento, aviso = expiracion_a_modificar(request, pk)
    if aviso:
        return aviso
    form = DescPorExpiracionForm(
        initial={
            "nombre_desc": descuento.nombre_desc,
            "porcentaje_desc": descuento.porcentaje_desc,
            "dias_anticipacion": descuento.dias_anticipacion,
        }
    )
    return render(request, PLANTILLA_EDITAR_EXPIRACION, {"descuento": descuento, "form": form})


@login_required
@require_POST
def confirmar_editar_expiracion(request, pk):
    """
    Botón "Guardar": valida los datos y, si están bien, pregunta si está
    seguro de modificar el descuento. Todavía no modifica nada.

    Si algo no es válido, vuelve a mostrar el formulario con cada error en su
    campo, sin que el usuario pierda lo que ya había cambiado.
    """
    descuento, aviso = expiracion_a_modificar(request, pk)
    if aviso:
        return aviso

    form = DescPorExpiracionForm(request.POST)
    if not form.is_valid():
        return render(request, PLANTILLA_EDITAR_EXPIRACION, {"descuento": descuento, "form": form})

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": (
                f'¿Está seguro de que quiere modificar el descuento "{descuento.nombre_desc}"?'
            ),
            "detalle": (
                f"Quedará como \"{form.cleaned_data['nombre_desc']}\", "
                f"con el {form.cleaned_data['porcentaje_desc']}% y "
                f"{form.cleaned_data['dias_anticipacion']} días de anticipación."
            ),
            "url_aplicar": reverse("descuentos:aplicar_editar_expiracion", args=[pk]),
            "url_volver": reverse("descuentos:volver_editar_expiracion", args=[pk]),
            # Los datos validados viajan como campos ocultos hasta la confirmación.
            "datos": [(campo, form.cleaned_data[campo]) for campo in form.fields],
        },
    )


@login_required
@require_POST
def volver_editar_expiracion(request, pk):
    """
    Botón "Cancelar" de la confirmación: vuelve al formulario con lo que el
    usuario había cambiado, para que pueda corregirlo.

    Como cualquier dato recibido, se validan: si están bien, vuelven como
    valores iniciales, sin errores; si llegan alterados, el formulario muestra
    el error en el dato.
    """
    descuento, aviso = expiracion_a_modificar(request, pk)
    if aviso:
        return aviso
    form = DescPorExpiracionForm(request.POST)
    if form.is_valid():
        form = DescPorExpiracionForm(initial=form.cleaned_data)
    return render(request, PLANTILLA_EDITAR_EXPIRACION, {"descuento": descuento, "form": form})


@login_required
@require_POST
def aplicar_editar_expiracion(request, pk):
    """
    Botón "Confirmar": guarda el nombre, el porcentaje y los días de
    anticipación, y anuncia la operación con el nombre nuevo. El estado se
    recalcula con la nueva anticipación; si cambia, el mensaje lo dice.
    Después recarga la pantalla de descuentos, que muestra el mensaje arriba de
    la lista: de éxito o, si hubo una falla inesperada, que no se pudo.

    Si los datos ya no son válidos, vuelve al formulario con el error, sin
    recargar.
    """
    descuento, aviso = expiracion_a_modificar(request, pk)
    if aviso:
        return aviso

    # Los datos se vuelven a validar: viajaron como campos ocultos y pudieron
    # cambiar.
    form = DescPorExpiracionForm(request.POST)
    if not form.is_valid():
        return render(request, PLANTILLA_EDITAR_EXPIRACION, {"descuento": descuento, "form": form})

    nombre = form.cleaned_data["nombre_desc"]
    estado_anterior = descuento.estado_desc
    try:
        ejecutar_operacion(
            request.user,
            "Modificación de descuento por expiración",
            nombre,
            descuento.modificar,
            **form.cleaned_data,
        )
    except ValidationError as error:
        form.agregar_errores(error)
        return render(request, PLANTILLA_EDITAR_EXPIRACION, {"descuento": descuento, "form": form})
    except Exception:
        messages.error(request, "No se pudo modificar el descuento. Intente nuevamente.")
    else:
        mensaje = f'Descuento "{nombre}" modificado con éxito.'
        if descuento.estado_desc != estado_anterior:
            if descuento.estado_desc == DescPorExpiracion.EstadoDescuento.ACTIVO:
                mensaje += " Comenzará a aplicarse inmediatamente."
            else:
                mensaje += " Dejará de aplicarse."
        messages.success(request, mensaje)

    # Recarga la pantalla de descuentos con los filtros que tenía.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


def expiracion_a_dar_de_baja(request, pk):
    """
    Controla lo que comparten los dos pedidos de la baja: que el usuario tenga
    el permiso de dar de baja descuentos por expiración y que el descuento
    exista, sea por expiración y no esté dado de baja.

    Devuelve el descuento (con su producto) y None, o None y la respuesta que
    informa por qué no se puede seguir (la ventana con el aviso).
    """
    if not tiene_permiso(request.user, "descuentos.baja_descuento_expiracion"):
        aviso = "No tiene acceso para dar de baja descuentos por expiración."
    else:
        descuento = (
            DescPorExpiracion.objects.filter(pk=pk, baja=False).select_related("producto").first()
        )
        if descuento is not None:
            return descuento, None
        aviso = "El descuento no existe."
    return None, render(request, PLANTILLA_AVISO, {"aviso": aviso})


@login_required
def baja_expiracion(request, pk):
    """
    El botón de baja de la fila: pregunta si está seguro de dar de baja el
    descuento y avisa a qué producto dejará de aplicarse. Todavía no da de
    baja nada.
    """
    descuento, aviso = expiracion_a_dar_de_baja(request, pk)
    if aviso:
        return aviso
    try:
        descuento.controlar_baja()
    except ValidationError as error:
        # Por ejemplo, está aplicado en una reserva pendiente: no se pregunta.
        return render(request, PLANTILLA_AVISO, {"aviso": error.messages[0]})
    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": (
                f'¿Está seguro de que quiere dar de baja el descuento "{descuento.nombre_desc}"?'
            ),
            "detalle": f'Dejará de aplicarse a "{descuento.producto.nombre}".',
            "datos": [],
            "url_aplicar": reverse("descuentos:aplicar_baja_expiracion", args=[pk]),
        },
    )


@login_required
@require_POST
def aplicar_baja_expiracion(request, pk):
    """
    Botón "Confirmar": da de baja el descuento (baja lógica: se conserva con sus
    lotes, que ya no hacen nada) y anuncia la operación. Después recarga la
    pantalla de descuentos, que muestra el mensaje arriba de la lista: de éxito
    o, si hubo una falla inesperada, que no se pudo.
    """
    descuento, aviso = expiracion_a_dar_de_baja(request, pk)
    if aviso:
        return aviso

    nombre = descuento.nombre_desc
    try:
        ejecutar_operacion(
            request.user, "Baja de descuento por expiración", nombre, descuento.dar_baja
        )
    except ValidationError as error:
        # Un rechazo, no una falla: por ejemplo, mientras tanto se hizo una
        # reserva con el descuento.
        messages.error(request, error.messages[0])
    except Exception:
        messages.error(request, "No se pudo dar de baja el descuento. Intente nuevamente.")
    else:
        messages.success(request, f'Descuento "{nombre}" dado de baja con éxito.')

    # Recarga la pantalla de descuentos con los filtros que tenía.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


# ---------------------------------------------------------------------------
# Alta automática: después de dar de alta un producto expirable en el
# inventario, se pide su descuento por expiración en una ventana propia.
# ---------------------------------------------------------------------------


def producto_para_alta_expiracion(request, pk):
    """
    Controla lo que comparten los tres pedidos de la ventana: que el usuario
    tenga el permiso de crear descuentos por expiración y que el producto
    exista, esté activo, sea expirable y todavía no tenga uno.

    Devuelve (producto, None) si se puede seguir, o (None, respuesta) con el
    aviso que explica por qué no.
    """
    if not tiene_permiso(request.user, "descuentos.alta_descuento_expiracion"):
        aviso = "No tiene acceso para crear descuentos por expiración."
    else:
        producto = Producto.objects.filter(pk=pk, baja=False).first()
        if producto is None:
            aviso = "El producto no existe."
        elif not producto.es_expirable:
            aviso = "El producto no es expirable."
        elif DescPorExpiracion.objects.filter(producto=producto, baja=False).exists():
            aviso = "El producto ya tiene un descuento por expiración."
        else:
            # La instancia de su tipo: un empaquetado puede tener fraccionado.
            return producto.obtener_inst_hija, None
    return None, render(request, PLANTILLA_AVISO, {"aviso": aviso})


def terminar_alta_expiracion(request, producto, descuento=None):
    """
    Lo que sigue a la ventana de un producto, se haya creado el descuento o
    no: si es un empaquetado con un fraccionado expirable que todavía no tiene
    descuento, se pide el del fraccionado; si no, se recarga la pantalla del
    inventario, que muestra juntos todos los mensajes del alta.

    Si se creó el descuento (`descuento`) y el producto tiene stock, antes se
    cargan sus lotes: lo que sigue queda anotado para cuando se confirmen.
    """
    siguiente = None
    # Un fraccionado no tiene fraccionado, y un empaquetado puede no tenerlo.
    fraccionado = getattr(producto, "producto_fraccionado", None)
    if (
        fraccionado is not None
        and fraccionado.es_expirable
        and not DescPorExpiracion.objects.filter(producto=fraccionado, baja=False).exists()
    ):
        siguiente = reverse("descuentos:alta_automatica_expiracion", args=[fraccionado.pk])

    carga = solicitar_carga_de_lotes(request, producto) if descuento else None
    if carga:
        anotar_al_terminar(request, descuento, siguiente)
        return redirect(carga)
    if siguiente:
        # HTMX sigue la redirección y muestra la ventana del fraccionado.
        return redirect(siguiente)
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


@login_required
def alta_automatica_expiracion(request, pk):
    """La ventana del alta del descuento por expiración del producto, vacía."""
    producto, aviso = producto_para_alta_expiracion(request, pk)
    if aviso:
        return aviso
    return render(
        request, PLANTILLA_ALTA_AUTOMATICA, {"producto": producto, "form": DescPorExpiracionForm()}
    )


@login_required
@require_POST
def aplicar_alta_automatica_expiracion(request, pk):
    """
    Botón "Confirmar": registra el descuento, sin una confirmación previa, y
    anuncia la operación. Si un dato es inválido, la ventana sigue abierta con
    el error en su campo. Si falla algo inesperado, se informa y el pedido
    sigue como si se hubiera cancelado.
    """
    producto, aviso = producto_para_alta_expiracion(request, pk)
    if aviso:
        return aviso

    form = DescPorExpiracionForm(request.POST)
    contexto = {"producto": producto, "form": form}
    if not form.is_valid():
        return render(request, PLANTILLA_ALTA_AUTOMATICA, contexto)

    nombre = form.cleaned_data["nombre_desc"]
    descuento = None
    try:
        descuento = ejecutar_operacion(
            request.user,
            "Alta de descuento por expiración",
            nombre,
            DescPorExpiracion.crear,
            producto=producto,
            **form.cleaned_data,
        )
    except ValidationError as error:
        form.agregar_errores(error)
        return render(request, PLANTILLA_ALTA_AUTOMATICA, contexto)
    except Exception:
        messages.error(
            request, f'No se pudo crear el descuento por expiración de "{producto.nombre}".'
        )
    else:
        messages.success(request, f'Descuento por expiración "{nombre}" creado con éxito.')
    return terminar_alta_expiracion(request, producto, descuento)


@login_required
@require_POST
def cancelar_alta_automatica_expiracion(request, pk):
    """
    Botón "Cancelar" y la cruz: no se crea el descuento (se podrá crear
    después con el alta manual) y se informa.
    """
    producto, aviso = producto_para_alta_expiracion(request, pk)
    if aviso:
        return aviso
    messages.warning(request, f'No se creó el descuento por expiración de "{producto.nombre}".')
    return terminar_alta_expiracion(request, producto)
