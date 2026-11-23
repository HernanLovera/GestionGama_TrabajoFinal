"""
Tareas programadas del módulo de Usuarios — Gestión Gama.

Celery descubre este archivo solo, gracias al autodiscover_tasks() de
config/celery.py: no hace falta registrarlo en ningún lado.
"""

import logging
from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.contrib.sessions.models import Session
from django.core.mail import send_mail
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada

from .auditoria import registrar_vencida
from .models import Registro, Usuario
from .servicios import es_gerente

# El registro va al log de la aplicación: la salida del worker puede no ser
# visible, y el log permite revisar después qué correos fallaron.
registro = logging.getLogger(__name__)


@shared_task(name="apps.usuarios.tasks.avisar_sesiones_vencidas")
def avisar_sesiones_vencidas():
    """
    Avisa al gerente de cada sesión de un usuario que venció por inactividad, y
    la borra. Las sesiones vencidas sin usuario se borran sin avisar.

    Django no borra solo las sesiones vencidas: quedan guardadas hasta que
    alguien las limpia. Por eso esta tarea, que corre cada 5 minutos, es la que
    se entera de que una sesión venció. La sesión dura dos horas desde la última
    actividad, así que la última actividad es dos horas antes del vencimiento.
    """
    for sesion in Session.objects.filter(expire_date__lt=timezone.now()):
        id_usuario = sesion.get_decoded().get("_auth_user_id")
        usuario = Usuario.objects.filter(pk=id_usuario).first() if id_usuario else None
        if usuario is not None:
            vencimiento = timezone.localtime(sesion.expire_date)
            ultima_actividad = vencimiento - timedelta(seconds=settings.SESSION_COOKIE_AGE)
            # Si falla el log, la sesión queda para la corrida siguiente: vencida,
            # no sirve para entrar.
            try:
                registrar_vencida(usuario, ultima_actividad, vencimiento)
            except Exception as falla:
                registro.exception("No se pudo registrar la sesión vencida de %s.", usuario)
                operacion_realizada.send_robust(
                    sender=None,
                    usuario=None,
                    operacion="Sesión vencida",
                    detalle=f"{usuario}",
                    exito=False,
                    error=str(falla),
                    solo_gerente=True,
                )
                continue
            operacion_realizada.send_robust(
                sender=None,
                usuario=None,
                operacion="Sesión vencida",
                detalle=(
                    f"{usuario}: la sesión venció por inactividad a las "
                    f"{vencimiento:%H:%M} (última actividad: {ultima_actividad:%H:%M})."
                ),
                exito=True,
                error=None,
                solo_gerente=True,
            )
        sesion.delete()


@shared_task(name="apps.usuarios.tasks.avisar_registro")
def avisar_registro(id_usuario):
    """
    Le manda al gerente el correo de una solicitud de registro, con los datos
    del solicitante (nunca la contraseña). Si el correo no se puede enviar, el
    registro ya quedó hecho y el gerente igual tiene la notificación del
    sistema: se deja constancia en el log y la tarea termina.
    """
    usuario = Usuario.objects.get(pk=id_usuario)
    gerente = next((u for u in Usuario.objects.all() if es_gerente(u)), None)
    if gerente is None:
        return
    cuerpo = (
        f"Hola {gerente.nombre_usuario}:\n\n"
        f"{usuario} solicitó registrarse en el sistema con estos datos:\n"
        f"- DNI: {usuario.dni_usuario}\n"
        f"- Correo: {usuario.correo_usuario}\n"
        f"- Teléfono: {usuario.telefono_usuario}\n"
        f"- Dirección: {usuario.direccion_usuario}\n\n"
        "Podés confirmar o rechazar la solicitud desde la pantalla de usuarios.\n\n"
        "-Gama"
    )
    try:
        send_mail(f"Nueva solicitud de registro: {usuario}", cuerpo, None, [gerente.correo_usuario])
    except Exception:
        registro.exception("No se pudo avisar al gerente de la solicitud de registro.")


@shared_task(name="apps.usuarios.tasks.vencer_registros")
def vencer_registros():
    """
    Pasa a Vencido los registros que pasaron una hora sin que el solicitante
    confirmara su correo.
    """
    Registro.vencer()
