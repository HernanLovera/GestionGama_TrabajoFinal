import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django_htmx.http import HttpResponseClientRedirect

from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import ProductoEmpaquetado
from apps.proveedores.models import ItemCatalogoPrecios, RespuestaProveedor
from apps.usuarios.servicios import tiene_permiso

from ..forms import (
    AgregarProductoPedidoConsultaForm,
    BusquedaProductoPedidoForm,
    ProductosPedidoConsultaForm,
)
from ..models import Pedido
from .crear import SIN_ACCESO, SUGERENCIAS, aviso

registro = logging.getLogger(__name__)

PLANTILLA_PRODUCTOS = "pedidos/partials/_modal_productos_pedido_consulta.html"
PLANTILLA_LISTA = "pedidos/partials/_lista_productos_pedido_consulta.html"
PLANTILLA_SUGERENCIAS = "pedidos/partials/_sugerencias_pedido_consulta.html"
PLANTILLA_CONFIRMAR = "pedidos/partials/_modal_confirmar_pedido_consulta.html"
PLANTILLA_CANCELAR = "pedidos/partials/_modal_cancelar_pedido_consulta.html"


def respuesta_de(request, pk, en_la_ventana=False):
    """
    La respuesta del proveedor de la dirección, con su proveedor y su consulta.
    Devuelve la respuesta y None, o None y la ventana de aviso si no existe.
    """
    respuesta = (
        RespuestaProveedor.objects.select_related("proveedor", "consulta").filter(pk=pk).first()
    )
    if respuesta is None:
        return None, aviso(request, "La consulta no existe.", en_la_ventana)
    return respuesta, None


def ventana_de_productos_consulta(request, form, respuesta):
    """La ventana "Realizar pedido", con lo que se había cargado y sus errores."""
    return render(
        request,
        PLANTILLA_PRODUCTOS,
        {
            "respuesta": respuesta,
            "de_la_consulta": form.de_la_consulta,
            "filas": form.filas,
            "errores": form.non_field_errors(),
        },
    )


# ---------------------------------------------------------------------------- la ventana


@login_required
def pedido_desde_consulta(request, pk):
    """
    Botón "Realizar pedido" de una oferta del análisis: la ventana con los
    productos que el proveedor ofreció, fijos, y el buscador de su catálogo.
    Si la consulta ya no está respondida o el proveedor no ofreció nada, lo
    informa.
    """
    if not tiene_permiso(request.user, "pedidos.realizar_pedido"):
        return aviso(request, SIN_ACCESO)
    respuesta, no_existe = respuesta_de(request, pk)
    if no_existe:
        return no_existe

    form = ProductosPedidoConsultaForm(request.GET, respuesta)
    if not form.is_valid() and "proveedor" in form.errors:
        return aviso(request, form.errors["proveedor"][0])
    return ventana_de_productos_consulta(request, form, respuesta)


@login_required
def buscar_producto_pedido_consulta(request, pk):
    """
    Las sugerencias del buscador, como en crear un pedido: hasta 10 filas del
    catálogo del proveedor de la respuesta que se pueden pedir, cuyo producto
    contiene el texto en el nombre o en el código, ordenadas por nombre.
    """
    if not tiene_permiso(request.user, "pedidos.realizar_pedido"):
        return render(request, PLANTILLA_SUGERENCIAS, {"sin_acceso": SIN_ACCESO})
    respuesta, no_existe = respuesta_de(request, pk, en_la_ventana=True)
    if no_existe:
        return no_existe

    # El proveedor es el de la respuesta, no el que diga la pantalla.
    form = BusquedaProductoPedidoForm(
        {"busqueda": request.GET.get("busqueda", ""), "proveedor": respuesta.proveedor_id}
    )
    form.is_valid()
    termino = form.cleaned_data.get("busqueda", "")
    proveedor = form.cleaned_data.get("proveedor")
    sugerencias = []
    if termino and proveedor is not None:
        filas = ItemCatalogoPrecios.datos_para_pedido().filter(catalogo__proveedor=proveedor)
        coincide = Q(nombre__icontains=termino) | Q(cod_producto__icontains=termino)
        productos = list(
            ProductoEmpaquetado.objects.filter(
                coincide, baja=False, cod_producto__in=filas.values("cod_producto")
            ).order_by("nombre", "pk")[:SUGERENCIAS]
        )
        por_codigo = {
            fila.cod_producto: fila
            for fila in filas.filter(cod_producto__in=[p.cod_producto for p in productos])
        }
        sugerencias = [(por_codigo[p.cod_producto], p) for p in productos]
    return render(
        request,
        PLANTILLA_SUGERENCIAS,
        {"respuesta": respuesta, "sugerencias": sugerencias, "termino": termino},
    )


@login_required
@require_POST
def agregar_producto_pedido_consulta(request, pk):
    """
    Elegir una sugerencia: agrega su fila a la tabla (o informa por qué no) y
    devuelve la tabla, con los productos de la consulta. No registra nada.
    """
    if not tiene_permiso(request.user, "pedidos.realizar_pedido"):
        return aviso(request, SIN_ACCESO, en_la_ventana=True)
    respuesta, no_existe = respuesta_de(request, pk, en_la_ventana=True)
    if no_existe:
        return no_existe

    form = AgregarProductoPedidoConsultaForm(request.POST, respuesta)
    form.is_valid()
    if "proveedor" in form.errors:
        return aviso(request, form.errors["proveedor"][0], en_la_ventana=True)
    return render(
        request,
        PLANTILLA_LISTA,
        {
            "de_la_consulta": form.de_la_consulta,
            "filas": form.filas,
            "errores": form.non_field_errors(),
        },
    )


# ---------------------------------------------------------------------------- confirmar


@login_required
@require_POST
def confirmar_pedido_consulta(request, pk):
    """
    "Aceptar": si todo es válido, pregunta si está seguro, con cada producto
    (primero los de la consulta), su precio y el total. Si no, vuelve a la
    ventana con cada error. Todavía no registra nada.
    """
    if not tiene_permiso(request.user, "pedidos.realizar_pedido"):
        return aviso(request, SIN_ACCESO)
    respuesta, no_existe = respuesta_de(request, pk)
    if no_existe:
        return no_existe

    form = ProductosPedidoConsultaForm(request.POST, respuesta)
    if not form.is_valid():
        if "proveedor" in form.errors:
            return aviso(request, form.errors["proveedor"][0])
        return ventana_de_productos_consulta(request, form, respuesta)

    datos = form.datos_validados()
    renglones = [
        (item.producto, item.cant_solicitada, item.precio_unit, item.precio_total)
        for item in form.de_la_consulta
    ] + [
        (
            fila["producto"],
            fila["cantidad"],
            fila["fila"].precio_compra,
            fila["fila"].precio_compra * int(fila["cantidad"]),
        )
        for fila in form.filas
    ]
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "respuesta": respuesta,
            "renglones": renglones,
            "total": sum(renglon[3] for renglon in renglones),
            # Las filas agregadas viajan ocultas hasta "Confirmar" o "Cancelar";
            # el precio, solo para saber si cambió. Los de la consulta no viajan.
            "ocultos": [
                (campo, valor)
                for campo in ("filas", "cantidades", "precios")
                for valor in datos[campo]
            ],
        },
    )


@login_required
@require_POST
def volver_pedido_consulta(request, pk):
    """
    Vuelve a la ventana con lo cargado: "Cancelar" de la confirmación y de la
    pregunta de cancelar. Se vuelve a validar, porque viajó oculto.
    """
    if not tiene_permiso(request.user, "pedidos.realizar_pedido"):
        return aviso(request, SIN_ACCESO)
    respuesta, no_existe = respuesta_de(request, pk)
    if no_existe:
        return no_existe

    form = ProductosPedidoConsultaForm(request.POST, respuesta)
    if not form.is_valid() and "proveedor" in form.errors:
        return aviso(request, form.errors["proveedor"][0])
    return ventana_de_productos_consulta(request, form, respuesta)


@login_required
@require_POST
def cancelar_pedido_consulta(request, pk):
    """
    "Cancelar" (o la X) de la ventana: pregunta si está seguro, porque se
    pierde lo cargado, que viaja oculto para volver con todo si no cancela.
    """
    if not tiene_permiso(request.user, "pedidos.realizar_pedido"):
        return aviso(request, SIN_ACCESO)
    respuesta, no_existe = respuesta_de(request, pk)
    if no_existe:
        return no_existe

    form = ProductosPedidoConsultaForm(request.POST, respuesta)
    if not form.is_valid() and "proveedor" in form.errors:
        return aviso(request, form.errors["proveedor"][0])
    datos = form.datos_validados()
    return render(
        request,
        PLANTILLA_CANCELAR,
        {
            "respuesta": respuesta,
            "ocultos": [
                (campo, valor) for campo in ("filas", "cantidades") for valor in datos[campo]
            ],
        },
    )


# ---------------------------------------------------------------------------- registrar


@login_required
@require_POST
def aplicar_pedido_consulta(request, pk):
    """
    "Confirmar": realiza el pedido desde la consulta (lo registra, finaliza la
    consulta y le manda el correo al proveedor), lo anuncia y lleva a la
    pantalla de pedidos con el mensaje. Si la consulta ya no está respondida,
    lo informa; si el catálogo cambió, vuelve a la ventana; si el correo no
    sale, no queda nada y la pantalla se recarga con el aviso.
    """
    if not tiene_permiso(request.user, "pedidos.realizar_pedido"):
        return aviso(request, SIN_ACCESO)
    respuesta, no_existe = respuesta_de(request, pk)
    if no_existe:
        return no_existe

    form = ProductosPedidoConsultaForm(request.POST, respuesta)
    if not form.is_valid():
        if "proveedor" in form.errors:
            return aviso(request, form.errors["proveedor"][0])
        return ventana_de_productos_consulta(request, form, respuesta)

    productos = form.productos_elegidos()
    cuantos = len(form.de_la_consulta) + len(productos)
    detalle = (
        f"{respuesta.proveedor.nombre_proveedor}: {cuantos} producto{'s' if cuantos != 1 else ''} "
        f"(consulta {respuesta.consulta.cod_consulta})"
    )
    try:
        pedido = Pedido.realizar_desde_consulta(request.user, respuesta, productos)
    except ValidationError as error:
        # Otro usuario realizó un pedido de la consulta o cambió el catálogo.
        respuesta.consulta.refresh_from_db()
        form = ProductosPedidoConsultaForm(request.POST, respuesta)
        if form.is_valid():
            form.add_error(None, error.messages)
        if "proveedor" in form.errors:
            return aviso(request, form.errors["proveedor"][0])
        return ventana_de_productos_consulta(request, form, respuesta)
    except Exception as falla:
        registro.exception("No se pudo enviar el correo del pedido al proveedor.")
        operacion_realizada.send_robust(
            sender=None,
            usuario=request.user,
            operacion="Pedido de mercancía",
            detalle=f"a {detalle}",
            exito=False,
            error=str(falla),
        )
        messages.error(request, "No se pudo enviar el correo al proveedor. Intente nuevamente.")
        respuesta_http = HttpResponse()
        respuesta_http["HX-Refresh"] = "true"
        return respuesta_http

    operacion_realizada.send_robust(
        sender=None,
        usuario=request.user,
        operacion="Pedido de mercancía",
        detalle=f"{pedido.cod_pedido} a {detalle}",
        exito=True,
        error=None,
    )
    messages.success(request, f"Pedido {pedido.cod_pedido} realizado con éxito.")
    return HttpResponseClientRedirect(reverse("pedidos:pedidos"))
