import json
from datetime import date
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.descuentos.servicios import descontar_de_lotes, mejor_descuento
from apps.inventario.models import Producto

from .models import ItemVenta, Venta

Usuario = get_user_model()

# Cantidad de ventas por página. Se pagina en lugar de traer todo el historial
# de una vez porque el RNF-09 exige tiempos de respuesta por debajo de 5
# segundos, y el listado de ventas crece indefinidamente con el uso.
VENTAS_POR_PAGINA = 15

PLANTILLA_COMPLETA = "ventas/ventas.html"
PLANTILLA_FRAGMENTO = "ventas/partials/_tabla_ventas.html"
PLANTILLA_DETALLE = "ventas/partials/_modal_detalle_venta.html"
PLANTILLA_REGISTRAR = "ventas/partials/_modal_registrar_venta.html"
PLANTILLA_CANCELAR = "ventas/partials/_modal_cancelar_venta.html"
PLANTILLA_CONFIRMAR = "ventas/partials/_modal_confirmar_venta.html"

CIEN = Decimal("100")
CENTAVOS = Decimal("0.01")


def _aplicar_filtros(consulta, filtros):
    """
    Aplica los filtros al listado de ventas (RF-14).

    Ahora trabaja sobre un queryset y no sobre una lista: cada condición se
    traduce a SQL y la base resuelve el filtrado.

    La diferencia importa cuando el historial crece. Filtrar en Python obligaba
    a traer todas las ventas a memoria para descartar la mayoría; con un
    queryset, la base devuelve solo las que corresponden.
    """
    if filtros["estado"] in Venta.Estado.values:
        consulta = consulta.filter(estado=filtros["estado"])

    if filtros["cajero"].isdigit():
        consulta = consulta.filter(cajero_id=filtros["cajero"])

    if filtros["metodo_pago"] in Venta.MetodoPago.values:
        consulta = consulta.filter(metodo_pago=filtros["metodo_pago"])

    # La fecha llega como texto ISO desde un campo de tipo date. Se compara solo
    # el día, ignorando la hora: quien filtra por una fecha quiere todas las
    # ventas de esa jornada.
    if filtros["fecha"]:
        try:
            dia = date.fromisoformat(filtros["fecha"])
            consulta = consulta.filter(fecha__date=dia)
        except ValueError:
            # Fecha mal formada: se ignora el filtro en lugar de fallar. Puede
            # llegar así solo si alguien manipula la URL a mano.
            pass

    # La búsqueda cubre únicamente el código de venta: es el dato que figura en
    # el comprobante que el cliente trae al mostrador.
    if filtros["q"]:
        consulta = consulta.filter(codigo__icontains=filtros["q"])

    return consulta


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

    Filtros soportados (RF-14):
        estado       - todas / exitosa / anulada
        cajero       - usuario que registró la venta
        fecha        - día específico
        metodo_pago  - efectivo / mercadopago
        q            - código de venta

    Igual que en inventario, la vista atiende dos casos con el mismo código:
    una carga normal devuelve la pantalla completa, y una petición de HTMX
    devuelve solo el fragmento de la tabla.
    """
    filtros = {
        "estado": request.GET.get("estado", "todas"),
        "cajero": request.GET.get("cajero", "").strip(),
        "fecha": request.GET.get("fecha", "").strip(),
        "metodo_pago": request.GET.get("metodo_pago", "").strip(),
        "q": request.GET.get("q", "").strip(),
    }

    # select_related trae el cajero en la misma consulta: sin él, mostrar su
    # nombre costaría una consulta por fila del listado.
    consulta = _aplicar_filtros(Venta.objects.select_related("cajero"), filtros)

    total_resultados = consulta.count()

    paginador = Paginator(consulta, VENTAS_POR_PAGINA)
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
            # Los cajeros son los usuarios que efectivamente registraron alguna
            # venta, no todos los del sistema: ofrecer en el filtro a alguien
            # que nunca vendió daría siempre cero resultados.
            "cajeros": Usuario.objects.filter(ventas__isnull=False)
            .distinct()
            .order_by("first_name"),
            "estados": Venta.Estado.choices,
            "metodos_pago": Venta.MetodoPago.choices,
        }
    )

    return render(request, PLANTILLA_COMPLETA, contexto)


@login_required
def detalle_venta(request, pk):
    """
    Muestra el detalle de una venta con su lista de productos (CU-38).

    prefetch_related trae los ítems en una segunda consulta en lugar de una por
    renglón: una venta de quince productos pasaría de dieciséis consultas a
    dos.
    """
    venta = get_object_or_404(
        Venta.objects.select_related("cajero").prefetch_related("items"),
        pk=pk,
    )

    return render(request, PLANTILLA_DETALLE, {"venta": venta})


def _buscar_por_codigo(codigo):
    """
    Encuentra un producto activo por su código.

    Con Producto como tabla real, basta una consulta: antes había que probar en
    los dos modelos por separado y devolver además cuál había respondido.

    Los códigos son únicos en todo el sistema, así que al escanear uno el
    sistema encuentra exactamente un producto.
    """
    return Producto.objects.filter(codigo__iexact=codigo.strip().upper(), activo=True).first()


@login_required
def buscar_por_codigo(request):
    """
    Devuelve los datos de un producto para agregarlo a la venta.

    Responde JSON y no HTML porque el navegador necesita los números para
    calcular los totales de la tabla, no un fragmento para insertar. Devolver
    marcado obligaría a extraer los valores del propio HTML, que es frágil.

    El descuento se resuelve acá y no en el navegador: la regla de cuál aplicar
    combina tres modelos con condiciones de fecha y de stock, y duplicarla en
    JavaScript garantizaría que las dos versiones se separaran con el tiempo.
    """
    codigo = request.GET.get("codigo", "")

    if not codigo.strip():
        return JsonResponse({"encontrado": False, "error": "Ingrese un código."})

    producto = _buscar_por_codigo(codigo)

    if producto is None:
        return JsonResponse(
            {
                "encontrado": False,
                "error": (
                    f"No se encontró ningún producto con el código " f"{codigo.strip().upper()}."
                ),
            }
        )

    if producto.precio_venta is None:
        return JsonResponse(
            {
                "encontrado": False,
                "error": f"{producto.nombre} no tiene precio de venta cargado.",
            }
        )

    return JsonResponse(
        {
            "encontrado": True,
            "codigo": producto.codigo,
            "nombre": producto.nombre,
            "tipo": producto.tipo,
            "tipo_display": producto.tipo_display,
            # Los importes viajan como texto para no perder precisión: JSON usa
            # números de punto flotante, y 2240.15 puede convertirse en
            # 2240.1499999 al deserializarse.
            "precio": str(producto.precio_venta),
            "descuento": mejor_descuento(producto),
            "stock": int(producto.cantidad_stock),
        }
    )


@login_required
def registrar_venta(request):
    """
    Muestra la pantalla de registro de venta (CU-36).

    La venta no existe como registro hasta que se confirma. Todo lo que el
    cajero carga vive en el navegador: crear el registro al abrir la pantalla
    dejaría ventas a medio llenar cada vez que alguien se arrepiente.
    """
    return render(
        request,
        PLANTILLA_REGISTRAR,
        {"metodos_pago": Venta.MetodoPago.choices},
    )


def _leer_items(crudo):
    """
    Convierte el JSON de la tabla en una lista de renglones validados.

    Cada entrada debe resolver a un producto existente con stock suficiente.
    Los precios y descuentos se vuelven a consultar en lugar de confiar en los
    que envió el navegador: son la base del monto que se va a cobrar, y llegan
    en un campo que puede alterarse antes de enviarse.

    Returns:
        tuple: (renglones, error). Si hay error, renglones viene vacía.
    """
    if not crudo:
        return [], "Agregue al menos un producto a la venta."

    try:
        datos = json.loads(crudo)
    except json.JSONDecodeError:
        return [], "Los productos cargados no tienen un formato válido."

    if not isinstance(datos, list) or not datos:
        return [], "Agregue al menos un producto a la venta."

    renglones = []

    for entrada in datos:
        if not isinstance(entrada, dict):
            return [], "Uno de los productos no tiene un formato válido."

        producto = _buscar_por_codigo(entrada.get("codigo", ""))

        if producto is None:
            return [], (f"El producto {entrada.get('codigo', '')} ya no está disponible.")

        try:
            cantidad = int(entrada.get("cantidad", 0))
        except (ValueError, TypeError):
            return [], f"La cantidad de {producto.nombre} no es válida."

        if cantidad < 1:
            return [], f"La cantidad de {producto.nombre} debe ser al menos 1."

        # El stock se verifica acá y no solo al descontar: es preferible
        # rechazar la venta entera antes de tocar nada, a descubrir a mitad del
        # proceso que faltan unidades y tener que revertir.
        if cantidad > producto.cantidad_stock:
            return [], (
                f"No hay stock suficiente de {producto.nombre}: "
                f"quedan {int(producto.cantidad_stock)} unidades."
            )

        precio = producto.precio_venta
        porcentaje = mejor_descuento(producto)

        subtotal = (precio * cantidad).quantize(CENTAVOS)
        factor = (CIEN - porcentaje) / CIEN
        total = (precio * factor * cantidad).quantize(CENTAVOS)

        renglones.append(
            {
                "producto": producto,
                "cantidad": cantidad,
                "precio": precio,
                "porcentaje": porcentaje,
                "subtotal": subtotal,
                "descuento_monto": subtotal - total,
                "total": total,
            }
        )

    return renglones, None


@login_required
@require_POST
def confirmar_venta(request):
    """
    Valida la venta y pide confirmación (CU-36, paso 2).

    Todo se revalida contra la base: los precios, los descuentos y el stock. Es
    el momento en que se detecta si otro cajero vendió las últimas unidades
    mientras este armaba su comprobante.

    Si algo falla, se devuelve la pantalla de carga con el aviso en lugar de un
    error genérico: el cajero tiene al cliente delante y necesita saber qué
    corregir, no que algo salió mal.
    """
    crudo = request.POST.get("items", "")
    metodo = request.POST.get("metodo_pago", "")
    comentarios = request.POST.get("comentarios", "")

    renglones, error = _leer_items(crudo)

    if error is None and metodo not in Venta.MetodoPago.values:
        error = "Seleccione el método de pago."

    # Por ahora solo el efectivo está implementado. Mercado Pago requiere el
    # circuito de pago externo, que se incorpora más adelante.
    if error is None and metodo != Venta.MetodoPago.EFECTIVO:
        error = "Por el momento solo se puede registrar el cobro en efectivo."

    if error is not None:
        return render(
            request,
            PLANTILLA_REGISTRAR,
            {
                "metodos_pago": Venta.MetodoPago.choices,
                "items": crudo,
                "metodo_pago": metodo,
                "comentarios": comentarios,
                "error": error,
            },
        )

    subtotal = sum(r["subtotal"] for r in renglones)
    descuento_total = sum(r["descuento_monto"] for r in renglones)
    total = sum(r["total"] for r in renglones)

    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "renglones": renglones,
            "subtotal": subtotal,
            "descuento_total": descuento_total,
            "total": total,
            "metodo_display": dict(Venta.MetodoPago.choices)[metodo],
            "datos": {
                "items": crudo,
                "metodo_pago": metodo,
                "comentarios": comentarios,
            }.items(),
            "url_aplicar": reverse("ventas:aplicar_venta"),
            "url_volver": reverse("ventas:volver_registrar_venta"),
        },
    )


@login_required
@require_POST
def aplicar_venta(request):
    """
    Registra la venta y descuenta el stock (CU-36, paso 3).

    TODO OCURRE DENTRO DE UNA TRANSACCIÓN

    La venta, sus ítems y el descuento de stock forman una sola operación: o se
    aplican todos o ninguno. Sin eso, una falla a mitad de camino podría dejar
    stock descontado sin venta registrada, o una venta sin su mercadería
    reservada.

    Los datos se revalidan una vez más. Entre la confirmación y este envío pudo
    haber pasado un tiempo, y en ese lapso otro cajero pudo haber vendido las
    últimas unidades.
    """
    crudo = request.POST.get("items", "")
    metodo = request.POST.get("metodo_pago", "")
    comentarios = request.POST.get("comentarios", "").strip()

    renglones, error = _leer_items(crudo)

    if error is not None:
        return render(
            request,
            PLANTILLA_REGISTRAR,
            {
                "metodos_pago": Venta.MetodoPago.choices,
                "items": crudo,
                "metodo_pago": metodo,
                "comentarios": comentarios,
                "error": error,
            },
        )

    with transaction.atomic():
        venta = Venta.objects.create(
            cajero=request.user,
            metodo_pago=metodo,
            comentarios=comentarios,
            subtotal=sum(r["subtotal"] for r in renglones),
            descuento_total=sum(r["descuento_monto"] for r in renglones),
            total=sum(r["total"] for r in renglones),
        )

        ganancia_total = Decimal("0")

        for renglon in renglones:
            producto = renglon["producto"]

            # El costo unitario se copia acá: permite calcular la ganancia real
            # de esta venta aunque el precio de compra cambie después.
            costo = _costo_unitario(producto)

            ItemVenta.objects.create(
                venta=venta,
                producto=producto,
                nombre=producto.nombre,
                codigo=producto.codigo,
                tipo=producto.tipo,
                cantidad=renglon["cantidad"],
                precio_unitario=renglon["precio"],
                porcentaje_descuento=renglon["porcentaje"],
                costo_unitario=costo,
                subtotal=renglon["subtotal"],
                descuento_monto=renglon["descuento_monto"],
                total=renglon["total"],
            )

            if costo is not None:
                ganancia_total += renglon["total"] - (costo * renglon["cantidad"])

            # ---- Descuento de stock ----
            #
            # Se opera sobre la instancia concreta: el save() del empaquetado
            # propaga el precio al fraccionado, y el del padre no lo haría.
            concreto = producto.concreto
            concreto.cantidad_stock -= renglon["cantidad"]
            concreto.save()

            descontar_de_lotes(producto, renglon["cantidad"])

        if ganancia_total >= 0:
            venta.ganancias = ganancia_total.quantize(CENTAVOS)
            venta.perdidas = Decimal("0")
        else:
            venta.ganancias = Decimal("0")
            # abs() porque las pérdidas se expresan como monto positivo: es lo
            # que el negocio dejó de percibir, no una cantidad bajo cero.
            venta.perdidas = abs(ganancia_total).quantize(CENTAVOS)

        venta.save(update_fields=["ganancias", "perdidas"])

    messages.success(
        request,
        f"Se registró la venta {venta.codigo} por $ {venta.total}.",
    )

    respuesta = HttpResponse(status=204)
    respuesta["HX-Redirect"] = reverse("ventas:ventas")
    return respuesta


def _costo_unitario(producto):
    """
    Costo de reponer una unidad del producto.

    Se opera sobre la instancia concreta porque el cálculo difiere: el
    empaquetado tiene precio de compra propio, y el fraccionado lo deriva de su
    paquete dividiendo por el contenido.

    Devuelve None si el producto no tiene precio de compra cargado, caso en el
    que la ganancia de ese renglón no puede calcularse.
    """
    concreto = producto.concreto

    if hasattr(concreto, "precio_compra"):
        return concreto.precio_compra

    if hasattr(concreto, "calcular_precio_compra"):
        return concreto.calcular_precio_compra()

    return None


# ##############################################################################
# CANCELACIÓN
# ##############################################################################


@login_required
@require_POST
def confirmar_cancelar_venta(request):
    """
    Pide confirmación antes de descartar una venta en curso.

    Es la única cancelación del sistema que pregunta. El cajero pudo haber
    cargado quince productos con el cliente esperando, y perder eso por un clic
    mal dado significa rehacer el trabajo delante de alguien que espera.
    """
    datos = {
        "items": request.POST.get("items", ""),
        "metodo_pago": request.POST.get("metodo_pago", ""),
        "comentarios": request.POST.get("comentarios", ""),
    }

    return render(
        request,
        PLANTILLA_CANCELAR,
        {
            "datos": datos.items(),
            "url_volver": reverse("ventas:volver_registrar_venta"),
        },
    )


@login_required
@require_POST
def volver_registrar_venta(request):
    """
    Regresa a la pantalla de registro conservando lo cargado.

    Lo usan tanto el botón de negarse a cancelar como el de volver desde la
    confirmación de la venta.
    """
    return render(
        request,
        PLANTILLA_REGISTRAR,
        {
            "metodos_pago": Venta.MetodoPago.choices,
            "items": request.POST.get("items", ""),
            "metodo_pago": request.POST.get("metodo_pago", ""),
            "comentarios": request.POST.get("comentarios", ""),
        },
    )


@login_required
@require_POST
def descartar_venta(request):
    """
    Descarta la venta en curso y cierra la pantalla.

    No hay nada que borrar de la base: la venta nunca llegó a existir como
    registro.
    """
    respuesta = HttpResponse(status=204)
    respuesta["HX-Redirect"] = reverse("ventas:ventas")
    return respuesta
