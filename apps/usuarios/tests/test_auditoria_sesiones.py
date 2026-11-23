"""
Pruebas de los logs de auditoría de las sesiones (paso 3 de auditoría) — Gestión Gama.

Cada inicio de sesión, bloqueo, cierre y sesión vencida se hace por su
pantalla o su tarea, como en las pruebas de la sesión, y se verifica su log: el
tipo, la operación, el módulo, el usuario y la instancia posterior. Usan las
mismas ayudas que las pruebas de la sesión. El reloj, fijo; Google, simulado.

Fuentes: RNF-01, RNF-03 y las decisiones del autor D-1182 a D-1187
(docs/Auditoria/pruebas/PRUEBAS_auditoria_sesiones.md), con D-1136 a D-1144.
"""

import pytest
from django.contrib.sessions.models import Session
from django.core.cache import cache
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.auditoria.models import LogAuditoria
from apps.comun.operaciones import operacion_realizada
from apps.roles.models import Rol
from apps.usuarios.tasks import avisar_sesiones_vencidas

from . import test_google as con_google
from . import test_sesion as sesion
from .ayudantes import CONTRASENA, crear_usuario
from .test_vincular_google import google  # noqa: F401 (la fixture que simula a Google)

pytestmark = pytest.mark.django_db

AHORA = "2026-11-23 10:00:00-03:00"
DISPOSITIVO = "192.168.100.20"
MARTIN_GOOGLE = {
    "id": "google-martin",
    "nombre": "Martín",
    "apellido": "Sosa",
    "correo": "martin@gama.com",
    "verificado": True,
}


# ---------------------------------------------------------------------------- ayudas


def logs(operacion=None):
    """Los logs (de la operación, si se indica), en el orden en que se registraron."""
    todos = LogAuditoria.objects.order_by("pk")
    return list(todos if operacion is None else todos.filter(operacion=operacion))


def de(log, quien, tipo):
    """El log es de ese tipo, del módulo de usuarios y de quien la hizo (o del sistema)."""
    nombre = "Sistema" if quien is None else f"{quien.nombre_usuario} {quien.apellido_usuario}"
    return (log.tipo_operacion, log.modulo, log.usuario, log.nombre_usuario) == (
        tipo,
        "Usuarios",
        quien,
        nombre,
    )


def falla_el_log(monkeypatch):
    def falla(self, *args, **kwargs):
        raise RuntimeError("no se pudo guardar el log")

    monkeypatch.setattr(LogAuditoria, "save", falla)


def fallidos(anuncios, operacion):
    return [a for a in anuncios if a["operacion"] == operacion and not a["exito"]]


def fallar_cinco_veces(client):
    for _ in range(5):
        respuesta = sesion.entrar(client, "martin@gama.com", "Equivocada#1", DISPOSITIVO)
    return respuesta


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture(autouse=True)
def cache_vacia():
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def reloj():
    with freeze_time(AHORA) as congelado:
        yield congelado


@pytest.fixture
def martin(db):
    """El empleado activo Martín Sosa (martin@gama.com), con su cuenta de Google vinculada."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Martín",
        apellido_usuario="Sosa",
        correo_usuario="martin@gama.com",
        id_google_usuario="google-martin",
    )


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


# ############################################################################
# LAS SESIONES — D-1182 a D-1186
# ############################################################################


class TestLasSesiones:
    def test_el_inicio_de_sesion(self, client, martin, reloj, google):  # noqa: F811
        """[CP-2139]"""
        sesion.entrar(client, "martin@gama.com", CONTRASENA, DISPOSITIVO)
        con_google.ir_y_volver(Client(), google, con_google.URL_INICIAR, MARTIN_GOOGLE)

        primero, segundo = logs("Inicio de sesión")
        for log in (primero, segundo):
            assert de(log, martin, "Inicio de sesión")
            assert log.instancia_anterior is None
        assert primero.instancia_posterior == {
            "sesión": {"método": "Correo y contraseña", "dispositivo": DISPOSITIVO}
        }
        assert segundo.instancia_posterior["sesión"]["método"] == "Google"

    def test_si_falla_el_log_del_inicio(self, client, martin, reloj, monkeypatch):
        """[CP-2140]"""
        falla_el_log(monkeypatch)

        respuesta = sesion.entrar(client, "martin@gama.com", CONTRASENA, DISPOSITIVO)

        assert not sesion.con_sesion(client)
        assert logs() == []
        assert "No se pudo iniciar sesión. Intente nuevamente." in sesion.texto(respuesta)

    def test_el_bloqueo(self, client, martin, reloj):
        """[CP-2141]"""
        fallar_cinco_veces(client)

        log = logs("Inicio de sesión bloqueado")
        assert len(log) == 1
        [log] = log
        assert de(log, None, "Inicio de sesión")
        assert log.instancia_anterior is None
        assert log.instancia_posterior == {
            "bloqueo": {
                "dispositivo": DISPOSITIVO,
                "correo": "martin@gama.com",
                "intentos": 5,
                "hasta": "2026-11-23T10:00:20-03:00",
            }
        }
        assert len(logs()) == 1

    def test_si_falla_el_log_del_bloqueo(self, client, martin, reloj, anuncios, monkeypatch):
        """[CP-2142]"""
        falla_el_log(monkeypatch)

        fallar_cinco_veces(client)
        assert logs() == []
        assert len(fallidos(anuncios, "Inicio de sesión bloqueado")) == 1

        respuesta = sesion.entrar(client, "martin@gama.com", CONTRASENA, DISPOSITIVO)
        assert sesion.BLOQUEO in sesion.texto(respuesta)
        assert not sesion.con_sesion(client)

    def test_el_cierre_de_sesion(self, client, martin, reloj, anuncios, monkeypatch):
        """[CP-2143]"""
        client.force_login(martin)
        sesion.cerrar(client)

        log = logs("Cierre de sesión")
        assert len(log) == 1
        assert de(log[0], martin, "Cierre de sesión")
        assert (log[0].instancia_anterior, log[0].instancia_posterior) == (None, None)
        assert not sesion.con_sesion(client)

        # Paso 2: con el log fallando, se cierra igual.
        client.force_login(martin)
        falla_el_log(monkeypatch)
        sesion.cerrar(client)

        assert not sesion.con_sesion(client)
        assert len(fallidos(anuncios, "Cierre de sesión")) == 1

    def test_la_sesion_vencida(self, martin):
        """[CP-2144]"""
        clave = sesion.guardar_sesion(martin, sesion.en_hora(2026, 11, 23, 12))

        with freeze_time("2026-11-23 12:05:00-03:00"):
            avisar_sesiones_vencidas()

        log = logs("Sesión vencida")
        assert len(log) == 1
        assert de(log[0], None, "Cierre de sesión")
        assert log[0].instancia_anterior is None
        assert log[0].instancia_posterior == {
            "sesión": {
                "usuario": "Martín Sosa",
                "última actividad": "2026-11-23T10:00:00-03:00",
                "vencimiento": "2026-11-23T12:00:00-03:00",
            }
        }
        assert not Session.objects.filter(session_key=clave).exists()

    def test_si_falla_el_log_de_la_sesion_vencida(self, martin, anuncios, monkeypatch):
        """[CP-2145]"""
        clave = sesion.guardar_sesion(martin, sesion.en_hora(2026, 11, 23, 12))
        guardar = LogAuditoria.save
        falla_el_log(monkeypatch)

        # Paso 1: la tarea, con el log fallando.
        with freeze_time("2026-11-23 12:05:00-03:00"):
            avisar_sesiones_vencidas()
        assert Session.objects.filter(session_key=clave).exists()
        assert logs() == []
        assert len(fallidos(anuncios, "Sesión vencida")) == 1

        # Paso 2: la sesión vencida no sirve para entrar.
        navegador = Client()
        navegador.cookies["sessionid"] = clave
        with freeze_time("2026-11-23 12:06:00-03:00"):
            respuesta = navegador.get(reverse("inventario:inventario"))
        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

        # Paso 3: la corrida siguiente, sin fallas, la registra y la borra.
        monkeypatch.setattr(LogAuditoria, "save", guardar)
        with freeze_time("2026-11-23 12:10:00-03:00"):
            avisar_sesiones_vencidas()
        assert len(logs("Sesión vencida")) == 1
        assert not Session.objects.filter(session_key=clave).exists()
