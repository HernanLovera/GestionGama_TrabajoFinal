"""
Servicios que el módulo de ventas ofrece a otros módulos.

Por ahora solo declara los puntos de contacto acordados: las reservas
(CU-79 a CU-81) todavía no están implementadas, así que cada función lanza
NotImplementedError. Ver docs/pruebas/Dependencias_externas_inventario.md.

La app de ventas está desactivada en INSTALLED_APPS: este archivo no depende de
sus modelos, así que puede importarse igual. Mientras la app siga desactivada,
no importar sus modelos desde acá (Django daría error).
"""


def producto_en_reserva_pendiente(producto):
    """
    Indica si un producto participa de alguna reserva pendiente (DEP-03).

    Lo usa inventario antes de dar de baja un producto: no se puede dar de baja
    un producto que forma parte de una reserva pendiente (CU-03 paso 4, CO-06).
    A diferencia de pedidos y consultas, puede recibir tanto el producto
    empaquetado como su fraccionado, porque los clientes pueden reservar
    productos fraccionados en descuento (CU-113, D-51).

    Recibe: el producto (empaquetado o fraccionado).
    Devuelve: True si participa de alguna reserva pendiente; si no, False.
    """
    raise NotImplementedError("Reservas (módulo de ventas) no implementadas (DEP-03).")
