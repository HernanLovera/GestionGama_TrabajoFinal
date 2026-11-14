"""
Pruebas de la ventana "Ver productos" de una venta (CU-78, RF-15) — Gestión Gama.

Pruebas de integración: cada una pide la ventana con el cliente de pruebas de
Django, como lo haría el botón "Ver productos" de la lista, y verifica lo que
recibe el usuario.

Fuentes: CU-78, RF-15 y las decisiones del autor D-351 y D-355.

El nombre de la URL (ventas:productos_venta, con la clave de la venta) se define
con estas pruebas. La reposición automática se simula (D-43).
"""

import html
import re
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.test import Client
from django.urls import reverse

from apps.ventas.models import Venta


def ver_productos(navegador, venta_pk):
    """La ventana de los productos de la venta."""
    return navegador.get(reverse("ventas:productos_venta", args=[venta_pk]))


def texto(respuesta):
    """El texto visible (sin etiquetas), en minúsculas y con los espacios unificados."""
    assert respuesta.status_code == 200
    sin_etiquetas = re.sub(r"<[^>]+>", " ", respuesta.content.decode().lower())
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


@pytest.fixture(autouse=True)
def reposicion():
    """La reposición automática (módulo de pedidos), simulada."""
    with patch("apps.inventario.models.iniciar_reposicion_automatica"):
        yield


# ############################################################################
# 5. VER PRODUCTOS DE UNA VENTA — CU-78, RF-15, D-355
# ############################################################################


class TestVerProductos:
    def test_datos_de_la_venta_y_su_lista(self, navegador, ventas_de_pantalla):
        """[CP-674]"""
        primera = texto(ver_productos(navegador, ventas_de_pantalla.primera.pk))
        segunda = texto(ver_productos(navegador, ventas_de_pantalla.segunda.pk))

        assert all(
            dato in primera
            for dato in (
                "datos de la venta",
                "vta-00000001",
                "27/10/2026 10:30",
                "ana lópez",
                "efectivo",
                "exitosa",
                "$ 158,40",
                "paga con billete grande",
                "lista de productos",
                "tornillo 6 mm tor001 2 $ 224,00 20 % $ 358,40",
                "$ 448,00",
                "− $ 89,60",
            )
        )
        assert re.search(r"precio total \$ 358,40", primera)
        assert "bolsa de cemento 25 kg - a granel cem001f 2,5 $ 89,60 — $ 224,00" in segunda
        assert "−" not in segunda  # sin la línea de descuentos

    def test_venta_anulada_o_con_cliente(self, navegador, ventas_de_pantalla, cliente):
        """[CP-675]"""
        Venta.objects.filter(pk=ventas_de_pantalla.segunda.pk).update(cliente=cliente)

        anulada = texto(ver_productos(navegador, ventas_de_pantalla.tercera.pk))
        con_cliente = texto(ver_productos(navegador, ventas_de_pantalla.segunda.pk))
        sin_cliente = texto(ver_productos(navegador, ventas_de_pantalla.primera.pk))

        assert all(
            dato in anulada for dato in ("anulada", "devolución", "el cliente se arrepintió")
        )
        assert "juan pérez" in con_cliente and "devolución" not in con_cliente
        assert "juan pérez" not in sin_cliente and "devolución" not in sin_cliente

    def test_datos_del_momento_de_la_venta(self, navegador, ventas_de_pantalla):
        """[CP-676]"""
        tornillo = ventas_de_pantalla.primera.items.get().producto.obtener_inst_hija
        tornillo.modificar(
            nombre="Tornillo 6 mm zincado",
            marca=tornillo.marca,
            modelo=tornillo.modelo,
            categoria=tornillo.categoria,
            tamano=tornillo.tamano,
            precio_compra=Decimal("200.00"),
            cant_reposicion=tornillo.cant_reposicion,
        )

        contenido = texto(ver_productos(navegador, ventas_de_pantalla.primera.pk))

        assert "tornillo 6 mm tor001 2 $ 224,00 20 % $ 358,40" in contenido
        assert "zincado" not in contenido

    def test_acceso_y_venta_inexistente(self, navegador, navegador_sin_permiso, ventas_de_pantalla):
        """[CP-677]"""
        sin_sesion = Client().get(
            reverse("ventas:productos_venta", args=[ventas_de_pantalla.primera.pk])
        )
        sin_permiso = texto(ver_productos(navegador_sin_permiso, ventas_de_pantalla.primera.pk))
        inexistente = texto(ver_productos(navegador, 999999))

        assert sin_sesion.status_code == 302
        assert sin_sesion.url.startswith(reverse("usuarios:login"))
        assert "no tiene acceso" in sin_permiso and "vta-00000001" not in sin_permiso
        assert "la venta no existe." in inexistente
