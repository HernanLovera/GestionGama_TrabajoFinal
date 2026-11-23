"""
Vistas de Mi cuenta — Gestión Gama.

Cada usuario consulta su propia cuenta y modifica sus propios datos: el
nombre, el apellido, el teléfono y la dirección. La cuenta es siempre la de la
sesión iniciada: las direcciones no llevan el id de ningún usuario, así que
nadie puede abrir ni modificar la cuenta de otro.
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from apps.comun.operaciones import ejecutar_operacion

from ..auditoria import del_usuario
from ..forms import DatosPropiosForm

PLANTILLA_MI_CUENTA = "usuarios/partials/_modal_mi_cuenta.html"
PLANTILLA_EDITAR_MI_CUENTA = "usuarios/partials/_modal_editar_mi_cuenta.html"
PLANTILLA_CONFIRMAR = "inventario/partials/_modal_confirmar.html"
PLANTILLA_AVISO = "partials/_modal_aviso.html"


@login_required
@require_GET
def mi_cuenta(request):
    """
    El clic sobre el nombre del usuario en el menú: la ventana con toda la
    información de su cuenta (sin la contraseña) y sus roles. También es
    adonde vuelve el Cancelar del formulario.
    """
    usuario = request.user
    return render(
        request,
        PLANTILLA_MI_CUENTA,
        {
            "usuario": usuario,
            "dni_con_puntos": f"{int(usuario.dni_usuario):,}".replace(",", "."),
            "roles": usuario.roles.all(),
        },
    )


@login_required
@require_GET
def editar_mi_cuenta(request):
    """Botón "Modificar datos": el formulario, completo con los datos actuales."""
    return render(
        request, PLANTILLA_EDITAR_MI_CUENTA, {"form": DatosPropiosForm(instance=request.user)}
    )


@login_required
@require_POST
def confirmar_mi_cuenta(request):
    """
    Botón "Confirmar": controla los datos y, si están bien, pregunta si está
    seguro de modificarlos, con la lista de los datos nuevos. Todavía no
    modifica nada. Con algún error, vuelve el formulario con cada error debajo
    de su dato.
    """
    form = DatosPropiosForm(request.POST)
    if not form.is_valid():
        return render(request, PLANTILLA_EDITAR_MI_CUENTA, {"form": form})
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": "¿Está seguro de que quiere modificar sus datos?",
            "lista": [
                f"{form.fields[campo].label}: {form.cleaned_data[campo]}" for campo in form.fields
            ],
            "url_aplicar": reverse("usuarios:aplicar_mi_cuenta"),
            "url_volver": reverse("usuarios:volver_mi_cuenta"),
            # Los datos validados viajan como campos ocultos hasta la confirmación.
            "datos": [(campo, form.cleaned_data[campo]) for campo in form.fields],
        },
    )


@login_required
@require_POST
def volver_mi_cuenta(request):
    """
    Botón "Cancelar" de la confirmación: vuelve al formulario con los datos
    escritos. Se vuelven a controlar, porque viajaron ocultos y pudieron
    cambiar.
    """
    form = DatosPropiosForm(request.POST)
    if form.is_valid():
        form = DatosPropiosForm(initial=form.cleaned_data)
    return render(request, PLANTILLA_EDITAR_MI_CUENTA, {"form": form})


@login_required
@require_POST
def aplicar_mi_cuenta(request):
    """
    Botón "Aceptar" de la confirmación: modifica los datos de la cuenta y
    anuncia la operación, con el nombre nuevo. Después recarga la pantalla en
    la que está el usuario, que muestra el mensaje. No envía ningún correo.

    Si los datos ya no son válidos, vuelve el formulario con los errores. Si
    mientras tanto la cuenta dejó de estar activa, el modelo lo rechaza y la
    ventana de aviso lo informa.
    """
    form = DatosPropiosForm(request.POST)
    if not form.is_valid():
        return render(request, PLANTILLA_EDITAR_MI_CUENTA, {"form": form})

    datos = form.cleaned_data
    nombre = f"{datos['nombre_usuario']} {datos['apellido_usuario']}"
    try:
        ejecutar_operacion(
            request.user,
            "Modificación de usuario",
            nombre,
            request.user.modificar,
            datos["nombre_usuario"],
            datos["apellido_usuario"],
            datos["telefono_usuario"],
            datos["direccion_usuario"],
            antes=lambda: del_usuario(request.user),
            despues=lambda _: del_usuario(request.user),
        )
    except ValidationError as error:
        return render(request, PLANTILLA_AVISO, {"aviso": error.messages[0]})
    except Exception:
        messages.error(request, "No se pudieron modificar los datos de la cuenta.")
    else:
        messages.success(request, "Datos de la cuenta modificados con éxito.")

    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta
