"""
Pruebas de las ventanas de alta, modificación y baja de clientes, con los
correos al cliente (CU-109, CU-110, CU-111) — Gestión Gama.

Pruebas de integración: cada una usa las ventanas con el cliente de pruebas de
Django, como lo haría el navegador (pedidos de HTMX), y verifica lo que recibe
el usuario, lo que queda en la base, los correos enviados y lo que se anuncia.

Fuentes: CU-109, CU-110, CU-111, CO-122 a CO-127, los DSS y DSD de CO-123 a
CO-127, RF-20, RF-21, RNF-10, las imágenes de la lista y de la ventana del alta
aportadas por el autor y las decisiones del autor D-441 a D-453. El DNI y el
teléfono demasiado largos en el alta, con D-678.

Del código existente no se toma nada: los nombres de las direcciones, de los
datos enviados y del formulario que la ventana entrega a la plantilla son los
de D-450 y D-451.

Fronteras simuladas (D-453):
  - permisos: la respuesta provisoria (se quita el permiso de la operación);
  - correos: Django los guarda en memoria; la falla del envío se simula con un
    envío que falla;
  - base de datos: para simular una falla inesperada, el guardado lanza
    DatabaseError.
"""

import html
import re
from contextlib import contextmanager
from datetime import datetime
from decimal import Decimal
from smtplib import SMTPException
from unittest.mock import patch

import pytest
from django.core import mail
from django.core.mail.backends.base import BaseEmailBackend
from django.db import DatabaseError
from django.urls import reverse
from django.utils import timezone

from apps.clientes.models import Cliente
from apps.comun.operaciones import operacion_realizada
from apps.ventas.models import Reserva
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol

URL_CLIENTES = "clientes:clientes"
URL_AGREGAR = "clientes:agregar_cliente"
URL_CONFIRMAR_ALTA = "clientes:confirmar_agregar_cliente"  # "Aceptar": pide la confirmación
URL_VOLVER_ALTA = "clientes:volver_agregar_cliente"  # "Cancelar" en la confirmación
URL_APLICAR_ALTA = "clientes:aplicar_agregar_cliente"  # "Confirmar": registra
URL_EDITAR = "clientes:editar_cliente"
URL_CONFIRMAR_EDICION = "clientes:confirmar_editar_cliente"
URL_VOLVER_EDICION = "clientes:volver_editar_cliente"
URL_APLICAR_EDICION = "clientes:aplicar_editar_cliente"
URL_BAJA = "clientes:baja_cliente"  # pide la confirmación
URL_APLICAR_BAJA = "clientes:aplicar_baja_cliente"  # "Confirmar": da de baja
URL_REACTIVAR = "clientes:reactivar_cliente"  # el botón Reactivar: la confirmación
URL_APLICAR_REACTIVAR = "clientes:aplicar_reactivar_cliente"  # "Aceptar": reactiva

DATOS_VALIDOS = {
    "nombre_cliente": "Carlos",
    "apellido_cliente": "Benítez",
    "dni_cliente": "28456789",
    "correo_cliente": "carlos.benitez@correo.com",
    "telefono_cliente": "3758421100",
}
CONFIRMA_ALTA = "¿está seguro de que quiere dar de alta al cliente carlos benítez (28.456.789)?"
CONFIRMA_MODIFICACION = (
    "¿está seguro de que quiere modificar al cliente carlos benítez (28.456.789)?"
)
CONFIRMA_BAJA = "¿está seguro de que quiere dar de baja al cliente carlos benítez (28.456.789)?"
AVISO_BAJA = (
    "el cliente dejará de recibir las notificaciones de promociones y de poder reservar productos."
)
CUERPO_ALTA = (
    "Hola Carlos, estás oficialmente registrado como cliente de Gama Ferretería.\n"
    "Recibirás mediante este medio los avisos de nuestras promociones cuando se encuentren "
    "disponibles, teniendo la posibilidad de reservar productos de dichas promociones de forma "
    "remota.\n\n"
    "Si en algún momento no querés seguir recibiendo notificaciones, comunicate con nosotros.\n\n"
    "-Gama"
)
CUERPO_BAJA = (
    "Hola Carlos:\n"
    "Te informamos que ya no estás registrado como cliente de Gama, así que no recibirás más "
    "avisos de nuevas promociones.\n"
    "Muchas gracias por elegirnos.\n\n"
    "-Gama"
)
CONFIRMA_REACTIVACION = (
    "¿está seguro de que quiere reactivar al cliente carlos benítez (28.456.789)?"
)
AVISO_REACTIVACION = (
    "el cliente volverá a recibir las notificaciones de promociones y a poder reservar productos."
)
CUERPO_REACTIVACION = (
    "Hola Carlos:\n"
    "Te informamos que volviste a estar registrado como cliente de Gama, así que vas a recibir "
    "de nuevo los avisos de nuevas promociones.\n\n"
    "-Gama"
)


# ---------------------------------------------------------------------------- ayudas


def pedir(cliente, nombre, *args):
    """Pide una ventana desde la pantalla (pedido de HTMX)."""
    return cliente.get(reverse(nombre, args=args), HTTP_HX_REQUEST="true")


def enviar(cliente, nombre, datos, *args):
    """Envía un botón de una ventana (pedido de HTMX, sin recargar)."""
    return cliente.post(reverse(nombre, args=args), datos, HTTP_HX_REQUEST="true")


def pagina(respuesta):
    """El HTML que recibe el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def texto(respuesta):
    """El texto visible (sin etiquetas), en minúsculas y con los espacios unificados."""
    sin_etiquetas = re.sub(r"<[^>]+>", " ", pagina(respuesta))
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def errores(respuesta):
    """Errores del formulario que muestra la ventana, por campo."""
    return respuesta.context["form"].errors


def ocultos(respuesta):
    """Los datos que la confirmación reenvía ocultos hasta "Confirmar" (sin el token)."""
    encontrados = {}
    for nombre, valor in re.findall(
        r'<input type="hidden" name="([^"]+)" value="([^"]*)">', respuesta.content.decode()
    ):
        if nombre != "csrfmiddlewaretoken":
            encontrados.setdefault(nombre, []).append(html.unescape(valor))
    return encontrados


def recarga(respuesta):
    """La respuesta pide recargar la pantalla de clientes."""
    return respuesta.headers.get("HX-Refresh") == "true"


def lista(cliente):
    """El texto de la pantalla de clientes al recargarse."""
    return texto(cliente.get(reverse(URL_CLIENTES)))


def datos_modificacion(cliente, **cambios):
    """Los datos modificables del cliente, como los envía el navegador."""
    datos = {
        "nombre_cliente": cliente.nombre_cliente,
        "apellido_cliente": cliente.apellido_cliente,
        "correo_cliente": cliente.correo_cliente,
        "telefono_cliente": cliente.telefono_cliente,
    }
    datos.update(cambios)
    return datos


def reservar(cliente, numero, estado):
    """
    Guarda directamente en la base la reserva RVA-<numero> del cliente; si no
    está pendiente, finalizada una hora después (D-1054).
    """
    return Reserva.objects.create(
        cod_reserva=f"RVA-{numero:08d}",
        cliente=cliente,
        fecha_hora_reservado=timezone.make_aware(datetime(2026, 10, 26, 9)),
        fecha_hora_finalizacion=(
            None if estado == "Pendiente" else timezone.make_aware(datetime(2026, 10, 26, 10))
        ),
        subtotal=Decimal("1000.00"),
        descuento_total=Decimal("200.00"),
        precio_total=Decimal("800.00"),
        estado=estado,
    )


def sin_cambios(cliente):
    """Los datos guardados del cliente."""
    cliente.refresh_from_db()
    return (
        cliente.nombre_cliente,
        cliente.apellido_cliente,
        cliente.dni_cliente,
        cliente.correo_cliente,
        cliente.telefono_cliente,
        cliente.baja,
    )


class EnvioQueFalla(BaseEmailBackend):
    """Un envío de correos que siempre falla, como un servidor que no responde."""

    def send_messages(self, email_messages):
        raise SMTPException("el servidor de correo no responde")


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene los permisos de los clientes (D-448)."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    """Cliente de pruebas con una sesión iniciada por un empleado."""
    client.force_login(usuario)
    return client


@pytest.fixture
def anuncios():
    """Oyente de prueba en el anuncio de operaciones."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def benitez(db):
    """El cliente activo Benítez, Carlos (DNI 28456789)."""
    return Cliente.crear("Carlos", "Benítez", "28456789", "carlos.benitez@correo.com", "3758421100")


@pytest.fixture
def romero(db):
    """El cliente Romero, Diego (DNI 40112334), dado de baja."""
    romero = Cliente.crear("Diego", "Romero", "40112334", "diego.romero@correo.com", "3758498877")
    return romero.dar_baja()


@pytest.fixture
def envio_que_falla(settings):
    """El envío de correos falla."""
    settings.EMAIL_BACKEND = f"{__name__}.EnvioQueFalla"


@contextmanager
def sin_permiso(usuario, permiso):
    """
    Mientras dura el bloque, el empleado tiene un rol con los demás permisos del
    Empleado, pero no este (D-578).
    """
    roles = list(usuario.roles.all())
    rol = rol_sin_permiso(permiso)
    usuario.roles.set([rol])
    yield
    usuario.roles.set(roles)
    rol.delete()


# ############################################################################
# 5. ACCESO A LAS OPERACIONES DE LOS CLIENTES — D-448, D-451, D-452
# ############################################################################


class TestAccesoOperacionesClientes:
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, benitez):
        """[CP-863]"""
        pedidos = [
            ("get", URL_AGREGAR, ()),
            ("post", URL_CONFIRMAR_ALTA, ()),
            ("post", URL_VOLVER_ALTA, ()),
            ("post", URL_APLICAR_ALTA, ()),
            ("get", URL_EDITAR, (benitez.pk,)),
            ("post", URL_CONFIRMAR_EDICION, (benitez.pk,)),
            ("post", URL_VOLVER_EDICION, (benitez.pk,)),
            ("post", URL_APLICAR_EDICION, (benitez.pk,)),
            ("get", URL_BAJA, (benitez.pk,)),
            ("post", URL_APLICAR_BAJA, (benitez.pk,)),
        ]
        antes = sin_cambios(benitez)

        for metodo, nombre, args in pedidos:
            respuesta = getattr(client, metodo)(reverse(nombre, args=args), DATOS_VALIDOS)
            assert respuesta.status_code == 302, nombre
            assert respuesta.url.startswith(reverse("usuarios:login")), nombre

        assert sin_cambios(benitez) == antes
        assert Cliente.objects.count() == 1

    @pytest.mark.parametrize(
        "permiso_quitado",
        [None, "clientes.alta_cliente", "clientes.modificar_cliente", "clientes.baja_cliente"],
    )
    def test_botones_segun_los_permisos_y_el_estado(
        self, cliente, usuario, benitez, romero, permiso_quitado
    ):
        """[CP-864]"""
        botones = {
            "clientes.alta_cliente": reverse(URL_AGREGAR),
            "clientes.modificar_cliente": reverse(URL_EDITAR, args=[benitez.pk]),
            "clientes.baja_cliente": reverse(URL_BAJA, args=[benitez.pk]),
        }
        if permiso_quitado:
            with sin_permiso(usuario, permiso_quitado):
                contenido = pagina(cliente.get(reverse(URL_CLIENTES)))
        else:
            contenido = pagina(cliente.get(reverse(URL_CLIENTES)))

        for permiso, direccion in botones.items():
            assert (direccion in contenido) is (permiso != permiso_quitado), permiso
        # El cliente inactivo no tiene los botones de modificar ni de dar de baja.
        assert reverse(URL_EDITAR, args=[romero.pk]) not in contenido
        assert reverse(URL_BAJA, args=[romero.pk]) not in contenido

    def test_sin_el_permiso_se_informa_que_no_tiene_acceso(
        self, cliente, usuario, benitez, anuncios
    ):
        """[CP-865]"""
        antes = sin_cambios(benitez)
        modificados = datos_modificacion(benitez, nombre_cliente="Juan Carlos")
        nuevo = dict(DATOS_VALIDOS, dni_cliente="30123456")
        pedidos = {
            "clientes.alta_cliente": [
                lambda: pedir(cliente, URL_AGREGAR),
                lambda: enviar(cliente, URL_CONFIRMAR_ALTA, nuevo),
                lambda: enviar(cliente, URL_VOLVER_ALTA, nuevo),
                lambda: enviar(cliente, URL_APLICAR_ALTA, nuevo),
            ],
            "clientes.modificar_cliente": [
                lambda: pedir(cliente, URL_EDITAR, benitez.pk),
                lambda: enviar(cliente, URL_CONFIRMAR_EDICION, modificados, benitez.pk),
                lambda: enviar(cliente, URL_VOLVER_EDICION, modificados, benitez.pk),
                lambda: enviar(cliente, URL_APLICAR_EDICION, modificados, benitez.pk),
            ],
            "clientes.baja_cliente": [
                lambda: pedir(cliente, URL_BAJA, benitez.pk),
                lambda: enviar(cliente, URL_APLICAR_BAJA, {}, benitez.pk),
            ],
        }

        for permiso, lista_de_pedidos in pedidos.items():
            with sin_permiso(usuario, permiso):
                for hacer_pedido in lista_de_pedidos:
                    assert "no tiene acceso" in texto(hacer_pedido()), permiso

        assert sin_cambios(benitez) == antes
        assert Cliente.objects.count() == 1
        assert mail.outbox == []
        assert anuncios == []


# ############################################################################
# 6. ALTA DE CLIENTE — CU-109, CO-122, CO-123, D-441, D-444 a D-447, D-450
# ############################################################################


class TestAltaDeCliente:
    def test_el_formulario_del_alta(self, cliente):
        """[CP-866]"""
        respuesta = pedir(cliente, URL_AGREGAR)

        contenido = texto(respuesta)
        assert "agregar cliente" in contenido
        for etiqueta in ["nombres:", "apellido:", "dni:", "correo:", "teléfono:"]:
            assert etiqueta in contenido
        assert "aceptar" in contenido and "cancelar" in contenido
        form = respuesta.context["form"]
        assert list(form.fields) == list(DATOS_VALIDOS)
        assert all(not form[campo].value() for campo in form.fields)

    def test_aceptar_pide_la_confirmacion_sin_registrar(self, cliente, anuncios):
        """[CP-867]"""
        respuesta = enviar(cliente, URL_CONFIRMAR_ALTA, DATOS_VALIDOS)

        contenido = texto(respuesta)
        assert CONFIRMA_ALTA in contenido
        assert "aceptar" in contenido and "cancelar" in contenido
        assert not Cliente.objects.exists()
        assert mail.outbox == []
        assert anuncios == []

    def test_la_confirmacion_lleva_los_datos_validados(self, cliente):
        """[CP-867] paso 2"""
        datos = dict(DATOS_VALIDOS, nombre_cliente="  Carlos  ", dni_cliente=" 28456789 ")
        datos["baja"] = "1"  # un dato que el formulario no tiene

        respuesta = enviar(cliente, URL_CONFIRMAR_ALTA, datos)

        assert ocultos(respuesta) == {campo: [valor] for campo, valor in DATOS_VALIDOS.items()}

    def test_cancelar_de_la_confirmacion_valida_los_datos(self, cliente, anuncios):
        """[CP-869]"""
        valido = enviar(cliente, URL_VOLVER_ALTA, dict(DATOS_VALIDOS, nombre_cliente="  Carlos  "))
        alterado = enviar(cliente, URL_VOLVER_ALTA, dict(DATOS_VALIDOS, dni_cliente="123"))

        form = valido.context["form"]
        assert not form.errors
        assert form["nombre_cliente"].value() == "Carlos"
        assert form["dni_cliente"].value() == "28456789"
        assert "está seguro" not in texto(valido)
        assert set(errores(alterado)) == {"dni_cliente"}
        assert "está seguro" not in texto(alterado)
        assert not Cliente.objects.exists()
        assert mail.outbox == []
        assert anuncios == []

    def test_confirmar_registra_envia_el_correo_y_anuncia(self, cliente, usuario, anuncios):
        """[CP-870]"""
        respuesta = enviar(cliente, URL_APLICAR_ALTA, DATOS_VALIDOS)

        assert recarga(respuesta)
        registrado = Cliente.objects.get()
        assert sin_cambios(registrado) == tuple(DATOS_VALIDOS.values()) + (False,)
        assert len(mail.outbox) == 1
        correo = mail.outbox[0]
        assert correo.to == ["carlos.benitez@correo.com"]
        assert correo.subject == "Bienvenido a Gama Ferretería"
        assert correo.body.strip() == CUERPO_ALTA
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de cliente",
                "detalle": "Carlos Benítez",
                "exito": True,
                "error": None,
            }
        ]
        assert 'cliente "carlos benítez" registrado con éxito.' in lista(cliente)

    @pytest.mark.parametrize(
        "campo, valor, mensaje",
        [
            ("nombre_cliente", "", "El nombre es obligatorio."),
            ("apellido_cliente", "Benítez2", "El apellido solo puede tener letras y espacios."),
            (
                "dni_cliente",
                "30.123.456",
                "El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios.",
            ),
            (
                "correo_cliente",
                "carlos@localhost",
                "El correo debe tener el formato nombre@dominio.extensión.",
            ),
            (
                "telefono_cliente",
                "3758-421100",
                "El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.",
            ),
            (
                "dni_cliente",
                "40112334",
                'Ya existe un cliente con ese DNI: "Romero, Diego" (dado de baja).',
            ),
        ],
    )
    def test_un_dato_invalido_se_informa_en_su_campo(
        self, cliente, romero, anuncios, campo, valor, mensaje
    ):
        """[CP-871]"""
        respuesta = enviar(cliente, URL_CONFIRMAR_ALTA, dict(DATOS_VALIDOS, **{campo: valor}))

        assert errores(respuesta) == {campo: [mensaje]}
        assert "está seguro" not in texto(respuesta)
        assert list(Cliente.objects.values_list("dni_cliente", flat=True)) == ["40112334"]
        assert mail.outbox == []
        assert anuncios == []

    def test_al_confirmar_los_datos_ya_no_son_validos(self, cliente, anuncios):
        """[CP-872]"""
        enviar(cliente, URL_CONFIRMAR_ALTA, DATOS_VALIDOS)
        Cliente.crear("María", "López", "28456789", "maria.lopez@correo.com", "3815000111")

        respuesta = enviar(cliente, URL_APLICAR_ALTA, DATOS_VALIDOS)

        assert not recarga(respuesta)
        assert errores(respuesta) == {
            "dni_cliente": ['Ya existe un cliente con ese DNI: "López, María".']
        }
        assert list(Cliente.objects.values_list("apellido_cliente", flat=True)) == ["López"]
        assert mail.outbox == []
        assert anuncios == []

    def test_falla_del_correo_del_alta(self, cliente, usuario, anuncios, envio_que_falla):
        """[CP-873]"""
        respuesta = enviar(cliente, URL_APLICAR_ALTA, DATOS_VALIDOS)

        assert recarga(respuesta)
        assert Cliente.objects.filter(dni_cliente="28456789", baja=False).exists()
        assert [anuncio["operacion"] for anuncio in anuncios] == ["Alta de cliente"]
        assert anuncios[0]["exito"] is True
        contenido = lista(cliente)
        assert 'cliente "carlos benítez" registrado con éxito.' in contenido
        assert (
            "no se pudo enviar el correo al cliente: no fue notificado de su registro." in contenido
        )

    def test_falla_inesperada_al_registrar(self, cliente, usuario, anuncios):
        """[CP-874]"""
        with patch.object(Cliente, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = enviar(cliente, URL_APLICAR_ALTA, DATOS_VALIDOS)

        assert recarga(respuesta)
        assert not Cliente.objects.exists()
        assert mail.outbox == []
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de cliente",
                "detalle": "Carlos Benítez",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        assert "no se pudo registrar el cliente." in lista(cliente)


# ############################################################################
# 7. MODIFICACIÓN DE CLIENTE — CU-110, CO-124, CO-125, D-442, D-444, D-445,
#    D-447, D-449, D-450
# ############################################################################


class TestModificacionDeCliente:
    def test_el_formulario_con_los_datos_actuales(self, cliente, benitez):
        """[CP-875]"""
        respuesta = pedir(cliente, URL_EDITAR, benitez.pk)

        contenido = texto(respuesta)
        assert "modificar cliente" in contenido
        assert "dni:" not in contenido
        assert "aceptar" in contenido and "cancelar" in contenido
        form = respuesta.context["form"]
        assert {campo: form[campo].value() for campo in form.fields} == {
            "nombre_cliente": "Carlos",
            "apellido_cliente": "Benítez",
            "correo_cliente": "carlos.benitez@correo.com",
            "telefono_cliente": "3758421100",
        }

    def test_cliente_inexistente_o_dado_de_baja(self, cliente, romero, anuncios):
        """[CP-876]"""
        antes = sin_cambios(romero)
        for pk, mensaje in [
            (999999, "el cliente no existe."),
            (romero.pk, "el cliente ya está dado de baja."),
        ]:
            datos = {
                "nombre_cliente": "Diego",
                "apellido_cliente": "Romero",
                "correo_cliente": "diego.romero@correo.com",
                "telefono_cliente": "3758498877",
            }
            respuestas = [
                pedir(cliente, URL_EDITAR, pk),
                enviar(cliente, URL_CONFIRMAR_EDICION, datos, pk),
                enviar(cliente, URL_VOLVER_EDICION, datos, pk),
                enviar(cliente, URL_APLICAR_EDICION, datos, pk),
                pedir(cliente, URL_BAJA, pk),
                enviar(cliente, URL_APLICAR_BAJA, {}, pk),
            ]
            for respuesta in respuestas:
                assert mensaje in texto(respuesta)
                assert not recarga(respuesta)

        assert sin_cambios(romero) == antes
        assert mail.outbox == []
        assert anuncios == []

    def test_aceptar_pide_la_confirmacion(self, cliente, benitez, anuncios):
        """[CP-877]"""
        antes = sin_cambios(benitez)
        datos = datos_modificacion(
            benitez,
            nombre_cliente="  Juan Carlos  ",
            correo_cliente="jc.benitez@correo.com",
            dni_cliente="99999999",  # un dato que el formulario no tiene
        )

        respuesta = enviar(cliente, URL_CONFIRMAR_EDICION, datos, benitez.pk)

        assert CONFIRMA_MODIFICACION in texto(respuesta)
        assert ocultos(respuesta) == {
            "nombre_cliente": ["Juan Carlos"],
            "apellido_cliente": ["Benítez"],
            "correo_cliente": ["jc.benitez@correo.com"],
            "telefono_cliente": ["3758421100"],
        }
        assert sin_cambios(benitez) == antes
        assert anuncios == []

    def test_cancelar_de_la_confirmacion_valida_los_datos(self, cliente, benitez, anuncios):
        """[CP-878]"""
        antes = sin_cambios(benitez)

        valido = enviar(
            cliente,
            URL_VOLVER_EDICION,
            datos_modificacion(benitez, nombre_cliente="  Juan Carlos  "),
            benitez.pk,
        )
        alterado = enviar(
            cliente,
            URL_VOLVER_EDICION,
            datos_modificacion(benitez, telefono_cliente="abc"),
            benitez.pk,
        )

        form = valido.context["form"]
        assert not form.errors
        assert form["nombre_cliente"].value() == "Juan Carlos"
        assert "está seguro" not in texto(valido)
        assert set(errores(alterado)) == {"telefono_cliente"}
        assert "está seguro" not in texto(alterado)
        assert sin_cambios(benitez) == antes
        assert anuncios == []

    def test_confirmar_modifica_y_anuncia(self, cliente, usuario, benitez, anuncios):
        """[CP-879]"""
        datos = {
            "nombre_cliente": "Juan Carlos",
            "apellido_cliente": "Benítez Gil",
            "correo_cliente": "jc.benitez@correo.com",
            "telefono_cliente": "3758999888",
        }

        respuesta = enviar(cliente, URL_APLICAR_EDICION, datos, benitez.pk)

        assert recarga(respuesta)
        assert sin_cambios(benitez) == (
            "Juan Carlos",
            "Benítez Gil",
            "28456789",
            "jc.benitez@correo.com",
            "3758999888",
            False,
        )
        assert mail.outbox == []
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Modificación de cliente",
                "detalle": "Juan Carlos Benítez Gil",
                "exito": True,
                "error": None,
            }
        ]
        assert 'cliente "juan carlos benítez gil" modificado con éxito.' in lista(cliente)

    @pytest.mark.parametrize(
        "campo, valor, mensaje",
        [
            ("apellido_cliente", "", "El apellido es obligatorio."),
            ("nombre_cliente", "Carl0s", "El nombre solo puede tener letras y espacios."),
            (
                "correo_cliente",
                "carlos@[10.0.0.1]",
                "El correo debe tener el formato nombre@dominio.extensión.",
            ),
            (
                "telefono_cliente",
                "375842110",
                "El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.",
            ),
        ],
    )
    def test_un_dato_invalido_se_informa_en_su_campo(
        self, cliente, benitez, anuncios, campo, valor, mensaje
    ):
        """[CP-880]"""
        antes = sin_cambios(benitez)

        respuesta = enviar(
            cliente,
            URL_CONFIRMAR_EDICION,
            datos_modificacion(benitez, **{campo: valor}),
            benitez.pk,
        )

        assert errores(respuesta) == {campo: [mensaje]}
        assert "está seguro" not in texto(respuesta)
        assert sin_cambios(benitez) == antes
        assert anuncios == []

    def test_al_confirmar_el_cliente_ya_fue_dado_de_baja(self, cliente, benitez, anuncios):
        """[CP-881]"""
        datos = datos_modificacion(benitez, nombre_cliente="Juan Carlos")
        enviar(cliente, URL_CONFIRMAR_EDICION, datos, benitez.pk)
        Cliente.objects.get(pk=benitez.pk).dar_baja()

        respuesta = enviar(cliente, URL_APLICAR_EDICION, datos, benitez.pk)

        assert not recarga(respuesta)
        assert "el cliente ya está dado de baja." in texto(respuesta)
        assert sin_cambios(benitez)[0] == "Carlos"
        assert anuncios == []

    def test_falla_inesperada_al_modificar(self, cliente, usuario, benitez, anuncios):
        """[CP-882]"""
        antes = sin_cambios(benitez)
        datos = datos_modificacion(benitez, nombre_cliente="Juan Carlos")

        with patch.object(Cliente, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = enviar(cliente, URL_APLICAR_EDICION, datos, benitez.pk)

        assert recarga(respuesta)
        assert sin_cambios(benitez) == antes
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Modificación de cliente",
                "detalle": "Juan Carlos Benítez",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        assert "no se pudo modificar el cliente." in lista(cliente)


# ############################################################################
# 8. BAJA DE CLIENTE — CU-111, CO-126, CO-127, D-443 a D-447
# ############################################################################


class TestBajaDeCliente:
    def test_pedir_la_baja_muestra_la_confirmacion(self, cliente, benitez, anuncios):
        """[CP-883]"""
        respuesta = pedir(cliente, URL_BAJA, benitez.pk)

        contenido = texto(respuesta)
        assert CONFIRMA_BAJA in contenido
        assert AVISO_BAJA in contenido
        assert "aceptar" in contenido and "cancelar" in contenido
        assert reverse(URL_APLICAR_BAJA, args=[benitez.pk]) in pagina(respuesta)
        assert sin_cambios(benitez)[5] is False
        assert anuncios == []

    def test_un_cliente_con_reservas_pendientes_no_se_da_de_baja(self, cliente, benitez, anuncios):
        """[CP-884]"""
        reservar(benitez, 4, "Pendiente")
        reservar(benitez, 2, "Anulada")
        reservar(benitez, 1, "Pendiente")

        respuesta = pedir(cliente, URL_BAJA, benitez.pk)

        assert "el cliente tiene reservas pendientes: rva-00000001, rva-00000004." in texto(
            respuesta
        )
        assert reverse(URL_APLICAR_BAJA, args=[benitez.pk]) not in pagina(respuesta)
        assert sin_cambios(benitez)[5] is False
        assert mail.outbox == []
        assert anuncios == []

    def test_confirmar_da_de_baja_envia_el_correo_y_anuncia(
        self, cliente, usuario, benitez, anuncios
    ):
        """[CP-885]"""
        respuesta = enviar(cliente, URL_APLICAR_BAJA, {}, benitez.pk)

        assert recarga(respuesta)
        assert sin_cambios(benitez)[5] is True
        assert len(mail.outbox) == 1
        correo = mail.outbox[0]
        assert correo.to == ["carlos.benitez@correo.com"]
        assert correo.subject == "Baja de tu registro en Gama"
        assert correo.body.strip() == CUERPO_BAJA
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Baja de cliente",
                "detalle": "Carlos Benítez",
                "exito": True,
                "error": None,
            }
        ]
        recargada = cliente.get(reverse(URL_CLIENTES))
        assert 'cliente "carlos benítez" dado de baja con éxito.' in texto(recargada)
        assert "carlos benítez 28.456.789 carlos.benitez@correo.com 3758421100 inactivo" in (
            texto(recargada)
        )
        assert reverse(URL_EDITAR, args=[benitez.pk]) not in pagina(recargada)
        assert reverse(URL_BAJA, args=[benitez.pk]) not in pagina(recargada)

    def test_lo_que_impide_la_baja_se_informa_al_confirmarla(self, cliente, benitez, anuncios):
        """[CP-886]"""
        pedir(cliente, URL_BAJA, benitez.pk)
        reservar(benitez, 1, "Pendiente")

        respuesta = enviar(cliente, URL_APLICAR_BAJA, {}, benitez.pk)

        assert not recarga(respuesta)
        assert "el cliente tiene reservas pendientes: rva-00000001." in texto(respuesta)
        assert sin_cambios(benitez)[5] is False
        assert mail.outbox == []
        assert anuncios == []

    def test_falla_del_correo_de_la_baja(
        self, cliente, usuario, benitez, anuncios, envio_que_falla
    ):
        """[CP-887]"""
        respuesta = enviar(cliente, URL_APLICAR_BAJA, {}, benitez.pk)

        assert recarga(respuesta)
        assert sin_cambios(benitez)[5] is True
        assert [anuncio["operacion"] for anuncio in anuncios] == ["Baja de cliente"]
        assert anuncios[0]["exito"] is True
        contenido = lista(cliente)
        assert 'cliente "carlos benítez" dado de baja con éxito.' in contenido
        assert (
            "no se pudo enviar el correo al cliente: debe ser notificado por otro medio."
            in contenido
        )

    def test_falla_inesperada_al_dar_de_baja(self, cliente, usuario, benitez, anuncios):
        """[CP-888]"""
        with patch.object(Cliente, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = enviar(cliente, URL_APLICAR_BAJA, {}, benitez.pk)

        assert recarga(respuesta)
        assert sin_cambios(benitez)[5] is False
        assert mail.outbox == []
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Baja de cliente",
                "detalle": "Carlos Benítez",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        assert "no se pudo dar de baja el cliente." in lista(cliente)


# ############################################################################
# 9. DATOS ALTERADOS AL CONFIRMAR — D-441, D-442, D-450
# ############################################################################


class TestDatosAlteradosAlConfirmar:
    def test_confirmar_con_datos_alterados(self, cliente, benitez):
        """[CP-889]"""
        invalido = enviar(
            cliente,
            URL_APLICAR_ALTA,
            dict(DATOS_VALIDOS, dni_cliente="30123456", correo_cliente="x@localhost"),
        )
        con_dato_de_mas = enviar(
            cliente, URL_APLICAR_ALTA, dict(DATOS_VALIDOS, dni_cliente="30123457", baja="1")
        )
        modificacion = enviar(
            cliente,
            URL_APLICAR_EDICION,
            datos_modificacion(benitez, dni_cliente="99999999"),
            benitez.pk,
        )

        assert set(errores(invalido)) == {"correo_cliente"}
        assert not Cliente.objects.filter(dni_cliente="30123456").exists()
        assert recarga(con_dato_de_mas)
        assert Cliente.objects.get(dni_cliente="30123457").baja is False
        assert recarga(modificacion)
        assert sin_cambios(benitez)[2] == "28456789"
        telefono_invalido = enviar(
            cliente,
            URL_APLICAR_EDICION,
            datos_modificacion(benitez, telefono_cliente="abc"),
            benitez.pk,
        )
        assert not recarga(telefono_invalido)
        assert set(errores(telefono_invalido)) == {"telefono_cliente"}
        assert sin_cambios(benitez)[4] == "3758421100"
        assert len(mail.outbox) == 1


@pytest.mark.django_db
class TestDniYTelefonoDemasiadoLargos:
    @pytest.mark.parametrize(
        "cambios, esperados",
        [
            (
                {"dni_cliente": "1234567890123456"},
                {"dni_cliente": ["El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios."]},
            ),
            (
                {"telefono_cliente": "387412345678901234567"},
                {
                    "telefono_cliente": [
                        "El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones."
                    ]
                },
            ),
            (
                {"dni_cliente": "1234567890123456", "telefono_cliente": "387412345678901234567"},
                {
                    "dni_cliente": ["El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios."],
                    "telefono_cliente": [
                        "El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones."
                    ],
                },
            ),
        ],
        ids=["dni-de-16", "telefono-de-21", "los-dos"],
    )
    def test_el_alta_informa_solo_el_formato(self, cliente, anuncios, cambios, esperados):
        """[CP-1280]"""
        respuesta = enviar(cliente, URL_CONFIRMAR_ALTA, dict(DATOS_VALIDOS, **cambios))

        assert errores(respuesta) == esperados
        assert "como máximo" not in texto(respuesta)
        assert "está seguro" not in texto(respuesta)
        assert not Cliente.objects.exists()
        assert mail.outbox == []
        assert anuncios == []


# ############################################################################
# 18. REACTIVACIÓN DE CLIENTE — CU-127, CO-136, CO-137, D-746, D-747
# ############################################################################


@pytest.fixture
def benitez_de_baja(benitez):
    """El cliente Benítez, Carlos (DNI 28456789), dado de baja."""
    return benitez.dar_baja()


@pytest.fixture
def juan_perez(db):
    """El cliente activo Pérez, Juan (DNI 30123456)."""
    return Cliente.crear("Juan", "Pérez", "30123456", "juan.perez@gmail.com", "3874123456")


def boton_reactivar(contenido, cliente):
    """El botón que pide la reactivación del cliente, o None si no está."""
    direccion = re.escape(reverse(URL_REACTIVAR, args=[cliente.pk]))
    return re.search(rf'<button\b[^>]*hx-get="{direccion}"[^>]*>(.*?)</button>', contenido, re.S)


class TestReactivacionDeCliente:
    def test_el_boton_reactivar(self, cliente, usuario, benitez_de_baja, juan_perez):
        """[CP-864] pasos 3 y 4"""
        contenido = cliente.get(reverse(URL_CLIENTES)).content.decode()

        boton = boton_reactivar(contenido, benitez_de_baja)
        assert boton
        assert 'class="btn-reactivar"' in boton.group(0)
        assert "Reactivar" in re.sub(r"<[^>]+>", " ", boton.group(1))
        assert boton_reactivar(contenido, juan_perez) is None

        with sin_permiso(usuario, "clientes.reactivar_cliente"):
            contenido = cliente.get(reverse(URL_CLIENTES)).content.decode()
        assert boton_reactivar(contenido, benitez_de_baja) is None
        assert "btn-reactivar" not in contenido

    def test_pedir_la_reactivacion_muestra_la_confirmacion(
        self, cliente, benitez_de_baja, anuncios
    ):
        """[CP-1342]"""
        respuesta = pedir(cliente, URL_REACTIVAR, benitez_de_baja.pk)

        contenido = texto(respuesta)
        assert CONFIRMA_REACTIVACION in contenido
        assert AVISO_REACTIVACION in contenido
        assert "aceptar" in contenido and "cancelar" in contenido
        assert reverse(URL_APLICAR_REACTIVAR, args=[benitez_de_baja.pk]) in pagina(respuesta)
        assert sin_cambios(benitez_de_baja)[5] is True
        assert mail.outbox == []
        assert anuncios == []

    def test_aceptar_reactiva_envia_el_correo_y_anuncia(
        self, cliente, usuario, benitez_de_baja, anuncios
    ):
        """[CP-1343]"""
        respuesta = enviar(cliente, URL_APLICAR_REACTIVAR, {}, benitez_de_baja.pk)

        assert recarga(respuesta)
        assert sin_cambios(benitez_de_baja) == (
            "Carlos",
            "Benítez",
            "28456789",
            "carlos.benitez@correo.com",
            "3758421100",
            False,
        )
        assert len(mail.outbox) == 1
        correo = mail.outbox[0]
        assert correo.to == ["carlos.benitez@correo.com"]
        assert correo.subject == "Reactivación de tu registro en Gama"
        assert correo.body.strip() == CUERPO_REACTIVACION
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Reactivación de cliente",
                "detalle": "Carlos Benítez",
                "exito": True,
                "error": None,
            }
        ]
        recargada = cliente.get(reverse(URL_CLIENTES))
        assert 'cliente "carlos benítez" reactivado con éxito.' in texto(recargada)
        assert "carlos benítez 28.456.789 carlos.benitez@correo.com 3758421100 activo" in (
            texto(recargada)
        )
        assert reverse(URL_EDITAR, args=[benitez_de_baja.pk]) in pagina(recargada)
        assert reverse(URL_BAJA, args=[benitez_de_baja.pk]) in pagina(recargada)
        assert boton_reactivar(recargada.content.decode(), benitez_de_baja) is None

    def test_los_clientes_que_no_se_reactivan(self, cliente, benitez_de_baja, juan_perez, anuncios):
        """[CP-1344]"""
        for cliente_pk, mensaje in (
            (juan_perez.pk, "el cliente no está dado de baja."),
            (999999, "el cliente no existe."),
        ):
            assert mensaje in texto(pedir(cliente, URL_REACTIVAR, cliente_pk)), cliente_pk
            respuesta = enviar(cliente, URL_APLICAR_REACTIVAR, {}, cliente_pk)
            assert mensaje in texto(respuesta), cliente_pk
            assert not recarga(respuesta)

        assert CONFIRMA_REACTIVACION in texto(pedir(cliente, URL_REACTIVAR, benitez_de_baja.pk))
        Cliente.objects.get(pk=benitez_de_baja.pk).reactivar()  # otro usuario, mientras tanto
        respuesta = enviar(cliente, URL_APLICAR_REACTIVAR, {}, benitez_de_baja.pk)

        assert "el cliente no está dado de baja." in texto(respuesta)
        assert not recarga(respuesta)
        assert sin_cambios(juan_perez)[5] is False
        assert mail.outbox == []
        assert anuncios == []

    def test_sin_el_permiso_de_reactivar(self, cliente, usuario, benitez_de_baja, anuncios):
        """[CP-865] paso 4"""
        with sin_permiso(usuario, "clientes.reactivar_cliente"):
            respuestas = [
                pedir(cliente, URL_REACTIVAR, benitez_de_baja.pk),
                enviar(cliente, URL_APLICAR_REACTIVAR, {}, benitez_de_baja.pk),
            ]

        for respuesta in respuestas:
            assert "no tiene acceso para reactivar clientes." in texto(respuesta)
            assert not recarga(respuesta)
        assert sin_cambios(benitez_de_baja)[5] is True
        assert mail.outbox == []
        assert anuncios == []

    def test_falla_del_correo_de_la_reactivacion(
        self, cliente, benitez_de_baja, anuncios, envio_que_falla
    ):
        """[CP-1346]"""
        respuesta = enviar(cliente, URL_APLICAR_REACTIVAR, {}, benitez_de_baja.pk)

        assert recarga(respuesta)
        assert sin_cambios(benitez_de_baja)[5] is False
        assert [(a["operacion"], a["exito"]) for a in anuncios] == [
            ("Reactivación de cliente", True)
        ]
        contenido = lista(cliente)
        assert 'cliente "carlos benítez" reactivado con éxito.' in contenido
        assert (
            "no se pudo enviar el correo al cliente: debe ser notificado por otro medio."
            in contenido
        )

    def test_falla_inesperada_al_reactivar(self, cliente, usuario, benitez_de_baja, anuncios):
        """[CP-1347]"""
        with patch.object(Cliente, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = enviar(cliente, URL_APLICAR_REACTIVAR, {}, benitez_de_baja.pk)

        assert recarga(respuesta)
        assert sin_cambios(benitez_de_baja)[5] is True
        assert mail.outbox == []
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Reactivación de cliente",
                "detalle": "Carlos Benítez",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        assert "no se pudo reactivar el cliente." in lista(cliente)


# ############################################################################
# 19. CAJA BLANCA DE LAS OPERACIONES — D-921
# ############################################################################


class TestCajaBlancaAlta:
    def test_al_registrar_otro_registro_el_mismo_dni(self, cliente, anuncios):
        """[CP-1650]"""
        original = Cliente.crear

        def con_otro_alta_antes(*args, **kwargs):
            """Otro usuario registra el mismo DNI después de la validación del formulario."""
            original("María", "López", "28456789", "maria.lopez@correo.com", "3815000111")
            return original(*args, **kwargs)

        with patch.object(Cliente, "crear", side_effect=con_otro_alta_antes):
            respuesta = enviar(cliente, URL_APLICAR_ALTA, DATOS_VALIDOS)

        assert not recarga(respuesta)
        assert errores(respuesta) == {
            "dni_cliente": ['Ya existe un cliente con ese DNI: "López, María".']
        }
        assert list(Cliente.objects.values_list("apellido_cliente", flat=True)) == ["López"]
        assert mail.outbox == []
        assert anuncios == []
