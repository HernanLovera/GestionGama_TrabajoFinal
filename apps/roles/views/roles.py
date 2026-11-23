"""
Vistas de la pantalla de roles — Gestión Gama.

La lista de los roles activos, con la búsqueda por nombre. Solo para el
gerente.
"""

import unicodedata
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from apps.comun.operaciones import ejecutar_operacion
from apps.usuarios.models import Usuario
from apps.usuarios.servicios import es_gerente

from ..auditoria import del_rol, despues_de_la_baja, fotos_de_la_baja
from ..forms import FiltroRolesForm, RolAltaForm
from ..models import Permiso, Rol

ROLES_POR_PAGINA = 15
PLANTILLA_ROLES = "roles/roles.html"
PLANTILLA_FILTRADO = "roles/partials/_respuesta_filtrado.html"
PLANTILLA_SIN_ACCESO = "sin_acceso.html"
PLANTILLA_FORMULARIO = "roles/partials/_modal_rol.html"
PLANTILLA_CONFIRMAR = "inventario/partials/_modal_confirmar.html"
PLANTILLA_AVISO = "partials/_modal_aviso.html"
PLANTILLA_PERMISOS = "roles/partials/_modal_permisos_rol.html"
PLANTILLA_USUARIOS = "roles/partials/_modal_usuarios_rol.html"


@login_required
def roles(request):
    """
    Muestra la pantalla de roles con los roles activos (incluido el de
    gerente), ordenados por nombre, buscados por nombre y paginados.

    Si la petición viene de HTMX (el gerente buscó o pasó de página), devuelve
    solo la tabla y el contador.

    Si quien la pide no es el gerente, muestra que no tiene acceso.
    """
    if not es_gerente(request.user):
        return render(request, PLANTILLA_SIN_ACCESO, {"pantalla": "los roles"})

    filtros = FiltroRolesForm(request.GET).filtros()

    consulta = Rol.objects.filter(baja=False)
    if filtros["q"]:
        consulta = consulta.filter(nombre_rol__icontains=filtros["q"])
    consulta = consulta.order_by("nombre_rol", "pk")

    total_resultados = consulta.count()

    paginador = Paginator(consulta, ROLES_POR_PAGINA)
    pagina = paginador.get_page(request.GET.get("page"))
    rango_paginas = paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1)

    parametros = {campo: valor for campo, valor in filtros.items() if valor}

    contexto = {
        "roles": pagina,
        "pagina": pagina,
        "rango_paginas": rango_paginas,
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": total_resultados,
        "filtros": filtros,
        "querystring": urlencode(parametros),
    }

    if request.htmx:
        return render(request, PLANTILLA_FILTRADO, contexto)
    return render(request, PLANTILLA_ROLES, contexto)


# ---------------------------------------------------------------------------- alta


def aviso(request, texto):
    """La ventana que informa por qué no se puede seguir y solo ofrece cerrarla."""
    return render(request, PLANTILLA_AVISO, {"aviso": texto})


def agrupar_por_modulo(permisos):
    """
    Agrupa los permisos por módulo, para mostrarlos con una fila de título por
    módulo. El módulo de un permiso es la parte de su nombre antes del punto
    (los permisos se llaman "módulo.acción"). Los módulos y, dentro de cada
    uno, los permisos (por su descripción, que es lo que se ve) van en orden
    alfabético, sin distinguir mayúsculas ni tildes.
    """

    def alfabetico(texto):
        sin_tildes = unicodedata.normalize("NFKD", texto)
        return "".join(c for c in sin_tildes if not unicodedata.combining(c)).casefold()

    modulos = {}
    for permiso in permisos:
        modulos.setdefault(permiso.nombre.split(".")[0], []).append(permiso)
    return [
        (modulo.capitalize(), sorted(lista, key=lambda p: alfabetico(p.descripcion)))
        for modulo, lista in sorted(modulos.items(), key=lambda par: alfabetico(par[0]))
    ]


def ventana_del_rol(request, form, titulo, url_confirmar):
    """
    La ventana del alta o de la modificación de un rol, con todos los permisos
    agrupados por módulo. Se marcan los permisos que el formulario ya tenía (en
    la modificación, al abrirla, los del rol).
    """
    marcados = {str(valor) for valor in form["permisos"].value() or []}
    permisos = list(Permiso.objects.all())
    for permiso in permisos:
        permiso.marcado = str(permiso.pk) in marcados
    grupos = agrupar_por_modulo(permisos)
    return render(
        request,
        PLANTILLA_FORMULARIO,
        {"form": form, "grupos": grupos, "titulo": titulo, "url_confirmar": url_confirmar},
    )


def formulario_del_alta(request, form):
    return ventana_del_rol(request, form, "Crear rol", reverse("roles:confirmar_agregar_rol"))


@login_required
@require_GET
def agregar_rol(request):
    """Botón "Agregar rol": muestra la ventana vacía del alta."""
    if not es_gerente(request.user):
        return aviso(request, "No tiene acceso a los roles.")
    return formulario_del_alta(request, RolAltaForm())


@login_required
@require_POST
def confirmar_agregar_rol(request):
    """
    Botón "Aceptar" de la ventana: controla los datos y, si están bien, pregunta
    si está seguro de dar de alta el rol. Todavía no registra nada. Si algo no
    es válido, vuelve a mostrar la ventana con cada error en su campo.
    """
    if not es_gerente(request.user):
        return aviso(request, "No tiene acceso a los roles.")

    form = RolAltaForm(request.POST)
    if not form.is_valid():
        return formulario_del_alta(request, form)

    datos = form.cleaned_data
    copia = [("nombre_rol", datos["nombre_rol"]), ("descripcion", datos["descripcion"])]
    copia += [("permisos", permiso.pk) for permiso in datos["permisos"]]
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": f'¿Está seguro de que quiere dar de alta el rol "{datos["nombre_rol"]}"?',
            "url_aplicar": reverse("roles:aplicar_agregar_rol"),
            "url_volver": reverse("roles:volver_agregar_rol"),
            # Los datos validados viajan como campos ocultos hasta la confirmación.
            "datos": copia,
        },
    )


@login_required
@require_POST
def volver_agregar_rol(request):
    """
    Botón "Cancelar" de la confirmación: vuelve a la ventana con lo que el
    gerente había cargado. Se vuelve a controlar, porque viajó oculto y pudo
    cambiar.
    """
    if not es_gerente(request.user):
        return aviso(request, "No tiene acceso a los roles.")

    form = RolAltaForm(request.POST)
    form.is_valid()
    return formulario_del_alta(request, form)


@login_required
@require_POST
def aplicar_agregar_rol(request):
    """
    Botón "Aceptar" de la confirmación: registra el rol y anuncia la operación.
    Después recarga la pantalla, que muestra el mensaje arriba de la lista.

    Si los datos ya no son válidos (por ejemplo, otro rol con el mismo nombre
    se registró mientras tanto), vuelve a la ventana con el error, sin recargar.
    """
    if not es_gerente(request.user):
        return aviso(request, "No tiene acceso a los roles.")

    form = RolAltaForm(request.POST)
    if not form.is_valid():
        return formulario_del_alta(request, form)

    datos = form.cleaned_data
    try:
        ejecutar_operacion(
            request.user,
            "Alta de rol",
            datos["nombre_rol"],
            Rol.crear,
            datos["nombre_rol"],
            datos["descripcion"],
            datos["permisos"],
            despues=del_rol,
        )
    except ValidationError:
        # Otro rol con el mismo nombre se registró justo antes: al volver a
        # controlar, el formulario informa el error.
        form = RolAltaForm(request.POST)
        form.is_valid()
        return formulario_del_alta(request, form)
    except Exception:
        messages.error(request, "No se pudo registrar el rol.")
    else:
        messages.success(request, f'Rol "{datos["nombre_rol"]}" registrado con éxito.')

    # La pantalla se recarga con la búsqueda que tenía (está en la dirección)
    # y muestra el mensaje.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


# ---------------------------------------------------------------------------- modificación


def rol_a_modificar(request, pk):
    """
    Controla lo que comparten los pasos de la modificación: que quien la pide
    sea el gerente, y que el rol exista, no sea el de gerente y esté activo.
    Devuelve el rol, o la ventana de aviso que explica por qué no se puede.
    """
    if not es_gerente(request.user):
        return None, aviso(request, "No tiene acceso a los roles.")
    rol = Rol.objects.filter(pk=pk).first()
    if rol is None:
        return None, aviso(request, "El rol no existe.")
    if rol.es_gerente:
        return None, aviso(request, "El rol de gerente no se puede modificar.")
    if rol.baja:
        return None, aviso(request, "No se puede modificar: el rol está dado de baja.")
    return rol, None


def formulario_de_la_modificacion(request, rol, form):
    return ventana_del_rol(
        request, form, "Modificar rol", reverse("roles:confirmar_editar_rol", args=[rol.pk])
    )


@login_required
@require_GET
def editar_rol(request, pk):
    """Botón "Modificar rol": la ventana con los datos y los permisos actuales del rol."""
    rol, aviso_rol = rol_a_modificar(request, pk)
    if aviso_rol:
        return aviso_rol
    return formulario_de_la_modificacion(request, rol, RolAltaForm(instance=rol))


@login_required
@require_POST
def confirmar_editar_rol(request, pk):
    """
    Botón "Aceptar" de la ventana: controla los datos y, si están bien,
    pregunta si está seguro de modificar el rol, nombrándolo con su nombre
    actual. Todavía no modifica nada.
    """
    rol, aviso_rol = rol_a_modificar(request, pk)
    if aviso_rol:
        return aviso_rol

    nombre_actual = rol.nombre_rol
    form = RolAltaForm(request.POST, instance=rol)
    if not form.is_valid():
        return formulario_de_la_modificacion(request, rol, form)

    datos = form.cleaned_data
    copia = [("nombre_rol", datos["nombre_rol"]), ("descripcion", datos["descripcion"])]
    copia += [("permisos", permiso.pk) for permiso in datos["permisos"]]
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": f'¿Está seguro de que quiere modificar el rol "{nombre_actual}"?',
            "url_aplicar": reverse("roles:aplicar_editar_rol", args=[rol.pk]),
            "url_volver": reverse("roles:volver_editar_rol", args=[rol.pk]),
            # Los datos validados viajan como campos ocultos hasta la confirmación.
            "datos": copia,
        },
    )


@login_required
@require_POST
def volver_editar_rol(request, pk):
    """Botón "Cancelar" de la confirmación: vuelve a la ventana con lo cargado."""
    rol, aviso_rol = rol_a_modificar(request, pk)
    if aviso_rol:
        return aviso_rol

    form = RolAltaForm(request.POST, instance=rol)
    form.is_valid()
    return formulario_de_la_modificacion(request, rol, form)


@login_required
@require_POST
def aplicar_editar_rol(request, pk):
    """
    Botón "Aceptar" de la confirmación: modifica el rol (también sus permisos)
    y anuncia la operación. Después recarga la pantalla, que muestra el mensaje
    arriba de la lista.

    Si los datos ya no son válidos (por ejemplo, otro rol tomó el nombre
    mientras tanto), vuelve a la ventana con el error; si el rol ya no se puede
    modificar (por ejemplo, se dio de baja mientras tanto), lo informa la
    ventana de aviso.
    """
    rol, aviso_rol = rol_a_modificar(request, pk)
    if aviso_rol:
        return aviso_rol

    form = RolAltaForm(request.POST, instance=rol)
    if not form.is_valid():
        return formulario_de_la_modificacion(request, rol, form)

    datos = form.cleaned_data
    try:
        ejecutar_operacion(
            request.user,
            "Modificación de rol",
            datos["nombre_rol"],
            Rol.objects.get(pk=rol.pk).modificar,
            datos["nombre_rol"],
            datos["descripcion"],
            datos["permisos"],
            antes=lambda: del_rol(rol),
            despues=lambda _: del_rol(rol),
        )
    except ValidationError:
        # Algo cambió justo antes (el rol se dio de baja u otro tomó el
        # nombre): los mismos controles del principio lo encuentran y lo
        # informan.
        rol, aviso_rol = rol_a_modificar(request, pk)
        if aviso_rol:
            return aviso_rol
        form = RolAltaForm(request.POST, instance=rol)
        form.is_valid()
        return formulario_de_la_modificacion(request, rol, form)
    except Exception:
        messages.error(request, "No se pudo modificar el rol.")
    else:
        messages.success(request, f'Rol "{datos["nombre_rol"]}" modificado con éxito.')

    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


# ---------------------------------------------------------------------------- consultas


def rol_a_consultar(request, pk):
    """
    Controla lo que comparten las consultas de un rol: que quien la pide sea el
    gerente, y que el rol exista y esté activo (uno dado de baja ya no existe
    para el usuario). Devuelve el rol, o la ventana de aviso que explica por qué
    no se puede.
    """
    if not es_gerente(request.user):
        return None, aviso(request, "No tiene acceso a los roles.")
    rol = Rol.objects.filter(pk=pk, baja=False).first()
    if rol is None:
        return None, aviso(request, "El rol no existe.")
    return rol, None


@login_required
@require_GET
def ver_permisos(request, pk):
    """
    Botón "Ver permisos": la ventana con el nombre y la descripción del rol y
    sus permisos, agrupados por módulo. Es solo de consulta.
    """
    rol, aviso_rol = rol_a_consultar(request, pk)
    if aviso_rol:
        return aviso_rol
    return render(
        request,
        PLANTILLA_PERMISOS,
        {"rol": rol, "grupos": agrupar_por_modulo(rol.permisos.all())},
    )


@login_required
@require_GET
def ver_usuarios(request, pk):
    """
    Botón "Ver usuarios": la ventana con el nombre y la descripción del rol y
    los usuarios que lo tienen (activos, pendientes y dados de baja),
    ordenados por apellido y nombre, con su DNI y su estado. Es solo de
    consulta.
    """
    rol, aviso_rol = rol_a_consultar(request, pk)
    if aviso_rol:
        return aviso_rol

    usuarios = list(rol.usuarios.order_by("apellido_usuario", "nombre_usuario", "pk"))
    for usuario in usuarios:
        usuario.dni_con_puntos = f"{int(usuario.dni_usuario):,}".replace(",", ".")
    return render(request, PLANTILLA_USUARIOS, {"rol": rol, "usuarios": usuarios})


# ---------------------------------------------------------------------------- baja


def rol_a_dar_de_baja(request, pk):
    """
    Controla lo que comparten los pasos de la baja: que quien la pide sea el
    gerente, y que el rol exista, no sea el de gerente ni el Empleado y esté
    activo. Devuelve el rol, o la ventana de aviso que explica por qué no se
    puede.
    """
    if not es_gerente(request.user):
        return None, aviso(request, "No tiene acceso a los roles.")
    rol = Rol.objects.filter(pk=pk).first()
    if rol is None:
        return None, aviso(request, "El rol no existe.")
    if rol.es_gerente:
        return None, aviso(request, "El rol de gerente no se puede dar de baja.")
    if rol.es_empleado:
        return None, aviso(request, "El rol de empleado no se puede dar de baja.")
    if rol.baja:
        return None, aviso(request, "El rol ya está dado de baja.")
    return rol, None


@login_required
@require_GET
def baja_rol(request, pk):
    """
    Botón "Dar de baja rol": pregunta si está seguro de dar de baja el rol y
    muestra a los usuarios que lo tienen (activos y dados de baja), marcando a
    los que se quedarán sin roles. Todavía no da de baja nada.
    """
    rol, aviso_rol = rol_a_dar_de_baja(request, pk)
    if aviso_rol:
        return aviso_rol

    # Los roles se cuentan antes de filtrar: si no, solo se contaría este.
    usuarios = (
        Usuario.objects.annotate(cantidad_roles=Count("roles"))
        .filter(roles=rol)
        .order_by("apellido_usuario", "nombre_usuario", "pk")
    )
    lista = []
    for usuario in usuarios:
        dni_con_puntos = f"{int(usuario.dni_usuario):,}".replace(",", ".")
        renglon = f"{usuario.nombre_usuario} {usuario.apellido_usuario} ({dni_con_puntos})"
        if usuario.cantidad_roles == 1:
            renglon += " — quedará sin roles"
        lista.append(renglon)

    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": f'¿Está seguro de que quiere dar de baja el rol "{rol.nombre_rol}"?',
            "detalle": (
                "Se les quitará este rol a los siguientes usuarios:"
                if lista
                else "Ningún usuario tiene este rol."
            ),
            "lista": lista,
            "url_aplicar": reverse("roles:aplicar_baja_rol", args=[rol.pk]),
            "datos": [],
        },
    )


@login_required
@require_POST
def aplicar_baja_rol(request, pk):
    """
    Botón "Aceptar" de la confirmación: da de baja el rol, se lo quita a todos
    los usuarios que lo tienen en ese momento y anuncia la operación. Después
    recarga la pantalla, que muestra el mensaje arriba de la lista.

    Si mientras tanto el rol se dio de baja, el modelo lo rechaza y la ventana
    de aviso lo informa.
    """
    rol, aviso_rol = rol_a_dar_de_baja(request, pk)
    if aviso_rol:
        return aviso_rol

    try:
        fotos = {}
        ejecutar_operacion(
            request.user,
            "Baja de rol",
            rol.nombre_rol,
            rol.dar_baja,
            antes=lambda: fotos_de_la_baja(rol, fotos),
            despues=lambda _: despues_de_la_baja(rol, fotos),
        )
    except ValidationError as error:
        return aviso(request, error.messages[0])
    except Exception:
        messages.error(request, "No se pudo dar de baja el rol.")
    else:
        messages.success(request, f'Rol "{rol.nombre_rol}" dado de baja con éxito.')

    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta
