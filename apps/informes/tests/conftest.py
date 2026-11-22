"""
Fixtures de las pruebas del módulo de Informes — Gestión Gama.

Construidas a partir de la documentación del proyecto (TF, modelo relacional
y decisiones del autor registradas en
docs/Informes/pruebas/PRUEBAS_informes_modelos.md). Los informes, las ventas y
las reservas se guardan directamente en la base, con sus datos ya válidos:
generar un informe, con su cálculo y su PDF, es de los pasos 2 a 4 (D-1051).
Los archivos se guardan en una carpeta temporal, no en la del sistema.
"""

from datetime import date, datetime
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.clientes.models import Cliente
from apps.informes.models import InformeVenReserva, InformeVenta, InformeVenVenta
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.ventas.models import Reserva, Venta
from apps.ventas.tests.conftest import datos_reserva, datos_venta, momento


def en_hora(dia, mes, hora, minuto=0):
    """Fecha y hora de 2026, en la zona horaria del sistema."""
    return timezone.make_aware(datetime(2026, mes, dia, hora, minuto))


def datos_informe(numero=1, **cambios):
    """
    Datos válidos del informe automático INF-<numero>, sin usuario, creado el
    01/11/2026 a las 00:00, del período 01/10/2026 al 31/10/2026, con el
    archivo informes/INF-<numero>.pdf.
    """
    datos = {
        "cod_informe": f"INF-{numero:08d}",
        "usuario": None,
        "es_automatico": True,
        "fecha_hora_creacion": en_hora(1, 11, 0),
        "periodo_desde": date(2026, 10, 1),
        "periodo_hasta": date(2026, 10, 31),
        "archivo": f"informes/INF-{numero:08d}.pdf",
    }
    datos.update(cambios)
    return datos


def guardar_informe(numero=1, ventas=(), reservas=(), **cambios):
    """Guarda directamente en la base el informe, con sus ventas y sus reservas."""
    informe = InformeVenta.objects.create(**datos_informe(numero, **cambios))
    for venta in ventas:
        InformeVenVenta.objects.create(informe=informe, venta=venta)
    for reserva in reservas:
        InformeVenReserva.objects.create(informe=informe, reserva=reserva)
    return informe


# Un informe manual de la gerente, creado el 20/11/2026 a las 22:05 (D-1048).
def manual(gerente):
    return {
        "usuario": gerente,
        "es_automatico": False,
        "fecha_hora_creacion": en_hora(20, 11, 22, 5),
    }


@pytest.fixture(autouse=True)
def archivos_temporales(settings, tmp_path):
    """Los archivos de las pruebas, en una carpeta temporal (D-1051)."""
    settings.MEDIA_ROOT = tmp_path
    return tmp_path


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
    """El usuario cajero1 (empleado)."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="cajero1@gama.com")


@pytest.fixture
def cliente(db):
    """El cliente Juan Pérez (DNI 30111222)."""
    return Cliente.objects.create(
        nombre_cliente="Juan",
        apellido_cliente="Pérez",
        dni_cliente="30111222",
        correo_cliente="juan.perez@correo.com",
        telefono_cliente="3794111222",
        baja=False,
    )


@pytest.fixture
def ventas(cajero):
    """
    Las ventas de octubre de 2026 de cajero1: VTA-00000001, exitosa (26/10 a
    las 10:30, total 900,00), y VTA-00000002 (27/10 a las 11:00, ganancia
    200,00), anulada por "Mercadería defectuosa" el 27/10 a las 12:00 (pérdida
    por anulación 700,00).
    """
    exitosa = Venta.objects.create(**datos_venta(cajero))
    anulada = Venta.objects.create(
        **datos_venta(
            cajero,
            cod_venta="VTA-00000002",
            fecha_hora=momento(27, 11),
            estado="Anulada",
            razon_anulacion="Mercadería defectuosa",
            fecha_hora_anulacion=momento(27, 12),
            perdida_anulacion=Decimal("700.00"),
        )
    )
    return exitosa, anulada


@pytest.fixture
def reservas(cliente):
    """
    Las reservas de Juan Pérez: RVA-00000001 (26/10 a las 09:00), confirmada
    el 26/10 a las 10:00, y RVA-00000002 (27/10 a las 09:00), anulada el 27/10
    a las 10:00.
    """
    confirmada = Reserva.objects.create(
        **datos_reserva(cliente, estado="Confirmada", fecha_hora_finalizacion=momento(26, 10))
    )
    anulada = Reserva.objects.create(
        **datos_reserva(
            cliente,
            cod_reserva="RVA-00000002",
            fecha_hora_reservado=momento(27, 9),
            fecha_hora_finalizacion=momento(27, 10),
            estado="Anulada",
        )
    )
    return confirmada, anulada
