import logging
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django_htmx.http import HttpResponseClientRedirect

from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import ProductoEmpaquetado
from apps.usuarios.servicios import tiene_permiso

from ..forms import (
    PROVEEDOR_INEXISTENTE,
    AgregarProductoConsultaForm,
    BusquedaProductoConsultaForm,
    ConsultaForm,
    FiltroConsultasForm,
    ProveedoresConsultaForm,
)
from ..models import Consulta

registro = logging.getLogger(__name__)

CONSULTAS_POR_PAGINA = 15
SUGERENCIAS = 10
SIN_ACCESO = "No tiene acceso para realizar consultas de disponibilidad."
PLANTILLA_CONSULTAS = "proveedores/consultas.html"
PLANTILLA_TABLA = "proveedores/partials/_tabla_consultas.html"
PLANTILLA_PROVEEDORES = "proveedores/partials/_modal_proveedores_consulta.html"
PLANTILLA_PRODUCTOS = "proveedores/partials/_modal_productos_consulta.html"
PLANTILLA_LISTA = "proveedores/partials/_lista_productos_consulta.html"
PLANTILLA_SUGERENCIAS = "proveedores/partials/_sugerencias_consulta.html"
PLANTILLA_CONFIRMAR = "proveedores/partials/_modal_confirmar_consulta.html"
PLANTILLA_SIN_ACCESO = "sin_acceso.html"
PLANTILLA_AVISO = "partials/_modal_aviso.html"


def aviso(request, texto, en_la_ventana=False):
    """
    La ventana que informa por qué no se puede seguir y solo ofrece cerrarla.
    Con en_la_ventana, va al contenedor de las ventanas aunque el pedido
    esperara otro destino (agregar un producto reemplaza solo la lista).
    """
    respuesta = render(request, PLANTILLA_AVISO, {"aviso": texto})
    if en_la_ventana:
        respuesta["HX-Retarget"] = "#modal-contenedor"
        respuesta["HX-Reswap"] = "innerHTML"
    return respuesta


def ventana_de_productos(request, form, proveedores):
    """La ventana de los productos, con lo que se había cargado y sus errores."""
    return render(
        request,
        PLANTILLA_PRODUCTOS,
        {
            "proveedores": proveedores,
            "filas": getattr(form, "filas", []) if form is not None else [],
            "mensaje": form.data.get("mensaje", "") if form is not None else "",
            "errores": form.non_field_errors() if form is not None else [],
            "error_mensaje": (
                (form.errors.get("mensaje") or [None])[0] if form is not None else None
            ),
        },
    )


# ---------------------------------------------------------------------------- la lista


@login_required
def consultas(request):
    """
    La pestaña de las consultas de disponibilidad: todas, manuales y
    automáticas, de la más nueva a la más vieja, buscadas por código y
    filtradas por estado, paginadas. Si la petición viene de HTMX (el usuario
    buscó, filtró o pasó de página), devuelve solo la tabla y el contador.
    """
    if not tiene_permiso(request.user, "proveedores.ver_proveedores"):
        return render(request, PLANTILLA_SIN_ACCESO, {"pantalla": "los proveedores"})

    filtros = FiltroConsultasForm(request.GET).filtros()
    lista = Consulta.objects.all()
    if filtros["q"]:
        lista = lista.filter(cod_consulta__icontains=filtros["q"])
    if filtros["estado"]:
        lista = lista.filter(estado=filtros["estado"])
    lista = lista.order_by("-fecha_hora_creacion", "-pk")

    paginador = Paginator(lista, CONSULTAS_POR_PAGINA)
    pagina = paginador.get_page(request.GET.get("page"))
    contexto = {
        "consultas": pagina,
        "pagina": pagina,
        "rango_paginas": paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1),
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": paginador.count,
        "filtros": filtros,
        "estados": Consulta.Estado.choices,
        # Los enlaces de las páginas conservan lo validado, sin la página.
        "querystring": urlencode({campo: valor for campo, valor in filtros.items() if valor}),
    }
    if request.htmx:
        return render(request, PLANTILLA_TABLA, contexto)
    return render(request, PLANTILLA_CONSULTAS, contexto)


# ---------------------------------------------------------------------------- la consulta nueva


@login_required
def nueva_consulta(request):
    """Botón "Consulta de disponibilidad": la ventana para elegir los proveedores."""
    if not tiene_permiso(request.user, "proveedores.realizar_consulta"):
        return aviso(request, SIN_ACCESO)
    return render(
        request,
        PLANTILLA_PROVEEDORES,
        {"activos": ProveedoresConsultaForm().fields["proveedores"].queryset, "elegidos": set()},
    )


@login_required
@require_POST
def productos_consulta(request):
    """
    "Aceptar" de los proveedores: si hay al menos uno y todos se pueden
    consultar, abre la ventana de los productos; si no, vuelve a mostrar la de
    los proveedores con el error y lo elegido que sirve, marcado.
    """
    if not tiene_permiso(request.user, "proveedores.realizar_consulta"):
        return aviso(request, SIN_ACCESO)

    form = ProveedoresConsultaForm(request.POST)
    if not form.is_valid():
        return render(
            request,
            PLANTILLA_PROVEEDORES,
            {
                "activos": form.fields["proveedores"].queryset,
                "elegidos": form.elegidos(),
                "errores": form.errors["proveedores"],
            },
        )
    return ventana_de_productos(request, None, form.cleaned_data["proveedores"])


@login_required
def buscar_producto_consulta(request):
    """
    Las sugerencias del buscador de productos, a medida que se escribe: hasta
    10 empaquetados activos cuyo nombre o código contiene el texto.
    """
    if not tiene_permiso(request.user, "proveedores.realizar_consulta"):
        return render(request, PLANTILLA_SUGERENCIAS, {"sin_acceso": SIN_ACCESO})

    termino = BusquedaProductoConsultaForm(request.GET).termino()
    sugerencias = []
    if termino:
        coincide = Q(nombre__icontains=termino) | Q(cod_producto__icontains=termino)
        sugerencias = list(
            ProductoEmpaquetado.objects.filter(coincide, baja=False).order_by("nombre", "pk")[
                :SUGERENCIAS
            ]
        )
    return render(request, PLANTILLA_SUGERENCIAS, {"sugerencias": sugerencias, "termino": termino})


@login_required
@require_POST
def agregar_producto_consulta(request):
    """
    Elegir una sugerencia: agrega el producto a la lista (o informa por qué
    no) y devuelve la lista, que reemplaza a la anterior. No registra nada.
    """
    if not tiene_permiso(request.user, "proveedores.realizar_consulta"):
        return aviso(request, SIN_ACCESO, en_la_ventana=True)

    form = AgregarProductoConsultaForm(request.POST)
    form.is_valid()
    if "proveedores" in form.errors:
        return aviso(request, PROVEEDOR_INEXISTENTE, en_la_ventana=True)
    return render(
        request, PLANTILLA_LISTA, {"filas": form.filas, "errores": form.non_field_errors()}
    )


@login_required
@require_POST
def confirmar_consulta(request):
    """
    "Aceptar" de los productos: si todo es válido, pregunta si está seguro,
    con los proveedores, los productos y el mensaje. Si no, vuelve a la ventana
    de los productos con cada error. Todavía no registra nada.
    """
    if not tiene_permiso(request.user, "proveedores.realizar_consulta"):
        return aviso(request, SIN_ACCESO)

    form = ConsultaForm(request.POST)
    if not form.is_valid():
        if "proveedores" in form.errors:
            return aviso(request, PROVEEDOR_INEXISTENTE)
        return ventana_de_productos(request, form, form.cleaned_data["proveedores"])

    datos = form.datos_validados()
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "proveedores": form.cleaned_data["proveedores"],
            "filas": form.filas,
            "mensaje": datos["mensaje"],
            # Los datos validados viajan ocultos hasta "Confirmar" o "Cancelar".
            "ocultos": [
                (campo, valor)
                for campo in ("proveedores", "productos", "cantidades")
                for valor in datos[campo]
            ]
            + [("mensaje", datos["mensaje"])],
        },
    )


@login_required
@require_POST
def volver_consulta(request):
    """
    "Cancelar" de la confirmación: vuelve a la ventana de los productos con lo
    cargado. Se vuelve a validar, porque viajó oculto: si algo ya no sirve,
    la ventana lo muestra.
    """
    if not tiene_permiso(request.user, "proveedores.realizar_consulta"):
        return aviso(request, SIN_ACCESO)

    form = ConsultaForm(request.POST)
    if not form.is_valid() and "proveedores" in form.errors:
        return aviso(request, PROVEEDOR_INEXISTENTE)
    return ventana_de_productos(request, form, form.cleaned_data["proveedores"])


@login_required
@require_POST
def aplicar_consulta(request):
    """
    "Confirmar": registra la consulta, la anuncia y lleva a la pantalla de
    consultas con el mensaje. Los correos a los proveedores salen después, en
    segundo plano. Si algo ya no sirve, lo informa sin registrar nada.
    """
    if not tiene_permiso(request.user, "proveedores.realizar_consulta"):
        return aviso(request, SIN_ACCESO)

    form = ConsultaForm(request.POST)
    if not form.is_valid():
        if "proveedores" in form.errors:
            return aviso(request, PROVEEDOR_INEXISTENTE)
        return ventana_de_productos(request, form, form.cleaned_data["proveedores"])

    proveedores = list(form.cleaned_data["proveedores"])
    productos = form.productos_elegidos()
    cantidades = (
        f"{len(proveedores)} proveedor{'es' if len(proveedores) != 1 else ''}, "
        f"{len(productos)} producto{'s' if len(productos) != 1 else ''}"
    )
    # El detalle del anuncio lleva el código, que se conoce recién al registrar.
    try:
        consulta = Consulta.consultar(
            request.user, proveedores, productos, form.cleaned_data["mensaje"]
        )
    except ValidationError as error:
        # Otro usuario dio de baja un proveedor o un producto mientras tanto.
        if error.messages[0] == PROVEEDOR_INEXISTENTE:
            return aviso(request, PROVEEDOR_INEXISTENTE)
        form = ConsultaForm(request.POST)
        form.is_valid()
        return ventana_de_productos(request, form, form.cleaned_data.get("proveedores", []))
    except Exception as falla:
        registro.exception("No se pudo realizar la consulta de disponibilidad.")
        operacion_realizada.send_robust(
            sender=None,
            usuario=request.user,
            operacion="Consulta de disponibilidad",
            detalle=f"a {cantidades}",
            exito=False,
            error=str(falla),
        )
        messages.error(request, "No se pudo realizar la consulta de disponibilidad.")
    else:
        operacion_realizada.send_robust(
            sender=None,
            usuario=request.user,
            operacion="Consulta de disponibilidad",
            detalle=f"{consulta.cod_consulta} a {cantidades}",
            exito=True,
            error=None,
        )
        messages.success(
            request,
            f"Consulta {consulta.cod_consulta} realizada con éxito. Los correos a los "
            "proveedores se están enviando.",
        )
    return HttpResponseClientRedirect(reverse("proveedores:consultas"))
