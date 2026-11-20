from urllib.parse import urlencode

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render

from apps.usuarios.servicios import tiene_permiso

from ..forms import FiltroPedidosForm
from ..models import Pedido
from .crear import aviso

PEDIDOS_POR_PAGINA = 15
PLANTILLA_PEDIDOS = "pedidos/pedidos.html"
PLANTILLA_TABLA = "pedidos/partials/_tabla_pedidos.html"
PLANTILLA_SIN_ACCESO = "sin_acceso.html"
PLANTILLA_PEDIDO = "pedidos/partials/_modal_pedido.html"


@login_required
def pedidos(request):
    """
    La pantalla de pedidos: todos, del más nuevo al más viejo, buscados por
    código y filtrados por estado y por un día (el de creación o el de
    finalización), paginados. Si la petición viene de HTMX (el usuario buscó,
    filtró o pasó de página), devuelve solo la tabla y el contador.
    """
    if not tiene_permiso(request.user, "pedidos.ver_pedidos"):
        return render(request, PLANTILLA_SIN_ACCESO, {"pantalla": "los pedidos"})

    filtros = FiltroPedidosForm(request.GET).filtros()
    lista = Pedido.objects.select_related("proveedor")
    if filtros["q"]:
        lista = lista.filter(cod_pedido__icontains=filtros["q"])
    if filtros["estado"]:
        lista = lista.filter(estado_pedido=filtros["estado"])
    if filtros["fecha"]:
        # El día se toma en la hora local: __date convierte la fecha y hora
        # guardada a la zona horaria del sistema antes de comparar.
        lista = lista.filter(
            Q(fecha_hora_creacion__date=filtros["fecha"])
            | Q(fecha_hora_finalizacion__date=filtros["fecha"])
        )
    lista = lista.order_by("-fecha_hora_creacion", "-pk")

    paginador = Paginator(lista, PEDIDOS_POR_PAGINA)
    pagina = paginador.get_page(request.GET.get("page"))
    # Los enlaces de las páginas conservan lo validado, sin la página.
    validados = {
        "q": filtros["q"],
        "estado": filtros["estado"],
        "fecha": filtros["fecha"].isoformat() if filtros["fecha"] else "",
    }
    contexto = {
        "pedidos": pagina,
        "pagina": pagina,
        "rango_paginas": paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1),
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": paginador.count,
        "filtros": filtros,
        "estados": [
            ("", "Todos"),
            (Pedido.Estado.PENDIENTE, "Pendientes"),
            (Pedido.Estado.RECIBIDO, "Recibidos"),
            (Pedido.Estado.RECHAZADO, "Rechazados"),
        ],
        "querystring": urlencode({campo: valor for campo, valor in validados.items() if valor}),
    }
    if request.htmx:
        return render(request, PLANTILLA_TABLA, contexto)
    return render(request, PLANTILLA_PEDIDOS, contexto)


@login_required
def ver_pedido(request, pk):
    """
    Botón "Ver" de la pantalla: la ventana con los datos del pedido, sus
    productos (en el orden en que se cargaron) con la cantidad y el precio
    total, y el total del pedido. Es una consulta: no se anuncia.
    """
    if not tiene_permiso(request.user, "pedidos.ver_pedidos"):
        return aviso(request, "No tiene acceso a los pedidos.")
    pedido = Pedido.objects.select_related("proveedor", "usuario").filter(pk=pk).first()
    if pedido is None:
        return aviso(request, "El pedido no existe.")

    items = list(pedido.items.select_related("producto").order_by("pk"))
    return render(
        request,
        PLANTILLA_PEDIDO,
        {
            "pedido": pedido,
            "items": items,
            "total": sum(item.precio_total_compra for item in items),
        },
    )
