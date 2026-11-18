"""
Pruebas del registro de una cuenta (paso 4 del módulo de usuarios) — Gestión
Gama.

Pruebas de integración: usan la pantalla del registro con el cliente de pruebas
de Django, como lo haría el navegador (la ventana de la confirmación y Aceptar,
como los pide HTMX), y verifican lo que recibe el solicitante, la cuenta
registrada, la notificación y el correo al gerente.

Fuentes: CU-47, RF-18, RF-19, CO-59, CO-60, el DSS de CU-47 y las decisiones
del autor D-594 a D-602 (docs/Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md),
con D-562 a D-566, D-571, D-585 y D-586. La contraseña, que no vuelve en la
confirmación, con D-677. La confirmación del correo, con D-685 a D-689 (y
D-680 a D-684 del modelo).

Del código existente se toman solo el nombre de la URL del inicio de sesión y
de la pantalla del inventario, la señal de los anuncios y el ayudante de los
usuarios (D-579). Los nombres nuevos son los aprobados: las direcciones
usuarios:registro, usuarios:confirmar_registro y usuarios:aplicar_registro, y
los campos de RegistroForm.
"""

import html
import re
from datetime import datetime, timedelta
from smtplib import SMTPException
from unittest.mock import patch
from urllib.parse import urlsplit

import pytest
from django.core.mail.backends.locmem import EmailBackend
from django.urls import reverse
from django.utils import timezone
from freezegun import freeze_time

from apps.comun.operaciones import operacion_realizada
from apps.roles.models import Rol
from apps.usuarios.forms import RegistroForm
from apps.usuarios.models import Registro, Usuario

from .ayudantes import crear_usuario

URL_REGISTRO = "usuarios:registro"
URL_CONFIRMAR = "usuarios:confirmar_registro"  # Registrar: controla y abre la ventana
URL_APLICAR = "usuarios:aplicar_registro"  # Aceptar: guarda el registro y envía el correo
URL_CONFIRMAR_CORREO = "usuarios:confirmar_correo"  # el enlace del correo
URL_LOGIN = "usuarios:login"
URL_INVENTARIO = "inventario:inventario"

PREGUNTA = "¿Está seguro de que quiere registrarse con estos datos?"
REGISTRADO = (
    "Su registro quedó pendiente de confirmación. Le avisaremos por correo cuando el "
    "gerente lo apruebe."
)
REPETIR = "Debe repetir la contraseña."
ENVIADO = (
    "Le enviamos un correo a juan@gama.com. Diríjase a su correo y siga las instrucciones "
    "para completar el registro."
)
NO_ENVIO = "No se pudo enviar el correo de confirmación. Intente nuevamente."
ASUNTO_CONFIRMACION = "Confirmá tu correo en Gama"
CUERPO_CONFIRMACION = (
    "Hola Juan:\n\n"
    "Para completar tu registro en Gama, confirmá tu correo con este enlace:\n"
    "{enlace}\n\n"
    "El enlace vence en 1 hora. Si no te registraste, ignorá este correo.\n\n"
    "-Gama"
)
CONFIRMADO = "Su correo fue confirmado."
DESPUES = (
    "Su cuenta quedó pendiente de confirmación del gerente. Le avisaremos por correo cuando "
    "la apruebe."
)
ENLACE_INVALIDO = "El enlace de confirmación no es válido o venció. Regístrese nuevamente."
PENDIENTE_DNI = "Ya existe una cuenta pendiente de confirmación con ese DNI."
PENDIENTE_CORREO = "Ya existe una cuenta pendiente de confirmación con ese correo."
# El 12/11/2026 a las 10:00, en la hora del sistema.
A_LAS_10 = timezone.make_aware(datetime(2026, 11, 12, 10, 0))
NO_COINCIDEN = "Las contraseñas no coinciden."
SOLICITUD = "Solicitud de registro"
ASUNTO = "Nueva solicitud de registro: Juan Pérez"
CUERPO = (
    "Hola Ricardo:\n\n"
    "Juan Pérez solicitó registrarse en el sistema con estos datos:\n"
    "- DNI: 30123456\n"
    "- Correo: juan@gama.com\n"
    "- Teléfono: 3874123456\n"
    "- Dirección: Av. Belgrano 1250, Salta\n\n"
    "Podés confirmar o rechazar la solicitud desde la pantalla de usuarios.\n\n"
    "-Gama"
)
CONTRASENA = "Ferre#2026"

DATOS = {
    "nombre_usuario": "Juan",
    "apellido_usuario": "Pérez",
    "dni_usuario": "30123456",
    "telefono_usuario": "3874123456",
    "direccion_usuario": "Av. Belgrano 1250, Salta",
    "correo_usuario": "juan@gama.com",
    "contrasena_usuario": CONTRASENA,
    "confirmacion_contrasena": CONTRASENA,
}


# ---------------------------------------------------------------------------- ayudas


def datos(**cambios):
    return {**DATOS, **cambios}


def registrar(client, valores):
    """Presiona Registrar con esos valores."""
    return client.post(reverse(URL_CONFIRMAR), valores, HTTP_HX_REQUEST="true")


def aceptar(client, valores, contrasena=CONTRASENA, confirmacion=CONTRASENA):
    """
    Presiona Aceptar en la ventana, que envía esos valores y, como el navegador,
    las dos contraseñas escritas en la pantalla del registro (D-677).
    """
    return client.post(
        reverse(URL_APLICAR),
        {**valores, "contrasena_usuario": contrasena, "confirmacion_contrasena": confirmacion},
        HTTP_HX_REQUEST="true",
    )


def texto(respuesta):
    return respuesta.content.decode()


def visible(respuesta):
    """El contenido sin los campos ocultos: lo que se muestra."""
    return re.sub(r'<input\b[^>]*type="hidden"[^>]*>', "", texto(respuesta))


def copia(ventana):
    """La copia oculta de los datos que lleva la ventana, como la envía Aceptar."""
    valores = {}
    for campo in re.findall(r'<input\b[^>]*type="hidden"[^>]*>', texto(ventana)):
        nombre = re.search(r'name="([^"]*)"', campo)
        valor = re.search(r'value="([^"]*)"', campo)
        if nombre:
            valores[nombre.group(1)] = html.unescape(valor.group(1)) if valor else ""
    return valores


def abre_la_ventana(respuesta):
    return respuesta.status_code == 200 and PREGUNTA in texto(respuesta)


def registrado(correo="juan@gama.com"):
    return Usuario.objects.filter(correo_usuario=correo).exists()


def enlace_del_correo(correo):
    """La dirección del enlace de confirmación del correo, como la abre el solicitante."""
    url = re.search(r"https?://\S+", correo.body).group(0)
    return urlsplit(url).path


def registrarse(client):
    """Juan Pérez se registra: Registrar y Aceptar, como en la pantalla."""
    return aceptar(client, copia(registrar(client, DATOS)))


def avisos(anuncios, operacion):
    return [
        (anuncio["detalle"], anuncio.get("solo_gerente"), anuncio["exito"])
        for anuncio in anuncios
        if anuncio["operacion"] == operacion
    ]


def va_a(respuesta, url):
    return respuesta.status_code == 302 and respuesta.url == reverse(url)


class EnvioQueFalla(EmailBackend):
    """Un envío de correos que siempre falla."""

    def send_messages(self, mensajes):
        raise SMTPException("El servidor de correo no responde")


# ---------------------------------------------------------------------------- fixtures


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


# ############################################################################
# 7. EL REGISTRO
# ############################################################################


@pytest.mark.django_db
class TestPantallaDelRegistro:
    def test_la_pantalla_del_registro(self, client, gerente):
        """[CP-1163]"""
        assert reverse(URL_REGISTRO) in texto(client.get(reverse(URL_LOGIN)))

        respuesta = client.get(reverse(URL_REGISTRO))

        assert respuesta.status_code == 200
        contenido = texto(respuesta)
        for parte in (
            "Registrarse",
            "Ingrese su nombre",
            "Ingrese su apellido",
            "Sin puntos",
            "Ingrese su teléfono",
            "Calle, número y localidad",
            "nombre@correo.com",
            "Ingrese una contraseña",
            "Repita la contraseña",
            "Registrar",
            "Cancelar",
            "Cambiar tema",
        ):
            assert parte in contenido, parte
        assert contenido.count('aria-label="Mostrar contraseña"') == 2
        assert "Inventario" not in contenido
        assert not re.search(r"Cerrar sesi[oó]n", contenido)


@pytest.mark.django_db
class TestRegistrarControlaLosDatos:
    def test_con_datos_validos_abre_la_confirmacion(self, client, gerente, anuncios, mailoutbox):
        """[CP-1164]"""
        ventana = registrar(client, DATOS)

        assert abre_la_ventana(ventana)
        mostrado = visible(ventana)
        for dato in (
            "Juan",
            "Pérez",
            "30123456",
            "3874123456",
            "Av. Belgrano 1250, Salta",
            "juan@gama.com",
            "Aceptar",
            "Cancelar",
        ):
            assert dato in mostrado, dato
        assert CONTRASENA not in mostrado
        assert re.search(rf'(hx-post|action)="{re.escape(reverse(URL_APLICAR))}"', texto(ventana))
        assert not registrado()
        assert anuncios == []
        assert mailoutbox == []

    def test_datos_obligatorios(self, client, gerente):
        """[CP-1165]"""
        respuesta = registrar(client, {nombre: "" for nombre in DATOS})

        assert not abre_la_ventana(respuesta)
        for mensaje in (
            "El nombre es obligatorio.",
            "El apellido es obligatorio.",
            "El DNI es obligatorio.",
            "El teléfono es obligatorio.",
            "La dirección es obligatoria.",
            "El correo es obligatorio.",
            "La contraseña es obligatoria.",
            REPETIR,
        ):
            assert mensaje in texto(respuesta), mensaje
        assert Usuario.objects.count() == 1

    def test_datos_invalidos(self, client, gerente):
        """[CP-1166]"""
        respuesta = registrar(
            client,
            datos(
                nombre_usuario="Juan2",
                dni_usuario="301234",
                telefono_usuario="387-412-3456",
                correo_usuario="juan.gama.com",
            ),
        )

        assert not abre_la_ventana(respuesta)
        contenido = texto(respuesta)
        for mensaje in (
            "El nombre solo puede tener letras y espacios.",
            "El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios.",
            "El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.",
            "El correo debe tener el formato nombre@dominio.extensión.",
        ):
            assert mensaje in contenido, mensaje
        assert "Juan2" in contenido
        assert "Av. Belgrano 1250, Salta" in contenido
        assert CONTRASENA not in contenido
        assert Usuario.objects.count() == 1

    def test_la_contrasena_y_su_confirmacion(self, client, gerente):
        """[CP-1167]"""
        insegura = registrar(client, datos(contrasena_usuario="abc", confirmacion_contrasena="abc"))
        assert not abre_la_ventana(insegura)
        for mensaje in (
            "La contraseña debe tener al menos 8 caracteres.",
            "La contraseña debe tener al menos una letra mayúscula.",
            "La contraseña debe tener al menos un número.",
            "La contraseña debe tener al menos un carácter especial.",
        ):
            assert mensaje in texto(insegura), mensaje

        distinta = registrar(client, datos(confirmacion_contrasena="Ferre#2027"))
        assert not abre_la_ventana(distinta)
        assert NO_COINCIDEN in texto(distinta)

        vacia = registrar(client, datos(confirmacion_contrasena=""))
        assert not abre_la_ventana(vacia)
        assert REPETIR in texto(vacia)

        mayuscula = registrar(client, datos(confirmacion_contrasena="ferre#2026"))
        assert not abre_la_ventana(mayuscula)
        assert NO_COINCIDEN in texto(mayuscula)

        assert Usuario.objects.count() == 1

    def test_dni_y_correo_repetidos(self, client, gerente):
        """[CP-1168]"""
        crear_usuario(
            nombre_usuario="María",
            apellido_usuario="López",
            dni_usuario="31555666",
            correo_usuario="maria@gama.com",
            estado="Pendiente",
        )

        repetidos = registrar(
            client, datos(dni_usuario="31555666", correo_usuario="maria@gama.com")
        )
        assert not abre_la_ventana(repetidos)
        assert "Ya existe una cuenta con ese DNI." in texto(repetidos)
        assert "Ya existe una cuenta con ese correo." in texto(repetidos)

        assert abre_la_ventana(registrar(client, datos(correo_usuario="Maria@Gama.com")))


@pytest.mark.django_db
class TestAceptarRegistraLaCuenta:
    def test_aceptar_guarda_el_registro_y_envia_el_correo(
        self, client, gerente, anuncios, mailoutbox, settings, django_capture_on_commit_callbacks
    ):
        """[CP-1169]"""
        ventana = registrar(client, DATOS)

        with django_capture_on_commit_callbacks(execute=True):
            respuesta = aceptar(client, copia(ventana))

        registro = Registro.objects.get()
        assert (registro.dni_registro, registro.correo_registro, registro.estado) == (
            "30123456",
            "juan@gama.com",
            "Sin confirmar",
        )
        assert not registrado()
        assert len(mailoutbox) == 1
        correo = mailoutbox[0]
        assert correo.to == ["juan@gama.com"]
        assert correo.subject == ASUNTO_CONFIRMACION
        enlace = settings.URL_DEL_SISTEMA + reverse(URL_CONFIRMAR_CORREO, args=[registro.codigo()])
        assert correo.body == CUERPO_CONFIRMACION.format(enlace=enlace)
        assert CONTRASENA not in correo.body
        assert anuncios == []

        destino = respuesta.headers.get("HX-Redirect")
        assert destino is not None and destino.startswith(reverse(URL_LOGIN))
        assert ENVIADO in texto(client.get(destino))

    def test_aceptar_vuelve_a_controlar_los_datos(
        self, client, gerente, anuncios, mailoutbox, django_capture_on_commit_callbacks
    ):
        """[CP-1170]"""
        enviada = copia(registrar(client, DATOS))
        crear_usuario(dni_usuario="30123456", correo_usuario="otra@gama.com")

        # La confirmación de la contraseña es la de la pantalla (D-677).
        casos = [
            (enviada, CONTRASENA, "Ya existe una cuenta con ese DNI."),
            (
                {**enviada, "dni_usuario": "30999888", "telefono_usuario": "123"},
                CONTRASENA,
                "El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.",
            ),
            ({**enviada, "dni_usuario": "30999888"}, "Ferre#2027", NO_COINCIDEN),
        ]
        for valores, confirmacion, mensaje in casos:
            with django_capture_on_commit_callbacks(execute=True):
                respuesta = aceptar(client, valores, confirmacion=confirmacion)
            assert mensaje in texto(respuesta), mensaje
            assert "HX-Redirect" not in respuesta.headers

        assert not registrado()
        assert not Registro.objects.exists()
        assert anuncios == []
        assert mailoutbox == []

    def test_la_contrasena_no_vuelve_en_la_confirmacion(
        self, client, gerente, anuncios, mailoutbox, django_capture_on_commit_callbacks
    ):
        """[CP-1278]"""
        pantalla = texto(client.get(reverse(URL_REGISTRO)))
        ventana = registrar(client, DATOS)

        assert abre_la_ventana(ventana)
        assert CONTRASENA not in texto(ventana)
        # La copia oculta, sin el campo de seguridad que Django agrega a todo formulario.
        assert set(copia(ventana)) - {"csrfmiddlewaretoken"} == {
            "nombre_usuario",
            "apellido_usuario",
            "dni_usuario",
            "telefono_usuario",
            "direccion_usuario",
            "correo_usuario",
        }
        formulario = re.search(r"<form\b[^>]*>", texto(ventana)).group(0)
        assert reverse(URL_APLICAR) in formulario
        incluidos = re.search(r'hx-include="([^"]*)"', formulario).group(1)
        assert {campo.strip() for campo in incluidos.split(",")} == {
            "#id_contrasena_usuario",
            "#id_confirmacion_contrasena",
        }
        assert 'id="id_contrasena_usuario"' in pantalla
        assert 'id="id_confirmacion_contrasena"' in pantalla

        with django_capture_on_commit_callbacks(execute=True):
            respuesta = aceptar(client, copia(ventana), contrasena="", confirmacion="")

        assert "La contraseña es obligatoria." in texto(respuesta)
        assert REPETIR in texto(respuesta)
        assert "HX-Redirect" not in respuesta.headers
        assert not registrado()
        assert not Registro.objects.exists()
        assert anuncios == []
        assert mailoutbox == []

    def test_el_correo_al_gerente_no_se_puede_enviar(
        self, client, gerente, anuncios, settings, mailoutbox, django_capture_on_commit_callbacks
    ):
        """[CP-1171]"""
        registrarse(client)
        enlace = enlace_del_correo(mailoutbox[0])
        settings.EMAIL_BACKEND = f"{__name__}.EnvioQueFalla"

        with django_capture_on_commit_callbacks(execute=True):
            respuesta = client.get(enlace)

        assert Usuario.objects.get(correo_usuario="juan@gama.com").estado == "Pendiente"
        assert CONFIRMADO in texto(respuesta)
        assert avisos(anuncios, SOLICITUD) == [
            ("Juan Pérez (juan@gama.com) solicitó registrarse.", True, True)
        ]

    def test_el_correo_sale_despues_de_confirmar(
        self, client, gerente, mailoutbox, django_capture_on_commit_callbacks
    ):
        """[CP-1172]"""
        registrarse(client)

        with django_capture_on_commit_callbacks(execute=False) as despues:
            respuesta = client.get(enlace_del_correo(mailoutbox[0]))

        assert registrado()
        assert CONFIRMADO in texto(respuesta)
        assert [correo.subject for correo in mailoutbox] == [ASUNTO_CONFIRMACION]

        for paso in despues:
            paso()
        assert [correo.subject for correo in mailoutbox] == [ASUNTO_CONFIRMACION, ASUNTO]


@pytest.mark.django_db
class TestCancelarYSesion:
    def test_cancelar(self, client, gerente):
        """[CP-1173]"""
        pantalla = texto(client.get(reverse(URL_REGISTRO)))
        login = re.escape(reverse(URL_LOGIN))
        assert re.search(rf'<a\b[^>]*href="{login}"[^>]*>(?:(?!</a>).)*Cancelar', pantalla, re.S)

        ventana = texto(registrar(client, DATOS))
        assert re.search(r'<button\b[^>]*type="button"[^>]*>\s*Cancelar', ventana)

        assert not registrado()

    def test_con_la_sesion_iniciada(self, client, gerente, anuncios):
        """[CP-1174]"""
        client.force_login(
            crear_usuario(
                roles=Rol.objects.filter(pk=2),
                nombre_usuario="Martín",
                apellido_usuario="Gómez",
            )
        )

        assert va_a(client.get(reverse(URL_REGISTRO)), URL_INVENTARIO)
        assert va_a(client.post(reverse(URL_CONFIRMAR), DATOS), URL_INVENTARIO)
        assert va_a(client.post(reverse(URL_APLICAR), DATOS), URL_INVENTARIO)

        assert not registrado()
        assert anuncios == []

    def test_la_cuenta_espera_la_confirmacion_y_la_aprobacion(
        self, client, gerente, mailoutbox, django_capture_on_commit_callbacks
    ):
        """[CP-1175]"""

        def iniciar_sesion():
            return client.post(
                reverse(URL_LOGIN), {"correo": "juan@gama.com", "contrasena": CONTRASENA}
            )

        registrarse(client)
        assert "Las credenciales son inválidas." in texto(iniciar_sesion())

        with django_capture_on_commit_callbacks(execute=True):
            client.get(enlace_del_correo(mailoutbox[0]))

        assert "Su registro todavía no fue aprobado por el gerente." in texto(iniciar_sesion())
        assert "_auth_user_id" not in client.session


@pytest.mark.django_db
class TestConfirmacionDelCorreo:
    def test_el_correo_de_confirmacion_no_se_puede_enviar(
        self, client, gerente, anuncios, settings
    ):
        """[CP-1286]"""
        settings.EMAIL_BACKEND = f"{__name__}.EnvioQueFalla"

        respuesta = registrarse(client)

        assert NO_ENVIO in texto(respuesta)
        assert "HX-Redirect" not in respuesta.headers
        assert 'value="30123456"' in texto(respuesta)
        assert f'value="{CONTRASENA}"' not in texto(respuesta)
        assert not Registro.objects.exists()
        assert not registrado()
        assert anuncios == []

    def test_un_registro_sin_confirmar_bloquea_el_dni_y_el_correo(
        self, client, gerente, mailoutbox
    ):
        """[CP-1287]"""
        with freeze_time(A_LAS_10):
            registrarse(client)

        with freeze_time(A_LAS_10 + timedelta(minutes=30)):
            mismo_dni = registrar(
                client, datos(nombre_usuario="Ana", correo_usuario="otro@gama.com")
            )
            mismo_correo = registrar(client, datos(nombre_usuario="Ana", dni_usuario="31000111"))

        assert not abre_la_ventana(mismo_dni)
        assert mismo_dni.context["form"].errors["dni_usuario"] == [PENDIENTE_DNI]
        assert not abre_la_ventana(mismo_correo)
        assert mismo_correo.context["form"].errors["correo_usuario"] == [PENDIENTE_CORREO]

        with freeze_time(A_LAS_10 + timedelta(minutes=61)):
            assert abre_la_ventana(registrar(client, DATOS))

    def test_abrir_el_enlace_confirma_el_registro_y_avisa_al_gerente(
        self, client, gerente, anuncios, mailoutbox, django_capture_on_commit_callbacks
    ):
        """[CP-1288]"""
        registrarse(client)

        with django_capture_on_commit_callbacks(execute=True):
            respuesta = client.get(enlace_del_correo(mailoutbox[0]))

        cuenta = Usuario.objects.get(correo_usuario="juan@gama.com")
        assert cuenta.estado == "Pendiente"
        assert list(cuenta.roles.all()) == [Rol.objects.get(pk=2)]
        assert (
            cuenta.nombre_usuario,
            cuenta.apellido_usuario,
            cuenta.dni_usuario,
            cuenta.telefono_usuario,
            cuenta.direccion_usuario,
        ) == ("Juan", "Pérez", "30123456", "3874123456", "Av. Belgrano 1250, Salta")
        assert cuenta.check_password(CONTRASENA)
        assert Registro.objects.get().estado == "Confirmado"

        assert avisos(anuncios, SOLICITUD) == [
            ("Juan Pérez (juan@gama.com) solicitó registrarse.", True, True)
        ]
        assert len(mailoutbox) == 2
        correo = mailoutbox[1]
        assert correo.to == ["ricardo@gama.com"]
        assert correo.subject == ASUNTO
        assert correo.body == CUERPO

        assert respuesta.status_code == 200
        contenido = texto(respuesta)
        assert CONFIRMADO in contenido
        assert DESPUES in contenido
        assert "<aside" not in contenido
        assert "<button" not in contenido

    def test_los_enlaces_que_no_valen(
        self, client, gerente, anuncios, mailoutbox, django_capture_on_commit_callbacks
    ):
        """[CP-1289]"""
        with freeze_time(A_LAS_10):
            registrarse(client)
        enlace = enlace_del_correo(mailoutbox[0])
        codigo = enlace.rstrip("/").rsplit("/", 1)[1]
        alterado = enlace.replace(codigo, ("B" if codigo[0] == "A" else "A") + codigo[1:])

        respuestas = []
        with freeze_time(A_LAS_10 + timedelta(minutes=30)):
            respuestas.append(client.get(alterado))
        with freeze_time(A_LAS_10 + timedelta(minutes=61)):
            respuestas.append(client.get(enlace))

        datos_maria = datos(
            nombre_usuario="María",
            apellido_usuario="López",
            dni_usuario="35987654",
            correo_usuario="maria@gama.com",
        )
        aceptar(client, copia(registrar(client, datos_maria)))
        enlace_maria = enlace_del_correo(mailoutbox[-1])
        with django_capture_on_commit_callbacks(execute=True):
            primera = client.get(enlace_maria)
            respuestas.append(client.get(enlace_maria))

        assert CONFIRMADO in texto(primera)
        for respuesta in respuestas:
            assert respuesta.status_code == 200
            assert ENLACE_INVALIDO in texto(respuesta)
            assert CONFIRMADO not in texto(respuesta)
            assert DESPUES not in texto(respuesta)
            assert "<button" not in texto(respuesta)
        assert not registrado()
        assert Usuario.objects.filter(correo_usuario="maria@gama.com").count() == 1
        assert [detalle for detalle, *_ in avisos(anuncios, SOLICITUD)] == [
            "María López (maria@gama.com) solicitó registrarse."
        ]
        assert [correo.to for correo in mailoutbox].count(["ricardo@gama.com"]) == 1

    def test_el_enlace_con_una_sesion_iniciada(
        self, client, gerente, mailoutbox, django_capture_on_commit_callbacks
    ):
        """[CP-1290]"""
        registrarse(client)
        client.force_login(gerente)

        with django_capture_on_commit_callbacks(execute=True):
            respuesta = client.get(enlace_del_correo(mailoutbox[0]))

        assert Usuario.objects.get(correo_usuario="juan@gama.com").estado == "Pendiente"
        assert CONFIRMADO in texto(respuesta)
        assert DESPUES in texto(respuesta)
        assert int(client.session["_auth_user_id"]) == gerente.pk


# ############################################################################
# 19. CAJA BLANCA DE LAS OPERACIONES — D-924
# ############################################################################


class TestCajaBlancaRegistro:
    def test_al_guardar_otra_persona_registro_el_mismo_dni(
        self, client, gerente, anuncios, mailoutbox, django_capture_on_commit_callbacks
    ):
        """[CP-1652]"""
        ventana = registrar(client, DATOS)
        assert abre_la_ventana(ventana)
        original = RegistroForm.is_valid
        controles = []

        def con_otro_registro_despues(form):
            """
            Otra persona registra el mismo DNI justo después del primer control
            del formulario, antes del guardado, en su propia transacción.
            """
            valido = original(form)
            if not controles:
                controles.append(valido)
                Registro.registrar(
                    "Ana",
                    "Gómez",
                    "30123456",
                    "ana.gomez@gmail.com",
                    "3875000111",
                    "Mitre 45",
                    CONTRASENA,
                )
            return valido

        with patch.object(
            RegistroForm, "is_valid", autospec=True, side_effect=con_otro_registro_despues
        ):
            with django_capture_on_commit_callbacks(execute=True):
                respuesta = aceptar(client, copia(ventana))

        assert "HX-Redirect" not in respuesta.headers
        assert PENDIENTE_DNI in texto(respuesta)
        assert list(Registro.objects.values_list("correo_registro", flat=True)) == [
            "ana.gomez@gmail.com"
        ]
        assert not registrado()
        assert mailoutbox == []
        assert anuncios == []
