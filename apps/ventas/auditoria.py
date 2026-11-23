"""
Las instancias de los logs de auditoría de ventas — Gestión Gama.

Cómo se ven en el antes y el después de un log la venta y la reserva, con sus
items como renglones, y los productos que se lleva una venta, como afectados.
También registra los dos logs de la confirmación de una reserva, juntos.
"""

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction

from apps.auditoria.servicios import agregar_afectado, instancia, registrar_log
from apps.inventario.auditoria import datos_del_producto
from apps.inventario.models import Producto

CENTAVOS = Decimal("0.01")


def renglones(objeto, sin):
    """Los items del objeto, sin la referencia a él."""
    return [
        {campo: valor for campo, valor in instancia(item).items() if campo != sin}
        for item in objeto.items.order_by("pk")
    ]


def de_la_venta(venta):
    """La venta, leída de la base, con sus items."""
    venta = type(venta).objects.get(pk=venta.pk)
    return {"venta": {**instancia(venta), "items": renglones(venta, "venta")}}


def de_la_reserva(reserva):
    """La reserva, leída de la base, con sus items."""
    reserva = type(reserva).objects.get(pk=reserva.pk)
    return {"reserva": {**instancia(reserva), "items": renglones(reserva, "reserva")}}


def de_los_productos(codigos):
    """Cada producto, leído de la base, por su código, en el orden indicado."""
    return {
        codigo: datos_del_producto(Producto.objects.get(cod_producto=codigo)) for codigo in codigos
    }


def antes_de_la_orden(orden):
    """
    Los productos de la orden de Mercado Pago como estaban antes de crearla:
    el stock actual más lo que apartó la orden, y sus lotes con lo que la
    orden sacó de cada uno sumado otra vez.
    """
    apartado = {}
    for item in orden.items:
        apartado[item["cod_producto"]] = apartado.get(item["cod_producto"], Decimal("0")) + Decimal(
            item["cantidad"]
        )
    productos = de_los_productos(apartado)
    for codigo, datos in productos.items():
        datos["cant_stock"] = str(
            (Decimal(datos["cant_stock"]) + apartado[codigo]).quantize(CENTAVOS)
        )
        if "lotes" not in datos:
            continue
        por_fecha = {
            lote["fecha_expiracion"]: Decimal(lote["cant_unidades"]) for lote in datos["lotes"]
        }
        for vence, unidades in (orden.lotes or {}).get(codigo, []):
            por_fecha[vence] = por_fecha.get(vence, Decimal("0")) + Decimal(unidades)
        datos["lotes"] = [
            {"cant_unidades": str(unidades.quantize(CENTAVOS)), "fecha_expiracion": vence}
            for vence, unidades in sorted(por_fecha.items())
        ]
    return productos


def agregar_productos(anterior, posterior, antes):
    """
    Suma a las instancias cada producto que cambió, como afectado: "producto",
    "producto 2"…, en el orden de `antes`, con lo que tiene ahora en la base.
    """
    despues = de_los_productos(antes)
    for numero, codigo in enumerate(antes):
        agregar_afectado(
            anterior,
            posterior,
            "producto" + ("" if numero == 0 else f" {numero + 1}"),
            antes[codigo],
            despues[codigo],
            ("cod_producto", "nombre"),
        )


def codigos(objeto):
    """Los códigos de los productos de la venta o la reserva, en el orden de sus items."""
    return list(dict.fromkeys(objeto.items.order_by("pk").values_list("cod_producto", flat=True)))


def del_registro(venta, antes):
    """Las instancias del registro de una venta: la venta y sus productos."""
    anterior, posterior = {}, de_la_venta(venta)
    agregar_productos(anterior, posterior, antes)
    return anterior or None, posterior


def fotos_de_la_venta(fotos, productos):
    """
    Antes de registrar la venta: los productos, como estaban. La instancia
    anterior se completa después, con lo que la venta les cambió.
    """
    fotos["productos"] = productos
    fotos["anterior"] = {}
    return fotos["anterior"]


def despues_de_la_venta(venta, fotos):
    """Después de registrar la venta: la venta y lo que les cambió a sus productos."""
    anterior, posterior = del_registro(venta, fotos["productos"])
    fotos["anterior"].update(anterior or {})
    return posterior


def confirmar_con_logs(usuario, reserva, confirmar, antes):
    """
    Confirma la reserva con `confirmar` (que devuelve la venta) y registra, en
    la misma transacción, el log de la confirmación y el del registro de la
    venta: si algo falla, no queda nada. `antes` da los productos antes de la
    confirmación. Un rechazo (la reserva ya no se podía confirmar) sale de la
    transacción sin deshacer lo que dejó guardado y sin logs. Devuelve la venta.
    """
    rechazo = None
    with transaction.atomic():
        anterior = de_la_reserva(reserva)
        productos = antes()
        try:
            venta = confirmar()
        except ValidationError as error:
            rechazo = error
        else:
            registrar_log("Confirmación de reserva", usuario, anterior, de_la_reserva(reserva))
            registrar_log("Registro de venta", usuario, *del_registro(venta, productos))
    if rechazo is not None:
        raise rechazo
    return venta
