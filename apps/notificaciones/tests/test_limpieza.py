"""
Pruebas de la limpieza de las notificaciones viejas (paso 6 de notificaciones) — Gestión Gama.

La tarea diaria borra las notificaciones de 30 días o más, leídas o no, con sus
copias, sin dejar log de auditoría ni notificación. Se la llama directamente,
con la hora del sistema fija en el 23/11/2026 a las 00:15; y se verifica que
esté programada.

Fuentes: D-1242 y las decisiones del autor D-1273 a D-1275
(docs/Notificaciones/pruebas/PRUEBAS_notificaciones_avisos_y_limpieza.md).

Los nombres nuevos: la tarea apps.notificaciones.tasks.borrar_notificaciones_viejas.
"""

from datetime import datetime

import pytest
from celery.schedules import crontab
from django.conf import settings
from django.utils import timezone
from freezegun import freeze_time

from apps.auditoria.models import LogAuditoria
from apps.notificaciones.models import Notificacion, UsuarioNotificacion
from apps.notificaciones.tasks import borrar_notificaciones_viejas
from apps.roles.models import Rol
from apps.usuarios.models import Usuario
from apps.usuarios.tests.ayudantes import crear_usuario

pytestmark = pytest.mark.django_db

TAREA = "apps.notificaciones.tasks.borrar_notificaciones_viejas"


def momento(dia, mes, hora, minuto=0):
    """Fecha y hora de 2026, en la hora de Argentina."""
    return timezone.make_aware(datetime(2026, mes, dia, hora, minuto))


AHORA = momento(23, 11, 0, 15)


@pytest.fixture
def reloj():
    """La hora del sistema: el 23/11/2026 a las 00:15."""
    with freeze_time(AHORA) as congelado:
        yield congelado


@pytest.fixture
def usuarios(db):
    """La gerente, Martín y Ana."""
    return {
        "gerente": crear_usuario(roles=Rol.objects.filter(pk=1), correo_usuario="gerente@gama.com"),
        "martin": crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="martin@gama.com"),
        "ana": crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="ana@gama.com"),
    }


def guardar(mensaje, cuando, usuarios, leida=False):
    """La notificación, del sistema, con copias para Martín y la gerente."""
    notificacion = Notificacion.objects.create(
        mensaje=mensaje,
        operacion="Vencimiento de lotes",
        usuario=None,
        nombre_usuario="Sistema",
        exito=True,
        fecha_hora=cuando,
    )
    for usuario, canal in (
        (usuarios["martin"], "Personal"),
        (usuarios["gerente"], "Personal"),
        (usuarios["gerente"], "Gestión"),
    ):
        UsuarioNotificacion.objects.create(
            notificacion=notificacion, usuario=usuario, canal=canal, leida=leida
        )
    return notificacion


def mensajes():
    return sorted(Notificacion.objects.values_list("mensaje", flat=True))


class TestLaLimpieza:
    def test_borrar_las_notificaciones_de_30_dias_o_mas(self, reloj, usuarios):
        """[CP-2241]"""
        guardar("A", momento(24, 10, 0, 15), usuarios)
        b = guardar("B", momento(24, 10, 0, 16), usuarios)
        guardar("C", momento(1, 10, 9), usuarios, leida=True)
        d = guardar("D", momento(22, 11, 18), usuarios)

        borrar_notificaciones_viejas()

        assert mensajes() == ["B", "D"]
        assert UsuarioNotificacion.objects.count() == 6
        assert set(UsuarioNotificacion.objects.values_list("notificacion_id", flat=True)) == {
            b.pk,
            d.pk,
        }
        assert Usuario.objects.count() == 3

    def test_la_limpieza_no_deja_rastro(self, reloj, usuarios):
        """[CP-2242]"""
        logs = LogAuditoria.objects.count()

        # Paso 1: con una notificación vieja.
        guardar("A", momento(24, 10, 0, 15), usuarios)
        borrar_notificaciones_viejas()
        assert Notificacion.objects.count() == 0
        assert LogAuditoria.objects.count() == logs

        # Paso 2: sin notificaciones.
        borrar_notificaciones_viejas()
        assert Notificacion.objects.count() == 0
        assert LogAuditoria.objects.count() == logs

    def test_la_tarea_programada(self):
        """[CP-2243]"""
        programadas = [
            entrada
            for entrada in settings.CELERY_BEAT_SCHEDULE.values()
            if entrada["task"] == TAREA
        ]
        assert len(programadas) == 1
        assert programadas[0]["schedule"] == crontab(hour=0, minute=15)
