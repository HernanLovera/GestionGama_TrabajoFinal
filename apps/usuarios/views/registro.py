"""
Vistas del registro de una cuenta — Gestión Gama.

La pantalla del registro, el botón Registrar (controla los datos y abre la
ventana de confirmación), el botón Aceptar de la ventana (guarda el registro y
envía el correo de confirmación) y la página del enlace de ese correo (da de
alta la cuenta pendiente y avisa al gerente). Los controles de los datos están
en RegistroForm y en el modelo Registro.
"""

import logging

from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.db import transaction
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST
from django_htmx.http import HttpResponseClientRedirect

from apps.auditoria.servicios import registrar_log
from apps.comun.operaciones import operacion_realizada

from ..auditoria import del_registro
from ..forms import RegistroForm
from ..models import Registro
from ..servicios import primera_pantalla
from ..tasks import avisar_registro

fallas = logging.getLogger(__name__)

PLANTILLA_REGISTRO = "usuarios/registro.html"


def registro(request):
    """La pantalla del registro. Con la sesión iniciada, lleva a la primera pantalla."""
    if request.user.is_authenticated:
        return redirect(primera_pantalla(request.user))
    return render(request, PLANTILLA_REGISTRO, {"form": RegistroForm()})


@require_POST
def confirmar_registro(request):
    """
    Botón Registrar: controla los datos sin guardar nada. Si están bien, abre
    la ventana que pregunta si quiere registrarse, con los datos para
    revisarlos y una copia oculta de ellos, que envía Aceptar. La copia no
    lleva la contraseña ni su confirmación, para no escribirlas en la página:
    Aceptar las toma del formulario de la pantalla, que sigue detrás de la
    ventana. Si no, vuelve a mostrar el formulario con cada error debajo de su
    campo.

    El formulario se muestra reemplazando la tarjeta de la pantalla: la
    respuesta es la pantalla entera, y los encabezados le indican a HTMX qué
    parte tomar y dónde ponerla.
    """
    if request.user.is_authenticated:
        return redirect(primera_pantalla(request.user))

    form = RegistroForm(request.POST)
    if not form.is_valid():
        respuesta = render(request, PLANTILLA_REGISTRO, {"form": form, "errores": True})
        respuesta["HX-Retarget"] = "#registro-tarjeta"
        respuesta["HX-Reswap"] = "outerHTML"
        respuesta["HX-Reselect"] = "#registro-tarjeta"
        return respuesta

    return render(
        request,
        "usuarios/partials/_modal_confirmar_registro.html",
        {
            "datos": {
                campo: valor
                for campo, valor in form.cleaned_data.items()
                if campo not in ("contrasena_usuario", "confirmacion_contrasena")
            }
        },
    )


@require_POST
def aplicar_registro(request):
    """
    Botón Aceptar de la ventana: vuelve a controlar los datos (pudieron cambiar
    desde la confirmación, por ejemplo si otra persona se registró con el mismo
    DNI), guarda el registro sin confirmar y le envía en el momento al
    solicitante el correo con el enlace para confirmar su correo. Las dos cosas
    van juntas: si el correo no sale, no queda nada guardado. Si sale, lleva al
    inicio de sesión con el mensaje de que revise su correo. Todavía no se da de
    alta la cuenta ni se avisa al gerente: eso pasa al abrir el enlace.

    Si los datos ya no son válidos, o el correo no sale, cierra la ventana y
    vuelve a mostrar el formulario con los errores, como Registrar.
    """
    if request.user.is_authenticated:
        return redirect(primera_pantalla(request.user))

    form = RegistroForm(request.POST)
    if form.is_valid():
        datos = form.cleaned_data
        # El registro y su log se guardan antes del correo: si lo que falla es
        # el correo, el aviso es el de siempre.
        guardado = False
        try:
            with transaction.atomic():
                registro = Registro.registrar(
                    datos["nombre_usuario"],
                    datos["apellido_usuario"],
                    datos["dni_usuario"],
                    datos["correo_usuario"],
                    datos["telefono_usuario"],
                    datos["direccion_usuario"],
                    datos["contrasena_usuario"],
                )
                registrar_log("Solicitud de registro", None, None, del_registro(registro))
                guardado = True
                enlace = settings.URL_DEL_SISTEMA + reverse(
                    "usuarios:confirmar_correo", args=[registro.codigo()]
                )
                send_mail(
                    "Confirmá tu correo en Gama",
                    f"Hola {registro.nombre_registro}:\n\n"
                    "Para completar tu registro en Gama, confirmá tu correo con este enlace:\n"
                    f"{enlace}\n\n"
                    "El enlace vence en 1 hora. Si no te registraste, ignorá este correo.\n\n"
                    "-Gama",
                    None,
                    [registro.correo_registro],
                )
        except ValidationError:
            # Otro registro con el mismo DNI o correo se guardó justo antes: al
            # volver a controlar, el formulario informa cuál.
            form = RegistroForm(request.POST)
            form.is_valid()
        except Exception:
            # El registro se deshizo con la transacción.
            if guardado:
                form.add_error(
                    None, "No se pudo enviar el correo de confirmación. Intente nuevamente."
                )
            else:
                fallas.exception("No se pudo registrar la solicitud de registro.")
                form.add_error(
                    None,
                    "Hubo un problema y su solicitud de registro no pudo procesarse. "
                    "Intente nuevamente.",
                )
        else:
            messages.success(
                request,
                f"Le enviamos un correo a {registro.correo_registro}. Diríjase a su correo y "
                "siga las instrucciones para completar el registro.",
            )
            return HttpResponseClientRedirect(reverse("usuarios:login"))

    respuesta = render(request, PLANTILLA_REGISTRO, {"form": form, "errores": True})
    respuesta["HX-Retarget"] = "#registro-tarjeta"
    respuesta["HX-Reswap"] = "outerHTML"
    respuesta["HX-Reselect"] = "#registro-tarjeta"
    return respuesta


@require_GET
def confirmar_correo(request, codigo):
    """
    La página que abre el enlace del correo de confirmación. No pide sesión: al
    solicitante lo identifica el código, y funciona igual si en el navegador
    hay una sesión iniciada. Si el enlace vale, da de alta la cuenta pendiente,
    avisa al gerente con una notificación y, aparte, con un correo, y muestra
    que el correo quedó confirmado. Si no vale, solo muestra el aviso.
    """
    try:
        usuario = Registro.confirmar(codigo)
    except ValidationError as error:
        return render(request, "usuarios/confirmacion_correo.html", {"mensaje": error.messages[0]})
    except Exception:
        # No quedó nada: el registro sigue sin confirmar.
        fallas.exception("No se pudo confirmar el correo de un registro.")
        return render(
            request,
            "usuarios/confirmacion_correo.html",
            {"mensaje": "No se pudo confirmar el correo. Intente nuevamente."},
        )
    operacion_realizada.send_robust(
        sender=None,
        usuario=None,
        operacion="Solicitud de registro",
        detalle=f"{usuario} ({usuario.correo_usuario}) solicitó registrarse.",
        exito=True,
        error=None,
        solo_gerente=True,
    )
    # El correo al gerente sale aparte, cuando la cuenta ya quedó guardada: el
    # solicitante no espera a que se envíe.
    transaction.on_commit(lambda: avisar_registro.delay(usuario.pk), robust=True)
    return render(
        request,
        "usuarios/confirmacion_correo.html",
        {
            "mensaje": "Su correo fue confirmado.",
            "despues": "Su cuenta quedó pendiente de confirmación del gerente. Le avisaremos "
            "por correo cuando la apruebe.",
        },
    )
