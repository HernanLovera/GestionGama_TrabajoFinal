"""
Pruebas del token CSRF de los pedidos de HTMX — Gestión Gama.

Pruebas de integración: usan las pantallas con el cliente de pruebas de Django,
como lo haría el navegador, y verifican lo que recibe el usuario.

Fuentes: la decisión del autor D-249 (docs/general/pruebas/PRUEBAS_general.md).

El cliente de pruebas común de Django no controla el token CSRF. Estas pruebas
usan uno que sí lo controla (enforce_csrf_checks), como el servidor frente al
navegador.

Que HTMX agregue a cada pedido el encabezado que declara el <body> es
comportamiento de HTMX y no se puede ejecutar acá: las pruebas toman el token de
la página y lo envían en ese encabezado, como lo haría HTMX. El botón del tema,
que usa JavaScript sin HTMX, se revisa a mano.

Del código existente se toman solo los nombres de las URL que sirven de ejemplo:
la pantalla del inventario, la de descuentos (con los botones Activar y
Desactivar de la pestaña por plazo), la ventana para modificar los lotes y la cruz
del alta automática del descuento por expiración, que es un botón fuera de un
formulario.

Los mensajes se reconocen por una frase clave (D-83):
  "no se creó el descuento"   se canceló el alta automática del descuento
"""

import json
import re
from decimal import Decimal

import pytest
from django.test import Client
from django.urls import reverse

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Marca,
    Modelo,
    ProductoEmpaquetado,
    Tamano,
)
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.roles.models import Rol

URL_INVENTARIO = "inventario:inventario"
URL_DESCUENTOS = "descuentos:descuentos"
URL_MODIFICAR_LOTES = "inventario:modificar_lotes"  # una ventana que se carga con HTMX
URL_CANCELAR = "descuentos:cancelar_alta_automatica_expiracion"  # la cruz del alta automática


# ---------------------------------------------------------------------------- ayudas


def token_de_la_pagina(respuesta):
    """El token que la página declara en <body> para los pedidos de HTMX."""
    assert respuesta.status_code == 200
    cuerpo = re.search(r"<body[^>]*>", respuesta.content.decode()).group(0)
    encabezados = json.loads(re.search(r"hx-headers='([^']*)'", cuerpo).group(1))
    return encabezados["X-CSRFToken"]


def cancelar(cliente, producto, **encabezados):
    """Presiona la cruz del alta automática del descuento (POST de HTMX)."""
    return cliente.post(
        reverse(URL_CANCELAR, args=[producto.pk]), HTTP_HX_REQUEST="true", **encabezados
    )


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(usuario):
    """Cliente que controla el token CSRF, con una sesión iniciada por un empleado."""
    cliente = Client(enforce_csrf_checks=True)
    cliente.force_login(usuario)
    return cliente


@pytest.fixture
def producto(db):
    """Empaquetado expirable LAT004 "Latex interior 4 L", sin descuento por expiración."""
    FormulaCalculo.obtener_formula()
    return ProductoEmpaquetado.crear(
        nombre="Latex interior 4 L",
        cod_producto="LAT004",
        marca=Marca.objects.create(nombre="Alba"),
        modelo=Modelo.objects.create(nombre="Interior"),
        categoria=Categoria.objects.create(nombre="Pinturas"),
        tamano=Tamano.objects.create(nombre="4 L"),
        tipo_medicion="Unidades",
        precio_compra=Decimal("1000.00"),
        es_fraccionable=False,
        es_expirable=True,
        cant_paquete=Decimal("1"),
        cant_reposicion=5,
        cant_stock=Decimal("0"),
        umbral_minimo=2,
    )


# ############################################################################
# TOKEN CSRF EN LOS PEDIDOS DE HTMX — D-249
# ############################################################################


class TestTokenCsrf:
    def test_la_pagina_declara_el_token_una_sola_vez(self, cliente, producto):
        """[CP-473]"""
        DescPorPlazo.crear([producto], "Verano", 20, 1, 1, 31, 3)
        descuento = DescPorExpiracion.crear("Vencimiento latex", 25, 10, producto)

        pantalla = cliente.get(reverse(URL_DESCUENTOS), {"pestana": "plazo"})

        assert token_de_la_pagina(pantalla)
        # Los botones Activar y Desactivar lo heredan del <body>: no lo repiten.
        assert pantalla.content.decode().count("hx-headers=") == 1

        # Las ventanas se cargan dentro de la página y tampoco lo declaran.
        ventana = cliente.get(
            reverse(URL_MODIFICAR_LOTES, args=[descuento.producto_id]), HTTP_HX_REQUEST="true"
        )
        assert ventana.status_code == 200
        assert "hx-headers=" not in ventana.content.decode()

    def test_un_boton_fuera_de_un_formulario_se_acepta_con_el_token(self, cliente, producto):
        """[CP-474]"""
        token = token_de_la_pagina(cliente.get(reverse(URL_INVENTARIO)))

        respuesta = cancelar(cliente, producto, HTTP_X_CSRFTOKEN=token)

        assert respuesta.status_code == 200
        assert respuesta.headers.get("HX-Refresh") == "true"
        inventario = cliente.get(reverse(URL_INVENTARIO)).content.decode().lower()
        assert "no se creó el descuento" in inventario

    def test_sin_el_token_el_pedido_se_rechaza(self, cliente, producto):
        """[CP-475]"""
        cliente.get(reverse(URL_INVENTARIO))  # la página está abierta

        respuesta = cancelar(cliente, producto)

        assert respuesta.status_code == 403
        inventario = cliente.get(reverse(URL_INVENTARIO)).content.decode().lower()
        assert "no se creó el descuento" not in inventario
