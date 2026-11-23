"""
Tareas programadas del módulo de Inventario — Gestión Gama.

Celery descubre este archivo solo, gracias al autodiscover_tasks() de
config/celery.py: no hace falta registrarlo en ningún lado.
"""

import logging
from decimal import Decimal

from celery import shared_task
from django.utils import timezone

from apps.auditoria.servicios import agregar_afectado, instancia
from apps.comun.operaciones import ejecutar_operacion

from .auditoria import datos_del_producto
from .models import Producto

# El registro va al log de la aplicación y no a print(): la salida del worker
# puede no ser visible en producción, mientras que el log queda archivado y
# permite revisar después si una tarea corrió y qué hizo.
registro = logging.getLogger(__name__)


@shared_task(name="apps.inventario.tasks.revisar_lotes")
def revisar_lotes(fecha=None):
    """
    Tarea diaria, a las 00:05, después de la de descuentos (que a las 00:00 ya
    vio que los lotes de ayer no cuentan y anunció el fin de sus descuentos).

    Para cada producto expirable que no está dado de baja, quita los lotes
    vencidos y descuenta sus unidades del stock, tenga o no descuento. Se
    anuncia como una operación del sistema, sin usuario. Si un producto falla,
    se anuncia la falla y se sigue con los demás: la falla de uno no debe dejar
    sin revisar a los otros.

    Celery la llama sin datos; la fecha se recibe para poder probarla.
    """
    fecha = fecha or timezone.localdate()

    for producto in Producto.objects.filter(es_expirable=True, baja=False).order_by("pk"):
        vencidas = sum(
            (lote.cant_unidades for lote in producto.lotes.filter(fecha_expiracion__lt=fecha)),
            Decimal("0"),
        )
        if not vencidas:
            continue
        fotos = {}
        try:
            ejecutar_operacion(
                None,
                "Vencimiento de lotes",
                f'"{producto.nombre}": {vencidas.normalize():f} unidades vencidas',
                producto.quitar_lotes_vencidos,
                fecha,
                detalle_falla=producto.nombre,
                antes=lambda: antes_del_vencimiento(producto, fotos),
                despues=lambda _: despues_del_vencimiento(producto, fotos),
            )
        except Exception:
            registro.exception("No se pudieron quitar los lotes vencidos de %s.", producto.nombre)


def descuento_del_producto(producto):
    """El descuento por expiración activo del producto, o None."""
    from apps.descuentos.models import DescPorExpiracion

    return DescPorExpiracion.objects.filter(producto_id=producto.pk, baja=False).first()


def antes_del_vencimiento(producto, fotos):
    """Antes de quitar los lotes vencidos: el producto, con sus lotes, y su descuento."""
    fotos["anterior"] = {"producto": datos_del_producto(producto)}
    descuento = descuento_del_producto(producto)
    fotos["descuento"] = None if descuento is None else (descuento, instancia(descuento))
    return fotos["anterior"]


def despues_del_vencimiento(producto, fotos):
    """Después: el producto y, si cambió de estado, su descuento, como afectado."""
    posterior = {"producto": datos_del_producto(producto)}
    if fotos["descuento"] is not None:
        descuento, antes = fotos["descuento"]
        agregar_afectado(
            fotos["anterior"],
            posterior,
            "descuento por expiración",
            antes,
            instancia(type(descuento).objects.get(pk=descuento.pk)),
            ("nombre_desc",),
        )
    return posterior
