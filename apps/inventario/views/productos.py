from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.auditoria.servicios import agregar_afectado, instancia
from apps.comun.operaciones import ejecutar_operacion
from apps.descuentos.servicios import descuentos_del_producto, solicitar_descuento_expiracion
from apps.pedidos.servicios import producto_en_pedido_pendiente
from apps.proveedores.servicios import producto_en_consulta_pendiente
from apps.usuarios.servicios import tiene_permiso
from apps.ventas.servicios import producto_en_reserva_pendiente

from ..auditoria import datos_del_producto, del_producto
from ..forms import FraccionarForm, ProductoEmpaquetadoAltaForm, datos_ocultos
from ..models import ProductoEmpaquetado, ProductoFraccionado, formatear_decimal
from ..servicios import solicitar_carga_de_lotes
from .comunes import (
    config_segun_tipo,
    contexto_producto,
    obtener_producto,
)

PLANTILLA_ALTA = "inventario/partials/_modal_agregar_producto.html"
PLANTILLA_AVISO = "partials/_modal_aviso.html"
PLANTILLA_CONFIRMAR = "inventario/partials/_modal_confirmar.html"
PLANTILLA_FRACCIONAR = "inventario/partials/_modal_fraccionar.html"


def nombres_del_alta(datos):
    """El nombre del producto y, si es fraccionable, también el de su fraccionado."""
    nombres = [datos["nombre"]]
    if datos["es_fraccionable"]:
        nombres.append(f"{datos['nombre']}{ProductoFraccionado.SUFIJO_NOMBRE}")
    return nombres


@login_required
def agregar_producto(request):
    """
    Muestra el formulario vacío para dar de alta un producto, con las
    clasificaciones activas para elegir.

    Si el usuario lo marca como fraccionable, el sistema crea también el
    producto fraccionado derivado; no hace falta darlo de alta aparte.
    """
    if not tiene_permiso(request.user, "inventario.alta_producto"):
        return render(request, PLANTILLA_ALTA, {"sin_acceso": True})
    return render(request, PLANTILLA_ALTA, {"form": ProductoEmpaquetadoAltaForm()})


@login_required
@require_POST
def confirmar_agregar(request):
    """
    Botón "Agregar": valida los datos y, si están bien, pregunta si está
    seguro de agregar el producto. Todavía no registra nada.

    Si algo no es válido, vuelve a mostrar el formulario con cada error en su
    campo, sin que el usuario pierda lo que ya había cargado.
    """
    if not tiene_permiso(request.user, "inventario.alta_producto"):
        return render(request, PLANTILLA_ALTA, {"sin_acceso": True})

    form = ProductoEmpaquetadoAltaForm(request.POST)
    if not form.is_valid():
        return render(request, PLANTILLA_ALTA, {"form": form})

    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": (
                "¿Está seguro de que quiere agregar el producto "
                f"\"{form.cleaned_data['nombre']}\"?"
            ),
            "url_aplicar": reverse("inventario:aplicar_agregar"),
            "url_volver": reverse("inventario:volver_agregar"),
            # Los datos validados viajan como campos ocultos hasta la confirmación.
            "datos": datos_ocultos(form),
        },
    )


@login_required
@require_POST
def volver_agregar(request):
    """
    Botón "Cancelar" de la confirmación: vuelve al formulario de alta con los
    datos que el usuario había cargado, para que pueda corregir algo antes de
    agregar el producto.

    Los datos se vuelven a validar, porque viajaron ocultos y pudieron cambiar:
    si son válidos, el formulario los muestra validados y sin errores; si no,
    con el error en cada dato.
    """
    if not tiene_permiso(request.user, "inventario.alta_producto"):
        return render(request, PLANTILLA_ALTA, {"sin_acceso": True})
    form = ProductoEmpaquetadoAltaForm(request.POST)
    if form.is_valid():
        form = ProductoEmpaquetadoAltaForm(initial=dict(datos_ocultos(form)))
    return render(request, PLANTILLA_ALTA, {"form": form})


@login_required
@require_POST
def aplicar_agregar(request):
    """
    Botón "Confirmar": registra el producto (y su fraccionado, si es
    fraccionable) y anuncia la operación, una sola vez, nombrando a los dos.

    Después recarga la pantalla del inventario, que muestra el mensaje arriba
    de la lista: de éxito o, si hubo una falla inesperada, que no se pudo.

    Si el producto registrado es expirable, antes se le pide a descuentos la
    ventana del alta de su descuento por expiración. Si además tiene stock, la
    respuesta lleva primero a la carga obligatoria de sus lotes, y al
    confirmarla sigue la ventana del descuento; si no, lleva directo a esa
    ventana. Los mensajes quedan guardados hasta que, al final, se recarga la
    pantalla del inventario. Si descuentos no devuelve una ventana (el usuario
    no puede crear el descuento), después de los lotes se recarga como siempre.
    Si falla el pedido del descuento o el de la carga, el producto ya quedó
    registrado: se avisa y se sigue con lo que queda, porque se admite un
    expirable sin descuento y sus lotes se pueden cargar después.

    Si los datos ya no son válidos (por ejemplo, otro usuario registró el
    mismo código mientras tanto), vuelve al formulario con el error, sin
    recargar.
    """
    if not tiene_permiso(request.user, "inventario.alta_producto"):
        return render(request, PLANTILLA_ALTA, {"sin_acceso": True})

    # Los datos se vuelven a validar: viajaron como campos ocultos y pudieron
    # cambiar, o volverse inválidos (por ejemplo, otro usuario registró el
    # mismo código mientras tanto). En ese caso se vuelve al formulario con el
    # error, sin recargar.
    form = ProductoEmpaquetadoAltaForm(request.POST)
    if not form.is_valid():
        return render(request, PLANTILLA_ALTA, {"form": form})

    nombres = nombres_del_alta(form.cleaned_data)
    try:
        paquete = ejecutar_operacion(
            request.user,
            "Alta de producto",
            " y ".join(nombres),
            ProductoEmpaquetado.crear,
            **form.cleaned_data,
            despues=del_producto,
        )
    except ValidationError as error:
        form.agregar_errores(error)
        return render(request, PLANTILLA_ALTA, {"form": form})
    except Exception:
        messages.error(request, "No se pudo registrar el producto. Intente nuevamente.")
    else:
        entre_comillas = " y ".join(f'"{nombre}"' for nombre in nombres)
        if len(nombres) == 1:
            messages.success(request, f"Producto {entre_comillas} registrado con éxito.")
        else:
            messages.success(request, f"Productos {entre_comillas} registrados con éxito.")

        # Solo se pasa el paquete: el descuento del fraccionado lo pide
        # descuentos al terminar la ventana del paquete. El fraccionado nace sin
        # stock, así que no tiene lotes que cargar.
        if paquete.es_expirable:
            ventana = None
            try:
                ventana = solicitar_descuento_expiracion(request.user, paquete)
            except Exception:
                messages.warning(
                    request,
                    f'No se pudo solicitar el descuento por expiración de "{paquete.nombre}". '
                    "Puede crearlo desde la pantalla de descuentos.",
                )
            # Con stock, primero la carga de los lotes; al confirmarla sigue la
            # ventana del descuento.
            carga = None
            try:
                carga = solicitar_carga_de_lotes(request, paquete, al_terminar=ventana)
            except Exception:
                messages.warning(
                    request,
                    f'No se pudo solicitar la carga de lotes de "{paquete.nombre}". '
                    "Puede cargarlos desde la pantalla de inventario.",
                )
            # HTMX sigue la redirección y muestra la ventana que corresponde.
            if carga or ventana:
                return redirect(carga or ventana)

    # HX-Refresh le pide a HTMX que recargue la página actual: la pantalla del
    # inventario se vuelve a armar con los filtros que tenía (están en la
    # dirección) y muestra el mensaje.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


def producto_a_modificar(request, pk):
    """
    Controla lo que comparten los cuatro pedidos de la modificación: que el
    usuario tenga el permiso de modificar productos y que el producto exista y
    esté activo.

    Devuelve el producto (empaquetado o fraccionado) y None, o None y la
    respuesta que informa por qué no se puede seguir (el modal del producto
    con el aviso).
    """
    if not tiene_permiso(request.user, "inventario.modificar_producto"):
        aviso = "No tiene acceso para modificar productos."
    else:
        producto = obtener_producto(pk)
        if producto is not None:
            return producto, None
        aviso = "El producto no existe."
    return None, render(
        request, "inventario/partials/_modal_producto_empaquetado.html", {"aviso": aviso}
    )


@login_required
def editar_producto(request, pk):
    """
    Muestra el formulario de modificación del producto (empaquetado o
    fraccionado), con sus datos modificables completos con su información
    actual.
    """
    producto, aviso = producto_a_modificar(request, pk)
    if aviso:
        return aviso

    config = config_segun_tipo(producto)
    return render(
        request, config["plantilla"], contexto_producto(producto, config["form"](producto=producto))
    )


@login_required
@require_POST
def confirmar_edicion_producto(request, pk):
    """
    Botón "Guardar": valida los cambios y, si están bien, pregunta si está
    seguro de modificar el producto (con el nombre que tiene). Todavía no
    modifica nada.

    Si algo no es válido, vuelve a mostrar el formulario con cada error en su
    campo, sin perder los cambios.
    """
    producto, aviso = producto_a_modificar(request, pk)
    if aviso:
        return aviso

    config = config_segun_tipo(producto)
    form = config["form"](request.POST, producto=producto)
    if not form.is_valid():
        return render(request, config["plantilla"], contexto_producto(producto, form))

    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": f'¿Está seguro de que quiere modificar el producto "{producto.nombre}"?',
            "url_aplicar": reverse("inventario:aplicar_edicion_producto", args=[pk]),
            "url_volver": reverse("inventario:volver_edicion_producto", args=[pk]),
            # Los cambios validados viajan como campos ocultos hasta la confirmación.
            "datos": datos_ocultos(form),
        },
    )


@login_required
@require_POST
def volver_edicion_producto(request, pk):
    """
    Botón "Cancelar" de la confirmación: vuelve al formulario de modificación
    con los cambios que el usuario había hecho, para que pueda corregir algo.

    Los cambios se vuelven a validar, porque viajaron ocultos y pudieron
    cambiar: si son válidos, el formulario los muestra validados y sin
    errores; si no, con el error en cada dato.
    """
    producto, aviso = producto_a_modificar(request, pk)
    if aviso:
        return aviso

    config = config_segun_tipo(producto)
    form = config["form"](request.POST, producto=producto)
    if form.is_valid():
        form = config["form"](producto=producto, initial=dict(datos_ocultos(form)))
    return render(request, config["plantilla"], contexto_producto(producto, form))


@login_required
@require_POST
def aplicar_edicion_producto(request, pk):
    """
    Botón "Confirmar": guarda los cambios y anuncia la operación, una sola
    vez, con el nombre (nuevo) del producto. Si es un empaquetado con
    fraccionado, el modelo le propaga lo que hereda en la misma operación.

    Después recarga la pantalla del inventario, que muestra el mensaje arriba
    de la lista: de éxito o, si hubo una falla inesperada, que no se pudo.

    Si los datos ya no son válidos (por ejemplo, otro usuario dio de baja la
    marca elegida mientras tanto), vuelve al formulario con el error, sin
    recargar.
    """
    producto, aviso = producto_a_modificar(request, pk)
    if aviso:
        return aviso

    config = config_segun_tipo(producto)
    form = config["form"](request.POST, producto=producto)
    if not form.is_valid():
        return render(request, config["plantilla"], contexto_producto(producto, form))

    nombre = form.cleaned_data["nombre"]
    fotos = {}
    try:
        ejecutar_operacion(
            request.user,
            "Modificación de producto",
            nombre,
            producto.modificar,
            **form.cleaned_data,
            antes=lambda: fotos_de_la_modificacion(producto, fotos),
            despues=lambda _: despues_de_la_modificacion(producto, fotos),
        )
    except ValidationError as error:
        # Lo que informe el modelo al guardar, en su campo si lo tiene.
        errores = error.message_dict if hasattr(error, "error_dict") else {None: error.messages}
        for campo, mensajes in errores.items():
            for mensaje in mensajes:
                form.add_error(campo if campo in form.fields else None, mensaje)
        return render(request, config["plantilla"], contexto_producto(producto, form))
    except Exception:
        messages.error(request, "No se pudo modificar el producto. Intente nuevamente.")
    else:
        messages.success(request, f'Producto "{nombre}" modificado con éxito.')

    # Recarga la pantalla del inventario con los filtros que tenía.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


def validar_operacion_baja(request, pk):
    """
    Controla lo que comparten los pedidos de la baja: que el usuario tenga el
    permiso de dar de baja productos y que el producto exista, esté activo y
    sea un empaquetado (el fraccionado solo se da de baja junto con su paquete).

    Devuelve el paquete y None, o None y la respuesta que informa por qué no se
    puede seguir (el modal de aviso).
    """
    if not tiene_permiso(request.user, "inventario.baja_producto"):
        aviso = "No tiene acceso para dar de baja productos."
    else:
        producto = obtener_producto(pk)
        if producto is None:
            aviso = "El producto no existe."
        elif producto.es_fraccionado:
            aviso = "No se puede dar de baja un producto fraccionado sin su empaquetado de origen."
        else:
            return producto, None
    return None, render(request, PLANTILLA_AVISO, {"aviso": aviso})


@login_required
def eliminar_producto(request, pk):
    """
    Pide la baja de un producto empaquetado (el tacho). Antes de pedir la
    confirmación, revisa que el paquete no esté en un pedido, una consulta de
    disponibilidad o una reserva pendiente (ni su fraccionado en una reserva);
    si lo está, informa lo que impide la baja.

    La confirmación informa el stock restante, los descuentos que dejarán de
    aplicarse y el fraccionado que se dará de baja junto al paquete. Todavía no
    da de baja nada.
    """
    paquete, aviso = validar_operacion_baja(request, pk)
    if aviso:
        return aviso

    fraccionado = getattr(paquete, "producto_fraccionado", None)
    impedimento = None
    if producto_en_pedido_pendiente(paquete):
        impedimento = "No se puede dar de baja: el producto está en un pedido pendiente."
    elif producto_en_consulta_pendiente(paquete):
        impedimento = (
            "No se puede dar de baja: el producto está en una consulta de disponibilidad "
            "pendiente."
        )
    elif producto_en_reserva_pendiente(paquete) or (
        fraccionado and producto_en_reserva_pendiente(fraccionado)
    ):
        impedimento = "No se puede dar de baja: el producto está en una reserva pendiente."
    if impedimento:
        return render(request, PLANTILLA_AVISO, {"aviso": impedimento})

    detalles = []
    descuentos = descuentos_del_producto(paquete)
    if descuentos:
        detalles.append(f"Dejarán de aplicarse los descuentos: {', '.join(descuentos)}.")
    if fraccionado:
        detalles.append(f'También se dará de baja su producto fraccionado "{fraccionado.nombre}".')
    paquetes = "paquete" if paquete.cant_stock == 1 else "paquetes"
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": f'¿Está seguro de que quiere dar de baja "{paquete.nombre}"?',
            "stock": f"Stock restante: {paquete.cant_stock_texto} {paquetes}",
            "detalle": " ".join(detalles),
            "url_aplicar": reverse("inventario:aplicar_eliminar", args=[pk]),
            "datos": [],
        },
    )


@login_required
@require_POST
def aplicar_eliminar(request, pk):
    """
    Botón "Confirmar": da de baja el paquete y, si tiene, su fraccionado (baja
    lógica: se conserva su información para el historial de ventas). El modelo
    vuelve a revisar los pendientes y avisa a descuentos. Después recarga la
    pantalla, que muestra el mensaje arriba de la lista.

    Si apareció algo que impide la baja, lo informa en el modal; ante una falla
    inesperada, recarga con el aviso de que no se pudo.
    """
    paquete, aviso = validar_operacion_baja(request, pk)
    if aviso:
        return aviso

    fraccionado = getattr(paquete, "producto_fraccionado", None)
    nombres = [paquete.nombre] + ([fraccionado.nombre] if fraccionado else [])
    fotos = {}
    try:
        ejecutar_operacion(
            request.user,
            "Baja de producto",
            " y ".join(nombres),
            paquete.dar_baja,
            antes=lambda: fotos_de_la_baja(paquete, fotos),
            despues=lambda _: despues_de_la_baja(paquete, fotos),
        )
    except ValidationError as error:
        return render(request, PLANTILLA_AVISO, {"aviso": " ".join(error.messages)})
    except Exception:
        messages.error(request, "No se pudo dar de baja el producto. Intente nuevamente.")
    else:
        if fraccionado:
            messages.success(
                request,
                f'Productos "{paquete.nombre}" y "{fraccionado.nombre}" '
                "dados de baja con éxito.",
            )
        else:
            messages.success(request, f'Producto "{paquete.nombre}" dado de baja con éxito.')

    # Recarga la pantalla del inventario (con sus filtros), que muestra el mensaje.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


def validar_operacion_fraccionar(request, pk):
    """
    Controla lo que comparten los pedidos del fraccionamiento: que el usuario
    tenga el permiso de fraccionar, que el producto exista y esté activo, que
    sea un empaquetado fraccionable y que tenga paquetes disponibles (en stock
    y sin reservar).

    Devuelve el paquete y None, o None y la respuesta que informa por qué no se
    puede seguir (el modal del fraccionamiento con el aviso).
    """
    if not tiene_permiso(request.user, "inventario.fraccionar_producto"):
        aviso = "No tiene acceso para fraccionar productos."
    else:
        producto = obtener_producto(pk)
        if producto is None:
            aviso = "El producto no existe."
        elif producto.es_fraccionado or not producto.es_fraccionable:
            aviso = "El producto es no fraccionable."
        elif producto.cant_stock < 1:
            aviso = "No hay paquetes disponibles para fraccionar."
        else:
            # Lo disponible y lo reservado los calcula el formulario.
            form = FraccionarForm(paquete=producto)
            if form.disponibles < 1:
                aviso = (
                    f"No hay paquetes disponibles para fraccionar ({form.en_reserva} en reserva)."
                )
            else:
                return producto, None
    return None, render(request, PLANTILLA_FRACCIONAR, {"aviso": aviso})


@login_required
def fraccionar_producto(request, pk):
    """
    Muestra el formulario del fraccionamiento: los datos del paquete de origen
    y la cantidad de paquetes a fraccionar.
    """
    paquete, aviso = validar_operacion_fraccionar(request, pk)
    if aviso:
        return aviso
    return render(
        request, PLANTILLA_FRACCIONAR, {"paquete": paquete, "form": FraccionarForm(paquete=paquete)}
    )


@login_required
@require_POST
def confirmar_fraccionar(request, pk):
    """
    Botón "Guardar": valida la cantidad y, si está bien, pregunta si está
    seguro de fraccionar. Si el paquete va a quedar por debajo de su umbral
    mínimo, lo advierte: al confirmar se inicia la reposición automática.
    Todavía no fracciona nada.
    """
    paquete, aviso = validar_operacion_fraccionar(request, pk)
    if aviso:
        return aviso

    form = FraccionarForm(request.POST, paquete=paquete)
    if not form.is_valid():
        return render(request, PLANTILLA_FRACCIONAR, {"paquete": paquete, "form": form})

    cantidad = form.cleaned_data["cantidad_a_fraccionar"]
    paquetes = f"{cantidad} paquete" if cantidad == 1 else f"{cantidad} paquetes"
    advertencia = None
    if paquete.cant_stock - cantidad < paquete.umbral_minimo:
        advertencia = (
            "El stock quedará por debajo del umbral mínimo y se iniciará la reposición automática."
        )
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": f'¿Está seguro de que quiere fraccionar {paquetes} de "{paquete.nombre}"?',
            "detalle": advertencia,
            "url_aplicar": reverse("inventario:aplicar_fraccionar", args=[pk]),
            "url_volver": reverse("inventario:volver_fraccionar", args=[pk]),
            # La cantidad viaja como campo oculto hasta la confirmación.
            "datos": [("cantidad_a_fraccionar", cantidad)],
        },
    )


@login_required
@require_POST
def volver_fraccionar(request, pk):
    """
    Botón "Cancelar" de la confirmación: vuelve al formulario con la cantidad
    que el usuario había cargado. La cantidad se vuelve a validar, porque viajó
    oculta y pudo cambiar: si es válida, el formulario la muestra validada; si
    no, con el error.
    """
    paquete, aviso = validar_operacion_fraccionar(request, pk)
    if aviso:
        return aviso
    form = FraccionarForm(request.POST, paquete=paquete)
    if form.is_valid():
        form = FraccionarForm(paquete=paquete, initial=form.cleaned_data)
    return render(request, PLANTILLA_FRACCIONAR, {"paquete": paquete, "form": form})


@login_required
@require_POST
def aplicar_fraccionar(request, pk):
    """
    Botón "Confirmar": fracciona (el paquete descuenta sus paquetes y el
    fraccionado suma lo obtenido; si el paquete queda por debajo de su umbral,
    el modelo inicia la reposición automática) y anuncia la operación. Después
    recarga la pantalla, que muestra el mensaje arriba de la lista.

    Si la cantidad no es válida, vuelve al formulario con el error; ante una
    falla inesperada, recarga con el aviso de que no se pudo.
    """
    paquete, aviso = validar_operacion_fraccionar(request, pk)
    if aviso:
        return aviso

    form = FraccionarForm(request.POST, paquete=paquete)
    if not form.is_valid():
        return render(request, PLANTILLA_FRACCIONAR, {"paquete": paquete, "form": form})

    cantidad = form.cleaned_data["cantidad_a_fraccionar"]
    paquetes = f"{cantidad} paquete" if cantidad == 1 else f"{cantidad} paquetes"
    unidades = paquete.unidades_al_fraccionar(cantidad)
    if paquete.tipo_medicion == ProductoEmpaquetado.TipoMedicion.PESO:
        obtenido = f"{formatear_decimal(unidades)} kg"
    else:
        obtenido = f"{formatear_decimal(unidades)} unidades"
    fraccionado = paquete.producto_fraccionado

    try:
        _, fraccionado, propuesta = ejecutar_operacion(
            request.user,
            "Fraccionamiento de producto",
            f'{paquetes} de "{paquete.nombre}" → {obtenido} de "{fraccionado.nombre}"',
            paquete.fraccionar,
            cantidad,
            antes=lambda: del_producto(paquete),
            despues=lambda _: del_producto(paquete),
            detalle_falla=(
                f'Se intentó fraccionar {paquetes} de "{paquete.nombre}". El stock no cambió.'
            ),
        )
    except ValidationError as error:
        # Lo que informe el modelo al fraccionar, en su campo si lo tiene.
        errores = error.message_dict if hasattr(error, "error_dict") else {None: error.messages}
        for campo, mensajes in errores.items():
            for mensaje in mensajes:
                form.add_error(campo if campo in form.fields else None, mensaje)
        return render(request, PLANTILLA_FRACCIONAR, {"paquete": paquete, "form": form})
    except Exception:
        messages.error(request, "No se pudo fraccionar el producto. Intente nuevamente.")
    else:
        if cantidad == 1:
            messages.success(request, f'Se fraccionó 1 paquete de "{paquete.nombre}" con éxito.')
        else:
            messages.success(
                request, f'Se fraccionaron {paquetes} de "{paquete.nombre}" con éxito.'
            )
        # Si el fraccionado es expirable (hay propuesta, aunque esté vacía), se
        # pide la carga de sus lotes. Si eso falla, el fraccionamiento queda
        # hecho: se avisa y los lotes se cargan después.
        if propuesta is not None:
            try:
                carga = solicitar_carga_de_lotes(request, fraccionado, propuesta)
            except Exception:
                messages.warning(
                    request,
                    f'No se pudo solicitar la carga de lotes de "{fraccionado.nombre}". '
                    "Puede cargarlos desde la pantalla de inventario.",
                )
            else:
                if carga:
                    # HTMX sigue la redirección y muestra la ventana de los lotes.
                    return redirect(carga)

    # Recarga la pantalla del inventario (con sus filtros), que muestra el mensaje.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


# ---------------------------------------------------------------------------- auditoría


def fotos_de_la_modificacion(producto, fotos):
    """
    Antes de la modificación: el producto y, si es un paquete con fraccionado,
    el fraccionado (afectado: toma del paquete su nombre, sus clasificaciones y
    su precio).
    """
    fotos["anterior"] = {"producto": datos_del_producto(producto)}
    fraccionado = getattr(producto, "producto_fraccionado", None)
    fotos["fraccionado"] = None if fraccionado is None else datos_del_producto(fraccionado)
    return fotos["anterior"]


def despues_de_la_modificacion(producto, fotos):
    """Después de la modificación: el producto y lo que le cambió al fraccionado."""
    posterior = {"producto": datos_del_producto(producto)}
    if fotos["fraccionado"] is not None:
        agregar_afectado(
            fotos["anterior"],
            posterior,
            "fraccionado",
            fotos["fraccionado"],
            datos_del_producto(producto.producto_fraccionado),
            ("cod_producto", "nombre"),
        )
    return posterior


def descuentos_por_expiracion(paquete):
    """Los descuentos por expiración que se dan de baja con el paquete y su fraccionado."""
    from apps.descuentos.models import DescPorExpiracion

    productos = [paquete.pk]
    fraccionado = getattr(paquete, "producto_fraccionado", None)
    if fraccionado is not None:
        productos.append(fraccionado.pk)
    return list(DescPorExpiracion.objects.filter(producto_id__in=productos, baja=False))


def fotos_de_la_baja(paquete, fotos):
    """Antes de la baja: el paquete con su fraccionado y sus descuentos por expiración."""
    fotos["anterior"] = del_producto(paquete)
    fotos["descuentos"] = [
        (descuento, instancia(descuento)) for descuento in descuentos_por_expiracion(paquete)
    ]
    return fotos["anterior"]


def despues_de_la_baja(paquete, fotos):
    """Después de la baja: los productos dados de baja y sus descuentos, como afectados."""
    posterior = del_producto(paquete)
    for numero, (descuento, antes) in enumerate(fotos["descuentos"]):
        agregar_afectado(
            fotos["anterior"],
            posterior,
            "descuento por expiración" + ("" if numero == 0 else f" {numero + 1}"),
            antes,
            instancia(type(descuento).objects.get(pk=descuento.pk)),
            ("nombre_desc",),
        )
    return posterior
