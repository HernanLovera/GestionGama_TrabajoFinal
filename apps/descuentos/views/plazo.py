from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.comun.operaciones import ejecutar_operacion
from apps.usuarios.servicios import tiene_permiso

from ..auditoria import del_descuento
from ..forms import (
    AgregarProductoPlazoForm,
    BuscarProductoForm,
    DescPorPlazoForm,
    DescPorPlazoModificarForm,
    buscar_productos,
)
from ..models import DescPorPlazo

PLANTILLA_PRODUCTOS_PLAZO = "descuentos/partials/_modal_productos_plazo.html"
PLANTILLA_ALTA_PLAZO = "descuentos/partials/_modal_agregar_plazo.html"
PLANTILLA_LISTA_PRODUCTOS = "descuentos/partials/_lista_productos_plazo.html"
PLANTILLA_CONFIRMAR_ACCION = "descuentos/partials/_modal_confirmar_accion.html"
PLANTILLA_SUGERENCIAS_PLZ = "descuentos/partials/_sugerencias_productos.html"
PLANTILLA_EDITAR_PLAZO = "descuentos/partials/_modal_editar_plazo.html"
# Ventana común del sistema: informa por qué no se puede seguir y solo ofrece cerrarla.
PLANTILLA_AVISO = "partials/_modal_aviso.html"


@login_required
def ver_productos_plazo(request, pk):
    """
    La consulta de un descuento por plazo (botón "Ver (N)"): su nombre, su
    porcentaje, su plazo y sus productos, ordenados por nombre, con el precio de
    venta y el precio con el porcentaje del descuento. Los productos dados de
    baja siguen en la lista: la plantilla los muestra tachados.

    No tiene un permiso propio: alcanza con el de ver la pantalla de
    descuentos, que se controla igual por si se escribe la dirección.
    """
    if not tiene_permiso(request.user, "descuentos.ver_descuentos"):
        return render(
            request, PLANTILLA_AVISO, {"aviso": "No tiene acceso para ver los descuentos."}
        )
    descuento = DescPorPlazo.objects.filter(pk=pk, baja=False).first()
    if descuento is None:
        return render(request, PLANTILLA_AVISO, {"aviso": "El descuento no existe."})

    # La plantilla no puede pasarle el producto a precio_rebajado().
    productos = list(descuento.productos.order_by("nombre"))
    for producto in productos:
        producto.precio_con_descuento = descuento.precio_rebajado(producto)

    return render(
        request, PLANTILLA_PRODUCTOS_PLAZO, {"descuento": descuento, "productos": productos}
    )


@login_required
def agregar_plazo(request):
    """Muestra el formulario vacío para dar de alta un descuento por plazo."""
    if not tiene_permiso(request.user, "descuentos.alta_descuento_plazo"):
        return render(request, PLANTILLA_ALTA_PLAZO, {"sin_acceso": True})
    return render(request, PLANTILLA_ALTA_PLAZO, {"form": DescPorPlazoForm(), "elegidos": []})


@login_required
def buscar_producto_plazo(request):
    """
    Sugerencias para la lista de productos del alta, a medida que el usuario
    escribe: hasta 8 productos activos cuyo nombre o código contiene el texto.
    """
    if not tiene_permiso(request.user, "descuentos.alta_descuento_plazo"):
        return render(request, PLANTILLA_SUGERENCIAS_PLZ, {"sin_acceso": True})
    form = BuscarProductoForm(request.GET)
    termino = form.cleaned_data["busqueda"] if form.is_valid() else ""
    return render(
        request,
        PLANTILLA_SUGERENCIAS_PLZ,
        {"productos": buscar_productos(termino), "termino": termino},
    )


@login_required
@require_POST
def seleccionar_producto_plazo(request):
    """
    Agrega a la lista del alta el producto elegido en las sugerencias, por su
    código. Si no existe (o está dado de baja) o ya está en la lista, lo
    informa y la lista queda como estaba. No registra nada: la lista viaja en
    el formulario hasta que se confirma el alta.
    """
    if not tiene_permiso(request.user, "descuentos.alta_descuento_plazo"):
        return render(request, PLANTILLA_LISTA_PRODUCTOS, {"sin_acceso": True})

    form = AgregarProductoPlazoForm(request.POST)
    error = None if form.is_valid() else form.non_field_errors()[0]
    return render(
        request,
        PLANTILLA_LISTA_PRODUCTOS,
        {"elegidos": form.cleaned_data.get("productos", []), "error": error},
    )


@login_required
@require_POST
def confirmar_plazo(request):
    """
    Botón "Guardar": valida los datos y, si están bien, pregunta si está
    seguro de crear el descuento. Todavía no registra nada.

    Si algo no es válido, vuelve a mostrar el formulario con cada error en su
    campo, sin que el usuario pierda lo que ya había cargado.
    """
    if not tiene_permiso(request.user, "descuentos.alta_descuento_plazo"):
        return render(request, PLANTILLA_ALTA_PLAZO, {"sin_acceso": True})

    form = DescPorPlazoForm(request.POST)
    if not form.is_valid():
        return render(
            request, PLANTILLA_ALTA_PLAZO, {"form": form, "elegidos": form.productos_elegidos()}
        )

    datos = form.cleaned_data
    (dia_i, mes_i), (dia_f, mes_f) = datos["fecha_inicio"], datos["fecha_finalizacion"]
    cantidad = len(datos["productos"])
    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": (
                f"¿Está seguro de que quiere crear el descuento \"{datos['nombre_desc']}\"?"
            ),
            "detalle": (
                f"El {datos['porcentaje_desc']}% se aplicará del {dia_i:02d}/{mes_i:02d} al "
                f"{dia_f:02d}/{mes_f:02d} de cada año, sobre {cantidad} "
                f"producto{'s' if cantidad != 1 else ''}."
            ),
            "url_aplicar": reverse("descuentos:aplicar_plazo"),
            "url_volver": reverse("descuentos:volver_plazo"),
            # Los datos validados viajan como campos ocultos hasta la
            # confirmación; los productos, uno por cada producto de la lista.
            "datos": [
                (campo, valor)
                for campo, valores in form.datos_validados().items()
                for valor in (valores if campo == "productos" else [valores])
            ],
        },
    )


@login_required
@require_POST
def volver_plazo(request):
    """
    Botón "Cancelar" de la confirmación: vuelve al formulario de alta con los
    datos y los productos que el usuario había cargado, para que pueda
    corregir algo antes de crear el descuento.

    Como cualquier dato recibido, se validan: si están bien, vuelven como
    valores iniciales, sin errores; si llegan alterados, el formulario muestra
    el error en el dato.
    """
    if not tiene_permiso(request.user, "descuentos.alta_descuento_plazo"):
        return render(request, PLANTILLA_ALTA_PLAZO, {"sin_acceso": True})
    form = DescPorPlazoForm(request.POST)
    if form.is_valid():
        form = DescPorPlazoForm(initial=form.datos_validados())
    return render(
        request, PLANTILLA_ALTA_PLAZO, {"form": form, "elegidos": form.productos_elegidos()}
    )


@login_required
@require_POST
def aplicar_plazo(request):
    """
    Botón "Confirmar": registra el descuento, activo, con sus productos, y
    anuncia la operación. Después recarga la pantalla de descuentos, que
    muestra el mensaje arriba de la lista: de éxito o, si hubo una falla
    inesperada, que no se pudo.

    Si los datos ya no son válidos (por ejemplo, otro usuario dio de baja uno
    de los productos mientras tanto), vuelve al formulario con el error, sin
    recargar.
    """
    if not tiene_permiso(request.user, "descuentos.alta_descuento_plazo"):
        return render(request, PLANTILLA_ALTA_PLAZO, {"sin_acceso": True})

    # Los datos se vuelven a validar: viajaron como campos ocultos y pudieron
    # cambiar o volverse inválidos.
    form = DescPorPlazoForm(request.POST)
    if not form.is_valid():
        return render(
            request, PLANTILLA_ALTA_PLAZO, {"form": form, "elegidos": form.productos_elegidos()}
        )

    datos = form.cleaned_data
    nombre = datos["nombre_desc"]
    try:
        ejecutar_operacion(
            request.user,
            "Alta de descuento por plazo",
            nombre,
            DescPorPlazo.crear,
            productos=datos["productos"],
            nombre_desc=nombre,
            porcentaje_desc=datos["porcentaje_desc"],
            dia_inicio=datos["fecha_inicio"][0],
            mes_inicio=datos["fecha_inicio"][1],
            dia_finalizacion=datos["fecha_finalizacion"][0],
            mes_finalizacion=datos["fecha_finalizacion"][1],
            despues=del_descuento,
        )
    except ValidationError as error:
        form.agregar_errores(error)
        return render(
            request, PLANTILLA_ALTA_PLAZO, {"form": form, "elegidos": form.productos_elegidos()}
        )
    except Exception:
        messages.error(request, "No se pudo crear el descuento. Intente nuevamente.")
    else:
        messages.success(request, f'Descuento "{nombre}" creado con éxito.')

    # HX-Refresh le pide a HTMX que recargue la página actual: la pantalla de
    # descuentos se vuelve a armar con los filtros que tenía y muestra el mensaje.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


def plazo_a_modificar(request, pk):
    """
    Controla lo que comparten los cuatro pedidos de la modificación: que el
    usuario tenga el permiso de modificar descuentos por plazo y que el
    descuento exista, sea por plazo y no esté dado de baja.

    Devuelve el descuento (con la cantidad de sus productos) y None, o None y la
    respuesta que informa por qué no se puede seguir (el modal con el aviso).
    """
    if not tiene_permiso(request.user, "descuentos.modificar_descuento_plazo"):
        aviso = "No tiene acceso para modificar descuentos por plazo."
    else:
        descuento = (
            DescPorPlazo.objects.filter(pk=pk, baja=False)
            .annotate(cantidad_productos=Count("productos"))
            .first()
        )
        if descuento is not None:
            return descuento, None
        aviso = "El descuento no existe."
    return None, render(request, PLANTILLA_EDITAR_PLAZO, {"aviso": aviso})


@login_required
def editar_plazo(request, pk):
    """
    Muestra el formulario de modificación con el nombre y el porcentaje
    actuales del descuento; las fechas y los productos, como información.
    """
    descuento, aviso = plazo_a_modificar(request, pk)
    if aviso:
        return aviso
    form = DescPorPlazoModificarForm(
        initial={"nombre_desc": descuento.nombre_desc, "porcentaje_desc": descuento.porcentaje_desc}
    )
    return render(request, PLANTILLA_EDITAR_PLAZO, {"descuento": descuento, "form": form})


@login_required
@require_POST
def confirmar_editar_plazo(request, pk):
    """
    Botón "Guardar": valida los datos y, si están bien, pregunta si está
    seguro de modificar el descuento. Todavía no modifica nada.

    Si algo no es válido, vuelve a mostrar el formulario con cada error en su
    campo, sin que el usuario pierda lo que ya había cambiado.
    """
    descuento, aviso = plazo_a_modificar(request, pk)
    if aviso:
        return aviso

    form = DescPorPlazoModificarForm(request.POST)
    if not form.is_valid():
        return render(request, PLANTILLA_EDITAR_PLAZO, {"descuento": descuento, "form": form})

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": (
                f'¿Está seguro de que quiere modificar el descuento "{descuento.nombre_desc}"?'
            ),
            "detalle": (
                f"Quedará como \"{form.cleaned_data['nombre_desc']}\", "
                f"con el {form.cleaned_data['porcentaje_desc']}%."
            ),
            "url_aplicar": reverse("descuentos:aplicar_editar_plazo", args=[pk]),
            "url_volver": reverse("descuentos:volver_editar_plazo", args=[pk]),
            # Los datos validados viajan como campos ocultos hasta la confirmación.
            "datos": [(campo, form.cleaned_data[campo]) for campo in form.fields],
        },
    )


@login_required
@require_POST
def volver_editar_plazo(request, pk):
    """
    Botón "Cancelar" de la confirmación: vuelve al formulario con lo que el
    usuario había cambiado, para que pueda corregirlo.

    Como cualquier dato recibido, se validan: si están bien, vuelven como
    valores iniciales, sin errores; si llegan alterados, el formulario muestra
    el error en el dato.
    """
    descuento, aviso = plazo_a_modificar(request, pk)
    if aviso:
        return aviso
    form = DescPorPlazoModificarForm(request.POST)
    if form.is_valid():
        form = DescPorPlazoModificarForm(initial=form.cleaned_data)
    return render(request, PLANTILLA_EDITAR_PLAZO, {"descuento": descuento, "form": form})


@login_required
@require_POST
def aplicar_editar_plazo(request, pk):
    """
    Botón "Confirmar": guarda el nombre y el porcentaje y anuncia la operación,
    con el nombre nuevo. Después recarga la pantalla de descuentos, que muestra
    el mensaje arriba de la lista: de éxito o, si hubo una falla inesperada, que
    no se pudo.

    Si los datos ya no son válidos, vuelve al formulario con el error, sin
    recargar.
    """
    descuento, aviso = plazo_a_modificar(request, pk)
    if aviso:
        return aviso

    # Los datos se vuelven a validar: viajaron como campos ocultos y pudieron
    # cambiar.
    form = DescPorPlazoModificarForm(request.POST)
    if not form.is_valid():
        return render(request, PLANTILLA_EDITAR_PLAZO, {"descuento": descuento, "form": form})

    nombre = form.cleaned_data["nombre_desc"]
    try:
        ejecutar_operacion(
            request.user,
            "Modificación de descuento por plazo",
            nombre,
            descuento.modificar,
            **form.cleaned_data,
            antes=lambda: del_descuento(descuento),
            despues=lambda _: del_descuento(descuento),
        )
    except ValidationError as error:
        form.agregar_errores(error)
        return render(request, PLANTILLA_EDITAR_PLAZO, {"descuento": descuento, "form": form})
    except Exception:
        messages.error(request, "No se pudo modificar el descuento. Intente nuevamente.")
    else:
        messages.success(request, f'Descuento "{nombre}" modificado con éxito.')

    # Recarga la pantalla de descuentos con los filtros que tenía.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


def plazo_a_dar_de_baja(request, pk):
    """
    Controla lo que comparten los dos pedidos de la baja: que el usuario tenga
    el permiso de dar de baja descuentos por plazo y que el descuento exista,
    sea por plazo y no esté dado de baja.

    Devuelve el descuento (con la cantidad de sus productos) y None, o None y la
    respuesta que informa por qué no se puede seguir (la ventana con el aviso).
    """
    if not tiene_permiso(request.user, "descuentos.baja_descuento_plazo"):
        aviso = "No tiene acceso para dar de baja descuentos por plazo."
    else:
        # A los productos dados de baja ya no se les aplica: no se cuentan.
        descuento = (
            DescPorPlazo.objects.filter(pk=pk, baja=False)
            .annotate(cantidad_productos=Count("productos", filter=Q(productos__baja=False)))
            .first()
        )
        if descuento is not None:
            return descuento, None
        aviso = "El descuento no existe."
    return None, render(request, PLANTILLA_AVISO, {"aviso": aviso})


@login_required
def baja_plazo(request, pk):
    """
    El botón de baja de la fila: pregunta si está seguro de dar de baja el
    descuento y avisa a cuántos productos (no dados de baja) dejará de
    aplicarse. Todavía no da de baja nada.
    """
    descuento, aviso = plazo_a_dar_de_baja(request, pk)
    if aviso:
        return aviso
    try:
        descuento.controlar_baja()
    except ValidationError as error:
        # Por ejemplo, está aplicado en una reserva pendiente: no se pregunta.
        return render(request, PLANTILLA_AVISO, {"aviso": error.messages[0]})

    cantidad = descuento.cantidad_productos
    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": (
                f'¿Está seguro de que quiere dar de baja el descuento "{descuento.nombre_desc}"?'
            ),
            "detalle": (
                f"Dejará de aplicarse a {cantidad} producto{'s' if cantidad != 1 else ''}."
            ),
            "datos": [],
            "url_aplicar": reverse("descuentos:aplicar_baja_plazo", args=[pk]),
        },
    )


@login_required
@require_POST
def aplicar_baja_plazo(request, pk):
    """
    Botón "Confirmar": da de baja el descuento (baja lógica: se conserva con sus
    productos) y anuncia la operación. Después recarga la pantalla de
    descuentos, que muestra el mensaje arriba de la lista: de éxito o, si hubo
    una falla inesperada, que no se pudo.
    """
    descuento, aviso = plazo_a_dar_de_baja(request, pk)
    if aviso:
        return aviso

    nombre = descuento.nombre_desc
    try:
        ejecutar_operacion(
            request.user,
            "Baja de descuento por plazo",
            nombre,
            descuento.dar_baja,
            antes=lambda: del_descuento(descuento),
            despues=lambda _: del_descuento(descuento),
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


@login_required
@require_POST
def cambiar_estado_plazo(request, pk, activar):
    """
    Activa o desactiva un descuento por plazo (botones "Activar" y
    "Desactivar" de la fila), sin confirmación: la URL indica cuál de las dos.

    Siempre termina recargando la pantalla de descuentos, que muestra el
    mensaje arriba de la lista: de éxito (al activar, también desde cuándo se
    aplica) o por qué no se pudo (sin el permiso, el descuento no existe, ya
    tenía ese estado, o una falla inesperada).
    """
    accion = "activar" if activar else "desactivar"
    if not tiene_permiso(request.user, "descuentos.act_desac_descuento"):
        messages.error(request, "No tiene acceso para activar o desactivar descuentos por plazo.")
    else:
        descuento = DescPorPlazo.objects.filter(pk=pk, baja=False).first()
        if descuento is None:
            messages.error(request, "El descuento no existe.")
        else:
            try:
                ejecutar_operacion(
                    request.user,
                    (
                        "Activación de descuento por plazo"
                        if activar
                        else "Desactivación de descuento por plazo"
                    ),
                    descuento.nombre_desc,
                    descuento.activar if activar else descuento.desactivar,
                    antes=lambda: del_descuento(descuento),
                    despues=lambda _: del_descuento(descuento),
                )
            except ValidationError as error:
                # Por ejemplo, ya estaba activo (desde una pantalla desactualizada).
                messages.error(request, error.messages[0])
            except Exception:
                messages.error(request, f"No se pudo {accion} el descuento. Intente nuevamente.")
            else:
                realizada = "activado" if activar else "desactivado"
                mensaje = f'Descuento "{descuento.nombre_desc}" {realizada} con éxito.'
                if activar and descuento.aplica_en(timezone.localdate()):
                    mensaje += " Comenzará a aplicarse inmediatamente."
                elif activar:
                    mensaje += (
                        f" Comenzará a aplicarse el "
                        f"{descuento.dia_inicio:02d}/{descuento.mes_inicio:02d}."
                    )
                messages.success(request, mensaje)

    # Recarga la pantalla de descuentos con los filtros que tenía.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta
