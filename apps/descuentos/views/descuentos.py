from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render

from ..models import DescuentoExpiracion, DescuentoPlazo

DESCUENTOS_POR_PAGINA = 15
PLANTILLA_COMPLETA = "descuentos/descuentos.html"
PESTANAS = {
    "plazo": "descuentos/partials/_tabla_plazo.html",
    "expiracion": "descuentos/partials/_tabla_expiracion.html",
}
PESTANA_POR_DEFECTO = "plazo"


def _aplicar_filtros(descuentos, filtros):
    """
    Aplica al listado de descuentos los filtros elegidos por el usuario:
    estado (activos, inactivos o todos) y una búsqueda de texto libre por
    nombre.

    Se filtra sobre una lista en memoria y no con un queryset porque
    "activo" no es una columna de la base en los dos tipos de descuento:
    en el plazo es un campo guardado, y en la expiración se calcula según
    si tiene lotes cargados.
    """
    resultado = list(descuentos)

    if filtros["estado"] == "activos":
        resultado = [d for d in resultado if _leer(d, "activo")]
    elif filtros["estado"] == "inactivos":
        resultado = [d for d in resultado if not _leer(d, "activo")]

    if filtros["q"]:
        termino = filtros["q"].lower()
        resultado = [d for d in resultado if termino in (_leer(d, "nombre") or "").lower()]

    return resultado


def _querystring_sin_pagina(request):
    """
    Devuelve la query string actual pero sin el parámetro de página.

    Sirve para armar los enlaces de paginación sin perder los filtros ni
    la pestaña activa, y sin terminar con dos parámetros "page" pisándose
    en la misma URL.
    """
    parametros = request.GET.copy()
    parametros.pop("page", None)
    return parametros.urlencode()


def _leer(item, campo):
    """
    Lee un campo de un descuento sin que importe si es un DescuentoPlazo o
    un DescuentoExpiracion.

    Se usa getattr con un valor por defecto y no el acceso directo al
    atributo porque este listado mezcla los dos tipos en una sola tabla, y
    de otro modo un campo ausente rompería la comparación en lugar de
    simplemente no coincidir con el filtro.
    """

    return getattr(item, campo, None)


@login_required
def descuentos(request):
    """
    Muestra la pantalla de descuentos.

    Atiende las dos pestañas —por plazo y por expiración— con la misma
    vista: el parámetro "pestana" decide qué conjunto de datos y qué
    fragmento de tabla usar.

    Resolverlo en una sola vista, y no en dos, evita duplicar la lógica de
    filtrado y de paginación, que es idéntica para ambos tipos de
    descuento.

    Filtros soportados:
        estado  - todos / activos / inactivos
        q       - nombre del descuento

    Igual que en inventario y en ventas, una carga normal devuelve la
    pantalla completa, y una petición de HTMX devuelve solo el fragmento
    de la tabla.
    """
    pestana = request.GET.get("pestana", PESTANA_POR_DEFECTO)

    # Una pestaña desconocida cae en la de por defecto en lugar de dar error: el
    # parámetro viene de la URL y puede escribirse a mano.
    if pestana not in PESTANAS:
        pestana = PESTANA_POR_DEFECTO

    filtros = {
        "estado": request.GET.get("estado", "todos"),
        "q": request.GET.get("q", "").strip(),
    }

    if pestana == "expiracion":
        DescuentoExpiracion.limpiar_vencidos_de_todos()

    # Cada pestaña trabaja sobre su propio conjunto. Un diccionario en lugar de
    # una cadena de if mantiene la correspondencia visible de un vistazo y
    # evita que agregar un cuarto tipo obligue a rastrear condicionales.
    ORIGENES = {
        "plazo": lambda: list(DescuentoPlazo.objects.prefetch_related("productos_afectados")),
        "expiracion": lambda: list(
            DescuentoExpiracion.objects.select_related("producto").prefetch_related("lotes")
        ),
    }
    origen = ORIGENES[pestana]()
    lista = _aplicar_filtros(origen, filtros)

    total_resultados = len(lista)

    paginador = Paginator(lista, DESCUENTOS_POR_PAGINA)
    pagina = paginador.get_page(request.GET.get("page"))

    # El rango de páginas se calcula acá y no en el template porque los
    # templates de Django no permiten llamar métodos con argumentos.
    rango_paginas = paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1)

    contexto = {
        "descuentos": pagina,
        "pagina": pagina,
        "rango_paginas": rango_paginas,
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": total_resultados,
        "filtros": filtros,
        "pestana": pestana,
        "plantilla_tabla": PESTANAS[pestana],
        "querystring": _querystring_sin_pagina(request),
    }

    # Al filtrar o paginar se devuelve solo la tabla. Al cambiar de pestaña se
    # devuelve la pantalla entera, porque también cambian los filtros visibles y
    # el encabezado de la tabla.
    if request.htmx and request.headers.get("HX-Target") == "tabla-descuentos":
        return render(request, PESTANAS[pestana], contexto)

    return render(request, PLANTILLA_COMPLETA, contexto)
