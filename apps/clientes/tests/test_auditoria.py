"""
Pruebas de los logs de auditoría de clientes (paso 2c de auditoría) — Gestión Gama.

Cada operación de clientes se hace por su pantalla (la reserva, por la página
pública del enlace; la notificación, por su tarea), como en las pruebas de
cada pantalla, y se verifica su log: el tipo, la operación, el módulo, el
usuario y las instancias anterior y posterior. Usan las mismas ayudas que las
pruebas de cada pantalla. El reloj, fijo.

Fuentes: RNF-01, RNF-03 y las decisiones del autor D-1152 a D-1158
(docs/Auditoria/pruebas/PRUEBAS_auditoria_ventas_clientes.md), con D-1136 a
D-1151.
"""

from datetime import date

import pytest
from django.core import mail
from django.test import Client
from freezegun import freeze_time

from apps.auditoria.models import LogAuditoria
from apps.clientes.models import Cliente
from apps.clientes.tasks import enviar_promocion
from apps.descuentos.models import DescPorPlazo
from apps.inventario.models import ProductoEmpaquetado
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.ventas.models import Reserva

from . import test_reserva_cliente as reserva
from . import test_vistas_abm as abm
from .conftest import en_hora, guardar_enlace, sin_avisos

pytestmark = pytest.mark.django_db

AHORA = "2026-11-22 10:00:00-03:00"
CODIGO = "codigo-de-noviembre"
MARIA = {
    "nombre_cliente": "María",
    "apellido_cliente": "López",
    "dni_cliente": "28555666",
    "correo_cliente": "maria.lopez@correo.com",
    "telefono_cliente": "3794555666",
}


# ---------------------------------------------------------------------------- ayudas


def logs(operacion=None):
    """Los logs (de la operación, si se indica), en el orden en que se registraron."""
    todos = LogAuditoria.objects.order_by("pk")
    return list(todos if operacion is None else todos.filter(operacion=operacion))


def el_log(operacion):
    """El único log de la operación."""
    [log] = logs(operacion)
    return log


def de_la_gerente(log, gerente, tipo):
    return (log.tipo_operacion, log.modulo, log.usuario, log.nombre_usuario) == (
        tipo,
        "Clientes",
        gerente,
        "Gabriela Gómez",
    )


def falla_el_log(monkeypatch, operacion):
    """Guardar el log de la operación falla; los demás se guardan."""
    guardar = LogAuditoria.save

    def save(log, *args, **kwargs):
        if log.operacion == operacion:
            raise RuntimeError("no se pudo guardar el log")
        return guardar(log, *args, **kwargs)

    monkeypatch.setattr(LogAuditoria, "save", save)


def reservar_cuatro(navegador):
    """Desde el enlace, reserva 4 unidades de TOR001, como se mostraron."""
    enviados = reserva.datos({"TOR001": "4"}, mostrados={"TOR001": ("2240.00", "20")})
    return reserva.enviar(navegador, reserva.URL_APLICAR, enviados, codigo=CODIGO)


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def reloj():
    with freeze_time(AHORA) as congelado:
        yield congelado


@pytest.fixture
def gerente(db):
    """La gerente Gabriela Gómez."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Gabriela",
        apellido_usuario="Gómez",
        correo_usuario="gerente@gama.com",
    )


@pytest.fixture
def navegador(client, gerente, reloj):
    """El navegador con la sesión de la gerente, iniciada a la hora del reloj."""
    client.force_login(gerente)
    return client


@pytest.fixture
def juan(db):
    """El cliente Juan Pérez (DNI 30111222), sin reservas."""
    return Cliente.crear("Juan", "Pérez", "30111222", "juan.perez@correo.com", "3794111222")


@pytest.fixture
def noviembre(datos_tornillos, juan, reloj):
    """
    TOR001 "Tornillo 6 mm" (stock 40, venta 2240,00) con el plazo vigente
    "Noviembre ferretero" (20 %, del 01/11 al 30/11) y el enlace de Juan Pérez,
    enviado el 22/11/2026 a las 09:00, sin usar.
    """
    tornillo = ProductoEmpaquetado.crear(**dict(datos_tornillos, nombre="Tornillo 6 mm"))
    with sin_avisos():
        plazo = DescPorPlazo.crear([tornillo], "Noviembre ferretero", 20, 1, 11, 30, 11)
    guardar_enlace(juan, plazo, CODIGO, en_hora(2026, 11, 22, 9))
    return plazo


# ############################################################################
# 1. LOS CLIENTES — D-1153
# ############################################################################


class TestLosClientes:
    def test_el_alta_de_un_cliente(self, navegador, gerente):
        """[CP-2090]"""
        abm.enviar(navegador, abm.URL_APLICAR_ALTA, MARIA)

        log = el_log("Alta de cliente")
        assert de_la_gerente(log, gerente, "Alta")
        assert log.instancia_anterior is None
        assert log.instancia_posterior == {"cliente": {**MARIA, "baja": False}}

    def test_la_modificacion_de_un_cliente(self, navegador, gerente, juan):
        """[CP-2091]"""
        abm.enviar(
            navegador,
            abm.URL_APLICAR_EDICION,
            abm.datos_modificacion(juan, telefono_cliente="3794999888"),
            juan.pk,
        )

        log = el_log("Modificación de cliente")
        assert de_la_gerente(log, gerente, "Modificación")
        antes, despues = log.instancia_anterior["cliente"], log.instancia_posterior["cliente"]
        assert (antes["telefono_cliente"], despues["telefono_cliente"]) == (
            "3794111222",
            "3794999888",
        )
        assert {**antes, "telefono_cliente": "3794999888"} == despues

    def test_la_baja_y_la_reactivacion_de_un_cliente(self, navegador, gerente, juan):
        """[CP-2092]"""
        abm.enviar(navegador, abm.URL_APLICAR_BAJA, {}, juan.pk)

        log = el_log("Baja de cliente")
        assert de_la_gerente(log, gerente, "Baja")
        assert log.instancia_anterior["cliente"]["baja"] is False
        assert log.instancia_posterior["cliente"]["baja"] is True
        assert log.instancia_posterior["cliente"]["dni_cliente"] == "30111222"

        abm.enviar(navegador, abm.URL_APLICAR_REACTIVAR, {}, juan.pk)

        log = el_log("Reactivación de cliente")
        assert de_la_gerente(log, gerente, "Modificación")
        assert log.instancia_anterior["cliente"]["baja"] is True
        assert log.instancia_posterior["cliente"]["baja"] is False


# ############################################################################
# 2. LA NUEVA RESERVA Y LA NOTIFICACIÓN — D-1152, D-1157
# ############################################################################


class TestLaReservaYLaNotificacion:
    def test_la_nueva_reserva_desde_el_enlace(self, noviembre, reloj):
        """[CP-2093]"""
        reservar_cuatro(Client())

        log = el_log("Nueva reserva")
        assert (log.tipo_operacion, log.modulo, log.usuario, log.nombre_usuario) == (
            "Alta",
            "Clientes",
            None,
            "Sistema",
        )
        assert log.instancia_anterior == {
            "enlace": {
                "cliente": "Pérez, Juan",
                "descuento": "Noviembre ferretero",
                "codigo_enlace": "(dato protegido)",
                "fecha_hora_uso": None,
            }
        }
        despues = log.instancia_posterior
        assert (
            despues["reserva"]["cod_reserva"],
            despues["reserva"]["cliente"],
            despues["reserva"]["estado"],
        ) == ("RVA-00000001", "Pérez, Juan", "Pendiente")
        [item] = despues["reserva"]["items"]
        assert (item["cod_producto"], item["cantidad"], item["porcentaje_desc"]) == (
            "TOR001",
            "4.00",
            20,
        )
        assert item["descuento"] == "Noviembre ferretero"
        assert despues["enlace"] == {
            "cliente": "Pérez, Juan",
            "descuento": "Noviembre ferretero",
            "codigo_enlace": "(dato protegido)",
            "fecha_hora_uso": "2026-11-22T10:00:00-03:00",
        }

    def test_si_el_log_de_la_nueva_reserva_falla_no_se_registra(
        self, noviembre, reloj, monkeypatch
    ):
        """[CP-2094]"""
        falla_el_log(monkeypatch, "Nueva reserva")

        respuesta = reservar_cuatro(Client())

        assert not Reserva.objects.exists()
        assert reserva.enlace(CODIGO).fecha_hora_uso is None
        assert logs() == []
        assert reserva.dice(respuesta, reserva.FALLA)

    def test_la_notificacion_de_una_promocion_no_deja_log(self, noviembre, reloj):
        """[CP-2095]"""
        Cliente.crear("María", "López", "28555666", "maria.lopez@correo.com", "3794555666")

        enviar_promocion(noviembre.pk, fecha=date(2026, 11, 22))

        assert sorted(correo.to[0] for correo in mail.outbox) == [
            "juan.perez@correo.com",
            "maria.lopez@correo.com",
        ]
        assert logs() == []
