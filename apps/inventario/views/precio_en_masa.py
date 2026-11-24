"""
La modificación del precio de compra en masa — Gestión Gama.

Desde la pantalla de inventario, quien tiene el permiso aumenta o disminuye en
un porcentaje el precio de compra de los productos que cumplen los filtros
elegidos. Una dirección por paso: mostrar la ventana, pedir la confirmación
(con la contraseña), volver a la ventana con lo cargado y aplicar.
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.comun.operaciones import ejecutar_operacion
from apps.usuarios.servicios import tiene_permiso

from ..auditoria import despues_del_precio_en_masa, fotos_del_precio_en_masa
from ..forms import ConfirmacionContrasenaForm, PrecioEnMasaForm, datos_ocultos
from ..models import ProductoEmpaquetado

PLANTILLA_PRECIO_EN_MASA = "inventario/partials/_modal_precio_en_masa.html"
PLANTILLA_CONFIRMAR = "inventario/partials/_modal_confirmar.html"


def validar_pedido_de_precio_en_masa(request):
    """
    Controla que el usuario tenga el permiso de modificar el precio en masa.

    Devuelve None si lo tiene, o la respuesta que informa que no tiene acceso
    (la ventana con el aviso).
    """
    if tiene_permiso(request.user, "inventario.modificar_precio_en_masa"):
        return None
    aviso = "No tiene acceso para modificar el precio de compra en masa."
    return render(request, PLANTILLA_PRECIO_EN_MASA, {"aviso": aviso})


def confirmacion_de_precio_en_masa(request, form, form_contrasena):
    """
    La confirmación: cuántos productos alcanza el cambio (y cuántos
    fraccionados, si los hay), con la contraseña del usuario. Lo cargado en la
    ventana viaja en campos ocultos hasta "Confirmar" o "Cancelar".
    """
    datos = form.cleaned_data
    cantidad = form.productos().count()
    fraccionados = form.fraccionados().count()
    alcance = f"{cantidad} productos" + (
        f" (y sus {fraccionados} fraccionados)" if fraccionados else ""
    )
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": (
                f"¿Está seguro? Se va a {datos['ajuste']} un {datos['porcentaje']} % el precio "
                f"de compra de {alcance}."
            ),
            "detalle": "Para confirmar, ingrese su contraseña.",
            "datos": datos_ocultos(form),
            "url_aplicar": reverse("inventario:aplicar_precio_en_masa"),
            "url_volver": reverse("inventario:volver_precio_en_masa"),
            # No es una contraseña: indica que la ventana la pide (falso positivo de bandit).
            "pedir_password": True,  # nosec B105
            "mensaje_carga": "Modificando precios",
            "form": form_contrasena,
        },
    )


@login_required
def mostrar_precio_en_masa(request):
    """
    Muestra la ventana: "Aumentar" elegido, el porcentaje vacío y los filtros
    en "---". Al elegir una categoría o una subcategoría, la ventana se vuelve
    a pedir con lo cargado, para ofrecer las subcategorías de la elegida.
    """
    aviso = validar_pedido_de_precio_en_masa(request)
    if aviso:
        return aviso
    form = PrecioEnMasaForm(initial=request.GET.dict())
    return render(request, PLANTILLA_PRECIO_EN_MASA, {"form": form})


@login_required
@require_POST
def confirmar_precio_en_masa(request):
    """
    Botón "Aceptar": valida el porcentaje y los filtros y, si algún producto
    los cumple, pide la confirmación con la contraseña. Todavía no modifica
    nada.
    """
    aviso = validar_pedido_de_precio_en_masa(request)
    if aviso:
        return aviso
    form = PrecioEnMasaForm(request.POST)
    if not form.is_valid():
        return render(request, PLANTILLA_PRECIO_EN_MASA, {"form": form})
    return confirmacion_de_precio_en_masa(
        request, form, ConfirmacionContrasenaForm(usuario=request.user)
    )


@login_required
@require_POST
def volver_precio_en_masa(request):
    """
    Botón "Cancelar" de la confirmación: vuelve a la ventana con todo lo
    cargado. Lo cargado viajó oculto y pudo cambiar: la ventana lo muestra con
    sus errores, si los tiene. La contraseña no se usa.
    """
    aviso = validar_pedido_de_precio_en_masa(request)
    if aviso:
        return aviso
    return render(request, PLANTILLA_PRECIO_EN_MASA, {"form": PrecioEnMasaForm(request.POST)})


@login_required
@require_POST
def aplicar_precio_en_masa(request):
    """
    Botón "Confirmar": verifica la contraseña del usuario de la sesión,
    modifica los precios de compra de los productos alcanzados (el modelo
    recalcula los de venta y registra el historial), registra el log y anuncia
    la operación. Después recarga la pantalla, que muestra el mensaje arriba de
    la lista.

    Si lo cargado no es válido, o algún precio superaría el máximo, vuelve a la
    ventana con el error; si la contraseña es incorrecta, la vuelve a pedir.
    Ante una falla inesperada, recarga con el aviso de que no se pudo.
    """
    aviso = validar_pedido_de_precio_en_masa(request)
    if aviso:
        return aviso

    form = PrecioEnMasaForm(request.POST)
    if not form.is_valid():
        return render(request, PLANTILLA_PRECIO_EN_MASA, {"form": form})

    form_contrasena = ConfirmacionContrasenaForm(request.POST, usuario=request.user)
    if not form_contrasena.is_valid():
        return confirmacion_de_precio_en_masa(request, form, form_contrasena)

    ajuste, porcentaje = form.cleaned_data["ajuste"], form.cleaned_data["porcentaje"]
    productos = form.productos()
    cantidad = productos.count()
    cambio = "Aumento" if ajuste == "aumentar" else "Disminución"
    fotos = {}
    try:
        ejecutar_operacion(
            request.user,
            "Modificación de precio en masa",
            f"{cambio.lower()} del {porcentaje} % en el precio de compra de {cantidad} productos",
            ProductoEmpaquetado.modificar_precio_en_masa,
            productos,
            form.factor(),
            antes=lambda: fotos_del_precio_en_masa(fotos, productos),
            despues=lambda _: despues_del_precio_en_masa(fotos, cambio, porcentaje),
            detalle_falla=(
                f"Se intentó {ajuste} un {porcentaje} % el precio de compra de {cantidad} "
                "productos. Los precios no cambiaron."
            ),
        )
    except ValidationError as error:
        # Algún precio superaría el máximo: error general que nombra el producto.
        for mensaje in error.messages:
            form.add_error(None, mensaje)
        return render(request, PLANTILLA_PRECIO_EN_MASA, {"form": form})
    except Exception:
        messages.error(request, "No se pudo modificar el precio de compra. Intente nuevamente.")
    else:
        messages.success(request, f"Precio de compra de {cantidad} productos modificado con éxito.")

    # Recarga la pantalla del inventario (con sus filtros), que muestra el mensaje.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta
