"""
Vistas del registro de una cuenta — Gestión Gama.

La pantalla del registro, el botón Registrar (controla los datos y abre la
ventana de confirmación) y el botón Aceptar de la ventana (registra la cuenta y
avisa al gerente). Los controles de los datos están en RegistroForm.
"""

from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django_htmx.http import HttpResponseClientRedirect

from apps.comun.operaciones import operacion_realizada

from ..forms import RegistroForm
from ..models import Usuario
from ..servicios import primera_pantalla
from ..tasks import avisar_registro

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
    revisarlos y una copia oculta de ellos, que envía Aceptar. Si no, vuelve a
    mostrar el formulario con cada error debajo de su campo.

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
        {"datos": form.cleaned_data},
    )


@require_POST
def aplicar_registro(request):
    """
    Botón Aceptar de la ventana: vuelve a controlar los datos (pudieron cambiar
    desde la confirmación, por ejemplo si otra persona se registró con el mismo
    DNI) y registra la cuenta pendiente. Avisa al gerente con una notificación
    y, aparte, con un correo, y lleva al solicitante al inicio de sesión.

    Si los datos ya no son válidos, cierra la ventana y vuelve a mostrar el
    formulario con los errores, como Registrar.
    """
    if request.user.is_authenticated:
        return redirect(primera_pantalla(request.user))

    form = RegistroForm(request.POST)
    if form.is_valid():
        datos = form.cleaned_data
        try:
            usuario = Usuario.registrar(
                datos["nombre_usuario"],
                datos["apellido_usuario"],
                datos["dni_usuario"],
                datos["correo_usuario"],
                datos["telefono_usuario"],
                datos["direccion_usuario"],
                datos["contrasena_usuario"],
            )
        except ValidationError:
            # Otro registro con el mismo DNI o correo se guardó justo antes: al
            # volver a controlar, el formulario informa cuál.
            form = RegistroForm(request.POST)
            form.is_valid()
        else:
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

    respuesta = render(request, PLANTILLA_REGISTRO, {"form": form, "errores": True})
    respuesta["HX-Retarget"] = "#registro-tarjeta"
    respuesta["HX-Reswap"] = "outerHTML"
    respuesta["HX-Reselect"] = "#registro-tarjeta"
    return respuesta
