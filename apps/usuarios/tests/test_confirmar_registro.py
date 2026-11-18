"""
Pruebas de confirmar o rechazar un registro (paso 6 del módulo de usuarios) —
Gestión Gama.

Pruebas de integración: piden la confirmación y su Aceptar con el cliente de
pruebas de Django, como lo hace HTMX, y verifican lo que recibe el gerente, el
estado de la cuenta, el correo al solicitante y el anuncio.

Fuentes: CU-42, CO-48, CO-49, RF-18, RF-19 y las decisiones del autor D-643 a
D-649 (docs/Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md), con D-445, D-446,
D-565, D-566, D-571, D-597, D-609 y D-611.

Del código existente se toman solo los nombres de las URL de la pantalla de
usuarios y del inicio de sesión, el ajuste con la dirección del sistema, la
señal de los anuncios, el modelo del usuario y el ayudante de los usuarios. Los
nombres nuevos son los aprobados: las direcciones usuarios:confirmar_solicitud,
usuarios:aplicar_confirmar_solicitud, usuarios:rechazar_solicitud y
usuarios:aplicar_rechazar_solicitud, con el id del usuario.
"""

import html
import re
from smtplib import SMTPException
from unittest.mock import patch

import pytest
from django.conf import settings
from django.core import mail
from django.core.mail.backends.base import BaseEmailBackend
from django.db import DatabaseError
from django.test import Client
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.roles.models import Rol
from apps.usuarios.models import Registro, Usuario

from .ayudantes import CONTRASENA, crear_usuario

URL_USUARIOS = "usuarios:usuarios"
URL_LOGIN = "usuarios:login"
URL_CONFIRMAR = "usuarios:confirmar_solicitud"  # el botón Confirmar registro
URL_APLICAR_CONFIRMAR = "usuarios:aplicar_confirmar_solicitud"  # su Aceptar
URL_RECHAZAR = "usuarios:rechazar_solicitud"  # el botón Rechazar registro
URL_APLICAR_RECHAZAR = "usuarios:aplicar_rechazar_solicitud"  # su Aceptar

PREGUNTA_CONFIRMAR = "¿Está seguro de que quiere confirmar el registro de María Gómez (35.987.654)?"
PREGUNTA_RECHAZAR = (
    "¿Está seguro de que quiere rechazar el registro de María Gómez (35.987.654)? "
    "Sus datos se descartarán."
)
DATOS_MARIA = [
    "Nombre: María",
    "Apellido: Gómez",
    "DNI: 35.987.654",
    "Teléfono: 3758456677",
    "Dirección: Belgrano 1234",
    "Correo: maria.gomez@correo.com",
]
NO_PENDIENTE = "El registro no está pendiente de confirmación."
NO_EXISTE = "El usuario no existe."
SIN_ACCESO = "No tiene acceso a los usuarios."
SIN_CORREO = "No se pudo enviar el correo al usuario: debe ser notificado por otro medio."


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


def pedir(client, url, usuario_pk):
    return client.get(reverse(url, args=[usuario_pk]), HTTP_HX_REQUEST="true")


def aceptar(client, url, usuario_pk):
    return client.post(reverse(url, args=[usuario_pk]), HTTP_HX_REQUEST="true")


def recarga(respuesta):
    return respuesta.headers.get("HX-Refresh") == "true"


def registrar(nombre, apellido, dni, correo, telefono="3758456677", direccion="Belgrano 1234"):
    """
    Una cuenta pendiente, registrada como lo hace el sistema: el registro y la
    confirmación del correo con el código del enlace.
    """
    registro = Registro.registrar(nombre, apellido, dni, correo, telefono, direccion, CONTRASENA)
    return Registro.confirmar(registro.codigo())


def estado_de(usuario):
    """El estado de la cuenta y sus roles, o None si ya no existe."""
    usuario = Usuario.objects.filter(pk=usuario.pk).first()
    if usuario is None:
        return None
    return usuario.estado, {rol.nombre_rol for rol in usuario.roles.all()}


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
def maria(db):
    """María Gómez, pendiente, con el rol Empleado."""
    return registrar("María", "Gómez", "35987654", "maria.gomez@correo.com")


@pytest.fixture
def perez(db):
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Juan",
        apellido_usuario="Pérez",
        dni_usuario="30123456",
    )


@pytest.fixture
def lopez(db):
    lopez = crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Ana",
        apellido_usuario="López",
        dni_usuario="28111222",
    )
    lopez.dar_baja()
    return lopez


@pytest.fixture
def gerente(db):
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Ricardo",
        apellido_usuario="Lovera",
        dni_usuario="11222333",
    )


@pytest.fixture
def cliente(client, gerente, maria, perez, lopez):
    """El navegador con la sesión del gerente."""
    client.force_login(gerente)
    mail.outbox.clear()
    return client


# ############################################################################
# 9. CONFIRMAR O RECHAZAR UN REGISTRO
# ############################################################################


@pytest.mark.django_db
class TestLasVentanas:
    def test_los_botones_de_un_usuario_pendiente(self, cliente, maria):
        """[CP-1233]"""
        contenido = cliente.get(reverse(URL_USUARIOS)).content.decode()

        botones = re.findall(r"<button\b[^>]*>.*?</button>", fila(contenido, "María Gómez"), re.S)
        for nombre, url in (
            ("Confirmar registro", URL_CONFIRMAR),
            ("Rechazar registro", URL_RECHAZAR),
        ):
            assert any(
                f'aria-label="{nombre}"' in boton
                and f'hx-get="{reverse(url, args=[maria.pk])}"' in boton
                and "<svg" in boton
                for boton in botones
            ), nombre
        for otro in ("Juan Pérez", "Ana López", "Ricardo Lovera"):
            assert "Confirmar registro" not in fila(contenido, otro), otro
            assert "Rechazar registro" not in fila(contenido, otro), otro

    @pytest.mark.parametrize(
        "url, pregunta, url_aceptar",
        [
            (URL_CONFIRMAR, PREGUNTA_CONFIRMAR, URL_APLICAR_CONFIRMAR),
            (URL_RECHAZAR, PREGUNTA_RECHAZAR, URL_APLICAR_RECHAZAR),
        ],
        ids=["CP-1234", "CP-1235"],
    )
    def test_la_confirmacion(self, cliente, maria, anuncios, url, pregunta, url_aceptar):
        """[CP-1234] [CP-1235]"""
        respuesta = pedir(cliente, url, maria.pk)

        assert respuesta.status_code == 200
        contenido = texto(respuesta)
        assert pregunta in contenido
        posiciones = [contenido.find(dato) for dato in DATOS_MARIA]
        assert -1 not in posiciones, posiciones
        assert posiciones == sorted(posiciones)
        crudo = respuesta.content.decode()
        destino = reverse(url_aceptar, args=[maria.pk])
        assert re.search(rf'<form\b[^>]*hx-post="{destino}"', crudo)
        assert re.search(r"<button\b[^>]*>\s*Aceptar", crudo)
        cancelar = re.search(r"<button\b([^>]*)>\s*Cancelar", crudo)
        assert cancelar
        assert 'type="button"' in cancelar.group(1)
        assert "hx-" not in cancelar.group(1)
        assert "formaction" not in cancelar.group(1)

        assert estado_de(maria) == ("Pendiente", {"Empleado"})
        assert mail.outbox == []
        assert anuncios == []


@pytest.mark.django_db
class TestAceptar:
    def test_aceptar_confirma_el_registro(self, cliente, maria, anuncios):
        """[CP-1236]"""
        respuesta = aceptar(cliente, URL_APLICAR_CONFIRMAR, maria.pk)

        assert recarga(respuesta)
        assert estado_de(maria) == ("Activo", {"Empleado"})
        assert len(mail.outbox) == 1
        correo = mail.outbox[0]
        assert correo.to == ["maria.gomez@correo.com"]
        assert correo.subject == "Tu cuenta en Gama está activa"
        assert correo.body.strip() == (
            "Hola María:\n\n"
            "El gerente aprobó tu registro: ya podés iniciar sesión en el sistema con tu "
            "correo y tu contraseña.\n\n"
            f"{settings.URL_DEL_SISTEMA}{reverse(URL_LOGIN)}\n\n"
            "-Gama"
        )
        assert [(a["operacion"], a["detalle"], a["exito"]) for a in anuncios] == [
            ("Alta de usuario", "María Gómez", True)
        ]

        pantalla = texto(cliente.get(reverse(URL_USUARIOS)))
        assert 'Usuario "María Gómez" dado de alta con éxito.' in pantalla
        assert "Activo" in fila(pantalla, "María Gómez")

    def test_aceptar_rechaza_el_registro(self, cliente, maria, anuncios):
        """[CP-1237]"""
        respuesta = aceptar(cliente, URL_APLICAR_RECHAZAR, maria.pk)

        assert recarga(respuesta)
        assert estado_de(maria) is None
        assert len(mail.outbox) == 1
        correo = mail.outbox[0]
        assert correo.to == ["maria.gomez@correo.com"]
        assert correo.subject == "Rechazo de solicitud en Gama"
        assert correo.body.strip() == (
            "Hola María:\n\nTu solicitud de registro en el sistema no fue aprobada.\n\n-Gama"
        )
        assert [(a["operacion"], a["detalle"], a["exito"]) for a in anuncios] == [
            ("Rechazo de registro", "María Gómez", True)
        ]

        pantalla = cliente.get(reverse(URL_USUARIOS))
        assert 'Registro de "María Gómez" rechazado.' in texto(pantalla)
        assert "María Gómez" not in [str(u) for u in pantalla.context["usuarios"]]

        nueva = registrar("María", "Gómez", "35987654", "maria.gomez@correo.com")
        assert estado_de(nueva) == ("Pendiente", {"Empleado"})

    def test_el_correo_que_no_sale(self, cliente, maria, envio_que_falla):
        """[CP-1238]"""
        ruiz = registrar("Pedro", "Ruiz", "32444555", "pedro.ruiz@correo.com")

        assert recarga(aceptar(cliente, URL_APLICAR_CONFIRMAR, maria.pk))
        assert estado_de(maria) == ("Activo", {"Empleado"})
        pantalla = texto(cliente.get(reverse(URL_USUARIOS)))
        assert 'Usuario "María Gómez" dado de alta con éxito.' in pantalla
        assert SIN_CORREO in pantalla

        assert recarga(aceptar(cliente, URL_APLICAR_RECHAZAR, ruiz.pk))
        assert estado_de(ruiz) is None
        pantalla = texto(cliente.get(reverse(URL_USUARIOS)))
        assert 'Registro de "Pedro Ruiz" rechazado.' in pantalla
        assert SIN_CORREO in pantalla

    def test_la_falla_inesperada(self, cliente, maria, anuncios):
        """[CP-1239]"""
        with patch.object(
            Usuario, "confirmar_registro", side_effect=DatabaseError("la base no responde")
        ):
            aceptar(cliente, URL_APLICAR_CONFIRMAR, maria.pk)
        assert "No se pudo dar de alta al usuario." in texto(cliente.get(reverse(URL_USUARIOS)))

        with patch.object(
            Usuario, "rechazar_registro", side_effect=DatabaseError("la base no responde")
        ):
            aceptar(cliente, URL_APLICAR_RECHAZAR, maria.pk)
        assert "No se pudo rechazar el registro." in texto(cliente.get(reverse(URL_USUARIOS)))

        assert [(a["operacion"], a["exito"]) for a in anuncios] == [
            ("Alta de usuario", False),
            ("Rechazo de registro", False),
        ]
        assert estado_de(maria) == ("Pendiente", {"Empleado"})
        assert mail.outbox == []


@pytest.mark.django_db
class TestLosQueNoSePueden:
    def test_los_registros_que_no_se_pueden_confirmar_ni_rechazar(
        self, cliente, maria, perez, lopez, anuncios
    ):
        """[CP-1240]"""
        for usuario_pk, mensaje in ((perez.pk, NO_PENDIENTE), (lopez.pk, NO_PENDIENTE)):
            for url, url_aceptar in (
                (URL_CONFIRMAR, URL_APLICAR_CONFIRMAR),
                (URL_RECHAZAR, URL_APLICAR_RECHAZAR),
            ):
                assert mensaje in texto(pedir(cliente, url, usuario_pk)), (usuario_pk, url)
                respuesta = aceptar(cliente, url_aceptar, usuario_pk)
                assert mensaje in texto(respuesta), (usuario_pk, url_aceptar)
                assert not recarga(respuesta)
        for url in (URL_CONFIRMAR, URL_RECHAZAR):
            assert NO_EXISTE in texto(pedir(cliente, url, 999999))
        for url in (URL_APLICAR_CONFIRMAR, URL_APLICAR_RECHAZAR):
            assert NO_EXISTE in texto(aceptar(cliente, url, 999999))
        assert estado_de(perez) == ("Activo", {"Empleado"})
        assert estado_de(lopez) == ("Inactivo", {"Empleado"})

        assert PREGUNTA_RECHAZAR in texto(pedir(cliente, URL_RECHAZAR, maria.pk))
        Usuario.objects.get(pk=maria.pk).confirmar_registro()
        respuesta = aceptar(cliente, URL_APLICAR_RECHAZAR, maria.pk)

        assert NO_PENDIENTE in texto(respuesta)
        assert not recarga(respuesta)
        assert estado_de(maria) == ("Activo", {"Empleado"})
        assert mail.outbox == []
        assert anuncios == []

    def test_solo_el_gerente(self, client, maria, perez, anuncios):
        """[CP-1241]"""
        client.force_login(perez)

        respuestas = [
            pedir(client, URL_CONFIRMAR, maria.pk),
            pedir(client, URL_RECHAZAR, maria.pk),
            aceptar(client, URL_APLICAR_CONFIRMAR, maria.pk),
            aceptar(client, URL_APLICAR_RECHAZAR, maria.pk),
        ]

        for respuesta in respuestas:
            assert SIN_ACCESO in texto(respuesta)
        assert estado_de(maria) == ("Pendiente", {"Empleado"})
        assert mail.outbox == []
        assert anuncios == []


# ############################################################################
# 20. RECORRIDO COMPLETO DE LOS CASOS DE USO — CU-42, D-948
# ############################################################################


@pytest.mark.django_db
class TestRecorridoCompletoDeLaConfirmacion:
    def test_recorrido_completo_de_la_confirmacion_de_un_registro(self, cliente, maria, anuncios):
        """[CP-1701]"""
        # 1. El botón de la pantalla de usuarios abre la ventana con los datos.
        confirmar = reverse(URL_CONFIRMAR, args=[maria.pk])
        assert confirmar in fila(texto(cliente.get(reverse(URL_USUARIOS))), "María Gómez")
        ventana = texto(pedir(cliente, URL_CONFIRMAR, maria.pk))
        for dato in DATOS_MARIA:
            assert dato in ventana, dato
        assert PREGUNTA_CONFIRMAR in ventana

        # 2. "Aceptar" activa la cuenta con el rol Empleado, envía el correo y lo anuncia.
        assert recarga(aceptar(cliente, URL_APLICAR_CONFIRMAR, maria.pk))
        assert estado_de(maria) == ("Activo", {"Empleado"})
        assert [correo.to for correo in mail.outbox] == [["maria.gomez@correo.com"]]
        assert [(a["operacion"], a["exito"]) for a in anuncios] == [("Alta de usuario", True)]
        pantalla = texto(cliente.get(reverse(URL_USUARIOS)))
        assert "con éxito" in pantalla
        assert "Activo" in fila(pantalla, "María Gómez")

        # 3. María inicia sesión con su correo y su contraseña.
        persona = Client()
        persona.post(
            reverse(URL_LOGIN), {"correo": "maria.gomez@correo.com", "contrasena": CONTRASENA}
        )
        assert int(persona.session["_auth_user_id"]) == maria.pk
