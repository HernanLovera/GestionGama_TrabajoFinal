import json
from datetime import datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.inventario.models import Producto

from ..forms import (
    DescuentoExpiracionEditarForm,
    DescuentoExpiracionForm,
    LotesForm,
    buscar_productos_expirables,
)
from ..models import DescuentoExpiracion
from .comunes import _redirigir_al_listado, _volver_al_listado

PLANTILLA_ALTA_EXPIRACION = "descuentos/partials/_modal_agregar_expiracion.html"
PLANTILLA_CONFIRMAR_ACCION = "descuentos/partials/_modal_confirmar_accion.html"
PLANTILLA_SUGERENCIAS_EXP = "descuentos/partials/_sugerencias_expirables.html"
PLANTILLA_EDITAR_EXPIRACION = "descuentos/partials/_modal_editar_expiracion.html"
PLANTILLA_LOTES = "descuentos/partials/_modal_lotes.html"


def _producto_seleccionado(identificador):
    """
    Recupera los datos del producto elegido, para mostrarlo en el
    formulario.

    Lo usa el alta por expiración, donde el descuento recae sobre un único
    producto y no sobre una lista, como en el plazo.

    Devuelve None si el identificador está vacío o no resuelve a nada: el
    formulario simplemente no muestra ninguna selección, en vez de fallar.
    """
    if not identificador or not str(identificador).strip().isdigit():
        return None

    producto = Producto.objects.filter(pk=identificador, activo=True).first()

    if producto is None:
        return None

    return {
        "identificador": str(producto.pk),
        "nombre": producto.nombre,
        "codigo": producto.codigo,
        "precio_venta": producto.precio_venta,
        # El stock permite que el navegador impida cargar lotes por encima de lo
        # que hay. Es una comodidad: la verificación real la hace el formulario
        # del lado del servidor.
        "stock": int(producto.cantidad_stock),
    }


def _lotes_cargados(crudo):
    """
    Recupera los lotes que el usuario ya había agregado, para volver a
    dibujarlos en pantalla.

    Sirve para cuando el formulario se reconstruye: al fallar una
    validación, o al volver desde la confirmación, la lista tiene que
    seguir ahí.

    Los lotes mal formados se descartan en silencio, en vez de fallar: acá
    solo se está rearmando la vista, y el rechazo formal de esos datos ya
    lo hace el formulario.
    """
    if not crudo:
        return []

    try:
        datos = json.loads(crudo)
    except (json.JSONDecodeError, TypeError):
        return []

    if not isinstance(datos, list):
        return []

    lotes = []

    for entrada in datos:
        if not isinstance(entrada, dict):
            continue

        try:
            fecha = datetime.strptime(entrada.get("fecha", ""), "%Y-%m-%d").date()
            cantidad = int(entrada.get("cantidad", 0))
        except (ValueError, TypeError):
            continue

        lotes.append(
            {
                # El valor ISO se conserva para reconstruir el JSON desde el
                # navegador; el formateado es solo para mostrar.
                "fecha_iso": entrada["fecha"],
                "fecha_texto": f"{fecha:%d/%m/%Y}",
                "cantidad": cantidad,
            }
        )

    return lotes


def _contexto_expiracion(form):
    """
    Arma el contexto del modal de alta por expiración.

    Se saca a su propia función porque los tres pasos del flujo pueden
    necesitar devolver este mismo formulario: el primero para mostrarlo
    vacío, y los otros dos si la validación falla.

    Tanto el producto como los lotes se leen del valor crudo de sus campos
    y no de cleaned_data: cuando el formulario trae errores, cleaned_data
    puede no incluirlos, y sin embargo los dos tienen que seguir visibles
    en pantalla.
    """
    identificador = form.data.get("producto", "") if form.is_bound else ""
    lotes = form.data.get("lotes", "") if form.is_bound else ""

    return {
        "form": form,
        "seleccionado": _producto_seleccionado(identificador),
        "lotes": _lotes_cargados(lotes),
    }


def _obtener_expiracion(pk):
    """
    Busca un descuento por expiración por su clave primaria.

    select_related trae el producto asociado en la misma consulta, para
    no tener que ir a buscarlo aparte cada vez que se lo necesita.
    """
    return get_object_or_404(DescuentoExpiracion.objects.select_related("producto"), pk=pk)


def _contexto_lotes(descuento, form):
    """
    Arma el contexto del modal de gestión de lotes.

    Se saca a su propia función porque los tres pasos del flujo pueden
    necesitar devolver este mismo formulario: el primero para mostrarlo,
    y los otros dos si la validación falla.

    Los lotes se leen del valor del campo y no de las relaciones del
    modelo: si el usuario agregó o quitó alguno y la validación falló por
    otro motivo, la lista tiene que reflejar lo que él dejó en pantalla, y
    no lo que todavía sigue guardado en la base.
    """
    if form.is_bound:
        crudo = form.data.get("lotes", "")
    else:
        crudo = form.fields["lotes"].initial or ""

    producto = descuento.producto

    return {
        "descuento": descuento,
        "form": form,
        "lotes": _lotes_cargados(crudo),
        # El stock permite que el navegador impida cargar lotes por encima de
        # lo que hay. Es una comodidad: la verificación real la hace el
        # formulario del lado del servidor.
        "stock_producto": int(producto.cantidad_stock) if producto else 0,
    }


@login_required
def agregar_expiracion(request):
    """Muestra el formulario vacío de alta por expiración (paso 1)."""
    return render(
        request,
        PLANTILLA_ALTA_EXPIRACION,
        _contexto_expiracion(DescuentoExpiracionForm()),
    )


@login_required
def buscar_producto_expirable(request):
    """
    Busca productos que puedan asociarse a un descuento por expiración.

    Es una vista aparte de las otras búsquedas porque el conjunto de
    candidatos es distinto: solo productos que vencen y que todavía no
    tengan un descuento de este tipo. Compartirla con las otras búsquedas
    obligaría a pasar el filtro como parámetro, y un parámetro que llega
    por la URL puede alterarse.
    """
    termino = request.GET.get("busqueda", "").strip()

    return render(
        request,
        PLANTILLA_SUGERENCIAS_EXP,
        {"productos": buscar_productos_expirables(termino), "termino": termino},
    )


@login_required
@require_POST
def confirmar_expiracion(request):
    """
    Valida los datos y pide confirmación antes de crear el descuento
    (paso 2).

    El detalle avisa si el descuento va a quedar operativo: sin lotes
    cargados no tiene nada que aplicar, y conviene advertirlo antes de
    crearlo, y no después de esperar en vano a que se active.
    """
    form = DescuentoExpiracionForm(request.POST)

    if not form.is_valid():
        return render(request, PLANTILLA_ALTA_EXPIRACION, _contexto_expiracion(form))

    datos = {campo: request.POST.get(campo, "") for campo in form.fields}
    cantidad_lotes = len(form.lotes_validados)

    detalle = (
        f"El descuento del {form.cleaned_data['porcentaje_desc']}% se aplicará a "
        f"{form.instance.producto.nombre} cuando a un lote le falten "
        f"{form.cleaned_data['dias_anticipacion']} días o menos para vencer."
    )

    if cantidad_lotes == 0:
        detalle += (
            " Sin lotes cargados, el descuento figurará inactivo hasta que "
            "se le agregue al menos uno."
        )
    else:
        detalle += f" Se cargarán {cantidad_lotes} " f"lote{'s' if cantidad_lotes != 1 else ''}."

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": "¿Está seguro de que desea crear este descuento?",
            "detalle": detalle,
            "datos": datos.items(),
            "url_aplicar": reverse("descuentos:aplicar_expiracion"),
            "url_volver": reverse("descuentos:volver_expiracion"),
        },
    )


@login_required
@require_POST
def volver_expiracion(request):
    """
    Vuelve al formulario de alta sin perder lo que el usuario había
    cargado.

    Es lo que dispara el botón Cancelar de la confirmación. Volver al
    listado directamente obligaría a rearmar los lotes uno por uno solo
    para corregir, por ejemplo, un porcentaje mal escrito.
    """
    return render(
        request,
        PLANTILLA_ALTA_EXPIRACION,
        _contexto_expiracion(DescuentoExpiracionForm(request.POST)),
    )


@login_required
@require_POST
def aplicar_expiracion(request):
    """
    Da de alta el descuento junto con sus lotes (paso 3).

    Se revalidan los datos porque llegan como campos ocultos del paso
    anterior, y nada impide que alguien los altere antes de enviarlos. Esa
    revalidación detecta además si otro usuario creó, mientras tanto, un
    descuento sobre el mismo producto.
    """
    form = DescuentoExpiracionForm(request.POST)

    if not form.is_valid():
        return render(request, PLANTILLA_ALTA_EXPIRACION, _contexto_expiracion(form))

    descuento = form.save()

    messages.success(
        request,
        f"Se creó el descuento {descuento.nombre} sobre " f"{descuento.producto.nombre}.",
    )
    return _redirigir_al_listado("expiracion")


@login_required
def editar_expiracion(request, pk):
    """Muestra el formulario de edición con los valores actuales del descuento (paso 1)."""
    descuento = _obtener_expiracion(pk)

    return render(
        request,
        PLANTILLA_EDITAR_EXPIRACION,
        {
            "descuento": descuento,
            "form": DescuentoExpiracionEditarForm(instance=descuento),
        },
    )


@login_required
@require_POST
def confirmar_editar_expiracion(request, pk):
    """
    Valida los datos editados y pide confirmación (paso 2).

    El detalle resume lo que va a quedar vigente: el porcentaje, la
    ventana de anticipación y sobre qué producto. Verlos los tres juntos
    permite notar un dato mal cargado antes de que el descuento empiece a
    aplicarse.
    """
    descuento = _obtener_expiracion(pk)
    form = DescuentoExpiracionEditarForm(request.POST, instance=descuento)

    if not form.is_valid():
        return render(
            request,
            PLANTILLA_EDITAR_EXPIRACION,
            {"descuento": descuento, "form": form},
        )

    datos = {campo: request.POST.get(campo, "") for campo in form.fields}

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": "¿Está seguro que desea modificar este descuento?",
            "detalle": (
                f"El descuento del {form.cleaned_data['porcentaje_desc']}% se "
                f"aplicará a {descuento.producto.nombre} cuando a un lote le "
                f"falten {form.cleaned_data['dias_anticipacion']} días o menos "
                f"para vencer."
            ),
            "datos": datos.items(),
            "url_aplicar": reverse("descuentos:aplicar_editar_expiracion", args=[pk]),
            "url_volver": reverse("descuentos:volver_editar_expiracion", args=[pk]),
        },
    )


@login_required
@require_POST
def volver_editar_expiracion(request, pk):
    """
    Vuelve al formulario de edición sin perder lo que el usuario había
    cargado.

    Es lo que dispara el botón Cancelar de la confirmación.
    """
    descuento = _obtener_expiracion(pk)

    return render(
        request,
        PLANTILLA_EDITAR_EXPIRACION,
        {
            "descuento": descuento,
            "form": DescuentoExpiracionEditarForm(request.POST, instance=descuento),
        },
    )


@login_required
@require_POST
def aplicar_editar_expiracion(request, pk):
    """
    Guarda los cambios del descuento (paso 3).

    Se revalidan los datos porque llegan como campos ocultos del paso
    anterior, y nada impide que alguien los altere antes de enviarlos.

    Ni el producto ni los lotes se tocan acá: este formulario solo edita
    los campos simples del descuento.
    """
    descuento = _obtener_expiracion(pk)
    form = DescuentoExpiracionEditarForm(request.POST, instance=descuento)

    if not form.is_valid():
        return render(
            request,
            PLANTILLA_EDITAR_EXPIRACION,
            {"descuento": descuento, "form": form},
        )

    form.save()

    messages.success(request, f"Se actualizó el descuento {descuento.nombre}.")
    return _volver_al_listado(request)


@login_required
def eliminar_expiracion(request, pk):
    """
    Pide confirmación antes de eliminar un descuento por expiración.

    No hay paso de formulario: no hay nada que completar, solo que
    confirmar.

    El mensaje avisa cuántos lotes se van a perder, que es el efecto menos
    evidente de la operación: el descuento se ve en pantalla, pero los
    lotes que registran las fechas de vencimiento están un nivel más
    abajo, y no todos los recuerdan al momento de eliminar.
    """
    descuento = _obtener_expiracion(pk)
    cantidad = descuento.cantidad_lotes

    detalle = f"{descuento.nombre} dejará de aplicarse a " f"{descuento.producto.nombre}."

    if cantidad:
        detalle += (
            f" También se eliminarán sus {cantidad} "
            f"lote{'s' if cantidad != 1 else ''} con las fechas de vencimiento "
            f"registradas."
        )

    detalle += " Esta acción no se puede deshacer."

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": "¿Está seguro que desea eliminar este descuento?",
            "detalle": detalle,
            "datos": {}.items(),
            "url_aplicar": reverse("descuentos:aplicar_eliminar_expiracion", args=[pk]),
        },
    )


@login_required
@require_POST
def aplicar_eliminar_expiracion(request, pk):
    """
    Elimina el descuento y sus lotes de forma definitiva.

    Los lotes se borran solos, sin necesidad de hacerlo a mano: su clave
    foránea tiene on_delete=CASCADE, porque un lote no significa nada por
    fuera del descuento que lo agrupa.

    El producto en sí no se toca. Solo pierde su descuento por expiración,
    lo que lo deja disponible para recibir uno nuevo más adelante.
    """
    descuento = _obtener_expiracion(pk)
    nombre = descuento.nombre

    descuento.delete()

    messages.success(request, f"Se eliminó el descuento {nombre}.")
    return _volver_al_listado(request)


@login_required
def gestionar_lotes(request, pk):
    """
    Muestra la pantalla de gestión de lotes de un descuento (paso 1).

    Los lotes vencidos se eliminan justo antes de mostrarla: ya no
    representan mercadería vendible, y dejarlos a la vista invitaría a
    operar sobre algo que debería haberse retirado del estante hace rato.
    """
    descuento = _obtener_expiracion(pk)
    descuento.limpiar_lotes_vencidos()

    return render(
        request,
        PLANTILLA_LOTES,
        _contexto_lotes(descuento, LotesForm(descuento=descuento)),
    )


@login_required
@require_POST
def confirmar_lotes(request, pk):
    """
    Valida los lotes cargados y pide confirmación (paso 2).

    El detalle avisa el efecto que esto va a tener sobre el estado del
    descuento: quedarse sin lotes lo desactiva, y conviene advertirlo
    antes, y no descubrirlo recién al ver la fila cambiada en el listado.
    """
    descuento = _obtener_expiracion(pk)
    form = LotesForm(request.POST, descuento=descuento)

    if not form.is_valid():
        return render(request, PLANTILLA_LOTES, _contexto_lotes(descuento, form))

    cantidad = len(form.lotes_validados)
    unidades = sum(lote["cantidad"] for lote in form.lotes_validados)

    if cantidad == 0:
        detalle = (
            f"{descuento.nombre} quedará sin lotes y pasará a estado inactivo: "
            f"sin fechas de vencimiento no hay nada contra lo cual comparar."
        )
    else:
        detalle = (
            f"{descuento.nombre} quedará con {cantidad} "
            f"lote{'s' if cantidad != 1 else ''}, que suman {unidades} "
            f"unidades de {descuento.producto.nombre}."
        )

    datos = {"lotes": request.POST.get("lotes", "")}

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": "¿Está seguro que desea guardar estos lotes?",
            "detalle": detalle,
            "datos": datos.items(),
            "url_aplicar": reverse("descuentos:aplicar_lotes", args=[pk]),
            "url_volver": reverse("descuentos:volver_lotes", args=[pk]),
        },
    )


@login_required
@require_POST
def volver_lotes(request, pk):
    """
    Vuelve a la pantalla de lotes sin perder lo que ya estaba cargado.

    Es lo que dispara el botón Cancelar de la confirmación. Volver
    directamente al listado obligaría a rearmar los lotes uno por uno.
    """
    descuento = _obtener_expiracion(pk)

    return render(
        request,
        PLANTILLA_LOTES,
        _contexto_lotes(descuento, LotesForm(request.POST, descuento=descuento)),
    )


@login_required
@require_POST
def aplicar_lotes(request, pk):
    """
    Guarda los lotes del descuento (paso 3).

    Se revalidan porque llegan como campo oculto del paso anterior, y nada
    impide que alguien los altere antes de enviarlos. Esa revalidación
    detecta además si el stock del producto cambió mientras tanto, dejando
    los lotes cargados por encima de lo disponible.
    """
    descuento = _obtener_expiracion(pk)
    form = LotesForm(request.POST, descuento=descuento)

    if not form.is_valid():
        return render(request, PLANTILLA_LOTES, _contexto_lotes(descuento, form))

    form.guardar()

    cantidad = len(form.lotes_validados)
    messages.success(
        request,
        f"Se guardaron {cantidad} lote{'s' if cantidad != 1 else ''} " f"para {descuento.nombre}.",
    )
    return _volver_al_listado(request)
