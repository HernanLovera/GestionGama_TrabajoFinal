from datetime import date, datetime
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import render

Usuario = get_user_model()

# Cantidad de ventas por página. Se pagina en lugar de traer todo el historial
# de una vez porque el RNF-09 exige tiempos de respuesta por debajo de 5
# segundos, y el listado de ventas crece indefinidamente con el uso.
VENTAS_POR_PAGINA = 15

PLANTILLA_COMPLETA = "ventas/ventas.html"
PLANTILLA_FRAGMENTO = "ventas/partials/_tabla_ventas.html"
PLANTILLA_DETALLE = "ventas/partials/_modal_detalle_venta.html"

# Estados posibles de una venta (RF-12). Se declaran acá de forma provisional;
# al crear el modelo Venta pasarán a ser un TextChoices dentro de él.
ESTADOS = [
    ("exitosa", "Exitosa"),
    ("anulada", "Anulada"),
]

# Métodos de pago aceptados (RF-11, RNF-14).
METODOS_PAGO = [
    ("efectivo", "Efectivo"),
    ("mercadopago", "Mercado Pago"),
]


# ----------------------------------------------------------------------------
# DATOS DE EJEMPLO
#
# Se reemplazarán por consultas al modelo Venta. La estructura es la definitiva:
# cada venta tiene sus totales, su estado, su método de pago, sus notas y la
# lista de ítems que la componen.
# ----------------------------------------------------------------------------
VENTAS_EJEMPLO = [
    {
        "pk": 1,
        "codigo": "VTA-0231",
        "fecha": datetime(2026, 8, 24, 11, 42),
        "cajero": "Gama Admin",
        "total": Decimal("47850.00"),
        "estado": "exitosa",
        "estado_display": "Exitosa",
        "ganancias": Decimal("26400.00"),
        "perdidas": Decimal("0.00"),
        "metodo_pago": "mercadopago",
        "metodo_pago_display": "Mercado Pago",
        "notas_venta": "Cliente solicitó factura A.",
        "notas_anulacion": "",
        "cliente": "Roberto Giménez",
        "dni_cliente": "28.455.109",
        "items": [
            {
                "nombre": "Martillo carpintero 500 g",
                "codigo": "HRM-0001",
                "cantidad": 1,
                "precio": Decimal("18400.00"),
                "descuento": Decimal("0.00"),
                "total": Decimal("18400.00"),
            },
            {
                "nombre": "Caja de tornillos 6x40 mm",
                "codigo": "FIJ-0014",
                "cantidad": 2,
                "precio": Decimal("7250.00"),
                "descuento": Decimal("0.00"),
                "total": Decimal("14500.00"),
            },
            {
                "nombre": "Latex interior 4 L",
                "codigo": "PIN-0031",
                "cantidad": 1,
                "precio": Decimal("32900.00"),
                "descuento": Decimal("17950.00"),
                "total": Decimal("14950.00"),
            },
        ],
    },
    {
        "pk": 2,
        "codigo": "VTA-0230",
        "fecha": datetime(2026, 8, 24, 10, 15),
        "cajero": "Gama Admin",
        "total": Decimal("3800.00"),
        "estado": "exitosa",
        "estado_display": "Exitosa",
        "ganancias": Decimal("2090.00"),
        "perdidas": Decimal("0.00"),
        "metodo_pago": "efectivo",
        "metodo_pago_display": "Efectivo",
        "notas_venta": "",
        "notas_anulacion": "",
        "cliente": "",
        "dni_cliente": "",
        "items": [
            {
                "nombre": "Tornillo 6x40 mm - a granel",
                "codigo": "FIJ-0014-F",
                "cantidad": 40,
                "precio": Decimal("95.00"),
                "descuento": Decimal("0.00"),
                "total": Decimal("3800.00"),
            },
        ],
    },
    {
        "pk": 3,
        "codigo": "VTA-0229",
        "fecha": datetime(2026, 8, 23, 17, 3),
        "cajero": "Gama Admin",
        "total": Decimal("65043.00"),
        "estado": "anulada",
        "estado_display": "Anulada",
        "ganancias": Decimal("0.00"),
        "perdidas": Decimal("35700.00"),
        "metodo_pago": "mercadopago",
        "metodo_pago_display": "Mercado Pago",
        "notas_venta": "Venta mostrador.",
        "notas_anulacion": "Reembolso: el cliente devolvió el producto por falla de fábrica.",
        "cliente": "Silvina Ayala",
        "dni_cliente": "35.702.884",
        "items": [
            {
                "nombre": "Alicate de corte 7 pulgadas",
                "codigo": "HRM-0008",
                "cantidad": 3,
                "precio": Decimal("21681.00"),
                "descuento": Decimal("0.00"),
                "total": Decimal("65043.00"),
            },
        ],
    },
    {
        "pk": 4,
        "codigo": "VTA-0228",
        "fecha": datetime(2026, 8, 23, 9, 27),
        "cajero": "Gama Admin",
        "total": Decimal("12480.00"),
        "estado": "exitosa",
        "estado_display": "Exitosa",
        "ganancias": Decimal("6860.00"),
        "perdidas": Decimal("0.00"),
        "metodo_pago": "efectivo",
        "metodo_pago_display": "Efectivo",
        "notas_venta": "",
        "notas_anulacion": "",
        "cliente": "",
        "dni_cliente": "",
        "items": [
            {
                "nombre": "Cinta aisladora 20 m",
                "codigo": "ELE-0027",
                "cantidad": 4,
                "precio": Decimal("3120.00"),
                "descuento": Decimal("0.00"),
                "total": Decimal("12480.00"),
            },
        ],
    },
]


def _aplicar_filtros(ventas, filtros):
    """
    Aplica los filtros al listado de ventas.

    Trabaja sobre una lista de Python porque los datos son de ejemplo. Al
    implementar el modelo Venta, cada bloque pasará a ser un .filter() sobre el
    queryset, con la misma lógica: son las mismas condiciones expresadas de otra
    forma.
    """
    resultado = list(ventas)

    # Estado de la venta: exitosa o anulada (RF-12).
    if filtros["estado"] in ("exitosa", "anulada"):
        resultado = [v for v in resultado if v["estado"] == filtros["estado"]]

    if filtros["cajero"]:
        resultado = [v for v in resultado if v["cajero"] == filtros["cajero"]]

    if filtros["metodo_pago"]:
        resultado = [v for v in resultado if v["metodo_pago"] == filtros["metodo_pago"]]

    # La fecha llega como texto en formato ISO desde un campo de tipo date. Se
    # compara solo el día, ignorando la hora: quien filtra por una fecha quiere
    # todas las ventas de esa jornada.
    if filtros["fecha"]:
        try:
            dia = date.fromisoformat(filtros["fecha"])
            resultado = [v for v in resultado if v["fecha"].date() == dia]
        except ValueError:
            # Fecha mal formada: se ignora el filtro en lugar de fallar. Puede
            # llegar así solo si alguien manipula la URL a mano.
            pass

    # La búsqueda por texto cubre únicamente el código de venta: es el dato que
    # figura en el comprobante que el cliente trae al mostrador.
    if filtros["q"]:
        termino = filtros["q"].lower()
        resultado = [v for v in resultado if termino in v["codigo"].lower()]

    return resultado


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
def ventas(request):
    """
    Pantalla principal de ventas (CU-38: Consultar ventas).

    Recupera las ventas aplicando los filtros que llegan por GET, las pagina y
    las entrega al template.

    Filtros soportados (RF-14):
        estado       - todas / exitosa / anulada
        cajero       - usuario que registró la venta
        fecha        - día específico
        metodo_pago  - efectivo / mercadopago
        q            - código de venta

    Igual que en inventario, la vista atiende dos casos con el mismo código: una
    carga normal devuelve la pantalla completa, y una petición de HTMX devuelve
    solo el fragmento de la tabla.
    """

    filtros = {
        "estado": request.GET.get("estado", "todas"),
        "cajero": request.GET.get("cajero", "").strip(),
        "fecha": request.GET.get("fecha", "").strip(),
        "metodo_pago": request.GET.get("metodo_pago", "").strip(),
        "q": request.GET.get("q", "").strip(),
    }

    lista = _aplicar_filtros(VENTAS_EJEMPLO, filtros)

    # Orden descendente por fecha: lo primero que interesa es lo más reciente.
    # Al implementar el modelo, será un order_by("-fecha") en la consulta.
    lista.sort(key=lambda v: v["fecha"], reverse=True)

    total_resultados = len(lista)

    paginador = Paginator(lista, VENTAS_POR_PAGINA)
    pagina = paginador.get_page(request.GET.get("page"))

    # El rango de páginas se calcula acá y no en el template porque los
    # templates de Django no permiten llamar métodos con argumentos.
    rango_paginas = paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1)

    contexto = {
        "ventas": pagina,
        "pagina": pagina,
        "rango_paginas": rango_paginas,
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": total_resultados,
        "filtros": filtros,
        "querystring": _querystring_sin_pagina(request),
    }

    if request.htmx:
        return render(request, PLANTILLA_FRAGMENTO, contexto)

    contexto.update(
        {
            # Los cajeros salen de los usuarios activos del sistema: son quienes
            # pueden registrar una venta.
            "cajeros": Usuario.objects.filter(is_active=True).order_by("first_name"),
            "estados": ESTADOS,
            "metodos_pago": METODOS_PAGO,
        }
    )

    return render(request, PLANTILLA_COMPLETA, contexto)


@login_required
def detalle_venta(request, pk):
    """
    Muestra el detalle de una venta con su lista de productos (CU-38).

    Devuelve solo el fragmento del modal: HTMX lo inserta sobre la pantalla sin
    recargarla.

    Al implementar el modelo, la búsqueda pasará a ser un get_object_or_404
    sobre Venta y los ítems se traerán con prefetch_related para evitar una
    consulta por producto.
    """
    venta = next((v for v in VENTAS_EJEMPLO if v["pk"] == pk), None)

    if venta is None:
        raise Http404("La venta solicitada no existe.")

    # El subtotal es la suma de los precios sin descuento; el descuento total,
    # la suma de las rebajas aplicadas. Se calculan acá y no en el template
    # porque los templates de Django no pueden hacer aritmética.
    subtotal = sum(item["precio"] * item["cantidad"] for item in venta["items"])
    descuento_total = sum(item["descuento"] for item in venta["items"])

    return render(
        request,
        PLANTILLA_DETALLE,
        {
            "venta": venta,
            "subtotal": subtotal,
            "descuento_total": descuento_total,
        },
    )
