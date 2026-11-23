"""
Vistas de la pestaña de reportes — Gestión Gama.

La lista de los reportes de auditoría, con la búsqueda por código y el filtro
por día de creación, y la ventana de cada reporte con su PDF y la descarga.
Solo para el gerente.
"""

from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import FileResponse, Http404
from django.shortcuts import redirect, render
from django.views.decorators.clickjacking import xframe_options_sameorigin

from apps.usuarios.servicios import es_gerente

from ..forms import FiltroReportesForm
from ..models import ReporteAuditoria
from .logs import PLANTILLA_SIN_ACCESO, aviso

REPORTES_POR_PAGINA = 15
PLANTILLA_REPORTES = "auditoria/reportes.html"
PLANTILLA_TABLA_REPORTES = "auditoria/partials/_tabla_reportes.html"
PLANTILLA_REPORTE = "auditoria/partials/_modal_reporte.html"
SIN_ACCESO_REPORTES = "No tiene acceso a los reportes de auditoría."


def tiene_archivo(reporte):
    """Indica si el PDF del reporte está en la carpeta de los archivos."""
    return reporte.archivo.storage.exists(reporte.archivo.name)


@login_required
def reportes(request):
    """
    La pestaña de reportes: todos, del más reciente al más viejo, buscados por
    código y filtrados por el día de creación, paginados. Si la petición viene
    de HTMX (el gerente buscó, filtró o pasó de página), devuelve solo la tabla
    y el contador.
    """
    if not es_gerente(request.user):
        return render(request, PLANTILLA_SIN_ACCESO, {"pantalla": "los reportes de auditoría"})

    formulario = FiltroReportesForm(request.GET)
    filtros = formulario.filtros()
    lista = formulario.filtrar(
        ReporteAuditoria.objects.select_related("usuario").order_by("-fecha_hora_creacion", "-pk")
    )

    paginador = Paginator(lista, REPORTES_POR_PAGINA)
    pagina = paginador.get_page(request.GET.get("page"))
    # Los enlaces de las páginas conservan lo validado, sin la página.
    validados = {
        "q": filtros["q"],
        "fecha": filtros["fecha"].isoformat() if filtros["fecha"] else "",
    }
    contexto = {
        "reportes": pagina,
        "pagina": pagina,
        "rango_paginas": paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1),
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": paginador.count,
        "hay_reportes": ReporteAuditoria.objects.exists(),
        "filtros": filtros,
        "querystring": urlencode({campo: valor for campo, valor in validados.items() if valor}),
    }
    if request.htmx:
        return render(request, PLANTILLA_TABLA_REPORTES, contexto)
    return render(request, PLANTILLA_REPORTES, contexto)


@login_required
def ver_reporte(request, pk):
    """
    Botón "Ver" de la pestaña: la ventana del reporte, con el PDF a la vista y
    el botón "Descargar". Si el PDF no está en la carpeta de los archivos, la
    ventana lo dice, sin el PDF ni la descarga.
    """
    if not es_gerente(request.user):
        return aviso(request, SIN_ACCESO_REPORTES)
    reporte = ReporteAuditoria.objects.filter(pk=pk).first()
    if reporte is None:
        return aviso(request, "El reporte no existe.")
    return render(
        request,
        PLANTILLA_REPORTE,
        {"reporte": reporte, "con_archivo": tiene_archivo(reporte)},
    )


def entregar_pdf(request, pk, descarga):
    """
    El PDF del reporte: para mostrarse en la página o, con descarga, como
    archivo "RPA-00000001.pdf". Los archivos no son públicos: se controla que
    sea el gerente antes de entregarlo. Si el PDF no está en la carpeta de los
    archivos, vuelve a la pestaña de reportes con el aviso.
    """
    if not es_gerente(request.user):
        return render(request, PLANTILLA_SIN_ACCESO, {"pantalla": "los reportes de auditoría"})
    reporte = ReporteAuditoria.objects.filter(pk=pk).first()
    if reporte is None:
        raise Http404("El reporte no existe.")
    if not tiene_archivo(reporte):
        messages.error(request, f"No se encontró el archivo del reporte {reporte.cod_reporte}.")
        return redirect("auditoria:reportes")
    return FileResponse(
        reporte.archivo.open("rb"),
        as_attachment=descarga,
        filename=f"{reporte.cod_reporte}.pdf",
        content_type="application/pdf",
    )


@login_required
@xframe_options_sameorigin
def pdf_reporte(request, pk):
    """
    El PDF que muestra la ventana del reporte. Es la única dirección del
    reporte que se puede mostrar dentro de una página, y solo del propio
    sistema.
    """
    return entregar_pdf(request, pk, descarga=False)


@login_required
def descargar_reporte(request, pk):
    """Botón "Descargar" de la ventana del reporte: baja el PDF como archivo."""
    return entregar_pdf(request, pk, descarga=True)
