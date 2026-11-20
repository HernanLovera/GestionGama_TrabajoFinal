"""
Pruebas de la confirmación del rechazo de un pedido: la ventana que abre
"Rechazar pedido", la razón y la aclaración, el registro (el pedido pasa a
rechazado sin tocar el stock), el aviso y el correo al gerente si un producto
sigue por debajo de su umbral, cancelar y lo que no se puede rechazar (CU-104,
CO-119, CO-120, RF-22) — Gestión Gama.

Pruebas de integración: cada una usa las ventanas con el cliente de pruebas de
Django, como lo haría el navegador (pedidos de HTMX), y verifica lo que recibe
el usuario, lo que queda registrado, lo que se anuncia y los correos que salen.

Fuentes: CU-104, CO-119, CO-120, RF-22 y las decisiones del autor D-1022 a
D-1026. Los pedidos se guardan directamente en la base. Los permisos no se
simulan: el empleado tiene los permisos de pedidos; el "Cajero", los del
empleado menos el de confirmar pedidos.
"""

import html
import re
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.core import mail
from django.db import DatabaseError
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.comun.operaciones import operacion_realizada
from apps.pedidos.models import Pedido
from apps.proveedores.models import Consulta
from apps.proveedores.tests.test_vistas_consulta_manual import EnvioQueFallaPara
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso

from .conftest import RECHAZADO, RECIBIDO, en_hora, guardar_pedido

URL_PEDIDOS = "pedidos:pedidos"
URL_RECHAZO = "pedidos:confirmar_rechazo"  # "Rechazar pedido": la ventana
URL_APLICAR = "pedidos:aplicar_rechazo"  # "Confirmar"

AHORA = en_hora(20, 10)
SIN_ACCESO = "no tiene acceso para confirmar pedidos."
NO_PENDIENTE = "el pedido ya no está pendiente."
SIN_RAZON = "seleccione la razón del rechazo."
MAL_ESTADO = "La mercancía estaba en mal estado"
UN_PRODUCTO = (
    "El pedido PED-00000001 fue rechazado: Martillo carpintero (MAR001) sigue por debajo de su "
    "umbral mínimo. Realice otro pedido."
)


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def visible(fragmento):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragmento))).strip()


def texto(respuesta):
    return visible(pagina(respuesta))


def ventana(cliente, pk):
    """La ventana "Rechazar pedido" del pedido (pedido de HTMX)."""
    return cliente.get(reverse(URL_RECHAZO, args=[pk]), HTTP_HX_REQUEST="true")


def rechazar(cliente, pk, razon="", aclaracion=""):
    """ "Confirmar" de la ventana, con la razón y la aclaración."""
    return cliente.post(
        reverse(URL_APLICAR, args=[pk]),
        {"razon": razon, "aclaracion": aclaracion},
        HTTP_HX_REQUEST="true",
    )


def boton(contenido, rotulo):
    """La etiqueta de apertura del botón con ese rótulo, o None."""
    for encontrado in re.finditer(r"(<button\b[^>]*>)(.*?)</button>", contenido, re.S):
        if visible(encontrado.group(2)) == rotulo:
            return encontrado.group(1)
    return None


def opciones(contenido):
    """Las opciones del desplegable de la razón: (valor, texto, elegida)."""
    desplegable = re.search(r'<select\b[^>]*name="razon".*?</select>', contenido, re.S).group(0)
    return [
        (html.unescape(valor), visible(rotulo), "selected" in atributos)
        for valor, atributos, rotulo in re.findall(
            r'<option value="([^"]*)"([^>]*)>(.*?)</option>', desplegable, re.S
        )
    ]


def aclaracion_escrita(contenido):
    campo = re.search(r'<textarea\b[^>]*name="aclaracion"[^>]*>(.*?)</textarea>', contenido, re.S)
    return html.unescape(campo.group(1)).strip()


def es_aviso(respuesta, mensaje):
    """La ventana de aviso, que solo informa y se cierra."""
    return mensaje in texto(respuesta) and "<form" not in pagina(respuesta)


def recarga(respuesta):
    return respuesta.headers.get("HX-Refresh") == "true"


def estado(pk):
    return Pedido.objects.get(pk=pk).estado_pedido


def de(anuncios, operacion):
    return [a for a in anuncios if a["operacion"] == operacion]


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario_empleado(db):
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def empleado(usuario_empleado):
    """El empleado: tiene los permisos de pedidos."""
    navegador = Client()
    navegador.force_login(usuario_empleado)
    return navegador


@pytest.fixture
def cajero(db):
    """Los permisos del empleado, menos el de confirmar pedidos."""
    navegador = Client()
    rol = rol_sin_permiso("pedidos.confirmar_pedido")
    navegador.force_login(crear_usuario(roles=[rol], correo_usuario="cajero@gama.com"))
    return navegador


@pytest.fixture
def envio(settings):
    """El correo de las pruebas: en memoria, con las fallas que se le pidan."""
    EnvioQueFallaPara.FALLAN = set()
    settings.EMAIL_BACKEND = f"{EnvioQueFallaPara.__module__}.EnvioQueFallaPara"
    return EnvioQueFallaPara


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def pedidos(productos, perez, gerente):
    """PED-00000001, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002, Pendiente: 10 CLV001."""
    uno = guardar_pedido(
        perez,
        gerente,
        [
            (productos["martillo"], 20, Decimal("190000.00")),
            (productos["clavos"], 10, Decimal("12000.00")),
        ],
    )
    dos = guardar_pedido(perez, gerente, [(productos["clavos"], 10, Decimal("12000.00"))], numero=2)
    return uno.pk, dos.pk


# ############################################################################
# 12. CONFIRMAR EL RECHAZO — CU-104, CO-119, CO-120, D-1022 a D-1026
# ############################################################################


class TestLaVentana:
    def test_la_ventana(self, empleado, pedidos, anuncios):
        """[CP-1911]"""
        uno, _ = pedidos

        respuesta = ventana(empleado, uno)
        contenido = pagina(respuesta)
        visto = texto(respuesta)

        assert "rechazar pedido" in visto
        assert (
            "¿confirma el rechazo del pedido ped-00000001 de distribuidora pérez s.r.l.?" in visto
        )
        cuerpo = re.search(r"<tbody>(.*?)</tbody>", contenido, re.S).group(1)
        assert [
            tuple(visible(c) for c in re.findall(r"<td\b[^>]*>(.*?)</td>", fila, re.S))
            for fila in re.findall(r"<tr\b.*?</tr>", cuerpo, re.S)
        ] == [("martillo carpintero (mar001)", "20"), ("caja de clavos 2 pulgadas (clv001)", "10")]
        assert "razón del rechazo" in visto
        assert opciones(contenido) == [
            ("", "seleccione la razón...", False),
            ("el proveedor rechazó el pedido", "el proveedor rechazó el pedido", False),
            ("cancelamos el pedido", "cancelamos el pedido", False),
            ("la mercancía estaba en mal estado", "la mercancía estaba en mal estado", False),
            ("otro", "otro", False),
        ]
        assert "aclaración (opcional)" in visto
        assert re.search(r'<textarea\b[^>]*name="aclaracion"[^>]*maxlength="200"', contenido)
        assert aclaracion_escrita(contenido) == ""
        assert "0/200" in visto
        assert f'hx-post="{reverse(URL_APLICAR, args=[uno])}"' in contenido
        assert boton(contenido, "confirmar") and boton(contenido, "cancelar")
        assert estado(uno) == "Pendiente"
        assert anuncios == []

    def test_el_boton_de_la_tabla(self, empleado, pedidos):
        """[CP-1912]"""
        contenido = pagina(empleado.get(reverse(URL_PEDIDOS)))

        for pk in pedidos:
            codigo = Pedido.objects.get(pk=pk).cod_pedido.lower()
            fila = next(f for f in re.findall(r"<tr\b.*?</tr>", contenido, re.S) if codigo in f)
            rechazo = boton(fila, "rechazar pedido")
            assert f'hx-get="{reverse(URL_RECHAZO, args=[pk])}"' in rechazo
            assert 'hx-target="#modal-contenedor"' in rechazo

    def test_cancelar(self, empleado, pedidos):
        """[CP-1918]"""
        uno, _ = pedidos

        contenido = pagina(ventana(empleado, uno))

        # "Cancelar" y la X cierran la ventana sin pedirle nada al sistema.
        for etiqueta in (boton(contenido, "cancelar"), boton(contenido, "")):
            assert 'onclick="cerrarmodal()"' in etiqueta
            assert "hx-" not in etiqueta
        assert estado(uno) == "Pendiente"


class TestLoQueSeControla:
    def test_sin_razon(self, empleado, pedidos, anuncios):
        """[CP-1913] paso 1"""
        uno, _ = pedidos

        respuesta = rechazar(empleado, uno, aclaracion="Llegaron golpeados")

        assert SIN_RAZON in texto(respuesta)
        assert "rechazar pedido" in texto(respuesta)
        assert aclaracion_escrita(pagina(respuesta)) == "llegaron golpeados"
        assert estado(uno) == "Pendiente"
        assert anuncios == []

    def test_una_razon_que_no_existe(self, empleado, pedidos, anuncios):
        """[CP-1913] paso 2"""
        uno, _ = pedidos

        assert SIN_RAZON in texto(rechazar(empleado, uno, razon="Llegó tarde"))
        assert estado(uno) == "Pendiente"
        assert anuncios == []

    def test_una_aclaracion_larga(self, empleado, pedidos, anuncios):
        """[CP-1913] paso 3"""
        uno, _ = pedidos

        respuesta = rechazar(empleado, uno, razon="Otro", aclaracion="x" * 201)

        assert "la aclaración no puede superar los 200 caracteres." in texto(respuesta)
        assert ("otro", "otro", True) in opciones(pagina(respuesta))
        assert estado(uno) == "Pendiente"
        assert anuncios == []

    def test_la_aclaracion_limite(self, empleado, pedidos, envio):
        """[CP-1913] paso 4"""
        uno, _ = pedidos

        rechazar(empleado, uno, razon="Otro", aclaracion="  " + "x" * 200 + "  ")

        # Los espacios de los extremos no cuentan para el límite.
        pedido = Pedido.objects.get(pk=uno)
        assert (pedido.estado_pedido, pedido.aclaracion_rechazo) == ("Rechazado", "x" * 200)


class TestRechazar:
    def test_rechazar_un_pedido(
        self, empleado, usuario_empleado, productos, pedidos, envio, anuncios
    ):
        """[CP-1914]"""
        _, dos = pedidos

        # La sesión se inicia a la misma hora: con la hora real, habría vencido
        # por inactividad antes de las 10:00 del 20/11/2026.
        with freeze_time(AHORA):
            empleado.force_login(usuario_empleado)
            respuesta = rechazar(empleado, dos, MAL_ESTADO, "  Llegaron golpeados  ")
            pantalla = texto(empleado.get(reverse(URL_PEDIDOS)))

        pedido = Pedido.objects.get(pk=dos)
        assert (
            pedido.estado_pedido,
            pedido.fecha_hora_finalizacion,
            pedido.razon_rechazo,
            pedido.aclaracion_rechazo,
        ) == ("Rechazado", AHORA, MAL_ESTADO, "Llegaron golpeados")
        productos["clavos"].refresh_from_db()
        assert productos["clavos"].cant_stock == 30
        assert recarga(respuesta)
        assert "pedido ped-00000002 rechazado con éxito." in pantalla
        assert de(anuncios, "Rechazo de pedido") == [
            {
                "usuario": usuario_empleado,
                "operacion": "Rechazo de pedido",
                "detalle": f"PED-00000002 de Distribuidora Pérez S.R.L.: {MAL_ESTADO}",
                "exito": True,
                "error": None,
            }
        ]
        # CLV001 no está bajo su umbral: no hay aviso de reposición ni correo.
        assert de(anuncios, "Reposición no concretada") == []
        assert mail.outbox == []


class TestLaReposicionNoConcretada:
    def test_un_producto_bajo_el_umbral(self, empleado, pedidos, envio, anuncios):
        """[CP-1915] paso 1"""
        uno, _ = pedidos

        rechazar(empleado, uno, "Cancelamos el pedido")

        assert estado(uno) == "Rechazado"
        assert [
            (a["detalle"], a.get("solo_gerente")) for a in de(anuncios, "Reposición no concretada")
        ] == [(UN_PRODUCTO, True)]
        [correo] = mail.outbox
        assert correo.to == ["gerente@gama.com"]
        assert correo.subject == "Reposición no concretada: PED-00000001"
        assert correo.body == f"{UN_PRODUCTO}\n\n-Gama"
        # No se inicia la reposición automática.
        assert Consulta.objects.count() == 0

    def test_varios_productos_bajo_el_umbral(
        self, empleado, productos, perez, gerente, pedidos, envio, anuncios
    ):
        """[CP-1915] paso 2"""
        tres = guardar_pedido(
            perez,
            gerente,
            [
                (productos["martillo"], 20, Decimal("190000.00")),
                (productos["pintura"], 4, Decimal("48000.00")),
            ],
            numero=3,
        )

        rechazar(empleado, tres.pk, "Otro")

        assert [a["detalle"] for a in de(anuncios, "Reposición no concretada")] == [
            "El pedido PED-00000003 fue rechazado: Martillo carpintero (MAR001), Pintura látex "
            "interior 4 L (PIN001) siguen por debajo de su umbral mínimo. Realice otro pedido."
        ]
        assert Consulta.objects.count() == 0

    def test_si_el_correo_falla(self, empleado, usuario_empleado, pedidos, envio, anuncios):
        """[CP-1916]"""
        uno, _ = pedidos
        envio.FALLAN = {"gerente@gama.com"}

        respuesta = rechazar(empleado, uno, "Cancelamos el pedido")
        pantalla = texto(empleado.get(reverse(URL_PEDIDOS)))

        assert estado(uno) == "Rechazado"
        assert len(de(anuncios, "Reposición no concretada")) == 1
        assert recarga(respuesta)
        assert "pedido ped-00000001 rechazado con éxito." in pantalla
        assert (
            "no se pudo enviar el correo al gerente: martillo carpintero (mar001) sigue por "
            "debajo de su umbral mínimo." in pantalla
        )

    def test_sin_un_gerente_activo(self, empleado, gerente, pedidos, envio, anuncios):
        """[CP-1917]"""
        uno, _ = pedidos
        type(gerente).objects.filter(pk=gerente.pk).update(baja=True, estado="Inactivo")

        rechazar(empleado, uno, "Cancelamos el pedido")
        pantalla = texto(empleado.get(reverse(URL_PEDIDOS)))

        assert estado(uno) == "Rechazado"
        assert len(de(anuncios, "Reposición no concretada")) == 1
        assert mail.outbox == []
        assert "no se pudo enviar el correo al gerente" not in pantalla


class TestLoQueNoSePuedeRechazar:
    @pytest.fixture
    def terminados(self, productos, perez, gerente, pedidos):
        """PED-00000004, Recibido, y PED-00000005, Rechazado."""
        martillo = [(productos["martillo"], 20, Decimal("190000.00"))]
        cuatro = guardar_pedido(perez, gerente, martillo, numero=4, **RECIBIDO)
        cinco = guardar_pedido(perez, gerente, martillo, numero=5, **RECHAZADO)
        return cuatro.pk, cinco.pk

    def test_sin_sesion(self, pedidos):
        """[CP-1919] paso 1"""
        uno, _ = pedidos

        for respuesta in (ventana(Client(), uno), rechazar(Client(), uno, "Otro")):
            assert respuesta.url.startswith(reverse("usuarios:login"))
        assert estado(uno) == "Pendiente"

    def test_sin_el_permiso(self, cajero, pedidos, anuncios):
        """[CP-1919] paso 2"""
        uno, _ = pedidos

        assert es_aviso(ventana(cajero, uno), SIN_ACCESO)
        assert es_aviso(rechazar(cajero, uno, "Otro"), SIN_ACCESO)
        assert estado(uno) == "Pendiente"
        assert anuncios == []

    def test_un_pedido_que_no_existe(self, empleado, pedidos, anuncios):
        """[CP-1919] paso 3"""
        assert es_aviso(ventana(empleado, 9999), "el pedido no existe.")
        assert es_aviso(rechazar(empleado, 9999, "Otro"), "el pedido no existe.")
        assert anuncios == []

    def test_uno_que_ya_no_esta_pendiente(self, empleado, terminados, anuncios):
        """[CP-1919] paso 4"""
        for pk in terminados:
            assert es_aviso(ventana(empleado, pk), NO_PENDIENTE)
            assert es_aviso(rechazar(empleado, pk, "Otro"), NO_PENDIENTE)
        assert [estado(pk) for pk in terminados] == ["Recibido", "Rechazado"]
        assert anuncios == []

    def test_una_falla_inesperada(self, empleado, usuario_empleado, pedidos, envio, anuncios):
        """[CP-1920]"""
        uno, _ = pedidos

        with patch.object(Pedido, "rechazar", side_effect=DatabaseError("sin conexión")):
            respuesta = rechazar(empleado, uno, "Otro")

        assert recarga(respuesta)
        assert "no se pudo rechazar el pedido." in texto(empleado.get(reverse(URL_PEDIDOS)))
        assert estado(uno) == "Pendiente"
        assert [(a["usuario"], a["exito"]) for a in de(anuncios, "Rechazo de pedido")] == [
            (usuario_empleado, False)
        ]
        assert de(anuncios, "Reposición no concretada") == []
        assert mail.outbox == []


# ############################################################################
# 13. EL RECORRIDO COMPLETO DE CU-104
# ############################################################################


class TestElRecorrido:
    def test_rechazar_un_pedido_de_principio_a_fin(
        self, empleado, usuario_empleado, pedidos, envio, anuncios
    ):
        """[CP-1921]"""
        uno, _ = pedidos

        with freeze_time(AHORA):
            empleado.force_login(usuario_empleado)
            # 1. La pantalla y "Rechazar pedido" en PED-00000001.
            pantalla = pagina(empleado.get(reverse(URL_PEDIDOS)))
            fila = next(
                f for f in re.findall(r"<tr\b.*?</tr>", pantalla, re.S) if "ped-00000001" in f
            )
            abrir = re.search(r'hx-get="([^"]+)"', boton(fila, "rechazar pedido")).group(1)
            contenido = pagina(empleado.get(abrir, HTTP_HX_REQUEST="true"))
            enviar = re.search(r'hx-post="([^"]+)"', contenido).group(1)

            # 2. Confirmar sin razón.
            respuesta = empleado.post(
                enviar, {"razon": "", "aclaracion": ""}, HTTP_HX_REQUEST="true"
            )
            assert SIN_RAZON in texto(respuesta)

            # 3. Con la razón y la aclaración.
            respuesta = empleado.post(
                enviar,
                {
                    "razon": "El proveedor rechazó el pedido",
                    "aclaracion": "Sin stock en el proveedor",
                },
                HTTP_HX_REQUEST="true",
            )
            lista = texto(empleado.get(reverse(URL_PEDIDOS)))

        pedido = Pedido.objects.get(pk=uno)
        assert (pedido.estado_pedido, pedido.razon_rechazo, pedido.aclaracion_rechazo) == (
            "Rechazado",
            "El proveedor rechazó el pedido",
            "Sin stock en el proveedor",
        )
        assert recarga(respuesta)
        assert "pedido ped-00000001 rechazado con éxito." in lista
        assert [a["detalle"] for a in de(anuncios, "Reposición no concretada")] == [UN_PRODUCTO]
        [correo] = mail.outbox
        assert correo.to == ["gerente@gama.com"]
