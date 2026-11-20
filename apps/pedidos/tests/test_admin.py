"""
Pruebas del admin del módulo de pedidos — Gestión Gama.

Herramienta de respaldo durante el desarrollo: los pedidos y sus productos
solo se consultan (D-1044). Con una sesión del admin de un gerente se piden las
páginas del admin, como lo haría el navegador, y se verifica lo que se muestra,
que no cambie nada y que no se anuncie nada (D-1046).

Fuentes: las decisiones del autor D-1044 y D-1046, como el admin de las
consultas y los catálogos de proveedores (D-989, D-991).
"""

import re
from decimal import Decimal

import pytest
from django.test import Client
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.pedidos.models import ItemPedido, Pedido
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario

from .conftest import RECHAZADO, RECIBIDO, en_hora, guardar_pedido


def lista():
    return reverse("admin:pedidos_pedido_changelist")


def agregar():
    return reverse("admin:pedidos_pedido_add")


def detalle(pedido):
    return reverse("admin:pedidos_pedido_change", args=[pedido.pk])


def borrar(pedido):
    return reverse("admin:pedidos_pedido_delete", args=[pedido.pk])


def visible(respuesta):
    """El texto de la página, sin etiquetas y con los espacios unificados."""
    contenido = re.sub(r"<[^>]+>", " ", respuesta.content.decode())
    return re.sub(r"\s+", " ", contenido)


def codigos(respuesta):
    """Los códigos de los pedidos de la lista, en su orden."""
    return re.findall(
        r"PED-\d{8}", re.search(r"<tbody>.*?</tbody>", respuesta.content.decode(), re.S).group(0)
    )


@pytest.fixture
def navegador_admin(db):
    """Una sesión del admin de un gerente."""
    navegador = Client()
    navegador.force_login(
        crear_usuario(
            roles=Rol.objects.filter(pk=1),
            correo_usuario="admin@gama.com",
            is_staff=True,
            is_superuser=True,
        )
    )
    return navegador


@pytest.fixture
def anuncios():
    """Oyente de prueba en el anuncio de operaciones."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def pedidos(productos, perez, lopez, gerente):
    """
    PED-00000001, de la gerente a Pérez, Pendiente (18/11 a las 9), con 20 MAR001
    y 5 CLV001; PED-00000002, automático, a López, Recibido (creado el 19/11 a
    las 9), con 20 MAR001, de la consulta automática CON-00000001; PED-00000003,
    de la gerente a Pérez, Rechazado (creado el 19/11 a las 10), con 5 CLV001.
    """
    from apps.proveedores.tests.test_models import consulta_a

    martillo, clavos = productos["martillo"], productos["clavos"]
    primero = guardar_pedido(
        perez,
        gerente,
        [(martillo, 20, Decimal("190000.00")), (clavos, 5, Decimal("6000.00"))],
        numero=1,
        fecha_hora_creacion=en_hora(18, 9),
    )
    consulta = consulta_a(None, [lopez], [(martillo, 20)], automatica=True)
    segundo = guardar_pedido(
        lopez,
        None,
        [(martillo, 20, Decimal("196000.00"))],
        numero=2,
        es_automatico=True,
        consulta=consulta,
        **RECIBIDO,
    )
    tercero = guardar_pedido(
        perez,
        gerente,
        [(clavos, 5, Decimal("6000.00"))],
        numero=3,
        fecha_hora_creacion=en_hora(19, 10),
        **dict(RECHAZADO, razon_rechazo="El proveedor rechazó el pedido"),
        aclaracion_rechazo="Sin stock en el proveedor",
    )
    return primero, segundo, tercero


# ############################################################################
# 10. EL ADMIN — D-1044, D-1046
# ############################################################################


class TestElAdminDePedidos:
    def test_lo_que_no_se_hace_desde_el_admin(self, navegador_admin, pedidos, anuncios):
        """[CP-1955]"""
        primero = pedidos[0]
        la_lista = navegador_admin.get(lista())

        # Paso 1: no se agrega.
        assert agregar() not in la_lista.content.decode()
        assert navegador_admin.get(agregar()).status_code == 403

        # Paso 2: no se modifica ni se borra (tampoco con la acción "Eliminar").
        assert (
            navegador_admin.post(detalle(primero), {"estado_pedido": "Recibido"}).status_code == 403
        )
        assert navegador_admin.get(borrar(primero)).status_code == 403
        assert 'value="delete_selected"' not in la_lista.content.decode()
        respuesta = navegador_admin.post(
            lista(), {"action": "delete_selected", "_selected_action": [primero.pk], "post": "yes"}
        )
        assert respuesta.status_code in (200, 302)

        # Paso 3: sus productos se ven, sin poder agregar, modificar ni borrar.
        contenido = navegador_admin.get(detalle(primero)).content.decode()
        assert "Martillo carpintero" in contenido and "Caja de clavos 2 pulgadas" in contenido
        assert 'name="items-0-cantidad"' not in contenido
        assert "items-0-DELETE" not in contenido
        assert "add-row" not in contenido

        primero.refresh_from_db()
        assert primero.estado_pedido == "Pendiente"
        assert Pedido.objects.count() == 3
        assert ItemPedido.objects.filter(pedido=primero).count() == 2
        assert anuncios == []

    def test_la_lista_de_los_pedidos(self, navegador_admin, pedidos, anuncios):
        """[CP-1956]"""
        # Paso 1: las columnas y el orden, del más nuevo al más viejo.
        la_lista = navegador_admin.get(lista())
        encabezado = visible(la_lista).lower()
        for columna in (
            "código",
            "proveedor",
            "estado",
            "automático",
            "usuario",
            "fecha y hora de creación",
            "fecha y hora de finalización",
        ):
            assert columna in encabezado, columna
        assert codigos(la_lista) == ["PED-00000003", "PED-00000002", "PED-00000001"]

        # Paso 2: la búsqueda, por el código o por el proveedor.
        assert codigos(navegador_admin.get(lista(), {"q": "00000002"})) == ["PED-00000002"]
        assert codigos(navegador_admin.get(lista(), {"q": "pérez"})) == [
            "PED-00000003",
            "PED-00000001",
        ]

        # Paso 3: los filtros, por el estado y por si es automático. El costado
        # de la lista los ofrece (agregado por la mutación 11, respuesta 692).
        costado = re.search(
            r'<search id="changelist-filter".*?</search>', la_lista.content.decode(), re.S
        ).group(0)
        assert 'data-filter-title="estado"' in costado
        assert 'data-filter-title="automático"' in costado
        assert 'href="?estado_pedido__exact=Rechazado"' in costado
        assert 'href="?es_automatico__exact=1"' in costado
        assert codigos(navegador_admin.get(lista(), {"estado_pedido__exact": "Rechazado"})) == [
            "PED-00000003"
        ]
        assert codigos(navegador_admin.get(lista(), {"es_automatico__exact": "1"})) == [
            "PED-00000002"
        ]
        assert anuncios == []

    def test_el_detalle_de_un_pedido(self, navegador_admin, pedidos, anuncios):
        """[CP-1957]"""
        _, segundo, tercero = pedidos

        # Paso 1: el rechazado, con su razón, su aclaración y su producto.
        rechazado = visible(navegador_admin.get(detalle(tercero)))
        for dato in (
            "PED-00000003",
            "Distribuidora Pérez S.R.L.",
            "Gabriela Gómez",
            "Rechazado",
            "El proveedor rechazó el pedido",
            "Sin stock en el proveedor",
            "Caja de clavos 2 pulgadas",
        ):
            assert dato in rechazado, dato
        assert re.search(r"6\.?000[,.]00", rechazado)

        # Paso 2: el automático, sin usuario, con la consulta y su producto.
        automatico = visible(navegador_admin.get(detalle(segundo)))
        for dato in (
            "PED-00000002",
            "López Herramientas",
            "Recibido",
            "CON-00000001",
            "Martillo carpintero",
        ):
            assert dato in automatico, dato
        assert re.search(r"196\.?000[,.]00", automatico)

        # Todo de solo lectura: ningún campo para editar.
        for pedido in (segundo, tercero):
            contenido = navegador_admin.get(detalle(pedido)).content.decode()
            assert 'name="estado_pedido"' not in contenido
            assert 'name="razon_rechazo"' not in contenido
        assert anuncios == []
