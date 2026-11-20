"""
Pruebas de la consulta de un pedido: la ventana que abre el botón "Ver" de la
pantalla de pedidos, con los datos del pedido, sus productos con las cantidades
y los precios totales, el total y el estado (CU-105, CO-121, RF-24) — Gestión
Gama.

Pruebas de integración: cada una pide la ventana (o la pantalla) con el cliente
de pruebas de Django, como el navegador, y verifica lo que recibe el usuario,
como las de la ventana "Ver consulta" de proveedores.

Fuentes: CU-105, CO-121, RF-22, RF-24 y las decisiones del autor D-1016 y
D-1017. Los pedidos se guardan directamente en la base. Los permisos no se
simulan: el empleado tiene los tres permisos de pedidos; el "Consultor de
pedidos", solo el de ver; el "Cajero", los del empleado menos el de ver.
"""

import html
import re
from decimal import Decimal

import pytest
from django.test import Client
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.pedidos.models import Pedido
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.usuarios.tests.conftest import rol_nuevo

from .conftest import RECIBIDO, en_hora, guardar_pedido

URL_PEDIDOS = "pedidos:pedidos"
URL_VER = "pedidos:ver_pedido"

PINTURA = ("pintura látex interior 4 l (pin001)", "4", "$ 48.000,00")
MARTILLO = ("martillo carpintero (mar001)", "20", "$ 190.000,00")


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def visible(fragmento):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragmento))).strip()


def texto(respuesta):
    return visible(pagina(respuesta))


def ver(cliente, pk):
    """La ventana del pedido, como la pide el botón "Ver" (pedido de HTMX)."""
    return cliente.get(reverse(URL_VER, args=[pk]), HTTP_HX_REQUEST="true")


def productos_de(respuesta):
    """Las filas de la tabla de los productos: (producto, cantidad, precio total)."""
    cuerpo = re.search(r"<tbody>(.*?)</tbody>", pagina(respuesta), re.S).group(1)
    return [
        tuple(visible(c) for c in re.findall(r"<td\b[^>]*>(.*?)</td>", fila, re.S))
        for fila in re.findall(r"<tr\b.*?</tr>", cuerpo, re.S)
    ]


def botones(respuesta):
    """El texto visible de cada botón de la ventana."""
    return [
        visible(b) for b in re.findall(r"<button\b[^>]*>(.*?)</button>", pagina(respuesta), re.S)
    ]


def fila(contenido, codigo):
    """La fila de la tabla de la pantalla del pedido con ese código."""
    return next(f for f in re.findall(r"<tr\b.*?</tr>", contenido, re.S) if codigo.lower() in f)


def sesion(usuario):
    navegador = Client()
    navegador.force_login(usuario)
    return navegador


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def empleado(db):
    """El empleado: tiene los tres permisos de pedidos."""
    return sesion(crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com"))


@pytest.fixture
def consultor(db):
    """Un rol con solo el permiso de ver pedidos."""
    rol = rol_nuevo("Consultor de pedidos", "pedidos.ver_pedidos")
    return sesion(crear_usuario(roles=[rol], correo_usuario="consultor@gama.com"))


@pytest.fixture
def cajero(db):
    """Un rol con los permisos del empleado, menos el de ver pedidos."""
    rol = rol_sin_permiso("pedidos.ver_pedidos")
    return sesion(crear_usuario(roles=[rol], correo_usuario="cajero@gama.com"))


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def uno(productos, perez, gerente):
    """
    PED-00000001 de la gerente a Pérez, Pendiente, creado el 19/11/2026 a las
    09:00: primero 4 PIN001 (48.000,00) y después 20 MAR001 (190.000,00).
    """
    return guardar_pedido(
        perez,
        gerente,
        [
            (productos["pintura"], 4, Decimal("48000.00")),
            (productos["martillo"], 20, Decimal("190000.00")),
        ],
    )


def otro(productos, perez, usuario, numero, **cambios):
    """Otro pedido a Pérez, con 20 MAR001 (190.000,00)."""
    return guardar_pedido(
        perez,
        usuario,
        [(productos["martillo"], 20, Decimal("190000.00"))],
        numero=numero,
        **cambios,
    )


# ############################################################################
# 10. CONSULTAR UN PEDIDO — CU-105, CO-121, RF-24, D-1016, D-1017
# ############################################################################


class TestLaVentanaDelPedido:
    def test_un_pedido_pendiente(self, empleado, uno, anuncios):
        """[CP-1893]"""
        respuesta = ver(empleado, uno.pk)
        contenido = pagina(respuesta)
        visto = texto(respuesta)

        assert "pedido ped-00000001" in visto
        assert "proveedor: distribuidora pérez s.r.l." in visto
        assert "creado el 19/11/2026 a las 09:00 por gabriela gómez" in visto
        assert "estado: pendiente" in visto
        assert "recibido el" not in visto and "rechazado el" not in visto
        assert "razón:" not in visto
        assert "productos del pedido" in visto
        encabezado = re.search(r"<thead>.*?</thead>", contenido, re.S).group(0)
        assert [visible(c) for c in re.findall(r"<th[^>]*>(.*?)</th>", encabezado, re.S)] == [
            "producto",
            "cantidad",
            "precio total",
        ]
        # En el orden en que se cargaron: el del correo al proveedor.
        assert productos_de(respuesta) == [PINTURA, MARTILLO]
        assert "total: $ 238.000,00" in visto
        assert anuncios == []

    def test_un_pedido_recibido(self, empleado, uno):
        """[CP-1894]"""
        Pedido.objects.filter(pk=uno.pk).update(**RECIBIDO)

        visto = texto(ver(empleado, uno.pk))

        assert "estado: recibido" in visto
        assert "recibido el 19/11/2026 a las 15:00" in visto
        assert "razón:" not in visto

    def test_un_pedido_rechazado(self, empleado, productos, perez, gerente, uno):
        """[CP-1895]"""
        rechazo = {"estado_pedido": "Rechazado", "fecha_hora_finalizacion": en_hora(19, 15)}
        con_aclaracion = otro(
            productos,
            perez,
            gerente,
            2,
            razon_rechazo="La mercancía estaba en mal estado",
            aclaracion_rechazo="Llegaron golpeados",
            **rechazo,
        )
        sin_aclaracion = otro(productos, perez, gerente, 3, razon_rechazo="Otro", **rechazo)

        visto = texto(ver(empleado, con_aclaracion.pk))
        assert "estado: rechazado" in visto
        assert "rechazado el 19/11/2026 a las 15:00" in visto
        assert "razón: la mercancía estaba en mal estado" in visto
        assert "aclaración: llegaron golpeados" in visto

        visto = texto(ver(empleado, sin_aclaracion.pk))
        assert "razón: otro" in visto
        assert "aclaración" not in visto

    def test_un_pedido_automatico(self, empleado, productos, perez, uno):
        """[CP-1896]"""
        automatico = otro(productos, perez, None, 2, es_automatico=True)

        visto = texto(ver(empleado, automatico.pk))

        assert "creado el 19/11/2026 a las 09:00 (automático)" in visto
        assert "por gabriela" not in visto

    def test_un_producto_dado_de_baja(self, empleado, productos, uno):
        """[CP-1897]"""
        Pedido.objects.filter(pk=uno.pk).update(**RECIBIDO)
        productos["pintura"].dar_baja()

        assert productos_de(ver(empleado, uno.pk)) == [PINTURA, MARTILLO]

    def test_solo_se_mira(self, empleado, uno, anuncios):
        """[CP-1898]"""
        respuesta = ver(empleado, uno.pk)
        contenido = pagina(respuesta)

        # La X (sin texto) y "Cerrar"; los dos cierran la ventana.
        assert sorted(botones(respuesta)) == ["", "cerrar"]
        assert len(re.findall(r'<button\b[^>]*onclick="cerrarmodal\(\)"', contenido)) == 2
        assert "<form" not in contenido
        assert "hx-post" not in contenido
        assert anuncios == []


class TestElBotonVer:
    def test_cada_fila_pide_su_pedido(self, empleado, productos, perez, gerente, uno):
        """[CP-1899] paso 1"""
        segundo = otro(productos, perez, gerente, 2, **RECIBIDO)

        contenido = pagina(empleado.get(reverse(URL_PEDIDOS)))

        for pedido in (uno, segundo):
            boton = re.search(
                r'<button\b[^>]*class="btn-lista-productos"[^>]*>',
                fila(contenido, pedido.cod_pedido),
            ).group(0)
            assert f'hx-get="{reverse(URL_VER, args=[pedido.pk])}"' in boton
            assert 'hx-target="#modal-contenedor"' in boton

    def test_el_consultor_ve_el_pedido(self, consultor, productos, perez, gerente, uno):
        """[CP-1899] paso 2"""
        segundo = otro(productos, perez, gerente, 2, **RECIBIDO)

        assert "pedido ped-00000002" in texto(ver(consultor, segundo.pk))


class TestElAcceso:
    def test_sin_sesion(self, uno):
        """[CP-1900] paso 1"""
        respuesta = ver(Client(), uno.pk)

        assert respuesta.url.startswith(reverse("usuarios:login"))

    def test_sin_el_permiso(self, cajero, uno, anuncios):
        """[CP-1900] paso 2"""
        visto = texto(ver(cajero, uno.pk))

        assert "no tiene acceso a los pedidos." in visto
        assert "ped-00000001" not in visto
        assert anuncios == []

    def test_un_pedido_que_no_existe(self, empleado, uno, anuncios):
        """[CP-1900] paso 3"""
        respuesta = ver(empleado, 9999)

        assert "el pedido no existe." in texto(respuesta)
        assert "productos del pedido" not in texto(respuesta)
        assert anuncios == []


# ############################################################################
# 11. EL RECORRIDO COMPLETO DE CU-105
# ############################################################################


class TestElRecorrido:
    def test_consultar_un_pedido_de_principio_a_fin(self, empleado, uno, anuncios):
        """[CP-1901]"""
        # 1. La pantalla de pedidos y "Ver" en PED-00000001.
        pantalla = pagina(empleado.get(reverse(URL_PEDIDOS)))
        boton = re.search(
            r'<button\b[^>]*class="btn-lista-productos"[^>]*>', fila(pantalla, "PED-00000001")
        ).group(0)
        direccion = re.search(r'hx-get="([^"]+)"', boton).group(1)
        respuesta = empleado.get(direccion, HTTP_HX_REQUEST="true")
        visto = texto(respuesta)

        assert "pedido ped-00000001" in visto
        assert "estado: pendiente" in visto
        assert productos_de(respuesta) == [PINTURA, MARTILLO]
        assert "total: $ 238.000,00" in visto

        # 2. "Cerrar" da por terminada la consulta: cierra la ventana, sin pedir nada.
        cerrar = re.search(r"<button\b[^>]*>\s*cerrar\s*</button>", pagina(respuesta)).group(0)
        assert 'onclick="cerrarmodal()"' in cerrar
        assert "hx-" not in cerrar
        assert Pedido.objects.count() == 1
        assert anuncios == []
