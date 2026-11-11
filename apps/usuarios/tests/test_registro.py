"""
Pruebas del registro de una cuenta (paso 4 del módulo de usuarios) — Gestión
Gama.

Pruebas de integración: usan la pantalla del registro con el cliente de pruebas
de Django, como lo haría el navegador (la ventana de la confirmación y Aceptar,
como los pide HTMX), y verifican lo que recibe el solicitante, la cuenta
registrada, la notificación y el correo al gerente.

Fuentes: CU-47, RF-18, RF-19, CO-59, CO-60, el DSS de CU-47 y las decisiones
del autor D-594 a D-602 (docs/Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md),
con D-562 a D-566, D-571, D-585 y D-586.

Del código existente se toman solo el nombre de la URL del inicio de sesión y
de la pantalla del inventario, la señal de los anuncios y el ayudante de los
usuarios (D-579). Los nombres nuevos son los aprobados: las direcciones
usuarios:registro, usuarios:confirmar_registro y usuarios:aplicar_registro, y
los campos de RegistroForm.
"""

import html
import re
from smtplib import SMTPException

import pytest
from django.core.mail.backends.locmem import EmailBackend
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.roles.models import Rol
from apps.usuarios.models import Usuario

from .ayudantes import crear_usuario

URL_REGISTRO = "usuarios:registro"
URL_CONFIRMAR = "usuarios:confirmar_registro"  # Registrar: controla y abre la ventana
URL_APLICAR = "usuarios:aplicar_registro"  # Aceptar: registra
URL_LOGIN = "usuarios:login"
URL_INVENTARIO = "inventario:inventario"

PREGUNTA = "¿Está seguro de que quiere registrarse con estos datos?"
REGISTRADO = (
    "Su registro quedó pendiente de confirmación. Le avisaremos por correo cuando el "
    "gerente lo apruebe."
)
REPETIR = "Debe repetir la contraseña."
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


def aceptar(client, valores):
    """Presiona Aceptar en la ventana, que envía esos valores."""
    return client.post(reverse(URL_APLICAR), valores, HTTP_HX_REQUEST="true")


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
    def test_aceptar_registra_la_cuenta_y_avisa_al_gerente(
        self, client, gerente, anuncios, mailoutbox, django_capture_on_commit_callbacks
    ):
        """[CP-1169]"""
        ventana = registrar(client, DATOS)

        with django_capture_on_commit_callbacks(execute=True):
            respuesta = aceptar(client, copia(ventana))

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

        assert avisos(anuncios, SOLICITUD) == [
            ("Juan Pérez (juan@gama.com) solicitó registrarse.", True, True)
        ]
        assert len(mailoutbox) == 1
        correo = mailoutbox[0]
        assert correo.to == ["ricardo@gama.com"]
        assert correo.subject == ASUNTO
        assert correo.body == CUERPO

        destino = respuesta.headers.get("HX-Redirect")
        assert destino is not None and destino.startswith(reverse(URL_LOGIN))
        assert REGISTRADO in texto(client.get(destino))

    def test_aceptar_vuelve_a_controlar_los_datos(
        self, client, gerente, anuncios, mailoutbox, django_capture_on_commit_callbacks
    ):
        """[CP-1170]"""
        enviada = copia(registrar(client, DATOS))
        crear_usuario(dni_usuario="30123456", correo_usuario="otra@gama.com")

        casos = [
            (enviada, "Ya existe una cuenta con ese DNI."),
            (
                {**enviada, "dni_usuario": "30999888", "telefono_usuario": "123"},
                "El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.",
            ),
            (
                {**enviada, "dni_usuario": "30999888", "confirmacion_contrasena": "Ferre#2027"},
                NO_COINCIDEN,
            ),
        ]
        for valores, mensaje in casos:
            with django_capture_on_commit_callbacks(execute=True):
                respuesta = aceptar(client, valores)
            assert mensaje in texto(respuesta), mensaje
            assert "HX-Redirect" not in respuesta.headers

        assert not registrado()
        assert anuncios == []
        assert mailoutbox == []

    def test_el_correo_al_gerente_no_se_puede_enviar(
        self, client, gerente, anuncios, settings, django_capture_on_commit_callbacks
    ):
        """[CP-1171]"""
        settings.EMAIL_BACKEND = f"{__name__}.EnvioQueFalla"
        ventana = registrar(client, DATOS)

        with django_capture_on_commit_callbacks(execute=True):
            respuesta = aceptar(client, copia(ventana))

        assert Usuario.objects.get(correo_usuario="juan@gama.com").estado == "Pendiente"
        destino = respuesta.headers.get("HX-Redirect")
        assert destino is not None and destino.startswith(reverse(URL_LOGIN))
        assert REGISTRADO in texto(client.get(destino))
        assert avisos(anuncios, SOLICITUD) == [
            ("Juan Pérez (juan@gama.com) solicitó registrarse.", True, True)
        ]

    def test_el_correo_sale_despues_de_registrar(
        self, client, gerente, mailoutbox, django_capture_on_commit_callbacks
    ):
        """[CP-1172]"""
        ventana = registrar(client, DATOS)

        with django_capture_on_commit_callbacks(execute=False) as despues:
            respuesta = aceptar(client, copia(ventana))

        assert registrado()
        assert respuesta.headers.get("HX-Redirect", "").startswith(reverse(URL_LOGIN))
        assert mailoutbox == []

        for paso in despues:
            paso()
        assert [correo.subject for correo in mailoutbox] == [ASUNTO]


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

    def test_la_cuenta_registrada_espera_la_aprobacion(
        self, client, gerente, django_capture_on_commit_callbacks
    ):
        """[CP-1175]"""
        with django_capture_on_commit_callbacks(execute=True):
            aceptar(client, copia(registrar(client, DATOS)))
        assert registrado()

        respuesta = client.post(
            reverse(URL_LOGIN), {"correo": "juan@gama.com", "contrasena": CONTRASENA}
        )

        assert "Su registro todavía no fue aprobado por el gerente." in texto(respuesta)
        assert "_auth_user_id" not in client.session
