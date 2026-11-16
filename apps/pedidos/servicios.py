"""
Servicios que el módulo de pedidos ofrece a otros módulos.

Por ahora solo declara los puntos de contacto acordados: el módulo de pedidos
todavía no está implementado (CU-101 a CU-108). Ver
docs/pruebas/Dependencias_externas_inventario.md.

Provisorio: mientras el módulo no exista, no puede haber pedidos registrados,
así que producto_en_pedido_pendiente responde que el producto no participa de
ninguno y pedidos_pendientes_del_proveedor, que el proveedor no tiene ninguno.
Así la baja de un producto y la de un proveedor funcionan en el sistema real.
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

    Provisorio hasta implementar el módulo de pedidos: devuelve siempre False,
    porque todavía no hay pedidos registrados.
    """
    return False


def pedidos_pendientes_del_proveedor(proveedor):
    """
    Los códigos de los pedidos de mercancía pendientes de un proveedor.

    Lo usa proveedores antes de dar de baja un proveedor: no se da de baja un
    proveedor con pedidos pendientes, que se informan. Lo usará también la
    consulta de los pendientes del proveedor.

    Recibe: el proveedor.
    Devuelve: la lista de los códigos de sus pedidos pendientes.

    Provisorio hasta implementar el módulo de pedidos: devuelve siempre la
    lista vacía, porque todavía no hay pedidos registrados.
    """
    return []
