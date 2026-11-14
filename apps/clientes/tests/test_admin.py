"""
Pruebas del panel de administración del módulo de Clientes — Gestión Gama.

El admin es una herramienta de respaldo durante el desarrollo, como el de
inventario y el de descuentos (D-528): de un cliente se modifican solo el
nombre, el apellido, el correo y el teléfono, con la operación del modelo;
nada se agrega ni se borra; la baja usa la operación del modelo y no envía
correos; los enlaces de reserva solo se consultan. Las pruebas piden las
páginas del admin con la sesión de un gerente con acceso al admin y ejecutan
la acción de la baja (D-529, en las pruebas de ventas).

Fuentes: CU-110, CU-111 y las decisiones del autor D-424, D-429, D-430, D-431 y
D-528.

Los nombres de las páginas del admin (admin:clientes_<modelo>_changelist,
_change, _add y _delete) y de los campos del formulario son los que Django da
al admin; la acción se llama dar_de_baja, como en el admin de descuentos.
"""

import threading
from unittest.mock import patch

import pytest
from django.contrib import admin, messages
from django.core import mail
from django.db import connection
from django.test import Client, RequestFactory
from django.urls import reverse

from apps.clientes.models import Cliente, EnlaceReserva
from apps.descuentos.models import DescPorPlazo
from apps.inventario.models import ProductoEmpaquetado
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.roles.models import Rol

from .conftest import guardar_enlace, momento, reservar, sin_avisos


def pagina(modelo, vista, *argumentos):
    return reverse(f"admin:clientes_{modelo._meta.model_name}_{vista}", args=argumentos)


@pytest.fixture
def gerente(db):
    """El gerente con acceso al admin."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        correo_usuario="admin@gama.com",
        is_staff=True,
        is_superuser=True,
    )


@pytest.fixture
def navegador_admin(gerente):
    navegador = Client()
    navegador.force_login(gerente)
    return navegador


@pytest.fixture
def clientes(perez, lopez, gomez, datos_tornillos):
    """
    Pérez y López, activos, y Gómez, dado de baja. López tiene la reserva
    pendiente RVA-00000001 y Pérez, un enlace de reserva.
    """
    reservar(lopez, 1, "Pendiente")
    tornillos = ProductoEmpaquetado.crear(**datos_tornillos)
    with sin_avisos():
        plazo = DescPorPlazo.crear([tornillos], "Verano", 20, 1, 1, 31, 12)
    guardar_enlace(perez, plazo, "codigo-de-prueba", momento(26, 9))
    return perez, lopez, gomez


def datos_del_formulario(cliente, **cambios):
    datos = {
        "nombre_cliente": cliente.nombre_cliente,
        "apellido_cliente": cliente.apellido_cliente,
        "correo_cliente": cliente.correo_cliente,
        "telefono_cliente": cliente.telefono_cliente,
    }
    datos.update(cambios)
    return datos


# ############################################################################
# 11. EL ADMIN — D-528
# ############################################################################


@pytest.mark.django_db
class TestAdminClientes:
    def test_lo_que_no_se_hace_desde_el_admin_de_clientes(self, navegador_admin, clientes):
        """[CP-1015]"""
        perez = clientes[0]
        lista = navegador_admin.get(pagina(Cliente, "changelist")).content.decode()
        assert pagina(Cliente, "add") not in lista
        assert 'value="delete_selected"' not in lista
        assert navegador_admin.get(pagina(Cliente, "add")).status_code == 403
        respuesta = navegador_admin.post(pagina(Cliente, "delete", perez.pk), {"post": "yes"})
        assert respuesta.status_code == 403
        assert Cliente.objects.count() == 3

        enlace = EnlaceReserva.objects.get()
        lista = navegador_admin.get(pagina(EnlaceReserva, "changelist"))
        assert lista.status_code == 200
        assert navegador_admin.get(pagina(EnlaceReserva, "change", enlace.pk)).status_code == 200
        assert pagina(EnlaceReserva, "add") not in lista.content.decode()
        assert navegador_admin.get(pagina(EnlaceReserva, "add")).status_code == 403
        assert (
            navegador_admin.post(pagina(EnlaceReserva, "change", enlace.pk), {}).status_code == 403
        )
        respuesta = navegador_admin.post(
            pagina(EnlaceReserva, "delete", enlace.pk), {"post": "yes"}
        )
        assert respuesta.status_code == 403
        assert EnlaceReserva.objects.count() == 1

    def test_modificar_un_cliente_desde_el_admin(self, navegador_admin, gerente, clientes):
        """[CP-1016]"""
        perez, _, gomez = clientes
        pedido = RequestFactory().get("/admin/")
        pedido.user = gerente
        cliente_admin = admin.site._registry[Cliente]
        editables = set(cliente_admin.get_form(pedido, perez, change=True).base_fields)
        assert editables == {
            "nombre_cliente",
            "apellido_cliente",
            "correo_cliente",
            "telefono_cliente",
        }

        respuesta = navegador_admin.post(
            pagina(Cliente, "change", perez.pk),
            datos_del_formulario(
                perez,
                nombre_cliente=" Juan Carlos ",
                telefono_cliente="3874999999",
                dni_cliente="99999999",
            ),
        )
        assert respuesta.status_code == 302
        perez.refresh_from_db()
        assert (perez.nombre_cliente, perez.telefono_cliente, perez.dni_cliente) == (
            "Juan Carlos",
            "3874999999",
            "30123456",
        )

        respuesta = navegador_admin.post(
            pagina(Cliente, "change", perez.pk),
            datos_del_formulario(perez, nombre_cliente="Juan2"),
        )
        assert respuesta.status_code == 200
        assert "El nombre solo puede tener letras y espacios." in respuesta.content.decode()
        perez.refresh_from_db()
        assert perez.nombre_cliente == "Juan Carlos"

        # Un cliente dado de baja solo se consulta.
        assert cliente_admin.get_form(pedido, gomez, change=True).base_fields == {}
        respuesta = navegador_admin.post(
            pagina(Cliente, "change", gomez.pk),
            datos_del_formulario(gomez, nombre_cliente="Ana María"),
        )
        gomez.refresh_from_db()
        assert gomez.nombre_cliente == "Ana"
        assert mail.outbox == []

    def test_dar_de_baja_desde_el_admin(self, navegador_admin, clientes):
        """[CP-1017]"""
        perez, lopez, gomez = clientes
        respuesta = navegador_admin.post(
            pagina(Cliente, "changelist"),
            {"action": "dar_de_baja", "_selected_action": [perez.pk, lopez.pk, gomez.pk]},
            follow=True,
        )

        avisos = {str(aviso): aviso.level for aviso in respuesta.context["messages"]}
        assert avisos == {
            "Pérez, Juan: dado de baja.": messages.INFO,
            "López, María: El cliente tiene reservas pendientes: RVA-00000001.": messages.ERROR,
            "Gómez, Ana: El cliente ya está dado de baja.": messages.ERROR,
        }
        estados = dict(Cliente.objects.values_list("dni_cliente", "baja"))
        assert estados == {"30123456": True, "31555666": False, "28111222": True}
        assert mail.outbox == []

    def test_busqueda_y_filtro_en_el_admin_de_clientes(self, navegador_admin, clientes):
        """[CP-1018]"""
        lista = pagina(Cliente, "changelist")
        for buscado, esperado in (
            ("María", ["López, María"]),
            ("Pérez", ["Pérez, Juan"]),
            ("28111222", ["Gómez, Ana"]),
        ):
            respuesta = navegador_admin.get(lista, {"q": buscado})
            assert [str(c) for c in respuesta.context["cl"].result_list] == esperado, buscado

        respuesta = navegador_admin.get(lista, {"baja__exact": "1"})
        assert [str(c) for c in respuesta.context["cl"].result_list] == ["Gómez, Ana"]
        respuesta = navegador_admin.get(lista, {"baja__exact": "0"})
        assert [str(c) for c in respuesta.context["cl"].result_list] == [
            "López, María",
            "Pérez, Juan",
        ]

        respuesta = navegador_admin.get(lista)
        assert [filtro.field_path for filtro in respuesta.context["cl"].filter_specs] == ["baja"]

    def test_reactivar_desde_el_admin(self, navegador_admin, clientes):
        """[CP-1340]"""
        perez, _, gomez = clientes
        respuesta = navegador_admin.post(
            pagina(Cliente, "changelist"),
            {"action": "reactivar", "_selected_action": [gomez.pk, perez.pk]},
            follow=True,
        )

        avisos = {str(aviso): aviso.level for aviso in respuesta.context["messages"]}
        assert avisos == {
            "Gómez, Ana: reactivado.": messages.INFO,
            "Pérez, Juan: El cliente no está dado de baja.": messages.ERROR,
        }
        estados = dict(Cliente.objects.values_list("dni_cliente", "baja"))
        assert estados == {"30123456": False, "31555666": False, "28111222": False}
        assert mail.outbox == []


@pytest.mark.django_db(transaction=True)
class TestAdminClientesSimultaneo:
    def test_la_modificacion_no_reactiva_a_un_cliente_dado_de_baja(self, gerente, clientes):
        """[CP-1019]"""
        perez = clientes[0]
        cliente_admin = admin.site._registry[Cliente]
        guardar_formulario = cliente_admin.save_form

        def otro_usuario_lo_da_de_baja(pedido, formulario, change):
            # Justo antes de guardar, otro usuario, con su propia conexión, lo da
            # de baja (D-514).
            hilo = threading.Thread(target=dar_de_baja_en_otra_conexion, args=(perez.pk,))
            hilo.start()
            hilo.join(timeout=30)
            return guardar_formulario(pedido, formulario, change)

        navegador = Client(raise_request_exception=False)
        navegador.force_login(gerente)
        with patch.object(cliente_admin, "save_form", otro_usuario_lo_da_de_baja):
            navegador.post(
                pagina(Cliente, "change", perez.pk),
                datos_del_formulario(perez, telefono_cliente="3874999999"),
            )

        perez.refresh_from_db()
        assert (perez.baja, perez.telefono_cliente) == (True, "3874123456")


def dar_de_baja_en_otra_conexion(pk):
    try:
        Cliente.objects.get(pk=pk).dar_baja()
    finally:
        connection.close()
