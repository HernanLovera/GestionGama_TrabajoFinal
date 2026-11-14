"""
Pruebas de la vinculación de la cuenta de Google (CU-129) — Gestión Gama.

Pruebas de integración: usan Mi cuenta, la ida y la vuelta de Google y la
página de la vinculación con el cliente de pruebas de Django, como lo haría el
navegador, y verifican lo que ve la persona, la cuenta y el anuncio.

Fuentes: CU-129, CO-140 a CO-142 y el DSD de CO-142, y las decisiones del autor
D-753 (docs/Usuarios/pruebas/PRUEBAS_usuarios_modelos.md) y D-754 a D-756
(docs/Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md), con D-694 y D-698.

Google no participa: las dos funciones de apps/usuarios/google.py se reemplazan
donde las usan las vistas, como en las pruebas del ingreso con Google (D-697).
Los nombres nuevos son los aprobados: usuarios:vincular_con_google (la ida),
usuarios:vincular_google (la página), usuarios:aplicar_vincular_google y
usuarios:cancelar_vincular_google.
"""

import html
import re
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.roles.models import Rol
from apps.usuarios.models import Usuario

from .ayudantes import crear_usuario

URL_LOGIN = "usuarios:login"
URL_INVENTARIO = "inventario:inventario"
URL_MI_CUENTA = "usuarios:mi_cuenta"
URL_INICIAR = "usuarios:iniciar_sesion_con_google"
URL_VUELTA = "usuarios:vuelta_de_google"
URL_IDA = "usuarios:vincular_con_google"
URL_PAGINA = "usuarios:vincular_google"
URL_ACEPTAR = "usuarios:aplicar_vincular_google"
URL_CANCELAR = "usuarios:cancelar_vincular_google"

PREGUNTA = (
    "¿Está seguro de que quiere vincular la cuenta de Google juan.personal@gmail.com a su cuenta?"
)
EXITO = "Su cuenta de Google se vinculó con éxito."
YA_VINCULADA = "Su cuenta ya está vinculada a una cuenta de Google."
DE_OTRA_CUENTA = "Esa cuenta de Google ya está vinculada a otra cuenta."
CORREO_DE_OTRA = "El correo de esa cuenta de Google pertenece a otra cuenta del sistema."
NO_COMPLETO = "No se pudo completar la vinculación con Google."
NO_DISPONIBLE = "La vinculación con Google no está disponible en este momento."
NO_SE_PUDO = "No se pudo vincular la cuenta de Google."
VINCULADA = "Cuenta de Google vinculada"

JUAN_GOOGLE = {
    "id": "google-juan",
    "nombre": "Juan",
    "apellido": "Pérez",
    "correo": "juan.personal@gmail.com",
    "verificado": True,
}


# ---------------------------------------------------------------------------- ayudas


def visible(respuesta):
    """El texto que se ve, sin las etiquetas y con los espacios unificados."""
    sin_etiquetas = re.sub(r"<[^>]+>", " ", respuesta.content.decode())
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def ir_y_volver(client, google, datos=JUAN_GOOGLE, **vuelta):
    """
    Pide la ida a Google para vincular y vuelve de Google con esos datos, como
    lo haría el navegador. Devuelve la respuesta de la vuelta.
    """
    client.get(reverse(URL_IDA))
    google.datos = datos
    parametros = {"code": "codigo-de-google", "state": google.states[-1], **vuelta}
    return client.get(reverse(URL_VUELTA), parametros)


def mensaje_de_la_pantalla(client, respuesta):
    """La respuesta lleva a la primera pantalla (inventario): el texto que se ve ahí."""
    assert respuesta.status_code == 302
    assert respuesta.url == reverse(URL_INVENTARIO)
    return visible(client.get(respuesta.url))


def id_google(usuario):
    return Usuario.objects.get(pk=usuario.pk).id_google_usuario


def mi_cuenta(client):
    return client.get(reverse(URL_MI_CUENTA), HTTP_HX_REQUEST="true")


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def google(monkeypatch):
    """Simula a Google: la dirección de su página y los datos que devuelve, o la falla."""
    simulado = SimpleNamespace(datos=None, falla=None, states=[])

    def url_de_google(request, state):
        simulado.states.append(state)
        return f"https://accounts.google.com/o/oauth2/v2/auth?prueba=1&state={state}"

    def datos_de_google(request, codigo):
        if simulado.falla is not None:
            raise simulado.falla
        return dict(simulado.datos)

    monkeypatch.setattr("apps.usuarios.views.google.url_de_google", url_de_google)
    monkeypatch.setattr("apps.usuarios.views.google.datos_de_google", datos_de_google)
    return simulado


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def juan(db):
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Juan",
        apellido_usuario="Pérez",
        dni_usuario="30123456",
        correo_usuario="juan@gama.com",
    )


@pytest.fixture
def laura(db):
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Laura",
        apellido_usuario="Díaz",
        correo_usuario="laura@gama.com",
        id_google_usuario="google-laura",
    )


@pytest.fixture
def maria(db):
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="María",
        apellido_usuario="Gómez",
        correo_usuario="maria@gama.com",
    )


@pytest.fixture
def cliente(client, juan, laura, maria):
    """El navegador con la sesión de Juan Pérez."""
    client.force_login(juan)
    return client


# ############################################################################
# 17. VINCULAR LA CUENTA DE GOOGLE
# ############################################################################


@pytest.mark.django_db
class TestLaIdaYLaVuelta:
    def test_el_enlace_en_mi_cuenta(self, cliente, laura):
        """[CP-1365]"""
        crudo = mi_cuenta(cliente).content.decode()
        enlace = re.search(r'<a\b([^>]*class="mi-cuenta-google"[^>]*)>(.*?)</a>', crudo, re.S)
        assert enlace
        assert f'href="{reverse(URL_IDA)}"' in enlace.group(1)
        assert "Vincular cuenta de Google" in re.sub(r"<[^>]+>", " ", enlace.group(2))

        cliente.force_login(laura)
        respuesta = mi_cuenta(cliente)
        assert VINCULADA in visible(respuesta)
        assert "Vincular cuenta de Google" not in visible(respuesta)
        assert f'href="{reverse(URL_IDA)}"' not in respuesta.content.decode()

    def test_la_ida_a_google(self, cliente, client, google):
        """[CP-1366]"""
        respuesta = cliente.get(reverse(URL_IDA))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith("https://accounts.google.com/")
        assert cliente.session["google_state"] == google.states[-1]
        assert f"state={google.states[-1]}" in respuesta.url
        assert cliente.session["google_accion"] == "vincular"

        cliente.logout()
        respuesta = client.get(reverse(URL_IDA))
        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse(URL_LOGIN))

    def test_la_vuelta_muestra_la_confirmacion(self, cliente, juan, google, anuncios):
        """[CP-1367]"""
        respuesta = ir_y_volver(cliente, google)

        assert respuesta.status_code == 302
        assert respuesta.url == reverse(URL_PAGINA)
        pagina = cliente.get(respuesta.url)
        assert pagina.status_code == 200
        assert PREGUNTA in visible(pagina)
        crudo = pagina.content.decode()
        assert re.search(rf'<form\b[^>]*action="{reverse(URL_ACEPTAR)}"', crudo)
        assert re.search(rf'<form\b[^>]*action="{reverse(URL_CANCELAR)}"', crudo)
        assert "Aceptar" in visible(pagina) and "Cancelar" in visible(pagina)
        assert id_google(juan) is None
        assert anuncios == []


@pytest.mark.django_db
class TestAceptarYCancelar:
    def test_aceptar_vincula_la_cuenta(self, cliente, client, juan, google, anuncios):
        """[CP-1368]"""
        ir_y_volver(cliente, google)

        respuesta = cliente.post(reverse(URL_ACEPTAR))

        assert EXITO in mensaje_de_la_pantalla(cliente, respuesta)
        guardado = Usuario.objects.get(pk=juan.pk)
        assert (guardado.id_google_usuario, guardado.correo_usuario) == (
            "google-juan",
            "juan@gama.com",
        )
        assert [(a["operacion"], a["detalle"], a["exito"]) for a in anuncios] == [
            ("Vinculación con Google", "Juan Pérez", True)
        ]
        assert VINCULADA in visible(mi_cuenta(cliente))
        # Aceptar borró los datos de Google de la sesión: la página ya no está.
        otra_vez = cliente.get(reverse(URL_PAGINA))
        assert otra_vez.status_code == 302 and otra_vez.url == reverse(URL_INVENTARIO)

        cliente.logout()
        client.get(reverse(URL_INICIAR))
        google.datos = JUAN_GOOGLE
        entrada = client.get(
            reverse(URL_VUELTA), {"code": "codigo-de-google", "state": google.states[-1]}
        )
        assert entrada.status_code == 302 and entrada.url == reverse(URL_INVENTARIO)
        assert client.session["_auth_user_id"] == str(juan.pk)

    def test_cancelar_no_vincula(self, cliente, juan, google, anuncios):
        """[CP-1369]"""
        ir_y_volver(cliente, google)

        respuesta = cliente.post(reverse(URL_CANCELAR))

        assert respuesta.status_code == 302 and respuesta.url == reverse(URL_INVENTARIO)
        assert id_google(juan) is None
        for despues in (cliente.get(reverse(URL_PAGINA)), cliente.post(reverse(URL_ACEPTAR))):
            assert despues.status_code == 302 and despues.url == reverse(URL_INVENTARIO)
        assert id_google(juan) is None
        assert anuncios == []


@pytest.mark.django_db
class TestLosRechazos:
    def test_los_rechazos_a_la_vuelta(self, cliente, juan, laura, google, anuncios):
        """[CP-1370]"""
        cliente.force_login(laura)
        respuesta = ir_y_volver(cliente, google, {**JUAN_GOOGLE, "id": "google-otra"})
        assert YA_VINCULADA in mensaje_de_la_pantalla(cliente, respuesta)

        cliente.force_login(juan)
        for datos, mensaje in (
            ({**JUAN_GOOGLE, "id": "google-laura"}, DE_OTRA_CUENTA),
            ({**JUAN_GOOGLE, "correo": "maria@gama.com"}, CORREO_DE_OTRA),
        ):
            respuesta = ir_y_volver(cliente, google, datos)
            assert mensaje in mensaje_de_la_pantalla(cliente, respuesta), mensaje

        assert id_google(juan) is None
        assert id_google(laura) == "google-laura"
        assert anuncios == []

    def test_lo_que_cambia_antes_de_aceptar(self, cliente, juan, maria, google, anuncios):
        """[CP-1371]"""
        ir_y_volver(cliente, google)
        Usuario.objects.filter(pk=maria.pk).update(id_google_usuario="google-juan")

        respuesta = cliente.post(reverse(URL_ACEPTAR))

        assert DE_OTRA_CUENTA in mensaje_de_la_pantalla(cliente, respuesta)
        assert id_google(juan) is None
        assert anuncios == []

    @pytest.mark.parametrize(
        "vuelta, datos",
        [
            ({"state": "otro-codigo"}, JUAN_GOOGLE),
            ({"code": ""}, JUAN_GOOGLE),
            ({"error": "access_denied"}, JUAN_GOOGLE),
            ({}, {**JUAN_GOOGLE, "verificado": False}),
        ],
        ids=["state_distinto", "sin_codigo", "cancelado_en_google", "correo_sin_verificar"],
    )
    def test_google_no_autentica(self, cliente, juan, google, anuncios, vuelta, datos):
        """[CP-1372]"""
        respuesta = ir_y_volver(cliente, google, datos, **vuelta)

        assert NO_COMPLETO in mensaje_de_la_pantalla(cliente, respuesta)
        assert id_google(juan) is None
        assert anuncios == []

    def test_google_no_responde(self, cliente, juan, google, anuncios):
        """[CP-1373]"""
        google.falla = ConnectionError("Google no responde")

        respuesta = ir_y_volver(cliente, google)

        assert NO_DISPONIBLE in mensaje_de_la_pantalla(cliente, respuesta)
        assert id_google(juan) is None
        assert anuncios == []

    def test_sin_la_sesion_iniciada(self, client, juan, laura, maria, google, anuncios):
        """[CP-1374]"""
        sesion = client.session
        sesion["google_state"] = "codigo-guardado"
        sesion["google_accion"] = "vincular"
        sesion.save()
        google.datos = JUAN_GOOGLE

        respuestas = [
            client.get(
                reverse(URL_VUELTA), {"code": "codigo-de-google", "state": "codigo-guardado"}
            ),
            client.get(reverse(URL_PAGINA)),
            client.post(reverse(URL_ACEPTAR)),
            client.post(reverse(URL_CANCELAR)),
        ]

        for respuesta in respuestas:
            assert respuesta.status_code == 302
            assert respuesta.url.startswith(reverse(URL_LOGIN))
        assert id_google(juan) is None
        assert anuncios == []

    def test_falla_inesperada_al_aceptar(self, cliente, juan, google, anuncios):
        """[CP-1375]"""
        ir_y_volver(cliente, google)

        with patch.object(Usuario, "save", side_effect=DatabaseError("la base no responde")):
            respuesta = cliente.post(reverse(URL_ACEPTAR))

        assert NO_SE_PUDO in mensaje_de_la_pantalla(cliente, respuesta)
        assert [(a["operacion"], a["exito"]) for a in anuncios] == [
            ("Vinculación con Google", False)
        ]
        assert id_google(juan) is None
