"""
Servicios que el módulo de ventas ofrece a otros módulos.
"""


def producto_en_reserva_pendiente(producto):
    """
    Indica si un producto participa de alguna reserva pendiente.

    Lo usa inventario antes de dar de baja un producto: no se puede dar de baja
    un producto que forma parte de una reserva pendiente. A diferencia de
    pedidos y consultas, puede recibir tanto el producto empaquetado como su
    fraccionado, porque los clientes pueden reservar productos fraccionados en
    descuento. Cada uno se consulta por separado: la reserva del fraccionado no
    cuenta para su paquete.

    Recibe: el producto (empaquetado o fraccionado).
    Devuelve: True si una reserva "Pendiente" tiene un item del producto; si
    no, False. Las reservas confirmadas o anuladas no cuentan.
    """
    # Importado acá: inventario importa este archivo y el modelo de ventas
    # importa el de inventario.
    from apps.ventas.models import ItemReserva, Reserva

    return ItemReserva.objects.filter(
        producto=producto, reserva__estado=Reserva.Estado.PENDIENTE
    ).exists()
