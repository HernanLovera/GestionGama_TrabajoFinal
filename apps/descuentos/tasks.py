"""
Tareas programadas del módulo de Descuentos — Gestión Gama.

Celery descubre este archivo solo, gracias al autodiscover_tasks() de
config/celery.py: no hace falta registrarlo en ningún lado.
"""

import logging
from datetime import timedelta

from celery import shared_task
from django.db import transaction
from django.utils import timezone

from apps.auditoria.servicios import registrar_log
from apps.comun.operaciones import operacion_realizada

from .auditoria import del_descuento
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
    Recalcula el estado del descuento con la fecha: un lote de fecha pasada ya
    no cuenta, aunque todavía no se haya quitado (lo hace la tarea de los lotes
    de inventario, más tarde). Si su estado cambió, registra el log del inicio
    o el fin del descuento, junto con el cambio (si el log falla, el descuento
    queda como estaba), y lo anuncia. Si al pasar el día entró un lote en la
    anticipación, pide la notificación de la promoción.
    """
    estado_anterior = descuento.estado_desc
    antes = descuento.lotes_en_anticipacion(fecha - timedelta(days=1))
    operacion = None
    try:
        with transaction.atomic():
            anterior = del_descuento(descuento)
            descuento.actualizar_estado(fecha)
            if descuento.estado_desc != estado_anterior:
                operacion = (
                    "Inicio de descuento por expiración"
                    if descuento.estado_desc == DescPorExpiracion.EstadoDescuento.ACTIVO
                    else "Fin de descuento por expiración"
                )
                registrar_log(operacion, None, anterior, del_descuento(descuento))
    except Exception as falla:
        # El descuento quedó como estaba: se anuncia como no realizado.
        if operacion is not None:
            operacion_realizada.send_robust(
                sender=None,
                usuario=None,
                operacion=operacion,
                detalle=descuento.nombre_desc,
                exito=False,
                error=str(falla),
            )
        raise

    if operacion is not None:
        anunciar(operacion, descuento.nombre_desc)
    descuento.pedir_notificacion_si_suma(antes, fecha)


@shared_task(name="apps.descuentos.tasks.revisar_descuentos")
def revisar_descuentos(fecha=None):
    """
    Tarea diaria, a las 00:00, cuando cambia el día.

    Para cada descuento por expiración que no está dado de baja, recalcula el
    estado (al pasar los días, un lote puede entrar en la anticipación o
    vencer). Los lotes vencidos los quita la tarea de inventario a las 00:05.
    Si uno falla, se registra y se sigue con los demás: la falla de un
    descuento no debe dejar sin revisar a los otros.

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

    # Las reservas de los plazos que terminaron y de los lotes que vencieron.
    try:
        cancelar_reservas_obsoletas(fecha)
    except Exception:
        registro.exception("No se pudieron revisar las reservas.")
