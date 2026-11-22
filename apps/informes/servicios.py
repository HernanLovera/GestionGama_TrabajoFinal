"""
Cálculo de los datos del informe de ventas.

El informe se arma mes por mes: cada mes cuenta sus ventas y reservas, y un
período de varios meses suma los meses. Acá solo se leen las ventas, sus
renglones, el historial de descuentos y las reservas; no se guarda nada.
"""

from calendar import monthrange
from datetime import datetime, time, timedelta
from decimal import ROUND_HALF_UP, Decimal

from django.utils import timezone

from apps.inventario.models import CERO, Producto
from apps.ventas.models import HistorialDescuento, ItemVenta, Reserva, Venta


def datos_del_informe(desde, hasta):
    """
    Calcula los datos del informe de ventas del período.

    Recibe: el primer día del primer mes y el último día del último mes.
    Devuelve: un diccionario con los datos de cada mes (`meses`), el total del
    período (`total`), el del período anterior de igual cantidad de meses
    (`anterior`) y las variaciones contra él (`variaciones`); los productos
    vendidos (`productos`), con el total de descuentos aplicados
    (`ventas_con_descuento`) y su monto (`descuentos_otorgados`); los productos
    con mayor y menor facturación (`mayor_facturacion`, `menor_facturacion`);
    la facturación por categoría (`categorias`); si el período no tuvo
    operaciones (`sin_operaciones`), y las ventas y reservas que cuentan en el
    período (`ventas`, `reservas`), ordenadas por código.
    """
    meses = [_mes(primero, ultimo) for primero, ultimo in _meses_del_periodo(desde, hasta)]
    total = _sumar([mes for mes, _ in meses], desde, hasta)

    desde_anterior, hasta_anterior = _periodo_anterior(desde, len(meses))
    meses_anteriores = _meses_del_periodo(desde_anterior, hasta_anterior)
    anterior = _sumar(
        [_mes(primero, ultimo)[0] for primero, ultimo in meses_anteriores],
        desde_anterior,
        hasta_anterior,
    )

    # Una venta hecha en un mes y anulada en otro del período cuenta en los
    # dos, pero se vincula una sola vez.
    ventas, reservas, exitosas = {}, {}, set()
    for _, operaciones in meses:
        for venta in operaciones["exitosas"] + operaciones["anuladas"]:
            ventas[venta.pk] = venta
        for reserva in operaciones["reservas"]:
            reservas[reserva.pk] = reserva
        exitosas.update(venta.pk for venta in operaciones["exitosas"])

    productos, descuentos_otorgados = _productos(exitosas)
    restantes = sorted(
        productos[5:], key=lambda producto: (producto["facturado"], producto["nombre"])
    )

    return {
        "meses": [mes for mes, _ in meses],
        "total": total,
        "anterior": anterior,
        "variaciones": {
            "facturacion": _variacion(total["facturacion"], anterior["facturacion"]),
            "resultado_neto": _variacion(total["resultado_neto"], anterior["resultado_neto"]),
            "margen_bruto": (
                None
                if total["margen_bruto"] is None or anterior["margen_bruto"] is None
                else total["margen_bruto"] - anterior["margen_bruto"]
            ),
            "ventas_exitosas": _variacion(total["ventas_exitosas"], anterior["ventas_exitosas"]),
        },
        "productos": productos,
        "ventas_con_descuento": sum(producto["ventas_con_descuento"] for producto in productos),
        "descuentos_otorgados": descuentos_otorgados,
        "mayor_facturacion": productos[:5],
        "menor_facturacion": restantes[:5],
        "categorias": _categorias(exitosas, total["facturacion"]),
        "sin_operaciones": not ventas and not reservas,
        "ventas": sorted(ventas.values(), key=lambda venta: venta.cod_venta),
        "reservas": sorted(reservas.values(), key=lambda reserva: reserva.cod_reserva),
    }


def _meses_del_periodo(desde, hasta):
    """El primer y el último día de cada mes del período, en orden."""
    meses = []
    primero = desde.replace(day=1)
    while primero <= hasta:
        ultimo = primero.replace(day=monthrange(primero.year, primero.month)[1])
        meses.append((primero, ultimo))
        primero = ultimo + timedelta(days=1)
    return meses


def _periodo_anterior(desde, cantidad_de_meses):
    """El período de la misma cantidad de meses que termina el día antes de `desde`."""
    hasta = desde - timedelta(days=1)
    primero = hasta.replace(day=1)
    for _ in range(cantidad_de_meses - 1):
        primero = (primero - timedelta(days=1)).replace(day=1)
    return primero, hasta


def _comienzo(dia):
    """El día a las 00:00, en la hora del sistema (Argentina)."""
    return timezone.make_aware(datetime.combine(dia, time.min))


def _mes(primero, ultimo):
    """
    Los datos de un mes y las operaciones que cuentan en él.

    Exitosas: las ventas hechas en el mes, salvo las anuladas en el mismo mes.
    Anuladas: las anuladas en el mes, aunque se hayan hecho antes. Reservas:
    las confirmadas o anuladas en el mes, por su fecha de finalización.
    """
    inicio, fin = _comienzo(primero), _comienzo(ultimo + timedelta(days=1))
    anulada = Venta.Estado.ANULADA
    exitosas = list(
        Venta.objects.filter(fecha_hora__gte=inicio, fecha_hora__lt=fin).exclude(
            estado=anulada, fecha_hora_anulacion__lt=fin
        )
    )
    anuladas = list(
        Venta.objects.filter(
            estado=anulada, fecha_hora_anulacion__gte=inicio, fecha_hora_anulacion__lt=fin
        )
    )
    # Solo una reserva confirmada o anulada tiene fecha de finalización.
    reservas = list(
        Reserva.objects.filter(fecha_hora_finalizacion__gte=inicio, fecha_hora_finalizacion__lt=fin)
    )
    confirmadas = sum(1 for reserva in reservas if reserva.estado == Reserva.Estado.CONFIRMADA)

    # Una venta anulada que se hizo en un mes anterior ya sumó su ganancia (o
    # restó su pérdida) en su mes: al anularla se devuelve también eso.
    perdidas_anulaciones = sum(
        (
            venta.perdida_anulacion
            + (venta.ganancia - venta.perdida if venta.fecha_hora < inicio else CERO)
            for venta in anuladas
        ),
        CERO,
    )
    datos = {
        "desde": primero,
        "hasta": ultimo,
        "ventas_exitosas": len(exitosas),
        "ventas_anuladas": len(anuladas),
        "ventas_registradas": len(exitosas) + len(anuladas),
        "reservas_exitosas": confirmadas,
        "reservas_anuladas": len(reservas) - confirmadas,
        "reservas_registradas": len(reservas),
        "facturacion": sum((venta.precio_total for venta in exitosas), CERO),
        "ganancias": sum((venta.ganancia for venta in exitosas), CERO),
        "perdidas_bajo_costo": sum((venta.perdida for venta in exitosas), CERO),
        "perdidas_anulaciones": perdidas_anulaciones,
    }
    _completar(datos)
    operaciones = {"exitosas": exitosas, "anuladas": anuladas, "reservas": reservas}
    return datos, operaciones


def _sumar(meses, desde, hasta):
    """El total de varios meses: la suma de cada dato, con el margen sobre los totales."""
    total = {"desde": desde, "hasta": hasta}
    for clave in (
        "ventas_exitosas",
        "ventas_anuladas",
        "ventas_registradas",
        "reservas_exitosas",
        "reservas_anuladas",
        "reservas_registradas",
    ):
        total[clave] = sum(mes[clave] for mes in meses)
    for clave in ("facturacion", "ganancias", "perdidas_bajo_costo", "perdidas_anulaciones"):
        total[clave] = sum((mes[clave] for mes in meses), CERO)
    _completar(total)
    return total


def _completar(datos):
    """Agrega el resultado neto y el margen bruto (sin facturación, sin margen)."""
    bruto = datos["ganancias"] - datos["perdidas_bajo_costo"]
    datos["resultado_neto"] = bruto - datos["perdidas_anulaciones"]
    datos["margen_bruto"] = (
        _porcentaje(bruto / datos["facturacion"] * 100) if datos["facturacion"] else None
    )


def _porcentaje(valor):
    """Con un decimal, redondeado a la mitad lejos del 0."""
    return Decimal(valor).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def _variacion(actual, anterior):
    """
    El porcentaje de cambio contra el anterior, dividido por el anterior sin
    su signo (con un anterior negativo, una mejora da positivo). Con el
    anterior en 0 no se puede calcular.
    """
    if not anterior:
        return None
    return _porcentaje((Decimal(actual) - anterior) / abs(Decimal(anterior)) * 100)


def _categoria_principal(categoria, cache):
    """La categoría de primer nivel (la que no tiene padre)."""
    if categoria.pk not in cache:
        raiz = categoria
        while raiz.padre_id is not None:
            raiz = raiz.padre
        cache[categoria.pk] = raiz.nombre
    return cache[categoria.pk]


def _renglones(exitosas):
    """Los renglones de las ventas exitosas, de la más vieja a la más nueva."""
    return (
        ItemVenta.objects.filter(venta_id__in=exitosas)
        .select_related("producto__categoria", "venta")
        .order_by("venta__fecha_hora", "venta_id", "pk")
    )


def _productos(exitosas):
    """
    Una fila por producto vendido, de mayor a menor facturado (si empatan, por
    nombre), y el monto de los descuentos otorgados.

    El nombre es el del renglón de la última venta. Las ventas con descuento y
    el descuento promedio salen del historial de descuentos: una entrada por
    renglón con descuento, y el promedio ponderado por su cantidad.
    """
    categorias, filas = {}, {}
    descuentos_otorgados = CERO
    for item in _renglones(exitosas):
        producto = item.producto
        fila = filas.setdefault(
            producto.cod_producto,
            {
                "codigo": producto.cod_producto,
                "categoria": _categoria_principal(producto.categoria, categorias),
                "cantidad": Decimal("0"),
                "por_peso": producto.tipo_medicion == Producto.TipoMedicion.PESO,
                "ventas_con_descuento": 0,
                "descuento_promedio": None,
                "facturado": CERO,
            },
        )
        fila["nombre"] = item.nombre_producto
        fila["cantidad"] += item.cantidad
        fila["facturado"] += item.precio_total
        descuentos_otorgados += item.descuento_monto

    ponderados = {}
    for entrada in HistorialDescuento.objects.filter(venta_id__in=exitosas):
        suma, unidades = ponderados.get(entrada.cod_producto, (Decimal("0"), Decimal("0")))
        ponderados[entrada.cod_producto] = (
            suma + entrada.porcentaje_desc * entrada.cant_vendida,
            unidades + entrada.cant_vendida,
        )
        filas[entrada.cod_producto]["ventas_con_descuento"] += 1
    for codigo, (suma, unidades) in ponderados.items():
        filas[codigo]["descuento_promedio"] = _porcentaje(suma / unidades)

    productos = sorted(filas.values(), key=lambda fila: (-fila["facturado"], fila["nombre"]))
    return productos, descuentos_otorgados


def _categorias(exitosas, facturacion):
    """
    Una fila por categoría de primer nivel, de mayor a menor facturado (si
    empatan, por nombre). Los ítems cuentan cada producto una vez por venta.
    """
    cache, filas = {}, {}
    for item in _renglones(exitosas):
        nombre = _categoria_principal(item.producto.categoria, cache)
        fila = filas.setdefault(nombre, {"nombre": nombre, "ventas": set(), "facturado": CERO})
        fila["ventas"].add((item.venta_id, item.producto_id))
        fila["facturado"] += item.precio_total

    categorias = [
        {
            "nombre": fila["nombre"],
            "items": len(fila["ventas"]),
            "facturado": fila["facturado"],
            "participacion": _porcentaje(fila["facturado"] / facturacion * 100),
        }
        for fila in filas.values()
    ]
    return sorted(categorias, key=lambda fila: (-fila["facturado"], fila["nombre"]))
