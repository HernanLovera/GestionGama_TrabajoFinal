"""
Pruebas de la ventana del historial de descuentos (CU-100) — Gestión Gama.

Pruebas de integración: cada una pide la ventana con el cliente de pruebas de
Django, como lo haría el botón "Consultar historial de descuentos" de la
pantalla de ventas, y verifica lo que recibe el usuario.

Fuentes: CU-100 y las decisiones del autor D-298, D-351 y D-357.

Los nombres de la URL (ventas:historial_descuentos), del parámetro (page) y del
dato que la ventana entrega a la plantilla (entradas) se definen con estas
pruebas. La reposición automática se simula (D-43).
"""

import html
import re
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.test import Client
from django.urls import reverse

from apps.ventas.models import HistorialDescuento

from .conftest import momento, vender

URL = "ventas:historial_descuentos"


def abrir(navegador, **parametros):
    """La ventana del historial de descuentos."""
    return navegador.get(reverse(URL), parametros)


def texto(respuesta):
    """El texto visible (sin etiquetas), en minúsculas y con los espacios unificados."""
    assert respuesta.status_code == 200
    sin_etiquetas = re.sub(r"<[^>]+>", " ", respuesta.content.decode().lower())
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def ventas_de(respuesta):
    """Códigos de las ventas de las entradas que muestra la ventana, en orden."""
    return [entrada.venta.cod_venta for entrada in respuesta.context["entradas"]]


@pytest.fixture(autouse=True)
def reposicion():
    """La reposición automática (módulo de pedidos), simulada."""
    with patch("apps.inventario.models.iniciar_reposicion_automatica"):
        yield


# ############################################################################
# 6. HISTORIAL DE DESCUENTOS — CU-100, D-357
# ############################################################################


class TestHistorialDeDescuentos:
    def test_muestra_todas_las_entradas(self, navegador, ventas_de_pantalla):
        """[CP-678]"""
        respuesta = abrir(navegador)
        contenido = texto(respuesta)

        assert ventas_de(respuesta) == ["VTA-00000003", "VTA-00000001"]
        tercera = "28/10/2026 09:15 vta-00000003 primavera plazo 20 % tor001 tornillo 6 mm 1"
        primera = "27/10/2026 10:30 vta-00000001 primavera plazo 20 % tor001 tornillo 6 mm 2"
        assert tercera in contenido and primera in contenido
        assert contenido.index(tercera) < contenido.index(primera)
        # La cantidad sin ceros sobrantes: 1 y 2, no 1,00 y 2,00.
        assert not re.search(r"tornillo 6 mm [12],", contenido)

    def test_paginacion(self, navegador, ana, productos_de_pantalla):
        """[CP-679]"""
        for minuto in range(11):
            vender(ana, [("TOR001", Decimal("1"))], momento(28, 8, minuto))

        primera, segunda = abrir(navegador), abrir(navegador, page=2)

        assert ventas_de(primera) == [f"VTA-{n:08d}" for n in range(11, 1, -1)]
        assert "página 1 de 2" in texto(primera)
        assert f"{reverse(URL)}?page=2" in primera.content.decode()
        assert ventas_de(segunda) == ["VTA-00000001"]
        assert "página 2 de 2" in texto(segunda)

    def test_sin_entradas(self, navegador, ana, productos_de_pantalla):
        """[CP-680]"""
        vender(ana, [("CEM001F", Decimal("2.5"))], momento(27, 23, 30))

        respuesta = abrir(navegador)

        assert ventas_de(respuesta) == []
        assert "todavía no se aplicó ningún descuento en una venta." in texto(respuesta)

    def test_acceso(self, navegador, navegador_sin_permiso, ventas_de_pantalla, anuncios):
        """[CP-681]"""
        antes = list(HistorialDescuento.objects.order_by("pk").values())

        sin_sesion = Client().get(reverse(URL))
        sin_permiso = texto(abrir(navegador_sin_permiso))
        con_permiso = abrir(navegador)

        assert sin_sesion.status_code == 302
        assert sin_sesion.url.startswith(reverse("usuarios:login"))
        assert "no tiene acceso" in sin_permiso and "vta-00000001" not in sin_permiso
        assert ventas_de(con_permiso) == ["VTA-00000003", "VTA-00000001"]
        assert list(HistorialDescuento.objects.order_by("pk").values()) == antes
        assert anuncios == []
