from urllib.parse import urlencode

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import render

from apps.inventario.models import formatear_decimal
from apps.usuarios.models import Usuario
from apps.usuarios.servicios import tiene_permiso

from ..forms import FiltroReservasForm, FiltroVentasForm
from ..models import Reserva, Venta
from ..servicios import cancelar_reservas_vencidas

VENTAS_RESERVAS_POR_PAGINA = 15
PLANTILLA_COMPLETA = "ventas/ventas.html"
PLANTILLA_FILTRADO = "ventas/partials/_respuesta_filtrado.html"
PLANTILLA_PRODUCTOS = "ventas/partials/_modal_productos.html"
PLANTILLA_PRODUCTOS_RESERVA = "ventas/partials/_modal_productos_reserva.html"
PLANTILLA_SIN_ACCESO = "sin_acceso.html"
# Ventana común del sistema: informa por qué no se puede seguir y solo ofrece cerrarla.
PLANTILLA_AVISO = "partials/_modal_aviso.html"


@login_required
def ventas(request):
    """
    Muestra la pantalla de ventas, con dos pestañas. La de ventas tiene la
    lista, filtrada por estado, cajero, fecha y método de pago y buscada por
    código, de la más reciente a la más antigua y paginada. La de reservas la
    arma mostrar_reservas.

    Si la petición viene de HTMX (el usuario filtró, buscó o pasó de página),
    devuelve solo la lista y el contador. Mostrar la lista no modifica nada.

    Sin el permiso de ver las ventas, muestra que no tiene acceso.
    """
    if not tiene_permiso(request.user, "ventas.ver_ventas"):
        return render(request, PLANTILLA_SIN_ACCESO, {"pantalla": "las ventas"})

    # Los filtros llegan en la URL y pueden escribirse a mano: el formulario
    # los controla sin dar error (una pestaña desconocida es la de ventas).
    filtros = FiltroVentasForm(request.GET).filtros()
    if filtros["pestana"] == "reservas":
        return mostrar_reservas(request)

    consulta = Venta.objects.select_related("usuario").annotate(cantidad_items=Count("items"))

    # Un filtro vacío no restringe, como "Todos". Un valor que no corresponde a
    # ninguna opción (escrito a mano en la URL) no encuentra ninguna venta, en
    # lugar de dar error o de ignorarse.
    if filtros["sin_resultados"]:
        consulta = consulta.none()
    if filtros["estado"]:
        consulta = consulta.filter(estado=filtros["estado"])
    if filtros["metodo_de_pago"]:
        consulta = consulta.filter(metodo_de_pago=filtros["metodo_de_pago"])
    if filtros["id_cajero"] is not None:
        consulta = consulta.filter(usuario_id=filtros["id_cajero"])
    if filtros["dia"] is not None:
        # La jornada se toma en la hora local: __date convierte la fecha y hora
        # guardada a la zona horaria del sistema.
        consulta = consulta.filter(fecha_hora__date=filtros["dia"])
    if filtros["q"]:
        consulta = consulta.filter(cod_venta__icontains=filtros["q"])
    consulta = consulta.order_by("-fecha_hora", "-pk")

    total_resultados = consulta.count()

    paginador = Paginator(consulta, VENTAS_RESERVAS_POR_PAGINA)
    pagina = paginador.get_page(request.GET.get("page"))
    rango_paginas = paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1)

    # La paginación conserva los filtros: los enlaces llevan solo los
    # validados, nunca lo recibido.
    parametros = {
        campo: filtros[campo]
        for campo in ("estado", "cajero", "fecha", "metodo_de_pago", "q")
        if filtros[campo]
    }

    contexto = {
        "pestana": "ventas",
        "ventas": pagina,
        "pagina": pagina,
        "rango_paginas": rango_paginas,
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": total_resultados,
        "filtros": filtros,
        "querystring": urlencode(parametros),
        # Solo los usuarios que registraron alguna venta.
        "cajeros": Usuario.objects.filter(pk__in=Venta.objects.values("usuario")).order_by(
            "nombre_usuario", "apellido_usuario"
        ),
        "metodos_de_pago": Venta.MetodoPago.choices,
    }

    if request.headers.get("HX-Request"):
        return render(request, PLANTILLA_FILTRADO, contexto)
    return render(request, PLANTILLA_COMPLETA, contexto)


@login_required
def productos_venta(request, pk):
    """
    El botón "Ver productos" de una venta: los datos de la venta y sus
    productos, tal como se guardaron al vender, con los totales.

    Es una consulta de solo lectura y no se anuncia.
    """
    if not tiene_permiso(request.user, "ventas.ver_ventas"):
        return render(request, PLANTILLA_AVISO, {"aviso": "No tiene acceso a las ventas."})

    venta = Venta.objects.select_related("usuario", "cliente").filter(pk=pk).first()
    if venta is None:
        return render(request, PLANTILLA_AVISO, {"aviso": "La venta no existe."})

    items = list(venta.items.order_by("pk"))
    # La cantidad sin ceros sobrantes: 2 y 2,5, no 2,00 y 2,50.
    for item in items:
        item.cantidad_texto = formatear_decimal(item.cantidad)
    return render(request, PLANTILLA_PRODUCTOS, {"venta": venta, "items": items})


def mostrar_reservas(request):
    """
    La pestaña de reservas: la lista, filtrada por estado y por cliente y
    buscada por código, de la más reciente a la más antigua y paginada como la
    de ventas. Los filtros se leen solo con FiltroReservasForm: si no es válido
    (un valor escrito a mano que no es una opción), no se muestra ninguna
    reserva, en lugar de dar error.

    Antes cancela las reservas vencidas: aparecen anuladas.

    Si la petición viene de HTMX, devuelve solo la lista y el contador.
    La vista que la llama ya controló la sesión y el permiso de ver las ventas.
    """
    cancelar_reservas_vencidas()
    form = FiltroReservasForm(request.GET)

    consulta = Reserva.objects.select_related("cliente").annotate(cantidad_items=Count("items"))
    if form.is_valid():
        filtros = form.cleaned_data
        if filtros["estado"]:
            consulta = consulta.filter(estado=filtros["estado"])
        if filtros["cliente"]:
            consulta = consulta.filter(cliente=filtros["cliente"])
        if filtros["q"]:
            consulta = consulta.filter(cod_reserva__icontains=filtros["q"])
    else:
        filtros = {}
        consulta = consulta.none()
    consulta = consulta.order_by("-fecha_hora_reservado", "-pk")

    total_resultados = consulta.count()

    paginador = Paginator(consulta, VENTAS_RESERVAS_POR_PAGINA)
    pagina = paginador.get_page(request.GET.get("page"))
    rango_paginas = paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1)

    # La paginación conserva los filtros: los enlaces llevan la pestaña y solo
    # los filtros validados, nunca lo recibido.
    parametros = {"pestana": "reservas"}
    if filtros.get("estado"):
        parametros["estado"] = filtros["estado"]
    if filtros.get("cliente"):
        parametros["cliente"] = filtros["cliente"].pk
    if filtros.get("q"):
        parametros["q"] = filtros["q"]

    contexto = {
        "pestana": "reservas",
        "reservas": pagina,
        "pagina": pagina,
        "rango_paginas": rango_paginas,
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": total_resultados,
        "form_filtro_reservas": form,
        # Lo elegido, para volver a marcarlo: solo lo validado.
        "filtros": filtros,
        "querystring": urlencode(parametros),
    }

    if request.headers.get("HX-Request"):
        return render(request, PLANTILLA_FILTRADO, contexto)
    return render(request, PLANTILLA_COMPLETA, contexto)


@login_required
def productos_reserva(request, pk):
    """
    El botón "Ver productos" de una reserva: los datos de la reserva y sus
    productos, tal como se guardaron al reservar, con los totales.

    Es una consulta de solo lectura y no se anuncia.
    """
    if not tiene_permiso(request.user, "ventas.ver_ventas"):
        return render(request, PLANTILLA_AVISO, {"aviso": "No tiene acceso a las ventas."})

    reserva = Reserva.objects.select_related("cliente").filter(pk=pk).first()
    if reserva is None:
        return render(request, PLANTILLA_AVISO, {"aviso": "La reserva no existe."})

    items = list(reserva.items.order_by("pk"))
    # La cantidad sin ceros sobrantes: 2 y 2,5, no 2,00 y 2,50.
    for item in items:
        item.cantidad_texto = formatear_decimal(item.cantidad)
    return render(request, PLANTILLA_PRODUCTOS_RESERVA, {"reserva": reserva, "items": items})
