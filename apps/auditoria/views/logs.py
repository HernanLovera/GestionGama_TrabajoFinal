"""
Vistas de la pantalla de logs — Gestión Gama.

La lista de los logs de auditoría, con la búsqueda por ID y los filtros por
tipo de operación, módulo, día y usuario, y la ventana de cada log con su
estado anterior y posterior. Solo para el gerente.
"""

from urllib.parse import urlencode

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render

from apps.usuarios.servicios import es_gerente

from ..forms import FiltroLogsForm
from ..models import LogAuditoria
from ..presentacion import instancias_del_log

LOGS_POR_PAGINA = 15
PLANTILLA_LOGS = "auditoria/logs.html"
PLANTILLA_TABLA = "auditoria/partials/_tabla_logs.html"
PLANTILLA_LOG = "auditoria/partials/_modal_log.html"
PLANTILLA_SIN_ACCESO = "sin_acceso.html"
PLANTILLA_AVISO = "partials/_modal_aviso.html"


def aviso(request, texto):
    """La ventana que informa por qué no se puede seguir y solo ofrece cerrarla."""
    return render(request, PLANTILLA_AVISO, {"aviso": texto})


@login_required
def logs(request):
    """
    La pantalla de logs: todos, del más reciente al más viejo, buscados por ID
    y filtrados por tipo, módulo, día y usuario, paginados. Si la petición
    viene de HTMX (el gerente buscó, filtró o pasó de página), devuelve solo
    la tabla y el contador.
    """
    if not es_gerente(request.user):
        return render(request, PLANTILLA_SIN_ACCESO, {"pantalla": "los logs de auditoría"})

    formulario = FiltroLogsForm(request.GET)
    filtros = formulario.filtros()
    lista = formulario.filtrar(LogAuditoria.objects.order_by("-fecha_hora", "-pk"))

    paginador = Paginator(lista, LOGS_POR_PAGINA)
    pagina = paginador.get_page(request.GET.get("page"))
    # Los enlaces de las páginas conservan lo validado, sin la página.
    validados = {**filtros, "fecha": filtros["fecha"].isoformat() if filtros["fecha"] else ""}
    contexto = {
        "logs": pagina,
        "pagina": pagina,
        "rango_paginas": paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1),
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": paginador.count,
        "hay_logs": LogAuditoria.objects.exists(),
        "formulario": formulario,
        "filtros": filtros,
        "querystring": urlencode({campo: valor for campo, valor in validados.items() if valor}),
    }
    if request.htmx:
        return render(request, PLANTILLA_TABLA, contexto)
    return render(request, PLANTILLA_LOGS, contexto)


@login_required
def ver_log(request, pk):
    """
    Botón "Ver" de la pantalla: la ventana del log, con sus datos y una tabla
    por instancia, con lo de antes y lo de después.
    """
    if not es_gerente(request.user):
        return aviso(request, "No tiene acceso a los logs de auditoría.")
    log = LogAuditoria.objects.filter(pk=pk).first()
    if log is None:
        return aviso(request, "El log no existe.")
    return render(request, PLANTILLA_LOG, {"log": log, "instancias": instancias_del_log(log)})
