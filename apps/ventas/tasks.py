"""
Tareas programadas del módulo de Ventas — Gestión Gama.

Celery descubre este archivo solo, gracias al autodiscover_tasks() de
config/celery.py: no hace falta registrarlo en ningún lado.
"""

from celery import shared_task

from .models import OrdenPago
from .servicios import cancelar_reservas_vencidas as cancelar_vencidas


@shared_task(name="apps.ventas.tasks.vencer_ordenes_de_pago")
def vencer_ordenes_de_pago():
    """
    Cada minuto: vence las órdenes de Mercado Pago pasadas de plazo, así sus
    unidades quedan libres, aunque nadie esté usando el sistema. No se anuncia.
    Las operaciones que usan el stock también las vencen antes: el sistema no
    depende de esta tarea para estar correcto, solo para liberarlas a tiempo.
    """
    OrdenPago.vencer_pendientes()


@shared_task(name="apps.ventas.tasks.cancelar_reservas_vencidas")
def cancelar_reservas_vencidas():
    """
    Cada hora: cancela las reservas que cumplieron su duración, con sus
    avisos, aunque nadie esté usando el sistema. Las operaciones que usan el
    stock también las cancelan antes: el sistema no depende de esta tarea para
    estar correcto, solo para avisar a tiempo.
    """
    cancelar_vencidas()
