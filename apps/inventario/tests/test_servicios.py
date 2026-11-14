"""
Pruebas de los puntos de contacto que inventario ofrece a otros módulos —
Gestión Gama.

El pedido de la carga de los lotes de un producto (D-734, en el documento de
pantallas de inventario): lo usan la pantalla de fraccionar y el alta del
descuento por expiración. Reemplaza al que tenía descuentos (DEP-07b) y ya no
depende del descuento del producto.

Fuentes: CU-91 (precondición, paso 1 y secuencia alternativa 1), RNF-05 y las
decisiones del autor D-234, D-256 y D-734. Los casos conservan su número (D-737).
"""

from datetime import timedelta
from decimal import Decimal

import pytest
from django.contrib.sessions.middleware import SessionMiddleware
from django.urls import reverse
from django.utils import timezone

from apps.descuentos.models import DescPorExpiracion
from apps.inventario.models import Producto, ProductoEmpaquetado
from apps.inventario.servicios import solicitar_carga_de_lotes
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso

pytestmark = pytest.mark.django_db


def en(dias):
    return timezone.localdate() + timedelta(days=dias)


@pytest.fixture
def pedido(rf, db):
    """El pedido de la pantalla que provocó el aumento, de un empleado con sesión."""
    pedido = rf.post("/")
    SessionMiddleware(lambda request: None).process_request(pedido)
    pedido.user = crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")
    return pedido


@pytest.fixture
def latex(datos_paquete):
    """Empaquetado expirable LAT004 "Latex interior 4 L", stock 30, sin lotes ni descuento."""
    return ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Latex interior 4 L",
            cod_producto="LAT004",
            es_expirable=True,
            cant_stock=Decimal("30"),
        )
    )


class TestSolicitarCargaDeLotes:
    @pytest.mark.parametrize("con_descuento", [False, True], ids=["sin_descuento", "con_descuento"])
    def test_con_unidades_por_cargar_devuelve_la_ventana(self, pedido, latex, con_descuento):
        """[CP-476]"""
        if con_descuento:
            DescPorExpiracion.crear("Vencimiento latex", 25, 10, latex)

        direccion = solicitar_carga_de_lotes(pedido, latex)

        assert direccion == reverse("inventario:cargar_lotes", args=[latex.pk])

    @pytest.mark.parametrize(
        "caso", ["dado_de_baja", "sin_permiso", "todo_cargado", "no_expirable"]
    )
    def test_cuando_no_corresponde_no_hay_ventana(self, pedido, latex, datos_paquete, caso):
        """[CP-476]"""
        producto = latex
        if caso == "dado_de_baja":
            Producto.objects.filter(pk=latex.pk).update(baja=True)
            latex.refresh_from_db()
        elif caso == "sin_permiso":
            pedido.user.roles.set([rol_sin_permiso("inventario.cargar_lotes")])
        elif caso == "todo_cargado":
            latex.cargar_lotes([(Decimal("30"), en(60))])
        else:
            producto = ProductoEmpaquetado.crear(**datos_paquete)  # TOR001, no expirable

        assert solicitar_carga_de_lotes(pedido, producto) is None

    def test_con_una_propuesta_lleva_a_la_ventana_de_la_propuesta(self, pedido, latex):
        """[CP-483]"""
        direccion = solicitar_carga_de_lotes(pedido, latex, [(en(20), Decimal("30"))])

        assert direccion == reverse("inventario:propuesta_lotes", args=[latex.pk])

    def test_sin_propuesta_lleva_a_la_carga(self, pedido, latex):
        """[CP-483]"""
        # No hubo lotes que descontar del paquete: la propuesta está vacía.
        direccion = solicitar_carga_de_lotes(pedido, latex, [])

        assert direccion == reverse("inventario:cargar_lotes", args=[latex.pk])
