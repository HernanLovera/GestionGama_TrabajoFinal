"""
Las instancias de los logs de auditoría de proveedores — Gestión Gama.

Cómo se ven en el antes y el después de un log el proveedor, su catálogo (su
proveedor y solo las filas que cambian), la consulta de disponibilidad, con sus proveedores y
sus productos, y la respuesta de un proveedor, con sus productos.
"""

from apps.auditoria.servicios import instancia


def del_proveedor(proveedor):
    """El proveedor, leído de la base."""
    return {"proveedor": instancia(type(proveedor).objects.get(pk=proveedor.pk))}


def filas_del_catalogo(proveedor):
    """Las filas guardadas del catálogo del proveedor, por el código del proveedor."""
    from .models import ItemCatalogoPrecios

    return {
        item.cod_prod_prov: {
            "cod_prod_prov": item.cod_prod_prov,
            "cod_producto": item.cod_producto,
            "nombre_producto": item.nombre_producto,
            "precio_compra": str(item.precio_compra),
        }
        for item in ItemCatalogoPrecios.objects.filter(catalogo__proveedor=proveedor).order_by(
            "cod_prod_prov"
        )
    }


def del_catalogo(proveedor, antes, despues, archivo=None):
    """
    Las instancias de un cambio del catálogo, las dos con el nombre de su
    proveedor: en la anterior, las filas que cambian, como estaban (no hay
    anterior si todas son nuevas); en la posterior, las que cambiaron y las
    nuevas, y el nombre del archivo, si vino de uno.
    """
    cambiadas = [codigo for codigo, fila in despues.items() if antes.get(codigo) != fila]
    previas = [antes[codigo] for codigo in cambiadas if codigo in antes]
    nombre = proveedor.nombre_proveedor
    posterior = {"proveedor": nombre, "filas": [despues[codigo] for codigo in cambiadas]}
    if archivo is not None:
        posterior["archivo"] = archivo
    anterior = {"catálogo": {"proveedor": nombre, "filas": previas}} if previas else None
    return anterior, {"catálogo": posterior}


def de_la_consulta(consulta):
    """
    La consulta, leída de la base, con los proveedores consultados y los
    productos con su cantidad (los mismos para todos los proveedores).
    """
    consulta = type(consulta).objects.get(pk=consulta.pk)
    respuestas = list(consulta.respuestas.select_related("proveedor").order_by("pk"))
    primera = respuestas[0] if respuestas else None
    datos = instancia(consulta)
    datos["proveedores"] = [respuesta.proveedor.nombre_proveedor for respuesta in respuestas]
    datos["productos"] = [
        {
            "cod_producto": item.producto.cod_producto,
            "nombre": item.producto.nombre,
            "cant_solicitada": item.cant_solicitada,
        }
        for item in (primera.items.select_related("producto").order_by("pk") if primera else [])
    ]
    return {"consulta": datos}


def de_la_respuesta(respuesta):
    """La respuesta del proveedor, leída de la base, con cada producto y su precio."""
    respuesta = type(respuesta).objects.get(pk=respuesta.pk)
    datos = instancia(respuesta)
    datos["productos"] = [
        {
            "cod_producto": item.producto.cod_producto,
            "hay_disponible": item.hay_disponible,
            "precio_unit": None if item.precio_unit is None else str(item.precio_unit),
            "precio_total": None if item.precio_total is None else str(item.precio_total),
        }
        for item in respuesta.items.select_related("producto").order_by("pk")
    ]
    return {"respuesta": datos}
