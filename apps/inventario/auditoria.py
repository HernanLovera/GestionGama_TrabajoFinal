"""
Las instancias de los logs de auditoría de inventario — Gestión Gama.

Cómo se ve cada objeto de inventario en el antes y el después de un log: el
producto, con sus lotes si es expirable; el paquete con su fraccionado; la
fórmula de cálculo.
"""

from apps.auditoria.servicios import instancia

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
