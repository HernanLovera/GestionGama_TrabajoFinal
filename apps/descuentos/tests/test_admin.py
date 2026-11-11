"""
Pruebas del panel de administración del módulo de Descuentos — Gestión Gama.

El admin es una herramienta de respaldo durante el desarrollo, como el del
inventario (D-279): nada se borra, la baja usa la operación del modelo y los
lotes solo se consultan.

Fuentes: las decisiones del autor D-150, D-167, D-269 y D-279.
"""

from decimal import Decimal
from unittest.mock import patch

import pytest
from django.contrib import admin, messages
from django.test import RequestFactory

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo, Lote
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.roles.models import Rol

from .conftest import HOY
from .test_models import en


@pytest.fixture
def pedido(db):
    """Un pedido del admin, de un gerente con acceso al admin."""
    pedido = RequestFactory().get("/admin/")
    pedido.user = crear_usuario(
        roles=Rol.objects.filter(pk=1),
        correo_usuario="gerente@gama.com",
        is_staff=True,
        is_superuser=True,
    )
    return pedido


def configuracion(modelo):
    return admin.site._registry[modelo]


# ############################################################################
# 21. ADMIN — D-279
# ############################################################################


class TestAdminDescuentos:
    @pytest.mark.parametrize("modelo", [DescPorPlazo, DescPorExpiracion, Lote])
    def test_nada_se_borra_ni_se_agrega_desde_el_admin(self, pedido, modelo):
        """[CP-528]"""
        modelo_admin = configuracion(modelo)

        assert not modelo_admin.has_delete_permission(pedido)
        assert not modelo_admin.has_add_permission(pedido)

    def test_los_lotes_solo_se_consultan(self, pedido, desc_expiracion):
        """[CP-529]"""
        desc_expiracion.asociar_lotes([(Decimal("30"), en(60))], fecha=HOY)
        lote_admin = configuracion(Lote)

        assert not lote_admin.has_change_permission(pedido, desc_expiracion.lotes.get())
        assert lote_admin.has_view_permission(pedido)

    @pytest.mark.parametrize(
        "modelo, editables",
        [
            (DescPorPlazo, {"nombre_desc", "porcentaje_desc"}),
            (DescPorExpiracion, {"nombre_desc", "porcentaje_desc"}),
        ],
    )
    def test_en_la_modificacion_solo_se_editan_el_nombre_y_el_porcentaje(
        self, pedido, desc_plazo, desc_expiracion, modelo, editables
    ):
        """[CP-530]"""
        descuento = desc_plazo if modelo is DescPorPlazo else desc_expiracion
        modelo_admin = configuracion(modelo)

        formulario = modelo_admin.get_form(pedido, descuento)
        assert set(formulario.base_fields) == editables

    def test_la_baja_usa_la_operacion_del_modelo(self, pedido, desc_plazo, desc_expiracion):
        """[CP-531]"""
        desc_expiracion.asociar_lotes([(Decimal("30"), en(60))], fecha=HOY)
        desc_plazo.dar_baja()
        plazo_admin = configuracion(DescPorPlazo)
        expiracion_admin = configuracion(DescPorExpiracion)

        with (
            patch.object(expiracion_admin, "message_user"),
            patch.object(plazo_admin, "message_user") as mensajes_plazo,
        ):
            expiracion_admin.dar_de_baja(
                pedido, DescPorExpiracion.objects.filter(pk=desc_expiracion.pk)
            )
            plazo_admin.dar_de_baja(pedido, DescPorPlazo.objects.filter(pk=desc_plazo.pk))

        # El por expiración se da de baja y conserva sus lotes (D-150, D-269).
        desc_expiracion.refresh_from_db()
        assert desc_expiracion.baja
        assert desc_expiracion.lotes.count() == 1
        # El por plazo ya estaba dado de baja: se informa el error del modelo (D-167).
        mensaje = mensajes_plazo.call_args.args[1]
        assert "dado de baja" in mensaje.lower()
        assert mensajes_plazo.call_args.args[2] == messages.ERROR
