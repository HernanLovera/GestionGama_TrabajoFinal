"""
Las instancias de los logs de auditoría de pedidos — Gestión Gama.

Cómo se ve un pedido en el antes y el después de un log, con sus productos
como renglones, y los productos a los que la llegada de un pedido les suma
stock, como afectados.
"""

from apps.auditoria.servicios import agregar_afectado, instancia, registrar_log
from apps.inventario.auditoria import datos_del_producto


def del_pedido(pedido):
    """El pedido, leído de la base, con sus productos."""
    pedido = type(pedido).objects.get(pk=pedido.pk)
    datos = instancia(pedido)
    datos["productos"] = [
        {
            "cod_producto": item.producto.cod_producto,
            "cantidad": item.cantidad,
            "precio_total_compra": str(item.precio_total_compra),
        }
        for item in pedido.items.select_related("producto").order_by("pk")
    ]
    return {"pedido": datos}


def registrar_pedido(usuario, pedido, consulta=None, antes_de_la_consulta=None):
    """
    Registra el log del pedido realizado: del usuario, "Pedido de mercancía";
    sin usuario, "Pedido de reposición automática". Si sale de una consulta,
    la consulta figura como afectada. Se llama dentro de la transacción del
    pedido, antes de mandar el correo.
    """
    anterior, posterior = {}, del_pedido(pedido)
    if consulta is not None:
        agregar_afectado(
            anterior,
            posterior,
            "consulta",
            antes_de_la_consulta,
            instancia(type(consulta).objects.get(pk=consulta.pk)),
            ("cod_consulta",),
        )
    operacion = "Pedido de mercancía" if usuario is not None else "Pedido de reposición automática"
    registrar_log(operacion, usuario, anterior or None, posterior)


def fotos_de_la_llegada(pedido, fotos):
    """Antes de la llegada: el pedido y sus productos, como estaban."""
    fotos["anterior"] = del_pedido(pedido)
    fotos["productos"] = [
        (item.producto, datos_del_producto(item.producto))
        for item in pedido.items.select_related("producto").order_by("pk")
    ]
    return fotos["anterior"]


def despues_de_la_llegada(pedido, fotos):
    """Después de la llegada: el pedido y lo que les cambió a sus productos."""
    posterior = del_pedido(pedido)
    for numero, (producto, antes) in enumerate(fotos["productos"]):
        agregar_afectado(
            fotos["anterior"],
            posterior,
            "producto" + ("" if numero == 0 else f" {numero + 1}"),
            antes,
            datos_del_producto(producto),
            ("cod_producto", "nombre"),
        )
    return posterior
