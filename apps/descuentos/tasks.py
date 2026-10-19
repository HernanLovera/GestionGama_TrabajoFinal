"""
Tareas asincrónicas del módulo de Descuentos — Gestión Gama.

Guardar como apps/descuentos/tasks.py

Celery descubre este archivo solo, gracias al autodiscover_tasks() de
config/celery.py: no hace falta registrarlo en ningún lado.
"""

import logging

from celery import shared_task

from .models import DescuentoExpiracion

# El registro va al log de la aplicación y no a print(): la salida del worker
# puede no ser visible en producción, mientras que el log queda archivado y
# permite revisar después si una tarea corrió y qué hizo.
registro = logging.getLogger(__name__)


@shared_task(name="apps.descuentos.tasks.limpiar_lotes_vencidos")
def limpiar_lotes_vencidos():
    """
    Elimina los lotes cuya fecha de vencimiento ya pasó (RF-09).

    Un lote vencido no representa mercadería vendible: esa partida debería
    haberse retirado del estante, y mantenerla haría que el descuento figurara
    activo sobre algo que ya no se puede ofrecer.

    Se programa a las tres de la mañana, cuando el negocio está cerrado:
    eliminar lotes mientras alguien registra una venta podría dejar la pantalla
    mostrando datos que acaban de dejar de existir.

    Se usa shared_task y no app.task para que el módulo no dependa de la
    instancia concreta de Celery: así las tareas siguen funcionando si la
    aplicación se reorganiza.

    Returns:
        int: cantidad de lotes eliminados. Celery lo guarda como resultado, lo
             que permite consultar después cuántos se limpiaron sin revisar el
             log.
    """
    eliminados = DescuentoExpiracion.limpiar_vencidos_de_todos()

    if eliminados:
        registro.info("Se eliminaron %s lotes vencidos.", eliminados)

    return eliminados
