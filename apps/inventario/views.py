"""
Vistas del módulo de Inventario — Gestión Gama.
"""

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render

from .models import ProductoEmpaquetado

# Cantidad de productos por página. Se pagina en lugar de traer todo el
# inventario de una vez porque el RNF-09 exige tiempos de respuesta por debajo
# de 5 segundos, y una tabla con cientos de filas degrada tanto la consulta como
# el renderizado en el navegador.
PRODUCTOS_POR_PAGINA = 15


@login_required
def inventario(request):
    """
    Pantalla principal del inventario (CU-07: Consultar inventario).

    Recupera los productos aplicando los filtros que llegan por GET, los pagina
    y los entrega al template.

    Filtros soportados (RF-05):
        tipo       - todos / empaquetado / fraccionado
        marca      - coincidencia exacta
        modelo     - coincidencia exacta
        categoria  - coincidencia exacta
        tamano     - coincidencia exacta
        estado     - sin_stock / bajo_stock / stock_ideal
        q          - texto libre
        campo      - sobre qué campo buscar: nombre o codigo

    Los filtros viajan por GET y no por POST de forma deliberada: así el estado
    de la búsqueda queda en la URL, y el usuario puede guardarla, compartirla o
    recargar la página sin perder lo que había filtrado.
    """

    # Solo productos activos: los dados de baja (soft delete) siguen en la base
    # para no romper el historial de ventas, pero no deben aparecer en pantalla.
    productos = ProductoEmpaquetado.objects.filter(activo=True)

    # ---- Lectura de los parámetros ----
    # .strip() elimina espacios accidentales al inicio o final, que de otro modo
    # harían fallar una coincidencia exacta.
    tipo = request.GET.get("tipo", "todos")
    marca = request.GET.get("marca", "").strip()
    modelo = request.GET.get("modelo", "").strip()
    categoria = request.GET.get("categoria", "").strip()
    tamano = request.GET.get("tamano", "").strip()
    estado = request.GET.get("estado", "").strip()
    busqueda = request.GET.get("q", "").strip()
    campo_busqueda = request.GET.get("campo", "nombre")

    # ---- Filtro por tipo de producto ----
    # Todavía no existe el modelo ProductoFraccionado, así que "fraccionado"
    # devuelve un conjunto vacío. Cuando ese modelo esté implementado, esta rama
    # deberá consultarlo y combinar ambos resultados.
    if tipo == "fraccionado":
        productos = productos.none()

    # ---- Filtros por atributo ----
    if marca:
        productos = productos.filter(marca=marca)
    if modelo:
        productos = productos.filter(modelo=modelo)
    if categoria:
        productos = productos.filter(categoria=categoria)
    if tamano:
        productos = productos.filter(tamano=tamano)

    # El estado es un campo indexado en la base, por lo que filtrar por él es
    # una consulta directa. Esa es una de las ventajas de haberlo almacenado en
    # lugar de calcularlo al vuelo (RF-03).
    if estado in ProductoEmpaquetado.Estado.values:
        productos = productos.filter(estado=estado)

    # ---- Búsqueda por texto ----
    # icontains hace una coincidencia parcial e insensible a mayúsculas, que es
    # lo que espera alguien buscando en un mostrador: escribir "marti" debe
    # encontrar "Martillo carpintero 500 g".
    if busqueda:
        if campo_busqueda == "codigo":
            productos = productos.filter(codigo__icontains=busqueda)
        else:
            productos = productos.filter(nombre__icontains=busqueda)

    # El total se calcula ANTES de paginar: es la cantidad de resultados que
    # coinciden con los filtros, no la cantidad que se muestra en esta página.
    total_resultados = productos.count()

    # ---- Paginación ----
    paginador = Paginator(productos, PRODUCTOS_POR_PAGINA)
    # get_page() maneja por sí solo los casos borde: número inválido, página
    # fuera de rango o parámetro ausente. Nunca lanza excepción.
    pagina = paginador.get_page(request.GET.get("page"))

    # El rango de páginas se calcula acá y no en el template porque los
    # templates de Django no permiten llamar métodos con argumentos: solo
    # acceden a atributos o a métodos sin parámetros.
    #
    # get_elided_page_range acorta la lista cuando hay muchas páginas: en lugar
    # de imprimir 40 números, muestra los cercanos a la página actual y
    # reemplaza el resto por puntos suspensivos.
    rango_paginas = paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1)

    # ---- Opciones de los desplegables ----
    # Se construyen a partir de los valores que realmente existen en el
    # inventario, para no ofrecer filtros que devolverían cero resultados.
    # values_list(flat=True) devuelve una lista simple en lugar de tuplas.
    base = ProductoEmpaquetado.objects.filter(activo=True)
    opciones = {
        "marcas": base.exclude(marca="")
        .values_list("marca", flat=True)
        .distinct()
        .order_by("marca"),
        "modelos": base.exclude(modelo="")
        .values_list("modelo", flat=True)
        .distinct()
        .order_by("modelo"),
        "categorias": base.exclude(categoria="")
        .values_list("categoria", flat=True)
        .distinct()
        .order_by("categoria"),
        "tamanos": base.exclude(tamano="")
        .values_list("tamano", flat=True)
        .distinct()
        .order_by("tamano"),
        # Las opciones de estado salen del propio modelo: si mañana se agrega un
        # estado nuevo, el desplegable lo incorpora sin tocar la vista.
        "estados": ProductoEmpaquetado.Estado.choices,
    }

    # ---- Preservación de filtros al paginar ----
    # Al pasar de página hay que conservar los filtros activos. Se copia el
    # querystring y se quita "page", para poder concatenar el número nuevo sin
    # que queden dos parámetros "page" en la URL.
    parametros = request.GET.copy()
    parametros.pop("page", None)
    querystring = parametros.urlencode()

    contexto = {
        "productos": pagina,
        "pagina": pagina,
        "rango_paginas": rango_paginas,
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": total_resultados,
        "querystring": querystring,
        # Los filtros aplicados se devuelven al template para que los controles
        # conserven lo que el usuario había seleccionado tras recargar.
        "filtros": {
            "tipo": tipo,
            "marca": marca,
            "modelo": modelo,
            "categoria": categoria,
            "tamano": tamano,
            "estado": estado,
            "q": busqueda,
            "campo": campo_busqueda,
        },
        **opciones,
    }

    return render(request, "inventario/inventario.html", contexto)
