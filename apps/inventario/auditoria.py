"""
Las instancias de los logs de auditoría de inventario — Gestión Gama.

Cómo se ve cada objeto de inventario en el antes y el después de un log: el
producto, con sus lotes si es expirable; el paquete con su fraccionado; la
fórmula de cálculo.
"""

from apps.auditoria.servicios import agregar_afectado, instancia

from .models import Producto, ProductoEmpaquetado, ProductoFraccionado


def datos_del_producto(producto):
    """Los campos del producto, leído de la base, y sus lotes si es expirable."""
    producto = Producto.objects.get(pk=producto.pk).obtener_inst_hija
    datos = instancia(producto)
    if producto.es_expirable:
        datos["lotes"] = [
            {
                "cant_unidades": str(lote.cant_unidades),
                "fecha_expiracion": lote.fecha_expiracion.isoformat(),
            }
            for lote in producto.lotes.order_by("fecha_expiracion")
        ]
    return datos


def del_producto(paquete):
    """El paquete, como "producto", y su fraccionado, si tiene."""
    datos = {"producto": datos_del_producto(paquete)}
    fraccionado = ProductoFraccionado.objects.filter(producto_origen_id=paquete.pk).first()
    if fraccionado is not None:
        datos["fraccionado"] = datos_del_producto(fraccionado)
    return datos


def de_la_formula(formula):
    """La fórmula de cálculo: el IVA y la ganancia."""
    return {"fórmula": instancia(type(formula).objects.get(pk=formula.pk))}


def productos_recalculados():
    """
    Cuántos productos recalcula la fórmula: los paquetes activos con precio de
    compra (los que recalcula FormulaCalculo.recalcular_precios) y sus
    fraccionados activos.
    """
    paquetes = ProductoEmpaquetado.objects.filter(precio_compra__gt=0, baja=False)
    fraccionados = ProductoFraccionado.objects.filter(producto_origen__in=paquetes, baja=False)
    return paquetes.count() + fraccionados.count()


def fotos_del_precio_en_masa(fotos, productos):
    """
    Antes de modificar los precios: cada producto alcanzado y su fraccionado,
    como estaban. La instancia anterior se completa después, con lo que el
    cambio les modificó.
    """
    fotos["productos"] = [(producto, datos_del_producto(producto)) for producto in productos]
    fraccionados = ProductoFraccionado.objects.filter(producto_origen__in=productos).order_by(
        "producto_origen_id"
    )
    fotos["fraccionados"] = [
        (fraccionado, datos_del_producto(fraccionado)) for fraccionado in fraccionados
    ]
    fotos["anterior"] = {}
    return fotos["anterior"]


def despues_del_precio_en_masa(fotos, ajuste, porcentaje):
    """
    Después de modificar los precios: cada producto que cambió ("producto",
    "producto 2"…) y cada fraccionado ("fraccionado", "fraccionado 2"…), con
    su código, su nombre y los precios que cambiaron; y, como datos de la
    operación, el ajuste ("Aumento" o "Disminución") y el porcentaje.
    """
    posterior = {}
    for nombre, objetos in (
        ("producto", fotos["productos"]),
        ("fraccionado", fotos["fraccionados"]),
    ):
        numero = 1
        for objeto, antes in objetos:
            clave = nombre if numero == 1 else f"{nombre} {numero}"
            agregar_afectado(
                fotos["anterior"],
                posterior,
                clave,
                antes,
                datos_del_producto(objeto),
                ("cod_producto", "nombre"),
            )
            if clave in posterior:
                numero += 1
    posterior["ajuste"] = ajuste
    posterior["porcentaje"] = porcentaje
    return posterior
