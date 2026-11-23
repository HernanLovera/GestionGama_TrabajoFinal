"""
Vistas del inicio y del cierre de sesión — Gestión Gama.

El inicio de sesión, la pantalla para quien no puede ver ninguna pantalla, la
ventana que confirma el cierre y el cierre. Los controles de las credenciales
y del bloqueo del dispositivo están en LoginForm.
"""

import logging

from django.conf import settings
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST
from django_htmx.http import HttpResponseClientRedirect

from apps.comun.operaciones import operacion_realizada

from ..auditoria import registrar_cierre, registrar_inicio
from ..forms import AvisosLoginForm, LoginForm
from ..servicios import primera_pantalla

fallas = logging.getLogger(__name__)


def direccion_del_dispositivo(request):
    """
    La dirección del dispositivo desde el que llega el pedido, con la que se
    cuentan los intentos fallidos del inicio de sesión.

    Es el único lugar donde se lee. En el servidor, los pedidos pasan por Nginx
    y todos llegan desde su dirección: la del dispositivo viene en el encabezado
    X-Real-IP, que Nginx escribe siempre (reemplaza el que mande el navegador).
    Si faltara, se usa la de la conexión. En la PC no hay Nginx, y ese
    encabezado lo podría inventar cualquiera para esquivar el bloqueo, así que
    se ignora.
    """
    if settings.DETRAS_DE_PROXY:
        return request.META.get("HTTP_X_REAL_IP") or request.META.get("REMOTE_ADDR", "")
    return request.META.get("REMOTE_ADDR", "")


def login_vista(request):
    """
    La pantalla del inicio de sesión.

    GET muestra el formulario; POST lo valida (ver LoginForm) y, si es
    correcto, inicia la sesión, avisa al gerente y lleva a la primera pantalla
    que el usuario puede ver. Con la sesión ya iniciada, lleva directamente a
    esa pantalla.
    """
    if request.user.is_authenticated:
        return redirect(primera_pantalla(request.user))

    dispositivo = direccion_del_dispositivo(request)
    aviso = None
    exito = None
    if request.method == "POST":
        form = LoginForm(request.POST, dispositivo=dispositivo)
        if form.is_valid():
            usuario = form.usuario
            # Primero el log: sin él, no se inicia la sesión.
            try:
                registrar_inicio(usuario, "Correo y contraseña", dispositivo)
            except Exception:
                fallas.exception("No se pudo registrar el inicio de sesión de %s.", usuario)
                aviso = "No se pudo iniciar sesión. Intente nuevamente."
                return render(request, "usuarios/login.html", {"form": form, "aviso": aviso})
            # login() guarda el usuario en la sesión y cambia su identificador,
            # para que no sirva uno conocido de antes.
            login(request, usuario)
            operacion_realizada.send_robust(
                sender=None,
                usuario=usuario,
                operacion="Inicio de sesión",
                detalle=f"{usuario} inició sesión.",
                exito=True,
                error=None,
                solo_gerente=True,
            )
            return redirect(primera_pantalla(usuario))
    else:
        form = LoginForm(dispositivo=dispositivo)
        # Las marcas de la dirección se controlan en AvisosLoginForm.
        marcas = AvisosLoginForm(request.GET)
        if marcas.is_valid():
            # Se llega acá desde un pedido de HTMX que no tenía sesión (ver
            # SesionVencidaHtmxMiddleware): se avisa por qué hay que volver a entrar.
            if marcas.cleaned_data["sesion_vencida"]:
                aviso = "Su sesión venció. Inicie sesión nuevamente."
            # Se llega acá después de registrarse (ver aplicar_registro).
            if marcas.cleaned_data["registro"]:
                exito = (
                    "Su registro quedó pendiente de confirmación. Le avisaremos por correo "
                    "cuando el gerente lo apruebe."
                )

    return render(request, "usuarios/login.html", {"form": form, "aviso": aviso, "exito": exito})


@login_required
def sin_rol(request):
    """
    La pantalla de quien no puede ver ninguna pantalla del sistema: no tiene
    roles, o sus roles no le dan ninguna. Muestra el mensaje para que se
    comunique con el gerente, y el menú solo con el cambio de tema y el cierre
    de sesión. Quien sí puede ver alguna pantalla va a la suya.
    """
    pantalla = primera_pantalla(request.user)
    if pantalla != "usuarios:sin_rol":
        return redirect(pantalla)
    return render(request, "usuarios/sin_rol.html")


@login_required
@require_GET
def confirmar_cierre(request):
    """La ventana que pregunta si se quiere cerrar la sesión."""
    return render(request, "usuarios/partials/_modal_confirmar_cierre.html")


@login_required
@require_POST
def cerrar_sesion(request):
    """
    Cierra la sesión, avisa al gerente y lleva la página entera al inicio de
    sesión.

    Solo acepta POST: si respondiera a un GET, bastaría con que una página
    ajena incluyera una imagen con esta dirección para cerrar la sesión sin que
    el usuario lo pida. Lo pide el botón Aceptar de la ventana de la
    confirmación, con HTMX: por eso la respuesta le indica a HTMX que navegue
    al inicio de sesión, en lugar de mostrarlo dentro de la ventana.
    """
    usuario = request.user
    # logout() borra los datos de la sesión y cambia su identificador: la
    # sesión anterior queda inutilizable aunque alguien la hubiera copiado.
    logout(request)
    # La sesión se cierra igual aunque falle su log: el usuario pidió salir.
    try:
        registrar_cierre(usuario)
    except Exception as falla:
        fallas.exception("No se pudo registrar el cierre de sesión de %s.", usuario)
        exito, error = False, str(falla)
    else:
        exito, error = True, None
    operacion_realizada.send_robust(
        sender=None,
        usuario=usuario,
        operacion="Cierre de sesión",
        detalle=f"{usuario} cerró la sesión.",
        exito=exito,
        error=error,
        solo_gerente=True,
    )
    return HttpResponseClientRedirect(reverse("usuarios:login"))
