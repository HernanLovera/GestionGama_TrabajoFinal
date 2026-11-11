"""
Pruebas de las hojas de estilo que carga cada pantalla — Gestión Gama.

Pruebas de integración: piden cada pantalla con el cliente de pruebas de Django,
como lo haría el navegador, y leen las hojas de estilo que la página carga.

Fuentes: la decisión del autor D-358 (docs/general/pruebas/PRUEBAS_general.md).

Que las pantallas se vean igual que antes de mover las reglas no se puede
verificar acá: se revisa a mano.
"""

import re

import pytest
from django.urls import reverse

from apps.usuarios.tests.ayudantes import crear_usuario
from apps.roles.models import Rol


def hojas(respuesta):
    """Los nombres de las hojas de estilo que carga la página."""
    assert respuesta.status_code == 200
    return set(re.findall(r'href="[^"]*/css/([\w-]+\.css)"', respuesta.content.decode()))


@pytest.fixture
def navegador(client, db):
    """Cliente de pruebas con la sesión de un empleado."""
    client.force_login(
        crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")
    )
    return client


# ############################################################################
# 3. HOJAS DE ESTILO DE LAS PANTALLAS — D-358
# ############################################################################


class TestHojasDeEstilo:
    def test_la_pantalla_de_inventario_carga_solo_sus_estilos(self, navegador):
        """[CP-682]"""
        cargadas = hojas(navegador.get(reverse("inventario:inventario")))

        assert {"pantallas.css", "inventario.css"} <= cargadas
        assert not cargadas & {"descuentos.css", "ventas.css"}

    def test_la_pantalla_de_descuentos_carga_solo_sus_estilos(self, navegador):
        """[CP-683]"""
        cargadas = hojas(navegador.get(reverse("descuentos:descuentos")))

        assert {"pantallas.css", "descuentos.css"} <= cargadas
        assert not cargadas & {"inventario.css", "ventas.css"}

    @pytest.mark.parametrize("pestana", ["ventas", "reservas"])
    def test_la_pantalla_de_ventas_carga_solo_sus_estilos(self, navegador, pestana):
        """[CP-684]"""
        cargadas = hojas(navegador.get(reverse("ventas:ventas"), {"pestana": pestana}))

        assert {"pantallas.css", "ventas.css"} <= cargadas
        assert not cargadas & {"inventario.css", "descuentos.css"}
