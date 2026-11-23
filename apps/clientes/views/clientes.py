import logging
from decimal import Decimal
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.db.models import Value
from django.db.models.functions import Concat
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from apps.auditoria.servicios import instancia
from apps.comun.operaciones import ejecutar_operacion, operacion_realizada
from apps.descuentos.models import DescPorPlazo
from apps.inventario.models import formatear_decimal
from apps.usuarios.servicios import tiene_permiso

from ..auditoria import del_cliente
from ..forms import (
    ClienteAltaForm,
    ClienteModificacionForm,
    FiltroClientesForm,
    ReservaClienteForm,
)
from ..models import (
    Cliente,
    EnlaceReserva,
    disponible_texto,
    importes,
    por_peso,
    repartir_en_lotes,
)
from ..tasks import pesos, ultimo_dia

CLIENTES_POR_PAGINA = 15
PLANTILLA_COMPLETA = "clientes/clientes.html"
# Lo que se devuelve al buscar sin recargar: la tabla y el contador del
# encabezado, que está fuera de la tabla y también cambia.
PLANTILLA_FILTRADO = "clientes/partials/_respuesta_filtrado.html"
PLANTILLA_SIN_ACCESO = "sin_acceso.html"
PLANTILLA_FORMULARIO = "clientes/partials/_modal_cliente.html"
# La confirmación es la misma ventana que usa inventario.
PLANTILLA_CONFIRMAR = "inventario/partials/_modal_confirmar.html"
PLANTILLA_AVISO = "partials/_modal_aviso.html"
# La página del enlace de reserva: la tabla o un mensaje, y sus dos partes, que
# se devuelven solas al usarla (pedidos de HTMX).
PLANTILLA_RESERVA = "clientes/reservar.html"
PLANTILLA_TABLA_RESERVA = "clientes/partials/_tabla_reserva.html"
PLANTILLA_MENSAJE_RESERVA = "clientes/partials/_mensaje_reserva.html"

registro = logging.getLogger(__name__)


@login_required
def clientes(request):
    """
    Muestra la pantalla de clientes con todos los clientes, los activos y los
    dados de baja, ordenados por apellido y nombre, buscados por nombre o por
    DNI y paginados.

    Si la petición viene de HTMX (el usuario buscó o pasó de página), devuelve
    solo la tabla y el contador.

    Sin el permiso de ver los clientes, muestra que no tiene acceso.
    """
    if not tiene_permiso(request.user, "clientes.ver_clientes"):
        return render(request, PLANTILLA_SIN_ACCESO, {"pantalla": "los clientes"})

    filtros = FiltroClientesForm(request.GET).filtros()

    consulta = Cliente.objects.all()
    if filtros["q"]:
        if filtros["campo"] == "dni":
            # El DNI se muestra con puntos: si el usuario los escribe, no cuentan.
            consulta = consulta.filter(dni_cliente__contains=filtros["q"].replace(".", ""))
        else:
            # El nombre completo abarca al nombre y al apellido, y además
            # encuentra lo escrito de corrido, como "Carlos Ben".
            consulta = consulta.annotate(
                nombre_completo=Concat("nombre_cliente", Value(" "), "apellido_cliente")
            ).filter(nombre_completo__icontains=filtros["q"])
    consulta = consulta.order_by("apellido_cliente", "nombre_cliente", "pk")

    total_resultados = consulta.count()

    paginador = Paginator(consulta, CLIENTES_POR_PAGINA)
    pagina = paginador.get_page(request.GET.get("page"))
    rango_paginas = paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1)

    # El DNI se muestra con puntos, como se escribe en el documento.
    for cliente in pagina:
        cliente.dni_con_puntos = f"{int(cliente.dni_cliente):,}".replace(",", ".")

    # Los enlaces de las páginas conservan la búsqueda validada, sin la página.
    parametros = {campo: valor for campo, valor in filtros.items() if valor}

    contexto = {
        "clientes": pagina,
        "pagina": pagina,
        "rango_paginas": rango_paginas,
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": total_resultados,
        "filtros": filtros,
        "querystring": urlencode(parametros),
    }

    if request.htmx:
        return render(request, PLANTILLA_FILTRADO, contexto)
    return render(request, PLANTILLA_COMPLETA, contexto)


def aviso(request, texto):
    """La ventana que informa por qué no se puede seguir y solo ofrece cerrarla."""
    return render(request, PLANTILLA_AVISO, {"aviso": texto})


def recargar():
    """
    Le pide a HTMX que recargue la pantalla de clientes: se vuelve a armar con
    la búsqueda que tenía (está en la dirección) y muestra los mensajes.
    """
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


def nombre_y_dni(cliente):
    """El cliente como lo nombran las confirmaciones: Carlos Benítez (28.456.789)."""
    dni = f"{int(cliente.dni_cliente):,}".replace(",", ".")
    return f"{cliente.nombre_cliente} {cliente.apellido_cliente} ({dni})"


def cliente_a_operar(request, pk, permiso, sin_acceso):
    """
    Controla lo que comparten los pedidos de la modificación y de la baja: que
    el usuario tenga el permiso, y que el cliente exista y esté activo.

    Devuelve el cliente y None, o None y la ventana que informa por qué no se
    puede seguir.
    """
    if not tiene_permiso(request.user, permiso):
        return None, aviso(request, sin_acceso)
    cliente = Cliente.objects.filter(pk=pk).first()
    if cliente is None:
        return None, aviso(request, "El cliente no existe.")
    try:
        cliente.controlar_estado()
    except ValidationError as error:
        return None, aviso(request, error.messages[0])
    return cliente, None


def enviar_correo(request, cliente, asunto, cuerpo, aviso_de_falla):
    """
    Envía el correo al cliente, en el momento. Si falla, la operación ya está
    guardada y se mantiene: la pantalla avisa que el cliente no fue notificado.
    """
    try:
        send_mail(asunto, cuerpo, None, [cliente.correo_cliente])
    except Exception:
        messages.error(request, aviso_de_falla)


# ---------------------------------------------------------------------------- alta


@login_required
def agregar_cliente(request):
    """Botón "Agregar cliente": muestra el formulario vacío del alta."""
    if not tiene_permiso(request.user, "clientes.alta_cliente"):
        return aviso(request, "No tiene acceso para dar de alta clientes.")
    return render(
        request,
        PLANTILLA_FORMULARIO,
        {
            "titulo": "Agregar cliente",
            "url_confirmar": reverse("clientes:confirmar_agregar_cliente"),
            "form": ClienteAltaForm(),
        },
    )


def formulario_del_alta(request, form):
    return render(
        request,
        PLANTILLA_FORMULARIO,
        {
            "titulo": "Agregar cliente",
            "url_confirmar": reverse("clientes:confirmar_agregar_cliente"),
            "form": form,
        },
    )


@login_required
@require_POST
def confirmar_agregar_cliente(request):
    """
    Botón "Aceptar": valida los datos y, si están bien, pregunta si está seguro
    de dar de alta al cliente. Todavía no registra nada. Si algo no es válido,
    vuelve a mostrar el formulario con cada error en su campo.
    """
    if not tiene_permiso(request.user, "clientes.alta_cliente"):
        return aviso(request, "No tiene acceso para dar de alta clientes.")

    form = ClienteAltaForm(request.POST)
    if not form.is_valid():
        return formulario_del_alta(request, form)

    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": (
                "¿Está seguro de que quiere dar de alta al cliente "
                f"{nombre_y_dni(form.instance)}?"
            ),
            "url_aplicar": reverse("clientes:aplicar_agregar_cliente"),
            "url_volver": reverse("clientes:volver_agregar_cliente"),
            # Los datos validados viajan como campos ocultos hasta la confirmación.
            "datos": [(campo, form.cleaned_data[campo]) for campo in form.fields],
        },
    )


@login_required
@require_POST
def volver_agregar_cliente(request):
    """
    Botón "Cancelar" de la confirmación: vuelve al formulario con los datos que
    el usuario había cargado. Se vuelven a validar, porque viajaron ocultos y
    pudieron cambiar: si son válidos, el formulario los muestra validados; si
    no, con el error en cada dato.
    """
    if not tiene_permiso(request.user, "clientes.alta_cliente"):
        return aviso(request, "No tiene acceso para dar de alta clientes.")

    form = ClienteAltaForm(request.POST)
    if form.is_valid():
        form = ClienteAltaForm(initial=form.cleaned_data)
    return formulario_del_alta(request, form)


@login_required
@require_POST
def aplicar_agregar_cliente(request):
    """
    Botón "Confirmar": registra al cliente, anuncia la operación y le envía el
    correo del registro. Después recarga la pantalla, que muestra el mensaje
    arriba de la lista.

    Si los datos ya no son válidos (por ejemplo, otro usuario registró el mismo
    DNI mientras tanto), vuelve al formulario con el error, sin recargar.
    """
    if not tiene_permiso(request.user, "clientes.alta_cliente"):
        return aviso(request, "No tiene acceso para dar de alta clientes.")

    form = ClienteAltaForm(request.POST)
    if not form.is_valid():
        return formulario_del_alta(request, form)

    datos = form.cleaned_data
    nombre = f"{datos['nombre_cliente']} {datos['apellido_cliente']}"
    try:
        cliente = ejecutar_operacion(
            request.user,
            "Alta de cliente",
            nombre,
            Cliente.crear,
            datos["nombre_cliente"],
            datos["apellido_cliente"],
            datos["dni_cliente"],
            datos["correo_cliente"],
            datos["telefono_cliente"],
            despues=lambda creado: {"cliente": instancia(creado)},
        )
    except ValidationError as error:
        form.agregar_errores(error)
        return formulario_del_alta(request, form)
    except Exception:
        messages.error(request, "No se pudo registrar el cliente.")
    else:
        messages.success(request, f'Cliente "{nombre}" registrado con éxito.')
        enviar_correo(
            request,
            cliente,
            "Bienvenido a Gama Ferretería",
            f"Hola {cliente.nombre_cliente}, estás oficialmente registrado como cliente de "
            "Gama Ferretería.\n"
            "Recibirás mediante este medio los avisos de nuestras promociones cuando se "
            "encuentren disponibles, teniendo la posibilidad de reservar productos de dichas "
            "promociones de forma remota.\n\n"
            "Si en algún momento no querés seguir recibiendo notificaciones, comunicate con "
            "nosotros.\n\n-Gama",
            "No se pudo enviar el correo al cliente: no fue notificado de su registro.",
        )
    return recargar()


# ---------------------------------------------------------------------------- modificación


def formulario_de_la_modificacion(request, cliente, form):
    return render(
        request,
        PLANTILLA_FORMULARIO,
        {
            "titulo": "Modificar cliente",
            "url_confirmar": reverse("clientes:confirmar_editar_cliente", args=[cliente.pk]),
            "form": form,
        },
    )


@login_required
def editar_cliente(request, pk):
    """
    Botón de modificar: muestra el formulario con los datos modificables del
    cliente (todos menos el DNI), completos con su información actual.
    """
    cliente, no_se_puede = cliente_a_operar(
        request, pk, "clientes.modificar_cliente", "No tiene acceso para modificar clientes."
    )
    if no_se_puede:
        return no_se_puede
    return formulario_de_la_modificacion(
        request, cliente, ClienteModificacionForm(instance=cliente)
    )


@login_required
@require_POST
def confirmar_editar_cliente(request, pk):
    """
    Botón "Aceptar": valida los cambios y, si están bien, pregunta si está
    seguro de modificar al cliente (con sus datos actuales). Todavía no
    modifica nada.
    """
    cliente, no_se_puede = cliente_a_operar(
        request, pk, "clientes.modificar_cliente", "No tiene acceso para modificar clientes."
    )
    if no_se_puede:
        return no_se_puede

    actual = nombre_y_dni(cliente)
    form = ClienteModificacionForm(request.POST, instance=cliente)
    if not form.is_valid():
        return formulario_de_la_modificacion(request, cliente, form)

    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": f"¿Está seguro de que quiere modificar al cliente {actual}?",
            "url_aplicar": reverse("clientes:aplicar_editar_cliente", args=[pk]),
            "url_volver": reverse("clientes:volver_editar_cliente", args=[pk]),
            # Los cambios validados viajan como campos ocultos hasta la confirmación.
            "datos": [(campo, form.cleaned_data[campo]) for campo in form.fields],
        },
    )


@login_required
@require_POST
def volver_editar_cliente(request, pk):
    """
    Botón "Cancelar" de la confirmación: vuelve al formulario con los cambios.
    Se vuelven a validar, porque viajaron ocultos y pudieron cambiar.
    """
    cliente, no_se_puede = cliente_a_operar(
        request, pk, "clientes.modificar_cliente", "No tiene acceso para modificar clientes."
    )
    if no_se_puede:
        return no_se_puede

    form = ClienteModificacionForm(request.POST, instance=cliente)
    if form.is_valid():
        form = ClienteModificacionForm(initial=form.cleaned_data)
    return formulario_de_la_modificacion(request, cliente, form)


@login_required
@require_POST
def aplicar_editar_cliente(request, pk):
    """
    Botón "Confirmar": guarda los cambios y anuncia la operación, con el nombre
    nuevo. Después recarga la pantalla, que muestra el mensaje arriba de la
    lista. La modificación no envía correo.

    Si los datos ya no son válidos, vuelve al formulario con el error.
    """
    cliente, no_se_puede = cliente_a_operar(
        request, pk, "clientes.modificar_cliente", "No tiene acceso para modificar clientes."
    )
    if no_se_puede:
        return no_se_puede

    form = ClienteModificacionForm(request.POST, instance=Cliente.objects.get(pk=pk))
    if not form.is_valid():
        return formulario_de_la_modificacion(request, cliente, form)

    datos = form.cleaned_data
    nombre = f"{datos['nombre_cliente']} {datos['apellido_cliente']}"
    try:
        ejecutar_operacion(
            request.user,
            "Modificación de cliente",
            nombre,
            cliente.modificar,
            datos["nombre_cliente"],
            datos["apellido_cliente"],
            datos["correo_cliente"],
            datos["telefono_cliente"],
            antes=lambda: del_cliente(cliente),
            despues=lambda _: del_cliente(cliente),
        )
    except ValidationError as error:
        form.agregar_errores(error)
        return formulario_de_la_modificacion(request, cliente, form)
    except Exception:
        messages.error(request, "No se pudo modificar el cliente.")
    else:
        messages.success(request, f'Cliente "{nombre}" modificado con éxito.')
    return recargar()


# ---------------------------------------------------------------------------- baja


@login_required
def baja_cliente(request, pk):
    """
    Botón de dar de baja: si el cliente tiene reservas pendientes, lo informa
    con sus códigos; si no, pregunta si está seguro de darlo de baja, avisando
    lo que el cliente deja de recibir. Todavía no da de baja nada.
    """
    cliente, no_se_puede = cliente_a_operar(
        request, pk, "clientes.baja_cliente", "No tiene acceso para dar de baja clientes."
    )
    if no_se_puede:
        return no_se_puede

    try:
        cliente.controlar_estado(para_la_baja=True)
    except ValidationError as error:
        return aviso(request, error.messages[0])

    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": (
                f"¿Está seguro de que quiere dar de baja al cliente {nombre_y_dni(cliente)}?"
            ),
            "detalle": (
                "El cliente dejará de recibir las notificaciones de promociones y de poder "
                "reservar productos."
            ),
            "url_aplicar": reverse("clientes:aplicar_baja_cliente", args=[pk]),
            "datos": [],
        },
    )


@login_required
@require_POST
def aplicar_baja_cliente(request, pk):
    """
    Botón "Confirmar": da de baja al cliente, anuncia la operación y le envía el
    correo de la baja. Después recarga la pantalla, que muestra el mensaje
    arriba de la lista.

    Si mientras tanto el cliente pasó a tener una reserva pendiente, el modelo
    lo rechaza y la ventana lo informa, sin dar de baja.
    """
    cliente, no_se_puede = cliente_a_operar(
        request, pk, "clientes.baja_cliente", "No tiene acceso para dar de baja clientes."
    )
    if no_se_puede:
        return no_se_puede

    nombre = f"{cliente.nombre_cliente} {cliente.apellido_cliente}"
    try:
        ejecutar_operacion(
            request.user,
            "Baja de cliente",
            nombre,
            cliente.dar_baja,
            antes=lambda: del_cliente(cliente),
            despues=lambda _: del_cliente(cliente),
        )
    except ValidationError as error:
        return aviso(request, error.messages[0])
    except Exception:
        messages.error(request, "No se pudo dar de baja el cliente.")
    else:
        messages.success(request, f'Cliente "{nombre}" dado de baja con éxito.')
        enviar_correo(
            request,
            cliente,
            "Baja de tu registro en Gama",
            f"Hola {cliente.nombre_cliente}:\n"
            "Te informamos que ya no estás registrado como cliente de Gama, así que no "
            "recibirás más avisos de nuevas promociones.\n"
            "Muchas gracias por elegirnos.\n\n-Gama",
            "No se pudo enviar el correo al cliente: debe ser notificado por otro medio.",
        )
    return recargar()


# ---------------------------------------------------------------------------- reactivación


def cliente_a_reactivar(request, pk):
    """
    Controla lo que comparten los pasos de la reactivación: que el usuario
    tenga el permiso, y que el cliente exista y esté dado de baja.

    Devuelve el cliente y None, o None y la ventana que informa por qué no se
    puede seguir.
    """
    if not tiene_permiso(request.user, "clientes.reactivar_cliente"):
        return None, aviso(request, "No tiene acceso para reactivar clientes.")
    cliente = Cliente.objects.filter(pk=pk).first()
    if cliente is None:
        return None, aviso(request, "El cliente no existe.")
    if not cliente.baja:
        return None, aviso(request, "El cliente no está dado de baja.")
    return cliente, None


@login_required
def reactivar_cliente(request, pk):
    """
    Botón "Reactivar": pregunta si está seguro de reactivar al cliente,
    avisando lo que vuelve a recibir. Todavía no reactiva nada.
    """
    cliente, no_se_puede = cliente_a_reactivar(request, pk)
    if no_se_puede:
        return no_se_puede

    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": f"¿Está seguro de que quiere reactivar al cliente {nombre_y_dni(cliente)}?",
            "detalle": (
                "El cliente volverá a recibir las notificaciones de promociones y a poder "
                "reservar productos."
            ),
            "url_aplicar": reverse("clientes:aplicar_reactivar_cliente", args=[pk]),
            "datos": [],
        },
    )


@login_required
@require_POST
def aplicar_reactivar_cliente(request, pk):
    """
    Botón "Aceptar": reactiva al cliente, anuncia la operación y le envía el
    correo de la reactivación. Después recarga la pantalla, que muestra el
    mensaje arriba de la lista.

    Si mientras tanto otro usuario ya lo reactivó, el modelo lo rechaza y la
    ventana lo informa.
    """
    cliente, no_se_puede = cliente_a_reactivar(request, pk)
    if no_se_puede:
        return no_se_puede

    nombre = f"{cliente.nombre_cliente} {cliente.apellido_cliente}"
    try:
        ejecutar_operacion(
            request.user,
            "Reactivación de cliente",
            nombre,
            cliente.reactivar,
            antes=lambda: del_cliente(cliente),
            despues=lambda _: del_cliente(cliente),
        )
    except ValidationError as error:
        return aviso(request, error.messages[0])
    except Exception:
        messages.error(request, "No se pudo reactivar el cliente.")
    else:
        messages.success(request, f'Cliente "{nombre}" reactivado con éxito.')
        enviar_correo(
            request,
            cliente,
            "Reactivación de tu registro en Gama",
            f"Hola {cliente.nombre_cliente}:\n"
            "Te informamos que volviste a estar registrado como cliente de Gama, así que vas "
            "a recibir de nuevo los avisos de nuevas promociones.\n\n-Gama",
            "No se pudo enviar el correo al cliente: debe ser notificado por otro medio.",
        )
    return recargar()


# ---------------------------------------------------------------------------- reserva del cliente
#
# La página que abre el enlace del correo de la promoción. No pide sesión: al
# cliente lo identifica el código del enlace, que se controla en cada paso.


def total_de_la_fila(fila, texto):
    """
    El total de la fila para la cantidad escrita, calculado como la reserva
    (por lote en una expiración); 0 si la cantidad no se puede leer o es tan
    grande que no admite las cuentas.
    """
    try:
        cantidad = Decimal(texto)
        if not cantidad.is_finite() or cantidad <= 0:
            return Decimal("0")
        return sum(
            importes(fila["producto"].precio_venta, parte, fila["porcentaje"])[2]
            for parte, _ in repartir_en_lotes(fila, cantidad)
        )
    except (ArithmeticError, TypeError):
        return Decimal("0")


def encabezado_de_la_promocion(descuento, oferta):
    """
    La línea de la promoción y, en una expiración, un renglón por cada lote
    dentro de la anticipación, del que vence primero al último.
    """
    promocion = f'Promoción "{descuento.nombre_desc}": {descuento.porcentaje_desc} % de descuento'
    if isinstance(descuento, DescPorPlazo):
        return f"{promocion} hasta el {ultimo_dia(descuento, timezone.localdate())}", []
    fila = oferta[0]
    lotes = []
    for vencimiento, unidades in fila["lotes"]:
        if por_peso(fila["producto"]):
            vencen = f"{formatear_decimal(unidades)} kg de este producto vencerán"
        elif unidades == 1:
            vencen = "1 unidad de este producto vencerá"
        else:
            vencen = f"{int(unidades)} unidades de este producto vencerán"
        lotes.append(f"{vencen} el {vencimiento:%d/%m}")
    return promocion, lotes


def responder_reserva(request, plantilla, contexto):
    """
    La página entera al abrirla; al usarla (pedido de HTMX), solo la parte que
    cambia, que reemplaza al panel de la página y cierra la confirmación si
    estaba abierta.
    """
    if not request.htmx:
        return render(request, PLANTILLA_RESERVA, {**contexto, "parte": plantilla})
    respuesta = render(request, plantilla, {**contexto, "cerrar_confirmacion": True})
    respuesta["HX-Retarget"] = "#reserva"
    respuesta["HX-Reswap"] = "outerHTML"
    return respuesta


def mensaje_de_reserva(request, mensaje, nombre=None, despues=""):
    """El panel con solo un mensaje: el del enlace, el de la reserva registrada o el de Cancelar."""
    return responder_reserva(
        request,
        PLANTILLA_MENSAJE_RESERVA,
        {"mensaje": mensaje, "nombre": nombre, "despues": despues},
    )


def tabla_de_reserva(request, codigo, descuento, oferta, form, aviso_general=None):
    """
    El panel con la promoción y la tabla de sus productos. Con el formulario
    enviado, conserva las marcas y las cantidades escritas, con sus errores.
    """
    marcados = (form["producto"].value() or []) if form.is_bound else []
    filas = []
    total = Decimal("0")
    for fila in oferta:
        producto = fila["producto"]
        codigo_producto = producto.cod_producto
        marcado = codigo_producto in marcados
        cantidad = form[f"cantidad_{codigo_producto}"].value() if marcado else "1"
        total_fila = total_de_la_fila(fila, cantidad)
        if marcado:
            total += total_fila
        por_kilo = " el kg" if por_peso(producto) else ""
        filas.append(
            {
                "codigo": codigo_producto,
                "nombre": producto.nombre,
                "precio": pesos(producto.precio_venta) + por_kilo,
                "porcentaje": f"{fila['porcentaje']} %",
                "rebajado": pesos(descuento.precio_rebajado(producto)) + por_kilo,
                "disponible": disponible_texto(fila),
                "cantidad": cantidad or "",
                "marcado": marcado,
                "total": pesos(total_fila),
                "errores": form.errors.get(f"cantidad_{codigo_producto}", []),
                "paso": "0.01" if por_peso(producto) else "1",
                # Para el script y para comparar al enviar: lo que se muestra.
                "precio_valor": f"{producto.precio_venta:.2f}",
                "porcentaje_valor": fila["porcentaje"],
                "lotes": " ".join(str(unidades) for _, unidades in fila["lotes"]),
            }
        )
    promocion, lotes = encabezado_de_la_promocion(descuento, oferta)
    errores_generales = list(form.errors.get("producto", [])) + list(form.non_field_errors())
    if aviso_general:
        errores_generales.append(aviso_general)
    return responder_reserva(
        request,
        PLANTILLA_TABLA_RESERVA,
        {
            "codigo": codigo,
            "promocion": promocion,
            "lotes": lotes,
            "filas": filas,
            "total": pesos(total),
            "form": form,
            "errores_generales": errores_generales,
        },
    )


@require_GET
def reservar(request, codigo):
    """
    Abre el enlace: muestra la promoción y la tabla de sus productos, como
    están en este momento. Abrirla no registra ni gasta nada. Si el enlace no
    se puede usar, muestra solo por qué.
    """
    try:
        _, descuento, oferta = EnlaceReserva.abrir(codigo)
    except ValidationError as error:
        return mensaje_de_reserva(request, error.messages[0])
    return tabla_de_reserva(request, codigo, descuento, oferta, ReservaClienteForm(oferta))


@require_POST
def confirmar_reserva(request, codigo):
    """
    Botón "Realizar reserva": valida lo marcado y, si está bien, pregunta si
    está seguro de realizar la reserva, con el total. Todavía no registra
    nada. Si algo no es válido o cambió, vuelve a mostrar la tabla actual con
    los errores.
    """
    try:
        _, descuento, oferta = EnlaceReserva.abrir(codigo)
    except ValidationError as error:
        return mensaje_de_reserva(request, error.messages[0])

    form = ReservaClienteForm(oferta, request.POST)
    if not form.is_valid():
        return tabla_de_reserva(request, codigo, descuento, oferta, form)

    cantidades = form.cleaned_data["cantidades"]
    mostrados = form.cleaned_data["mostrados"]
    total = sum(total_de_la_fila(form.filas[cod], str(cant)) for cod, cant in cantidades.items())
    # Los datos validados viajan como campos ocultos hasta "Aceptar".
    datos = [("producto", cod) for cod in cantidades]
    for cod, cantidad in cantidades.items():
        precio, porcentaje = mostrados[cod]
        datos += [
            (f"cantidad_{cod}", cantidad),
            (f"precio_{cod}", f"{precio:.2f}"),
            (f"porcentaje_{cod}", porcentaje),
        ]
    respuesta = render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": "¿Estás seguro de que querés realizar la reserva?",
            "detalle": f"Total: {pesos(total)}",
            "url_aplicar": reverse("clientes:aplicar_reserva", args=[codigo]),
            "datos": datos,
            "mensaje_carga": "Registrando la reserva",
        },
    )
    # La confirmación se abre sobre la tabla, en el contenedor de las ventanas.
    respuesta["HX-Retarget"] = "#modal-contenedor"
    respuesta["HX-Reswap"] = "innerHTML"
    return respuesta


@require_POST
def aplicar_reserva(request, codigo):
    """
    Botón "Aceptar" de la confirmación: vuelve a validar todo con los datos de
    este momento y registra la reserva, gasta el enlace y lo anuncia. Muestra
    el mensaje de la reserva registrada.

    Si algo cambió o ya no alcanza, no registra nada ni gasta el enlace y
    muestra la tabla actual con los errores, para corregir y volver a enviar.
    Una falla inesperada tampoco registra nada: se informa y se anuncia.
    """
    try:
        enlace, descuento, oferta = EnlaceReserva.abrir(codigo)
    except ValidationError as error:
        return mensaje_de_reserva(request, error.messages[0])

    form = ReservaClienteForm(oferta, request.POST)
    if not form.is_valid():
        return tabla_de_reserva(request, codigo, descuento, oferta, form)

    try:
        reserva = EnlaceReserva.reservar(
            codigo, form.cleaned_data["cantidades"], form.cleaned_data["mostrados"]
        )
    except ValidationError as error:
        if getattr(error, "code", None) == "enlace":
            return mensaje_de_reserva(request, error.messages[0])
        # Algo cambió entre la validación y el registro: se vuelve a validar con
        # los datos de ahora, que muestran el error.
        try:
            _, descuento, oferta = EnlaceReserva.abrir(codigo)
        except ValidationError as error_del_enlace:
            return mensaje_de_reserva(request, error_del_enlace.messages[0])
        form = ReservaClienteForm(oferta, request.POST)
        form.is_valid()
        return tabla_de_reserva(request, codigo, descuento, oferta, form)
    except Exception as falla:
        registro.exception("No se pudo registrar la reserva del enlace.")
        operacion_realizada.send_robust(
            sender=None,
            usuario=None,
            operacion="Nueva reserva",
            detalle=nombre_y_dni(enlace.cliente),
            exito=False,
            error=str(falla),
        )
        return tabla_de_reserva(
            request,
            codigo,
            descuento,
            oferta,
            form,
            aviso_general="No se pudo registrar la reserva. Intentá nuevamente.",
        )

    operacion_realizada.send_robust(
        sender=None,
        usuario=None,
        operacion="Nueva reserva",
        detalle=f"{reserva.cod_reserva} de {nombre_y_dni(enlace.cliente)}",
        exito=True,
        error=None,
    )
    return mensaje_de_reserva(
        request,
        f"Tu reserva {reserva.cod_reserva} quedó registrada. Te esperamos en Gama para retirarla. "
        "Tu reserva queda disponible durante 48 horas.",
        nombre=enlace.cliente.nombre_cliente,
        despues="Ya podés cerrar esta pestaña",
    )


@require_GET
def cancelar_reserva(request, codigo):
    """
    Botón "Cancelar": no registra nada ni gasta el enlace (el sistema no puede
    saber cuándo el cliente cierra la pestaña, así que gastarlo por cancelar no
    tendría sentido). Informa hasta cuándo se puede volver a usar.
    """
    try:
        enlace, _, _ = EnlaceReserva.abrir(codigo)
    except ValidationError as error:
        return mensaje_de_reserva(request, error.messages[0])
    vence = timezone.localtime(enlace.vencimiento)
    return mensaje_de_reserva(
        request,
        "No se realizó ninguna reserva. Podés volver a usar el enlace hasta el "
        f"{vence:%d/%m/%Y} a las {vence:%H:%M}.",
        despues="Ya podés cerrar esta pestaña",
    )
