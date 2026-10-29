"""
Vistas de los lotes de un descuento por expiración: verlos, modificarlos a mano
y cargarlos cuando el sistema lo pide — Gestión Gama.

La lista de la ventana de modificación la guarda el servidor, en la sesión del
usuario, una por descuento: así no se puede alterar desde el navegador. Se arma
al abrir la ventana, "+" y "-" la modifican y "Confirmar" la guarda; nada se
guarda en la base hasta entonces.

La carga automática es la misma ventana, sin forma de cerrarla. Que es
automática, y lo que sigue al confirmarla, se guarda con la lista.

Al fraccionar, antes de la carga puede haber una propuesta de lotes para el
fraccionado, que también se guarda en la sesión hasta aceptarla o descartarla.
"""

from datetime import date
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from apps.comun.operaciones import ejecutar_operacion
from apps.usuarios.servicios import tiene_permiso

from ..forms import LoteForm
from ..models import DescPorExpiracion

PLANTILLA_VER_LOTES = "descuentos/partials/_modal_ver_lotes.html"
PLANTILLA_MODIFICAR_LOTES = "descuentos/partials/_modal_modificar_lotes.html"
PLANTILLA_PROPUESTA_LOTES = "descuentos/partials/_modal_propuesta_lotes.html"
# Ventana común del sistema: informa por qué no se puede seguir y solo ofrece cerrarla.
PLANTILLA_AVISO = "partials/_modal_aviso.html"


def descuento_para_lotes(request, pk, permiso):
    """
    Controla lo que comparten los pedidos de las ventanas de los lotes: que el
    usuario tenga el permiso y que el descuento sea por expiración y no esté
    dado de baja.

    Devuelve (descuento, None) si se puede seguir, o (None, respuesta) con el
    aviso que explica por qué no.
    """
    if not tiene_permiso(request.user, permiso):
        aviso = "No tiene acceso para ver los descuentos."
        if permiso == "descuentos.cargar_lotes":
            aviso = "No tiene acceso para modificar los lotes."
        return None, render(request, PLANTILLA_AVISO, {"aviso": aviso})
    descuento = (
        DescPorExpiracion.objects.filter(pk=pk, baja=False).select_related("producto").first()
    )
    if descuento is None:
        return None, render(request, PLANTILLA_AVISO, {"aviso": "El descuento no existe."})
    return descuento, None


def clave_de_sesion(descuento):
    return f"lotes_{descuento.pk}"


def leer_lista(request, descuento):
    """
    La lista de la ventana guardada en la sesión, con cada lote como
    {"id", "cantidad", "fecha"}; None si no está (no se abrió la ventana, o ya
    se confirmó en otra pestaña).
    """
    guardada = request.session.get(clave_de_sesion(descuento))
    if guardada is None:
        return None
    return [
        {
            "id": lote["id"],
            "cantidad": Decimal(lote["cantidad"]),
            "fecha": date.fromisoformat(lote["fecha"]),
        }
        for lote in guardada["lotes"]
    ]


def guardar_lista(request, descuento, lotes, siguiente=None, **ventana_datos):
    """
    Guarda la lista en la sesión, ordenada por vencimiento. La sesión guarda
    texto, así que la cantidad y la fecha se guardan como texto. `siguiente` es
    el número del próximo identificador provisorio (nuevo-1, nuevo-2...).

    Con la lista se guarda si la ventana es la carga automática y la dirección
    de lo que sigue al confirmarla. Se conservan, salvo que se indiquen en
    `ventana_datos` (al abrir la ventana).
    """
    clave = clave_de_sesion(descuento)
    anterior = request.session.get(clave, {})
    if siguiente is None:
        siguiente = anterior.get("siguiente", 1)
    request.session[clave] = {
        "automatica": anterior.get("automatica", False),
        "al_terminar": anterior.get("al_terminar"),
        **ventana_datos,
        "lotes": [
            {
                "id": lote["id"],
                "cantidad": str(lote["cantidad"]),
                "fecha": lote["fecha"].isoformat(),
            }
            for lote in sorted(lotes, key=lambda lote: lote["fecha"])
        ],
        "siguiente": siguiente,
    }


def anotar_al_terminar(request, descuento, direccion):
    """
    Deja anotado en la sesión lo que sigue a la carga automática de los lotes
    del descuento: la dirección de otra ventana, o None para recargar la
    pantalla. Lo usa la pantalla que pidió la carga, antes de abrirla.
    """
    request.session[clave_de_sesion(descuento)] = {"al_terminar": direccion}


def guardar_propuesta(request, descuento, propuesta):
    """
    Guarda en la sesión la propuesta de lotes del fraccionado, como pares
    (fecha de vencimiento, cantidad), hasta que se acepte o se descarte. La
    carga que le sigue termina recargando la pantalla.
    """
    request.session[clave_de_sesion(descuento)] = {
        "al_terminar": None,
        "propuesta": [
            {"cantidad": str(cantidad), "fecha": fecha.isoformat()} for fecha, cantidad in propuesta
        ],
    }


def leer_propuesta(request, descuento):
    """
    La propuesta guardada en la sesión, desde el lote que vence primero, con
    cada lote como {"cantidad", "fecha"}; None si no está (ya se aceptó o se
    descartó).
    """
    guardada = request.session.get(clave_de_sesion(descuento), {}).get("propuesta")
    if guardada is None:
        return None
    propuesta = [
        {"cantidad": Decimal(lote["cantidad"]), "fecha": date.fromisoformat(lote["fecha"])}
        for lote in guardada
    ]
    return sorted(propuesta, key=lambda lote: lote["fecha"])


def unidades_por_cargar(producto, lotes):
    """Las unidades del producto que la lista todavía no carga en lotes."""
    return producto.cant_stock - sum((lote["cantidad"] for lote in lotes), Decimal("0"))


def ventana(request, descuento, lotes, form=None, error=None):
    """La ventana de modificación, con la lista y las unidades totales y por cargar."""
    producto = descuento.producto.obtener_inst_hija
    por_cargar = unidades_por_cargar(producto, lotes)
    contexto = {
        "descuento": descuento,
        "producto": producto,
        "automatica": request.session.get(clave_de_sesion(descuento), {}).get("automatica"),
        "lotes": sorted(lotes, key=lambda lote: lote["fecha"]),
        "unidades_totales": producto.cant_stock,
        "por_cargar": por_cargar,
        "form": form or LoteForm(producto=producto, por_cargar=por_cargar),
        "error": error,
    }
    return render(request, PLANTILLA_MODIFICAR_LOTES, contexto)


def sin_lista(request):
    return render(
        request,
        PLANTILLA_AVISO,
        {"aviso": "Vuelva a abrir la ventana de los lotes para modificarlos."},
    )


@login_required
def ver_lotes(request, pk):
    """
    Botón "Ver (N)": los lotes del descuento, con el producto, su precio de
    venta, el precio con el porcentaje del descuento y sus unidades totales.
    Es una consulta: no se anuncia.
    """
    descuento, aviso = descuento_para_lotes(request, pk, "descuentos.ver_descuentos")
    if aviso:
        return aviso
    producto = descuento.producto.obtener_inst_hija
    contexto = {
        "descuento": descuento,
        "producto": producto,
        "precio_rebajado": descuento.precio_rebajado(producto),
        "lotes": descuento.lotes.order_by("fecha_expiracion", "pk"),
        "puede_modificar": tiene_permiso(request.user, "descuentos.cargar_lotes"),
    }
    return render(request, PLANTILLA_VER_LOTES, contexto)


def abrir_ventana(request, descuento, automatica=False, al_terminar=None):
    """
    La ventana empieza con los lotes guardados, cada uno con su id. Abrirla de
    nuevo descarta lo que no se confirmó.
    """
    lotes = [
        {"id": str(lote.pk), "cantidad": lote.cant_unidades, "fecha": lote.fecha_expiracion}
        for lote in descuento.lotes.all()
    ]
    guardar_lista(
        request, descuento, lotes, siguiente=1, automatica=automatica, al_terminar=al_terminar
    )
    return ventana(request, descuento, lotes)


@login_required
def modificar_lotes(request, pk):
    """Botón "Modificar lotes": la ventana abierta a mano, que se puede cancelar."""
    descuento, aviso = descuento_para_lotes(request, pk, "descuentos.cargar_lotes")
    if aviso:
        return aviso
    return abrir_ventana(request, descuento)


@login_required
def cargar_lotes(request, pk):
    """
    La carga automática de los lotes, que pide el sistema: la misma ventana,
    sin la cruz ni "Cancelar". Al confirmarla sigue lo que dejó anotado la
    pantalla que la pidió.
    """
    descuento, aviso = descuento_para_lotes(request, pk, "descuentos.cargar_lotes")
    if aviso:
        return aviso
    anotado = request.session.get(clave_de_sesion(descuento), {})
    return abrir_ventana(
        request, descuento, automatica=True, al_terminar=anotado.get("al_terminar")
    )


@login_required
def propuesta_lotes(request, pk):
    """
    La propuesta de lotes del fraccionado, después de fraccionar: solo los lotes
    propuestos, con "Aceptar" y "Cargar a mano". No se puede cerrar.
    """
    descuento, aviso = descuento_para_lotes(request, pk, "descuentos.cargar_lotes")
    if aviso:
        return aviso
    propuesta = leer_propuesta(request, descuento)
    if propuesta is None:
        return sin_lista(request)
    contexto = {
        "descuento": descuento,
        "producto": descuento.producto,
        "propuesta": propuesta,
        "unidades_propuestas": sum((lote["cantidad"] for lote in propuesta), Decimal("0")),
        "por_cargar": descuento.unidades_por_cargar(),
    }
    return render(request, PLANTILLA_PROPUESTA_LOTES, contexto)


@login_required
@require_POST
def aceptar_propuesta(request, pk):
    """
    Botón "Aceptar": suma la propuesta a los lotes que ya tiene el fraccionado
    (los que vencen el mismo día, en un solo lote). Si así quedan cargadas
    todas las unidades, se guardan como con "Confirmar"; si no, se abre la
    carga automática con la propuesta ya agregada, para completar lo que falta.
    """
    descuento, aviso = descuento_para_lotes(request, pk, "descuentos.cargar_lotes")
    if aviso:
        return aviso
    propuesta = leer_propuesta(request, descuento)
    if propuesta is None:
        return sin_lista(request)

    lotes = [
        {"id": str(lote.pk), "cantidad": lote.cant_unidades, "fecha": lote.fecha_expiracion}
        for lote in descuento.lotes.all()
    ]
    siguiente = 1
    for propuesto in propuesta:
        mismo_dia = next((lote for lote in lotes if lote["fecha"] == propuesto["fecha"]), None)
        if mismo_dia:
            mismo_dia["cantidad"] += propuesto["cantidad"]
        else:
            lotes.append({"id": f"nuevo-{siguiente}", **propuesto})
            siguiente += 1
    # La lista reemplaza a la propuesta en la sesión, como en la carga automática.
    guardar_lista(request, descuento, lotes, siguiente, automatica=True)

    if unidades_por_cargar(descuento.producto.obtener_inst_hija, lotes) > 0:
        return ventana(request, descuento, lotes)
    return aplicar_lotes(request, pk)


@login_required
@require_POST
def agregar_lote(request, pk):
    """
    Botón "+": agrega el lote a la lista, sin guardarlo. Si ya hay uno que
    vence el mismo día, se suman sus cantidades y queda su identificador. Un
    dato inválido se informa en su campo y la lista no cambia.
    """
    descuento, aviso = descuento_para_lotes(request, pk, "descuentos.cargar_lotes")
    if aviso:
        return aviso
    lotes = leer_lista(request, descuento)
    if lotes is None:
        return sin_lista(request)

    producto = descuento.producto.obtener_inst_hija
    por_cargar = unidades_por_cargar(producto, lotes)
    form = LoteForm(request.POST, producto=producto, por_cargar=por_cargar)
    if not form.is_valid():
        return ventana(request, descuento, lotes, form=form)

    cantidad, fecha = form.cleaned_data["cantidad"], form.cleaned_data["fecha"]
    mismo_dia = next((lote for lote in lotes if lote["fecha"] == fecha), None)
    siguiente = request.session[clave_de_sesion(descuento)]["siguiente"]
    if mismo_dia:
        mismo_dia["cantidad"] += cantidad
    else:
        lotes.append({"id": f"nuevo-{siguiente}", "cantidad": cantidad, "fecha": fecha})
        siguiente += 1
    guardar_lista(request, descuento, lotes, siguiente)
    return ventana(request, descuento, lotes)


@login_required
@require_POST
def quitar_lote(request, pk):
    """Botón "-": saca de la lista el lote indicado por su identificador, sin guardar."""
    descuento, aviso = descuento_para_lotes(request, pk, "descuentos.cargar_lotes")
    if aviso:
        return aviso
    lotes = leer_lista(request, descuento)
    if lotes is None:
        return sin_lista(request)
    lotes = [lote for lote in lotes if lote["id"] != request.POST.get("quitar")]
    guardar_lista(request, descuento, lotes)
    return ventana(request, descuento, lotes)


@login_required
@require_POST
def aplicar_lotes(request, pk):
    """
    Botón "Confirmar": guarda la lista de la ventana, que tiene que cargar todas
    las unidades del producto. El modelo vuelve a validar cada lote y el total
    (puede haber cambiado el stock mientras la ventana estaba abierta).
    """
    descuento, aviso = descuento_para_lotes(request, pk, "descuentos.cargar_lotes")
    if aviso:
        return aviso
    lotes = leer_lista(request, descuento)
    if lotes is None:
        return sin_lista(request)

    producto = descuento.producto.obtener_inst_hija
    por_cargar = unidades_por_cargar(producto, lotes)
    if por_cargar > 0:
        return ventana(
            request, descuento, lotes, error=f"Faltan cargar {por_cargar.normalize():f} unidades."
        )

    al_terminar = request.session[clave_de_sesion(descuento)].get("al_terminar")
    try:
        ejecutar_operacion(
            request.user,
            "Carga de lotes",
            descuento.nombre_desc,
            descuento.asociar_lotes,
            [(lote["cantidad"], lote["fecha"]) for lote in lotes],
        )
    except ValidationError as error:
        return ventana(request, descuento, lotes, error=" ".join(error.messages))
    except Exception:
        messages.error(request, "No se pudo cargar los lotes. Intente nuevamente.")
    else:
        del request.session[clave_de_sesion(descuento)]
        messages.success(request, f'Lotes de "{descuento.nombre_desc}" cargados con éxito.')

    if al_terminar:
        # HTMX sigue la redirección y muestra la ventana siguiente.
        return redirect(al_terminar)
    # HX-Refresh le pide a HTMX que recargue la pantalla, que muestra el
    # mensaje arriba de la lista.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta
