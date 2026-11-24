"""
Tareas automáticas del módulo de Notificaciones — Gestión Gama.
"""

from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from .models import Notificacion


@shared_task(name="apps.notificaciones.tasks.borrar_notificaciones_viejas")
def borrar_notificaciones_viejas():
    """
    Borra las notificaciones de 30 días o más desde que se crearon, leídas o
    no, con todas sus copias. Es mantenimiento: no deja log de auditoría ni
    notificación; si falla, la falla queda en el registro del servidor.
    """
    Notificacion.objects.filter(fecha_hora__lte=timezone.now() - timedelta(days=30)).delete()
