"""
Vistas del ingreso con Google — Gestión Gama.

Iniciar sesión y registrarse con Google: la ida a la página de Google, la
vuelta (con el código que permite pedir los datos de la persona), y la
pantalla del registro con Google, con su confirmación, Aceptar y Cancelar.
Vincular una cuenta con Google: la ida desde Mi cuenta, la misma vuelta, y la
página que pregunta si se quiere vincular, con Aceptar y Cancelar.

Lo que se quería hacer y el código de la ida (state) se guardan en la sesión
del servidor al ir a Google, y se usan una sola vez a la vuelta. Los datos de
Google de quien se registra también quedan en la sesión, nunca en el
formulario, para que el correo y la cuenta de Google no se puedan alterar.
"""

import logging
import secrets

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST
from django_htmx.http import HttpResponseClientRedirect

from apps.auditoria.servicios import registrar_log
from apps.comun.operaciones import ejecutar_operacion, operacion_realizada

from ..auditoria import del_usuario, registrar_inicio
from ..forms import RegistroConGoogleForm, VueltaDeGoogleForm
from ..google import datos_de_google, url_de_google
from ..models import Usuario
from ..servicios import primera_pantalla
from ..tasks import avisar_registro

fallas = logging.getLogger(__name__)


@require_GET
def iniciar_sesion_con_google(request):
    """El botón de Google del inicio de sesión: lleva a Google para entrar."""
    if request.user.is_authenticated:
        return redirect(primera_pantalla(request.user))
    state = secrets.token_urlsafe(32)
    request.session["google_state"] = state
    request.session["google_accion"] = "iniciar"
    return redirect(url_de_google(request, state))


@require_GET
def registrarse_con_google(request):
    """El enlace "registrate con Google": lleva a Google para registrarse."""
    if request.user.is_authenticated:
        return redirect(primera_pantalla(request.user))
    state = secrets.token_urlsafe(32)
    request.session["google_state"] = state
    request.session["google_accion"] = "registrar"
    return redirect(url_de_google(request, state))


@require_GET
def vuelta_de_google(request):
    """
    La dirección a la que vuelve Google. Controla la vuelta (VueltaDeGoogleForm)
    y le pide a Google los datos de la persona. Para entrar, inicia la sesión
    de la cuenta vinculada a esa cuenta de Google, si está activa; para
    registrarse, guarda los datos en la sesión y lleva a la pantalla del
    registro con Google. Los rechazos se informan en el inicio de sesión. Para
    vincular una cuenta, sigue vuelta_para_vincular.
    """
    if request.session.get("google_accion") == "vincular":
        return vuelta_para_vincular(request)
    if request.user.is_authenticated:
        return redirect(primera_pantalla(request.user))
    state = request.session.pop("google_state", None)
    accion = request.session.pop("google_accion", None)
    form = VueltaDeGoogleForm(request.GET, state_guardado=state)
    if not form.is_valid():
        messages.error(request, "No se pudo completar el ingreso con Google.")
        return redirect("usuarios:login")
    try:
        datos = datos_de_google(request, form.cleaned_data["code"])
    except Exception:
        messages.error(request, "El ingreso con Google no está disponible en este momento.")
        return redirect("usuarios:login")
    if not datos["verificado"]:
        messages.error(request, "No se pudo completar el ingreso con Google.")
        return redirect("usuarios:login")

    vinculada = Usuario.objects.filter(id_google_usuario=datos["id"]).first()
    if accion == "iniciar":
        if vinculada is None:
            messages.error(
                request,
                "No hay una cuenta registrada con esa cuenta de Google. Regístrese con Google.",
            )
        elif vinculada.estado == Usuario.Estado.PENDIENTE:
            messages.error(request, "Su registro todavía no fue aprobado por el gerente.")
        elif not vinculada.is_active:
            messages.error(request, "Su cuenta ya no está activa.")
        else:
            # Primero el log: sin él, no se inicia la sesión.
            from .sesion import direccion_del_dispositivo

            try:
                registrar_inicio(vinculada, "Google", direccion_del_dispositivo(request))
            except Exception:
                fallas.exception("No se pudo registrar el inicio de sesión de %s.", vinculada)
                messages.error(request, "No se pudo iniciar sesión. Intente nuevamente.")
                return redirect("usuarios:login")
            # login() guarda el usuario en la sesión y cambia su identificador.
            login(request, vinculada)
            operacion_realizada.send_robust(
                sender=None,
                usuario=vinculada,
                operacion="Inicio de sesión",
                detalle=f"{vinculada} inició sesión.",
                exito=True,
                error=None,
                solo_gerente=True,
            )
            return redirect(primera_pantalla(vinculada))
        return redirect("usuarios:login")

    if vinculada is not None:
        messages.error(
            request, "Esa cuenta de Google ya está registrada. Inicie sesión con Google."
        )
        return redirect("usuarios:login")
    if Usuario.objects.filter(correo_usuario=datos["correo"]).exists():
        messages.error(
            request,
            "Ya existe una cuenta con ese correo. Inicie sesión con su contraseña y vincule "
            "Google desde Mi cuenta.",
        )
        return redirect("usuarios:login")
    request.session["google_datos"] = datos
    return redirect("usuarios:registro_con_google")


@require_GET
def registro_con_google(request):
    """
    La pantalla del registro con Google: el nombre y el apellido de Google, que
    se pueden corregir, el correo a la vista y los datos que faltan. Sin los
    datos de Google en la sesión, lleva a registrarse con Google.
    """
    if request.user.is_authenticated:
        return redirect(primera_pantalla(request.user))
    datos = request.session.get("google_datos")
    if datos is None:
        return redirect("usuarios:registrarse_con_google")
    form = RegistroConGoogleForm(
        initial={"nombre_usuario": datos["nombre"], "apellido_usuario": datos["apellido"]}
    )
    return render(
        request, "usuarios/registro_con_google.html", {"form": form, "correo": datos["correo"]}
    )


@require_POST
def confirmar_registro_con_google(request):
    """
    Botón Registrar: controla los datos sin guardar nada. Si están bien, abre
    la ventana que pregunta si quiere registrarse, con los datos y el correo
    para revisarlos y una copia oculta de los datos (sin el correo), que envía
    Aceptar. Si no, vuelve a mostrar el formulario con los errores.
    """
    if request.user.is_authenticated:
        return redirect(primera_pantalla(request.user))
    datos = request.session.get("google_datos")
    if datos is None:
        return redirect("usuarios:registrarse_con_google")
    form = RegistroConGoogleForm(request.POST, correo=datos["correo"])
    if not form.is_valid():
        respuesta = render(
            request,
            "usuarios/registro_con_google.html",
            {"form": form, "correo": datos["correo"], "errores": True},
        )
        respuesta["HX-Retarget"] = "#registro-tarjeta"
        respuesta["HX-Reswap"] = "outerHTML"
        respuesta["HX-Reselect"] = "#registro-tarjeta"
        return respuesta
    return render(
        request,
        "usuarios/partials/_modal_confirmar_registro_con_google.html",
        {"datos": form.cleaned_data, "correo": datos["correo"]},
    )


@require_POST
def aplicar_registro_con_google(request):
    """
    Botón Aceptar de la ventana: vuelve a controlar los datos y da de alta la
    cuenta pendiente, vinculada a la cuenta de Google y con el correo de Google
    (nunca con uno enviado en el formulario). Avisa al gerente con una
    notificación y, aparte, con un correo, borra los datos de Google de la
    sesión y lleva al inicio de sesión con el mensaje del registro pendiente.
    """
    if request.user.is_authenticated:
        return redirect(primera_pantalla(request.user))
    datos = request.session.get("google_datos")
    if datos is None:
        return redirect("usuarios:registrarse_con_google")
    form = RegistroConGoogleForm(request.POST, correo=datos["correo"])
    if form.is_valid():
        valores = form.cleaned_data
        rechazo = None
        try:
            # La cuenta pendiente y su log, juntos. Un rechazo sale de la
            # transacción sin deshacer lo que otra operación dejó guardado.
            with transaction.atomic():
                try:
                    usuario = Usuario.registrar_con_google(
                        datos["id"],
                        valores["nombre_usuario"],
                        valores["apellido_usuario"],
                        datos["correo"],
                        valores["dni_usuario"],
                        valores["telefono_usuario"],
                        valores["direccion_usuario"],
                    )
                except ValidationError as error:
                    rechazo = error
                else:
                    registrar_log("Solicitud de registro", None, None, del_usuario(usuario))
        except Exception:
            fallas.exception("No se pudo registrar la solicitud de registro con Google.")
            form.add_error(
                None,
                "Hubo un problema y su solicitud de registro no pudo procesarse. "
                "Intente nuevamente.",
            )
        else:
            if rechazo is not None:
                # Algo cambió desde la confirmación: se informa arriba.
                for mensaje in rechazo.messages:
                    form.add_error(None, mensaje)
            else:
                del request.session["google_datos"]
                operacion_realizada.send_robust(
                    sender=None,
                    usuario=None,
                    operacion="Solicitud de registro",
                    detalle=f"{usuario} ({usuario.correo_usuario}) solicitó registrarse.",
                    exito=True,
                    error=None,
                    solo_gerente=True,
                )
                # El correo al gerente sale aparte, cuando la cuenta ya quedó
                # guardada: el solicitante no espera a que se envíe.
                transaction.on_commit(lambda: avisar_registro.delay(usuario.pk), robust=True)
                return HttpResponseClientRedirect(reverse("usuarios:login") + "?registro=pendiente")
    # Los errores: la pantalla entera, y HTMX reemplaza solo la tarjeta y cierra la ventana.
    respuesta = render(
        request,
        "usuarios/registro_con_google.html",
        {"form": form, "correo": datos["correo"], "errores": True},
    )
    respuesta["HX-Retarget"] = "#registro-tarjeta"
    respuesta["HX-Reswap"] = "outerHTML"
    respuesta["HX-Reselect"] = "#registro-tarjeta"
    return respuesta


@require_POST
def cancelar_registro_con_google(request):
    """
    Botón Cancelar de la pantalla: descarta los datos de Google y lleva al
    inicio de sesión.
    """
    if request.user.is_authenticated:
        return redirect(primera_pantalla(request.user))
    request.session.pop("google_datos", None)
    return redirect("usuarios:login")


# ---------------------------------------------------------------------------- vincular una cuenta


@login_required
@require_GET
def vincular_con_google(request):
    """El enlace "Vincular cuenta de Google" de Mi cuenta: lleva a Google para vincular."""
    state = secrets.token_urlsafe(32)
    request.session["google_state"] = state
    request.session["google_accion"] = "vincular"
    return redirect(url_de_google(request, state))


def vuelta_para_vincular(request):
    """
    La vuelta de Google cuando se fue a vincular la cuenta. Controla la vuelta
    y los datos de Google como el ingreso, y que se pueda vincular (sin guardar
    nada). Si se puede, guarda los datos de Google en la sesión y lleva a la
    página que pregunta si se quiere vincular; si no, informa por qué en la
    primera pantalla del usuario. Sin la sesión iniciada, lleva al inicio de
    sesión.
    """
    state = request.session.pop("google_state", None)
    request.session.pop("google_accion", None)
    if not request.user.is_authenticated:
        return redirect("usuarios:login")
    destino = primera_pantalla(request.user)
    form = VueltaDeGoogleForm(request.GET, state_guardado=state)
    if not form.is_valid():
        messages.error(request, "No se pudo completar la vinculación con Google.")
        return redirect(destino)
    try:
        datos = datos_de_google(request, form.cleaned_data["code"])
    except Exception:
        messages.error(request, "La vinculación con Google no está disponible en este momento.")
        return redirect(destino)
    if not datos["verificado"]:
        messages.error(request, "No se pudo completar la vinculación con Google.")
        return redirect(destino)
    try:
        request.user.validar_vincular_google(datos["id"], datos["correo"])
    except ValidationError as error:
        messages.error(request, error.messages[0])
        return redirect(destino)
    request.session["google_vincular"] = {"id": datos["id"], "correo": datos["correo"]}
    return redirect("usuarios:vincular_google")


@login_required
@require_GET
def vincular_google(request):
    """
    La página que pregunta si se quiere vincular la cuenta de Google, con su
    correo, Aceptar y Cancelar. Sin los datos de Google en la sesión, lleva a
    la primera pantalla.
    """
    datos = request.session.get("google_vincular")
    if datos is None:
        return redirect(primera_pantalla(request.user))
    return render(request, "usuarios/vincular_google.html", {"correo": datos["correo"]})


@login_required
@require_POST
def aplicar_vincular_google(request):
    """
    Botón Aceptar: vincula la cuenta de Google guardada en la sesión (el modelo
    vuelve a controlar todo), anuncia la operación y lleva a la primera
    pantalla con el mensaje. Los datos de Google se borran de la sesión.
    """
    datos = request.session.pop("google_vincular", None)
    destino = primera_pantalla(request.user)
    if datos is None:
        return redirect(destino)
    usuario = request.user
    nombre = f"{usuario.nombre_usuario} {usuario.apellido_usuario}"
    try:
        ejecutar_operacion(
            usuario,
            "Vinculación con Google",
            nombre,
            usuario.vincular_google,
            datos["id"],
            datos["correo"],
            antes=lambda: del_usuario(usuario),
            despues=lambda _: del_usuario(usuario),
        )
    except ValidationError as error:
        messages.error(request, error.messages[0])
    except Exception:
        messages.error(request, "No se pudo vincular la cuenta de Google.")
    else:
        messages.success(request, "Su cuenta de Google se vinculó con éxito.")
    return redirect(destino)


@login_required
@require_POST
def cancelar_vincular_google(request):
    """Botón Cancelar: descarta los datos de Google y lleva a la primera pantalla."""
    request.session.pop("google_vincular", None)
    return redirect(primera_pantalla(request.user))
