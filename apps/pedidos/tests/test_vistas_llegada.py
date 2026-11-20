"""
Pruebas de la confirmación de la llegada de un pedido: la ventana que abre
"Confirmar llegada", el registro (el pedido pasa a recibido y el stock de cada
producto aumenta), las cargas de lotes de los productos que vencen, cancelar y
lo que no se puede confirmar (CU-103, CO-117, CO-118, RF-22, CU-91) — Gestión
Gama.

Pruebas de integración: cada una usa las ventanas con el cliente de pruebas de
Django, como lo haría el navegador (pedidos de HTMX), y verifica lo que recibe
el usuario, lo que queda registrado (el pedido, los stocks y los lotes) y lo que
se anuncia.

Fuentes: CU-103, CO-117, CO-118, RF-22, CU-91, DEP-07b y las decisiones del
autor D-1018 a D-1021. Los pedidos se guardan directamente en la base. Los
permisos no se simulan: el empleado tiene los permisos de pedidos y el de
cargar lotes; el "Cajero", los del empleado menos el de confirmar pedidos; el
"Repositor", los del empleado menos el de cargar lotes.
"""

import html
import re
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import ProductoEmpaquetado
from apps.pedidos.models import Pedido
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.usuarios.tests.conftest import rol_nuevo

from .conftest import RECHAZADO, RECIBIDO, en_hora, guardar_pedido

URL_PEDIDOS = "pedidos:pedidos"
URL_LLEGADA = "pedidos:confirmar_llegada"  # "Confirmar llegada": la ventana
URL_APLICAR = "pedidos:aplicar_llegada"  # "Confirmar"
URL_CARGA = "inventario:cargar_lotes"  # la carga automática de los lotes

AHORA = en_hora(20, 10)
SIN_ACCESO = "no tiene acceso para confirmar pedidos."
NO_PENDIENTE = "el pedido ya no está pendiente."


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def visible(fragmento):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragmento))).strip()


def texto(respuesta):
    return visible(pagina(respuesta))


def ventana(cliente, pedido):
    """La ventana "Confirmar llegada" del pedido (pedido de HTMX)."""
    return cliente.get(reverse(URL_LLEGADA, args=[pedido]), HTTP_HX_REQUEST="true")


def confirmar(cliente, pedido):
    """ "Confirmar" de la ventana."""
    return cliente.post(reverse(URL_APLICAR, args=[pedido]), HTTP_HX_REQUEST="true")


def filas(respuesta):
    """Las filas de la tabla de la ventana: (producto, cantidad)."""
    cuerpo = re.search(r"<tbody>(.*?)</tbody>", pagina(respuesta), re.S).group(1)
    return [
        tuple(visible(c) for c in re.findall(r"<td\b[^>]*>(.*?)</td>", fila, re.S))
        for fila in re.findall(r"<tr\b.*?</tr>", cuerpo, re.S)
    ]


def boton(contenido, rotulo):
    """La etiqueta de apertura del botón con ese rótulo, o None."""
    for encontrado in re.finditer(r"(<button\b[^>]*>)(.*?)</button>", contenido, re.S):
        if visible(encontrado.group(2)) == rotulo:
            return encontrado.group(1)
    return None


def es_aviso(respuesta, mensaje):
    """La ventana de aviso, que solo informa y se cierra."""
    return mensaje in texto(respuesta) and "<form" not in pagina(respuesta)


def recarga(respuesta):
    """La respuesta recarga la pantalla (sin abrir otra ventana)."""
    return respuesta.headers.get("HX-Refresh") == "true"


def lleva_a_la_carga(respuesta, producto):
    """La respuesta lleva a la carga automática de los lotes del producto."""
    return respuesta.status_code == 302 and respuesta.url == reverse(URL_CARGA, args=[producto.pk])


def cargar_los_lotes(cliente, producto, vence):
    """
    En la carga automática del producto, carga sus unidades por cargar en un
    lote que vence ese día y confirma, como lo haría el usuario. Devuelve la
    respuesta de "Confirmar".
    """
    producto.refresh_from_db()
    cliente.get(reverse(URL_CARGA, args=[producto.pk]), HTTP_HX_REQUEST="true")
    cliente.post(
        reverse("inventario:agregar_lote", args=[producto.pk]),
        {"cantidad": str(producto.unidades_por_cargar().normalize()), "fecha": vence.isoformat()},
        HTTP_HX_REQUEST="true",
    )
    return cliente.post(
        reverse("inventario:aplicar_lotes", args=[producto.pk]), HTTP_HX_REQUEST="true"
    )


def stock(producto):
    producto.refresh_from_db()
    return producto.cant_stock


def estado(pk):
    return Pedido.objects.get(pk=pk).estado_pedido


def llegadas(anuncios):
    return [a for a in anuncios if a["operacion"] == "Llegada de pedido"]


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario_empleado(db):
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def empleado(usuario_empleado):
    """El empleado: tiene los permisos de pedidos y el de cargar lotes."""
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
def usuario_repositor(db):
    """Los permisos del empleado, menos el de cargar lotes."""
    permisos = Rol.objects.get(pk=2).permisos.exclude(nombre="inventario.cargar_lotes")
    rol = rol_nuevo("Repositor", *permisos.values_list("nombre", flat=True))
    return crear_usuario(roles=[rol], correo_usuario="repositor@gama.com")


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def sellador(productos):
    """SEL001 "Sellador acrílico 1 L", que vence, sin stock."""
    pintura = productos["pintura"]
    return ProductoEmpaquetado.crear(
        nombre="Sellador acrílico 1 L",
        cod_producto="SEL001",
        marca=pintura.marca,
        modelo=pintura.modelo,
        categoria=pintura.categoria,
        tamano=pintura.tamano,
        tipo_medicion="Unidades",
        precio_compra=Decimal("1000.00"),
        es_fraccionable=False,
        es_expirable=True,
        cant_paquete=Decimal("1"),
        cant_reposicion=20,
        cant_stock=Decimal("0"),
        umbral_minimo=5,
    )


@pytest.fixture
def pedidos(productos, sellador, perez, gerente):
    """
    PED-00000001, Pendiente: 20 MAR001 y 10 CLV001. PED-00000002, Pendiente: 4
    PIN001, 20 MAR001 y 6 SEL001, en ese orden.
    """
    uno = guardar_pedido(
        perez,
        gerente,
        [
            (productos["martillo"], 20, Decimal("190000.00")),
            (productos["clavos"], 10, Decimal("12000.00")),
        ],
    )
    dos = guardar_pedido(
        perez,
        gerente,
        [
            (productos["pintura"], 4, Decimal("48000.00")),
            (productos["martillo"], 20, Decimal("190000.00")),
            (sellador, 6, Decimal("30000.00")),
        ],
        numero=2,
    )
    return uno.pk, dos.pk


# ############################################################################
# 11. CONFIRMAR LA LLEGADA — CU-103, CO-117, CO-118, D-1018 a D-1021
# ############################################################################


class TestLaVentana:
    def test_la_ventana(self, empleado, productos, sellador, pedidos, anuncios):
        """[CP-1902]"""
        _, dos = pedidos

        respuesta = ventana(empleado, dos)
        contenido = pagina(respuesta)
        visto = texto(respuesta)

        assert "confirmar llegada" in visto
        assert (
            "¿confirma la llegada del pedido ped-00000002 de distribuidora pérez s.r.l.?" in visto
        )
        encabezado = re.search(r"<thead>.*?</thead>", contenido, re.S).group(0)
        assert [visible(c) for c in re.findall(r"<th[^>]*>(.*?)</th>", encabezado, re.S)] == [
            "producto",
            "cantidad",
        ]
        assert filas(respuesta) == [
            ("pintura látex interior 4 l (pin001)", "4"),
            ("martillo carpintero (mar001)", "20"),
            ("sellador acrílico 1 l (sel001)", "6"),
        ]
        assert "$" not in visto
        assert f'hx-post="{reverse(URL_APLICAR, args=[dos])}"' in boton(contenido, "confirmar")
        assert boton(contenido, "cancelar")
        # Todavía no cambia nada.
        assert estado(dos) == "Pendiente"
        assert stock(productos["martillo"]) == 5
        assert anuncios == []

    def test_el_boton_de_la_tabla(self, empleado, pedidos):
        """[CP-1903]"""
        contenido = pagina(empleado.get(reverse(URL_PEDIDOS)))

        for pk in pedidos:
            codigo = Pedido.objects.get(pk=pk).cod_pedido.lower()
            fila = next(f for f in re.findall(r"<tr\b.*?</tr>", contenido, re.S) if codigo in f)
            llegada = boton(fila, "confirmar llegada")
            assert f'hx-get="{reverse(URL_LLEGADA, args=[pk])}"' in llegada
            assert 'hx-target="#modal-contenedor"' in llegada

    def test_cancelar(self, empleado, productos, pedidos):
        """[CP-1907]"""
        uno, _ = pedidos

        contenido = pagina(ventana(empleado, uno))

        # "Cancelar" y la X cierran la ventana sin pedirle nada al sistema.
        for etiqueta in (boton(contenido, "cancelar"), boton(contenido, "")):
            assert 'onclick="cerrarmodal()"' in etiqueta
            assert "hx-" not in etiqueta
        assert estado(uno) == "Pendiente"
        assert stock(productos["martillo"]) == 5


class TestConfirmar:
    def test_confirmar_la_llegada(self, empleado, usuario_empleado, productos, pedidos, anuncios):
        """[CP-1904]"""
        uno, _ = pedidos

        # La sesión se inicia a la misma hora: con la hora real, habría vencido
        # por inactividad antes de las 10:00 del 20/11/2026.
        with freeze_time(AHORA):
            empleado.force_login(usuario_empleado)
            respuesta = confirmar(empleado, uno)
            pantalla = texto(empleado.get(reverse(URL_PEDIDOS)))

        pedido = Pedido.objects.get(pk=uno)
        assert (pedido.estado_pedido, pedido.fecha_hora_finalizacion) == ("Recibido", AHORA)
        assert stock(productos["martillo"]) == 25
        assert productos["martillo"].estado_stock == "Stock ideal"
        assert stock(productos["clavos"]) == 40
        # Sin productos que vencen: la pantalla se recarga, sin carga de lotes.
        assert recarga(respuesta)
        assert "llegada del pedido ped-00000001 confirmada con éxito." in pantalla
        assert llegadas(anuncios) == [
            {
                "usuario": usuario_empleado,
                "operacion": "Llegada de pedido",
                "detalle": "PED-00000001 de Distribuidora Pérez S.R.L.: 2 productos",
                "exito": True,
                "error": None,
            }
        ]

    def test_los_lotes_en_cadena(self, empleado, usuario_empleado, productos, sellador, pedidos):
        """[CP-1905]"""
        _, dos = pedidos
        pintura = productos["pintura"]

        with freeze_time(AHORA):
            empleado.force_login(usuario_empleado)
            respuesta = confirmar(empleado, dos)
            assert estado(dos) == "Recibido"
            assert (stock(pintura), stock(productos["martillo"]), stock(sellador)) == (4, 25, 6)
            # Primero la carga de PIN001, la automática: sin la X ni "Cancelar".
            assert lleva_a_la_carga(respuesta, pintura)
            carga = pagina(empleado.get(respuesta.url, HTTP_HX_REQUEST="true"))
            assert 'onclick="cerrarmodal()"' not in carga

            respuesta = cargar_los_lotes(empleado, pintura, date(2027, 5, 20))
            assert lleva_a_la_carga(respuesta, sellador)

            respuesta = cargar_los_lotes(empleado, sellador, date(2027, 6, 20))
            assert recarga(respuesta)
            pantalla = texto(empleado.get(reverse(URL_PEDIDOS)))

        assert "llegada del pedido ped-00000002 confirmada con éxito." in pantalla
        assert [(lote.cant_unidades, lote.fecha_expiracion) for lote in pintura.lotes.all()] == [
            (4, date(2027, 5, 20))
        ]
        assert [(lote.cant_unidades, lote.fecha_expiracion) for lote in sellador.lotes.all()] == [
            (6, date(2027, 6, 20))
        ]

    def test_sin_el_permiso_de_cargar_lotes(self, usuario_repositor, productos, sellador, pedidos):
        """[CP-1906]"""
        _, dos = pedidos
        repositor = Client()

        with freeze_time(AHORA):
            repositor.force_login(usuario_repositor)
            respuesta = confirmar(repositor, dos)
            pantalla = texto(repositor.get(reverse(URL_PEDIDOS)))

        assert estado(dos) == "Recibido"
        assert (stock(productos["pintura"]), stock(sellador)) == (4, 6)
        assert recarga(respuesta)
        assert "llegada del pedido ped-00000002 confirmada con éxito." in pantalla
        assert (
            "las unidades de pintura látex interior 4 l quedan por cargar en lotes: puede "
            "cargarlas desde la pantalla de inventario." in pantalla
        )
        assert (
            "las unidades de sellador acrílico 1 l quedan por cargar en lotes: puede "
            "cargarlas desde la pantalla de inventario." in pantalla
        )


class TestLoQueNoSePuedeConfirmar:
    @pytest.fixture
    def terminados(self, productos, perez, gerente, pedidos):
        """PED-00000003, Recibido, y PED-00000004, Rechazado."""
        martillo = [(productos["martillo"], 20, Decimal("190000.00"))]
        tres = guardar_pedido(perez, gerente, martillo, numero=3, **RECIBIDO)
        cuatro = guardar_pedido(perez, gerente, martillo, numero=4, **RECHAZADO)
        return tres.pk, cuatro.pk

    def test_sin_sesion(self, productos, pedidos):
        """[CP-1908] paso 1"""
        uno, _ = pedidos

        for respuesta in (ventana(Client(), uno), confirmar(Client(), uno)):
            assert respuesta.url.startswith(reverse("usuarios:login"))
        assert estado(uno) == "Pendiente"

    def test_sin_el_permiso(self, cajero, productos, pedidos, anuncios):
        """[CP-1908] paso 2"""
        uno, _ = pedidos

        assert es_aviso(ventana(cajero, uno), SIN_ACCESO)
        assert es_aviso(confirmar(cajero, uno), SIN_ACCESO)
        assert estado(uno) == "Pendiente"
        assert stock(productos["martillo"]) == 5
        assert anuncios == []

    def test_un_pedido_que_no_existe(self, empleado, pedidos, anuncios):
        """[CP-1908] paso 3"""
        assert es_aviso(ventana(empleado, 9999), "el pedido no existe.")
        assert es_aviso(confirmar(empleado, 9999), "el pedido no existe.")
        assert anuncios == []

    def test_uno_que_ya_no_esta_pendiente(self, empleado, productos, terminados, anuncios):
        """[CP-1908] pasos 4 y 5"""
        for pk in terminados:
            assert es_aviso(ventana(empleado, pk), NO_PENDIENTE)
            assert es_aviso(confirmar(empleado, pk), NO_PENDIENTE)
        assert [estado(pk) for pk in terminados] == ["Recibido", "Rechazado"]
        assert stock(productos["martillo"]) == 5
        assert anuncios == []

    def test_una_falla_inesperada(self, empleado, usuario_empleado, productos, pedidos, anuncios):
        """[CP-1909]"""
        uno, _ = pedidos

        with patch.object(Pedido, "recibir", side_effect=DatabaseError("sin conexión")):
            respuesta = confirmar(empleado, uno)

        assert recarga(respuesta)
        assert "no se pudo confirmar la llegada del pedido." in texto(
            empleado.get(reverse(URL_PEDIDOS))
        )
        assert estado(uno) == "Pendiente"
        assert stock(productos["martillo"]) == 5
        assert [(a["usuario"], a["exito"]) for a in llegadas(anuncios)] == [
            (usuario_empleado, False)
        ]


# ############################################################################
# 12. EL RECORRIDO COMPLETO DE CU-103
# ############################################################################


class TestElRecorrido:
    def test_confirmar_la_llegada_de_principio_a_fin(
        self, empleado, usuario_empleado, productos, sellador, pedidos
    ):
        """[CP-1910]"""
        _, dos = pedidos
        pintura = productos["pintura"]

        with freeze_time(AHORA):
            empleado.force_login(usuario_empleado)
            # 1. La pantalla y "Confirmar llegada" en PED-00000002.
            pantalla = pagina(empleado.get(reverse(URL_PEDIDOS)))
            fila = next(
                f for f in re.findall(r"<tr\b.*?</tr>", pantalla, re.S) if "ped-00000002" in f
            )
            abrir = re.search(r'hx-get="([^"]+)"', boton(fila, "confirmar llegada")).group(1)
            confirmacion = empleado.get(abrir, HTTP_HX_REQUEST="true")
            assert len(filas(confirmacion)) == 3

            # 2. "Confirmar".
            enviar = re.search(
                r'hx-post="([^"]+)"', boton(pagina(confirmacion), "confirmar")
            ).group(1)
            respuesta = empleado.post(enviar, HTTP_HX_REQUEST="true")
            assert estado(dos) == "Recibido"
            assert lleva_a_la_carga(respuesta, pintura)

            # 3 y 4. Los lotes de PIN001 y de SEL001.
            assert lleva_a_la_carga(
                cargar_los_lotes(empleado, pintura, date(2027, 5, 20)), sellador
            )
            assert recarga(cargar_los_lotes(empleado, sellador, date(2027, 6, 20)))
            lista = texto(empleado.get(reverse(URL_PEDIDOS)))

        assert "llegada del pedido ped-00000002 confirmada con éxito." in lista
        assert (stock(pintura), stock(productos["martillo"]), stock(sellador)) == (4, 25, 6)
