"""
Tareas en segundo plano del módulo de Auditoría — Gestión Gama.

El reporte de auditoría: el gerente lo pide desde la pestaña de reportes y se
genera acá, para no hacerlo esperar (un período largo puede tener miles de
logs).
"""

import logging
from datetime import date

from celery import shared_task
from django.core.cache import cache
from django.core.mail import EmailMessage

from apps.comun.operaciones import operacion_realizada
from apps.usuarios.models import Usuario

from .models import ReporteAuditoria

# El registro va al log de la aplicación: la salida del worker puede no ser
# visible en el servidor.
registro = logging.getLogger(__name__)

# La marca, en la caché, de que se está generando un reporte: la pone la
# pantalla al pedirlo y la quita la tarea al terminar de generarlo.
MARCA_REPORTE = "auditoria:reporte_en_curso"


@shared_task(name="apps.auditoria.tasks.generar_reporte")
def generar_reporte(desde, hasta, usuario_pk):
    """
    El reporte de auditoría del período que pidió el gerente (las fechas
    llegan en formato aaaa-mm-dd).

    Lo genera, quita la marca de que se está generando (salga bien o mal, antes
    de los correos, para que el gerente pueda pedir otro enseguida) y se lo
    manda por correo con el PDF. Las notificaciones son operaciones del
    gerente, solo para el gerente. Si falla el correo, el reporte queda
    guardado y se notifica que no se envió; si falla la generación, no queda
    nada, se notifica y se le avisa por correo que lo vuelva a pedir.
    """
    desde, hasta = date.fromisoformat(desde), date.fromisoformat(hasta)
    usuario = Usuario.objects.get(pk=usuario_pk)
    rango = f"{desde:%d/%m/%Y} al {hasta:%d/%m/%Y}"
    try:
        reporte = ReporteAuditoria.generar(desde, hasta, usuario)
    except Exception:
        reporte = None
        registro.exception("No se pudo generar el reporte de auditoría del %s.", rango)
    finally:
        cache.delete(MARCA_REPORTE)

    if reporte is None:
        texto = (
            f"No se pudo generar el reporte de auditoría del {rango}. Vuelva a pedirlo desde la "
            "pantalla de reportes."
        )
        _avisar("Reporte de auditoría no generado", texto, usuario)
        try:
            _enviar(f"Reporte de auditoría no generado — {rango}", texto)
        except Exception:
            registro.exception("No se pudo avisar por correo la falla del reporte del %s.", rango)
        return

    try:
        _enviar(
            f"Reporte de auditoría — {rango}",
            f"Se generó el reporte de auditoría {reporte.cod_reporte}, del {rango}, a pedido de "
            f"{usuario.nombre_usuario} {usuario.apellido_usuario}. Lo encontrás adjunto y en la "
            "pantalla de reportes.",
            reporte,
        )
    except Exception:
        registro.exception("No se pudo enviar el reporte %s.", reporte.cod_reporte)
        _avisar(
            "Reporte de auditoría sin enviar",
            f"El reporte {reporte.cod_reporte} se guardó, pero no se pudo enviar por correo: "
            "consúltelo desde la pantalla de reportes.",
            usuario,
        )
    else:
        _avisar("Reporte de auditoría generado", f"{reporte.cod_reporte} ({rango})", usuario)


def _enviar(asunto, cuerpo, reporte=None):
    """Le manda un correo al gerente (hay uno solo); con el reporte, su PDF adjunto."""
    gerente = Usuario.objects.get(roles__pk=1)
    correo = EmailMessage(asunto, f"{cuerpo}\n\n-Gama", None, [gerente.correo_usuario])
    if reporte is not None:
        with reporte.archivo.open("rb") as archivo:
            correo.attach(f"{reporte.cod_reporte}.pdf", archivo.read(), "application/pdf")
    correo.send()


def _avisar(operacion, detalle, usuario):
    """Una notificación del gerente que pidió el reporte, solo para el gerente."""
    operacion_realizada.send_robust(
        sender=None,
        usuario=usuario,
        operacion=operacion,
        detalle=detalle,
        exito=True,
        error=None,
        solo_gerente=True,
    )
