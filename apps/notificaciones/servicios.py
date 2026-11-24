"""
Servicios del módulo de Notificaciones — Gestión Gama.
"""

from apps.usuarios.servicios import es_gerente

from .models import UsuarioNotificacion


def pendientes(usuario):
    """
    Cuántas notificaciones tiene el usuario sin leer: las personales (el punto
    del botón) y, si es el gerente, las de "Gestión" (None si no lo es).
    """
    sin_leer = UsuarioNotificacion.objects.filter(usuario=usuario, leida=False)
    personales = sin_leer.filter(canal=UsuarioNotificacion.Canal.PERSONAL).count()
    if not es_gerente(usuario):
        return {"personales": personales, "gestion": None}
    gestion = sin_leer.filter(canal=UsuarioNotificacion.Canal.GESTION).count()
    return {"personales": personales, "gestion": gestion}
