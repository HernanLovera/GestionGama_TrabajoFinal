"""
Fixtures de las pruebas del módulo de Notificaciones — Gestión Gama.

Construidas a partir de la documentación del proyecto (CU-116 a CU-118,
RNF-10, el modelo relacional y las decisiones del autor registradas en
docs/Notificaciones/pruebas/PRUEBAS_notificaciones_modelos.md). Las
notificaciones y sus destinatarios se guardan directamente en la base, con sus
datos ya válidos (D-1243).
"""

from datetime import datetime

import pytest
from django.utils import timezone

from apps.notificaciones.models import Notificacion, UsuarioNotificacion
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario


def en_hora(dia, mes, hora, minuto=0):
    """Fecha y hora de 2026, en la zona horaria del sistema."""
    return timezone.make_aware(datetime(2026, mes, dia, hora, minuto))


def nombre_de(usuario):
    """El nombre que guarda la notificación: el del usuario, o "Sistema" sin usuario (D-1239)."""
    if usuario is None:
        return "Sistema"
    return f"{usuario.nombre_usuario} {usuario.apellido_usuario}"


def datos_notificacion(usuario=None, **cambios):
    """
    Datos válidos de la notificación del alta de TOR001, del 23/11/2026 a las
    10:00, que salió bien; del usuario, o del sistema si no se indica.
    """
    datos = {
        "mensaje": 'Ana Prueba dio de alta el producto TOR001 "Caja de tornillos 6x40".',
        "operacion": "Alta de producto",
        "usuario": usuario,
        "nombre_usuario": nombre_de(usuario),
        "exito": True,
        "fecha_hora": en_hora(23, 11, 10),
    }
    datos.update(cambios)
    return datos


def guardar_notificacion(usuario=None, **cambios):
    """Guarda directamente en la base la notificación, con esos cambios."""
    return Notificacion.objects.create(**datos_notificacion(usuario, **cambios))


def guardar_destinatario(notificacion, usuario, canal="Personal"):
    """Guarda directamente en la base el destinatario, sin leer."""
    return UsuarioNotificacion.objects.create(
        notificacion=notificacion, usuario=usuario, canal=canal
    )


@pytest.fixture
def gerente(db):
    """La gerente Gabriela Gómez (gerente@gama.com)."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Gabriela",
        apellido_usuario="Gómez",
        correo_usuario="gerente@gama.com",
    )


@pytest.fixture
def cajero(db):
    """El empleado cajero1 (Ana Prueba)."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="cajero1@gama.com")


@pytest.fixture
def cajero2(db):
    """El empleado cajero2 (Ana Prueba)."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="cajero2@gama.com")


@pytest.fixture
def alta(cajero):
    """La notificación "Alta de producto" de cajero1 (CP-2200), guardada."""
    return guardar_notificacion(cajero)


@pytest.fixture
def modificacion(cajero):
    """La notificación "Modificación de producto" de cajero1, que falló (CP-2200), guardada."""
    return guardar_notificacion(
        cajero,
        mensaje='No se pudo modificar el producto TOR001 "Caja de tornillos 6x40".',
        operacion="Modificación de producto",
        exito=False,
    )
