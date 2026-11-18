"""
Puntos de contacto que el módulo de Clientes ofrece a los demás módulos —
Gestión Gama.
"""

from django.db import transaction

from . import tasks


def notificar_promocion(descuento):
    """
    Pide que se notifique a los clientes la promoción del descuento. No envía
    nada en el momento: deja el envío para una tarea en segundo plano, que se
    pide recién cuando se confirma la operación que llamó (si se deshace, no se
    pide), para que la pantalla no espere el envío de todos los correos.
    """
    id_descuento = descuento.pk
    transaction.on_commit(lambda: tasks.enviar_promocion.delay(id_descuento))


def notificar_cancelacion_reserva(reserva, nombre_descuento=None, vencida=False):
    """
    Pide el correo al cliente de que su reserva fue cancelada: automáticamente,
    porque dejó de estar vigente el descuento indicado o porque venció
    (vencida), o a mano (sin descuento y sin vencer). Se envía en segundo
    plano, recién cuando se confirma la operación que la canceló; si la
    operación se deshace, no se pide.
    """
    id_reserva = reserva.pk
    transaction.on_commit(
        lambda: tasks.enviar_cancelacion_reserva.delay(id_reserva, nombre_descuento, vencida)
    )
