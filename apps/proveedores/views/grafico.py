from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from apps.comun.operaciones import ejecutar_operacion
from apps.inventario.models import FormulaCalculo, ProductoEmpaquetado
from apps.inventario.views.productos import (
    despues_de_la_modificacion,
    fotos_de_la_modificacion,
)
from apps.usuarios.servicios import tiene_permiso

from ..forms import (
    AplicarPrecioForm,
    BusquedaGraficoForm,
    ProductoGraficoForm,
    aviso_del_nombre,
)
from ..models import ItemCatalogoPrecios

PLANTILLA_GRAFICO = "proveedores/grafico.html"
PLANTILLA_DEL_GRAFICO = "proveedores/partials/_grafico.html"
PLANTILLA_SUGERENCIAS = "proveedores/partials/_sugerencias.html"
PLANTILLA_CONFIRMAR_PRECIO = "proveedores/partials/_modal_aplicar_precio.html"
PLANTILLA_SIN_ACCESO = "sin_acceso.html"
PLANTILLA_AVISO = "partials/_modal_aviso.html"
SUGERENCIAS = 10


def aviso(request, texto):
    return render(request, PLANTILLA_AVISO, {"aviso": texto})


def pesos(valor):
    """Un monto como lo muestra el sistema: $ 1.234,56."""
    return "$ " + f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def ofertas_del_producto(producto):
    """
    Las ofertas del gráfico: el producto en el catálogo de cada proveedor
    activo, con precio, ordenadas por el nombre del proveedor; cada una con el
    ancho de su barra (el precio más alto es el 100 %). Devuelve las ofertas, la
    mejor y la peor (la primera por nombre si empatan).
    """
    ofertas = list(
        ItemCatalogoPrecios.objects.select_related("catalogo__proveedor")
        .filter(
            cod_producto=producto.cod_producto,
            catalogo__proveedor__baja=False,
            precio_compra__gt=0,
        )
        .order_by("catalogo__proveedor__nombre_proveedor", "pk")
    )
    if not ofertas:
        return [], None, None
    maximo = max(oferta.precio_compra for oferta in ofertas)
    for oferta in ofertas:
        porcentaje = (oferta.precio_compra / maximo * 100).quantize(Decimal("0.01"))
        oferta.ancho = f"{porcentaje}%"
    mejor = min(ofertas, key=lambda oferta: oferta.precio_compra)
    peor = max(ofertas, key=lambda oferta: oferta.precio_compra)
    return ofertas, mejor, peor


def contexto_del_grafico(request, producto):
    ofertas, mejor, peor = ofertas_del_producto(producto)
    return {
        "producto": producto,
        "ofertas": ofertas,
        "mejor": mejor,
        "peor": peor,
        "puede_aplicar": tiene_permiso(request.user, "inventario.modificar_producto"),
    }


@login_required
def grafico(request):
    """
    La pestaña del gráfico de precios: la búsqueda del producto y, si se
    eligió uno (está en la dirección), su gráfico. Al elegir una sugerencia,
    HTMX pide solo el gráfico.
    """
    if not tiene_permiso(request.user, "proveedores.ver_proveedores"):
        return render(request, PLANTILLA_SIN_ACCESO, {"pantalla": "los proveedores"})

    contexto = {"elegido": "producto" in request.GET}
    if contexto["elegido"]:
        form = ProductoGraficoForm(request.GET)
        if form.is_valid():
            contexto.update(contexto_del_grafico(request, form.cleaned_data["producto"]))
        else:
            contexto["error"] = form.errors["producto"][0]

    if request.htmx:
        return render(request, PLANTILLA_DEL_GRAFICO, contexto)
    return render(request, PLANTILLA_GRAFICO, contexto)


@login_required
def sugerencias_grafico(request):
    """Las recomendaciones mientras se escribe: hasta 10 empaquetados activos."""
    if not tiene_permiso(request.user, "proveedores.ver_proveedores"):
        return aviso(request, "No tiene acceso a los proveedores.")

    filtros = BusquedaGraficoForm(request.GET).filtros()
    sugerencias = []
    if filtros["q"]:
        campo = "cod_producto" if filtros["criterio"] == "codigo" else "nombre"
        sugerencias = list(
            ProductoEmpaquetado.objects.filter(
                baja=False, **{f"{campo}__icontains": filtros["q"]}
            ).order_by(campo, "pk")[:SUGERENCIAS]
        )
    return render(
        request, PLANTILLA_SUGERENCIAS, {"sugerencias": sugerencias, "termino": filtros["q"]}
    )


def sin_acceso_a_aplicar(request):
    """El aviso si el usuario no puede aplicar precios, o None si puede."""
    if not tiene_permiso(request.user, "proveedores.ver_proveedores"):
        return aviso(request, "No tiene acceso a los proveedores.")
    if not tiene_permiso(request.user, "inventario.modificar_producto"):
        return aviso(request, "No tiene acceso para modificar productos.")
    return None


@login_required
def confirmar_precio(request):
    """
    Botón "Aplicar precio": la confirmación, con los precios de compra actual y
    nuevo, el precio de venta nuevo (y el del fraccionado) y la casilla para
    modificar también el nombre, o el aviso de por qué no se puede.
    """
    no_puede = sin_acceso_a_aplicar(request)
    if no_puede:
        return no_puede

    form = AplicarPrecioForm(request.GET)
    if not form.is_valid():
        return aviso(request, form.non_field_errors()[0])

    producto, oferta = form.producto_elegido, form.oferta
    venta_nueva = FormulaCalculo.obtener_formula().aplicar(oferta.precio_compra)
    fraccionado = None
    if producto.es_fraccionable:
        fraccionado = producto.producto_fraccionado.dividir_por_contenido(venta_nueva)
    return render(
        request,
        PLANTILLA_CONFIRMAR_PRECIO,
        {
            "producto": producto,
            "oferta": oferta,
            "venta_nueva": venta_nueva,
            "fraccionado_nuevo": fraccionado,
            "aviso_nombre": aviso_del_nombre(producto, oferta),
        },
    )


@login_required
@require_POST
def aplicar_precio(request):
    """
    Botón "Aceptar" de la confirmación: aplica el precio del catálogo (y el
    nombre, si se marcó la casilla y se puede), anuncia la operación y recarga
    el gráfico del mismo producto. Si la oferta cambió o el producto no se puede
    modificar, lo informa sin aplicar nada.
    """
    no_puede = sin_acceso_a_aplicar(request)
    if no_puede:
        return no_puede

    form = AplicarPrecioForm(request.POST, al_aplicar=True)
    if not form.is_valid():
        return aviso(request, form.non_field_errors()[0])

    producto, oferta = form.producto_elegido, form.oferta
    nombre = form.nombre_a_aplicar()
    anterior = producto.nombre
    detalle = (
        f"{anterior} ({producto.cod_producto}): {pesos(producto.precio_compra)} → "
        f"{pesos(oferta.precio_compra)}, de {oferta.catalogo.proveedor.nombre_proveedor}"
    )
    if nombre:
        detalle += f"; el nombre pasa a {nombre}"
    # Como la modificación de un producto: el fraccionado, afectado.
    fotos = {}
    try:
        ejecutar_operacion(
            request.user,
            "Aplicación de precio de compra",
            detalle,
            producto.aplicar_precio_compra,
            oferta.precio_compra,
            nombre=nombre,
            antes=lambda: fotos_de_la_modificacion(producto, fotos),
            despues=lambda _: despues_de_la_modificacion(producto, fotos),
        )
    except ValidationError as error:
        return aviso(request, error.messages[0])
    except Exception:
        messages.error(request, "No se pudo aplicar el precio de compra.")
    else:
        if nombre:
            messages.success(
                request, f"Precio de compra y nombre de {anterior} actualizados con éxito."
            )
        else:
            messages.success(request, f"Precio de compra de {anterior} actualizado con éxito.")
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta
