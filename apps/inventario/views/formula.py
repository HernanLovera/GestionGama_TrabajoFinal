from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.comun.operaciones import ejecutar_operacion
from apps.usuarios.servicios import tiene_permiso

from ..auditoria import de_la_formula, productos_recalculados
from ..forms import ConfirmacionContrasenaForm, FormulaForm
from ..models import FormulaCalculo

PLANTILLA_FORMULA = "inventario/partials/_modal_formula.html"
PLANTILLA_CONFIRMAR = "inventario/partials/_modal_confirmar.html"


def validar_pedido_de_formula(request):
    """
    Controla que el usuario tenga el permiso de modificar la fórmula de cálculo.

    Devuelve None si lo tiene, o la respuesta que informa que no tiene acceso
    (el modal de la fórmula con el aviso).
    """
    if tiene_permiso(request.user, "inventario.modificar_formula"):
        return None
    aviso = "No tiene acceso para modificar la fórmula de cálculo."
    return render(request, PLANTILLA_FORMULA, {"aviso": aviso})


def pedir_contrasena(request, iva, ganancia, form):
    """
    Confirmación de la fórmula nueva: muestra su expresión, avisa que se van a
    modificar los precios de todos los productos y pide la contraseña. Los
    parámetros viajan como campos ocultos hasta "Confirmar" o "Cancelar".
    """
    nueva = FormulaCalculo(iva=iva, ganancia=ganancia)  # sin guardar: solo para mostrarla
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": (
                "Al modificar la fórmula de cálculo se modificarán los precios de todos los "
                "productos cargados en el sistema. Para confirmar, ingrese su contraseña."
            ),
            "detalle": f"Nueva fórmula: {nueva.expresion}",
            "datos": [("iva", iva), ("ganancia", ganancia)],
            "url_aplicar": reverse("inventario:aplicar_formula"),
            "url_volver": reverse("inventario:volver_formula"),
            # No es una contraseña: indica que el modal la pide (falso positivo de bandit).
            "pedir_password": True,  # nosec B105
            "mensaje_carga": "Recalculando precios",
            "form": form,
        },
    )


@login_required
def modificar_formula(request):
    """Muestra el formulario de la fórmula, con los parámetros vigentes y su expresión."""
    aviso = validar_pedido_de_formula(request)
    if aviso:
        return aviso
    formula = FormulaCalculo.obtener_formula()
    return render(
        request, PLANTILLA_FORMULA, {"formula": formula, "form": FormulaForm(formula=formula)}
    )


@login_required
@require_POST
def confirmar_formula(request):
    """
    Botón "Guardar": valida los parámetros y, si están bien, pide la contraseña
    para confirmar. Todavía no modifica nada.
    """
    aviso = validar_pedido_de_formula(request)
    if aviso:
        return aviso

    formula = FormulaCalculo.obtener_formula()
    form = FormulaForm(request.POST, formula=formula)
    if not form.is_valid():
        return render(request, PLANTILLA_FORMULA, {"formula": formula, "form": form})

    return pedir_contrasena(
        request,
        form.cleaned_data["iva"],
        form.cleaned_data["ganancia"],
        ConfirmacionContrasenaForm(usuario=request.user),
    )


@login_required
@require_POST
def volver_formula(request):
    """
    Botón "Cancelar" de la confirmación: vuelve al formulario con los parámetros
    que el usuario había cargado. Los parámetros se vuelven a validar, porque
    viajaron ocultos y pudieron cambiar: si son válidos, el formulario los
    muestra validados; si no, con el error. La contraseña no se usa.
    """
    aviso = validar_pedido_de_formula(request)
    if aviso:
        return aviso
    formula = FormulaCalculo.obtener_formula()
    form = FormulaForm(request.POST, formula=formula)
    if form.is_valid():
        form = FormulaForm(formula=formula, initial=form.cleaned_data)
    return render(request, PLANTILLA_FORMULA, {"formula": formula, "form": form})


@login_required
@require_POST
def aplicar_formula(request):
    """
    Botón "Confirmar": verifica la contraseña del usuario de la sesión, registra
    la fórmula nueva (el modelo recalcula los precios de venta) y anuncia la
    operación. Después recarga la pantalla, que muestra el mensaje arriba de la
    lista.

    Si los parámetros no son válidos, o algún precio de venta superaría el
    máximo, vuelve al formulario con el error; si la contraseña es incorrecta,
    la vuelve a pedir. Ante una falla inesperada, recarga con el aviso de que
    no se pudo.
    """
    aviso = validar_pedido_de_formula(request)
    if aviso:
        return aviso

    formula = FormulaCalculo.obtener_formula()
    form = FormulaForm(request.POST, formula=formula)
    if not form.is_valid():
        return render(request, PLANTILLA_FORMULA, {"formula": formula, "form": form})
    iva, ganancia = form.cleaned_data["iva"], form.cleaned_data["ganancia"]

    form_contrasena = ConfirmacionContrasenaForm(request.POST, usuario=request.user)
    if not form_contrasena.is_valid():
        return pedir_contrasena(request, iva, ganancia, form_contrasena)

    try:
        ejecutar_operacion(
            request.user,
            "Modificación de fórmula de cálculo",
            f"IVA {iva} %, ganancia {ganancia} %. "
            "Se actualizaron los precios de todos los productos según la nueva fórmula.",
            formula.modificar,
            iva,
            ganancia,
            antes=lambda: de_la_formula(formula),
            despues=lambda _: {
                **de_la_formula(formula),
                "productos recalculados": productos_recalculados(),
            },
            detalle_falla=(
                f"Se intentó aplicar IVA {iva} %, ganancia {ganancia} %. "
                "La fórmula y los precios no cambiaron."
            ),
        )
    except ValidationError as error:
        # Algún precio de venta superaría el máximo: error general que nombra el producto.
        for mensaje in error.messages:
            form.add_error(None, mensaje)
        return render(request, PLANTILLA_FORMULA, {"formula": formula, "form": form})
    except Exception:
        messages.error(request, "No se pudo modificar la fórmula de cálculo. Intente nuevamente.")
    else:
        messages.success(request, "Fórmula de cálculo modificada con éxito.")

    # Recarga la pantalla del inventario (con sus filtros), que muestra el mensaje.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta
