"""
Pruebas de la reactivación de un usuario (CU-128) — Gestión Gama.

Pruebas de integración: piden la confirmación de la reactivación y su Aceptar
con el cliente de pruebas de Django, como lo hace HTMX, y verifican lo que
recibe el gerente, el estado de la cuenta, el correo al usuario, el anuncio y
que la cuenta pueda volver a entrar.

Fuentes: CU-128, CO-138, CO-139 y sus DSD, RF-18 y las decisiones del autor
D-747 (docs/Clientes/pruebas/PRUEBAS_clientes_pantallas.md), D-749
(docs/Usuarios/pruebas/PRUEBAS_usuarios_modelos.md), D-750 y D-751
(docs/Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md), con D-609, D-660 y
D-661.

Del código existente se toman solo los nombres de las URL de la pantalla de
usuarios, del inicio de sesión y del inventario, el formulario del inicio de
sesión (correo y contraseña), la señal de los anuncios, los modelos de roles y
de usuarios y el ayudante de los usuarios. Los nombres nuevos son los
aprobados: las direcciones usuarios:reactivar_usuario y
usuarios:aplicar_reactivar_usuario, con el id del usuario, y la contraseña en
`password`.
"""

import html
import re
from smtplib import SMTPException
from unittest.mock import patch

import pytest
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
URL_REACTIVAR = "usuarios:reactivar_usuario"  # el botón Reactivar: la confirmación
URL_APLICAR = "usuarios:aplicar_reactivar_usuario"  # Aceptar, con la contraseña

PREGUNTA = "¿Está seguro de que quiere reactivar a Ana López (32.456.789)?"
AVISO = "El usuario volverá a tener acceso al sistema con sus roles."
INCORRECTA = "La contraseña es incorrecta."
OBLIGATORIA = "La contraseña es obligatoria."
NO_DADO_DE_BAJA = "El usuario no está dado de baja."
NO_EXISTE = "El usuario no existe."
SIN_ACCESO = "No tiene acceso a los usuarios."
SIN_CORREO = "No se pudo enviar el correo al usuario: debe ser notificado por otro medio."
INACTIVA = "Su cuenta ya no está activa."
CLAVE_DE_ANA = "Ana#Clave99"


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
    return client.get(reverse(URL_REACTIVAR, args=[usuario_pk]), HTTP_HX_REQUEST="true")


def aceptar(client, usuario_pk, password=None):
    datos = {} if password is None else {"password": password}
    return client.post(reverse(URL_APLICAR, args=[usuario_pk]), datos, HTTP_HX_REQUEST="true")


def recarga(respuesta):
    return respuesta.headers.get("HX-Refresh") == "true"


def estado_de(usuario):
    usuario = Usuario.objects.get(pk=usuario.pk)
    return usuario.estado, usuario.baja, {rol.nombre_rol for rol in usuario.roles.all()}


def iniciar_sesion(navegador):
    """Ana López intenta iniciar sesión con su correo y su contraseña."""
    return navegador.post(
        reverse(URL_LOGIN), {"correo": "ana.lopez@gama.com", "contrasena": CLAVE_DE_ANA}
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
        estado="Pendiente",
    )


@pytest.fixture
def lopez(db):
    """Ana López, dada de baja, con el rol Empleado."""
    lopez = crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Ana",
        apellido_usuario="López",
        dni_usuario="32456789",
        correo_usuario="ana.lopez@gama.com",
        password=CLAVE_DE_ANA,
    )
    return lopez.dar_baja()


@pytest.fixture
def cliente(client, gerente, perez, maria, lopez):
    """El navegador con la sesión del gerente."""
    client.force_login(gerente)
    mail.outbox.clear()
    return client


# ############################################################################
# 16. REACTIVAR UN USUARIO
# ############################################################################


@pytest.mark.django_db
class TestLaConfirmacion:
    def test_el_boton_reactivar(self, cliente, lopez):
        """[CP-1352]"""
        contenido = cliente.get(reverse(URL_USUARIOS)).content.decode()

        direccion = re.escape(reverse(URL_REACTIVAR, args=[lopez.pk]))
        boton = re.search(
            rf'<button\b[^>]*hx-get="{direccion}"[^>]*>(.*?)</button>',
            fila(contenido, "Ana López"),
            re.S,
        )
        assert boton
        assert 'class="btn-reactivar"' in boton.group(0)
        assert "Reactivar" in re.sub(r"<[^>]+>", " ", boton.group(1))
        for nombre in ("Ricardo Lovera", "Juan Pérez", "María Gómez"):
            assert "btn-reactivar" not in fila(contenido, nombre), nombre

    def test_la_confirmacion(self, cliente, lopez, anuncios):
        """[CP-1353]"""
        respuesta = confirmacion(cliente, lopez.pk)

        assert respuesta.status_code == 200
        contenido = texto(respuesta)
        assert PREGUNTA in contenido
        assert AVISO in contenido
        assert "Confirmar contraseña" in contenido
        crudo = respuesta.content.decode()
        assert re.search(r'<input\b[^>]*type="password"[^>]*name="password"', crudo)
        assert re.search(rf'<form\b[^>]*hx-post="{reverse(URL_APLICAR, args=[lopez.pk])}"', crudo)
        cancelar = re.search(r"<button\b([^>]*)>\s*Cancelar", crudo)
        assert cancelar and 'type="button"' in cancelar.group(1)
        assert "hx-" not in cancelar.group(1)

        assert estado_de(lopez) == ("Inactivo", True, {"Empleado"})
        assert mail.outbox == []
        assert anuncios == []

    def test_la_contrasena_incorrecta_o_vacia(self, cliente, lopez, anuncios):
        """[CP-1354]"""
        for password, mensaje in (
            ("Otra#2026", INCORRECTA),
            (None, OBLIGATORIA),
            ("", OBLIGATORIA),
            (CLAVE_DE_ANA, INCORRECTA),
        ):
            respuesta = aceptar(cliente, lopez.pk, password)
            assert mensaje in texto(respuesta), password
            assert PREGUNTA in texto(respuesta), password
            assert not recarga(respuesta), password

        assert estado_de(lopez) == ("Inactivo", True, {"Empleado"})
        assert mail.outbox == []
        assert anuncios == []


@pytest.mark.django_db
class TestAceptar:
    def test_aceptar_reactiva_la_cuenta(self, cliente, lopez, anuncios):
        """[CP-1355]"""
        respuesta = aceptar(cliente, lopez.pk, CONTRASENA)

        assert recarga(respuesta)
        assert estado_de(lopez) == ("Activo", False, {"Empleado"})
        guardado = Usuario.objects.get(pk=lopez.pk)
        assert (guardado.nombre_usuario, guardado.dni_usuario, guardado.correo_usuario) == (
            "Ana",
            "32456789",
            "ana.lopez@gama.com",
        )
        assert len(mail.outbox) == 1
        correo = mail.outbox[0]
        assert correo.to == ["ana.lopez@gama.com"]
        assert correo.subject == "Reactivación de tu cuenta en Gama"
        assert correo.body.strip() == (
            "Hola Ana:\n\nTu cuenta en el sistema fue reactivada: ya podés volver a ingresar al "
            "sistema.\n\n-Gama"
        )
        assert [(a["operacion"], a["detalle"], a["exito"]) for a in anuncios] == [
            ("Reactivación de usuario", "Ana López", True)
        ]

        pantalla = cliente.get(reverse(URL_USUARIOS)).content.decode()
        assert 'Usuario "Ana López" reactivado con éxito.' in html.unescape(pantalla)
        su_fila = fila(pantalla, "Ana López")
        assert "Activo" in su_fila
        assert 'aria-label="Modificar roles"' in su_fila
        assert 'aria-label="Dar de baja usuario"' in su_fila
        assert "btn-reactivar" not in su_fila

    def test_la_cuenta_reactivada_vuelve_a_entrar(self, cliente, lopez):
        """[CP-1356]"""
        navegador_de_ana = Client()
        assert INACTIVA in texto(iniciar_sesion(navegador_de_ana))
        assert "_auth_user_id" not in navegador_de_ana.session

        assert recarga(aceptar(cliente, lopez.pk, CONTRASENA))

        respuesta = iniciar_sesion(navegador_de_ana)
        assert respuesta.status_code == 302
        assert respuesta.url == reverse(URL_INVENTARIO)
        assert navegador_de_ana.session["_auth_user_id"] == str(lopez.pk)

    def test_el_correo_que_no_sale(self, cliente, lopez, envio_que_falla):
        """[CP-1357]"""
        assert recarga(aceptar(cliente, lopez.pk, CONTRASENA))

        assert estado_de(lopez)[:2] == ("Activo", False)
        pantalla = texto(cliente.get(reverse(URL_USUARIOS)))
        assert 'Usuario "Ana López" reactivado con éxito.' in pantalla
        assert SIN_CORREO in pantalla

    def test_la_falla_inesperada(self, cliente, lopez, anuncios):
        """[CP-1358]"""
        with patch.object(Usuario, "save", side_effect=DatabaseError("la base no responde")):
            aceptar(cliente, lopez.pk, CONTRASENA)

        assert "No se pudo reactivar al usuario." in texto(cliente.get(reverse(URL_USUARIOS)))
        assert [(a["operacion"], a["exito"]) for a in anuncios] == [
            ("Reactivación de usuario", False)
        ]
        assert estado_de(lopez) == ("Inactivo", True, {"Empleado"})
        assert mail.outbox == []


@pytest.mark.django_db
class TestLoQueNoSePuede:
    def test_los_usuarios_que_no_se_reactivan(self, cliente, perez, maria, lopez, anuncios):
        """[CP-1359]"""
        for usuario_pk, mensaje in (
            (perez.pk, NO_DADO_DE_BAJA),
            (maria.pk, NO_DADO_DE_BAJA),
            (999999, NO_EXISTE),
        ):
            assert mensaje in texto(confirmacion(cliente, usuario_pk)), usuario_pk
            respuesta = aceptar(cliente, usuario_pk, CONTRASENA)
            assert mensaje in texto(respuesta), usuario_pk
            assert not recarga(respuesta)

        assert PREGUNTA in texto(confirmacion(cliente, lopez.pk))
        Usuario.objects.get(pk=lopez.pk).reactivar()  # mientras tanto
        respuesta = aceptar(cliente, lopez.pk, CONTRASENA)

        assert NO_DADO_DE_BAJA in texto(respuesta)
        assert not recarga(respuesta)
        assert Usuario.objects.get(pk=maria.pk).estado == "Pendiente"
        assert estado_de(perez) == ("Activo", False, {"Empleado"})
        assert mail.outbox == []
        assert anuncios == []

    def test_solo_el_gerente(self, client, lopez, anuncios):
        """[CP-1360]"""
        benitez = crear_usuario(
            roles=Rol.objects.filter(pk=2), nombre_usuario="Carlos", apellido_usuario="Benítez"
        )
        client.force_login(benitez)

        for respuesta in (confirmacion(client, lopez.pk), aceptar(client, lopez.pk, CONTRASENA)):
            assert SIN_ACCESO in texto(respuesta)

        assert estado_de(lopez) == ("Inactivo", True, {"Empleado"})
        assert mail.outbox == []
        assert anuncios == []
