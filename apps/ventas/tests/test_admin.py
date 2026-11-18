"""
Pruebas del panel de administración del módulo de Ventas — Gestión Gama.

El admin es una herramienta de respaldo durante el desarrollo, como el de
descuentos: todo es de solo lectura (D-527). Las pruebas piden las páginas del
admin con la sesión de un gerente con acceso al admin, como lo haría el
navegador, y verifican lo que se muestra y que no cambie nada (D-529).

Fuentes: las decisiones del autor D-526, D-527 y D-529.

Los nombres de las páginas del admin (admin:ventas_<modelo>_changelist, _change,
_add y _delete) y de los parámetros de la búsqueda (q) y de los filtros
(<campo>__exact) son los que Django da al admin.
"""

import re
from unittest.mock import patch

import pytest
from django.contrib import admin
from django.test import Client, RequestFactory
from django.urls import reverse
from freezegun import freeze_time

from apps.ventas.models import HistorialDescuento, OrdenPago, Reserva, Venta
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.roles.models import Rol

from .conftest import en_noviembre, guardar_reserva_de_promocion

MODELOS = (Venta, Reserva, HistorialDescuento, OrdenPago)


def pagina(modelo, vista, *argumentos):
    return reverse(f"admin:ventas_{modelo._meta.model_name}_{vista}", args=argumentos)


def editables_de_los_items(contenido):
    """Los campos de los items que se pueden completar (el id oculto de cada item no cuenta)."""
    return [
        etiqueta
        for etiqueta in re.findall(
            r"<(?:input|select|textarea)[^>]*name=\"items-0-[^\"]+\"[^>]*>", contenido
        )
        if 'type="hidden"' not in etiqueta
    ]


def mostrados(respuesta):
    """Los objetos que muestra la lista del admin."""
    return list(respuesta.context["cl"].result_list)


@pytest.fixture(autouse=True)
def reposicion():
    """La reposición automática (módulo de pedidos), simulada."""
    with patch("apps.inventario.models.iniciar_reposicion_automatica"):
        yield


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
def ventas_y_reservas(reservas_de_promociones, ana):
    """
    Las reservas de las promociones y, el 10/11/2026: RVA-00000001 confirmada con
    efectivo (VTA-00000001); RVA-00000003 confirmada con efectivo (VTA-00000002) y
    su venta anulada por "Devolución"; la orden de pago de RVA-00000002 aprobada
    (VTA-00000003, con Mercado Pago); y la reserva pendiente RVA-00000004 (TOR001 1,
    con Verano).
    """
    datos = reservas_de_promociones
    with freeze_time(en_noviembre(10, 10)):
        Reserva.objects.get(pk=datos.primera.pk).confirmar(ana, "Efectivo")
        venta = Reserva.objects.get(pk=datos.tercera.pk).confirmar(ana, "Efectivo")
        Venta.objects.get(pk=venta.pk).anular("Devolución", "")
        orden = OrdenPago.crear_de_reserva(ana, Reserva.objects.get(pk=datos.segunda.pk))
        OrdenPago.objects.get(pk=orden.pk).aprobar()
    guardar_reserva_de_promocion(4, datos.carlos, [(datos.tornillos, datos.verano, "1", None)])
    return datos


# ############################################################################
# 24. ADMIN — D-526, D-527, D-529
# ############################################################################


@pytest.mark.django_db
class TestAdminVentas:
    def test_las_ventas_y_las_reservas_solo_se_consultan(
        self, navegador_admin, gerente, ventas_y_reservas
    ):
        """[CP-1012]"""
        for modelo in MODELOS:
            objeto = modelo.objects.order_by("pk").first()
            antes = modelo.objects.count()

            lista = navegador_admin.get(pagina(modelo, "changelist"))
            assert lista.status_code == 200, modelo
            assert navegador_admin.get(pagina(modelo, "change", objeto.pk)).status_code == 200
            # Ni el botón de agregar ni acciones (tampoco "Eliminar").
            assert pagina(modelo, "add") not in lista.content.decode(), modelo
            assert 'name="action"' not in lista.content.decode(), modelo

            # Un pedido directo se rechaza.
            assert navegador_admin.get(pagina(modelo, "add")).status_code == 403, modelo
            assert navegador_admin.post(pagina(modelo, "change", objeto.pk), {}).status_code == 403
            respuesta = navegador_admin.post(pagina(modelo, "delete", objeto.pk), {"post": "yes"})
            assert respuesta.status_code == 403, modelo
            assert modelo.objects.count() == antes, modelo

        # Los items se muestran dentro de la venta y de la reserva, sin agregar,
        # modificar ni borrar.
        pedido = RequestFactory().get("/admin/")
        pedido.user = gerente
        for modelo in (Venta, Reserva):
            objeto = modelo.objects.order_by("pk").first()
            modelo_admin = admin.site._registry[modelo]
            inlines = modelo_admin.get_inline_instances(pedido, objeto)
            assert inlines, modelo
            for inline in inlines:
                assert not inline.has_add_permission(pedido, objeto), modelo
                assert not inline.has_change_permission(pedido, objeto), modelo
                assert not inline.has_delete_permission(pedido, objeto), modelo

    def test_busqueda_y_filtros_en_el_admin_de_ventas(self, navegador_admin, ventas_y_reservas):
        """[CP-1013]"""
        lista = pagina(Venta, "changelist")
        codigos = [
            v.cod_venta for v in mostrados(navegador_admin.get(lista, {"q": "VTA-00000002"}))
        ]
        assert codigos == ["VTA-00000002"]
        respuesta = navegador_admin.get(lista, {"estado__exact": "Anulada"})
        assert [v.cod_venta for v in mostrados(respuesta)] == ["VTA-00000002"]
        respuesta = navegador_admin.get(lista, {"metodo_de_pago__exact": "Mercado Pago"})
        assert [v.cod_venta for v in mostrados(respuesta)] == ["VTA-00000003"]

        lista = pagina(Reserva, "changelist")
        respuesta = navegador_admin.get(lista, {"q": "RVA-00000004"})
        assert [r.cod_reserva for r in mostrados(respuesta)] == ["RVA-00000004"]
        respuesta = navegador_admin.get(lista, {"estado__exact": "Pendiente"})
        assert [r.cod_reserva for r in mostrados(respuesta)] == ["RVA-00000004"]

        respuesta = navegador_admin.get(
            pagina(OrdenPago, "changelist"), {"estado__exact": "Aprobada"}
        )
        assert [o.reserva.cod_reserva for o in mostrados(respuesta)] == ["RVA-00000002"]

        # Cada lista ofrece sus filtros.
        for modelo, filtros in (
            (Venta, ["estado", "metodo_de_pago"]),
            (Reserva, ["estado"]),
            (OrdenPago, ["estado"]),
        ):
            respuesta = navegador_admin.get(pagina(modelo, "changelist"))
            assert [filtro.field_path for filtro in respuesta.context["cl"].filter_specs] == filtros

    def test_el_detalle_de_una_venta_y_de_una_reserva(self, navegador_admin, ventas_y_reservas):
        """[CP-1012] pasos 3 y 4"""
        venta = Venta.objects.get(cod_venta="VTA-00000001")
        contenido = navegador_admin.get(pagina(Venta, "change", venta.pk)).content.decode()
        assert "VTA-00000001" in contenido
        assert "Ana López" in contenido
        assert "Efectivo" in contenido
        assert re.search(r"3\.?584,00", contenido)
        assert "TOR001" in contenido
        assert 'name="_save"' not in contenido
        assert editables_de_los_items(contenido) == []

        reserva = Reserva.objects.get(cod_reserva="RVA-00000001")
        contenido = navegador_admin.get(pagina(Reserva, "change", reserva.pk)).content.decode()
        assert "RVA-00000001" in contenido
        assert "Benítez" in contenido
        assert "Confirmada" in contenido
        assert "TOR001" in contenido
        assert 'name="_save"' not in contenido
        assert editables_de_los_items(contenido) == []
