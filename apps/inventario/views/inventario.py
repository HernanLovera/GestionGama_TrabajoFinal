from urllib.parse import urlencode

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render

from apps.usuarios.servicios import tiene_permiso
from apps.ventas.servicios import vencer_cobros_pendientes

from ..forms import FiltroInventarioForm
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

    # El stock apartado por órdenes de Mercado Pago vencidas vuelve antes de mostrarlo.
    vencer_cobros_pendientes()

    filtros = FiltroInventarioForm(request.GET).filtros()
    categoria = filtros.pop("categoria")
    subcategoria = filtros.pop("subcategoria")
    subcategoria_2 = filtros.pop("subcategoria_2")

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
    # El aviso de unidades por cargar, al lado de "Ver lotes" de los expirables:
    # las plantillas no pueden llamar métodos con argumentos ni hacer cuentas.
    for producto in pagina:
        if producto.es_expirable:
            producto.por_cargar = producto.unidades_por_cargar()
    rango_paginas = paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1)

    # Los enlaces de las páginas conservan los filtros validados, sin la página.
    parametros = {campo: valor for campo, valor in filtros.items() if valor}
    for nivel, elegida in [
        ("categoria", categoria),
        ("subcategoria", subcategoria),
        ("subcategoria_2", subcategoria_2),
    ]:
        if elegida:
            parametros[nivel] = elegida.pk

    contexto = {
        "productos": pagina,
        "pagina": pagina,
        "rango_paginas": rango_paginas,
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": total_resultados,
        "filtros": filtros,
        "querystring": urlencode(parametros),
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

    # Marca, modelo y tamaño llegan como el id de una clasificación activa, o
    # vacíos ("Todas").
    for campo in ("marca", "modelo", "tamano"):
        if filtros[campo]:
            queryset = queryset.filter(**{f"{campo}_id": filtros[campo]})

    if filtros["estado"]:
        queryset = queryset.filter(estado_stock=filtros["estado"])

    # Búsqueda: los que contienen el texto, sin distinguir mayúsculas.
    if filtros["q"]:
        if filtros["campo"] == "codigo":
            queryset = queryset.filter(cod_producto__icontains=filtros["q"])
        else:
            queryset = queryset.filter(nombre__icontains=filtros["q"])

    return queryset
