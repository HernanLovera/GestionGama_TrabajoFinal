from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render

from apps.usuarios.servicios import tiene_permiso

from ..models import (
    Categoria,
    FormulaCalculo,
    Marca,
    Modelo,
    Producto,
    Tamano,
)

PRODUCTOS_POR_PAGINA = 15
PLANTILLA_PRINCIPAL = "inventario/inventario.html"
# Lo que se devuelve al filtrar sin recargar: la tabla, más los desplegables de
# los filtros y el contador, que están fuera de la tabla y también cambian.
PLANTILLA_FILTRADO = "inventario/partials/_respuesta_filtrado.html"
PLANTILLA_SIN_ACCESO = "sin_acceso.html"


@login_required
def inventario(request):
    """
    Muestra la pantalla de inventario con los productos activos, filtrados
    y paginados según lo que haya elegido el usuario.

    Si la petición viene de HTMX (el usuario cambió un filtro o escribió en
    la búsqueda), devuelve solo lo que cambia: la tabla, los desplegables de
    categoría y el contador. Si es una navegación normal, devuelve la pantalla
    completa.

    Sin el permiso de ver el inventario, muestra que no tiene acceso.
    """
    if not tiene_permiso(request.user, "inventario.ver_inventario"):
        return render(request, PLANTILLA_SIN_ACCESO, {"pantalla": "el inventario"})

    filtros = leer_filtros(request)
    categoria, subcategoria, subcategoria_2 = leer_categorias(request)

    consulta = aplicar_filtros(
        Producto.objects.filter(baja=False).select_related(
            "categoria",
            "marca",
            "modelo",
            "tamano",
            "productoempaquetado",
            "productofraccionado",
            "productofraccionado__producto_origen",
        ),
        filtros,
    )

    # Se filtra por la categoría más específica que se haya elegido, incluyendo
    # todas sus subcategorías.
    elegida = subcategoria_2 or subcategoria or categoria
    if elegida:
        consulta = consulta.filter(categoria__in=obtener_subcategorias(elegida))

    consulta = consulta.order_by("nombre")

    total_resultados = consulta.count()

    paginador = Paginator(consulta, PRODUCTOS_POR_PAGINA)
    pagina = paginador.get_page(request.GET.get("page"))
    rango_paginas = paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1)

    contexto = {
        "productos": pagina,
        "pagina": pagina,
        "rango_paginas": rango_paginas,
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": total_resultados,
        "filtros": filtros,
        "querystring": querystring_sin_pagina(request),
        # Desplegables de categoría en cascada: el segundo ofrece las
        # subcategorías de la categoría elegida, y el tercero, las de la
        # subcategoría elegida. Sin elección en el nivel anterior, quedan vacíos.
        "categorias": Categoria.objects.filter(padre__isnull=True, baja=False),
        "subcategorias": categoria.subcategorias_activas() if categoria else [],
        "subcategorias_2": subcategoria.subcategorias_activas() if subcategoria else [],
        "categoria_elegida": categoria,
        "subcategoria_elegida": subcategoria,
        "subcategoria_2_elegida": subcategoria_2,
        # Opciones de la grilla de filtros. Van también en la respuesta al
        # filtrar, que devuelve la grilla actualizada (por ejemplo, después de
        # dar de alta o de baja una marca).
        "marcas": Marca.objects.filter(baja=False),
        "modelos": Modelo.objects.filter(baja=False),
        "tamanos": Tamano.objects.filter(baja=False),
        "estados": Producto.EstadoStock.choices,
    }

    if request.htmx:
        return render(request, PLANTILLA_FILTRADO, contexto)

    contexto["formula"] = FormulaCalculo.obtener_formula()

    return render(request, PLANTILLA_PRINCIPAL, contexto)


def leer_filtros(request):
    """
    Lee de la URL los filtros elegidos por el usuario. Un filtro que no viene
    (o viene vacío) no restringe la lista: equivale a "Todos".
    """
    return {
        "tipo": request.GET.get("tipo", ""),
        "marca": request.GET.get("marca", ""),
        "modelo": request.GET.get("modelo", ""),
        "tamano": request.GET.get("tamano", ""),
        "estado": request.GET.get("estado", ""),
        "q": request.GET.get("q", "").strip(),
        "campo": request.GET.get("campo", "nombre"),
    }


def leer_categorias(request):
    """
    Devuelve la categoría, la subcategoría y la subcategoría de segundo nivel
    elegidas en los desplegables en cascada (None si no se eligió).

    Cada nivel solo se toma si es una subcategoría activa del nivel anterior.
    Así, al cambiar la categoría, la subcategoría que el navegador todavía
    envía (la de la categoría anterior) se descarta y la lista no queda
    filtrada por una combinación imposible.
    """
    categoria = buscar_categoria(request.GET.get("categoria"), padre=None)
    subcategoria = (
        buscar_categoria(request.GET.get("subcategoria"), padre=categoria) if categoria else None
    )
    subcategoria_2 = (
        buscar_categoria(request.GET.get("subcategoria_2"), padre=subcategoria)
        if subcategoria
        else None
    )
    return categoria, subcategoria, subcategoria_2


def buscar_categoria(valor, padre):
    """Categoría activa con ese id y ese padre, o None si no la hay."""
    if not valor or not valor.isdigit():
        return None
    return Categoria.objects.filter(pk=valor, padre=padre, baja=False).first()


def obtener_subcategorias(categoria):
    """
    La categoría y todas sus subcategorías (hasta dos niveles por debajo): al
    filtrar por una categoría también se muestran los productos de sus
    subcategorías.
    """
    hijas = Categoria.objects.filter(padre=categoria)
    hijas2 = Categoria.objects.filter(padre__in=hijas)
    return [categoria, *hijas, *hijas2]


def aplicar_filtros(queryset, filtros):
    """
    Aplica al queryset de productos los filtros elegidos por el usuario:
    tipo de producto, marca, modelo, tamaño, estado de stock y una búsqueda
    de texto por nombre o por código (la categoría se filtra aparte, por la
    cascada).

    Los filtros por marca, modelo y tamaño alcanzan también a los
    fraccionados, que copian esos datos de su paquete.
    """
    if filtros["tipo"]:
        queryset = queryset.filter(tipo_producto=filtros["tipo"])

    # Marca, modelo y tamaño llegan como id. Un valor que no es un número, o que es
    # de una clasificación dada de baja, se ignora: equivale a "Todas".
    for campo, clase in [("marca", Marca), ("modelo", Modelo), ("tamano", Tamano)]:
        valor = filtros[campo]
        if valor.isdigit() and clase.objects.filter(pk=valor, baja=False).exists():
            queryset = queryset.filter(**{f"{campo}_id": valor})

    if filtros["estado"]:
        queryset = queryset.filter(estado_stock=filtros["estado"])

    # Búsqueda: los que contienen el texto, sin distinguir mayúsculas.
    if filtros["q"]:
        if filtros["campo"] == "codigo":
            queryset = queryset.filter(cod_producto__icontains=filtros["q"])
        else:
            queryset = queryset.filter(nombre__icontains=filtros["q"])

    return queryset


def querystring_sin_pagina(request):
    """
    Devuelve la query string actual pero sin el parámetro de página.

    Sirve para armar los enlaces de paginación sin perder los filtros que
    ya estaban aplicados, y sin terminar con dos parámetros "page"
    pisándose en la misma URL.
    """
    parametros = request.GET.copy()
    parametros.pop("page", None)
    return parametros.urlencode()
