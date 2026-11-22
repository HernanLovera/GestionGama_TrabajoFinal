"""
Vistas de la pantalla de informes — Gestión Gama.

La lista de los informes de ventas, con la búsqueda por código y el filtro por
día de creación, y la ventana de cada informe con su PDF y la descarga. Solo
para el gerente.
"""

from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import FileResponse, Http404
from django.shortcuts import redirect, render
from django.views.decorators.clickjacking import xframe_options_sameorigin

from apps.usuarios.servicios import es_gerente

from ..forms import FiltroInformesForm
from ..models import InformeVenta

INFORMES_POR_PAGINA = 15
PLANTILLA_INFORMES = "informes/informes.html"
PLANTILLA_TABLA = "informes/partials/_tabla_informes.html"
PLANTILLA_INFORME = "informes/partials/_modal_informe.html"
PLANTILLA_SIN_ACCESO = "sin_acceso.html"
PLANTILLA_AVISO = "partials/_modal_aviso.html"


def aviso(request, texto):
    """La ventana que informa por qué no se puede seguir y solo ofrece cerrarla."""
    return render(request, PLANTILLA_AVISO, {"aviso": texto})


def tiene_archivo(informe):
    """Indica si el PDF del informe está en la carpeta de los archivos."""
    return informe.archivo.storage.exists(informe.archivo.name)


@login_required
def informes(request):
    """
    La pantalla de informes: todos, del más reciente al más viejo, buscados por
    código y filtrados por el día de creación, paginados. Si la petición viene
    de HTMX (el gerente buscó, filtró o pasó de página), devuelve solo la tabla
    y el contador.
    """
    if not es_gerente(request.user):
        return render(request, PLANTILLA_SIN_ACCESO, {"pantalla": "los informes"})

    filtros = FiltroInformesForm(request.GET).filtros()
    lista = InformeVenta.objects.select_related("usuario")
    if filtros["q"]:
        lista = lista.filter(cod_informe__icontains=filtros["q"])
    if filtros["fecha"]:
        # El día se toma en la hora local: __date convierte la fecha y hora
        # guardada a la zona horaria del sistema antes de comparar.
        lista = lista.filter(fecha_hora_creacion__date=filtros["fecha"])
    lista = lista.order_by("-fecha_hora_creacion", "-pk")

    paginador = Paginator(lista, INFORMES_POR_PAGINA)
    pagina = paginador.get_page(request.GET.get("page"))
    # Los enlaces de las páginas conservan lo validado, sin la página.
    validados = {
        "q": filtros["q"],
        "fecha": filtros["fecha"].isoformat() if filtros["fecha"] else "",
    }
    contexto = {
        "informes": pagina,
        "pagina": pagina,
        "rango_paginas": paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1),
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": paginador.count,
        "filtros": filtros,
        "querystring": urlencode({campo: valor for campo, valor in validados.items() if valor}),
    }
    if request.htmx:
        return render(request, PLANTILLA_TABLA, contexto)
    return render(request, PLANTILLA_INFORMES, contexto)


@login_required
def ver_informe(request, pk):
    """
    Botón "Ver" de la pantalla: la ventana del informe, con el PDF a la vista
    y el botón "Descargar". Si el PDF no está en la carpeta de los archivos,
    la ventana lo dice, sin el PDF ni la descarga.
    """
    if not es_gerente(request.user):
        return aviso(request, "No tiene acceso a los informes.")
    informe = InformeVenta.objects.filter(pk=pk).first()
    if informe is None:
        return aviso(request, "El informe no existe.")
    return render(
        request,
        PLANTILLA_INFORME,
        {"informe": informe, "con_archivo": tiene_archivo(informe)},
    )


def entregar_pdf(request, pk, descarga):
    """
    El PDF del informe: para mostrarse en la página o, con descarga, como
    archivo "INF-00000001.pdf". Los archivos no son públicos: se controla
    que sea el gerente antes de entregarlo. Si el PDF no está en la carpeta
    de los archivos, vuelve a la pantalla de informes con el aviso.
    """
    if not es_gerente(request.user):
        return render(request, PLANTILLA_SIN_ACCESO, {"pantalla": "los informes"})
    informe = InformeVenta.objects.filter(pk=pk).first()
    if informe is None:
        raise Http404("El informe no existe.")
    if not tiene_archivo(informe):
        messages.error(request, f"No se encontró el archivo del informe {informe.cod_informe}.")
        return redirect("informes:informes")
    return FileResponse(
        informe.archivo.open("rb"),
        as_attachment=descarga,
        filename=f"{informe.cod_informe}.pdf",
        content_type="application/pdf",
    )


@login_required
@xframe_options_sameorigin
def pdf_informe(request, pk):
    """
    El PDF que muestra la ventana del informe. Es la única dirección que se
    puede mostrar dentro de una página, y solo del propio sistema.
    """
    return entregar_pdf(request, pk, descarga=False)


@login_required
def descargar_informe(request, pk):
    """Botón "Descargar" de la ventana del informe: baja el PDF como archivo."""
    return entregar_pdf(request, pk, descarga=True)
