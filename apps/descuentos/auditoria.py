"""
Las instancias de los logs de auditoría de descuentos — Gestión Gama.

Cómo se ve un descuento en el antes y el después de un log: sus campos y, si
es por plazo, sus productos como renglones.
"""

from apps.auditoria.servicios import instancia


def del_descuento(descuento):
    """El descuento, leído de la base: sus campos y, si es por plazo, sus productos."""
    descuento = type(descuento).objects.get(pk=descuento.pk)
    datos = instancia(descuento)
    if hasattr(descuento, "productos"):
        datos["productos"] = [
            {"cod_producto": producto.cod_producto, "nombre": producto.nombre}
            for producto in descuento.productos.order_by("cod_producto")
        ]
    return {"descuento": datos}
