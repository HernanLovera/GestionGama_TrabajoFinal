import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django_htmx.http import HttpResponseClientRedirect

from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import ProductoEmpaquetado
from apps.proveedores.models import ItemCatalogoPrecios
from apps.usuarios.servicios import tiene_permiso

from ..forms import (
    PROVEEDOR_INEXISTENTE,
    AgregarProductoPedidoForm,
    BusquedaProductoPedidoForm,
    ProductosPedidoForm,
    ProveedorPedidoForm,
)
from ..models import Pedido

registro = logging.getLogger(__name__)

SUGERENCIAS = 10
SIN_ACCESO = "No tiene acceso para realizar pedidos."
PLANTILLA_PROVEEDOR = "pedidos/partials/_modal_proveedor_pedido.html"
PLANTILLA_PRODUCTOS = "pedidos/partials/_modal_productos_pedido.html"
PLANTILLA_LISTA = "pedidos/partials/_lista_productos_pedido.html"
PLANTILLA_SUGERENCIAS = "pedidos/partials/_sugerencias_pedido.html"
PLANTILLA_CONFIRMAR = "pedidos/partials/_modal_confirmar_pedido.html"
PLANTILLA_CANCELAR = "pedidos/partials/_modal_cancelar_pedido.html"
PLANTILLA_AVISO = "partials/_modal_aviso.html"


def aviso(request, texto, en_la_ventana=False):
    """
    La ventana que informa por qué no se puede seguir y solo ofrece cerrarla.
    Con en_la_ventana, va al contenedor de las ventanas aunque el pedido
    esperara otro destino (agregar un producto reemplaza solo la tabla).
    """
    respuesta = render(request, PLANTILLA_AVISO, {"aviso": texto})
    if en_la_ventana:
        respuesta["HX-Retarget"] = "#modal-contenedor"
        respuesta["HX-Reswap"] = "innerHTML"
    return respuesta


def ventana_de_productos(request, form, proveedor):
    """La ventana "Agregar productos", con lo que se había cargado y sus errores."""
    return render(
        request,
        PLANTILLA_PRODUCTOS,
        {
            "proveedor": proveedor,
            "filas": getattr(form, "filas", []) if form is not None else [],
            "errores": form.non_field_errors() if form is not None else [],
        },
    )


# ---------------------------------------------------------------------------- el proveedor


@login_required
def nuevo_pedido(request):
    """Botón "Crear pedido": la ventana para elegir el proveedor."""
    if not tiene_permiso(request.user, "pedidos.realizar_pedido"):
        return aviso(request, SIN_ACCESO)
    return render(
        request,
        PLANTILLA_PROVEEDOR,
        {"proveedores": ProveedorPedidoForm().fields["proveedor"].queryset},
    )


@login_required
@require_POST
def productos_pedido(request):
    """
    "Aceptar" del proveedor: si se eligió uno al que se le puede pedir, abre la
    ventana de los productos; si no, vuelve a mostrar la del proveedor con el
    error.
    """
    if not tiene_permiso(request.user, "pedidos.realizar_pedido"):
        return aviso(request, SIN_ACCESO)

    form = ProveedorPedidoForm(request.POST)
    if not form.is_valid():
        return render(
            request,
            PLANTILLA_PROVEEDOR,
            {"proveedores": form.fields["proveedor"].queryset, "errores": form.errors["proveedor"]},
        )
    return ventana_de_productos(request, None, form.cleaned_data["proveedor"])


# ---------------------------------------------------------------------------- los productos


@login_required
def buscar_producto_pedido(request):
    """
    Las sugerencias del buscador, a medida que se escribe: hasta 10 filas del
    catálogo del proveedor que se pueden pedir, cuyo producto contiene el texto
    en el nombre o en el código, ordenadas por el nombre del producto.
    """
    if not tiene_permiso(request.user, "pedidos.realizar_pedido"):
        return render(request, PLANTILLA_SUGERENCIAS, {"sin_acceso": SIN_ACCESO})

    form = BusquedaProductoPedidoForm(request.GET)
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
    return render(request, PLANTILLA_SUGERENCIAS, {"sugerencias": sugerencias, "termino": termino})


@login_required
@require_POST
def agregar_producto_pedido(request):
    """
    Elegir una sugerencia: agrega su fila a la tabla (o informa por qué no) y
    devuelve la tabla, que reemplaza a la anterior. No registra nada.
    """
    if not tiene_permiso(request.user, "pedidos.realizar_pedido"):
        return aviso(request, SIN_ACCESO, en_la_ventana=True)

    form = AgregarProductoPedidoForm(request.POST)
    form.is_valid()
    if "proveedor" in form.errors:
        return aviso(request, PROVEEDOR_INEXISTENTE, en_la_ventana=True)
    return render(
        request, PLANTILLA_LISTA, {"filas": form.filas, "errores": form.non_field_errors()}
    )


# ---------------------------------------------------------------------------- confirmar


@login_required
@require_POST
def confirmar_pedido(request):
    """
    "Aceptar" de los productos: si todo es válido, pregunta si está seguro, con
    cada producto, su precio y el total. Si no, vuelve a la ventana de los
    productos con cada error. Todavía no registra nada.
    """
    if not tiene_permiso(request.user, "pedidos.realizar_pedido"):
        return aviso(request, SIN_ACCESO)

    form = ProductosPedidoForm(request.POST)
    if not form.is_valid():
        if "proveedor" in form.errors:
            return aviso(request, PROVEEDOR_INEXISTENTE)
        return ventana_de_productos(request, form, form.cleaned_data["proveedor"])

    datos = form.datos_validados()
    filas = [
        dict(fila, subtotal=fila["fila"].precio_compra * int(fila["cantidad"]))
        for fila in form.filas
    ]
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "proveedor": form.cleaned_data["proveedor"],
            "filas": filas,
            "total": sum(fila["subtotal"] for fila in filas),
            # Los datos validados viajan ocultos hasta "Confirmar" o "Cancelar";
            # el precio, solo para saber si cambió (el del pedido sale del catálogo).
            "ocultos": [
                (campo, valor)
                for campo in ("proveedor", "filas", "cantidades", "precios")
                for valor in datos[campo]
            ],
        },
    )


@login_required
@require_POST
def volver_pedido(request):
    """
    Vuelve a la ventana de los productos con lo cargado: "Cancelar" de la
    confirmación y de la pregunta de cancelar. Se vuelve a validar, porque viajó
    oculto: si algo ya no sirve, la ventana lo muestra.
    """
    if not tiene_permiso(request.user, "pedidos.realizar_pedido"):
        return aviso(request, SIN_ACCESO)

    form = ProductosPedidoForm(request.POST)
    if not form.is_valid() and "proveedor" in form.errors:
        return aviso(request, PROVEEDOR_INEXISTENTE)
    return ventana_de_productos(request, form, form.cleaned_data["proveedor"])


@login_required
@require_POST
def cancelar_pedido(request):
    """
    "Cancelar" (o la X) de la ventana de los productos: pregunta si está seguro,
    porque se pierde lo cargado. Lo cargado viaja oculto, para volver con todo
    si no cancela.
    """
    if not tiene_permiso(request.user, "pedidos.realizar_pedido"):
        return aviso(request, SIN_ACCESO)

    form = ProductosPedidoForm(request.POST)
    if not form.is_valid() and "proveedor" in form.errors:
        return aviso(request, PROVEEDOR_INEXISTENTE)
    datos = form.datos_validados()
    return render(
        request,
        PLANTILLA_CANCELAR,
        {
            "ocultos": [
                (campo, valor)
                for campo in ("proveedor", "filas", "cantidades")
                for valor in datos[campo]
            ]
        },
    )


# ---------------------------------------------------------------------------- registrar


@login_required
@require_POST
def aplicar_pedido(request):
    """
    "Confirmar": realiza el pedido (lo registra y le manda el correo al
    proveedor), lo anuncia y lleva a la pantalla de pedidos con el mensaje. Si
    el catálogo cambió, vuelve a los productos; si el proveedor ya no sirve, lo
    informa; si el correo no sale, no queda nada.
    """
    if not tiene_permiso(request.user, "pedidos.realizar_pedido"):
        return aviso(request, SIN_ACCESO)

    form = ProductosPedidoForm(request.POST)
    if not form.is_valid():
        if "proveedor" in form.errors:
            return aviso(request, PROVEEDOR_INEXISTENTE)
        return ventana_de_productos(request, form, form.cleaned_data["proveedor"])

    proveedor = form.cleaned_data["proveedor"]
    productos = form.productos_elegidos()
    cantidad = f"{len(productos)} producto{'s' if len(productos) != 1 else ''}"
    try:
        pedido = Pedido.realizar(request.user, proveedor, productos)
    except ValidationError as error:
        # Otro usuario cambió el catálogo o dio de baja al proveedor mientras tanto.
        if error.messages[0] == PROVEEDOR_INEXISTENTE:
            return aviso(request, PROVEEDOR_INEXISTENTE)
        form = ProductosPedidoForm(request.POST)
        if form.is_valid():
            form.add_error(None, error.messages)
        if "proveedor" in form.errors:
            return aviso(request, PROVEEDOR_INEXISTENTE)
        return ventana_de_productos(request, form, form.cleaned_data["proveedor"])
    except Exception as falla:
        registro.exception("No se pudo enviar el correo del pedido al proveedor.")
        operacion_realizada.send_robust(
            sender=None,
            usuario=request.user,
            operacion="Pedido de mercancía",
            detalle=f"a {proveedor.nombre_proveedor}: {cantidad}",
            exito=False,
            error=str(falla),
        )
        messages.error(request, "No se pudo enviar el correo al proveedor. Intente nuevamente.")
    else:
        operacion_realizada.send_robust(
            sender=None,
            usuario=request.user,
            operacion="Pedido de mercancía",
            detalle=f"{pedido.cod_pedido} a {proveedor.nombre_proveedor}: {cantidad}",
            exito=True,
            error=None,
        )
        messages.success(request, f"Pedido {pedido.cod_pedido} realizado con éxito.")
    return HttpResponseClientRedirect(reverse("pedidos:pedidos"))
