from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import render
from django.utils import timezone

from apps.usuarios.servicios import tiene_permiso

from ..models import DescPorExpiracion, DescPorPlazo, Descuento

DESCUENTOS_POR_PAGINA = 15
PLANTILLA_COMPLETA = "descuentos/descuentos.html"
PLANTILLA_SIN_ACCESO = "sin_acceso.html"
PESTANAS = {
    "plazo": "descuentos/partials/_tabla_plazo.html",
    "expiracion": "descuentos/partials/_tabla_expiracion.html",
}
PESTANA_POR_DEFECTO = "plazo"


@login_required
def descuentos(request):
    """
    Muestra la pantalla de descuentos con los que no están dados de baja,
    separados en dos pestañas (por plazo y por expiración), filtrados por
    estado y por nombre, y paginados.

    Cambiar de pestaña carga la pantalla completa, porque cambian las columnas
    de la tabla. Si la petición viene de HTMX (el usuario filtró, buscó o pasó
    de página), devuelve solo la tabla de la pestaña elegida.

    Mostrar la lista no modifica nada: los lotes vencidos los quita la tarea
    diaria.

    Sin el permiso de ver los descuentos, muestra que no tiene acceso.
    """
    if not tiene_permiso(request.user, "descuentos.ver_descuentos"):
        return render(request, PLANTILLA_SIN_ACCESO, {"pantalla": "los descuentos"})

    # Una pestaña desconocida muestra la de por defecto en lugar de dar error: el
    # parámetro viene de la URL y puede escribirse a mano.
    pestana = request.GET.get("pestana", PESTANA_POR_DEFECTO)
    if pestana not in PESTANAS:
        pestana = PESTANA_POR_DEFECTO

    filtros = {
        "estado": request.GET.get("estado", ""),
        "q": request.GET.get("q", "").strip(),
    }

    if pestana == "plazo":
        consulta = DescPorPlazo.objects.annotate(cantidad_productos=Count("productos"))
    else:
        consulta = DescPorExpiracion.objects.select_related("producto").annotate(
            cantidad_lotes=Count("lotes")
        )
    consulta = consulta.filter(baja=False)

    # Un estado desconocido no restringe, igual que "Todos".
    if filtros["estado"] in Descuento.EstadoDescuento.values:
        consulta = consulta.filter(estado_desc=filtros["estado"])
    if filtros["q"]:
        consulta = consulta.filter(nombre_desc__icontains=filtros["q"])
    consulta = consulta.order_by("nombre_desc")

    total_resultados = consulta.count()

    paginador = Paginator(consulta, DESCUENTOS_POR_PAGINA)
    pagina = paginador.get_page(request.GET.get("page"))

    # Lo que la plantilla no puede calcular, porque no puede llamar a un método
    # con argumentos: el indicador de la duración depende de la fecha del día, y
    # el precio rebajado, del producto del descuento.
    hoy = timezone.localdate()
    for descuento in pagina:
        if pestana == "plazo":
            descuento.aplicandose = descuento.aplica_en(hoy)
        else:
            descuento.precio_rebajado_producto = descuento.precio_rebajado(descuento.producto)
            descuento.por_cargar = descuento.unidades_por_cargar()

    # El rango de páginas se calcula acá y no en la plantilla porque las
    # plantillas de Django no permiten llamar métodos con argumentos.
    rango_paginas = paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1)

    parametros = request.GET.copy()
    parametros.pop("page", None)

    contexto = {
        "descuentos": pagina,
        "pagina": pagina,
        "rango_paginas": rango_paginas,
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": total_resultados,
        "filtros": filtros,
        "pestana": pestana,
        "plantilla_tabla": PESTANAS[pestana],
        # Los enlaces de paginación conservan los filtros y la pestaña.
        "querystring": parametros.urlencode(),
    }

    if request.htmx:
        return render(request, PESTANAS[pestana], contexto)
    return render(request, PLANTILLA_COMPLETA, contexto)
