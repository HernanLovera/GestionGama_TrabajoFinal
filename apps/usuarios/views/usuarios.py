"""
Vistas de la pantalla de usuarios — Gestión Gama.

La lista de todos los usuarios, con la búsqueda por nombre o por DNI y el
filtro por estado, y la ventana con los roles de un usuario. Solo para el
gerente.
"""

from urllib.parse import urlencode

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Value
from django.db.models.functions import Concat
from django.shortcuts import render
from django.views.decorators.http import require_GET

from ..forms import FiltroUsuariosForm
from ..models import Usuario
from ..servicios import es_gerente

USUARIOS_POR_PAGINA = 15
PLANTILLA_USUARIOS = "usuarios/usuarios.html"
PLANTILLA_FILTRADO = "usuarios/partials/_respuesta_filtrado.html"
PLANTILLA_ROLES_USUARIO = "usuarios/partials/_modal_roles_usuario.html"
PLANTILLA_SIN_ACCESO = "sin_acceso.html"
PLANTILLA_AVISO = "partials/_modal_aviso.html"


@login_required
def usuarios(request):
    """
    Muestra la pantalla de usuarios con todos los usuarios (pendientes, activos
    y dados de baja), ordenados por apellido y nombre, buscados por nombre o por
    DNI, filtrados por estado y paginados.

    Si la petición viene de HTMX (el gerente buscó, filtró o pasó de página),
    devuelve solo la tabla y el contador.

    Si quien la pide no es el gerente, muestra que no tiene acceso.
    """
    if not es_gerente(request.user):
        return render(request, PLANTILLA_SIN_ACCESO, {"pantalla": "los usuarios"})

    filtros = FiltroUsuariosForm(request.GET).filtros()

    consulta = Usuario.objects.all()
    if filtros["estado"]:
        consulta = consulta.filter(estado=filtros["estado"])
    if filtros["q"]:
        if filtros["campo"] == "dni":
            consulta = consulta.filter(dni_usuario__contains=filtros["q"].replace(".", ""))
        else:
            # El nombre completo ("Juan Pérez") contiene al nombre y al
            # apellido: buscar en él encuentra los tres casos.
            consulta = consulta.annotate(
                nombre_completo=Concat("nombre_usuario", Value(" "), "apellido_usuario")
            ).filter(nombre_completo__icontains=filtros["q"])
    consulta = consulta.order_by("apellido_usuario", "nombre_usuario", "pk")

    total_resultados = consulta.count()

    paginador = Paginator(consulta, USUARIOS_POR_PAGINA)
    pagina = paginador.get_page(request.GET.get("page"))
    rango_paginas = paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1)

    for usuario in pagina:
        usuario.dni_con_puntos = f"{int(usuario.dni_usuario):,}".replace(",", ".")

    parametros = {campo: valor for campo, valor in filtros.items() if valor}

    contexto = {
        "usuarios": pagina,
        "pagina": pagina,
        "rango_paginas": rango_paginas,
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": total_resultados,
        "filtros": filtros,
        "estados": Usuario.Estado.values,
        "querystring": urlencode(parametros),
    }

    if request.htmx:
        return render(request, PLANTILLA_FILTRADO, contexto)
    return render(request, PLANTILLA_USUARIOS, contexto)


@login_required
@require_GET
def roles_usuario(request, pk):
    """
    La ventana con los roles asignados al usuario: el nombre y la descripción
    de cada uno, ordenados por nombre. Si el usuario ya no existe (por ejemplo,
    se canceló su registro), la ventana de aviso lo informa.
    """
    if not es_gerente(request.user):
        return render(request, PLANTILLA_AVISO, {"aviso": "No tiene acceso a los usuarios."})

    usuario = Usuario.objects.filter(pk=pk).first()
    if usuario is None:
        return render(request, PLANTILLA_AVISO, {"aviso": "El usuario no existe."})

    roles = usuario.roles.filter(baja=False).order_by("nombre_rol")
    return render(request, PLANTILLA_ROLES_USUARIO, {"usuario": usuario, "roles": roles})
