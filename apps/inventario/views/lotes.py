"""
Vistas de los lotes de un producto expirable: verlos, modificarlos a mano y
cargarlos cuando el sistema lo pide — Gestión Gama.

La lista de la ventana de modificación la guarda el servidor, en la sesión del
usuario, una por producto: así no se puede alterar desde el navegador. Se arma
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

from ..auditoria import datos_del_producto
from ..forms import CargaDeLotesForm, LoteForm, QuitarLoteForm, unidades_por_cargar
from ..models import Producto

PLANTILLA_VER_LOTES = "inventario/partials/_modal_ver_lotes.html"
PLANTILLA_MODIFICAR_LOTES = "inventario/partials/_modal_modificar_lotes.html"
PLANTILLA_PROPUESTA_LOTES = "inventario/partials/_modal_propuesta_lotes.html"
# Ventana común del sistema: informa por qué no se puede seguir y solo ofrece cerrarla.
PLANTILLA_AVISO = "partials/_modal_aviso.html"


def producto_para_lotes(request, pk, modificar):
    """
    Controla lo que comparten los pedidos de las ventanas de los lotes: el
    permiso (para verlos, el de ver el inventario o el de ver los descuentos,
    porque el botón está en las dos pantallas; para modificarlos, el de cargar
    lotes) y que el producto exista, no esté dado de baja y sea expirable.

    Devuelve (producto, None) si se puede seguir, o (None, respuesta) con el
    aviso que explica por qué no.
    """
    if modificar and not tiene_permiso(request.user, "inventario.cargar_lotes"):
        return None, render(
            request, PLANTILLA_AVISO, {"aviso": "No tiene acceso para modificar los lotes."}
        )
    if not modificar and not (
        tiene_permiso(request.user, "inventario.ver_inventario")
        or tiene_permiso(request.user, "descuentos.ver_descuentos")
    ):
        return None, render(
            request, PLANTILLA_AVISO, {"aviso": "No tiene acceso para ver los lotes."}
        )
    producto = Producto.objects.filter(pk=pk, baja=False).first()
    if producto is None:
        return None, render(request, PLANTILLA_AVISO, {"aviso": "El producto no existe."})
    if not producto.es_expirable:
        return None, render(request, PLANTILLA_AVISO, {"aviso": "El producto no es expirable."})
    return producto.obtener_inst_hija, None


def clave_de_sesion(producto):
    return f"lotes_{producto.pk}"


def leer_lista(request, producto):
    """
    La lista de la ventana guardada en la sesión, con cada lote como
    {"id", "cantidad", "fecha"}; None si no está (no se abrió la ventana, o ya
    se confirmó en otra pestaña).
    """
    guardada = request.session.get(clave_de_sesion(producto))
    if guardada is None or "lotes" not in guardada:
        return None
    return [
        {
            "id": lote["id"],
            "cantidad": Decimal(lote["cantidad"]),
            "fecha": date.fromisoformat(lote["fecha"]),
        }
        for lote in guardada["lotes"]
    ]


def guardar_lista(request, producto, lotes, siguiente=None, **ventana_datos):
    """
    Guarda la lista en la sesión, ordenada por vencimiento. La sesión guarda
    texto, así que la cantidad y la fecha se guardan como texto. `siguiente` es
    el número del próximo identificador provisorio (nuevo-1, nuevo-2...).

    Con la lista se guarda si la ventana es la carga automática y la dirección
    de lo que sigue al confirmarla. Se conservan, salvo que se indiquen en
    `ventana_datos` (al abrir la ventana).
    """
    clave = clave_de_sesion(producto)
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


def leer_propuesta(request, producto):
    """
    La propuesta guardada en la sesión, desde el lote que vence primero, con
    cada lote como {"cantidad", "fecha"}; None si no está (ya se aceptó o se
    descartó).
    """
    guardada = request.session.get(clave_de_sesion(producto), {}).get("propuesta")
    if guardada is None:
        return None
    propuesta = [
        {"cantidad": Decimal(lote["cantidad"]), "fecha": date.fromisoformat(lote["fecha"])}
        for lote in guardada
    ]
    return sorted(propuesta, key=lambda lote: lote["fecha"])


def ventana(request, producto, lotes, form=None, error=None):
    """La ventana de modificación, con la lista y las unidades totales y por cargar."""
    por_cargar = unidades_por_cargar(producto, lotes)
    contexto = {
        "producto": producto,
        "automatica": request.session.get(clave_de_sesion(producto), {}).get("automatica"),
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
    Botón "Ver lotes" (inventario) o "Ver (N)" (descuentos): los lotes del
    producto, con su precio de venta, el precio con su descuento por expiración
    (si tiene uno vigente) y sus unidades totales. Es una consulta: no se
    anuncia.
    """
    producto, respuesta = producto_para_lotes(request, pk, modificar=False)
    if respuesta:
        return respuesta
    # Se importa acá: descuentos usa los modelos de inventario.
    from apps.descuentos.models import DescPorExpiracion

    descuento = DescPorExpiracion.objects.filter(producto=producto, baja=False).first()
    contexto = {
        "producto": producto,
        "precio_rebajado": descuento.precio_rebajado(producto) if descuento else None,
        "lotes": producto.lotes.order_by("fecha_expiracion", "pk"),
        "puede_modificar": tiene_permiso(request.user, "inventario.cargar_lotes"),
    }
    return render(request, PLANTILLA_VER_LOTES, contexto)


def abrir_ventana(request, producto, automatica=False, al_terminar=None):
    """
    La ventana empieza con los lotes guardados, cada uno con su id. Abrirla de
    nuevo descarta lo que no se confirmó.
    """
    lotes = [
        {"id": str(lote.pk), "cantidad": lote.cant_unidades, "fecha": lote.fecha_expiracion}
        for lote in producto.lotes.all()
    ]
    guardar_lista(
        request, producto, lotes, siguiente=1, automatica=automatica, al_terminar=al_terminar
    )
    return ventana(request, producto, lotes)


@login_required
def modificar_lotes(request, pk):
    """Botón "Modificar lotes": la ventana abierta a mano, que se puede cancelar."""
    producto, respuesta = producto_para_lotes(request, pk, modificar=True)
    if respuesta:
        return respuesta
    return abrir_ventana(request, producto)


@login_required
def cargar_lotes(request, pk):
    """
    La carga automática de los lotes, que pide el sistema: la misma ventana,
    sin la cruz ni "Cancelar". Al confirmarla sigue lo que dejó anotado quien
    la pidió.
    """
    producto, respuesta = producto_para_lotes(request, pk, modificar=True)
    if respuesta:
        return respuesta
    anotado = request.session.get(clave_de_sesion(producto), {})
    return abrir_ventana(request, producto, automatica=True, al_terminar=anotado.get("al_terminar"))


@login_required
def propuesta_lotes(request, pk):
    """
    La propuesta de lotes del fraccionado, después de fraccionar: solo los lotes
    propuestos, con "Aceptar" y "Cargar a mano". No se puede cerrar.
    """
    producto, respuesta = producto_para_lotes(request, pk, modificar=True)
    if respuesta:
        return respuesta
    propuesta = leer_propuesta(request, producto)
    if propuesta is None:
        return sin_lista(request)
    contexto = {
        "producto": producto,
        "propuesta": propuesta,
        "unidades_propuestas": sum((lote["cantidad"] for lote in propuesta), Decimal("0")),
        "por_cargar": producto.unidades_por_cargar(),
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
    producto, respuesta = producto_para_lotes(request, pk, modificar=True)
    if respuesta:
        return respuesta
    propuesta = leer_propuesta(request, producto)
    if propuesta is None:
        return sin_lista(request)

    lotes = [
        {"id": str(lote.pk), "cantidad": lote.cant_unidades, "fecha": lote.fecha_expiracion}
        for lote in producto.lotes.all()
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
    guardar_lista(request, producto, lotes, siguiente, automatica=True)

    completa = CargaDeLotesForm({}, lotes=lotes, producto=producto)
    if not completa.is_valid():
        return ventana(request, producto, lotes)
    return aplicar_lotes(request, pk)


@login_required
@require_POST
def agregar_lote(request, pk):
    """
    Botón "+": agrega el lote a la lista, sin guardarlo. Si ya hay uno que
    vence el mismo día, se suman sus cantidades y queda su identificador. Un
    dato inválido se informa en su campo y la lista no cambia.
    """
    producto, respuesta = producto_para_lotes(request, pk, modificar=True)
    if respuesta:
        return respuesta
    lotes = leer_lista(request, producto)
    if lotes is None:
        return sin_lista(request)

    por_cargar = unidades_por_cargar(producto, lotes)
    form = LoteForm(request.POST, producto=producto, por_cargar=por_cargar)
    if not form.is_valid():
        return ventana(request, producto, lotes, form=form)

    cantidad, fecha = form.cleaned_data["cantidad"], form.cleaned_data["fecha"]
    mismo_dia = next((lote for lote in lotes if lote["fecha"] == fecha), None)
    siguiente = request.session[clave_de_sesion(producto)]["siguiente"]
    if mismo_dia:
        mismo_dia["cantidad"] += cantidad
    else:
        lotes.append({"id": f"nuevo-{siguiente}", "cantidad": cantidad, "fecha": fecha})
        siguiente += 1
    guardar_lista(request, producto, lotes, siguiente)
    return ventana(request, producto, lotes)


@login_required
@require_POST
def quitar_lote(request, pk):
    """Botón "-": saca de la lista el lote indicado por su identificador, sin guardar."""
    producto, respuesta = producto_para_lotes(request, pk, modificar=True)
    if respuesta:
        return respuesta
    lotes = leer_lista(request, producto)
    if lotes is None:
        return sin_lista(request)
    form = QuitarLoteForm(request.POST, lotes=lotes)
    if form.is_valid():
        lotes = [lote for lote in lotes if lote["id"] != form.cleaned_data["quitar"]]
        guardar_lista(request, producto, lotes)
    return ventana(request, producto, lotes)


@login_required
@require_POST
def aplicar_lotes(request, pk):
    """
    Botón "Confirmar": guarda la lista de la ventana, que tiene que cargar todas
    las unidades del producto. El modelo vuelve a validar cada lote y el total
    (puede haber cambiado el stock mientras la ventana estaba abierta).
    """
    producto, respuesta = producto_para_lotes(request, pk, modificar=True)
    if respuesta:
        return respuesta
    lotes = leer_lista(request, producto)
    if lotes is None:
        return sin_lista(request)

    form = CargaDeLotesForm({}, lotes=lotes, producto=producto)
    if not form.is_valid():
        return ventana(request, producto, lotes, error=form.non_field_errors()[0])

    anotado = request.session[clave_de_sesion(producto)]
    al_terminar = anotado.get("al_terminar")
    # La carga que pide el sistema y la modificación que abre el usuario se
    # registran y se anuncian con su nombre.
    operacion = "Carga de lotes" if anotado.get("automatica") else "Modificación de lotes"
    try:
        ejecutar_operacion(
            request.user,
            operacion,
            producto.nombre,
            producto.cargar_lotes,
            [(lote["cantidad"], lote["fecha"]) for lote in lotes],
            antes=lambda: {"producto": datos_del_producto(producto)},
            despues=lambda _: {"producto": datos_del_producto(producto)},
        )
    except ValidationError as error:
        return ventana(request, producto, lotes, error=" ".join(error.messages))
    except Exception:
        messages.error(request, "No se pudo cargar los lotes. Intente nuevamente.")
    else:
        del request.session[clave_de_sesion(producto)]
        messages.success(request, f'Lotes de "{producto.nombre}" cargados con éxito.')

    if al_terminar:
        # HTMX sigue la redirección y muestra la ventana siguiente.
        return redirect(al_terminar)
    # HX-Refresh le pide a HTMX que recargue la pantalla, que muestra el
    # mensaje arriba de la lista.
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta
