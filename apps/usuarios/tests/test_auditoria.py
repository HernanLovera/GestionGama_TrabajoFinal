"""
Pruebas de los logs de auditoría de usuarios (paso 2d de auditoría) — Gestión Gama.

Cada operación de usuarios se hace por su pantalla (el registro, por las
páginas públicas; los vencimientos, por su tarea), como en las pruebas de cada
pantalla, y se verifica su log: el tipo, la operación, el módulo, el usuario y
las instancias anterior y posterior. Usan las mismas ayudas que las pruebas de
cada pantalla. El reloj, fijo; Google, simulado.

Fuentes: RNF-01, RNF-03 y las decisiones del autor D-1159 a D-1166
(docs/Auditoria/pruebas/PRUEBAS_auditoria_usuarios_roles.md), con D-1136 a
D-1158.
"""

import json
import logging
from datetime import datetime

import pytest
from django.contrib.auth.hashers import make_password
from django.urls import reverse
from django.utils import timezone
from freezegun import freeze_time

from apps.auditoria.models import LogAuditoria
from apps.comun.operaciones import operacion_realizada
from apps.roles.models import Permiso, Rol
from apps.usuarios.models import Registro, Usuario
from apps.usuarios.tasks import vencer_registros

from . import test_baja_usuario as baja
from . import test_confirmar_registro as solicitudes
from . import test_google as con_google
from . import test_mi_cuenta as cuenta
from . import test_modificar_roles as roles
from . import test_reactivar_usuario as reactivar
from . import test_registro as registro
from . import test_vincular_google as vincular
from .ayudantes import CONTRASENA, crear_usuario
from .test_vincular_google import google  # noqa: F401 (la fixture que simula a Google)

pytestmark = pytest.mark.django_db

AHORA = "2026-11-22 10:00:00-03:00"
PROTEGIDO = "(dato protegido)"
NO_SE_PROCESO = (
    "Hubo un problema y su solicitud de registro no pudo procesarse. Intente nuevamente."
)
NO_SE_CONFIRMO = "No se pudo confirmar el correo. Intente nuevamente."
LUCIA = {
    "id": "112233445566",
    "nombre": "Lucía",
    "apellido": "Fernández",
    "correo": "lucia@gmail.com",
    "verificado": True,
}
DATOS_DE_LUCIA = {
    "nombre_usuario": "Lucía",
    "apellido_usuario": "Fernández",
    "dni_usuario": "33444555",
    "telefono_usuario": "3874555666",
    "direccion_usuario": "Mitre 450, Salta",
}
MARTIN_GOOGLE = {
    "id": "998877665544",
    "nombre": "Martín",
    "apellido": "Sosa",
    "correo": "martin.sosa@gmail.com",
    "verificado": True,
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


def de(log, quien, tipo):
    """El log es de ese tipo, del módulo de usuarios y de quien la hizo (o del sistema)."""
    nombre = "Sistema" if quien is None else f"{quien.nombre_usuario} {quien.apellido_usuario}"
    return (log.tipo_operacion, log.modulo, log.usuario, log.nombre_usuario) == (
        tipo,
        "Usuarios",
        quien,
        nombre,
    )


def en_hora(hora, minuto=0):
    return timezone.make_aware(datetime(2026, 11, 22, hora, minuto))


def guardar_registro(nombre, apellido, dni, correo, hecho):
    """Guarda en la base un registro sin confirmar, hecho en ese momento."""
    return Registro.objects.create(
        nombre_registro=nombre,
        apellido_registro=apellido,
        dni_registro=dni,
        correo_registro=correo,
        telefono_registro="3874000000",
        direccion_registro="Calle de Prueba 100, Salta",
        contrasena_registro=make_password(CONTRASENA),
        fecha_hora_registro=hecho,
        estado=Registro.Estado.SIN_CONFIRMAR,
    )


def falla_el_log(monkeypatch, cuando=lambda log: True):
    """Guardar un log falla si cumple la condición; los demás se guardan."""
    guardar = LogAuditoria.save

    def save(log, *args, **kwargs):
        if cuando(log):
            raise RuntimeError("no se pudo guardar el log")
        return guardar(log, *args, **kwargs)

    monkeypatch.setattr(LogAuditoria, "save", save)


def del_registro_de(correo):
    """El log es de un registro con ese correo."""

    def cuando(log):
        anterior = log.instancia_anterior or {}
        return anterior.get("registro", {}).get("correo_registro") == correo

    return cuando


def sin_datos_de_sesion(datos):
    """El usuario de una instancia no tiene el último inicio de sesión ni el tema."""
    return "last_login" not in datos and "tema" not in datos


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def anuncios():
    """Oyente de prueba en el anuncio de operaciones."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


def fallidos(anuncios, operaciones):
    """Los anuncios de esas operaciones como fallidas, con lo que falló."""
    return [
        (a["operacion"], a["error"])
        for a in anuncios
        if a["operacion"] in operaciones and not a["exito"]
    ]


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
def empleado_rol(db):
    return Rol.objects.get(pk=2)


@pytest.fixture
def cajero(db):
    """El rol activo Cajero, con los permisos de ver y registrar ventas."""
    return Rol.crear(
        "Cajero",
        "Registra y cobra ventas.",
        list(Permiso.objects.filter(nombre__in=["ventas.ver_ventas", "ventas.registrar_venta"])),
    )


@pytest.fixture
def martin(empleado_rol, cajero):
    """El empleado Martín Sosa, con los roles Empleado y Cajero y el tema oscuro."""
    return crear_usuario(
        roles=[empleado_rol, cajero],
        nombre_usuario="Martín",
        apellido_usuario="Sosa",
        correo_usuario="martin@gama.com",
        telefono_usuario="3874111222",
        tema=Usuario.Tema.OSCURO,
    )


@pytest.fixture
def juan_pendiente(gerente, reloj):
    """La cuenta pendiente de Juan Pérez, con el rol Empleado."""
    return solicitudes.registrar("Juan", "Pérez", "30123456", "juan@gama.com")


# ############################################################################
# 1. EL REGISTRO — D-1159 a D-1162
# ############################################################################


class TestElRegistro:
    def test_la_solicitud_de_registro(self, client, reloj, mailoutbox):
        """[CP-2098]"""
        registro.aceptar(client, registro.datos())

        log = el_log("Solicitud de registro")
        assert de(log, None, "Alta")
        assert log.instancia_anterior is None
        datos = log.instancia_posterior["registro"]
        assert (datos["nombre_registro"], datos["apellido_registro"], datos["dni_registro"]) == (
            "Juan",
            "Pérez",
            "30123456",
        )
        assert (datos["correo_registro"], datos["estado"]) == ("juan@gama.com", "Sin confirmar")
        assert datos["contrasena_registro"] == PROTEGIDO
        assert len(mailoutbox) == 1
        assert logs("Confirmación de correo") == []

    def test_si_falla_el_log_de_la_solicitud(self, client, reloj, mailoutbox, monkeypatch):
        """[CP-2099]"""
        falla_el_log(monkeypatch)

        respuesta = registro.aceptar(client, registro.datos())

        assert not Registro.objects.exists()
        assert logs() == []
        assert mailoutbox == []
        assert NO_SE_PROCESO in registro.visible(respuesta)

    def test_la_confirmacion_del_correo(self, client):
        """[CP-2100]"""
        guardado = guardar_registro("Juan", "Pérez", "30123456", "juan@gama.com", en_hora(10))

        with freeze_time("2026-11-22 10:20:00-03:00"):
            client.get(reverse(registro.URL_CONFIRMAR_CORREO, args=[guardado.codigo()]))

        log = el_log("Confirmación de correo")
        assert de(log, None, "Modificación")
        assert log.instancia_anterior["registro"]["estado"] == "Sin confirmar"
        despues = log.instancia_posterior
        assert despues["registro"]["estado"] == "Confirmado"
        assert despues["registro"]["contrasena_registro"] == PROTEGIDO
        usuario = despues["usuario"]
        assert (usuario["nombre_usuario"], usuario["correo_usuario"], usuario["estado"]) == (
            "Juan",
            "juan@gama.com",
            "Pendiente",
        )
        assert usuario["roles"] == ["Empleado"]
        assert usuario["password"] == PROTEGIDO
        assert sin_datos_de_sesion(usuario)

    def test_si_falla_el_log_de_la_confirmacion(self, client, monkeypatch):
        """[CP-2101]"""
        guardado = guardar_registro("Juan", "Pérez", "30123456", "juan@gama.com", en_hora(10))
        falla_el_log(monkeypatch)

        with freeze_time("2026-11-22 10:20:00-03:00"):
            respuesta = client.get(reverse(registro.URL_CONFIRMAR_CORREO, args=[guardado.codigo()]))

        guardado.refresh_from_db()
        assert guardado.estado == "Sin confirmar"
        assert not Usuario.objects.filter(correo_usuario="juan@gama.com").exists()
        assert logs() == []
        assert NO_SE_CONFIRMO in registro.visible(respuesta)

    def test_la_solicitud_de_registro_con_google(
        self, client, gerente, google, reloj  # noqa: F811
    ):
        """[CP-2102]"""
        guardar_registro("Lucía", "Fernández", "33111222", "lucia@gmail.com", en_hora(9, 30))

        con_google.ir_y_volver(client, google, con_google.URL_REGISTRARSE, LUCIA)
        ventana = client.post(
            reverse(con_google.URL_CONFIRMAR), DATOS_DE_LUCIA, HTTP_HX_REQUEST="true"
        )
        client.post(
            reverse(con_google.URL_APLICAR), con_google.copia(ventana), HTTP_HX_REQUEST="true"
        )

        log = el_log("Solicitud de registro")
        assert de(log, None, "Alta")
        assert log.instancia_anterior is None
        usuario = log.instancia_posterior["usuario"]
        assert (usuario["nombre_usuario"], usuario["apellido_usuario"], usuario["estado"]) == (
            "Lucía",
            "Fernández",
            "Pendiente",
        )
        assert usuario["roles"] == ["Empleado"]
        assert usuario["id_google_usuario"] == PROTEGIDO
        assert "112233445566" not in json.dumps(log.instancia_posterior)

        vencido = el_log("Vencimiento de registro")
        assert de(vencido, None, "Modificación")
        assert vencido.instancia_anterior["registro"]["correo_registro"] == "lucia@gmail.com"
        assert (
            vencido.instancia_anterior["registro"]["estado"],
            vencido.instancia_posterior["registro"]["estado"],
        ) == ("Sin confirmar", "Vencido")
        assert logs("Confirmación de correo") == []

    def test_si_falla_el_log_de_la_solicitud_con_google(
        self, client, gerente, google, reloj, monkeypatch  # noqa: F811
    ):
        """[CP-2114]"""
        de_lucia = guardar_registro(
            "Lucía", "Fernández", "33111222", "lucia@gmail.com", en_hora(9, 30)
        )
        falla_el_log(monkeypatch)

        con_google.ir_y_volver(client, google, con_google.URL_REGISTRARSE, LUCIA)
        ventana = client.post(
            reverse(con_google.URL_CONFIRMAR), DATOS_DE_LUCIA, HTTP_HX_REQUEST="true"
        )
        respuesta = client.post(
            reverse(con_google.URL_APLICAR), con_google.copia(ventana), HTTP_HX_REQUEST="true"
        )

        assert not Usuario.objects.filter(id_google_usuario="112233445566").exists()
        de_lucia.refresh_from_db()
        assert de_lucia.estado == "Sin confirmar"
        assert logs() == []
        assert NO_SE_PROCESO in con_google.visible(respuesta)

    def test_el_vencimiento_de_los_registros(self, client):
        """[CP-2103]"""
        guardar_registro("Juan", "Pérez", "30123456", "juan@gama.com", en_hora(10))
        guardar_registro("Lucía", "Fernández", "33111222", "lucia@gmail.com", en_hora(10, 30))
        de_martin = guardar_registro(
            "Martín", "Sosa", "31222333", "martin@gama.com", en_hora(11, 30)
        )

        # Paso 1: la tarea vence los que pasaron su hora.
        with freeze_time("2026-11-22 12:00:00-03:00"):
            vencer_registros()

        vencidos = logs("Vencimiento de registro")
        assert sorted(
            log.instancia_anterior["registro"]["correo_registro"] for log in vencidos
        ) == [
            "juan@gama.com",
            "lucia@gmail.com",
        ]
        for log in vencidos:
            assert de(log, None, "Modificación")
            assert log.instancia_anterior["registro"]["estado"] == "Sin confirmar"
            assert log.instancia_posterior["registro"]["estado"] == "Vencido"
        de_martin.refresh_from_db()
        assert de_martin.estado == "Sin confirmar"

        # Paso 2: el enlace abierto fuera de plazo.
        with freeze_time("2026-11-22 12:45:00-03:00"):
            client.get(reverse(registro.URL_CONFIRMAR_CORREO, args=[de_martin.codigo()]))

        tercero = logs("Vencimiento de registro")[2]
        assert tercero.instancia_anterior["registro"]["correo_registro"] == "martin@gama.com"
        assert tercero.instancia_posterior["registro"]["estado"] == "Vencido"
        assert logs("Confirmación de correo") == []
        assert not Usuario.objects.filter(correo_usuario="martin@gama.com").exists()

    def test_si_el_log_de_un_vencimiento_falla_la_tarea_sigue(self, monkeypatch, caplog):
        """[CP-2104]"""
        de_juan = guardar_registro("Juan", "Pérez", "30123456", "juan@gama.com", en_hora(10))
        de_lucia = guardar_registro(
            "Lucía", "Fernández", "33111222", "lucia@gmail.com", en_hora(10, 30)
        )
        falla_el_log(monkeypatch, del_registro_de("juan@gama.com"))

        with freeze_time("2026-11-22 12:00:00-03:00"), caplog.at_level(logging.ERROR):
            vencer_registros()

        de_juan.refresh_from_db()
        de_lucia.refresh_from_db()
        assert (de_juan.estado, de_lucia.estado) == ("Sin confirmar", "Vencido")
        [log] = logs("Vencimiento de registro")
        assert log.instancia_anterior["registro"]["correo_registro"] == "lucia@gmail.com"
        assert "juan@gama.com" in caplog.text or str(de_juan.pk) in caplog.text


# ############################################################################
# 2. LOS USUARIOS — D-1159, D-1164
# ############################################################################


class TestLosUsuarios:
    def test_el_alta_de_un_usuario(self, navegador, gerente, juan_pendiente):
        """[CP-2105]"""
        solicitudes.aceptar(navegador, solicitudes.URL_APLICAR_CONFIRMAR, juan_pendiente.pk)

        log = el_log("Alta de usuario")
        assert de(log, gerente, "Alta")
        antes, despues = log.instancia_anterior["usuario"], log.instancia_posterior["usuario"]
        assert (antes["estado"], despues["estado"]) == ("Pendiente", "Activo")
        assert despues["roles"] == ["Empleado"]
        assert sin_datos_de_sesion(antes) and sin_datos_de_sesion(despues)

    def test_el_rechazo_de_un_registro(self, navegador, gerente, juan_pendiente):
        """[CP-2106]"""
        solicitudes.aceptar(navegador, solicitudes.URL_APLICAR_RECHAZAR, juan_pendiente.pk)

        assert not Usuario.objects.filter(pk=juan_pendiente.pk).exists()
        log = el_log("Rechazo de registro")
        assert de(log, gerente, "Baja")
        assert log.instancia_posterior is None
        antes = log.instancia_anterior["usuario"]
        assert (antes["nombre_usuario"], antes["dni_usuario"], antes["estado"]) == (
            "Juan",
            "30123456",
            "Pendiente",
        )
        assert antes["roles"] == ["Empleado"]
        assert antes["password"] == PROTEGIDO

    def test_la_modificacion_de_un_usuario(self, client, martin, reloj):
        """[CP-2107]"""
        with freeze_time("2026-11-22 09:00:00-03:00"):
            client.force_login(martin)
        datos = {
            "nombre_usuario": "Martín",
            "apellido_usuario": "Sosa",
            "telefono_usuario": "3874999888",
            "direccion_usuario": martin.direccion_usuario,
        }
        cuenta.enviar(client, cuenta.URL_APLICAR, datos)

        log = el_log("Modificación de usuario")
        assert de(log, martin, "Modificación")
        antes, despues = log.instancia_anterior["usuario"], log.instancia_posterior["usuario"]
        assert (antes["telefono_usuario"], despues["telefono_usuario"]) == (
            "3874111222",
            "3874999888",
        )
        assert despues["roles"] == ["Cajero", "Empleado"]
        assert sin_datos_de_sesion(antes) and sin_datos_de_sesion(despues)

    def test_la_modificacion_de_los_roles(self, navegador, gerente, martin, empleado_rol):
        """[CP-2108]"""
        repositor = Rol.crear(
            "Repositor",
            "Repone la mercadería.",
            list(Permiso.objects.filter(nombre="inventario.ver_inventario")),
        )

        roles.enviar(navegador, roles.URL_APLICAR, martin.pk, [empleado_rol, repositor])

        log = el_log("Modificación de roles")
        assert de(log, gerente, "Modificación")
        assert log.instancia_anterior["usuario"]["roles"] == ["Cajero", "Empleado"]
        assert log.instancia_posterior["usuario"]["roles"] == ["Empleado", "Repositor"]

    def test_la_baja_y_la_reactivacion_de_un_usuario(self, navegador, gerente, martin):
        """[CP-2109]"""
        baja.aceptar(navegador, martin.pk, password=CONTRASENA)

        log = el_log("Baja de usuario")
        assert de(log, gerente, "Baja")
        antes, despues = log.instancia_anterior["usuario"], log.instancia_posterior["usuario"]
        assert (antes["estado"], antes["baja"]) == ("Activo", False)
        assert (despues["estado"], despues["baja"]) == ("Inactivo", True)

        reactivar.aceptar(navegador, martin.pk, password=CONTRASENA)

        log = el_log("Reactivación de usuario")
        assert de(log, gerente, "Modificación")
        antes, despues = log.instancia_anterior["usuario"], log.instancia_posterior["usuario"]
        assert (antes["estado"], antes["baja"]) == ("Inactivo", True)
        assert (despues["estado"], despues["baja"]) == ("Activo", False)

    def test_la_vinculacion_con_google(self, client, martin, google, reloj):  # noqa: F811
        """[CP-2110]"""
        client.force_login(martin)

        vincular.ir_y_volver(client, google, MARTIN_GOOGLE)
        client.post(reverse(vincular.URL_ACEPTAR))

        log = el_log("Vinculación con Google")
        assert de(log, martin, "Modificación")
        assert log.instancia_anterior["usuario"]["id_google_usuario"] is None
        assert log.instancia_posterior["usuario"]["id_google_usuario"] == "(dato cambiado)"
        guardado = json.dumps([log.instancia_anterior, log.instancia_posterior])
        assert "998877665544" not in guardado

    def test_la_falla_de_la_tarea_se_anuncia(self, monkeypatch, anuncios):
        """[CP-2133] paso 3"""
        de_juan = guardar_registro("Juan", "Pérez", "30123456", "juan@gama.com", en_hora(10))
        falla_el_log(monkeypatch)

        with freeze_time("2026-11-22 12:00:00-03:00"):
            vencer_registros()

        de_juan.refresh_from_db()
        assert de_juan.estado == "Sin confirmar"
        assert fallidos(anuncios, {"Vencimiento de registro"}) == [
            ("Vencimiento de registro", "no se pudo guardar el log")
        ]
