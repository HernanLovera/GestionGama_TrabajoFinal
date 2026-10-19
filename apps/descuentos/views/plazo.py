from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.inventario.models import Producto

from ..forms import DescuentoPlazoEditarForm, DescuentoPlazoForm, buscar_productos
from ..models import DescuentoPlazo
from .comunes import _redirigir_al_listado, _volver_al_listado

PLANTILLA_PRODUCTOS_PLAZO = "descuentos/partials/_modal_productos_plazo.html"
PLANTILLA_ALTA_PLAZO = "descuentos/partials/_modal_agregar_plazo.html"
PLANTILLA_CONFIRMAR_ACCION = "descuentos/partials/_modal_confirmar_accion.html"
PLANTILLA_SUGERENCIAS_PLZ = "descuentos/partials/_sugerencias_productos.html"
PLANTILLA_EDITAR_PLAZO = "descuentos/partials/_modal_editar_plazo.html"


def _productos_elegidos(identificadores):
    """
    Recupera los datos de los productos que ya se agregaron a la lista.

    Sirve para volver a dibujar la tabla del formulario cuando este se
    reconstruye: al fallar una validación, o al volver desde la
    confirmación, la selección tiene que seguir ahí.

    Los identificadores son claves primarias. Con Producto como tabla
    real ya no hace falta el compuesto "tipo-pk" que antes distinguía de
    qué modelo venía cada uno.

    Se resuelve con una sola consulta y después se reordena en Python:
    pedir los productos uno por uno costaría una consulta por cada
    elemento de la lista.
    """
    if not identificadores:
        return []

    claves = [c.strip() for c in identificadores.split(",") if c.strip().isdigit()]

    if not claves:
        return []

    encontrados = {str(p.pk): p for p in Producto.objects.filter(pk__in=claves, activo=True)}

    # Se respeta el orden en que el usuario los agregó, no el de la consulta.
    return [
        {
            "identificador": clave,
            "nombre": encontrados[clave].nombre,
            "codigo": encontrados[clave].codigo,
        }
        for clave in claves
        if clave in encontrados
    ]


def _contexto_plazo(form):
    """
    Arma el contexto del modal de alta de plazo.

    Se saca a su propia función porque los tres pasos del flujo pueden
    necesitar devolver este mismo formulario: el primero para mostrarlo, y
    los otros dos si la validación falla.
    """
    # Los productos se leen del valor crudo del campo y no de cleaned_data:
    # cuando el formulario trae errores, cleaned_data puede no incluirlo, y la
    # lista igual debe seguir visible.
    identificadores = form.data.get("productos_afectados", "") if form.is_bound else ""

    return {
        "form": form,
        "elegidos": _productos_elegidos(identificadores),
    }


def _obtener_plazo(pk):
    """Busca un descuento por plazo por su clave primaria."""
    return get_object_or_404(DescuentoPlazo, pk=pk)


@login_required
def productos_plazo(request, pk):
    """
    Muestra los productos alcanzados por un descuento por plazo.

    Es de solo lectura: nada de lo que aparece acá se edita. Para
    modificar el descuento o su lista de productos hay que usar el botón
    de edición de la fila, que es donde el usuario espera encontrar esa
    acción.
    """
    descuento = get_object_or_404(
        DescuentoPlazo.objects.prefetch_related("productos_afectados"), pk=pk
    )

    # El precio rebajado se calcula acá y no en el template porque los templates
    # de Django no pueden llamar métodos con argumentos.
    productos = [
        {
            "nombre": producto.nombre,
            "codigo": producto.codigo,
            "precio_venta": producto.precio_venta,
            "precio_rebajado": descuento.precio_rebajado(producto),
        }
        for producto in descuento.productos_afectados.all()
    ]

    return render(
        request,
        PLANTILLA_PRODUCTOS_PLAZO,
        {"descuento": descuento, "productos": productos},
    )


@login_required
def agregar_plazo(request):
    """Muestra el formulario vacío de alta por plazo."""
    return render(request, PLANTILLA_ALTA_PLAZO, _contexto_plazo(DescuentoPlazoForm()))


@login_required
@require_POST
def confirmar_plazo(request):
    """
    Valida los datos y pide confirmación antes de crear el plazo.

    Si la validación falla, se vuelve a mostrar el formulario con los
    errores, conservando tanto los campos como los productos ya
    agregados.
    """
    form = DescuentoPlazoForm(request.POST)

    if not form.is_valid():
        return render(request, PLANTILLA_ALTA_PLAZO, _contexto_plazo(form))

    datos = {campo: request.POST.get(campo, "") for campo in form.fields}
    elegidos = _productos_elegidos(datos["productos_afectados"])

    # clean_fecha_inicio y clean_fecha_fin ya devolvieron cada fecha como una
    # tupla (día, mes): no hace falta volver a parsear el texto acá.
    dia_i, mes_i = form.cleaned_data["fecha_inicio"]
    dia_f, mes_f = form.cleaned_data["fecha_fin"]

    detalle = (
        f"El descuento del {form.cleaned_data['porcentaje_desc']}% regirá "
        f"del {dia_i:02d}/{mes_i:02d} al {dia_f:02d}/{mes_f:02d} "
        f"de cada año, sobre {len(elegidos)} "
        f"producto{'s' if len(elegidos) != 1 else ''}."
    )

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": "¿Está seguro de que desea crear este plazo de descuento?",
            "detalle": detalle,
            "datos": datos.items(),
            "url_aplicar": reverse("descuentos:aplicar_plazo"),
            "url_volver": reverse("descuentos:volver_plazo"),
        },
    )


@login_required
@require_POST
def volver_plazo(request):
    """
    Vuelve al formulario de alta sin perder lo que el usuario había
    cargado.

    Es lo que dispara el botón Cancelar de la confirmación. Volver
    directamente al listado obligaría a rearmar la lista de productos
    entera solo para corregir, por ejemplo, una fecha mal escrita.
    """
    return render(request, PLANTILLA_ALTA_PLAZO, _contexto_plazo(DescuentoPlazoForm(request.POST)))


@login_required
@require_POST
def aplicar_plazo(request):
    """
    Da de alta el plazo de descuento.

    Se revalidan los datos porque llegan como campos ocultos del paso
    anterior, y nada impide que alguien los altere antes de enviarlos. Esa
    revalidación detecta además si alguno de los productos elegidos fue
    dado de baja mientras tanto.
    """
    form = DescuentoPlazoForm(request.POST)

    if not form.is_valid():
        return render(request, PLANTILLA_ALTA_PLAZO, _contexto_plazo(form))

    descuento = form.save()

    messages.success(
        request,
        f"Se creó el plazo {descuento.nombre} sobre " f"{descuento.cantidad_productos} productos.",
    )
    return _redirigir_al_listado("plazo")


@login_required
def buscar_producto_plazo(request):
    """
    Busca productos para llenar el selector múltiple del alta por plazo.
    """
    termino = request.GET.get("busqueda", "").strip()

    return render(
        request,
        PLANTILLA_SUGERENCIAS_PLZ,
        {"productos": buscar_productos(termino), "termino": termino},
    )


@login_required
def editar_plazo(request, pk):
    """Muestra el formulario de edición con los valores actuales del plazo."""
    descuento = _obtener_plazo(pk)

    return render(
        request,
        PLANTILLA_EDITAR_PLAZO,
        {"descuento": descuento, "form": DescuentoPlazoEditarForm(instance=descuento)},
    )


@login_required
@require_POST
def confirmar_editar_plazo(request, pk):
    """
    Valida los datos editados y pide confirmación.
    """
    descuento = _obtener_plazo(pk)
    form = DescuentoPlazoEditarForm(request.POST, instance=descuento)

    if not form.is_valid():
        return render(
            request,
            PLANTILLA_EDITAR_PLAZO,
            {"descuento": descuento, "form": form},
        )

    datos = {campo: request.POST.get(campo, "") for campo in form.fields}

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": "¿Está seguro que desea modificar este plazo de descuento?",
            "detalle": (
                f"El nombre del descuento será {form.cleaned_data['nombre']}, "
                f"y el porcentaje del descuento será {form.cleaned_data['porcentaje_desc']}%."
            ),
            "datos": datos.items(),
            "url_aplicar": reverse("descuentos:aplicar_editar_plazo", args=[pk]),
            "url_volver": reverse("descuentos:volver_editar_plazo", args=[pk]),
        },
    )


@login_required
@require_POST
def volver_editar_plazo(request, pk):
    """
    Vuelve al formulario de edición sin perder lo que el usuario había
    cargado.

    Es lo que dispara el botón Cancelar de la confirmación.
    """
    descuento = _obtener_plazo(pk)

    form = DescuentoPlazoEditarForm(request.POST, instance=descuento)

    return render(
        request,
        PLANTILLA_EDITAR_PLAZO,
        {"descuento": descuento, "form": form},
    )


@login_required
@require_POST
def aplicar_editar_plazo(request, pk):
    """
    Guarda los cambios del plazo.

    Se revalidan los datos porque llegan como campos ocultos del paso
    anterior, y nada impide que alguien los altere antes de enviarlos.
    """
    descuento = _obtener_plazo(pk)
    form = DescuentoPlazoEditarForm(request.POST, instance=descuento)

    if not form.is_valid():
        return render(
            request,
            PLANTILLA_EDITAR_PLAZO,
            {"descuento": descuento, "form": form},
        )

    form.save()

    messages.success(request, f"Se actualizó el plazo {descuento.nombre}.")
    return _volver_al_listado(request)


@login_required
def eliminar_plazo(request, pk):
    """
    Pide confirmación antes de eliminar un plazo de descuento.

    No hay paso de formulario: no hay nada que completar, solo que
    confirmar. El detalle avisa a cuántos productos deja de aplicárseles
    el descuento, que es el efecto menos evidente de la operación.
    """
    descuento = _obtener_plazo(pk)
    cantidad = descuento.cantidad_productos

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": "¿Está seguro que desea eliminar este plazo de descuento?",
            "detalle": (
                f"{descuento.nombre} dejará de aplicarse a {cantidad} "
                f"producto{'s' if cantidad != 1 else ''}. "
                f"Esta acción no se puede deshacer."
            ),
            "datos": {}.items(),
            "url_aplicar": reverse("descuentos:aplicar_eliminar_plazo", args=[pk]),
        },
    )


@login_required
@require_POST
def aplicar_eliminar_plazo(request, pk):
    """Elimina el plazo de descuento de forma definitiva."""
    descuento = _obtener_plazo(pk)
    nombre = descuento.nombre

    descuento.delete()

    messages.success(request, f"Se eliminó el plazo {nombre}.")
    return _volver_al_listado(request)


@login_required
@require_POST
def cambiar_estado_plazo(request, pk, activar):
    """
    Activa o desactiva un plazo de descuento.

    Una sola vista atiende las dos acciones: en el fondo son la misma
    operación, y solo cambia el valor booleano que se asigna según lo que
    indique la URL. Separarlas en dos vistas duplicaría la búsqueda del
    registro y el manejo de la respuesta.

    Un plazo desactivado deja de aplicar su descuento aunque la fecha caiga
    dentro del rango. Eso se nota en dos lugares: el indicador de la
    columna de duración pasa a gris y deja de pulsar, y al registrar una
    venta el descuento ya no se tiene en cuenta.
    """
    descuento = _obtener_plazo(pk)

    # Se guarda solo esta columna: el resto del registro no cambia, y limitar
    # la escritura evita pisar una edición hecha en paralelo.
    descuento.estado_descuento = activar
    descuento.save(update_fields=["estado_descuento"])

    accion = "activó" if activar else "desactivó"
    messages.success(request, f"Se {accion} el plazo {descuento.nombre}.")

    return _volver_al_listado(request)
