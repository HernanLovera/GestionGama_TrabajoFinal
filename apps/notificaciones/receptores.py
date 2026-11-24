"""
El registro de las notificaciones — Gestión Gama.

Cada operación del sistema anuncia cómo terminó (la señal operacion_realizada).
Acá se escucha ese anuncio y se crea su notificación, con una copia para cada
destinatario de la tabla. Se crea recién cuando la operación quedó guardada: si
la operación se deshace, no queda una notificación de algo que no pasó. Y si
crear la notificación falla, la operación no se ve afectada: la falla queda en
el registro del servidor.
"""

import logging

from django.db import transaction
from django.dispatch import receiver
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada

from .destinatarios import REGLAS, destinatarios
from .models import Notificacion, UsuarioNotificacion

registro = logging.getLogger(__name__)


def nombre_de(usuario):
    """El nombre de quien hizo la operación, como el del log: o "Sistema"."""
    if usuario is None:
        return "Sistema"
    return f"{usuario.nombre_usuario} {usuario.apellido_usuario}"


def mensaje(operacion, detalle, usuario, exito):
    """
    "Operación: detalle (Nombre Apellido)."; sin usuario, sin el nombre. Si
    falló, empieza con "No se pudo completar: ". El detalle que ya termina en
    punto no lo repite.
    """
    texto = f"{operacion}: {detalle.removesuffix('.')}"
    if usuario is not None:
        texto += f" ({nombre_de(usuario)})"
    texto += "."
    return texto if exito else f"No se pudo completar: {texto}"


def notificar(operacion, detalle, usuario, exito):
    """Crea la notificación de la operación y una copia por cada destinatario."""
    try:
        if operacion not in REGLAS:
            registro.warning(
                'La operación "%s" no está en la tabla de destinatarios: no se notifica.',
                operacion,
            )
            return
        lista = destinatarios(operacion, usuario, exito)
        if not lista:
            return
        with transaction.atomic():
            notificacion = Notificacion.objects.create(
                mensaje=mensaje(operacion, detalle, usuario, exito),
                operacion=operacion,
                usuario=usuario,
                nombre_usuario=nombre_de(usuario),
                exito=exito,
                fecha_hora=timezone.now(),
            )
            UsuarioNotificacion.objects.bulk_create(
                UsuarioNotificacion(notificacion=notificacion, usuario=destinatario, canal=canal)
                for destinatario, canal in lista
            )
    except Exception:
        registro.exception('No se pudo crear la notificación de "%s".', operacion)


@receiver(operacion_realizada, dispatch_uid="notificaciones")
def al_anunciar(sender, usuario, operacion, detalle, exito, **datos):
    """Al anunciarse una operación, su notificación, cuando quede guardada."""
    transaction.on_commit(lambda: notificar(operacion, detalle, usuario, exito))
