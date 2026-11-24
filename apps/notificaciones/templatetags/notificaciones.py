"""
Filtros de plantilla del módulo de Notificaciones — Gestión Gama.
"""

from datetime import timedelta

from django import template
from django.utils import timezone

register = template.Library()


@register.filter
def fecha_de_notificacion(fecha_hora):
    """
    Cuándo se generó una notificación: "Hoy, 09:14", "Ayer, 17:02" o, antes,
    "01/11/2026 09:14" (en la hora de Argentina).
    """
    local = timezone.localtime(fecha_hora)
    hoy = timezone.localdate()
    hora = local.strftime("%H:%M")
    if local.date() == hoy:
        return f"Hoy, {hora}"
    if local.date() == hoy - timedelta(days=1):
        return f"Ayer, {hora}"
    return local.strftime("%d/%m/%Y %H:%M")
