"""
Tareas programadas del módulo de Ventas — Gestión Gama.

Celery descubre este archivo solo, gracias al autodiscover_tasks() de
config/celery.py: no hace falta registrarlo en ningún lado.
"""

from celery import shared_task

from .models import OrdenPago


@shared_task(name="apps.ventas.tasks.vencer_ordenes_de_pago")
def vencer_ordenes_de_pago():
    """
    Cada minuto: vence las órdenes de Mercado Pago pasadas de plazo y devuelve
    su stock, aunque nadie esté usando el sistema. No se anuncia. Las
    operaciones que usan el stock también las vencen antes: el sistema no
    depende de esta tarea para estar correcto, solo para devolverlo a tiempo.
    """
    OrdenPago.vencer_pendientes()
