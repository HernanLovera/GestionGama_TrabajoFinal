"""
Pruebas del menú lateral según el usuario — Gestión Gama.

Pruebas de integración: piden una pantalla con el cliente de pruebas de Django,
como lo haría el navegador, y leen el menú lateral de la página.

Fuentes: RF-21 y la decisión del autor D-576 (el grupo "Administración" del menú
se muestra solo al gerente, con `es_gerente`).
"""

import re

import pytest
from django.urls import reverse

from .ayudantes import crear_usuario

ADMINISTRACION = re.compile(r"Administraci[oó]n")


@pytest.mark.django_db
def test_el_grupo_administracion_solo_para_el_gerente(client, gerente_rol, empleado_rol):
    """[CP-1133]"""
    client.force_login(crear_usuario(roles=[gerente_rol]))
    respuesta = client.get(reverse("inventario:inventario"))
    assert respuesta.status_code == 200
    assert ADMINISTRACION.search(respuesta.content.decode())

    client.force_login(crear_usuario(roles=[empleado_rol]))
    respuesta = client.get(reverse("inventario:inventario"))
    assert respuesta.status_code == 200
    assert not ADMINISTRACION.search(respuesta.content.decode())
