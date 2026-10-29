from datetime import date

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import render

from apps.inventario.models import formatear_decimal
from apps.usuarios.models import Usuario
from apps.usuarios.servicios import tiene_permiso

from ..models import Venta

VENTAS_POR_PAGINA = 15
PLANTILLA_COMPLETA = "ventas/ventas.html"
PLANTILLA_FILTRADO = "ventas/partials/_respuesta_filtrado.html"
PLANTILLA_PRODUCTOS = "ventas/partials/_modal_productos.html"
PLANTILLA_SIN_ACCESO = "sin_acceso.html"
# Ventana común del sistema: informa por qué no se puede seguir y solo ofrece cerrarla.
PLANTILLA_AVISO = "partials/_modal_aviso.html"


@login_required
def ventas(request):
    """
    Muestra la pantalla de ventas, con dos pestañas. La de ventas tiene la
    lista, filtrada por estado, cajero, fecha y método de pago y buscada por
    código, de la más reciente a la más antigua y paginada. La de reservas
    todavía solo avisa que no está disponible.

    Si la petición viene de HTMX (el usuario filtró, buscó o pasó de página),
    devuelve solo la lista y el contador. Mostrar la lista no modifica nada.

    Sin el permiso de ver las ventas, muestra que no tiene acceso.
    """
    if not tiene_permiso(request.user, "ventas.ver_ventas"):
        return render(request, PLANTILLA_SIN_ACCESO, {"pantalla": "las ventas"})

    # Una pestaña desconocida muestra la de ventas en lugar de dar error: el
    # parámetro viene de la URL y puede escribirse a mano.
    pestana = request.GET.get("pestana", "ventas")
    if pestana not in ("ventas", "reservas"):
        pestana = "ventas"
    if pestana == "reservas":
        return render(request, PLANTILLA_COMPLETA, {"pestana": pestana})

    filtros = {
        "estado": request.GET.get("estado", ""),
        "cajero": request.GET.get("cajero", ""),
        "fecha": request.GET.get("fecha", ""),
        "metodo_de_pago": request.GET.get("metodo_de_pago", ""),
        "q": request.GET.get("q", "").strip(),
    }

    consulta = Venta.objects.select_related("usuario").annotate(cantidad_items=Count("items"))

    # Un filtro vacío no restringe, como "Todos". Un valor que no corresponde a
    # ninguna opción (escrito a mano en la URL) no encuentra ninguna venta, en
    # lugar de dar error o de ignorarse.
    if filtros["estado"]:
        consulta = consulta.filter(estado=filtros["estado"])
    if filtros["metodo_de_pago"]:
        consulta = consulta.filter(metodo_de_pago=filtros["metodo_de_pago"])
    if filtros["cajero"]:
        if filtros["cajero"].isdigit():
            consulta = consulta.filter(usuario_id=int(filtros["cajero"]))
        else:
            consulta = consulta.none()
    if filtros["fecha"]:
        try:
            # La jornada se toma en la hora local: __date convierte la fecha y
            # hora guardada a la zona horaria del sistema.
            consulta = consulta.filter(fecha_hora__date=date.fromisoformat(filtros["fecha"]))
        except ValueError:
            consulta = consulta.none()
    if filtros["q"]:
        consulta = consulta.filter(cod_venta__icontains=filtros["q"])
    consulta = consulta.order_by("-fecha_hora", "-pk")

    total_resultados = consulta.count()

    paginador = Paginator(consulta, VENTAS_POR_PAGINA)
    pagina = paginador.get_page(request.GET.get("page"))
    rango_paginas = paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1)

    # La paginación conserva los filtros: los enlaces llevan los parámetros
    # actuales, sin la página.
    parametros = request.GET.copy()
    parametros.pop("page", None)

    contexto = {
        "pestana": pestana,
        "ventas": pagina,
        "pagina": pagina,
        "rango_paginas": rango_paginas,
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": total_resultados,
        "filtros": filtros,
        "querystring": parametros.urlencode(),
        # Solo los usuarios que registraron alguna venta.
        "cajeros": Usuario.objects.filter(pk__in=Venta.objects.values("usuario")).order_by(
            "first_name", "last_name"
        ),
        "metodos_de_pago": Venta.MetodoPago.choices,
    }

    if request.headers.get("HX-Request"):
        return render(request, PLANTILLA_FILTRADO, contexto)
    return render(request, PLANTILLA_COMPLETA, contexto)


@login_required
def productos_venta(request, pk):
    """
    El botón "Ver productos" de una venta: los datos de la venta y sus
    productos, tal como se guardaron al vender, con los totales.

    Es una consulta de solo lectura y no se anuncia.
    """
    if not tiene_permiso(request.user, "ventas.ver_ventas"):
        return render(request, PLANTILLA_AVISO, {"aviso": "No tiene acceso a las ventas."})

    venta = Venta.objects.select_related("usuario", "cliente").filter(pk=pk).first()
    if venta is None:
        return render(request, PLANTILLA_AVISO, {"aviso": "La venta no existe."})

    items = list(venta.items.order_by("pk"))
    # La cantidad sin ceros sobrantes: 2 y 2,5, no 2,00 y 2,50.
    for item in items:
        item.cantidad_texto = formatear_decimal(item.cantidad)
    return render(request, PLANTILLA_PRODUCTOS, {"venta": venta, "items": items})
