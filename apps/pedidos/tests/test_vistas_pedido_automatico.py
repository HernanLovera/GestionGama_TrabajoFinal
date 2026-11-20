"""
El recorrido completo del pedido automático (CU-102) — Gestión Gama.

Los proveedores responden la consulta automática por los enlaces de sus
correos, como lo haría el navegador; al responder el último, el sistema le pide
a la mejor oferta, y el pedido aparece en la pantalla de pedidos como
automático.

Fuentes: CU-102, CU-34 (secuencia alternativa 2), RF-22, RF-23 y la decisión
del autor D-1040. Los catálogos se guardan directamente en la base; la consulta
automática la inicia la reposición real (D-1036). Las tareas se ejecutan en el
momento y los correos quedan en memoria.
"""

import html
import re

import pytest
from django.core import mail
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import ProductoEmpaquetado
from apps.pedidos.models import Pedido
from apps.proveedores.models import Consulta
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario

from .conftest import en_hora

AHORA = en_hora(20, 10)
DIRECCION = "http://gama.prueba"
ENLACE = re.compile(rf"{re.escape(DIRECCION)}(/proveedores/responder/[^/\s]+/)")


def texto(respuesta):
    assert respuesta.status_code == 200
    contenido = respuesta.content.decode().lower()
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", contenido))).strip()


def codigo_de(correo):
    """El código del enlace del correo de la consulta."""
    return ENLACE.search(correo.body).group(1).split("/")[-2]


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


class TestElRecorridoDelPedidoAutomatico:
    def test_recorrido_completo_del_pedido_automatico(
        self, catalogos, gerente, settings, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1954]"""
        settings.URL_DEL_SISTEMA = DIRECCION
        martillo = catalogos["martillo"]
        ProductoEmpaquetado.objects.filter(pk=martillo.pk).update(cant_reposicion=50)
        empleado = Client()

        with freeze_time(AHORA):
            empleado.force_login(
                crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")
            )
            # La reposición automática de MAR001 ya se inició.
            with django_capture_on_commit_callbacks(execute=True):
                Consulta.consulta_automatica(ProductoEmpaquetado.objects.get(pk=martillo.pk))
            consulta = Consulta.objects.get()
            codigos = {c.to[0]: codigo_de(c) for c in mail.outbox}
            mail.outbox.clear()

            # Paso 1: López responde por su enlace.
            with django_capture_on_commit_callbacks(execute=True):
                Client().post(
                    reverse(
                        "proveedores:aplicar_respuesta",
                        args=[codigos["contacto@lopez.com"]],
                    ),
                    {"disponible_MAR001": "si", "precio_MAR001": "1500.00"},
                    HTTP_HX_REQUEST="true",
                )
            consulta.refresh_from_db()
            assert consulta.estado == "Pendiente"
            assert Pedido.objects.count() == 0

            # Paso 2: Pérez responde; la consulta se cierra y se pide a la mejor oferta.
            with django_capture_on_commit_callbacks(execute=True):
                Client().post(
                    reverse(
                        "proveedores:aplicar_respuesta",
                        args=[codigos["ventas@perez.com.ar"]],
                    ),
                    {"disponible_MAR001": "si", "precio_MAR001": "1400.00"},
                    HTTP_HX_REQUEST="true",
                )
            consulta.refresh_from_db()
            assert consulta.estado == "Finalizada"
            del_pedido = next(c for c in mail.outbox if c.subject.startswith("Pedido de mercancía"))
            assert del_pedido.to == ["ventas@perez.com.ar"]
            assert del_pedido.subject == "Pedido de mercancía PED-00000001"
            assert "LT-01 Martillo carpintero: 50 unidades a $ 1.400,00 = $ 70.000,00" in (
                del_pedido.body
            )
            assert [
                a["detalle"]
                for a in anuncios
                if a["operacion"] == "Pedido de reposición automática" and a["exito"]
            ] == [
                "PED-00000001 a Distribuidora Pérez S.R.L.: Martillo carpintero (MAR001), "
                "50 unidades (consulta CON-00000001)"
            ]

            # Paso 3: la pantalla de pedidos y "Ver" del pedido.
            pantalla = texto(empleado.get(reverse("pedidos:pedidos")))
            assert "ped-00000001" in pantalla and "pendiente" in pantalla
            pedido = Pedido.objects.get()
            ventana = texto(
                empleado.get(
                    reverse("pedidos:ver_pedido", args=[pedido.pk]), HTTP_HX_REQUEST="true"
                )
            )

        assert "(automático)" in ventana
        assert "martillo carpintero (mar001) 50 " in ventana
        assert "$ 70.000,00" in ventana
