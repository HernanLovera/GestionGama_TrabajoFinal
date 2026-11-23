"""
Vistas de la pantalla de usuarios — Gestión Gama.

La lista de todos los usuarios, con la búsqueda por nombre o por DNI y el
filtro por estado, la ventana con los roles de un usuario, y la confirmación y
el rechazo de los registros pendientes. Solo para el gerente.
"""

from urllib.parse import urlencode

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.db.models import Value
from django.db.models.functions import Concat
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from apps.comun.operaciones import ejecutar_operacion
from apps.roles.models import Rol

from ..auditoria import del_usuario
from ..forms import ConfirmacionContrasenaForm, FiltroUsuariosForm, RolesUsuarioForm
from ..models import Usuario
from ..servicios import cerrar_sesiones, es_gerente

USUARIOS_POR_PAGINA = 15
PLANTILLA_USUARIOS = "usuarios/usuarios.html"
PLANTILLA_FILTRADO = "usuarios/partials/_respuesta_filtrado.html"
PLANTILLA_ROLES_USUARIO = "usuarios/partials/_modal_roles_usuario.html"
PLANTILLA_SIN_ACCESO = "sin_acceso.html"
PLANTILLA_AVISO = "partials/_modal_aviso.html"
PLANTILLA_CONFIRMAR = "inventario/partials/_modal_confirmar.html"
PLANTILLA_EDITAR_ROLES = "usuarios/partials/_modal_editar_roles.html"
PLANTILLA_ROLES_SELECCIONABLES = "usuarios/partials/_roles_seleccionables.html"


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
        # Los botones del filtro de estado, con sus rótulos en plural.
        "estados": [
            ("", "Todos"),
            (Usuario.Estado.PENDIENTE, "Pendientes"),
            (Usuario.Estado.ACTIVO, "Activos"),
            (Usuario.Estado.INACTIVO, "Inactivos"),
        ],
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


# ---------------------------------------------------------------------------- solicitudes


def solicitud_a_gestionar(request, pk):
    """
    Controla lo que comparten los pasos de la confirmación y del rechazo de un
    registro: que quien los pide sea el gerente, y que el usuario exista y siga
    pendiente. Devuelve el usuario, o la ventana de aviso que explica por qué
    no se puede.
    """
    if not es_gerente(request.user):
        return None, render(request, PLANTILLA_AVISO, {"aviso": "No tiene acceso a los usuarios."})
    usuario = Usuario.objects.filter(pk=pk).first()
    if usuario is None:
        return None, render(request, PLANTILLA_AVISO, {"aviso": "El usuario no existe."})
    if usuario.estado != Usuario.Estado.PENDIENTE:
        return None, render(
            request, PLANTILLA_AVISO, {"aviso": "El registro no está pendiente de confirmación."}
        )
    return usuario, None


def enviar_correo_al_usuario(request, correo, asunto, cuerpo):
    """
    Envía el correo al usuario (o al solicitante de un registro), en el
    momento. Si falla, la operación ya está guardada y se mantiene: la pantalla
    avisa que no fue notificado.
    """
    try:
        send_mail(asunto, cuerpo, None, [correo])
    except Exception:
        messages.error(
            request, "No se pudo enviar el correo al usuario: debe ser notificado por otro medio."
        )


@login_required
@require_GET
def confirmar_solicitud(request, pk):
    """
    Botón "Confirmar registro": pregunta si está seguro de confirmar el
    registro y muestra los datos del solicitante. Todavía no cambia nada.
    """
    usuario, aviso = solicitud_a_gestionar(request, pk)
    if aviso:
        return aviso
    dni_con_puntos = f"{int(usuario.dni_usuario):,}".replace(",", ".")
    nombre = f"{usuario.nombre_usuario} {usuario.apellido_usuario} ({dni_con_puntos})"
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": f"¿Está seguro de que quiere confirmar el registro de {nombre}?",
            "lista": [
                f"Nombre: {usuario.nombre_usuario}",
                f"Apellido: {usuario.apellido_usuario}",
                f"DNI: {dni_con_puntos}",
                f"Teléfono: {usuario.telefono_usuario}",
                f"Dirección: {usuario.direccion_usuario}",
                f"Correo: {usuario.correo_usuario}",
            ],
            "url_aplicar": reverse("usuarios:aplicar_confirmar_solicitud", args=[usuario.pk]),
            "datos": [],
        },
    )


@login_required
@require_POST
def aplicar_confirmar_solicitud(request, pk):
    """
    Aceptar de la confirmación: activa la cuenta (con el rol Empleado que
    recibió al registrarse), le avisa al solicitante por correo y anuncia la
    operación. Después recarga la pantalla, que muestra el mensaje.

    Si mientras tanto el registro dejó de estar pendiente, el modelo lo rechaza
    y la ventana de aviso lo informa.
    """
    usuario, aviso = solicitud_a_gestionar(request, pk)
    if aviso:
        return aviso

    nombre = f"{usuario.nombre_usuario} {usuario.apellido_usuario}"
    try:
        ejecutar_operacion(
            request.user,
            "Alta de usuario",
            nombre,
            usuario.confirmar_registro,
            antes=lambda: del_usuario(usuario),
            despues=lambda _: del_usuario(usuario),
        )
    except ValidationError as error:
        return render(request, PLANTILLA_AVISO, {"aviso": error.messages[0]})
    except Exception:
        messages.error(request, "No se pudo dar de alta al usuario.")
    else:
        messages.success(request, f'Usuario "{nombre}" dado de alta con éxito.')
        enviar_correo_al_usuario(
            request,
            usuario.correo_usuario,
            "Tu cuenta en Gama está activa",
            f"Hola {usuario.nombre_usuario}:\n\n"
            "El gerente aprobó tu registro: ya podés iniciar sesión en el sistema con tu "
            "correo y tu contraseña.\n\n"
            f"{settings.URL_DEL_SISTEMA}{reverse('usuarios:login')}\n\n"
            "-Gama",
        )
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


@login_required
@require_GET
def rechazar_solicitud(request, pk):
    """
    Botón "Rechazar registro": pregunta si está seguro de rechazar el registro
    y muestra los datos del solicitante. Todavía no cambia nada.
    """
    usuario, aviso = solicitud_a_gestionar(request, pk)
    if aviso:
        return aviso
    dni_con_puntos = f"{int(usuario.dni_usuario):,}".replace(",", ".")
    nombre = f"{usuario.nombre_usuario} {usuario.apellido_usuario} ({dni_con_puntos})"
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": (
                f"¿Está seguro de que quiere rechazar el registro de {nombre}? "
                "Sus datos se descartarán."
            ),
            "lista": [
                f"Nombre: {usuario.nombre_usuario}",
                f"Apellido: {usuario.apellido_usuario}",
                f"DNI: {dni_con_puntos}",
                f"Teléfono: {usuario.telefono_usuario}",
                f"Dirección: {usuario.direccion_usuario}",
                f"Correo: {usuario.correo_usuario}",
            ],
            "url_aplicar": reverse("usuarios:aplicar_rechazar_solicitud", args=[usuario.pk]),
            "datos": [],
        },
    )


@login_required
@require_POST
def aplicar_rechazar_solicitud(request, pk):
    """
    Aceptar del rechazo: borra la cuenta (su DNI y su correo se pueden volver a
    usar), le avisa al solicitante por correo y anuncia la operación. Después
    recarga la pantalla, que muestra el mensaje.

    El nombre y el correo se toman antes de borrar la cuenta. Si mientras tanto
    el registro dejó de estar pendiente, el modelo lo rechaza y la ventana de
    aviso lo informa.
    """
    usuario, aviso = solicitud_a_gestionar(request, pk)
    if aviso:
        return aviso

    nombre = f"{usuario.nombre_usuario} {usuario.apellido_usuario}"
    primer_nombre = usuario.nombre_usuario
    correo = usuario.correo_usuario
    try:
        # La cuenta se borra: el log la guarda solo antes.
        ejecutar_operacion(
            request.user,
            "Rechazo de registro",
            nombre,
            usuario.rechazar_registro,
            antes=lambda: del_usuario(usuario),
        )
    except ValidationError as error:
        return render(request, PLANTILLA_AVISO, {"aviso": error.messages[0]})
    except Exception:
        messages.error(request, "No se pudo rechazar el registro.")
    else:
        messages.success(request, f'Registro de "{nombre}" rechazado.')
        enviar_correo_al_usuario(
            request,
            correo,
            "Rechazo de solicitud en Gama",
            f"Hola {primer_nombre}:\n\n"
            "Tu solicitud de registro en el sistema no fue aprobada.\n\n"
            "-Gama",
        )
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


# ---------------------------------------------------------------------------- roles de un usuario


def usuario_a_modificar_roles(request, pk):
    """
    Controla lo que comparten los pasos de la modificación de los roles: que
    quien la pide sea el gerente, y que el usuario exista, no sea el usuario
    gerente y esté activo. Devuelve el usuario, o la ventana de aviso que
    explica por qué no se puede.
    """
    if not es_gerente(request.user):
        return None, render(request, PLANTILLA_AVISO, {"aviso": "No tiene acceso a los usuarios."})
    usuario = Usuario.objects.filter(pk=pk).first()
    if usuario is None:
        return None, render(request, PLANTILLA_AVISO, {"aviso": "El usuario no existe."})
    if es_gerente(usuario):
        return None, render(
            request,
            PLANTILLA_AVISO,
            {"aviso": "Los roles del usuario gerente no se pueden modificar."},
        )
    if not usuario.is_active:
        return None, render(
            request,
            PLANTILLA_AVISO,
            {"aviso": "No se pueden modificar los roles: el usuario no está activo."},
        )
    return usuario, None


def ventana_de_roles(request, usuario, form, solo_tabla=False):
    """
    La ventana de los roles del usuario, o solo su tabla y su caja (al buscar o
    al marcar una casilla).

    Sin datos enviados, la selección es la de los roles que el usuario ya tiene;
    con datos, la que el formulario validó. La tabla muestra los roles que se
    pueden asignar (activos, sin el de gerente) cuyo nombre contiene lo
    buscado, con los seleccionados marcados; los seleccionados que la búsqueda
    deja fuera viajan ocultos, para no perderlos.
    """
    if form.is_bound:
        form.is_valid()
        busqueda = form.cleaned_data.get("q", "")
        seleccion = form.cleaned_data.get("roles", [])
    else:
        busqueda = ""
        seleccion = [rol for rol in usuario.roles.filter(baja=False) if not rol.es_gerente]
    seleccion = sorted(seleccion, key=lambda rol: rol.nombre_rol)
    elegidos = {rol.pk for rol in seleccion}

    roles = [
        rol
        for rol in Rol.objects.filter(baja=False, nombre_rol__icontains=busqueda).order_by(
            "nombre_rol"
        )
        if not rol.es_gerente
    ]
    for rol in roles:
        rol.marcado = rol.pk in elegidos
    a_la_vista = {rol.pk for rol in roles}

    contexto = {
        "usuario": usuario,
        "form": form,
        "busqueda": busqueda,
        "roles": roles,
        "seleccion": seleccion,
        "ocultos": [rol for rol in seleccion if rol.pk not in a_la_vista],
    }
    return render(
        request, PLANTILLA_ROLES_SELECCIONABLES if solo_tabla else PLANTILLA_EDITAR_ROLES, contexto
    )


@login_required
@require_GET
def editar_roles(request, pk):
    """Botón "Modificar roles": la ventana con los roles del usuario marcados."""
    usuario, aviso = usuario_a_modificar_roles(request, pk)
    if aviso:
        return aviso
    return ventana_de_roles(request, usuario, RolesUsuarioForm())


@login_required
@require_GET
def buscar_roles(request, pk):
    """
    La búsqueda y el marcar o desmarcar una casilla: devuelve la tabla con los
    roles que coinciden y la caja con los seleccionados.
    """
    usuario, aviso = usuario_a_modificar_roles(request, pk)
    if aviso:
        return aviso
    return ventana_de_roles(request, usuario, RolesUsuarioForm(request.GET), solo_tabla=True)


@login_required
@require_POST
def confirmar_roles(request, pk):
    """
    Botón "Aceptar" de la ventana: controla los roles y, si están bien,
    pregunta si está seguro de modificarlos, con la lista de los que va a
    tener. Todavía no modifica nada.
    """
    usuario, aviso = usuario_a_modificar_roles(request, pk)
    if aviso:
        return aviso

    form = RolesUsuarioForm(request.POST)
    if not form.is_valid():
        return ventana_de_roles(request, usuario, form)

    roles = sorted(form.cleaned_data["roles"], key=lambda rol: rol.nombre_rol)
    nombre = f"{usuario.nombre_usuario} {usuario.apellido_usuario}"
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": f"¿Está seguro de que quiere modificar los roles de {nombre}?",
            "lista": [rol.nombre_rol for rol in roles],
            "detalle": "" if roles else "El usuario quedará sin roles.",
            "url_aplicar": reverse("usuarios:aplicar_roles", args=[usuario.pk]),
            "url_volver": reverse("usuarios:volver_roles", args=[usuario.pk]),
            # Los roles validados viajan como campos ocultos hasta la confirmación.
            "datos": [("roles", rol.pk) for rol in roles],
        },
    )


@login_required
@require_POST
def volver_roles(request, pk):
    """Botón "Cancelar" de la confirmación: vuelve a la ventana con la selección."""
    usuario, aviso = usuario_a_modificar_roles(request, pk)
    if aviso:
        return aviso
    return ventana_de_roles(request, usuario, RolesUsuarioForm(request.POST))


@login_required
@require_POST
def aplicar_roles(request, pk):
    """
    Botón "Aceptar" de la confirmación: deja al usuario con los roles
    seleccionados y anuncia la operación. Después recarga la pantalla, que
    muestra el mensaje arriba de la lista.

    Si algo cambió mientras tanto (un rol se dio de baja, o el usuario dejó de
    estar activo), los mismos controles del principio lo encuentran y lo
    informan.
    """
    usuario, aviso = usuario_a_modificar_roles(request, pk)
    if aviso:
        return aviso

    form = RolesUsuarioForm(request.POST)
    if not form.is_valid():
        return ventana_de_roles(request, usuario, form)

    nombre = f"{usuario.nombre_usuario} {usuario.apellido_usuario}"
    try:
        ejecutar_operacion(
            request.user,
            "Modificación de roles",
            nombre,
            usuario.modificar_roles,
            form.cleaned_data["roles"],
            antes=lambda: del_usuario(usuario),
            despues=lambda _: del_usuario(usuario),
        )
    except ValidationError:
        usuario, aviso = usuario_a_modificar_roles(request, pk)
        if aviso:
            return aviso
        return ventana_de_roles(request, usuario, RolesUsuarioForm(request.POST))
    except Exception:
        messages.error(request, "No se pudieron modificar los roles.")
    else:
        messages.success(request, f'Roles de "{nombre}" modificados con éxito.')

    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


# ---------------------------------------------------------------------------- baja de un usuario


def usuario_a_dar_de_baja(request, pk):
    """
    Controla lo que comparten los pasos de la baja: que quien la pide sea el
    gerente, y que el usuario exista, no sea él mismo y esté activo. Devuelve
    el usuario, o la ventana de aviso que explica por qué no se puede.
    """
    if not es_gerente(request.user):
        return None, render(request, PLANTILLA_AVISO, {"aviso": "No tiene acceso a los usuarios."})
    usuario = Usuario.objects.filter(pk=pk).first()
    if usuario is None:
        return None, render(request, PLANTILLA_AVISO, {"aviso": "El usuario no existe."})
    if usuario.pk == request.user.pk:
        return None, render(
            request, PLANTILLA_AVISO, {"aviso": "No puede darse de baja a sí mismo."}
        )
    if not usuario.is_active:
        return None, render(
            request,
            PLANTILLA_AVISO,
            {"aviso": "No se puede dar de baja: el usuario no está activo."},
        )
    return usuario, None


@login_required
@require_GET
def baja_usuario(request, pk):
    """
    Botón "Dar de baja usuario": pregunta si está seguro de dar de baja al
    usuario, avisando que pierde el acceso en el momento, y pide la contraseña
    del gerente. Todavía no da de baja nada.
    """
    usuario, aviso = usuario_a_dar_de_baja(request, pk)
    if aviso:
        return aviso
    dni_con_puntos = f"{int(usuario.dni_usuario):,}".replace(",", ".")
    nombre = f"{usuario.nombre_usuario} {usuario.apellido_usuario} ({dni_con_puntos})"
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": f"¿Está seguro de que quiere dar de baja a {nombre}?",
            "detalle": "El usuario perderá el acceso al sistema de forma inmediata.",
            "url_aplicar": reverse("usuarios:aplicar_baja_usuario", args=[usuario.pk]),
            "pedir_password": True,
            "datos": [],
        },
    )


@login_required
@require_POST
def aplicar_baja_usuario(request, pk):
    """
    Botón "Aceptar" de la confirmación: con la contraseña correcta del gerente,
    da de baja al usuario (conservando sus datos y sus roles), cierra todas sus
    sesiones, le avisa por correo y anuncia la operación. Después recarga la
    pantalla, que muestra el mensaje.

    Con la contraseña incorrecta o vacía, vuelve la confirmación con el error.
    Si mientras tanto el usuario dejó de estar activo, el modelo lo rechaza y la
    ventana de aviso lo informa.
    """
    usuario, aviso = usuario_a_dar_de_baja(request, pk)
    if aviso:
        return aviso

    form = ConfirmacionContrasenaForm(request.POST, usuario=request.user)
    if not form.is_valid():
        dni_con_puntos = f"{int(usuario.dni_usuario):,}".replace(",", ".")
        nombre = f"{usuario.nombre_usuario} {usuario.apellido_usuario} ({dni_con_puntos})"
        return render(
            request,
            PLANTILLA_CONFIRMAR,
            {
                "mensaje": f"¿Está seguro de que quiere dar de baja a {nombre}?",
                "detalle": "El usuario perderá el acceso al sistema de forma inmediata.",
                "url_aplicar": reverse("usuarios:aplicar_baja_usuario", args=[usuario.pk]),
                "pedir_password": True,
                "form": form,
                "datos": [],
            },
        )

    nombre = f"{usuario.nombre_usuario} {usuario.apellido_usuario}"
    try:
        ejecutar_operacion(
            request.user,
            "Baja de usuario",
            nombre,
            usuario.dar_baja,
            antes=lambda: del_usuario(usuario),
            despues=lambda _: del_usuario(usuario),
        )
    except ValidationError as error:
        return render(request, PLANTILLA_AVISO, {"aviso": error.messages[0]})
    except Exception:
        messages.error(request, "No se pudo dar de baja al usuario.")
    else:
        cerrar_sesiones(usuario)
        messages.success(request, f'Usuario "{nombre}" dado de baja con éxito.')
        enviar_correo_al_usuario(
            request,
            usuario.correo_usuario,
            "Desactivación de tu cuenta en Gama",
            f"Hola {usuario.nombre_usuario}:\n\n"
            "Tu cuenta en el sistema fue dada de baja: ya no podés ingresar al sistema.\n\n"
            "-Gama",
        )

    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


# ---------------------------------------------------------------------------- reactivación


def usuario_a_reactivar(request, pk):
    """
    Controla lo que comparten los pasos de la reactivación: que quien la pide
    sea el gerente, y que el usuario exista y esté dado de baja. Devuelve el
    usuario, o la ventana de aviso que explica por qué no se puede.
    """
    if not es_gerente(request.user):
        return None, render(request, PLANTILLA_AVISO, {"aviso": "No tiene acceso a los usuarios."})
    usuario = Usuario.objects.filter(pk=pk).first()
    if usuario is None:
        return None, render(request, PLANTILLA_AVISO, {"aviso": "El usuario no existe."})
    if usuario.estado != Usuario.Estado.INACTIVO:
        return None, render(request, PLANTILLA_AVISO, {"aviso": "El usuario no está dado de baja."})
    return usuario, None


@login_required
@require_GET
def reactivar_usuario(request, pk):
    """
    Botón "Reactivar": pregunta si está seguro de reactivar al usuario,
    avisando que vuelve a tener acceso con sus roles, y pide la contraseña del
    gerente. Todavía no reactiva nada.
    """
    usuario, aviso = usuario_a_reactivar(request, pk)
    if aviso:
        return aviso
    dni_con_puntos = f"{int(usuario.dni_usuario):,}".replace(",", ".")
    nombre = f"{usuario.nombre_usuario} {usuario.apellido_usuario} ({dni_con_puntos})"
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": f"¿Está seguro de que quiere reactivar a {nombre}?",
            "detalle": "El usuario volverá a tener acceso al sistema con sus roles.",
            "url_aplicar": reverse("usuarios:aplicar_reactivar_usuario", args=[usuario.pk]),
            "pedir_password": True,
            "datos": [],
        },
    )


@login_required
@require_POST
def aplicar_reactivar_usuario(request, pk):
    """
    Botón "Aceptar" de la confirmación: con la contraseña correcta del gerente,
    reactiva la cuenta (con sus datos y sus roles), le avisa por correo y
    anuncia la operación. Después recarga la pantalla, que muestra el mensaje.

    Con la contraseña incorrecta o vacía, vuelve la confirmación con el error.
    Si mientras tanto la cuenta ya se reactivó, el modelo lo rechaza y la
    ventana de aviso lo informa.
    """
    usuario, aviso = usuario_a_reactivar(request, pk)
    if aviso:
        return aviso

    form = ConfirmacionContrasenaForm(request.POST, usuario=request.user)
    if not form.is_valid():
        dni_con_puntos = f"{int(usuario.dni_usuario):,}".replace(",", ".")
        nombre = f"{usuario.nombre_usuario} {usuario.apellido_usuario} ({dni_con_puntos})"
        return render(
            request,
            PLANTILLA_CONFIRMAR,
            {
                "mensaje": f"¿Está seguro de que quiere reactivar a {nombre}?",
                "detalle": "El usuario volverá a tener acceso al sistema con sus roles.",
                "url_aplicar": reverse("usuarios:aplicar_reactivar_usuario", args=[usuario.pk]),
                "pedir_password": True,
                "form": form,
                "datos": [],
            },
        )

    nombre = f"{usuario.nombre_usuario} {usuario.apellido_usuario}"
    try:
        ejecutar_operacion(
            request.user,
            "Reactivación de usuario",
            nombre,
            usuario.reactivar,
            antes=lambda: del_usuario(usuario),
            despues=lambda _: del_usuario(usuario),
        )
    except ValidationError as error:
        return render(request, PLANTILLA_AVISO, {"aviso": error.messages[0]})
    except Exception:
        messages.error(request, "No se pudo reactivar al usuario.")
    else:
        messages.success(request, f'Usuario "{nombre}" reactivado con éxito.')
        enviar_correo_al_usuario(
            request,
            usuario.correo_usuario,
            "Reactivación de tu cuenta en Gama",
            f"Hola {usuario.nombre_usuario}:\n\n"
            "Tu cuenta en el sistema fue reactivada: ya podés volver a ingresar al sistema.\n\n"
            "-Gama",
        )

    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta
