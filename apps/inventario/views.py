"""
Vistas del módulo de Inventario — Gestión Gama.
"""

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render

from .models import (
    FormulaCalculo,
    ProductoBase,
    ProductoEmpaquetado,
    ProductoFraccionado,
)

# Cantidad de productos por página. Se pagina en lugar de traer todo el
# inventario de una vez porque el RNF-09 exige tiempos de respuesta por debajo
# de 5 segundos, y una tabla con cientos de filas degrada tanto la consulta como
# el renderizado en el navegador.
PRODUCTOS_POR_PAGINA = 15

# Pantalla completa y fragmento de la tabla. La vista devuelve uno u otro según
# de dónde venga la petición.
PLANTILLA_COMPLETA = "inventario/inventario.html"
PLANTILLA_FRAGMENTO = "inventario/partials/_tabla_productos.html"


def _aplicar_filtros(queryset, filtros):
    """
    Aplica los filtros comunes a un queryset de productos.

    Se factoriza en una función aparte porque la lógica es idéntica para
    empaquetados y fraccionados: ambos modelos heredan los mismos campos de
    ProductoBase. Duplicarla abriría la puerta a que un filtro se corrija en un
    tipo y no en el otro.
    """
    if filtros["marca"]:
        queryset = queryset.filter(marca=filtros["marca"])
    if filtros["modelo"]:
        queryset = queryset.filter(modelo=filtros["modelo"])
    if filtros["categoria"]:
        queryset = queryset.filter(categoria=filtros["categoria"])
    if filtros["tamano"]:
        queryset = queryset.filter(tamano=filtros["tamano"])

    # El estado es un campo indexado en la base, por lo que filtrar por él es
    # una consulta directa. Esa es una de las ventajas de haberlo almacenado en
    # lugar de calcularlo al vuelo (RF-03).
    if filtros["estado"] in ProductoBase.Estado.values:
        queryset = queryset.filter(estado=filtros["estado"])

    # icontains hace una coincidencia parcial e insensible a mayúsculas, que es
    # lo que espera alguien buscando en un mostrador: escribir "marti" debe
    # encontrar "Martillo carpintero 500 g".
    if filtros["q"]:
        if filtros["campo"] == "codigo":
            queryset = queryset.filter(codigo__icontains=filtros["q"])
        else:
            queryset = queryset.filter(nombre__icontains=filtros["q"])

    return queryset


def _querystring_sin_pagina(request):
    """
    Devuelve los parámetros GET actuales sin el número de página.

    Se usa para construir los enlaces de paginación conservando los filtros
    aplicados, sin que queden dos parámetros "page" en la misma URL.
    """
    parametros = request.GET.copy()
    parametros.pop("page", None)
    return parametros.urlencode()


@login_required
def inventario(request):
    """
    Pantalla principal del inventario (CU-07: Consultar inventario).

    Recupera los productos empaquetados y fraccionados aplicando los filtros que
    llegan por GET, los combina, los pagina y los entrega al template.

    Filtros soportados (RF-05):
        tipo       - todos / empaquetado / fraccionado
        marca      - coincidencia exacta
        modelo     - coincidencia exacta
        categoria  - coincidencia exacta
        tamano     - coincidencia exacta
        estado     - sin_stock / bajo_stock / stock_ideal
        q          - texto libre
        campo      - sobre qué campo buscar: nombre o codigo

    RESPUESTA SEGÚN EL ORIGEN DE LA PETICIÓN

    La vista atiende dos casos con el mismo código:

      - Carga normal de la pantalla -> devuelve el template completo.
      - Petición de HTMX (al filtrar, buscar o cambiar de página) -> devuelve
        solo el fragmento de la tabla, que el navegador inserta en lugar del
        anterior sin recargar la página.

    Se distingue con request.htmx, que provee el middleware de django-htmx
    leyendo la cabecera HX-Request. Resolverlo en una sola vista y no en dos
    evita duplicar toda la lógica de filtrado.

    Los filtros viajan por GET y no por POST de forma deliberada: así el estado
    de la búsqueda queda en la URL, y el usuario puede guardarla, compartirla o
    recargar la página sin perder lo que había filtrado.
    """

    # ---- Lectura de los parámetros ----
    # .strip() elimina espacios accidentales al inicio o final, que de otro modo
    # harían fallar una coincidencia exacta.
    filtros = {
        "tipo": request.GET.get("tipo", "todos"),
        "marca": request.GET.get("marca", "").strip(),
        "modelo": request.GET.get("modelo", "").strip(),
        "categoria": request.GET.get("categoria", "").strip(),
        "tamano": request.GET.get("tamano", "").strip(),
        "estado": request.GET.get("estado", "").strip(),
        "q": request.GET.get("q", "").strip(),
        "campo": request.GET.get("campo", "nombre"),
    }

    tipo = filtros["tipo"]

    empaquetados = []
    fraccionados = []

    # Solo productos activos: los dados de baja (soft delete) siguen en la base
    # para no romper el historial de ventas, pero no deben aparecer en pantalla.
    if tipo in ("todos", "empaquetado"):
        empaquetados = _aplicar_filtros(
            ProductoEmpaquetado.objects.filter(activo=True),
            filtros,
        )

    if tipo in ("todos", "fraccionado"):
        # select_related trae el paquete de origen en la misma consulta. Sin
        # esto, el template haría una consulta adicional por cada fraccionado al
        # acceder a los datos del paquete (problema N+1).
        fraccionados = _aplicar_filtros(
            ProductoFraccionado.objects.filter(activo=True).select_related("paquete_origen"),
            filtros,
        )

    # ---- Combinación de ambos tipos ----
    #
    # Son dos modelos distintos con tablas separadas, así que no se pueden unir
    # en un único queryset. Se materializan en listas de Python y se ordenan por
    # nombre para que la tabla se lea de forma continua.
    #
    # La contrapartida es que la paginación deja de ocurrir en la base de datos:
    # se traen todos los productos que coinciden con los filtros y se recorta en
    # memoria. Para el volumen de una ferretería (cientos de productos, no
    # millones) el costo es despreciable, y a cambio se evita la complejidad de
    # una unión SQL entre dos tablas con columnas distintas.
    productos = list(empaquetados) + list(fraccionados)
    productos.sort(key=lambda p: p.nombre.lower())

    total_resultados = len(productos)

    # ---- Paginación ----
    paginador = Paginator(productos, PRODUCTOS_POR_PAGINA)
    # get_page() maneja por sí solo los casos borde: número inválido, página
    # fuera de rango o parámetro ausente. Nunca lanza excepción.
    pagina = paginador.get_page(request.GET.get("page"))

    # El rango de páginas se calcula acá y no en el template porque los
    # templates de Django no permiten llamar métodos con argumentos: solo
    # acceden a atributos o a métodos sin parámetros.
    rango_paginas = paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1)

    contexto = {
        "productos": pagina,
        "pagina": pagina,
        "rango_paginas": rango_paginas,
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": total_resultados,
        # Los filtros aplicados se devuelven al template para que los controles
        # conserven lo que el usuario había seleccionado tras recargar.
        "filtros": filtros,
        "querystring": _querystring_sin_pagina(request),
    }

    # ---- Respuesta parcial para HTMX ----
    #
    # Se corta acá antes de construir las opciones de los desplegables: esos
    # datos solo los usa la pantalla completa, y calcularlos en cada tecla
    # escrita en el buscador sería trabajo desperdiciado.
    if request.htmx:
        return render(request, PLANTILLA_FRAGMENTO, contexto)

    # ---- Opciones de los desplegables ----
    # Se construyen a partir de los valores que realmente existen en el
    # inventario, para no ofrecer filtros que devolverían cero resultados.
    base_e = ProductoEmpaquetado.objects.filter(activo=True)
    base_f = ProductoFraccionado.objects.filter(activo=True)

    def _valores_unicos(campo):
        """Devuelve los valores distintos de un campo en ambos modelos."""
        valores = set(base_e.exclude(**{campo: ""}).values_list(campo, flat=True))
        valores |= set(base_f.exclude(**{campo: ""}).values_list(campo, flat=True))
        return sorted(valores)

    contexto.update(
        {
            "marcas": _valores_unicos("marca"),
            "modelos": _valores_unicos("modelo"),
            "categorias": _valores_unicos("categoria"),
            "tamanos": _valores_unicos("tamano"),
            # Las opciones de estado salen del propio modelo: si mañana se
            # agrega un estado nuevo, el desplegable lo incorpora sin tocar
            # la vista.
            "estados": ProductoBase.Estado.choices,
            # Fórmula vigente, para mostrarla en el panel superior (CU-08).
            "formula": FormulaCalculo.obtener(),
        }
    )

    return render(request, PLANTILLA_COMPLETA, contexto)
