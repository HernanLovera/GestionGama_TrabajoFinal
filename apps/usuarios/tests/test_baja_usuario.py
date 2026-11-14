"""
Pruebas de la baja de un usuario (paso 8 del módulo de usuarios) — Gestión
Gama.

Pruebas de integración: piden la confirmación de la baja y su Aceptar con el
cliente de pruebas de Django, como lo hace HTMX, y verifican lo que recibe el
gerente, el estado de la cuenta, sus sesiones, el correo al usuario y el
anuncio.

Fuentes: CU-44, CO-52, CO-53, RF-18 y las decisiones del autor D-658 a D-665
(docs/Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md), con D-120, D-122,
D-566, D-571, D-585, D-609, D-611 y D-647.

Del código existente se toman solo los nombres de las URL de la pantalla de
usuarios, del inicio de sesión y del inventario, el formulario del inicio de
sesión (correo y contraseña), la señal de los anuncios, los modelos de roles y
de usuarios, las sesiones de Django y el ayudante de los usuarios. Los nombres
nuevos son los aprobados: las direcciones usuarios:baja_usuario y
usuarios:aplicar_baja_usuario, con el id del usuario, y la contraseña en
`password`.
"""

import html
import re
from smtplib import SMTPException
from unittest.mock import patch

import pytest
from django.contrib.sessions.models import Session
from django.core import mail
from django.core.mail.backends.base import BaseEmailBackend
from django.db import DatabaseError
from django.test import Client
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.roles.models import Rol
from apps.usuarios.models import Usuario

from .ayudantes import CONTRASENA, crear_usuario

URL_USUARIOS = "usuarios:usuarios"
URL_LOGIN = "usuarios:login"
URL_INVENTARIO = "inventario:inventario"
URL_BAJA = "usuarios:baja_usuario"  # el botón Dar de baja usuario: la confirmación
URL_APLICAR = "usuarios:aplicar_baja_usuario"  # Aceptar, con la contraseña

PREGUNTA = "¿Está seguro de que quiere dar de baja a Juan Pérez (30.123.456)?"
AVISO = "El usuario perderá el acceso al sistema de forma inmediata."
INCORRECTA = "La contraseña es incorrecta."
OBLIGATORIA = "La contraseña es obligatoria."
A_SI_MISMO = "No puede darse de baja a sí mismo."
NO_ACTIVO = "No se puede dar de baja: el usuario no está activo."
NO_EXISTE = "El usuario no existe."
SIN_ACCESO = "No tiene acceso a los usuarios."
SIN_CORREO = "No se pudo enviar el correo al usuario: debe ser notificado por otro medio."
INACTIVA = "Su cuenta ya no está activa."


# ---------------------------------------------------------------------------- ayudas


class EnvioQueFalla(BaseEmailBackend):
    """Un envío de correos que siempre falla, como un servidor que no responde."""

    def send_messages(self, email_messages):
        raise SMTPException("el servidor de correo no responde")


def texto(respuesta):
    """Lo que se lee en la respuesta, con los espacios seguidos juntados en uno."""
    return re.sub(r"\s+", " ", html.unescape(respuesta.content.decode()))


def fila(contenido, nombre):
    """El HTML de la fila del usuario en la tabla: desde su nombre hasta el final de la fila."""
    inicio = contenido.index(nombre, contenido.index("<tbody"))
    return contenido[inicio : contenido.index("</tr>", inicio)]


def confirmacion(client, usuario_pk):
    return client.get(reverse(URL_BAJA, args=[usuario_pk]), HTTP_HX_REQUEST="true")


def aceptar(client, usuario_pk, password=None):
    datos = {} if password is None else {"password": password}
    return client.post(reverse(URL_APLICAR, args=[usuario_pk]), datos, HTTP_HX_REQUEST="true")


def recarga(respuesta):
    return respuesta.headers.get("HX-Refresh") == "true"


def estado_de(usuario):
    usuario = Usuario.objects.get(pk=usuario.pk)
    return usuario.estado, usuario.baja, {rol.nombre_rol for rol in usuario.roles.all()}


def sesiones_de(usuario):
    """Cuántas sesiones abiertas tiene el usuario."""
    return sum(
        1
        for sesion in Session.objects.all()
        if sesion.get_decoded().get("_auth_user_id") == str(usuario.pk)
    )


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def envio_que_falla(settings):
    settings.EMAIL_BACKEND = f"{__name__}.EnvioQueFalla"


@pytest.fixture
def gerente(db):
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Ricardo",
        apellido_usuario="Lovera",
        dni_usuario="11222333",
    )


@pytest.fixture
def perez(db):
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Juan",
        apellido_usuario="Pérez",
        dni_usuario="30123456",
        correo_usuario="juan@gama.com",
        password="Juan#Clave99",
    )


@pytest.fixture
def maria(db):
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="María",
        apellido_usuario="Gómez",
        dni_usuario="35987654",
        correo_usuario="maria.gomez@correo.com",
        telefono_usuario="3758456677",
        direccion_usuario="Belgrano 1234",
        estado="Pendiente",
    )


@pytest.fixture
def lopez(db):
    lopez = crear_usuario(
        roles=Rol.objects.filter(pk=2), nombre_usuario="Ana", apellido_usuario="López"
    )
    lopez.dar_baja()
    return lopez


@pytest.fixture
def cliente(client, gerente, perez, maria, lopez):
    """El navegador con la sesión del gerente."""
    client.force_login(gerente)
    mail.outbox.clear()
    return client


# ############################################################################
# 11. DAR DE BAJA UN USUARIO
# ############################################################################


@pytest.mark.django_db
class TestLaConfirmacion:
    def test_el_boton_dar_de_baja_usuario(self, cliente, perez):
        """[CP-1254]"""
        contenido = cliente.get(reverse(URL_USUARIOS)).content.decode()

        boton = re.search(
            r'<button\b[^>]*aria-label="Dar de baja usuario"[^>]*>', fila(contenido, "Juan Pérez")
        )
        assert boton
        assert f'hx-get="{reverse(URL_BAJA, args=[perez.pk])}"' in boton.group(0)
        for nombre in ("Ricardo Lovera", "María Gómez", "Ana López"):
            assert "Dar de baja usuario" not in fila(contenido, nombre), nombre

    def test_la_confirmacion(self, cliente, perez, anuncios):
        """[CP-1255]"""
        respuesta = confirmacion(cliente, perez.pk)

        assert respuesta.status_code == 200
        contenido = texto(respuesta)
        assert PREGUNTA in contenido
        assert AVISO in contenido
        assert "Confirmar contraseña" in contenido
        crudo = respuesta.content.decode()
        assert re.search(r'<input\b[^>]*type="password"[^>]*name="password"', crudo)
        assert re.search(rf'<form\b[^>]*hx-post="{reverse(URL_APLICAR, args=[perez.pk])}"', crudo)
        cancelar = re.search(r"<button\b([^>]*)>\s*Cancelar", crudo)
        assert cancelar and 'type="button"' in cancelar.group(1)
        assert "hx-" not in cancelar.group(1)

        assert estado_de(perez) == ("Activo", False, {"Empleado"})
        assert mail.outbox == []
        assert anuncios == []

    def test_la_contrasena_incorrecta_o_vacia(self, cliente, perez, anuncios):
        """[CP-1256]"""
        for password, mensaje in (
            ("Otra#2026", INCORRECTA),
            (None, OBLIGATORIA),
            ("", OBLIGATORIA),
            ("Juan#Clave99", INCORRECTA),
        ):
            respuesta = aceptar(cliente, perez.pk, password)
            assert mensaje in texto(respuesta), password
            assert PREGUNTA in texto(respuesta), password
            assert not recarga(respuesta), password

        assert estado_de(perez) == ("Activo", False, {"Empleado"})
        assert mail.outbox == []
        assert anuncios == []


@pytest.mark.django_db
class TestAceptar:
    def test_aceptar_da_de_baja_la_cuenta(self, cliente, perez, anuncios):
        """[CP-1257]"""
        respuesta = aceptar(cliente, perez.pk, CONTRASENA)

        assert recarga(respuesta)
        assert estado_de(perez) == ("Inactivo", True, {"Empleado"})
        guardado = Usuario.objects.get(pk=perez.pk)
        assert (guardado.nombre_usuario, guardado.dni_usuario, guardado.correo_usuario) == (
            "Juan",
            "30123456",
            "juan@gama.com",
        )
        assert len(mail.outbox) == 1
        correo = mail.outbox[0]
        assert correo.to == ["juan@gama.com"]
        assert correo.subject == "Desactivación de tu cuenta en Gama"
        assert correo.body.strip() == (
            "Hola Juan:\n\nTu cuenta en el sistema fue dada de baja: ya no podés ingresar al "
            "sistema.\n\n-Gama"
        )
        assert [(a["operacion"], a["detalle"], a["exito"]) for a in anuncios] == [
            ("Baja de usuario", "Juan Pérez", True)
        ]

        pantalla = texto(cliente.get(reverse(URL_USUARIOS)))
        assert 'Usuario "Juan Pérez" dado de baja con éxito.' in pantalla
        assert "Inactivo" in fila(pantalla, "Juan Pérez")

    def test_se_cierra_la_sesion_del_usuario(self, cliente, perez):
        """[CP-1258]"""
        navegador_de_juan = Client()
        navegador_de_juan.force_login(perez)
        assert navegador_de_juan.get(reverse(URL_INVENTARIO)).status_code == 200
        assert sesiones_de(perez) == 1

        assert recarga(aceptar(cliente, perez.pk, CONTRASENA))

        assert sesiones_de(perez) == 0
        respuesta = navegador_de_juan.get(reverse(URL_INVENTARIO))
        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse(URL_LOGIN))
        intento = navegador_de_juan.post(
            reverse(URL_LOGIN), {"correo": "juan@gama.com", "contrasena": "Juan#Clave99"}
        )
        assert INACTIVA in texto(intento)
        assert "_auth_user_id" not in navegador_de_juan.session

    def test_el_correo_que_no_sale(self, cliente, perez, envio_que_falla):
        """[CP-1259]"""
        assert recarga(aceptar(cliente, perez.pk, CONTRASENA))

        assert estado_de(perez)[:2] == ("Inactivo", True)
        pantalla = texto(cliente.get(reverse(URL_USUARIOS)))
        assert 'Usuario "Juan Pérez" dado de baja con éxito.' in pantalla
        assert SIN_CORREO in pantalla

    def test_la_falla_inesperada(self, cliente, perez, anuncios):
        """[CP-1260]"""
        with patch.object(Usuario, "dar_baja", side_effect=DatabaseError("la base no responde")):
            aceptar(cliente, perez.pk, CONTRASENA)

        assert "No se pudo dar de baja al usuario." in texto(cliente.get(reverse(URL_USUARIOS)))
        assert [(a["operacion"], a["exito"]) for a in anuncios] == [("Baja de usuario", False)]
        assert estado_de(perez) == ("Activo", False, {"Empleado"})
        assert mail.outbox == []


@pytest.mark.django_db
class TestLoQueNoSePuede:
    def test_no_darse_de_baja_a_si_mismo(self, cliente, gerente, anuncios):
        """[CP-1261]"""
        for respuesta in (
            confirmacion(cliente, gerente.pk),
            aceptar(cliente, gerente.pk, CONTRASENA),
        ):
            assert A_SI_MISMO in texto(respuesta)
            assert not recarga(respuesta)

        assert estado_de(gerente)[:2] == ("Activo", False)
        assert mail.outbox == []
        assert anuncios == []

    def test_los_usuarios_que_no_se_dan_de_baja(self, cliente, perez, maria, lopez, anuncios):
        """[CP-1262]"""
        for usuario_pk, mensaje in (
            (maria.pk, NO_ACTIVO),
            (lopez.pk, NO_ACTIVO),
            (999999, NO_EXISTE),
        ):
            assert mensaje in texto(confirmacion(cliente, usuario_pk)), usuario_pk
            respuesta = aceptar(cliente, usuario_pk, CONTRASENA)
            assert mensaje in texto(respuesta), usuario_pk
            assert not recarga(respuesta)

        assert PREGUNTA in texto(confirmacion(cliente, perez.pk))
        Usuario.objects.get(pk=perez.pk).dar_baja()
        respuesta = aceptar(cliente, perez.pk, CONTRASENA)

        assert NO_ACTIVO in texto(respuesta)
        assert not recarga(respuesta)
        assert Usuario.objects.get(pk=maria.pk).estado == "Pendiente"
        assert mail.outbox == []
        assert anuncios == []

    def test_solo_el_gerente(self, client, perez, anuncios):
        """[CP-1263]"""
        benitez = crear_usuario(
            roles=Rol.objects.filter(pk=2), nombre_usuario="Carlos", apellido_usuario="Benítez"
        )
        client.force_login(benitez)

        for respuesta in (confirmacion(client, perez.pk), aceptar(client, perez.pk, CONTRASENA)):
            assert SIN_ACCESO in texto(respuesta)

        assert estado_de(perez) == ("Activo", False, {"Empleado"})
        assert mail.outbox == []
        assert anuncios == []
