"""
Tareas programadas del módulo de Inventario — Gestión Gama.

Celery descubre este archivo solo, gracias al autodiscover_tasks() de
config/celery.py: no hace falta registrarlo en ningún lado.
"""

import logging
from decimal import Decimal

from celery import shared_task
from django.utils import timezone

from apps.comun.operaciones import ejecutar_operacion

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
        try:
            ejecutar_operacion(
                None,
                "Vencimiento de lotes",
                f'"{producto.nombre}": {vencidas.normalize():f} unidades vencidas',
                producto.quitar_lotes_vencidos,
                fecha,
                detalle_falla=producto.nombre,
            )
        except Exception:
            registro.exception("No se pudieron quitar los lotes vencidos de %s.", producto.nombre)
