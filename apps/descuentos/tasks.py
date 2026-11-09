"""
Tareas programadas del módulo de Descuentos — Gestión Gama.

Celery descubre este archivo solo, gracias al autodiscover_tasks() de
config/celery.py: no hace falta registrarlo en ningún lado.
"""

import logging
from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from apps.comun.operaciones import ejecutar_operacion, operacion_realizada

from .models import (
    DescPorExpiracion,
    DescPorPlazo,
    cancelar_reservas_obsoletas,
    pedir_notificacion,
)

# El registro va al log de la aplicación y no a print(): la salida del worker
# puede no ser visible en producción, mientras que el log queda archivado y
# permite revisar después si una tarea corrió y qué hizo.
registro = logging.getLogger(__name__)


def anunciar(operacion, detalle):
    """
    Anuncia un cambio que hizo el sistema solo, sin un usuario que lo haya
    pedido: las notificaciones lo muestran como una operación del sistema.
    """
    operacion_realizada.send_robust(
        sender=None, usuario=None, operacion=operacion, detalle=detalle, exito=True, error=None
    )


def revisar_expiracion(descuento, fecha):
    """
    Quita los lotes vencidos del descuento (descontando sus unidades del stock)
    y recalcula su estado. Anuncia el vencimiento, si hubo, y el inicio o el
    fin del descuento, si su estado cambió. Si al pasar el día entró un lote en
    la anticipación, pide la notificación de la promoción.
    """
    estado_anterior = descuento.estado_desc
    antes = descuento.lotes_en_anticipacion(fecha - timedelta(days=1))
    vencidas = sum(
        lote.cant_unidades for lote in descuento.lotes.filter(fecha_expiracion__lt=fecha)
    )
    if vencidas:
        ejecutar_operacion(
            None,
            "Vencimiento de lotes",
            f'"{descuento.nombre_desc}": {vencidas.normalize():f} unidades vencidas de '
            f'"{descuento.producto.nombre}"',
            descuento.quitar_lotes_vencidos,
            fecha,
            detalle_falla=descuento.nombre_desc,
        )
    else:
        descuento.actualizar_estado(fecha)

    if descuento.estado_desc != estado_anterior:
        if descuento.estado_desc == DescPorExpiracion.EstadoDescuento.ACTIVO:
            anunciar("Inicio de descuento por expiración", descuento.nombre_desc)
        else:
            anunciar("Fin de descuento por expiración", descuento.nombre_desc)
    descuento.pedir_notificacion_si_suma(antes, fecha)


@shared_task(name="apps.descuentos.tasks.revisar_descuentos")
def revisar_descuentos(fecha=None):
    """
    Tarea diaria, a las 00:00, cuando cambia el día.

    Para cada descuento por expiración que no está dado de baja, quita los
    lotes vencidos y recalcula el estado (al pasar los días, un lote puede
    entrar en la anticipación). Si uno falla, se registra y se sigue con los
    demás: la falla de un descuento no debe dejar sin revisar a los otros.

    Anuncia también los descuentos por plazo que entran en vigencia ese día o
    que dejaron de estarlo (su último día fue ayer).

    Celery la llama sin datos; la fecha se recibe para poder probarla.
    """
    fecha = fecha or timezone.localdate()

    for descuento in DescPorExpiracion.objects.filter(baja=False).select_related("producto"):
        try:
            revisar_expiracion(descuento, fecha)
        except Exception:
            registro.exception("No se pudo revisar el descuento %s.", descuento.nombre_desc)

    ayer = fecha - timedelta(days=1)
    for plazo in DescPorPlazo.objects.filter(baja=False):
        if plazo.aplica_en(fecha) and not plazo.aplica_en(ayer):
            anunciar("Inicio de descuento por plazo", plazo.nombre_desc)
            pedir_notificacion(plazo)
        elif plazo.aplica_en(ayer) and not plazo.aplica_en(fecha):
            anunciar("Fin de descuento por plazo", plazo.nombre_desc)

    # Las reservas de los plazos que terminaron (las de los lotes vencidos ya
    # se cancelaron al quitarlos).
    try:
        cancelar_reservas_obsoletas(fecha)
    except Exception:
        registro.exception("No se pudieron revisar las reservas.")
