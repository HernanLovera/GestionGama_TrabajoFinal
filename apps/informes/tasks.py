"""
Tareas en segundo plano del módulo de Informes — Gestión Gama.

El informe mensual automático: cada noche se revisa si el último mes cerrado
ya tiene su informe automático y, si no, se genera, se le manda al gerente
por correo con el PDF y se le avisa. El informe a pedido: el gerente lo pide
desde la pantalla de informes y se genera acá, para no hacerlo esperar.
"""

import logging
from datetime import date, timedelta

from celery import shared_task
from django.core.cache import cache
from django.core.mail import EmailMessage
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada
from apps.usuarios.models import Usuario

from .graficos import MESES
from .models import InformeVenta

# El registro va al log de la aplicación: la salida del worker puede no ser
# visible en el servidor.
registro = logging.getLogger(__name__)

# La marca, en la caché, de que se está generando un informe a pedido: la
# pone la pantalla al pedirlo y la quita la tarea al terminar de generarlo.
MARCA_A_PEDIDO = "informes:a_pedido_en_curso"


@shared_task(name="apps.informes.tasks.generar_informe_mensual")
def generar_informe_mensual(fecha=None):
    """
    Tarea de cada noche, a las 00:10.

    Si el último mes cerrado (el anterior al de la fecha) todavía no tiene su
    informe automático, lo genera, se lo manda al gerente por correo con el
    PDF y le avisa. Si ya lo tiene, no hace nada: así el día 1 se genera el
    del mes que terminó y, si ese día el servidor estuvo apagado, la primera
    noche en que vuelve a correr. Si la generación falla, no queda nada, se
    avisa al gerente y se vuelve a intentar la noche siguiente; si falla el
    correo, el informe queda guardado y se avisa que no se envió.

    Celery la llama sin datos; la fecha se recibe para poder probarla.
    """
    fecha = fecha or timezone.localdate()
    hasta = fecha.replace(day=1) - timedelta(days=1)
    desde = hasta.replace(day=1)
    automaticos = InformeVenta.objects.filter(es_automatico=True)
    if automaticos.filter(periodo_desde=desde, periodo_hasta=hasta).exists():
        return

    mes = f"{MESES[desde.month - 1]} {desde.year}"
    try:
        informe = InformeVenta.generar(desde, hasta)
    except Exception:
        registro.exception("No se pudo generar el informe mensual de %s.", mes)
        _avisar(
            "Informe mensual no generado",
            f"No se pudo generar el informe de {mes.lower()}: se intentará de nuevo la "
            "noche siguiente.",
        )
        return

    try:
        _enviar(
            f"Informe mensual de ventas — {mes}",
            f"Se generó el informe mensual de ventas {informe.cod_informe}, del "
            f"{informe.periodo_desde:%d/%m/%Y} al {informe.periodo_hasta:%d/%m/%Y}. Lo "
            "encontrás adjunto y en la pantalla de informes.",
            informe,
        )
    except Exception:
        registro.exception("No se pudo enviar el informe mensual %s.", informe.cod_informe)
        _avisar(
            "Informe mensual sin enviar",
            f"El informe {informe.cod_informe} ({mes.lower()}) se guardó, pero no se pudo "
            "enviar por correo: consúltelo desde la pantalla de informes.",
        )
    else:
        _avisar("Informe mensual generado", f"{informe.cod_informe} ({mes.lower()})")


@shared_task(name="apps.informes.tasks.generar_informe_a_pedido")
def generar_informe_a_pedido(desde, hasta, usuario_pk):
    """
    El informe a pedido del gerente, del primer día del mes de inicio al
    último del de finalización (las fechas llegan en formato aaaa-mm-dd).

    Lo genera, quita la marca de que se está generando (salga bien o mal, antes
    de los correos, para que el gerente pueda pedir otro enseguida) y se lo
    manda por correo con el PDF. Las notificaciones son operaciones del
    gerente, solo para el gerente. Si falla el correo, el informe queda
    guardado y se notifica que no se envió; si falla la generación, no queda
    nada, se notifica y se le avisa por correo que lo vuelva a pedir.
    """
    desde, hasta = date.fromisoformat(desde), date.fromisoformat(hasta)
    usuario = Usuario.objects.get(pk=usuario_pk)
    periodo = InformeVenta(periodo_desde=desde, periodo_hasta=hasta).nombre_del_periodo
    try:
        informe = InformeVenta.generar(desde, hasta, usuario)
    except Exception:
        informe = None
        registro.exception("No se pudo generar el informe a pedido de %s.", periodo)
    finally:
        cache.delete(MARCA_A_PEDIDO)

    if informe is None:
        _avisar(
            "Informe de ventas no generado",
            f"No se pudo generar el informe de {periodo.lower()}: vuelva a pedirlo desde la "
            "pantalla de informes.",
            usuario,
        )
        inicio, fin = (f"{MESES[dia.month - 1].lower()} del {dia.year}" for dia in (desde, hasta))
        try:
            _enviar(
                f"Informe de ventas no generado — {periodo}",
                f"No se pudo generar el informe de ventas de {inicio} a {fin}. Vuelva a pedirlo "
                "desde la pantalla de informes.",
            )
        except Exception:
            registro.exception("No se pudo avisar por correo la falla del informe de %s.", periodo)
        return

    try:
        _enviar(
            f"Informe de ventas — {periodo}",
            f"Se generó el informe de ventas {informe.cod_informe}, del {desde:%d/%m/%Y} al "
            f"{hasta:%d/%m/%Y}, a pedido de {usuario.nombre_usuario} {usuario.apellido_usuario}. "
            "Lo encontrás adjunto y en la pantalla de informes.",
            informe,
        )
    except Exception:
        registro.exception("No se pudo enviar el informe a pedido %s.", informe.cod_informe)
        _avisar(
            "Informe de ventas sin enviar",
            f"El informe {informe.cod_informe} ({periodo.lower()}) se guardó, pero no se pudo "
            "enviar por correo: consúltelo desde la pantalla de informes.",
            usuario,
        )
    else:
        _avisar("Informe de ventas generado", f"{informe.cod_informe} ({periodo.lower()})", usuario)


def _enviar(asunto, cuerpo, informe=None):
    """Le manda un correo al gerente (hay uno solo); con el informe, su PDF adjunto."""
    gerente = Usuario.objects.get(roles__pk=1)
    correo = EmailMessage(asunto, f"{cuerpo}\n\n-Gama", None, [gerente.correo_usuario])
    if informe is not None:
        with informe.archivo.open("rb") as archivo:
            correo.attach(f"{informe.cod_informe}.pdf", archivo.read(), "application/pdf")
    correo.send()


def _avisar(operacion, detalle, usuario=None):
    """Una notificación solo para el gerente: del sistema, o del usuario que la causó."""
    operacion_realizada.send_robust(
        sender=None,
        usuario=usuario,
        operacion=operacion,
        detalle=detalle,
        exito=True,
        error=None,
        solo_gerente=True,
    )
