"""
Servicios que el módulo de pedidos ofrece a otros módulos.

Son los puntos de contacto acordados con inventario y proveedores (ver
docs/Inventario/pruebas/Dependencias_externas_inventario.md): con ellos, un
pedido pendiente no deja dar de baja sus productos ni su proveedor.

Los modelos se importan dentro de cada función: inventario y proveedores
importan este archivo al cargar sus modelos, y los de pedidos dependen de ellos.
"""


def producto_en_pedido_pendiente(producto):
    """
    Indica si un producto empaquetado participa de algún pedido de mercancía
    pendiente (DEP-01).

    Lo usa inventario antes de dar de baja un producto: no se puede dar de baja
    un producto que forma parte de un pedido pendiente (CU-03 paso 4, DSD CO-05,
    CO-06). Solo recibe productos empaquetados, porque a los proveedores no se
    les piden productos fraccionados (D-51).

    Recibe: el producto empaquetado.
    Devuelve: True si participa de algún pedido pendiente; si no, False.
    """
    from .models import ItemPedido, Pedido

    return ItemPedido.objects.filter(
        producto_id=producto.pk, pedido__estado_pedido=Pedido.Estado.PENDIENTE
    ).exists()


def pedidos_pendientes_del_proveedor(proveedor):
    """
    Los pedidos de mercancía pendientes de un proveedor.

    Lo usa proveedores antes de dar de baja un proveedor (no se da de baja un
    proveedor con pedidos pendientes, que se informan por su código) y en la
    ventana de sus pendientes, que muestra la fecha de cada uno y abre su
    ventana.

    Recibe: el proveedor.
    Devuelve: la lista de sus pedidos pendientes, por código.
    """
    from .models import Pedido

    return list(
        Pedido.objects.filter(proveedor=proveedor, estado_pedido=Pedido.Estado.PENDIENTE).order_by(
            "cod_pedido"
        )
    )
