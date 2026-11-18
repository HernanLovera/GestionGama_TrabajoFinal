"""
Pruebas del ingreso con Google (paso 10 del módulo de usuarios) — Gestión Gama.

Pruebas de integración: usan las pantallas con el cliente de pruebas de Django,
como lo haría el navegador (la ventana de la confirmación y Aceptar, como los
pide HTMX), y verifican lo que recibe la persona, la cuenta, la notificación y
el correo al gerente.

Fuentes: CU-48, CU-49 (secuencia alternativa 2), CO-61 a CO-63, RF-18, RF-19 y
las decisiones del autor D-690 a D-697 (docs/Usuarios/pruebas/), con D-585,
D-586, D-590, D-595 a D-598, D-600 y D-601.

Google no participa: las dos funciones de apps/usuarios/google.py se reemplazan
donde las usan las vistas (D-697, como los módulos externos de D-40). La
página de Google es una dirección de prueba y sus datos, los que pone cada caso.
"""

import html
import re
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from django.test import Client
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.roles.models import Rol
from apps.usuarios.models import Registro, Usuario

from .ayudantes import CONTRASENA, crear_usuario

URL_LOGIN = "usuarios:login"
URL_REGISTRO = "usuarios:registro"
URL_INVENTARIO = "inventario:inventario"
URL_INICIAR = "usuarios:iniciar_sesion_con_google"
URL_REGISTRARSE = "usuarios:registrarse_con_google"
URL_VUELTA = "usuarios:vuelta_de_google"
URL_FORMULARIO = "usuarios:registro_con_google"
URL_CONFIRMAR = "usuarios:confirmar_registro_con_google"
URL_APLICAR = "usuarios:aplicar_registro_con_google"
URL_CANCELAR = "usuarios:cancelar_registro_con_google"

NO_COMPLETO = "No se pudo completar el ingreso con Google."
NO_DISPONIBLE = "El ingreso con Google no está disponible en este momento."
NO_VINCULADA = "No hay una cuenta registrada con esa cuenta de Google. Regístrese con Google."
YA_GOOGLE = "Esa cuenta de Google ya está registrada. Inicie sesión con Google."
YA_CORREO = (
    "Ya existe una cuenta con ese correo. Inicie sesión con su contraseña y vincule Google "
    "desde Mi cuenta."
)
PENDIENTE = (
    "Su registro quedó pendiente de confirmación. Le avisaremos por correo cuando el "
    "gerente lo apruebe."
)
NO_APROBADO = "Su registro todavía no fue aprobado por el gerente."
INACTIVA = "Su cuenta ya no está activa."
INVALIDAS = "Las credenciales son inválidas."
PREGUNTA = "¿Está seguro de que quiere registrarse con estos datos?"
SOLICITUD = "Solicitud de registro"
ASUNTO = "Nueva solicitud de registro: María José López"

MARIA = {
    "id": "google-maria",
    "nombre": "María",
    "apellido": "López",
    "correo": "maria.lopez@gmail.com",
    "verificado": True,
}
DATOS_FORMULARIO = {
    "nombre_usuario": "María José",
    "apellido_usuario": "López",
    "dni_usuario": "35987654",
    "telefono_usuario": "3758456677",
    "direccion_usuario": "Belgrano 1234",
}


# ---------------------------------------------------------------------------- ayudas


def texto(respuesta):
    return respuesta.content.decode()


def visible(respuesta):
    """El texto que se ve, sin las etiquetas y con los espacios unificados."""
    sin_etiquetas = re.sub(r"<[^>]+>", " ", texto(respuesta))
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def va_a(respuesta, url):
    return respuesta.status_code == 302 and respuesta.url == reverse(url)


def copia(ventana):
    """La copia oculta de los datos que lleva la ventana, como la envía Aceptar."""
    valores = {}
    for campo in re.findall(r'<input\b[^>]*type="hidden"[^>]*>', texto(ventana)):
        nombre = re.search(r'name="([^"]*)"', campo)
        valor = re.search(r'value="([^"]*)"', campo)
        if nombre:
            valores[nombre.group(1)] = html.unescape(valor.group(1)) if valor else ""
    return valores


def ir_y_volver(client, google, ida, datos, **vuelta):
    """
    Pide ir a Google (iniciar sesión o registrarse) y vuelve de Google con esos
    datos, como lo haría el navegador. Devuelve la respuesta de la vuelta.
    """
    client.get(reverse(ida))
    google.datos = datos
    parametros = {"code": "codigo-de-google", "state": google.states[-1], **vuelta}
    return client.get(reverse(URL_VUELTA), parametros)


def mensaje_del_inicio(client, respuesta):
    """La vuelta lleva al inicio de sesión: el texto que se ve ahí."""
    assert respuesta.status_code == 302
    assert respuesta.url.startswith(reverse(URL_LOGIN))
    return visible(client.get(respuesta.url))


def avisos(anuncios, operacion):
    return [
        (anuncio["detalle"], anuncio.get("solo_gerente"), anuncio["exito"])
        for anuncio in anuncios
        if anuncio["operacion"] == operacion
    ]


def con_sesion(client):
    return "_auth_user_id" in client.session


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def google(monkeypatch):
    """
    Simula a Google: la dirección de su página (que recuerda cada código que
    recibe) y los datos que devuelve, o la falla si no responde.
    """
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
def gerente(db):
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Ricardo",
        apellido_usuario="Lovera",
        correo_usuario="ricardo@gama.com",
    )


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


def cuenta_de_google(id_google, estado="Activo", **datos):
    """Una cuenta registrada con Google: vinculada y sin contraseña propia."""
    usuario = crear_usuario(
        roles=Rol.objects.filter(pk=2),
        estado=estado,
        baja=estado == "Inactivo",
        id_google_usuario=id_google,
        **datos,
    )
    usuario.set_unusable_password()
    usuario.save()
    return usuario


# ############################################################################
# LOS BOTONES Y LA IDA A GOOGLE
# ############################################################################


@pytest.mark.django_db
class TestBotonesEIda:
    def test_los_botones_del_inicio_de_sesion(self, client, gerente):
        """[CP-1294]"""
        respuesta = client.get(reverse(URL_LOGIN))
        contenido = texto(respuesta)

        assert re.search(
            rf'<a\b[^>]*class="login-proveedor"[^>]*href="{re.escape(reverse(URL_INICIAR))}"',
            contenido,
        ) or re.search(
            rf'<a\b[^>]*href="{re.escape(reverse(URL_INICIAR))}"[^>]*class="login-proveedor"',
            contenido,
        )
        # Sin el espacio que deja la etiqueta del enlace antes del punto.
        pie_visible = re.sub(r"\s+\.", ".", visible(respuesta))
        assert "¿No tenés una cuenta? Registrate o registrate con Google." in pie_visible
        pie = re.search(r'<p class="login-pie">(.*?)</p>', contenido, re.S).group(1)
        assert f'href="{reverse(URL_REGISTRO)}"' in pie
        assert f'href="{reverse(URL_REGISTRARSE)}"' in pie

    @pytest.mark.parametrize("ida", [URL_INICIAR, URL_REGISTRARSE])
    def test_la_ida_a_google(self, client, gerente, google, ida):
        """[CP-1295]"""
        primera = client.get(reverse(ida))
        segunda = client.get(reverse(ida))

        assert len(google.states) == 2
        assert google.states[0] != google.states[1]
        for respuesta, state in zip((primera, segunda), google.states, strict=True):
            assert respuesta.status_code == 302
            assert respuesta.url == (
                f"https://accounts.google.com/o/oauth2/v2/auth?prueba=1&state={state}"
            )


# ############################################################################
# INICIAR SESIÓN CON GOOGLE
# ############################################################################


@pytest.mark.django_db
class TestIniciarSesionConGoogle:
    def test_iniciar_sesion_con_google(self, client, gerente, google, anuncios):
        """[CP-1296]"""
        cuenta_de_google("google-juan", nombre_usuario="Juan", apellido_usuario="Pérez")
        cuenta_de_google("google-maria", estado="Pendiente")
        cuenta_de_google("google-ana", estado="Inactivo")

        def datos(id_google):
            return {**MARIA, "id": id_google}

        respuesta = ir_y_volver(client, google, URL_INICIAR, datos("google-juan"))
        assert va_a(respuesta, URL_INVENTARIO)
        assert con_sesion(client)
        assert avisos(anuncios, "Inicio de sesión") == [("Juan Pérez inició sesión.", True, True)]

        for id_google, mensaje in (
            ("google-maria", NO_APROBADO),
            ("google-ana", INACTIVA),
            ("google-nadie", NO_VINCULADA),
        ):
            client.logout()
            respuesta = ir_y_volver(client, google, URL_INICIAR, datos(id_google))
            assert mensaje in mensaje_del_inicio(client, respuesta), id_google
            assert not con_sesion(client)
        assert len(avisos(anuncios, "Inicio de sesión")) == 1

    def test_una_cuenta_de_google_no_entra_con_contrasena(self, client, gerente):
        """[CP-1301]"""
        cuenta_de_google("google-juan", correo_usuario="juan@gama.com")

        con_contrasena = client.post(
            reverse(URL_LOGIN), {"correo": "juan@gama.com", "contrasena": CONTRASENA}
        )
        sin_contrasena = client.post(
            reverse(URL_LOGIN), {"correo": "juan@gama.com", "contrasena": ""}
        )

        assert INVALIDAS in visible(con_contrasena)
        assert "La contraseña es obligatoria." in visible(sin_contrasena)
        assert not con_sesion(client)


# ############################################################################
# LOS ERRORES DE LA VUELTA
# ############################################################################


@pytest.mark.django_db
class TestErroresDeLaVuelta:
    def test_los_errores_de_la_vuelta(self, client, gerente, google):
        """[CP-1297]"""
        cuenta_de_google("google-maria")

        cancelo = ir_y_volver(client, google, URL_INICIAR, MARIA, error="access_denied")
        assert NO_COMPLETO in mensaje_del_inicio(client, cancelo)

        otro_codigo = ir_y_volver(client, google, URL_INICIAR, MARIA, state="otro-codigo")
        assert NO_COMPLETO in mensaje_del_inicio(client, otro_codigo)

        client.logout()
        sin_ida = client.get(reverse(URL_VUELTA), {"code": "codigo", "state": "un-codigo"})
        assert NO_COMPLETO in mensaje_del_inicio(client, sin_ida)

        sin_verificar = ir_y_volver(client, google, URL_INICIAR, {**MARIA, "verificado": False})
        assert NO_COMPLETO in mensaje_del_inicio(client, sin_verificar)

        google.falla = ConnectionError("Google no responde")
        no_responde = ir_y_volver(client, google, URL_INICIAR, MARIA)
        assert NO_DISPONIBLE in mensaje_del_inicio(client, no_responde)
        google.falla = None

        sin_codigo = ir_y_volver(client, google, URL_INICIAR, MARIA, code="")
        assert NO_COMPLETO in mensaje_del_inicio(client, sin_codigo)

        # El código de la ida sirve una sola vez.
        client.get(reverse(URL_INICIAR))
        google.datos = {**MARIA, "id": "google-nadie"}
        vuelta = {"code": "codigo-de-google", "state": google.states[-1]}
        primera = client.get(reverse(URL_VUELTA), vuelta)
        assert NO_VINCULADA in mensaje_del_inicio(client, primera)
        repetida = client.get(reverse(URL_VUELTA), vuelta)
        assert NO_COMPLETO in mensaje_del_inicio(client, repetida)

        assert not con_sesion(client)
        assert Usuario.objects.count() == 2


# ############################################################################
# REGISTRARSE CON GOOGLE
# ############################################################################


@pytest.mark.django_db
class TestRegistrarseConGoogle:
    def test_la_vuelta_del_registro(self, client, gerente, google):
        """[CP-1298]"""
        cuenta_de_google("google-juan")
        crear_usuario(correo_usuario="carlos@gama.com")

        ya_registrada = ir_y_volver(client, google, URL_REGISTRARSE, {**MARIA, "id": "google-juan"})
        assert YA_GOOGLE in mensaje_del_inicio(client, ya_registrada)

        con_cuenta = ir_y_volver(
            client,
            google,
            URL_REGISTRARSE,
            {**MARIA, "id": "google-carlos", "correo": "carlos@gama.com"},
        )
        assert YA_CORREO in mensaje_del_inicio(client, con_cuenta)

        nueva = ir_y_volver(client, google, URL_REGISTRARSE, MARIA)
        assert va_a(nueva, URL_FORMULARIO)
        pantalla = client.get(reverse(URL_FORMULARIO))
        contenido = texto(pantalla)
        assert "Registrarse con Google" in visible(pantalla)
        assert re.search(r'<input\b[^>]*name="nombre_usuario"[^>]*value="María"', contenido)
        assert re.search(r'<input\b[^>]*name="apellido_usuario"[^>]*value="López"', contenido)
        assert "maria.lopez@gmail.com" in visible(pantalla)
        assert 'name="correo_usuario"' not in contenido
        for campo in ("dni_usuario", "telefono_usuario", "direccion_usuario"):
            assert f'name="{campo}"' in contenido, campo
        assert 'type="password"' not in contenido

    def test_registrar(self, client, gerente, google):
        """[CP-1299]"""
        Registro.registrar(
            "Ana", "Paz", "31000111", "ana.paz@gmail.com", "3874000000", "Calle 1", CONTRASENA
        )
        ir_y_volver(client, google, URL_REGISTRARSE, MARIA)

        def registrar(**cambios):
            return client.post(
                reverse(URL_CONFIRMAR), {**DATOS_FORMULARIO, **cambios}, HTTP_HX_REQUEST="true"
            )

        invalidos = registrar(dni_usuario="30.123.456", telefono_usuario="")
        errores = invalidos.context["form"].errors
        assert errores["dni_usuario"] == [
            "El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios."
        ]
        assert errores["telefono_usuario"] == ["El teléfono es obligatorio."]
        assert PREGUNTA not in visible(invalidos)

        pendiente = registrar(dni_usuario="31000111")
        assert pendiente.context["form"].errors["dni_usuario"] == [
            "Ya existe una cuenta pendiente de confirmación con ese DNI."
        ]

        ventana = registrar()
        mostrado = visible(ventana)
        assert PREGUNTA in mostrado
        for dato in (
            "María José",
            "López",
            "35987654",
            "3758456677",
            "Belgrano 1234",
            "maria.lopez@gmail.com",
            "Aceptar",
            "Cancelar",
        ):
            assert dato in mostrado, dato
        assert re.search(
            r'<button\b[^>]*type="button"[^>]*onclick="cerrarModal\(\)"', texto(ventana)
        )
        assert "correo_usuario" not in copia(ventana)
        assert not Usuario.objects.filter(correo_usuario="maria.lopez@gmail.com").exists()

        # Una cuenta con ese correo creada después de volver de Google: el error va arriba.
        crear_usuario(correo_usuario="maria.lopez@gmail.com")
        con_cuenta = registrar()
        assert PREGUNTA not in visible(con_cuenta)
        assert con_cuenta.context["form"].non_field_errors() == [YA_CORREO]

    def test_aceptar_da_de_alta_la_cuenta_y_avisa_al_gerente(
        self, client, gerente, google, anuncios, mailoutbox, django_capture_on_commit_callbacks
    ):
        """[CP-1300]"""
        registro = Registro.registrar(
            "María",
            "López",
            "31000111",
            "maria.lopez@gmail.com",
            "3874000000",
            "Calle 1",
            CONTRASENA,
        )
        ir_y_volver(client, google, URL_REGISTRARSE, MARIA)
        ventana = client.post(reverse(URL_CONFIRMAR), DATOS_FORMULARIO, HTTP_HX_REQUEST="true")

        with django_capture_on_commit_callbacks(execute=True):
            respuesta = client.post(
                reverse(URL_APLICAR),
                {**copia(ventana), "correo_usuario": "otro@gama.com"},
                HTTP_HX_REQUEST="true",
            )

        cuenta = Usuario.objects.get(id_google_usuario="google-maria")
        assert (
            cuenta.nombre_usuario,
            cuenta.apellido_usuario,
            cuenta.dni_usuario,
            cuenta.correo_usuario,
            cuenta.telefono_usuario,
            cuenta.direccion_usuario,
            cuenta.estado,
        ) == (
            "María José",
            "López",
            "35987654",
            "maria.lopez@gmail.com",
            "3758456677",
            "Belgrano 1234",
            "Pendiente",
        )
        assert list(cuenta.roles.all()) == [Rol.objects.get(pk=2)]
        assert not cuenta.has_usable_password()
        registro.refresh_from_db()
        assert registro.estado == "Vencido"
        assert avisos(anuncios, SOLICITUD) == [
            ("María José López (maria.lopez@gmail.com) solicitó registrarse.", True, True)
        ]
        assert [(correo.to, correo.subject) for correo in mailoutbox] == [
            (["ricardo@gama.com"], ASUNTO)
        ]

        destino = respuesta.headers.get("HX-Redirect")
        assert destino is not None and destino.startswith(reverse(URL_LOGIN))
        assert PENDIENTE in visible(client.get(destino))
        assert va_a(client.get(reverse(URL_FORMULARIO)), URL_REGISTRARSE)

    def test_sin_los_datos_de_google_cancelar_y_con_la_sesion_iniciada(
        self, client, gerente, google
    ):
        """[CP-1302]"""
        assert va_a(client.get(reverse(URL_FORMULARIO)), URL_REGISTRARSE)
        assert va_a(client.post(reverse(URL_CONFIRMAR), DATOS_FORMULARIO), URL_REGISTRARSE)
        assert va_a(client.post(reverse(URL_APLICAR), DATOS_FORMULARIO), URL_REGISTRARSE)

        ir_y_volver(client, google, URL_REGISTRARSE, MARIA)
        pantalla = texto(client.get(reverse(URL_FORMULARIO)))
        assert re.search(
            rf'<form\b[^>]*action="{re.escape(reverse(URL_CANCELAR))}"[^>]*method="post"', pantalla
        ) or re.search(
            rf'<form\b[^>]*method="post"[^>]*action="{re.escape(reverse(URL_CANCELAR))}"', pantalla
        )
        assert va_a(client.post(reverse(URL_CANCELAR)), URL_LOGIN)
        assert va_a(client.get(reverse(URL_FORMULARIO)), URL_REGISTRARSE)

        ir_y_volver(client, google, URL_REGISTRARSE, MARIA)
        client.force_login(crear_usuario(roles=Rol.objects.filter(pk=2)))
        assert va_a(client.get(reverse(URL_INICIAR)), URL_INVENTARIO)
        assert va_a(client.get(reverse(URL_REGISTRARSE)), URL_INVENTARIO)
        assert va_a(client.get(reverse(URL_VUELTA), {"code": "c", "state": "s"}), URL_INVENTARIO)
        assert va_a(client.get(reverse(URL_FORMULARIO)), URL_INVENTARIO)
        assert va_a(client.post(reverse(URL_CONFIRMAR), DATOS_FORMULARIO), URL_INVENTARIO)
        assert va_a(client.post(reverse(URL_APLICAR), DATOS_FORMULARIO), URL_INVENTARIO)
        assert va_a(client.post(reverse(URL_CANCELAR)), URL_INVENTARIO)

        assert not Usuario.objects.filter(correo_usuario="maria.lopez@gmail.com").exists()


# ############################################################################
# 18. EL RECORRIDO COMPLETO DEL REGISTRO CON GOOGLE — CU-48, CU-42, CU-49, D-905
# ############################################################################


@pytest.mark.django_db
class TestRecorridoCompletoDelRegistroConGoogle:
    def test_del_registro_con_google_al_inicio_de_sesion(
        self, client, gerente, google, mailoutbox, django_capture_on_commit_callbacks
    ):
        """[CP-1628]"""
        persona = client
        pantalla_del_gerente = Client()
        pantalla_del_gerente.force_login(gerente)

        # 1. La persona se registra con Google: completa sus datos y acepta.
        assert va_a(ir_y_volver(persona, google, URL_REGISTRARSE, MARIA), URL_FORMULARIO)
        ventana = persona.post(reverse(URL_CONFIRMAR), DATOS_FORMULARIO, HTTP_HX_REQUEST="true")
        with django_capture_on_commit_callbacks(execute=True):
            persona.post(reverse(URL_APLICAR), copia(ventana), HTTP_HX_REQUEST="true")
        cuenta = Usuario.objects.get(id_google_usuario="google-maria")
        assert cuenta.estado == "Pendiente"
        assert [correo.to for correo in mailoutbox] == [["ricardo@gama.com"]]

        # 2. Mientras el gerente no la autoriza, no puede entrar.
        persona.logout()
        ir_y_volver(persona, google, URL_INICIAR, MARIA)
        assert not con_sesion(persona)

        # 3. El gerente ve la solicitud en la pantalla de usuarios y la confirma.
        confirmar = reverse("usuarios:confirmar_solicitud", args=[cuenta.pk])
        aplicar = reverse("usuarios:aplicar_confirmar_solicitud", args=[cuenta.pk])
        assert confirmar in texto(pantalla_del_gerente.get(reverse("usuarios:usuarios")))
        ventana = pantalla_del_gerente.get(confirmar, HTTP_HX_REQUEST="true")
        assert aplicar in texto(ventana)
        mailoutbox.clear()
        with django_capture_on_commit_callbacks(execute=True):
            pantalla_del_gerente.post(aplicar, HTTP_HX_REQUEST="true")
        cuenta.refresh_from_db()
        assert cuenta.estado == "Activo"
        assert [correo.to for correo in mailoutbox] == [["maria.lopez@gmail.com"]]

        # 4. Ahora inicia sesión con Google y llega a su primera pantalla.
        respuesta = ir_y_volver(persona, google, URL_INICIAR, MARIA)
        assert con_sesion(persona)
        assert int(persona.session["_auth_user_id"]) == cuenta.pk
        assert persona.get(respuesta.url).status_code == 200


# ############################################################################
# 19. CAJA BLANCA DE LAS OPERACIONES — D-924
# ############################################################################


class TestCajaBlancaRegistroConGoogle:
    def test_aceptar_con_datos_que_ya_no_valen(
        self, client, gerente, google, anuncios, mailoutbox, django_capture_on_commit_callbacks
    ):
        """[CP-1655]"""
        ir_y_volver(client, google, URL_REGISTRARSE, MARIA)
        ventana = client.post(reverse(URL_CONFIRMAR), DATOS_FORMULARIO, HTTP_HX_REQUEST="true")
        assert PREGUNTA in visible(ventana)
        crear_usuario(dni_usuario="35987654")

        with django_capture_on_commit_callbacks(execute=True):
            respuesta = client.post(reverse(URL_APLICAR), copia(ventana), HTTP_HX_REQUEST="true")

        assert "HX-Redirect" not in respuesta.headers
        assert "Ya existe una cuenta con ese DNI." in visible(respuesta)
        assert not Usuario.objects.filter(id_google_usuario="google-maria").exists()
        assert avisos(anuncios, SOLICITUD) == []
        assert mailoutbox == []

    def test_al_dar_de_alta_la_cuenta_de_google_ya_quedo_registrada(
        self, client, gerente, google, anuncios, mailoutbox, django_capture_on_commit_callbacks
    ):
        """[CP-1656]"""
        ir_y_volver(client, google, URL_REGISTRARSE, MARIA)
        ventana = client.post(reverse(URL_CONFIRMAR), DATOS_FORMULARIO, HTTP_HX_REQUEST="true")
        assert PREGUNTA in visible(ventana)
        original = Usuario.registrar_con_google

        def con_otro_registro_antes(*args, **kwargs):
            """La misma cuenta de Google queda registrada después del control del formulario."""
            original(
                "google-maria",
                "María",
                "López",
                "maria.lopez@gmail.com",
                "36000111",
                "3758000000",
                "Belgrano 99",
            )
            return original(*args, **kwargs)

        with patch.object(Usuario, "registrar_con_google", side_effect=con_otro_registro_antes):
            with django_capture_on_commit_callbacks(execute=True):
                respuesta = client.post(
                    reverse(URL_APLICAR), copia(ventana), HTTP_HX_REQUEST="true"
                )

        assert "HX-Redirect" not in respuesta.headers
        assert YA_GOOGLE in visible(respuesta)
        assert list(
            Usuario.objects.filter(id_google_usuario="google-maria").values_list(
                "dni_usuario", flat=True
            )
        ) == ["36000111"]
        assert avisos(anuncios, SOLICITUD) == []
        assert mailoutbox == []


# ############################################################################
# 20. RECORRIDO COMPLETO DE LOS CASOS DE USO — CU-48, D-948
# ############################################################################


@pytest.mark.django_db
class TestRecorridoCompletoDelRegistroConGoogleCU48:
    def test_recorrido_completo_del_registro_con_google(
        self, client, gerente, google, anuncios, mailoutbox, django_capture_on_commit_callbacks
    ):
        """[CP-1702]"""
        # 1. Ir a Google y volver: el formulario con los datos de Google.
        assert va_a(ir_y_volver(client, google, URL_REGISTRARSE, MARIA), URL_FORMULARIO)
        formulario = client.get(reverse(URL_FORMULARIO))
        contenido = texto(formulario)
        assert re.search(r'<input\b[^>]*name="nombre_usuario"[^>]*value="María"', contenido)
        assert re.search(r'<input\b[^>]*name="apellido_usuario"[^>]*value="López"', contenido)
        assert "maria.lopez@gmail.com" in visible(formulario)
        assert 'name="correo_usuario"' not in contenido
        for campo in ("dni_usuario", "telefono_usuario", "direccion_usuario"):
            assert f'name="{campo}"' in contenido, campo
        assert 'type="password"' not in contenido

        # 2. Completar los datos y "Aceptar": la confirmación con los datos.
        ventana = client.post(reverse(URL_CONFIRMAR), DATOS_FORMULARIO, HTTP_HX_REQUEST="true")
        for dato in ("María José", "35987654", "3758456677", "Belgrano 1234"):
            assert dato in visible(ventana), dato
        assert not Usuario.objects.filter(correo_usuario="maria.lopez@gmail.com").exists()

        # 3. "Aceptar": la cuenta pendiente, vinculada a Google, y el aviso al gerente.
        with django_capture_on_commit_callbacks(execute=True):
            respuesta = client.post(reverse(URL_APLICAR), copia(ventana), HTTP_HX_REQUEST="true")
        cuenta = Usuario.objects.get(id_google_usuario="google-maria")
        assert (cuenta.nombre_usuario, cuenta.correo_usuario, cuenta.estado) == (
            "María José",
            "maria.lopez@gmail.com",
            "Pendiente",
        )
        assert not cuenta.has_usable_password()
        assert list(cuenta.roles.all()) == [Rol.objects.get(pk=2)]
        destino = respuesta.headers.get("HX-Redirect")
        assert destino is not None and destino.startswith(reverse(URL_LOGIN))
        assert "pendiente" in visible(client.get(destino)).lower()
        assert [correo.to for correo in mailoutbox] == [["ricardo@gama.com"]]
        assert [(solo, exito) for _, solo, exito in avisos(anuncios, SOLICITUD)] == [(True, True)]

        # 4. Mientras el gerente no confirma el registro, no puede iniciar sesión.
        ir_y_volver(client, google, URL_INICIAR, MARIA)
        assert not con_sesion(client)
